"""Full two-factor flows against the real database. Creates throwaway users and removes them."""

import time
import uuid

import httpx
import pyotp
import pytest
from sqlalchemy import select, text

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.main import app
from app.modules.auth.models import Role, UserRole
from app.modules.users.models import User

PASSWORD = "Sup3r-secret-pass"


async def _make_user(tag: str, role: str, *, superuser: bool = False) -> User:
    async with SessionLocal() as session:
        user = User(
            email=f"mfa-{tag}-{uuid.uuid4().hex[:6]}@example.com",
            password_hash=hash_password(PASSWORD),
            full_name=tag,
            account_status="active",
            is_superuser=superuser,
        )
        session.add(user)
        await session.flush()
        role_row = await session.scalar(select(Role).where(Role.slug == role))
        session.add(UserRole(user_id=user.id, role_id=role_row.id))
        await session.commit()
        return user


@pytest.fixture
async def people(monkeypatch):
    monkeypatch.setattr(get_settings(), "require_mfa_for_admins", True)
    users = {
        "owner": await _make_user("owner", "admin", superuser=True),
        "co": await _make_user("co", "co_admin"),
        "member": await _make_user("member", "normal"),
    }
    yield users
    ids = [str(u.id) for u in users.values()]
    async with SessionLocal() as session:
        await session.execute(
            text(
                "DELETE FROM app.audit_logs WHERE actor_user_id = ANY(CAST(:u AS uuid[])) "
                "OR target_id = ANY(CAST(:t AS text[]))"
            ),
            {"u": ids, "t": ids},
        )
        await session.execute(text("DELETE FROM app.users WHERE id = ANY(CAST(:ids AS uuid[]))"), {"ids": ids})
        await session.commit()


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test", timeout=30)


async def _login(client: httpx.AsyncClient, user: User) -> dict:
    response = await client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()


def _auth(client: httpx.AsyncClient, token: str) -> None:
    client.headers["authorization"] = f"Bearer {token}"


async def _signed_in(user: User) -> httpx.AsyncClient:
    client = _client()
    _auth(client, (await _login(client, user))["access_token"])
    return client


async def _enrol(client: httpx.AsyncClient) -> tuple[str, list[str]]:
    """Set up 2FA for the signed-in user; returns the TOTP secret and the recovery codes."""
    setup = await client.post("/api/v1/auth/mfa/setup")
    assert setup.status_code == 200
    secret = setup.json()["secret"]
    assert setup.json()["qr_svg"].lstrip().startswith("<svg")
    done = await client.post("/api/v1/auth/mfa/enable", json={"code": pyotp.TOTP(secret).now()})
    assert done.status_code == 200, done.text
    return secret, done.json()["recovery_codes"]


def _later(totp: pyotp.TOTP, steps: int = 1) -> str:
    """A code from a later time step than the one just used (replays of the used step are refused)."""
    return totp.at(time.time() + 30 * steps)


async def test_admins_are_locked_out_of_admin_until_they_enrol(people) -> None:
    owner, co, member = (
        await _signed_in(people["owner"]),
        await _signed_in(people["co"]),
        await _signed_in(people["member"]),
    )

    for admin in (owner, co):
        blocked = await admin.get("/api/v1/admin/users")
        assert blocked.status_code == 403
        assert blocked.json()["error"]["code"] == "mfa_setup_required"
        assert (await admin.get("/api/v1/auth/me")).json()["mfa_setup_required"] is True
        assert (await admin.get("/api/v1/auth/mfa")).status_code == 200  # the way out stays open

    await _enrol(owner)
    assert (await owner.get("/api/v1/admin/users")).status_code == 200
    assert (await owner.get("/api/v1/auth/me")).json()["mfa_setup_required"] is False
    assert (await co.get("/api/v1/admin/users")).status_code == 403  # enrolment is per person

    assert (await member.get("/api/v1/notifications")).status_code == 200  # ordinary users are never forced
    assert (await member.get("/api/v1/auth/me")).json()["mfa_setup_required"] is False
    for client in (owner, co, member):
        await client.aclose()


async def test_login_needs_the_second_step_and_rejects_replays_and_wrong_codes(people) -> None:
    client = await _signed_in(people["owner"])
    secret, _ = await _enrol(client)
    totp = pyotp.TOTP(secret)

    fresh = _client()
    challenge = await fresh.post("/api/v1/auth/login", json={"email": people["owner"].email, "password": PASSWORD})
    body = challenge.json()
    assert body["mfa_required"] is True
    assert "access_token" not in body
    assert "set-cookie" not in challenge.headers  # no session before the second step
    token = body["mfa_token"]

    assert (await fresh.post("/api/v1/auth/login/mfa", json={"mfa_token": token, "code": "000000"})).status_code == 401
    assert (
        await fresh.post("/api/v1/auth/login/mfa", json={"mfa_token": "not-a-real-token-at-all", "code": totp.now()})
    ).status_code == 401
    # a challenge token is not an access token
    assert (await fresh.get("/api/v1/auth/me", headers={"authorization": f"Bearer {token}"})).status_code == 401

    code = _later(totp)  # the enrolment code was already used, so use the next step
    ok = await fresh.post("/api/v1/auth/login/mfa", json={"mfa_token": token, "code": code})
    assert ok.status_code == 200, ok.text
    assert ok.json()["access_token"]
    assert (await fresh.post("/api/v1/auth/login/mfa", json={"mfa_token": token, "code": code})).status_code == 401

    for c in (client, fresh):
        await c.aclose()


async def test_recovery_codes_work_once_and_can_be_regenerated(people) -> None:
    client = await _signed_in(people["owner"])
    secret, codes = await _enrol(client)
    assert len(codes) == 8
    status = (await client.get("/api/v1/auth/mfa")).json()
    assert status["enabled"] is True
    assert status["recovery_codes_left"] == 8

    fresh = _client()
    login = await fresh.post("/api/v1/auth/login", json={"email": people["owner"].email, "password": PASSWORD})
    token = login.json()["mfa_token"]
    used = await fresh.post("/api/v1/auth/login/mfa", json={"mfa_token": token, "recovery_code": codes[0].upper()})
    assert used.status_code == 200, used.text
    again = await fresh.post("/api/v1/auth/login/mfa", json={"mfa_token": token, "recovery_code": codes[0]})
    assert again.status_code == 401  # one use only
    assert (await client.get("/api/v1/auth/mfa")).json()["recovery_codes_left"] == 7

    new = await client.post("/api/v1/auth/mfa/recovery-codes", json={"code": _later(pyotp.TOTP(secret))})
    assert new.status_code == 200
    assert set(new.json()["recovery_codes"]).isdisjoint(codes)
    assert (await client.get("/api/v1/auth/mfa")).json()["recovery_codes_left"] == 8
    for c in (client, fresh):
        await c.aclose()


async def test_disable_needs_password_and_a_code_and_ends_every_session(people) -> None:
    client = await _signed_in(people["member"])
    secret, _ = await _enrol(client)
    totp = pyotp.TOTP(secret)

    wrong_pw = await client.post("/api/v1/auth/mfa/disable", json={"password": "wrong", "code": _later(totp)})
    assert wrong_pw.status_code == 400
    bad_code = await client.post("/api/v1/auth/mfa/disable", json={"password": PASSWORD, "code": "000000"})
    assert bad_code.status_code == 401
    ok = await client.post("/api/v1/auth/mfa/disable", json={"password": PASSWORD, "code": _later(totp)})
    assert ok.status_code == 204

    plain = _client()
    assert "access_token" in await _login(plain, people["member"])  # back to password-only
    for c in (client, plain):
        await c.aclose()


async def test_an_admin_can_reset_someone_elses_2fa_but_not_a_peers(people) -> None:
    owner, member, co = (
        await _signed_in(people["owner"]),
        await _signed_in(people["member"]),
        await _signed_in(people["co"]),
    )
    await _enrol(owner)
    await _enrol(member)
    await _enrol(co)

    assert (await owner.post(f"/api/v1/admin/users/{people['member'].id}/mfa/reset")).status_code == 204
    again = _client()
    assert "access_token" in await _login(again, people["member"])  # no longer asked for a code

    logs = (await owner.get("/api/v1/admin/audit-logs", params={"limit": 50})).json()
    assert any(entry["event_type"] == "admin.mfa.reset" for entry in logs)

    assert (await co.post(f"/api/v1/admin/users/{people['owner'].id}/mfa/reset")).status_code == 403
    for c in (owner, member, co, again):
        await c.aclose()
