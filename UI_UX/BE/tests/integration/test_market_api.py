"""Reads the real fin_cap through the read-only role (safe: SELECT only)."""

import httpx
import pytest

from app.core.config import get_settings
from app.main import app
from tests.integration.conftest import _client

pytestmark = pytest.mark.skipif(not get_settings().fincap_database_url, reason="FINCAP_DATABASE_URL not set")


async def test_overview_and_detail(people) -> None:
    client = await _client(people["member"])
    r = await client.get("/api/v1/market/overview")
    assert r.status_code == 200, r.text
    body = r.json()
    assert len(body["stocks"]) == 48 and body["as_of"]
    assert len(body["sectors"]) == 10

    r = await client.get("/api/v1/market/ohlcv/FPT?interval=1W&limit=10")
    assert r.status_code == 200 and len(r.json()["bars"]) == 10

    r = await client.get("/api/v1/market/stocks/FPT")
    assert r.status_code == 200 and r.json()["daily"]["close"] > 0

    r = await client.get("/api/v1/market/quotes")
    assert r.status_code == 200 and "quotes" in r.json()

    r = await client.get("/api/v1/market/ohlcv/XXX")
    assert r.status_code == 404

    flow = (await client.get("/api/v1/market/foreign-flow?weeks=8")).json()
    assert len(flow) == 8 and flow[0]["week"] < flow[-1]["week"]

    daily = (await client.get("/api/v1/market/foreign-flow/daily?days=10")).json()
    assert len(daily) == 10 and daily[0]["date"] < daily[-1]["date"]
    assert daily[-1]["cum"] - daily[-2]["cum"] == daily[-1]["net"]  # running total adds today's net

    idx = (await client.get("/api/v1/market/ohlcv/FPT?interval=1D&limit=30&with_index=true")).json()["index"]
    assert len(idx) > 0 and idx[0]["t"] <= idx[-1]["t"]
    assert (await client.get("/api/v1/market/events?limit=3")).json()[0]["name"]
    news = (await client.get("/api/v1/market/stocks/FPT")).json()["archive"][0]
    sim = (await client.get(f"/api/v1/market/news/{news['id']}/similar?limit=3")).json()
    assert len(sim) == 3 and sim[0]["similarity"] >= sim[-1]["similarity"] and all(s["id"] != news["id"] for s in sim)

    r = await client.patch("/api/v1/users/me/preferences", json={"watchlist": ["fpt", "XXX"]})
    assert r.status_code == 422
    r = await client.patch("/api/v1/users/me/preferences", json={"watchlist": ["fpt", "hpg"]})
    assert r.status_code == 200 and r.json()["watchlist"] == ["FPT", "HPG"]


async def test_market_requires_login() -> None:
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/api/v1/market/overview")
        assert r.status_code == 401


async def test_chart_length_is_capped_for_users_without_ops_read(people, monkeypatch) -> None:
    from sqlalchemy import text

    from app.db.session import SessionLocal
    from app.modules.market import service
    from tests.integration.conftest import _make_user

    seen: dict[str, int] = {}

    async def fake(session, fincap, symbol, interval, limit, with_index):
        seen[interval] = limit
        return {"symbol": symbol, "interval": interval, "bars": []}

    monkeypatch.setattr(service, "ohlcv", fake)
    normal_user = await _make_user("plain", "normal")
    try:
        normal = await _client(normal_user)
        await normal.get("/api/v1/market/ohlcv/FPT?interval=1D&limit=2000")
        await normal.get("/api/v1/market/ohlcv/FPT?interval=1W&limit=2000")
        assert seen == {"1D": 500, "1W": 260}
        await normal.aclose()
        member = await _client(people["member"])  # teammate has ops:read: not capped
        await member.get("/api/v1/market/ohlcv/FPT?interval=1D&limit=2000")
        assert seen["1D"] == 2000
        await member.aclose()
    finally:
        async with SessionLocal() as session:
            await session.execute(text("DELETE FROM app.users WHERE id = :i"), {"i": normal_user.id})
            await session.commit()
