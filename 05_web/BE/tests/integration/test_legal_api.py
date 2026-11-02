import httpx

from app.main import app


async def test_legal_documents_are_public() -> None:
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        for name in ("privacy", "terms"):
            r = await client.get(f"/api/v1/legal/{name}")  # no Authorization header
            body = r.json()
            assert r.status_code == 200 and body["title"] and len(body["sections"]) >= 8
            assert "max-age" in r.headers["cache-control"]
        assert "Google" in (await client.get("/api/v1/legal/privacy")).text
        assert (await client.get("/api/v1/legal/other")).status_code == 404
