import uuid

import httpx
from sqlalchemy import select, text

from app.db.session import SessionLocal
from app.main import app
from app.modules.notifications import service, telegram
from app.modules.notifications.models import Notification
from app.modules.notifications.service import notify
from tests.integration.conftest import PASSWORD, _client


async def count(user_id) -> int:
    async with SessionLocal() as session:
        return len((await session.scalars(select(Notification).where(Notification.user_id == user_id))).all())


async def test_cooldown_dedupes_and_only_recipients_get_rows(people) -> None:  # noqa: F811
    key = f"t-{uuid.uuid4().hex}"
    ids = [people["owner"].id, people["co"].id]
    async with SessionLocal() as session:
        made = await notify(
            session,
            kind="service.failed",
            severity="critical",
            title="x@example.com down",
            dedupe_key=key,
            recipients=ids,
        )
        again = await notify(
            session,
            kind="service.failed",
            severity="critical",
            title="x@example.com down",
            dedupe_key=key,
            recipients=ids,
        )
    assert (made, again) == (2, 0)
    assert await count(people["owner"].id) == 1 and await count(people["member"].id) == 0
    assert len(telegram.sent_messages) == 1  # one Telegram ping for two recipients, none for the duplicate


async def test_list_read_and_privacy(people) -> None:  # noqa: F811
    async with SessionLocal() as session:
        await notify(
            session, kind="security.signup", severity="info", title="a@example.com", recipients=[people["owner"].id]
        )
        await notify(
            session, kind="security.signup", severity="info", title="b@example.com", recipients=[people["co"].id]
        )
    owner, co = await _client(people["owner"]), await _client(people["co"])
    listed = (await owner.get("/api/v1/notifications")).json()
    assert listed["unread"] == 1 and [n["title"] for n in listed["items"]] == ["a@example.com"]

    foreign = (await co.get("/api/v1/notifications")).json()["items"][0]["id"]
    assert (await owner.post(f"/api/v1/notifications/{foreign}/read")).status_code == 204  # silently a no-op
    assert (await co.get("/api/v1/notifications")).json()["unread"] == 1  # still unread for its owner

    assert (await owner.post("/api/v1/notifications/read-all")).status_code == 204
    after = (await owner.get("/api/v1/notifications", params={"unread_only": True})).json()
    assert after["unread"] == 0 and after["items"] == []


async def test_muted_category_and_telegram_flag(people) -> None:  # noqa: F811
    owner = await _client(people["owner"])
    saved = await owner.put("/api/v1/notifications/settings", json={"muted": ["container"], "telegram": False})
    assert saved.status_code == 200 and saved.json()["muted"] == ["container"]
    async with SessionLocal() as session:
        muted = await notify(
            session, kind="container.down", severity="critical", title="c@example.com", recipients=[people["owner"].id]
        )
        shown = await notify(
            session, kind="service.failed", severity="critical", title="d@example.com", recipients=[people["owner"].id]
        )
    assert (muted, shown) == (0, 1)
    assert telegram.sent_messages == []  # telegram switched off for the only recipient

    bad = await owner.put("/api/v1/notifications/settings", json={"muted": ["nonsense"], "telegram": True})
    assert bad.status_code == 422


async def test_test_endpoint_is_owner_only(people) -> None:  # noqa: F811
    co, owner = await _client(people["co"]), await _client(people["owner"])
    assert (await co.post("/api/v1/notifications/test")).status_code == 403
    assert (await owner.post("/api/v1/notifications/test")).status_code == 202


async def test_signup_and_failed_logins_raise_alerts(people, monkeypatch) -> None:  # noqa: F811
    monkeypatch.setattr(service, "_failed", {})
    addr = f"notif-{uuid.uuid4().hex[:8]}@example.com"
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        reg = await client.post(
            "/api/v1/auth/register", json={"email": addr, "password": PASSWORD + "x", "full_name": "N"}
        )
        assert reg.status_code == 202
        for _ in range(5):
            await client.post("/api/v1/auth/login", json={"email": addr, "password": "wrong-password-123"})
    owner = await _client(people["owner"])
    titles = [n["title"] for n in (await owner.get("/api/v1/notifications", params={"limit": 50})).json()["items"]]
    assert any("Đăng ký mới chờ duyệt" in t and addr in t for t in titles)
    assert any("Nhiều lần đăng nhập sai" in t and addr in t for t in titles)
    async with SessionLocal() as session:
        await session.execute(text("DELETE FROM app.users WHERE email = :e"), {"e": addr})
        await session.commit()
