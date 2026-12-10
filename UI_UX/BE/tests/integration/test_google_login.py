"""Google sign-in against a fake Google token endpoint. Throwaway @example.com users are removed afterwards."""

import time
import types
import uuid
from urllib.parse import parse_qs, urlparse

import httpx
import jwt
import pytest
from sqlalchemy import select, text

from app.core.config import get_settings
from app.core.security import hash_password, verify_password
from app.db.session import SessionLocal
from app.main import app
from app.modules.auth import google
from app.modules.auth.models import Role, UserRole
from app.modules.users.models import User

CLIENT_ID = "test-client.apps.googleusercontent.com"


@pytest.fixture
def cfg(monkeypatch):
    patched = get_settings().model_copy(update={"google_client_id": CLIENT_ID, "google_client_secret": "shh"})
    monkeypatch.setattr(google, "get_settings", lambda: patched)
    return patched


@pytest.fixture(autouse=True)
async def _cleanup():
    yield
    async with SessionLocal() as session:
        await session.execute(text("DELETE FROM app.users WHERE email LIKE 'goog-%@example.com'"))
        await session.commit()


def fake_google(monkeypatch, **overrides):
    """Make the token endpoint return an id_token for the nonce that /start put in the cookie."""
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        form = dict(pair.split("=", 1) for pair in request.content.decode().split("&"))
        seen["form"] = form
        claims = {
            "iss": "https://accounts.google.com",
            "aud": CLIENT_ID,
            "exp": int(time.time()) + 300,
            "nonce": seen["nonce"],
            "sub": seen.get("sub", "sub-1"),
            "email": seen["email"],
            "email_verified": True,
            "name": "Goog Person",
            **overrides,
        }
        return httpx.Response(
            200, json={"id_token": jwt.encode(claims, "unused-key-padded-to-32-bytes-ok!!", algorithm="HS256")}
        )

    real = httpx.AsyncClient
    shim = types.SimpleNamespace(  # only the google module sees the fake; the test's own client stays real
        AsyncClient=lambda **kw: real(transport=httpx.MockTransport(handler), **kw), HTTPError=httpx.HTTPError
    )
    monkeypatch.setattr(google, "httpx", shim)
    return seen


async def run_flow(monkeypatch, email, *, sub="sub-1", state_override=None, **overrides):
    seen = fake_google(monkeypatch, **overrides)
    seen.update(email=email, sub=sub)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        start = await client.get("/api/v1/auth/google/start")
        assert start.status_code == 303
        query = parse_qs(urlparse(start.headers["location"]).query)
        seen["nonce"] = query["nonce"][0]
        callback = await client.get(
            "/api/v1/auth/google/callback", params={"code": "abc", "state": state_override or query["state"][0]}
        )
    return start, query, callback


def email() -> str:
    return f"goog-{uuid.uuid4().hex[:8]}@example.com"


async def make_user(addr: str, status: str = "active", **extra) -> User:
    async with SessionLocal() as session:
        user = User(
            email=addr, password_hash=hash_password("Sup3r-secret-pass"), full_name="G", account_status=status, **extra
        )
        session.add(user)
        await session.flush()
        role = await session.scalar(select(Role).where(Role.slug == "normal"))
        session.add(UserRole(user_id=user.id, role_id=role.id))
        await session.commit()
        return user


async def test_start_builds_a_pkce_request_and_reports_missing_config(cfg, monkeypatch) -> None:
    start, query, _ = await run_flow(monkeypatch, email())
    assert query["client_id"] == [CLIENT_ID] and query["code_challenge_method"] == ["S256"]
    assert query["scope"] == ["openid email profile"]
    assert "ld_oauth=" in start.headers["set-cookie"] and "HttpOnly" in start.headers["set-cookie"]

    monkeypatch.setattr(google, "get_settings", lambda: get_settings().model_copy(update={"google_client_id": None}))
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/api/v1/auth/google/start")
    assert r.headers["location"] == "/login?error=google_not_configured"


async def test_new_google_user_lands_active(cfg, monkeypatch) -> None:
    addr = email()
    _, _, cb = await run_flow(monkeypatch, addr)
    assert cb.status_code == 303 and cb.headers["location"] == "/app#signed_in"
    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.email == addr))
    assert user.account_status == "active" and user.google_sub == "sub-1" and user.email_verified


async def test_active_user_gets_a_session_and_is_linked_by_verified_email(cfg, monkeypatch) -> None:
    addr = email()
    await make_user(addr)
    _, _, cb = await run_flow(monkeypatch, addr, sub="sub-link")
    assert cb.status_code == 303 and cb.headers["location"] == "/app#signed_in"
    assert "refresh_token=" in cb.headers["set-cookie"]
    # the PKCE verifier went to Google, and the secret was sent server-side
    async with SessionLocal() as session:
        assert (await session.scalar(select(User.google_sub).where(User.email == addr))) == "sub-link"


async def test_email_linked_to_another_google_account_is_refused(cfg, monkeypatch) -> None:
    addr = email()
    await make_user(addr, google_sub="someone-else")
    _, _, cb = await run_flow(monkeypatch, addr, sub="attacker")
    assert cb.headers["location"] == "/login?error=google_failed"


async def test_disabled_and_totp_users(cfg, monkeypatch) -> None:
    gone = email()
    await make_user(gone, status="disabled")
    assert (await run_flow(monkeypatch, gone))[2].headers["location"] == "/login?error=google_disabled"

    secured = email()
    await make_user(  # email already verified: this is the real owner, so the second step stays
        secured,
        email_verified=True,
        totp_enabled_at=__import__("datetime").datetime.now(__import__("datetime").UTC),
        totp_secret_enc="x",
    )
    location = (await run_flow(monkeypatch, secured, sub="sub-2"))[2].headers["location"]
    assert location.startswith("/login#mfa=") and "refresh_token" not in location


@pytest.mark.parametrize(
    "overrides",
    [{"aud": "someone-elses-client"}, {"iss": "https://evil.example"}, {"exp": 1}, {"nonce": "wrong"}],
)
async def test_bad_id_token_claims_are_rejected(cfg, monkeypatch, overrides) -> None:
    addr = email()
    _, _, cb = await run_flow(monkeypatch, addr, **overrides)
    assert cb.headers["location"] == "/login?error=google_failed"
    async with SessionLocal() as session:
        assert await session.scalar(select(User).where(User.email == addr)) is None  # nothing was created


async def test_unverified_email_and_forged_state(cfg, monkeypatch) -> None:
    assert (await run_flow(monkeypatch, email(), email_verified=False))[2].headers["location"] == (
        "/login?error=google_unverified"
    )
    assert (await run_flow(monkeypatch, email(), state_override="forged"))[2].headers["location"] == (
        "/login?error=google_failed"
    )


async def test_linking_google_takes_over_an_unverified_squatter_account(cfg, monkeypatch) -> None:
    squatted, verified = email(), email()
    await make_user(squatted)  # registered with a password, email never verified
    await make_user(verified, email_verified=True)
    await run_flow(monkeypatch, squatted, sub="sub-owner-1")
    await run_flow(monkeypatch, verified, sub="sub-owner-2")
    async with SessionLocal() as session:
        for addr, expect_same in ((squatted, False), (verified, True)):
            user = await session.scalar(select(User).where(User.email == addr))
            assert verify_password("Sup3r-secret-pass", user.password_hash) is expect_same


async def test_takeover_also_wipes_the_squatters_passkeys_totp_and_name(cfg, monkeypatch) -> None:
    from datetime import UTC, datetime

    from sqlalchemy import func

    from app.modules.auth.models import Passkey, RecoveryCode

    addr = email()
    user = await make_user(addr, totp_enabled_at=datetime.now(UTC), totp_secret_enc="x")
    async with SessionLocal() as session:
        cred = b"squat-" + uuid.uuid4().bytes
        session.add(Passkey(user_id=user.id, credential_id=cred, public_key=b"k", name="evil"))
        session.add(RecoveryCode(user_id=user.id, code_hash=uuid.uuid4().hex))
        await session.commit()
    _, _, cb = await run_flow(monkeypatch, addr, sub="sub-real-owner")
    assert cb.headers["location"] == "/app#signed_in"  # nothing left to ask a second step for
    async with SessionLocal() as session:
        fresh = await session.scalar(select(User).where(User.email == addr))
        assert fresh.full_name == "Goog Person" and fresh.email_verified and not fresh.totp_enabled
        for model in (Passkey, RecoveryCode):
            assert await session.scalar(select(func.count()).select_from(model).where(model.user_id == user.id)) == 0


async def test_takeover_ends_the_squatters_access_token_immediately(cfg, monkeypatch) -> None:
    addr = email()
    await make_user(addr)  # the squatter registered the owner address with a password
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as squatter:
        login = await squatter.post("/api/v1/auth/login", json={"email": addr, "password": "Sup3r-secret-pass"})
        squatter.headers["authorization"] = f"Bearer {login.json()['access_token']}"
        assert (await squatter.get("/api/v1/auth/me")).status_code == 200
        _, _, cb = await run_flow(monkeypatch, addr, sub="sub-real-owner-2")  # the real owner signs in with Google
        assert cb.headers["location"] == "/app#signed_in"
        assert (await squatter.get("/api/v1/auth/me")).status_code == 401
        assert (await squatter.post("/api/v1/auth/passkeys/register/options")).status_code == 401
        assert (await squatter.post("/api/v1/auth/refresh")).status_code == 401
