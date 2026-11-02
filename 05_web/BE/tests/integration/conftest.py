import uuid

import httpx
import pytest
from sqlalchemy import select, text

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.main import app
from app.modules.auth.models import Role, UserRole
from app.modules.notifications import telegram
from app.modules.users.models import User

PASSWORD = "Sup3r-secret-pass"


async def _make_user(tag: str, role: str, *, superuser: bool = False) -> User:
    async with SessionLocal() as session:
        user = User(
            email=f"it-{tag}-{uuid.uuid4().hex[:6]}@example.com",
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


async def _client(user: User) -> httpx.AsyncClient:
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test", timeout=60)
    login = await client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    client.headers["authorization"] = f"Bearer {login.json()['access_token']}"
    return client


@pytest.fixture
async def people():
    """An owner, a co-admin and a teammate that exist only for one test."""
    users = {
        "owner": await _make_user("owner", "admin", superuser=True),
        "co": await _make_user("co", "co_admin"),
        "member": await _make_user("member", "teammate"),
    }
    yield users
    ids = [str(u.id) for u in users.values()]
    async with SessionLocal() as session:
        await session.execute(text("DELETE FROM app.users WHERE id = ANY(CAST(:ids AS uuid[]))"), {"ids": ids})
        await session.commit()


@pytest.fixture(autouse=True)
async def _no_real_alerts(monkeypatch):
    """Tests must never message Telegram, and alerts about throwaway users must not linger in the owner's bell."""
    sent: list[str] = []

    async def fake_send(message: str, **_: object) -> bool:
        sent.append(message)
        return True

    monkeypatch.setattr(telegram, "send", fake_send)
    monkeypatch.setattr(telegram, "sent_messages", sent, raising=False)
    yield
    async with SessionLocal() as session:
        await session.execute(
            text(
                "DELETE FROM app.notifications WHERE title LIKE '%@example.com%' "
                "OR body LIKE '%@example.com%' OR kind = 'security.test'"
            )
        )
        await session.commit()
