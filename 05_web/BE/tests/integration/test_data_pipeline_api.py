"""Explorer and pipeline read real databases through read-only connections; nothing is written."""

import pytest

from app.core.config import get_settings
from tests.integration.conftest import _client

pytestmark = pytest.mark.skipif(not get_settings().reader_pg_password, reason="READER_PG_PASSWORD not set")


async def test_explorer_browse_and_console(people) -> None:
    member = await _client(people["member"])
    owner = await _client(people["owner"])

    r = await member.get("/api/v1/data/databases")
    assert r.status_code == 200 and sorted(d["name"] for d in r.json()) == ["fin_cap", "finstar_app"]

    assert (await member.get("/api/v1/data/databases/postgres/tables")).status_code == 404

    r = await member.get("/api/v1/data/databases/finstar_app/tables")
    assert r.status_code == 200 and not any(t["schema"] == "app" for t in r.json())
    r = await owner.get("/api/v1/data/databases/finstar_app/tables")
    assert any(t["schema"] == "app" and t["name"] == "users" for t in r.json())
    assert (await member.get("/api/v1/data/databases/finstar_app/tables/app/users")).status_code == 404

    r = await member.get("/api/v1/data/databases/fin_cap/tables/finstar/ohlcv_daily?limit=3")
    assert r.status_code == 200 and len(r.json()["rows"]) == 3 and r.json()["columns"][0]["name"] == "stock_id"

    r = await owner.get("/api/v1/data/databases/finstar_app/tables/app/users?limit=2")
    body = r.json()
    col = next(i for i, c in enumerate(body["columns"]) if c["name"] == "password_hash")
    assert body["columns"][col]["masked"] and all(row[col] == "••••••" for row in body["rows"] if row[col])

    assert (
        await member.post("/api/v1/data/console", json={"database": "fin_cap", "sql": "select 1"})
    ).status_code == 403
    r = await owner.post(
        "/api/v1/data/console",
        json={
            "database": "fin_cap",
            "sql": "select stock_id, close from finstar.ohlcv_daily order by date desc limit 2",
        },
    )
    assert r.status_code == 200 and r.json()["columns"] == ["stock_id", "close"] and len(r.json()["rows"]) == 2
    assert (
        await owner.post("/api/v1/data/console", json={"database": "fin_cap", "sql": "drop table finstar.ohlcv_daily"})
    ).status_code == 422
    # a write disguised as SELECT still dies on the read-only transaction / role
    r = await owner.post(
        "/api/v1/data/console",
        json={"database": "finstar_app", "sql": "select * from (delete from market.last_quotes returning 1) d"},
    )
    assert r.status_code == 422
    r = await owner.post("/api/v1/data/console", json={"database": "fin_cap", "sql": "select pg_sleep(12)"})
    assert r.status_code == 408


async def test_pipeline_status(people) -> None:
    client = await _client(people["member"])
    r = await client.get("/api/v1/pipeline/status")
    assert r.status_code == 200, r.text
    body = r.json()
    assert {"runs", "timers", "backups", "freshness"} <= body.keys()
    assert any(f["table"].startswith("finstar.ohlcv_daily") and f["latest"] for f in body["freshness"])
