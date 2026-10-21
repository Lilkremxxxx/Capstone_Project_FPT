from datetime import date

import pytest

from app.core.exceptions import AppError
from app.modules.market.service import require_symbol, shape_overview


def test_shape_overview_breadth_and_pct() -> None:
    d = date(2026, 10, 19)
    last = [
        {
            "stock_id": "FPT",
            "date": d,
            "open": 1,
            "high": 1,
            "low": 1,
            "close": 57100.0,
            "ref_price": 58200.0,
            "volume": 100.0,
            "adv20": 50.0,
            "matched_value": 100.0,
            "foreign_buy_val": 10.0,
            "foreign_sell_val": 4.0,
            "market_cap": 5.0,
        },
        {
            "stock_id": "HPG",
            "date": d,
            "open": 1,
            "high": 1,
            "low": 1,
            "close": 26000.0,
            "ref_price": None,
            "matched_value": 50.0,
            "foreign_buy_val": None,
            "foreign_sell_val": None,
            "market_cap": 1.0,
        },
        {
            "stock_id": "ACB",
            "date": d,
            "open": 1,
            "high": 1,
            "low": 1,
            "close": 20000.0,
            "ref_price": 20000.0,
            "matched_value": 0,
            "market_cap": 0,
        },
    ]
    hist = [
        {"stock_id": "HPG", "date": date(2026, 10, 16), "close": 25000.0},  # becomes HPG's ref when ref_price is null
        {"stock_id": "HPG", "date": d, "close": 26000.0},
    ]
    out = shape_overview(last, hist, [], {}, [])
    by = {s["symbol"]: s for s in out["stocks"]}
    assert out["as_of"] == "2026-10-19"
    assert by["FPT"]["pct"] == -1.89 and by["FPT"]["sector"] == "technology_retail"
    assert by["HPG"]["ref"] == 25000.0 and by["HPG"]["pct"] == 4.0 and by["HPG"]["spark"] == [25000.0, 26000.0]
    assert by["ACB"]["pct"] == 0.0
    assert by["FPT"]["rvol"] == 2.0 and by["ACB"]["rvol"] is None  # no 20-session history -> no RVOL
    assert out["breadth"] == {"up": 1, "down": 1, "flat": 1, "total_value": 150.0, "foreign_net": 6.0}


def test_require_symbol_rejects_unknown() -> None:
    assert require_symbol("fpt") == "FPT"
    with pytest.raises(AppError):
        require_symbol("XXX")
