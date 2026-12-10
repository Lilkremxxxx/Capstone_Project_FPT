"""Permissions from the DB, refresh rotation, re-auth for persistence actions, per-email login limit."""

import asyncio
import time
from datetime import UTC, datetime, timedelta

import httpx
import jwt
import pyotp
from sqlalchemy import select, text, update

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.main import app
from app.modules.auth.models import RefreshSession, Role, UserRole
from app.modules.notifications import telegram
from tests.integration.conftest import PASSWORD
from tests.integration.test_mfa_flow import _auth, _client, _login, _signed_in
from tests.integration.test_passkeys import SoftAuthenticator

COOKIE = get_settings().cookie_name
REFRESH = "/api/v1/auth/refresh"
ALERT = "bị dùng lại"


async def _stale_client(user) -> httpx.AsyncClient:
    """Signed in 10 minutes ago, then refreshed: the token is new but the sign-in is not."""
    client = _client()
    await _login(client, user)
    async with SessionLocal() as session:
        await session.execute(
            update(RefreshSession)
            .where(RefreshSession.user_id == user.id)
            .values(auth_time=datetime.now(UTC) - timedelta(minutes=10))
        )
        await session.commit()
    refreshed = await client.post(REFRESH)
    assert refreshed.status_code == 200, refreshed.text
    _auth(client, refreshed.json()["access_token"])
    return client


def _cookie_client(cookie: str) -> httpx.AsyncClient:
    client = _client()
    client.cookies.set(COOKIE, cookie)
    return client


async def test_demoted_co_admin_loses_access_with_the_same_token(people) -> None:
    co = await _signed_in(people["co"])
    assert (await co.get("/api/v1/admin/stats")).status_code != 403  # may be the mfa gate, not a permission denial
    async with SessionLocal() as session:  # demote straight in the DB: the token still says co_admin
        normal = await session.scalar(select(Role).where(Role.slug == "normal"))
        row = await session.scalar(select(UserRole).where(UserRole.user_id == people["co"].id))
        row.role_id = normal.id
        await session.commit()
    denied = await co.get("/api/v1/admin/stats")
    assert denied.status_code == 403 and denied.json()["error"]["code"] in {"permission_denied", "mfa_setup_required"}
    me = await co.get("/api/v1/auth/me")
    assert "admin:read" not in me.json()["permissions"]
    await co.aclose()


async def test_role_change_through_admin_api_revokes_refresh_sessions(people) -> None:
    owner = await _signed_in(people["owner"])
    async with _client() as victim:
        await _login(victim, people["member"])
        assert (await victim.post(REFRESH)).status_code == 200
        changed = await owner.patch(f"/api/v1/admin/users/{people['member'].id}", json={"role": "co_admin"})
        assert changed.status_code == 200, changed.text
        assert (await victim.post(REFRESH)).status_code == 401
    await owner.aclose()


async def test_two_tabs_refreshing_at_once_keep_the_winner_and_raise_no_alert(people) -> None:
    async with _client() as first:
        await _login(first, people["member"])
        second = _cookie_client(first.cookies.get(COOKIE))
        results = await asyncio.gather(first.post(REFRESH), second.post(REFRESH))
        assert sorted(r.status_code for r in results) == [200, 401]
        winner = first if results[0].status_code == 200 else second
        assert (await winner.post(REFRESH)).status_code == 200  # the rotated cookie is still good
        assert not [m for m in telegram.sent_messages if ALERT in m]
        await second.aclose()


async def test_old_cookie_after_a_password_change_does_not_end_the_new_session(people) -> None:
    async with _client() as old_device:
        _auth(old_device, (await _login(old_device, people["member"]))["access_token"])
        old_cookie = old_device.cookies.get(COOKIE)
        changed = await old_device.post(
            "/api/v1/auth/change-password", json={"current_password": PASSWORD, "new_password": "An0ther-secret-pass"}
        )
        assert changed.status_code == 204
        async with _client() as fresh:
            login = await fresh.post(
                "/api/v1/auth/login", json={"email": people["member"].email, "password": "An0ther-secret-pass"}
            )
            assert login.status_code == 200
            async with _cookie_client(old_cookie) as stale:
                assert (await stale.post(REFRESH)).status_code == 401
            assert (await fresh.post(REFRESH)).status_code == 200  # nobody was logged out by the stale cookie
    assert not [m for m in telegram.sent_messages if ALERT in m]


async def test_replaying_a_rotated_token_after_the_grace_window_revokes_the_family(people) -> None:
    async with _client() as client:
        await _login(client, people["member"])
        token_a = client.cookies.get(COOKIE)
        assert (await client.post(REFRESH)).status_code == 200  # A -> B
        token_b = client.cookies.get(COOKIE)
        async with _cookie_client(token_a) as thief:
            assert (await thief.post(REFRESH)).status_code == 401  # inside the grace window: plain 401
        assert not [m for m in telegram.sent_messages if ALERT in m]
        async with SessionLocal() as session:  # pretend the rotation happened a minute ago
            await session.execute(
                text("UPDATE app.refresh_sessions SET replaced_at = replaced_at - interval '60 s' WHERE user_id = :u"),
                {"u": people["member"].id},
            )
            await session.commit()
        async with _cookie_client(token_a) as thief:
            assert (await thief.post(REFRESH)).status_code == 401
        async with _cookie_client(token_b) as other:
            assert (await other.post(REFRESH)).status_code == 401  # B died with the family
        assert [m for m in telegram.sent_messages if ALERT in m]


async def test_logout_ends_the_access_token_at_once(people) -> None:
    client = await _signed_in(people["member"])
    assert (await client.get("/api/v1/auth/me")).status_code == 200
    assert (await client.post("/api/v1/auth/logout")).status_code == 204
    assert (await client.get("/api/v1/auth/me")).status_code == 401
    await client.aclose()


async def test_token_without_sid_works_for_reads_but_is_never_fresh(people) -> None:
    now = int(time.time())
    claims = {"sub": str(people["member"].id), "permissions": [], "iat": now, "exp": now + 600, "typ": "access"}
    client = _client()
    _auth(client, jwt.encode(claims, get_settings().secret_key, algorithm="HS256"))
    assert (await client.get("/api/v1/auth/me")).status_code == 200
    assert (await client.post("/api/v1/auth/mfa/setup")).json()["error"]["code"] == "reauth_required"
    await client.aclose()


async def test_refreshing_does_not_make_a_sign_in_fresh(people) -> None:
    client = await _stale_client(people["member"])
    denied = await client.post("/api/v1/auth/mfa/setup")
    assert denied.status_code == 403 and denied.json()["error"]["code"] == "reauth_required"
    await client.aclose()


async def test_stale_token_needs_proof_to_start_totp(people) -> None:
    client = await _stale_client(people["member"])
    assert (await client.post("/api/v1/auth/mfa/setup")).json()["error"]["code"] == "reauth_required"
    wrong = await client.post("/api/v1/auth/mfa/setup", json={"password": "not-the-password"})
    assert wrong.status_code == 403
    ok = await client.post("/api/v1/auth/mfa/setup", json={"password": PASSWORD})
    assert ok.status_code == 200, ok.text
    code = pyotp.TOTP(ok.json()["secret"]).now()
    assert (await client.post("/api/v1/auth/mfa/enable", json={"code": code})).status_code == 403
    done = await client.post("/api/v1/auth/mfa/enable", json={"code": code, "password": PASSWORD})
    assert done.status_code == 200, done.text
    await client.aclose()


async def test_bare_probes_do_not_spend_the_reauth_budget(people) -> None:
    client = await _stale_client(people["member"])
    for _ in range(9):  # more than the 8 password attempts, under the route limit of 10
        assert (await client.post("/api/v1/auth/mfa/setup")).status_code == 403
    assert (await client.post("/api/v1/auth/mfa/setup", json={"password": PASSWORD})).status_code == 200
    await client.aclose()


async def test_fresh_token_needs_no_proof_for_setup(people) -> None:
    client = await _signed_in(people["member"])
    assert (await client.post("/api/v1/auth/mfa/setup")).status_code == 200
    await client.aclose()


async def test_stale_token_needs_proof_before_the_passkey_ceremony_and_to_remove(people) -> None:
    device = SoftAuthenticator()
    client = await _stale_client(people["member"])
    opts = "/api/v1/auth/passkeys/register/options"
    denied = await client.post(opts)  # refused before any device prompt could happen
    assert denied.status_code == 403 and denied.json()["error"]["code"] == "reauth_required"
    begun = await client.post(opts, json={"password": PASSWORD})
    assert begun.status_code == 200, begun.text
    body = {"state": begun.json()["state"], "credential": device.create(begun.json()["options"]), "name": "Laptop"}
    added = await client.post("/api/v1/auth/passkeys/register", json=body)  # the state carries the re-auth mark
    assert added.status_code == 201, added.text
    again = await client.post("/api/v1/auth/passkeys/register", json=body)  # single use
    assert again.status_code == 400
    pid = added.json()["id"]
    assert (await client.delete(f"/api/v1/auth/passkeys/{pid}")).status_code == 403
    gone = await client.request("DELETE", f"/api/v1/auth/passkeys/{pid}", json={"password": PASSWORD})
    assert gone.status_code == 204
    await client.aclose()


async def test_ninth_failed_login_for_one_email_is_limited_across_ips(people) -> None:
    email = people["member"].email
    async with httpx.AsyncClient(base_url="http://t") as c:
        statuses = []
        for i in range(9):
            c._transport = httpx.ASGITransport(app=app, client=(f"10.0.1.{i}", 1))  # a new client IP every time
            r = await c.post("/api/v1/auth/login", json={"email": email, "password": "wrong"})
            statuses.append(r.status_code)
        assert statuses[:8] == [401] * 8 and statuses[8] == 429
        # a short password is a normal 401, not a 422 that would reveal the policy
        c._transport = httpx.ASGITransport(app=app, client=("10.0.2.1", 1))
        short = await c.post("/api/v1/auth/login", json={"email": "nobody@example.com", "password": "x"})
        assert short.status_code == 401


async def test_correct_login_after_seven_failures_still_works_and_resets_the_count(people) -> None:
    email = people["member"].email
    async with httpx.AsyncClient(base_url="http://t") as c:
        for i in range(7):
            c._transport = httpx.ASGITransport(app=app, client=(f"10.0.3.{i}", 1))
            assert (await c.post("/api/v1/auth/login", json={"email": email, "password": "wrong"})).status_code == 401
        c._transport = httpx.ASGITransport(app=app, client=("10.0.4.1", 1))
        assert (await c.post("/api/v1/auth/login", json={"email": email, "password": PASSWORD})).status_code == 200
        for i in range(7):  # the success cleared the counter: seven more failures are allowed again
            c._transport = httpx.ASGITransport(app=app, client=(f"10.0.5.{i}", 1))
            assert (await c.post("/api/v1/auth/login", json={"email": email, "password": "wrong"})).status_code == 401


async def test_replays_of_a_token_rotated_long_ago_do_not_keep_killing_new_sessions(people) -> None:
    async with _client() as client:
        await _login(client, people["member"])
        token_a = client.cookies.get(COOKIE)
        assert (await client.post(REFRESH)).status_code == 200  # A -> B
    async with SessionLocal() as session:  # the rotation happened two hours ago
        await session.execute(
            text("UPDATE app.refresh_sessions SET replaced_at = replaced_at - interval '2 hours' WHERE user_id = :u"),
            {"u": people["member"].id},
        )
        await session.commit()
    async with _cookie_client(token_a) as thief:
        assert (await thief.post(REFRESH)).status_code == 401  # the one real alarm: the family is revoked
    async with _client() as owner:  # the owner signs in again
        await _login(owner, people["member"])
        async with _cookie_client(token_a) as thief:
            assert (await thief.post(REFRESH)).status_code == 401  # a plain 401 now, no second alarm
        assert (await owner.post(REFRESH)).status_code == 200


async def test_parallel_wrong_logins_from_many_ips_are_capped_at_eight(people) -> None:
    email = people["member"].email

    async def attempt(i: int) -> int:
        transport = httpx.ASGITransport(app=app, client=(f"10.1.0.{i}", 1))
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as c:
            return (await c.post("/api/v1/auth/login", json={"email": email, "password": "wrong"})).status_code

    statuses = await asyncio.gather(*(attempt(i) for i in range(20)))
    assert statuses.count(401) <= 8 and statuses.count(429) >= 12
