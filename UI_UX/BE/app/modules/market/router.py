from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession

from app.db.fincap import get_fincap
from app.db.session import get_session
from app.modules.auth.permissions import get_current_principal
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
    session: AsyncSession = Depends(get_session),
    fincap: AsyncConnection = Depends(get_fincap),
) -> dict:
    return await service.ohlcv(session, fincap, symbol, interval, limit)


@router.get("/stocks/{symbol}")
async def stock_detail(symbol: str, fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.stock_detail(fincap, symbol)
