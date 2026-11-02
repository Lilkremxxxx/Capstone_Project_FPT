"""TOTP (RFC 6238) helpers: secret encryption, code checks with replay protection, recovery codes, QR rendering."""

from __future__ import annotations

import base64
import hashlib
import hmac
import io
import re
import secrets
import time

import pyotp
import segno
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import get_settings

RECOVERY_CODE_COUNT = 8
_CODE_RE = re.compile(r"^\d{6}\Z")


def _fernet() -> Fernet:
    # Derived from SECRET_KEY so the TOTP secrets are unreadable from a DB dump alone.
    digest = hashlib.sha256(b"finstar-console:totp:" + get_settings().secret_key.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(secret: str) -> str:
    return _fernet().encrypt(secret.encode()).decode()


def decrypt_secret(token: str) -> str | None:
    try:
        return _fernet().decrypt(token.encode()).decode()
    except InvalidToken:
        return None


def new_secret() -> str:
    return pyotp.random_base32()


def provisioning_uri(secret: str, email: str) -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name=get_settings().mfa_issuer)


def qr_svg(uri: str) -> str:
    buffer = io.BytesIO()
    segno.make(uri, error="m").save(buffer, kind="svg", scale=6, border=2, dark="#000", light="#fff", xmldecl=False)
    return buffer.getvalue().decode()


def verify_code(secret: str, code: str, *, last_counter: int | None, now: float | None = None) -> int | None:
    """Return the accepted time-step counter, or None. Allows one step of clock drift either way and refuses any
    step at or before `last_counter`, so a code that was already used (or an older one) cannot be replayed."""
    code = code.strip().replace(" ", "")
    if not _CODE_RE.match(code):
        return None
    totp = pyotp.TOTP(secret)
    current = int((now if now is not None else time.time()) // totp.interval)
    for counter in (current - 1, current, current + 1):
        if last_counter is not None and counter <= last_counter:
            continue
        if hmac.compare_digest(totp.at(counter * totp.interval), code):
            return counter
    return None


def generate_recovery_codes() -> list[str]:
    codes = []
    for _ in range(RECOVERY_CODE_COUNT):
        raw = base64.b32encode(secrets.token_bytes(7)).decode().lower().rstrip("=")[:10]
        codes.append(f"{raw[:5]}-{raw[5:]}")
    return codes


def normalize_recovery_code(code: str) -> str:
    cleaned = re.sub(r"[^a-z2-7]", "", code.lower())
    return f"{cleaned[:5]}-{cleaned[5:10]}"


def hash_recovery_code(code: str) -> str:
    # Keyed with SECRET_KEY: the codes have ~50 bits of entropy, so a plain hash would be brute-forceable offline.
    key = get_settings().secret_key.encode()
    return hmac.new(key, normalize_recovery_code(code).encode(), hashlib.sha256).hexdigest()
