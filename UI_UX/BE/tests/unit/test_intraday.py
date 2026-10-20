from datetime import date, datetime

import pandas as pd

from app.workers.intraday import HCM, day_quote, in_session, normalize


def test_normalize_converts_units_and_timezone() -> None:
    rows = pd.DataFrame(
        {
            "time": pd.to_datetime(["2026-10-15 14:45:00", "2026-10-16 09:15:00", "2026-10-16 09:16:00"]),
            "open": [57.9, 58.0, float("nan")],
            "high": [58.0, 58.1, 58.2],
            "low": [57.8, 57.9, 58.0],
            "close": [57.8, 58.05, 58.1],
            "volume": [41100, 5100, 100],
        }
    ).to_dict("records")
    bars = normalize(rows, "FPT", since=date(2026, 10, 16))
    assert len(bars) == 1  # previous day filtered out, NaN row dropped
    b = bars[0]
    assert b["ts"] == datetime(2026, 10, 16, 9, 15, tzinfo=HCM)
    assert b["ts"].utcoffset().total_seconds() == 7 * 3600
    assert (b["open"], b["close"], b["volume"]) == (58000, 58050, 5100.0)


def test_day_quote_rolls_up_the_last_day_only() -> None:
    mk = lambda d, h, m, o, hi, lo, c, v: {  # noqa: E731
        "symbol": "FPT",
        "ts": datetime(2026, 10, d, h, m, tzinfo=HCM),
        "open": o,
        "high": hi,
        "low": lo,
        "close": c,
        "volume": v,
    }
    q = day_quote([mk(15, 14, 45, 1, 9, 1, 2, 10), mk(16, 9, 16, 4, 5, 3, 4, 2), mk(16, 9, 15, 3, 4, 2, 4, 1)])
    assert q is not None
    assert (q["day"], q["open"], q["high"], q["low"], q["price"], q["volume"]) == (date(2026, 10, 16), 3, 5, 2, 4, 3.0)
    assert day_quote([]) is None


def test_in_session_follows_hose_hours() -> None:
    assert in_session(datetime(2026, 10, 20, 9, 30, tzinfo=HCM))  # Tuesday morning
    assert not in_session(datetime(2026, 10, 20, 12, 0, tzinfo=HCM))  # lunch break
    assert in_session(datetime(2026, 10, 20, 14, 45, tzinfo=HCM))  # ATC
    assert not in_session(datetime(2026, 10, 24, 10, 0, tzinfo=HCM))  # Saturday
