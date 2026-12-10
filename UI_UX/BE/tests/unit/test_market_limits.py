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
