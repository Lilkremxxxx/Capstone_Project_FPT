"""Sign in with Google: authorization-code flow with PKCE and a signed, short-lived state cookie.

The id_token comes straight from Google's token endpoint over TLS in exchange for our client secret, so (per OIDC
core 3.1.3.7) its signature need not be re-verified; iss, aud, exp, nonce and email_verified are still checked.
A new Google account lands in an *active* dashboard account with the normal role, unless the verified email already
belongs to one.
"""

from __future__ import annotations

import base64
import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

import httpx
import jwt
from jwt import PyJWTError as JWTError
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.security import hash_password
from app.modules.admin.repository import create_audit_log
from app.modules.auth import mfa_service, repository
from app.modules.auth.models import Passkey
from app.modules.users.models import User

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
ISSUERS = ("accounts.google.com", "https://accounts.google.com")
COOKIE = "ld_oauth"
COOKIE_PATH = "/api/v1/auth/google"
STATE_TTL = timedelta(minutes=10)


class GoogleLoginError(Exception):
    """Carries the `error` code shown on the login page; never a message that helps an attacker."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True, slots=True)
class Identity:
    sub: str
    email: str
    name: str


def redirect_uri() -> str:
    settings = get_settings()
    return settings.google_redirect_uri or f"{settings.web_origin.rstrip('/')}{COOKIE_PATH}/callback"


def configured() -> bool:
    settings = get_settings()
    return bool(settings.google_client_id and settings.google_client_secret)


def start() -> tuple[str, str]:
    """Return (google_url, signed_state_cookie_value)."""
    settings = get_settings()
    state, nonce, verifier = (secrets.token_urlsafe(24) for _ in range(3))
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    cookie = jwt.encode(
        {"typ": "oauth", "state": state, "nonce": nonce, "verifier": verifier, "exp": datetime.now(UTC) + STATE_TTL},
        settings.secret_key,
        algorithm="HS256",
    )
    query = urlencode(
        {
            "client_id": settings.google_client_id,
            "redirect_uri": redirect_uri(),
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "prompt": "select_account",
        }
    )
    return f"{AUTH_URL}?{query}", cookie


async def exchange(*, code: str, state: str, cookie: str | None) -> Identity:
    settings = get_settings()
    try:
        saved = jwt.decode(cookie or "", settings.secret_key, algorithms=["HS256"])
    except JWTError as exc:
        raise GoogleLoginError("google_failed") from exc
    if saved.get("typ") != "oauth" or not secrets.compare_digest(str(saved.get("state")), state):
        raise GoogleLoginError("google_failed")
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                TOKEN_URL,
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": redirect_uri(),
                    "grant_type": "authorization_code",
                    "code_verifier": saved["verifier"],
                },
            )
    except httpx.HTTPError as exc:
        raise GoogleLoginError("google_failed") from exc
    if response.status_code != 200:
        raise GoogleLoginError("google_failed")
    claims = jwt.decode(response.json().get("id_token", ""), options={"verify_signature": False})
    if (
        claims.get("iss") not in ISSUERS
        or claims.get("aud") != settings.google_client_id
        or claims.get("exp", 0) < datetime.now(UTC).timestamp()
        or not secrets.compare_digest(str(claims.get("nonce")), str(saved["nonce"]))
        or not claims.get("sub")
        or not claims.get("email")
    ):
        raise GoogleLoginError("google_failed")
    if claims.get("email_verified") is not True:
        raise GoogleLoginError("google_unverified")
    email = str(claims["email"]).lower()
    return Identity(sub=str(claims["sub"]), email=email, name=str(claims.get("name") or email.split("@")[0])[:120])


async def resolve_user(session: AsyncSession, identity: Identity) -> User:
    """Find or create the dashboard user for a verified Google identity. Pending/disabled accounts stay locked out."""
    user = await _by_sub(session, identity.sub) or await repository.get_user_by_email(session, identity.email)
    created = user is None
    if user is None:
        role = await repository.get_role_by_slug(session, "normal")
        if role is None:
            raise AppError(code="default_role_missing", message="The default role is missing.", status_code=500)
        # a random password nobody knows: this account can only be entered through Google until a password is set
        user = await repository.create_user(
            session,
            email=identity.email,
            password_hash=hash_password(secrets.token_urlsafe(48)),
            full_name=identity.name,
        )
        await repository.assign_role(session, user_id=user.id, role_id=role.id)
    elif user.google_sub and user.google_sub != identity.sub:
        raise GoogleLoginError("google_failed")  # this email is linked to a different Google account
    elif user.google_sub is None and not user.email_verified:
        # Someone registered this address with a password but never proved they own it. Google just did, so the
        # rightful owner takes over: everything the squatter could sign in with or set up dies (password, sessions,
        # passkeys, TOTP and recovery codes), and the name is the Google one.
        user.password_hash = hash_password(secrets.token_urlsafe(48))
        user.full_name = identity.name
        await session.execute(delete(Passkey).where(Passkey.user_id == user.id))
        await mfa_service._clear(session, user)  # also revokes every refresh session
    user.google_sub, user.email_verified = identity.sub, True
    await create_audit_log(
        session,
        actor_user_id=user.id,
        event_type="auth.google.signup" if created else "auth.google.login",
        target_type="user",
        target_id=str(user.id),
        payload={"email": identity.email},
    )
    await session.flush()
    return user


async def _by_sub(session: AsyncSession, sub: str) -> User | None:
    from sqlalchemy import select

    return await session.scalar(select(User).where(User.google_sub == sub))
