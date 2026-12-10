import pytest

from app.core.config import get_settings
from tests.integration.conftest import _client

pytestmark = pytest.mark.skipif(not get_settings().fincap_database_url, reason="FINCAP_DATABASE_URL not set")


async def test_ground_truth_and_window(people) -> None:
    c = await _client(people["member"])
    r = await c.get("/api/v1/predictions/dates?ticker=fpt&split=val&limit=3")
    assert r.status_code == 200 and len(r.json()) == 3 and r.json()[0]["split"] == "val"
    d = r.json()[0]["date"]
    r = await c.get(f"/api/v1/predictions/ground-truth?ticker=FPT&date={d}")
    body = r.json()
    assert (
        r.status_code == 200
        and body["explanation_vi"]
        and set(body["groups"]) == {"ohlcv", "market", "news", "bctc", "sector", "esg", "memory"}
    )
    assert body["label_direction"] in (-1, 0, 1)
    r = await c.get(f"/api/v1/predictions/window?ticker=FPT&date={d}&before=10&after=5")
    w = r.json()
    assert r.status_code == 200 and w["bars"][w["index"]]["t"] == d and len(w["bars"]) == 15
    assert (await c.get("/api/v1/predictions/ground-truth?ticker=FPT&date=1999-01-01")).status_code == 404
    assert (await c.get("/api/v1/predictions/dates?ticker=XXX")).status_code == 404


async def test_test_split_is_closed_to_non_owners_and_open_to_the_owner(people) -> None:
    owner = await _client(people["owner"])
    shown = (await owner.get("/api/v1/predictions/dates?ticker=fpt&split=test&limit=2")).json()
    assert len(shown) == 2
    day = shown[0]["date"]
    member = await _client(people["member"])
    for split in ("test", "embargo_1", "embargo_2"):
        assert (await member.get(f"/api/v1/predictions/dates?ticker=fpt&split={split}")).status_code == 422
    listed = (await member.get("/api/v1/predictions/dates?ticker=fpt&limit=2000")).json()
    assert listed and not {r["split"] for r in listed} & {"test", "embargo_1", "embargo_2"}
    assert (await member.get(f"/api/v1/predictions/ground-truth?ticker=FPT&date={day}")).status_code == 404
    assert (await member.get(f"/api/v1/predictions/window?ticker=FPT&date={day}")).status_code == 404
    assert (await owner.get(f"/api/v1/predictions/ground-truth?ticker=FPT&date={day}")).status_code == 200
    assert (await owner.get(f"/api/v1/predictions/window?ticker=FPT&date={day}")).status_code == 200
