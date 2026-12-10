from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession

from app.core.rate_limit import hit, rate_limit
from app.db.fincap import get_fincap
from app.db.session import get_session
from app.modules.auth.permissions import get_current_principal
from app.modules.market import fundamentals as fundamentals_src
from app.modules.market import service

router = APIRouter(dependencies=[Depends(get_current_principal)])


# Per user. Heaviest page load without fundamentals is the Overview page (about 15 calls, then about 15 per minute of
# polling), so 240 a minute leaves room for several tabs; a scraper is stopped within seconds.
def per_user(bucket: str, *, limit: int, window_seconds: int):
    """Per signed-in user, not per IP: colleagues behind one office NAT must not share a bucket."""

    async def dependency(principal=Depends(get_current_principal)) -> None:
        hit(f"{bucket}:{principal.user.id}", limit=limit, window_seconds=window_seconds)

    return dependency


# Each route gets both: the per-user bucket, and a generous per-IP backstop so a whole office (or one scraper with many
# accounts) behind one address cannot flood the database.
limit_market = [
    Depends(per_user("market", limit=240, window_seconds=60)),
    Depends(rate_limit("market_ip", limit=1200, window_seconds=60)),
]
# Fundamentals answer 202 from memory while Vietcap loads and the Market page polls each of its 48 tickers every 4 s
# on a cold cache (up to 1440 a minute); the loader itself is serialised, so these get their own, larger bucket.
limit_fundamentals = [
    Depends(per_user("market_fundamentals", limit=1500, window_seconds=60)),
    Depends(rate_limit("market_fundamentals_ip", limit=6000, window_seconds=60)),
]
CHART_CAP = {"1D": 500, "1W": 260}  # bars for users without ops:read


@router.get("/overview", dependencies=limit_market)
async def overview(fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.overview(fincap)


@router.get("/quotes", dependencies=limit_market)
async def quotes(session: AsyncSession = Depends(get_session), fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.quotes(session, fincap)


@router.get("/ohlcv/{symbol}", dependencies=limit_market)
async def ohlcv(
    symbol: str,
    interval: Literal["1m", "5m", "15m", "1D", "1W"] = "1D",
    limit: int = Query(default=400, ge=10, le=2000),
    with_index: bool = False,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
    fincap: AsyncConnection = Depends(get_fincap),
) -> dict:
    if not (principal.user.is_superuser or "ops:read" in principal.permissions):
        limit = min(limit, CHART_CAP.get(interval, limit))
    return await service.ohlcv(session, fincap, symbol, interval, limit, with_index)


@router.get("/stocks/{symbol}", dependencies=limit_market)
async def stock_detail(symbol: str, fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.stock_detail(fincap, symbol)


@router.get("/foreign-flow", dependencies=limit_market)
async def foreign_flow(
    weeks: int = Query(default=16, ge=2, le=104), fincap: AsyncConnection = Depends(get_fincap)
) -> list:
    return await service.foreign_flow(fincap, weeks)


@router.get("/foreign-flow/daily", dependencies=limit_market)
async def foreign_flow_daily(
    days: int = Query(default=60, ge=2, le=500), fincap: AsyncConnection = Depends(get_fincap)
) -> list:
    return await service.foreign_flow_daily(fincap, days)


def _loading(symbol: str) -> JSONResponse:
    return JSONResponse(status_code=202, content={"status": "loading", "symbol": symbol})


@router.get("/fundamentals/{symbol}", response_model=None, dependencies=limit_fundamentals)
async def fundamentals(symbol: str) -> dict | JSONResponse:
    sym = service.require_symbol(symbol)
    try:
        return await fundamentals_src.load(sym)
    except fundamentals_src.Loading:
        return _loading(sym)


@router.get("/valuation-history/{symbol}", response_model=None, dependencies=limit_fundamentals)
async def valuation_history(symbol: str) -> list | JSONResponse:
    sym = service.require_symbol(symbol)
    try:
        return await fundamentals_src.load_history(sym)
    except fundamentals_src.Loading:
        return _loading(sym)


@router.get("/events", dependencies=limit_market)
async def events(limit: int = Query(default=12, ge=1, le=100), fincap: AsyncConnection = Depends(get_fincap)) -> list:
    return await service.macro_events(fincap, limit)


@router.get("/news/{article_id}/similar", dependencies=limit_market)
async def similar_news(
    article_id: int, limit: int = Query(default=5, ge=1, le=10), fincap: AsyncConnection = Depends(get_fincap)
) -> list:
    return await service.similar_news(fincap, article_id, limit)
