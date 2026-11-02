"""Needs the real finstar_app database (DATABASE_URL); removes the user it creates."""

import uuid

import httpx
from sqlalchemy import text

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.main import app
from app.modules.users.models import User


async def test_preferences_roundtrip_and_validation() -> None:
    email = f"prefs-{uuid.uuid4().hex[:8]}@example.com"
    password = "Sup3r-secret-pass"
    async with SessionLocal() as session:
        session.add(
            User(email=email, password_hash=hash_password(password), full_name="Prefs", account_status="active")
        )
        await session.commit()
    try:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            login = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
            assert login.status_code == 200
            assert login.json()["user"]["preferences"]["glass_alpha"] == 0.14
            headers = {"authorization": f"Bearer {login.json()['access_token']}"}

            bad = await client.patch("/api/v1/users/me/preferences", json={"glass_alpha": 5}, headers=headers)
            assert bad.status_code == 422

            ok = await client.patch(
                "/api/v1/users/me/preferences", json={"glass_alpha": 0.3, "theme": "dark"}, headers=headers
            )
            assert ok.status_code == 200
            assert ok.json()["glass_alpha"] == 0.3

            again = await client.patch("/api/v1/users/me/preferences", json={"glass_blur": 12}, headers=headers)
            assert again.json()["glass_alpha"] == 0.3  # earlier change survives a later partial patch
            assert again.json()["glass_blur"] == 12

            got = await client.get("/api/v1/users/me/preferences", headers=headers)
            assert got.json()["theme"] == "dark"
    finally:
        async with SessionLocal() as session:
            await session.execute(text("DELETE FROM app.users WHERE email = :email"), {"email": email})
            await session.commit()
