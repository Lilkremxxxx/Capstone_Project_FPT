"""Passkeys (WebAuthn): sign in with the device's PIN, fingerprint or face instead of an email and password.

User verification is required on every use, so a passkey is possession plus PIN/biometric: it counts as two factors
and satisfies the admin 2FA rule on its own. The ceremony state (challenge) travels in a short-lived signed token and
is accepted once, so nothing is stored server side between the two steps.
"""

from __future__ import annotations

import json
import secrets
import time
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import urlparse
from uuid import UUID

import jwt
from fastapi import APIRouter, Body, Depends, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from webauthn import (
    base64url_to_bytes,
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers import bytes_to_base64url
from webauthn.helpers.exceptions import WebAuthnException
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    AuthenticatorTransport,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.rate_limit import rate_limit
from app.core.security import decode_mfa_token, utcnow
from app.db.session import get_session
from app.modules.admin.repository import create_audit_log
from app.modules.auth import repository
from app.modules.auth.mfa_service import check_second_factor, require_reauth
from app.modules.auth.models import Passkey
from app.modules.auth.permissions import get_current_principal
from app.modules.auth.router import _set_refresh_cookie
from app.modules.auth.schemas import AuthResponse, ReauthIn
from app.modules.auth.service import Principal, _issue_tokens

router = APIRouter()

STATE_TTL_SECONDS = 300
MAX_PASSKEYS = 10
_used_states: dict[str, float] = {}  # jti -> expiry; one backend process, so memory is enough


def _rp() -> tuple[str, str]:
    origin = get_settings().web_origin.rstrip("/")
    return urlparse(origin).hostname or "localhost", origin


def _expired() -> AppError:
    return AppError(code="passkey_state_invalid", message="The passkey step expired. Try again.", status_code=400)


def _sign_state(purpose: str, challenge: bytes, user_id: UUID | None = None, *, reauthed: bool = False) -> str:
    claims: dict[str, Any] = {
        "typ": f"webauthn-{purpose}",
        "ch": bytes_to_base64url(challenge),
        "jti": secrets.token_urlsafe(16),
        "exp": utcnow() + timedelta(seconds=STATE_TTL_SECONDS),
    }
    if user_id is not None:
        claims["sub"] = str(user_id)
    if reauthed:  # the user passed re-auth when this ceremony began; /register need not ask again
        claims["ra"] = True
    return jwt.encode(claims, get_settings().secret_key, algorithm="HS256")


def _state_claims(token: str, purpose: str, user_id: UUID | None = None) -> dict[str, Any]:
    """Decode a ceremony token without spending it: right purpose, right user, not used before."""
    try:
        claims = jwt.decode(token, get_settings().secret_key, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise _expired() from exc
    now = time.time()
    for jti, expiry in list(_used_states.items()):
        if expiry < now:
            del _used_states[jti]
    if claims.get("typ") != f"webauthn-{purpose}" or claims.get("jti") in _used_states:
        raise _expired()
    if user_id is not None and claims.get("sub") != str(user_id):
        raise _expired()
    return claims


def _take_state(token: str, purpose: str, user_id: UUID | None = None) -> bytes:
    """Decode and spend a ceremony token."""
    claims = _state_claims(token, purpose, user_id)
    _used_states[claims["jti"]] = float(claims["exp"])
    return base64url_to_bytes(claims["ch"])


def _transports(values: list[str]) -> list[AuthenticatorTransport]:
    known = {t.value for t in AuthenticatorTransport}
    return [AuthenticatorTransport(v) for v in values if v in known]


class PasskeyOut(BaseModel):
    id: UUID
    name: str
    created_at: datetime
    last_used_at: datetime | None


class OptionsOut(BaseModel):
    state: str
    options: dict[str, Any]


class RegisterIn(ReauthIn):
    state: str = Field(max_length=2048)
    credential: dict[str, Any]
    name: str = Field(default="Passkey", min_length=1, max_length=60)
    code: str | None = Field(default=None, max_length=10)
    recovery_code: str | None = Field(default=None, max_length=32)


class LoginIn(BaseModel):
    state: str = Field(max_length=2048)
    credential: dict[str, Any]


class RenameIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)


def _out(p: Passkey) -> PasskeyOut:
    return PasskeyOut(id=p.id, name=p.name, created_at=p.created_at, last_used_at=p.last_used_at)


async def _mine(session: AsyncSession, user_id: UUID) -> list[Passkey]:
    query = select(Passkey).where(Passkey.user_id == user_id).order_by(Passkey.created_at)
    return list((await session.scalars(query)).all())


async def _own(session: AsyncSession, principal: Principal, passkey_id: UUID) -> Passkey:
    passkey = await session.get(Passkey, passkey_id)
    if passkey is None or passkey.user_id != principal.user.id:
        raise AppError(code="passkey_not_found", message="Passkey was not found.", status_code=404)
    return passkey


@router.get("", response_model=list[PasskeyOut])
async def list_passkeys(
    principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> list[PasskeyOut]:
    return [_out(p) for p in await _mine(session, principal.user.id)]


@router.post("/register/options", response_model=OptionsOut)
async def register_options(
    proof: ReauthIn | None = None,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> OptionsOut:
    user = principal.user
    await require_reauth(session, principal, proof)  # before the device ceremony, so no orphan passkey is made
    existing = await _mine(session, user.id)
    if len(existing) >= MAX_PASSKEYS:
        raise AppError(code="passkey_limit", message="Too many passkeys on this account.", status_code=409)
    rp_id, _ = _rp()
    options = generate_registration_options(
        rp_id=rp_id,
        rp_name=get_settings().app_name,
        user_id=user.id.bytes,
        user_name=user.email,
        user_display_name=user.full_name,
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.REQUIRED,  # discoverable: sign in without typing the email
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
        exclude_credentials=[
            PublicKeyCredentialDescriptor(id=p.credential_id, transports=_transports(p.transports)) for p in existing
        ],
    )
    state = _sign_state("register", options.challenge, user.id, reauthed=True)
    return OptionsOut(state=state, options=json.loads(options_to_json(options)))


@router.post("/register", response_model=PasskeyOut, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterIn,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> PasskeyOut:
    user = principal.user
    if not _state_claims(payload.state, "register", user.id).get("ra"):
        await require_reauth(session, principal, payload)
    challenge = _take_state(payload.state, "register", user.id)
    if user.totp_enabled:  # a stolen session alone must not be able to plant a lasting way in
        await check_second_factor(session, user, code=payload.code, recovery_code=payload.recovery_code)
    rp_id, origin = _rp()
    try:
        verified = verify_registration_response(
            credential=payload.credential,
            expected_challenge=challenge,
            expected_rp_id=rp_id,
            expected_origin=origin,
            require_user_verification=True,
        )
    except WebAuthnException as exc:
        raise AppError(code="passkey_invalid", message="The passkey could not be verified.", status_code=400) from exc
    transports = (payload.credential.get("response") or {}).get("transports") or []
    passkey = Passkey(
        user_id=user.id,
        credential_id=verified.credential_id,
        public_key=verified.credential_public_key,
        sign_count=verified.sign_count,
        transports=[t for t in transports if isinstance(t, str)][:8],
        name=payload.name.strip(),
    )
    session.add(passkey)
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.passkey.added",
        target_type="user",
        target_id=str(user.id),
        payload={"name": passkey.name},
    )
    await session.commit()
    return _out(passkey)


@router.patch("/{passkey_id}", response_model=PasskeyOut)
async def rename(
    passkey_id: UUID,
    payload: RenameIn,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> PasskeyOut:
    passkey = await _own(session, principal, passkey_id)
    passkey.name = payload.name.strip()
    await session.commit()
    return _out(passkey)


@router.delete("/{passkey_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(
    passkey_id: UUID,
    proof: ReauthIn | None = Body(default=None),
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await require_reauth(session, principal, proof)
    passkey = await _own(session, principal, passkey_id)
    await session.delete(passkey)
    await create_audit_log(
        session,
        actor_user_id=principal.user.id,
        event_type="auth.passkey.removed",
        target_type="user",
        target_id=str(principal.user.id),
        payload={"name": passkey.name},
    )
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


async def _own_options(session: AsyncSession, user_id: UUID, purpose: str) -> OptionsOut:
    """A challenge that only this user's own passkeys can answer."""
    mine = await _mine(session, user_id)
    if not mine:
        raise AppError(code="passkey_not_found", message="This account has no passkey.", status_code=404)
    rp_id, _ = _rp()
    options = generate_authentication_options(
        rp_id=rp_id,
        allow_credentials=[
            PublicKeyCredentialDescriptor(id=p.credential_id, transports=_transports(p.transports)) for p in mine
        ],
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    return OptionsOut(
        state=_sign_state(purpose, options.challenge, user_id), options=json.loads(options_to_json(options))
    )


@router.post("/reauth/options", response_model=OptionsOut)
async def reauth_options(
    principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> OptionsOut:
    """Confirm a destructive action with one of this user's own passkeys (instead of a TOTP code)."""
    return await _own_options(session, principal.user.id, "reauth")


class MfaOptionsIn(BaseModel):
    mfa_token: str = Field(min_length=10, max_length=2048)


@router.post(
    "/mfa/options",
    response_model=OptionsOut,
    dependencies=[Depends(rate_limit("auth_passkey", limit=20, window_seconds=60))],
)
async def mfa_options(payload: MfaOptionsIn, session: AsyncSession = Depends(get_session)) -> OptionsOut:
    """Second step after a password or Google: the mfa_token says who passed step one."""
    return await _own_options(session, UUID(decode_mfa_token(payload.mfa_token)), "mfa")


async def verify_reauth(
    session: AsyncSession, user_id: UUID, state: str, credential: dict[str, Any], *, purpose: str = "reauth"
) -> None:
    """A fresh PIN / biometric check with one of the user's passkeys; raises if it is not exactly that.
    purpose "reauth": confirming a destructive action; "mfa": the second step after a password or Google."""
    challenge = _take_state(state, purpose, user_id)
    passkey = await _verify_assertion(session, challenge, credential)
    if passkey.user_id != user_id:
        raise AppError(code="passkey_invalid", message="This passkey is not registered here.", status_code=401)


async def _verify_assertion(session: AsyncSession, challenge: bytes, credential: dict[str, Any]) -> Passkey:
    denied = AppError(code="passkey_invalid", message="This passkey is not registered here.", status_code=401)
    try:
        credential_id = base64url_to_bytes(str(credential.get("rawId") or credential.get("id") or ""))
    except ValueError as exc:
        raise denied from exc
    passkey = await session.scalar(select(Passkey).where(Passkey.credential_id == credential_id))
    if passkey is None:
        raise denied
    rp_id, origin = _rp()
    try:
        verified = verify_authentication_response(
            credential=credential,
            expected_challenge=challenge,
            expected_rp_id=rp_id,
            expected_origin=origin,
            credential_public_key=passkey.public_key,
            credential_current_sign_count=passkey.sign_count,
            require_user_verification=True,
        )
    except WebAuthnException as exc:
        raise denied from exc
    passkey.sign_count = verified.new_sign_count
    passkey.last_used_at = utcnow()
    return passkey


@router.post(
    "/login/options",
    response_model=OptionsOut,
    dependencies=[Depends(rate_limit("auth_passkey", limit=20, window_seconds=60))],
)
async def login_options() -> OptionsOut:
    rp_id, _ = _rp()
    options = generate_authentication_options(rp_id=rp_id, user_verification=UserVerificationRequirement.REQUIRED)
    return OptionsOut(state=_sign_state("login", options.challenge), options=json.loads(options_to_json(options)))


@router.post(
    "/login",
    response_model=AuthResponse,
    dependencies=[Depends(rate_limit("auth_passkey", limit=20, window_seconds=60))],
)
async def login(
    payload: LoginIn,
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> AuthResponse:
    passkey = await _verify_assertion(session, _take_state(payload.state, "login"), payload.credential)
    user = await repository.get_user_by_id(session, passkey.user_id)
    if user is None or user.account_status == "pending":
        raise AppError(code="account_pending", message="Your account is waiting for admin approval.", status_code=403)
    if not user.is_active:
        raise AppError(code="account_inactive", message="Your account is inactive.", status_code=403)
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.passkey.login",
        target_type="user",
        target_id=str(user.id),
        payload={"name": passkey.name},
    )
    auth_response, refresh_token = await _issue_tokens(
        session,
        user=user,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    await session.commit()
    _set_refresh_cookie(response, refresh_token)
    return auth_response
