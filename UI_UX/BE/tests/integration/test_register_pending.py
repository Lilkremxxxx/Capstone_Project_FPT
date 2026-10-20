"""Needs the real finstar_app database (DATABASE_URL); removes the user it creates."""

import uuid

import httpx
from sqlalchemy import text

from app.db.session import SessionLocal
from app.main import app


async def test_register_is_pending_and_cannot_login() -> None:
    email = f"pending-{uuid.uuid4().hex[:8]}@example.com"
    password = "Sup3r-secret-pass"
    body = {"email": email, "password": password, "full_name": "Pending"}
    transport = httpx.ASGITransport(app=app)
    try:
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            reg = await client.post("/api/v1/auth/register", json=body)
            assert reg.status_code == 202
            assert reg.json()["status"] == "pending"
            assert "access_token" not in reg.json()

            login = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
            assert login.status_code == 403
            assert login.json()["error"]["code"] == "account_pending"

            dup = await client.post("/api/v1/auth/register", json=body)
            assert dup.status_code == 409
    finally:
        async with SessionLocal() as session:
            await session.execute(text("DELETE FROM app.users WHERE email = :email"), {"email": email})
            await session.commit()


async def test_logout_returns_204_and_clears_cookie() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/auth/logout")
        assert response.status_code == 204
        assert "refresh_token" in response.headers.get("set-cookie", "")
