"""Read-only health of the data pipeline on this machine: daily.py run log, systemd timers, backups, data freshness."""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession

from app.core.config import get_settings

FRESHNESS = {  # label -> (sql on fin_cap)
    "finstar.ohlcv_daily": "SELECT max(date) FROM finstar.ohlcv_daily WHERE close IS NOT NULL",
    "finstar.features_explain": "SELECT max(date) FROM finstar.features_explain",
    "finstar.macro_series (vnindex)": "SELECT max(obs_date) FROM finstar.macro_series WHERE series = 'vnindex'",
    "news.news_articles_daily": "SELECT max(publish_time)::date FROM news.news_articles_daily",
    "finstar_gt.ground_truth_final": "SELECT max(date) FROM finstar_gt.ground_truth_final",
}


def parse_runs(doc: Any, limit: int = 20) -> list[dict[str, Any]]:
    """`run_status.json` is a list of runs {started, steps[{name, ok, rc, seconds}], ok, failed_step, log, finished}."""
    runs = doc if isinstance(doc, list) else []
    out = []
    for r in runs[-limit:][::-1]:
        steps = r.get("steps") or []
        out.append(
            {
                "started": r.get("started"),
                "finished": r.get("finished"),
                "ok": bool(r.get("ok")),
                "failed_step": r.get("failed_step"),
                "log": r.get("log"),
                "seconds": round(sum(float(s.get("seconds") or 0) for s in steps), 1),
                "steps": [
                    {"name": s.get("name"), "ok": bool(s.get("ok")), "rc": s.get("rc"), "seconds": s.get("seconds")}
                    for s in steps
                ],
            }
        )
    return out


def read_runs() -> list[dict[str, Any]]:
    path = Path(get_settings().capstone_root) / "finstar" / "logs" / "run_status.json"
    try:
        return parse_runs(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return []


async def list_timers() -> list[dict[str, Any]]:
    try:
        proc = await asyncio.create_subprocess_exec(
            "systemctl",
            "--user",
            "list-timers",
            "auto-crawl*",
            "--all",
            "--no-pager",
            "--output=json",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
        raw, _ = await asyncio.wait_for(proc.communicate(), timeout=5)
        rows = json.loads(raw or b"[]")
    except (OSError, ValueError, TimeoutError):
        return []
    us = lambda v: datetime.fromtimestamp(v / 1e6, UTC).isoformat() if isinstance(v, int | float) and v > 0 else None  # noqa: E731
    return [
        {"unit": r.get("unit"), "activates": r.get("activates"), "next": us(r.get("next")), "last": us(r.get("last"))}
        for r in rows
    ]


def list_backups() -> dict[str, Any]:
    d = Path(get_settings().capstone_root) / "backup" / "backups"
    files = sorted(d.glob("*.dump"), key=lambda p: p.stat().st_mtime, reverse=True) if d.is_dir() else []
    items = [
        {"name": p.name, "size": p.stat().st_size, "mtime": datetime.fromtimestamp(p.stat().st_mtime, UTC).isoformat()}
        for p in files
    ]
    return {"dir": str(d), "count": len(items), "total_size": sum(i["size"] for i in items), "latest": items[:10]}


async def freshness(fincap: AsyncConnection, session: AsyncSession) -> list[dict[str, Any]]:
    out = []
    for label, sql in FRESHNESS.items():
        try:
            v = (await fincap.execute(text(sql))).scalar()
            out.append({"table": label, "latest": v.isoformat() if v else None})
        except Exception as exc:  # one missing table must not hide the rest
            out.append({"table": label, "latest": None, "error": str(exc).split("\n")[0][:120]})
    v = (await session.execute(text("SELECT max(ts) FROM market.intraday_bars"))).scalar()
    out.append({"table": "market.intraday_bars (finstar_app)", "latest": v.isoformat() if v else None})
    return out


async def status(fincap: AsyncConnection, session: AsyncSession) -> dict[str, Any]:
    runs, timers, fresh = await asyncio.gather(asyncio.to_thread(read_runs), list_timers(), freshness(fincap, session))
    return {
        "runs": runs,
        "timers": timers,
        "backups": list_backups(),
        "freshness": fresh,
        "now": datetime.now(UTC).isoformat(),
    }
