from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession

from app.db.fincap import get_fincap
from app.db.session import get_session
from app.modules.auth.permissions import get_current_principal
from app.modules.market import fundamentals as fundamentals_src
from app.modules.market import service

router = APIRouter(dependencies=[Depends(get_current_principal)])


@router.get("/overview")
async def overview(fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.overview(fincap)


@router.get("/quotes")
async def quotes(session: AsyncSession = Depends(get_session), fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.quotes(session, fincap)


@router.get("/ohlcv/{symbol}")
async def ohlcv(
    symbol: str,
    interval: Literal["1m", "5m", "15m", "1D", "1W"] = "1D",
    limit: int = Query(default=400, ge=10, le=2000),
    with_index: bool = False,
    session: AsyncSession = Depends(get_session),
    fincap: AsyncConnection = Depends(get_fincap),
) -> dict:
    return await service.ohlcv(session, fincap, symbol, interval, limit, with_index)


@router.get("/stocks/{symbol}")
async def stock_detail(symbol: str, fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.stock_detail(fincap, symbol)


@router.get("/foreign-flow")
async def foreign_flow(
    weeks: int = Query(default=16, ge=2, le=104), fincap: AsyncConnection = Depends(get_fincap)
) -> list:
    return await service.foreign_flow(fincap, weeks)


@router.get("/foreign-flow/daily")
async def foreign_flow_daily(
    days: int = Query(default=60, ge=2, le=500), fincap: AsyncConnection = Depends(get_fincap)
) -> list:
    return await service.foreign_flow_daily(fincap, days)


@router.get("/fundamentals/{symbol}")
async def fundamentals(symbol: str) -> dict:
    return await fundamentals_src.load(service.require_symbol(symbol))


@router.get("/valuation-history/{symbol}")
async def valuation_history(symbol: str) -> list:
    return await fundamentals_src.load_history(service.require_symbol(symbol))


@router.get("/events")
async def events(limit: int = Query(default=12, ge=1, le=100), fincap: AsyncConnection = Depends(get_fincap)) -> list:
    return await service.macro_events(fincap, limit)


@router.get("/news/{article_id}/similar")
async def similar_news(
    article_id: int, limit: int = Query(default=5, ge=1, le=20), fincap: AsyncConnection = Depends(get_fincap)
) -> list:
    return await service.similar_news(fincap, article_id, limit)
