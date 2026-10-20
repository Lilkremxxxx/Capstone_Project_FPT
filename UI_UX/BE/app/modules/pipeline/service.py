"""Read-only health of the data pipeline on this machine: daily.py run log, systemd timers, backups, data freshness."""

from __future__ import annotations

import asyncio
import json
import re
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


_LOG_LINE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) \[(START|OK|FAIL|SKIP)\] ?(.*)$")
_KV = re.compile(r"(\w+)=(\S+)")
BACKUP_STALE_HOURS = 5  # cron runs every 4 h; one missed run is a warning


def parse_backup_log(text: str, limit: int = 20) -> list[dict[str, Any]]:
    """backup/logs/backup.log: `<time> [START|OK|FAIL|SKIP] <detail>`; START lines are dropped, newest first.
    Times are local (Hồ Chí Minh, the machine's zone)."""
    out = []
    for line in text.splitlines():
        m = _LOG_LINE.match(line)
        if not m or m.group(2) == "START":
            continue
        t, status, rest = m.groups()
        kv = dict(_KV.findall(rest))
        out.append(
            {
                "time": t.replace(" ", "T") + "+07:00",
                "status": status,
                "name": rest.split(" ")[0] if status == "OK" else None,
                "size": kv.get("size"),
                "tables": int(kv["tables"]) if kv.get("tables", "").isdigit() else None,
                "duration": kv.get("duration"),
                "pruned": int(kv["pruned"]) if kv.get("pruned", "").isdigit() else None,
                "message": rest[:300] if status in ("FAIL", "SKIP") else None,
            }
        )
    return out[-limit:][::-1]


async def backup_schedule() -> str | None:
    try:
        proc = await asyncio.create_subprocess_exec(
            "crontab", "-l", stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL
        )
        raw, _ = await asyncio.wait_for(proc.communicate(), timeout=3)
    except (OSError, TimeoutError):
        return None
    for line in raw.decode(errors="replace").splitlines():
        if "backup_fin_cap" in line and not line.lstrip().startswith("#"):
            return " ".join(line.split()[:5])
    return None


def _dumps(d: Path, pattern: str) -> list[dict[str, Any]]:
    files = sorted(d.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True) if d.is_dir() else []
    return [
        {"name": p.name, "size": p.stat().st_size, "mtime": datetime.fromtimestamp(p.stat().st_mtime, UTC).isoformat()}
        for p in files
    ]


def list_backups() -> dict[str, Any]:
    root = Path(get_settings().capstone_root) / "backup"
    items = _dumps(root / "backups", "*.dump")
    try:
        history = parse_backup_log((root / "logs" / "backup.log").read_text(encoding="utf-8", errors="replace"))
    except OSError:
        history = []
    last_ok = next((h for h in history if h["status"] == "OK"), None)
    last_fail = next((h for h in history if h["status"] == "FAIL"), None)
    app_dir = Path.home() / "backups" / "finstar-console"
    app_items = _dumps(app_dir, "finstar_app-*.dump")
    return {
        "dir": str(root / "backups"),
        "script": str(root / "backup_fin_cap.sh"),
        "count": len(items),
        "total_size": sum(i["size"] for i in items),
        "latest": items[:10],
        "history": history,
        "last_ok": last_ok["time"] if last_ok else (items[0]["mtime"] if items else None),
        "last_fail": last_fail,
        "stale_hours": BACKUP_STALE_HOURS,
        "app": {
            "dir": str(app_dir),
            "count": len(app_items),
            "total_size": sum(i["size"] for i in app_items),
            "latest": app_items[:5],
        },
    }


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
    runs, timers, fresh, schedule, backups = await asyncio.gather(
        asyncio.to_thread(read_runs),
        list_timers(),
        freshness(fincap, session),
        backup_schedule(),
        asyncio.to_thread(list_backups),
    )
    return {
        "runs": runs,
        "timers": timers,
        "backups": backups | {"schedule": schedule},
        "freshness": fresh,
        "now": datetime.now(UTC).isoformat(),
    }
