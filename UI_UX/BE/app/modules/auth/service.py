from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import NoReturn
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.rate_limit import clear, hit
from app.core.security import (
    create_access_token,
    create_mfa_token,
    decode_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    utcnow,
    verify_password,
)
from app.modules.admin.repository import create_audit_log, get_user_with_role
from app.modules.auth import repository
from app.modules.auth.models import Passkey, RefreshSession
from app.modules.auth.schemas import AuthResponse, MfaChallengeResponse, RegisterRequest, RegisterResponse
from app.modules.notifications.service import note_failed_login, notify
from app.modules.users.models import User
from app.modules.users.schemas import UserOut

_DUMMY_HASH = hash_password("not-a-real-password")
REFRESH_GRACE = timedelta(seconds=30)  # a second tab may still present the cookie that was just rotated


@dataclass(slots=True)
class Principal:
    user: User
    permissions: set[str]
    auth_time: float = 0.0  # when the user last really signed in (0: token predates the claim)
    session_live: bool = False  # the token's refresh session exists and was not rotated out or revoked


async def _build_permissions(session: AsyncSession, user: User) -> list[str]:
    if user.is_superuser:
        return ["*"]
    return await repository.list_permissions_for_user(session, user.id)


async def has_passkey(session: AsyncSession, user_id: object) -> bool:
    return bool(await session.scalar(select(func.count()).select_from(Passkey).where(Passkey.user_id == user_id)))


async def _second_step(session: AsyncSession, user: User) -> MfaChallengeResponse | None:
    """After the password or Google: ask for a passkey (preferred) or a TOTP code when the account has either."""
    methods = (["passkey"] if await has_passkey(session, user.id) else []) + (["totp"] if user.totp_enabled else [])
    return MfaChallengeResponse(mfa_token=create_mfa_token(subject=str(user.id)), methods=methods) if methods else None


async def needs_mfa_setup(session: AsyncSession, user: User) -> bool:
    """Owner and co-admins must have 2FA (TOTP or a passkey) before they can use admin or system screens."""
    if user.totp_enabled or not get_settings().require_mfa_for_admins or await has_passkey(session, user.id):
        return False
    if user.is_superuser:
        return True
    found = await get_user_with_role(session, user.id)
    return bool(found and found[1] == "co_admin")


async def ensure_mfa_ok(session: AsyncSession, user: User) -> None:
    if await needs_mfa_setup(session, user):
        raise AppError(
            code="mfa_setup_required",
            message="Turn on two-factor authentication before using this area.",
            status_code=403,
        )


async def _issue_tokens(
    session: AsyncSession,
    *,
    user: User,
    user_agent: str | None,
    ip_address: str | None,
    rotate_existing: bool = False,
    auth_time: datetime | None = None,
) -> tuple[AuthResponse, str]:
    settings = get_settings()
    permissions = await _build_permissions(session, user)
    if rotate_existing:
        await repository.revoke_all_refresh_sessions_for_user(
            session,
            user_id=user.id,
            revoked_at=utcnow(),
        )

    raw_refresh_token = new_refresh_token()
    expires_at = utcnow() + timedelta(days=settings.refresh_token_ttl_days)
    signed_in_at = auth_time or utcnow()  # a refresh passes the original sign-in time through
    refresh_row = await repository.create_refresh_session(
        session,
        user_id=user.id,
        token_hash=hash_refresh_token(raw_refresh_token),
        expires_at=expires_at,
        user_agent=user_agent,
        ip_address=ip_address,
        auth_time=signed_in_at,
    )
    access_token = create_access_token(
        subject=str(user.id), permissions=permissions, sid=str(refresh_row.id), auth_time=int(signed_in_at.timestamp())
    )
    response = AuthResponse(
        access_token=access_token,
        user=UserOut.model_validate(user),
        permissions=permissions,
        mfa_setup_required=await needs_mfa_setup(session, user),
    )
    return response, raw_refresh_token


async def register_user(
    session: AsyncSession,
    *,
    payload: RegisterRequest,
    user_agent: str | None,
    ip_address: str | None,
) -> RegisterResponse:
    existing = await repository.get_user_by_email(session, payload.email)
    if existing is not None:
        raise AppError(
            code="email_taken",
            message="That email is already registered.",
            status_code=409,
        )

    role = await repository.get_role_by_slug(session, "normal")
    if role is None:
        raise AppError(
            code="default_role_missing",
            message="The default normal role is missing. Apply migrations and seed data first.",
            status_code=500,
        )

    user = await repository.create_user(
        session,
        email=payload.email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
    )
    await repository.assign_role(session, user_id=user.id, role_id=role.id)
    await session.commit()
    await notify(
        session, kind="security.signup", severity="info", title=f"Đăng ký mới: {payload.email}",
        dedupe_key=f"signup:{payload.email.lower()}", cooldown_seconds=86400, telegram_key="signup",
    )  # fmt: skip
    return RegisterResponse()


async def login_user(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    user_agent: str | None,
    ip_address: str | None,
) -> tuple[AuthResponse, str] | MfaChallengeResponse:
    # Per account, whatever the client IP. Counted before any await so parallel guesses cannot all slip through;
    # a correct password clears the count, so only failures add up.
    key = f"login_email:{email.lower()}"
    hit(key, limit=8, window_seconds=900)
    user = await repository.get_user_by_email(session, email)
    if user is None:
        verify_password(password, _DUMMY_HASH)  # same work as a real check, so timing does not reveal the account
    if user is None or not verify_password(password, user.password_hash):
        await note_failed_login(session, email, ip_address)
        raise AppError(code="invalid_credentials", message="Email or password is invalid.", status_code=401)
    clear(key)
    if user.account_status == "pending":
        raise AppError(code="account_pending", message="Your account is waiting for admin approval.", status_code=403)
    if not user.is_active:
        raise AppError(code="account_inactive", message="Your account is inactive.", status_code=403)
    if challenge := await _second_step(session, user):  # password was right; the second step decides
        return challenge

    response, refresh_token = await _issue_tokens(
        session,
        user=user,
        user_agent=user_agent,
        ip_address=ip_address,
    )
    await session.commit()
    return response, refresh_token


async def google_login(
    session: AsyncSession, *, user: User, user_agent: str | None, ip_address: str | None
) -> tuple[AuthResponse, str] | MfaChallengeResponse:
    """Same gates as a password login (pending, inactive, TOTP) for a user Google has already vouched for."""
    if user.account_status == "pending":
        raise AppError(code="account_pending", message="Your account is waiting for admin approval.", status_code=403)
    if not user.is_active:
        raise AppError(code="account_inactive", message="Your account is inactive.", status_code=403)
    if challenge := await _second_step(session, user):
        return challenge
    response, refresh_token = await _issue_tokens(session, user=user, user_agent=user_agent, ip_address=ip_address)
    await session.commit()
    return response, refresh_token


async def _handle_refresh_reuse(session: AsyncSession, row: RefreshSession) -> NoReturn:
    user_id = row.user_id
    user = await repository.get_user_by_id(session, user_id)
    row.replaced_at = None  # this replay is dealt with; the next one is a plain 401
    await repository.revoke_all_refresh_sessions_for_user(session, user_id=user_id, revoked_at=utcnow())
    await create_audit_log(
        session,
        actor_user_id=user_id,
        event_type="auth.refresh.reuse",
        target_type="user",
        target_id=str(user_id),
        payload={"email": user.email if user else None},
    )
    await session.commit()
    if user is not None:
        await notify(
            session, kind="security.refresh_reuse", severity="warn", title=f"Phiên đăng nhập bị dùng lại: {user.email}",
            body="Một refresh token cũ được gửi lại; mọi phiên của tài khoản đã bị thu hồi.",
            dedupe_key=f"refresh_reuse:{user_id}", cooldown_seconds=3600, telegram_key="bruteforce",
        )  # fmt: skip
    raise AppError(code="refresh_invalid", message="Refresh session is invalid.", status_code=401)


async def refresh_user_session(
    session: AsyncSession,
    *,
    raw_refresh_token: str,
    user_agent: str | None,
    ip_address: str | None,
) -> tuple[AuthResponse, str]:
    token_hash = hash_refresh_token(raw_refresh_token)
    probe = await repository.get_refresh_session_by_token_hash(session, token_hash, lock=False)
    if probe is None:
        raise AppError(code="refresh_invalid", message="Refresh session is invalid.", status_code=401)
    await repository.lock_user(session, probe.user_id)  # same lock order as a revoke-all: user first, then the row
    refresh_session = await repository.get_refresh_session_by_token_hash(session, token_hash)
    if refresh_session is None:
        raise AppError(code="refresh_invalid", message="Refresh session is invalid.", status_code=401)
    if refresh_session.revoked_at is not None:
        # Only a token that a refresh replaced, and that comes back after the grace window, looks stolen. Logout,
        # a password change or an admin action also revoke sessions; a device holding such a cookie just signs in again.
        replaced = refresh_session.replaced_at
        if replaced is not None and utcnow() - replaced > REFRESH_GRACE:
            await _handle_refresh_reuse(session, refresh_session)
        raise AppError(code="refresh_invalid", message="Refresh session is invalid.", status_code=401)
    if refresh_session.expires_at <= utcnow():
        raise AppError(code="refresh_expired", message="Refresh session has expired.", status_code=401)

    user = await repository.get_user_by_id(session, str(refresh_session.user_id))
    if user is None or not user.is_active:
        raise AppError(code="account_inactive", message="Your account is inactive.", status_code=403)

    await repository.revoke_refresh_session(session, refresh_session, utcnow(), replaced=True)
    response, new_refresh_token = await _issue_tokens(
        session,
        user=user,
        user_agent=user_agent,
        ip_address=ip_address,
        auth_time=refresh_session.auth_time or datetime(1970, 1, 1, tzinfo=UTC),  # pre-migration: never fresh
    )
    await session.commit()
    return response, new_refresh_token


async def logout_user_session(session: AsyncSession, *, raw_refresh_token: str | None) -> None:
    if not raw_refresh_token:
        return
    token_hash = hash_refresh_token(raw_refresh_token)
    refresh_session = await repository.get_refresh_session_by_token_hash(session, token_hash)
    if refresh_session is None or refresh_session.revoked_at is not None:
        return
    await repository.revoke_refresh_session(session, refresh_session, utcnow())
    await session.commit()


async def get_principal_from_access_token(session: AsyncSession, token: str) -> Principal:
    payload = decode_access_token(token)
    user = await repository.get_user_by_id(session, UUID(payload["sub"]))
    if user is None or not user.is_active:
        raise AppError(code="invalid_token", message="Access token is invalid.", status_code=401)
    # Rights come from the DB, not the token: a demotion must bite on the very next request.
    live = False
    if sid := payload.get("sid"):  # tokens from before the claim existed carry none and just expire
        row = await repository.get_refresh_session(session, UUID(sid))
        # Gone or revoked by logout / password change / takeover: the access token dies with it. A session that was
        # only rotated out keeps working until the token expires.
        if row is None or (row.revoked_at is not None and row.replaced_at is None):
            raise AppError(code="invalid_token", message="Access token is invalid.", status_code=401)
        live = row.revoked_at is None
    permissions = set(await _build_permissions(session, user))
    return Principal(
        user=user, permissions=permissions, auth_time=float(payload.get("auth_time") or 0), session_live=live
    )


async def change_password(session: AsyncSession, *, user: User, current_password: str, new_password: str) -> None:
    if not verify_password(current_password, user.password_hash):
        raise AppError(code="wrong_password", message="Current password is incorrect.", status_code=400)
    if verify_password(new_password, user.password_hash):
        raise AppError(code="password_unchanged", message="Choose a different password.", status_code=422)
    user.password_hash = hash_password(new_password)
    # Every device must sign in again with the new password.
    await repository.revoke_all_refresh_sessions_for_user(session, user_id=user.id, revoked_at=utcnow())
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.password.change",
        target_type="user",
        target_id=str(user.id),
        payload={"email": user.email},
    )
    await session.commit()
