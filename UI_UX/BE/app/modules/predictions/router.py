"""Phase 5: ground truth (fin_cap, read-only) next to model predictions (finstar_app.mlops) for one ticker/date."""

from __future__ import annotations

from datetime import date as date_t
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.exceptions import AppError
from app.db.fincap import get_fincap
from app.modules.auth.permissions import require_permissions
from app.modules.market.service import bar, require_symbol

ops_read = require_permissions("ops:read")
router = APIRouter(dependencies=[Depends(ops_read)])
CLOSED_SPLITS = ("test", "embargo_1", "embargo_2")  # the frozen test labels: only the owner may look before the freeze


def _hidden(principal, split: str | None) -> bool:
    return split in CLOSED_SPLITS and not principal.user.is_superuser


GT_COLS = (
    "sample_id, ticker, date, split, label_direction, excess_return_5d, forward_return_5d, raw_close, raw_ref_price, "
    "explanation_vi, fact_sheet_vi, gt_ohlcv_vi, gt_market_vi, gt_news_vi, gt_bctc_vi, gt_sector_vi, gt_esg_vi, "
    "gt_memory_vi"
)


@router.get("/dates")
async def dates(
    ticker: str,
    split: str | None = Query(default=None, pattern="^(train|val|test|embargo_1|embargo_2)$"),
    limit: int = Query(default=400, le=2000),
    principal=Depends(ops_read),
    fincap: AsyncConnection = Depends(get_fincap),
) -> list[dict[str, Any]]:
    sym = require_symbol(ticker)
    if _hidden(principal, split):
        raise AppError(code="split_forbidden", message="Split này chỉ dành cho chủ hệ thống.", status_code=422)
    closed = "" if principal.user.is_superuser else "AND split NOT IN ('test', 'embargo_1', 'embargo_2') "
    rows = (
        await fincap.execute(
            text(
                "SELECT date, split, label_direction FROM finstar_gt.ground_truth_final WHERE ticker = :t "
                + ("AND split = :s " if split else "")
                + closed
                + "ORDER BY date DESC LIMIT :n"
            ),
            {"t": sym, "s": split, "n": limit},
        )
    ).all()
    return [{"date": d.isoformat(), "split": s, "label": lab} for d, s, lab in rows]


@router.get("/ground-truth")
async def ground_truth(
    ticker: str, date: date_t, principal=Depends(ops_read), fincap: AsyncConnection = Depends(get_fincap)
) -> dict[str, Any]:
    sym = require_symbol(ticker)
    row = (
        (
            await fincap.execute(
                text(f"SELECT {GT_COLS} FROM finstar_gt.ground_truth_final WHERE ticker = :t AND date = :d"),  # noqa: S608
                {"t": sym, "d": date},
            )
        )
        .mappings()
        .first()
    )
    if row is None or _hidden(principal, row["split"]):
        raise AppError(code="gt_not_found", message="Không có ground truth cho mã/ngày này.", status_code=404)
    d = dict(row)
    d["date"] = d["date"].isoformat()
    d["groups"] = {k[3:-3]: d.pop(k) for k in list(d) if k.startswith("gt_") and k.endswith("_vi")}
    return d


@router.get("/window")
async def window(
    ticker: str,
    date: date_t,
    before: int = Query(default=40, le=200),
    after: int = Query(default=5, le=30),
    principal=Depends(ops_read),
    fincap: AsyncConnection = Depends(get_fincap),
) -> dict[str, Any]:
    """Daily candles around the prediction date: `before` sessions up to and including it, then `after` sessions."""
    sym = require_symbol(ticker)
    if not principal.user.is_superuser:  # the candles after a test date are its label in disguise
        split = await fincap.scalar(
            text("SELECT split FROM finstar_gt.ground_truth_final WHERE ticker = :t AND date = :d"),
            {"t": sym, "d": date},
        )
        if split in CLOSED_SPLITS:
            raise AppError(code="gt_not_found", message="Không có ground truth cho mã/ngày này.", status_code=404)
    base = (
        "SELECT date, open, high, low, close, volume FROM finstar.ohlcv_daily WHERE stock_id = :t AND close IS NOT NULL"
    )
    past = (
        await fincap.execute(
            text(base + " AND date <= :d ORDER BY date DESC LIMIT :n"), {"t": sym, "d": date, "n": before}
        )
    ).all()
    nxt = (
        await fincap.execute(text(base + " AND date > :d ORDER BY date LIMIT :n"), {"t": sym, "d": date, "n": after})
    ).all()
    bars = [bar(r[0].isoformat(), *r[1:]) for r in reversed(past)] + [bar(r[0].isoformat(), *r[1:]) for r in nxt]
    return {
        "symbol": sym,
        "date": date.isoformat(),
        "bars": bars,
        "index": len(past) - 1,
        "horizon_end": nxt[-1][0].isoformat() if nxt else None,
    }
