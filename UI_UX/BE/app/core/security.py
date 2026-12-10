from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from jwt import PyJWTError as JWTError
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.exceptions import AppError

password_hash = PasswordHash.recommended()


def utcnow() -> datetime:
    return datetime.now(UTC)


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, password_hash_value: str) -> bool:
    return password_hash.verify(password, password_hash_value)


def create_access_token(
    *, subject: str, permissions: list[str], sid: str | None = None, auth_time: int | None = None
) -> str:
    settings = get_settings()
    expires_at = utcnow() + timedelta(minutes=settings.access_token_ttl_minutes)
    payload = {"sub": subject, "permissions": permissions, "iat": utcnow(), "exp": expires_at, "typ": "access"}
    if sid:  # the refresh session this token belongs to; auth_time is when the user really signed in
        payload |= {"sid": sid, "auth_time": auth_time}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    except JWTError as exc:
        raise AppError(code="invalid_token", message="Access token is invalid.", status_code=401) from exc
    if payload.get("typ") != "access":
        raise AppError(code="invalid_token", message="Access token is invalid.", status_code=401)
    return payload


def new_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


MFA_TOKEN_TTL_SECONDS = 300


def create_mfa_token(*, subject: str) -> str:
    """Short-lived proof that the password was right; only /auth/login/mfa accepts it."""
    expires_at = utcnow() + timedelta(seconds=MFA_TOKEN_TTL_SECONDS)
    return jwt.encode({"sub": subject, "typ": "mfa", "exp": expires_at}, get_settings().secret_key, algorithm="HS256")


def decode_mfa_token(token: str) -> str:
    try:
        payload = jwt.decode(token, get_settings().secret_key, algorithms=["HS256"])
    except JWTError as exc:
        raise AppError(code="mfa_token_invalid", message="Sign-in step expired. Start again.", status_code=401) from exc
    if payload.get("typ") != "mfa" or not payload.get("sub"):
        raise AppError(code="mfa_token_invalid", message="Sign-in step expired. Start again.", status_code=401)
    return str(payload["sub"])


AGENT_TOKEN_TTL_SECONDS = 600


def create_agent_token(*, user_id: str, run_id: str) -> str:
    """Per-run credential handed to the agent's MCP tools. Only /agent/tools accepts it: it is not an access token."""
    expires_at = utcnow() + timedelta(seconds=AGENT_TOKEN_TTL_SECONDS)
    claims = {"sub": user_id, "run": run_id, "typ": "agent", "exp": expires_at}
    return jwt.encode(claims, get_settings().secret_key, algorithm="HS256")


def decode_agent_token(token: str) -> tuple[str, str]:
    """Return (user_id, run_id)."""
    try:
        payload = jwt.decode(token, get_settings().secret_key, algorithms=["HS256"])
    except JWTError as exc:
        raise AppError(code="agent_token_invalid", message="The agent session expired.", status_code=401) from exc
    if payload.get("typ") != "agent" or not payload.get("sub") or not payload.get("run"):
        raise AppError(code="agent_token_invalid", message="The agent session expired.", status_code=401)
    return str(payload["sub"]), str(payload["run"])
