"""Two-factor flows. Passwords prove who you are; this proves you also hold the authenticator."""

from __future__ import annotations

import time
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.rate_limit import hit
from app.core.security import decode_mfa_token, utcnow, verify_password
from app.modules.admin.repository import create_audit_log
from app.modules.auth import mfa, repository
from app.modules.auth.models import Passkey, RecoveryCode
from app.modules.auth.schemas import AuthResponse, MfaSetupResponse, MfaStatusResponse, ReauthIn
from app.modules.auth.service import Principal, _issue_tokens, needs_mfa_setup
from app.modules.users.models import User

ATTEMPTS = 8
WINDOW_SECONDS = 300


def _denied(message: str = "The code is not valid.") -> AppError:
    return AppError(code="mfa_invalid_code", message=message, status_code=401)


async def _store_recovery_codes(session: AsyncSession, user: User) -> list[str]:
    codes = mfa.generate_recovery_codes()
    await session.execute(delete(RecoveryCode).where(RecoveryCode.user_id == user.id))
    session.add_all([RecoveryCode(user_id=user.id, code_hash=mfa.hash_recovery_code(c)) for c in codes])
    return codes


async def check_second_factor(
    session: AsyncSession, user: User, *, code: str | None, recovery_code: str | None
) -> None:
    """Accept either a current TOTP code or one unused recovery code; consume whichever was used."""
    hit(f"mfa:{user.id}", limit=ATTEMPTS, window_seconds=WINDOW_SECONDS)
    if code:
        secret = mfa.decrypt_secret(user.totp_secret_enc or "")
        counter = mfa.verify_code(secret, code, last_counter=user.totp_last_counter) if secret else None
        if counter is None:
            raise _denied()
        user.totp_last_counter = counter
        return
    if recovery_code:
        row = await session.scalar(
            select(RecoveryCode).where(
                RecoveryCode.user_id == user.id,
                RecoveryCode.code_hash == mfa.hash_recovery_code(recovery_code),
                RecoveryCode.used_at.is_(None),
            )
        )
        if row is None:
            raise _denied("The recovery code is not valid or was already used.")
        row.used_at = datetime.now(UTC)
        await create_audit_log(
            session,
            actor_user_id=user.id,
            event_type="auth.mfa.recovery_used",
            target_type="user",
            target_id=str(user.id),
            payload={"email": user.email},
        )
        return
    raise _denied("Enter the 6-digit code or a recovery code.")


FRESH_SECONDS = 300  # how recently the user must have signed in (not refreshed)


async def require_reauth(session: AsyncSession, principal: Principal, proof: ReauthIn | None) -> None:
    """Planting a lasting way in (passkey, TOTP) needs a fresh sign-in, the password, or a passkey check: a stolen
    access token alone is not enough."""
    if principal.session_live and time.time() - principal.auth_time <= FRESH_SECONDS:  # signed in, not just refreshed
        return
    user = principal.user
    if not (proof and (proof.password or proof.passkey)):  # a bare probe must not spend the attempt budget
        raise AppError(code="reauth_required", message="Confirm your password or passkey to continue.", status_code=403)
    hit(f"reauth:{user.id}", limit=ATTEMPTS, window_seconds=WINDOW_SECONDS)
    if proof.password and verify_password(proof.password, user.password_hash):
        return
    if proof.passkey:
        from app.modules.auth import passkeys  # passkeys imports this module

        await passkeys.verify_reauth(
            session, user.id, str(proof.passkey.get("state") or ""), proof.passkey.get("credential") or {}
        )
        return
    raise AppError(code="reauth_required", message="Confirm your password or passkey to continue.", status_code=403)


async def login_with_mfa(
    session: AsyncSession,
    *,
    mfa_token: str,
    code: str | None,
    recovery_code: str | None,
    user_agent: str | None,
    ip_address: str | None,
    passkey: dict[str, Any] | None = None,
) -> tuple[AuthResponse, str]:
    from app.modules.auth import passkeys  # passkeys imports this module

    user = await repository.get_user_by_id(session, UUID(decode_mfa_token(mfa_token)))
    if user is None or not user.is_active:
        raise AppError(code="mfa_token_invalid", message="Sign-in step expired. Start again.", status_code=401)
    if passkey:
        await passkeys.verify_reauth(
            session, user.id, str(passkey.get("state") or ""), passkey.get("credential") or {}, purpose="mfa"
        )
    elif user.totp_enabled:
        await check_second_factor(session, user, code=code, recovery_code=recovery_code)
    else:  # a passkey-only account has no code to type
        raise AppError(code="passkey_needed", message="Confirm with your passkey.", status_code=400)
    response, refresh_token = await _issue_tokens(session, user=user, user_agent=user_agent, ip_address=ip_address)
    await session.commit()
    return response, refresh_token


async def status(session: AsyncSession, user: User) -> MfaStatusResponse:
    left = await session.scalar(
        select(func.count())
        .select_from(RecoveryCode)
        .where(RecoveryCode.user_id == user.id, RecoveryCode.used_at.is_(None))
    )
    return MfaStatusResponse(
        enabled=user.totp_enabled,
        enabled_at=user.totp_enabled_at,
        recovery_codes_left=int(left or 0),
        setup_required=await needs_mfa_setup(session, user),
    )


async def begin_setup(session: AsyncSession, user: User) -> MfaSetupResponse:
    if user.totp_enabled:
        raise AppError(code="mfa_already_enabled", message="Two-factor is already on.", status_code=409)
    secret = mfa.new_secret()
    user.totp_pending_enc = mfa.encrypt_secret(secret)
    await session.commit()
    uri = mfa.provisioning_uri(secret, user.email)
    return MfaSetupResponse(secret=secret, otpauth_uri=uri, qr_svg=mfa.qr_svg(uri))


async def enable(session: AsyncSession, user: User, *, code: str) -> list[str]:
    if user.totp_enabled:
        raise AppError(code="mfa_already_enabled", message="Two-factor is already on.", status_code=409)
    hit(f"mfa:{user.id}", limit=ATTEMPTS, window_seconds=WINDOW_SECONDS)
    secret = mfa.decrypt_secret(user.totp_pending_enc or "")
    if secret is None:
        raise AppError(code="mfa_no_setup", message="Start the setup again.", status_code=409)
    counter = mfa.verify_code(secret, code, last_counter=None)
    if counter is None:
        raise _denied()
    user.totp_secret_enc = user.totp_pending_enc
    user.totp_pending_enc = None
    user.totp_enabled_at = utcnow()
    user.totp_last_counter = counter
    codes = await _store_recovery_codes(session, user)
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.mfa.enable",
        target_type="user",
        target_id=str(user.id),
        payload={"email": user.email},
    )
    await session.commit()
    return codes


async def regenerate_recovery_codes(session: AsyncSession, user: User, *, code: str) -> list[str]:
    if not user.totp_enabled:
        raise AppError(code="mfa_not_enabled", message="Two-factor is not on.", status_code=409)
    await check_second_factor(session, user, code=code, recovery_code=None)
    codes = await _store_recovery_codes(session, user)
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.mfa.recovery_regenerated",
        target_type="user",
        target_id=str(user.id),
        payload={"email": user.email},
    )
    await session.commit()
    return codes


async def _clear(session: AsyncSession, user: User) -> None:
    user.totp_secret_enc = None
    user.totp_pending_enc = None
    user.totp_enabled_at = None
    user.totp_last_counter = None
    await session.execute(delete(RecoveryCode).where(RecoveryCode.user_id == user.id))
    await repository.revoke_all_refresh_sessions_for_user(session, user_id=user.id, revoked_at=utcnow())


async def disable(
    session: AsyncSession, user: User, *, password: str, code: str | None, recovery_code: str | None
) -> None:
    if not user.totp_enabled:
        raise AppError(code="mfa_not_enabled", message="Two-factor is not on.", status_code=409)
    if not verify_password(password, user.password_hash):
        raise AppError(code="wrong_password", message="Current password is incorrect.", status_code=400)
    await check_second_factor(session, user, code=code, recovery_code=recovery_code)
    await _clear(session, user)
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.mfa.disable",
        target_type="user",
        target_id=str(user.id),
        payload={"email": user.email},
    )
    await session.commit()


async def admin_reset(session: AsyncSession, *, actor: User, target: User) -> None:
    """An admin clears someone else's 2FA (lost phone, no recovery codes, lost passkey device); they sign in again and
    re-enrol."""
    await _clear(session, target)
    await session.execute(delete(Passkey).where(Passkey.user_id == target.id))
    await create_audit_log(
        session,
        actor_user_id=actor.id,
        event_type="admin.mfa.reset",
        target_type="user",
        target_id=str(target.id),
        payload={"email": target.email},
    )
    await session.commit()
