from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.fincap import get_fincap
from app.modules.auth.permissions import get_current_principal
from app.modules.benchmark import service

router = APIRouter(dependencies=[Depends(get_current_principal)])


@router.get("/status")
async def status(fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.status(fincap)


@router.get("/leaderboard")
async def leaderboard(fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.leaderboard(fincap)


@router.get("/sessions")
async def sessions(
    limit: int = Query(default=30, ge=1, le=service.SESSION_LIMIT_MAX),
    offset: int = Query(default=0, ge=0),
    fincap: AsyncConnection = Depends(get_fincap),
) -> list:
    return await service.sessions(fincap, limit, offset)


@router.get("/sessions/{session}")
async def session_detail(session: date, fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.session_detail(fincap, session)


@router.get("/sessions/{session}/{ticker}")
async def ticker_detail(session: date, ticker: str, fincap: AsyncConnection = Depends(get_fincap)) -> dict:
    return await service.ticker_detail(fincap, session, ticker)


@router.get("/tickers/{ticker}")
async def ticker_history(ticker: str, fincap: AsyncConnection = Depends(get_fincap)) -> list:
    return await service.ticker_history(fincap, ticker)
