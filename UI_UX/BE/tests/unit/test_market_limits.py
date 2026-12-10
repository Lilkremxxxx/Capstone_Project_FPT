"""Market route guards: chart caps for users without ops:read, the similar-news cap, the per-IP limit."""

import re
from pathlib import Path

from app.modules.market import router as market_router
from app.modules.market import service


def test_stock_detail_selects_only_the_columns_the_page_reads() -> None:
    source = Path(service.__file__).read_text(encoding="utf-8")
    body = source[source.index("async def stock_detail") :]
    body = body[: body.index("\nasync def ")]
    assert not re.search(r"SELECT \*", body)
    # every field StockDetailPage.tsx reads must stay selectable
    for col in ("avg_price", "deal_value", "foreign_current_room", "market_cap", "adv20", "buy_order_vol"):
        assert col in service.DAILY_COLS
    for col in (
        "rsi14",
        "macd_h",
        "pctb",
        "ma50gap",
        "obv20",
        "fnet20",
        "rng20",
        "downvol20",
        "ret1",
        "ret20",
        "ret60",
        "obc5",
    ):
        assert col in service.FEATURE_COLS
    for col in ("is_partial_year", "annual_return", "volatility_ann", "max_drawdown", "n_traded", "fown_change"):
        assert col in service.ANNUAL_COLS
    assert service.ESG_COLS.startswith("fiscal_year")


def test_market_routes_are_rate_limited() -> None:
    limited = {r.path for r in market_router.router.routes if r.dependencies}
    assert {"/overview", "/quotes", "/ohlcv/{symbol}", "/stocks/{symbol}", "/news/{article_id}/similar"} <= limited
    assert {"/fundamentals/{symbol}", "/valuation-history/{symbol}"} <= limited


async def test_market_limit_is_per_user_not_per_ip() -> None:
    from types import SimpleNamespace

    import pytest

    from app.core.exceptions import AppError
    from app.core.rate_limit import _hits

    _hits.clear()
    check = market_router.per_user("t", limit=2, window_seconds=60)
    alice, bob = SimpleNamespace(user=SimpleNamespace(id="alice")), SimpleNamespace(user=SimpleNamespace(id="bob"))
    await check(alice)
    await check(alice)
    with pytest.raises(AppError) as exc:
        await check(alice)
    assert exc.value.status_code == 429
    await check(bob)  # same office, own bucket
    await check(bob)


async def test_many_users_behind_one_ip_hit_the_ip_backstop() -> None:
    from types import SimpleNamespace

    import pytest
    from fastapi import Request

    from app.core.exceptions import AppError
    from app.core.rate_limit import _hits, rate_limit

    _hits.clear()
    per_user = market_router.per_user("t2", limit=5, window_seconds=60)
    backstop = rate_limit("t2_ip", limit=3, window_seconds=60)
    request = Request({"type": "http", "headers": [], "client": ("203.0.113.7", 1)})
    for i in range(3):  # three different users, each far below its own limit
        await per_user(SimpleNamespace(user=SimpleNamespace(id=f"u{i}")))
        await backstop(request)
    await per_user(SimpleNamespace(user=SimpleNamespace(id="u3")))
    with pytest.raises(AppError) as exc:
        await backstop(request)
    assert exc.value.status_code == 429
    # and the real routes carry both buckets
    assert len(market_router.limit_market) == 2 and len(market_router.limit_fundamentals) == 2
