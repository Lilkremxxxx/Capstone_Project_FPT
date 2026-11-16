"""Benchmark reads from schema `benchmark` in fin_cap (live_benchmark/ owns it). SELECT only."""

from __future__ import annotations

from datetime import date
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.exceptions import AppError

OVERVIEW_COLS = (
    "k.session, k.ticker, o.label outcome, o.excess_pct, "
    "g.label agent_label, g.p_up agent_p_up, g.p_down agent_p_down, g.p_flat agent_p_flat, "
    "t.label team_label, t.p_up team_p_up, t.p_down team_p_down, t.p_flat team_p_flat, "
    "b.label backfill_label, b.p_up backfill_p_up, b.p_down backfill_p_down, b.p_flat backfill_p_flat"
)
# Same join as benchmark.v_compare, but keyed on predictions: the view takes session/ticker from outcomes,
# so they are null until a session is scored (always the latest 5 sessions).
COMPARE_JOINS = """
  left join benchmark.outcomes o using (session, ticker)
  left join benchmark.predictions g on g.session = k.session and g.ticker = k.ticker and g.system = 'gemini'
  left join benchmark.predictions t on t.session = k.session and t.ticker = k.ticker and t.system = 'team'
  left join benchmark.gemini_backfill b on b.session = k.session and b.ticker = k.ticker"""
# gemini_backfill: Gemini without web, re-run on 16/11/2026 for 10-13/11 when the live run had no agy account
# (live_benchmark PROTOCOL §8). Reference only, never scored: the page shows it only where agent_label is empty.
COMPARE_FROM = (
    "\n  from (select distinct session, ticker from benchmark.predictions where session = :s) k" + COMPARE_JOINS
)
SESSION_LIMIT_MAX = 100


async def _rows(conn: AsyncConnection, sql: str, **params: Any) -> list[dict[str, Any]]:
    try:
        return [dict(r) for r in (await conn.execute(text(sql), params)).mappings()]
    except DBAPIError:
        # Schema not created yet / role has no SELECT on it: show the empty state instead of a 500.
        await conn.rollback()
        return []


async def status(conn: AsyncConnection) -> dict[str, Any]:
    s = await _rows(conn, "select count(*) n_sealed, min(session) first, max(session) last from benchmark.sessions")
    n = await _rows(conn, "select count(distinct session) n_scored from benchmark.outcomes")
    return {
        "n_sealed": s[0]["n_sealed"] if s else 0,
        "first": s[0]["first"] if s else None,
        "last": s[0]["last"] if s else None,
        "n_scored": n[0]["n_scored"] if n else 0,
    }


async def leaderboard(conn: AsyncConnection) -> dict[str, Any]:
    return {
        "cumulative": await _rows(conn, "select * from benchmark.scores_cumulative order by acc desc"),
        "paired": await _rows(conn, "select * from benchmark.scores_paired order by system, baseline"),
    }


async def sessions(conn: AsyncConnection, limit: int, offset: int) -> list[dict[str, Any]]:
    return await _rows(
        conn,
        """select s.session, s.sealed_at, count(distinct p.system) n_systems
           from benchmark.sessions s left join benchmark.predictions p using (session)
           group by 1, 2 order by 1 desc limit :limit offset :offset""",
        limit=min(limit, SESSION_LIMIT_MAX),
        offset=offset,
    )


async def session_detail(conn: AsyncConnection, session: date) -> dict[str, Any]:
    head = await _rows(conn, "select session, sealed_at, files from benchmark.sessions where session = :s", s=session)
    if not head:
        raise AppError("session_not_found", f"Chưa có phiên {session.isoformat()}.", 404)
    return {
        **head[0],
        "runs": await _rows(
            conn,
            """select system, min(started_at) started_at, max(file_sha256) sha
               from benchmark.predictions where session = :s group by system""",
            s=session,
        ),
        "rows": await _rows(conn, f"select {OVERVIEW_COLS} {COMPARE_FROM} order by k.ticker", s=session),
    }


async def ticker_detail(conn: AsyncConnection, session: date, ticker: str) -> dict[str, Any]:
    rows = await _rows(
        conn,
        f"select {OVERVIEW_COLS}, g.explanation agent_explanation, t.explanation team_explanation, "
        "b.explanation backfill_explanation, b.cutoff backfill_cutoff "
        f"{COMPARE_FROM} where k.ticker = :t",
        s=session,
        t=ticker.upper(),
    )
    if not rows:
        raise AppError("prediction_not_found", f"Không có dự đoán {ticker.upper()} ngày {session.isoformat()}.", 404)
    # SHAP của head 1 (live_benchmark/team/explain_shap.py): bảng riêng, thiếu bảng hay lỗi thì chỉ không hiện khối này.
    shap = await _rows(
        conn, "select tilt, drivers from benchmark.team_shap where session = :s and ticker = :t", s=session, t=ticker.upper()
    )
    return {**rows[0], "team_shap_tilt": shap[0]["tilt"] if shap else None, "team_shap": shap[0]["drivers"] if shap else None}


async def ticker_history(conn: AsyncConnection, ticker: str) -> list[dict[str, Any]]:
    """Every live session of one ticker, newest first, with the team explanation (web "Dự báo & giải thích")."""
    return await _rows(
        conn,
        f"select {OVERVIEW_COLS}, t.explanation team_explanation "
        "from (select distinct session, ticker from benchmark.predictions where ticker = :t) k"
        f"{COMPARE_JOINS} order by k.session desc",
        t=ticker.upper(),
    )
