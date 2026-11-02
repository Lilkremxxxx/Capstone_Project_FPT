import pytest

from app.modules.market.fundamentals import build, history


def _q(year: int, q: int, **fields: float) -> dict:
    return {"yearReport": year, "lengthReport": q, "publicDate": f"{year}-08-01T00:00:00", **fields}


# 2025Q1..2026Q1: five quarters, so YoY can compare 2026Q1 with 2025Q1
BASE = dict(isa3=100.0, isa22=10.0, bsa78=200.0, bsa53=500.0, bsa54=300.0, bsa56=40.0, bsa71=10.0, cfa18=5.0)
ROWS = [_q(2025, q, **BASE) for q in (1, 2, 3, 4)] + [
    _q(2026, 1, isa3=120.0, isa22=20.0, bsa78=220.0, bsa53=600.0, bsa54=380.0, bsa56=50.0, bsa71=0.0, cfa18=8.0)
]
PRICE = {"closePrice": 50.0, "totalShares": 10.0, "tradingDate": "2026-10-20T00:00:00"}


def test_ttm_eps_pe_pb_roe_on_latest_shares() -> None:
    out = build("FPT", False, {"INCOME_STATEMENT": ROWS}, PRICE)
    # TTM = 2025Q2..Q4 (10 each) + 2026Q1 (20) = 50 npat; revenue 100+100+100+120 = 420
    assert out["ttm"]["npat"] == 50.0 and out["ttm"]["revenue"] == 420.0
    assert out["ratios"]["eps"] == 5.0 and out["ratios"]["pe"] == 10.0  # EPS = 50 / 10 shares; P/E = 50 / 5
    assert abs(out["ratios"]["pb"] - 50 / 22) < 1e-9  # BVPS = 220 / 10 = 22
    assert out["ratios"]["roe"] == 50 / 220
    assert out["ratios"]["debt_to_equity"] == 50 / 220  # latest debt = 50 + 0
    assert out["latest"] == "2026Q1" and out["public_date"] == "2026-08-01T00:00:00"


def test_yoy_compares_same_quarter_last_year() -> None:
    out = build("FPT", False, {"INCOME_STATEMENT": ROWS}, PRICE)
    assert out["yoy_npat_pct"] == 100.0  # 20 vs 10
    last = out["quarters"][-1]  # the per-quarter series carries the same growth and TTM ROE at every point
    assert last["yoy_npat_pct"] == 100.0 and last["roe_ttm"] == 50 / 220
    assert out["quarters"][0]["roe_ttm"] is None  # 2025Q1 has no four-quarter window behind it in the 8-quarter slice


def test_bank_uses_total_operating_income_and_hides_debt_and_cfo() -> None:
    rows = [dict(r, isb38=r["isa3"] * 2, isa3=0.0) for r in ROWS]
    out = build("VCB", True, {"INCOME_STATEMENT": rows}, PRICE)
    assert out["ttm"]["revenue"] == 840.0 and out["ttm"]["cfo"] is None  # 200 * 3 + 240
    assert out["ratios"]["debt_to_equity"] is None


def test_too_few_quarters_gives_no_ttm_and_annual_rows_are_ignored() -> None:
    rows = ROWS[:3] + [_q(2025, 5, isa22=999.0)]  # lengthReport 5 = annual row, must not count
    out = build("FPT", False, {"INCOME_STATEMENT": rows}, PRICE)
    assert out["ttm"]["npat"] is None and out["ratios"]["pe"] is None and out["yoy_npat_pct"] is None
    assert len(out["quarters"]) == 3


def test_history_uses_a_report_only_from_its_publication_date() -> None:
    # 2025Q4 is the first quarter with four quarters of history; each TTM only counts from its own publicDate
    pub = {(2025, 1): "2025-04-23", (2025, 2): "2025-08-21", (2025, 3): "2025-10-24", (2025, 4): "2026-03-20"}
    sections = {
        "INCOME_STATEMENT": [
            _q(y, q, publicDate=f"{d}T00:00:00", isa22=10.0 if y == 2025 else 20.0, bsa78=200.0)
            for (y, q), d in pub.items()
        ]
        + [_q(2026, 1, publicDate="2026-04-28T00:00:00", isa22=20.0, bsa78=200.0)]
    }
    prices = [
        {"tradingDate": "2026-03-19T00:00:00", "closePrice": 100.0, "totalShares": 10.0},  # before 2025Q4 is out
        {"tradingDate": "2026-03-20T00:00:00", "closePrice": 100.0, "totalShares": 10.0},  # TTM 40 -> EPS 4 -> P/E 25
        {
            "tradingDate": "2026-04-28T00:00:00",
            "closePrice": 100.0,
            "totalShares": 10.0,
        },  # 2026Q1 out: TTM 50 -> P/E 20
    ]
    out = history(sections, prices)
    assert [d["date"] for d in out] == ["2026-03-20", "2026-04-28"]
    assert [d["pe"] for d in out] == [25.0, 20.0]
    assert out[0]["pb"] == 5.0  # BVPS = 200 / 10 = 20 -> P/B = 100 / 20


async def test_first_request_is_loading_and_the_background_fill_then_serves_from_cache(monkeypatch) -> None:
    import asyncio
    import time

    from app.modules.market import fundamentals as f

    async def fake_fill(symbol: str) -> None:  # stands in for the Vietcap fetch; no network in unit tests
        f._cache[symbol] = (time.monotonic(), ({}, []))
        f._inflight.pop(symbol, None)

    monkeypatch.setattr(f, "_fill", fake_fill)
    try:
        with pytest.raises(f.Loading):
            await f._raw("ZZZ")
        await asyncio.sleep(0)  # let the background task finish
        assert await f._raw("ZZZ") == ({}, [])
    finally:
        f._cache.pop("ZZZ", None)
