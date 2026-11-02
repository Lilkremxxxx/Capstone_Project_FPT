"""Intraday worker: pulls 1-minute bars for the 48 tickers from vnstock (VCI, community licence: research use)
into finstar_app.market, as its own process so pandas never lives in the API.

    python -m app.workers.intraday                 # loop: HOSE hours, >= 120 s a pass, EOD pass 15:05
    python -m app.workers.intraday --once          # one sync of today, then exit
    python -m app.workers.intraday --backfill-days 180   # history in 30-day windows, then exit
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import time
from datetime import UTC, date, datetime, timedelta
from datetime import time as dtime
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy.dialects.postgresql import insert

from app.core.config import get_settings
from app.modules.market.models import IntradayBar, IntradaySyncState, LastQuote
from app.modules.market.universe import SYMBOLS

os.environ.setdefault("VNSTOCK_DISABLE_AGENT_SETUP", "1")  # old vnai wrote into ~/.claude/CLAUDE.md on import
os.environ.setdefault("DO_NOT_TRACK", "1")

log = logging.getLogger("intraday")
HCM = ZoneInfo("Asia/Ho_Chi_Minh")
SESSIONS = ((dtime(9, 0), dtime(11, 32)), (dtime(13, 0), dtime(14, 50)))  # HOSE, incl. ATC + a little grace
CYCLE_SECONDS = 120
# vnai counts calls client-side and sys.exit()s the process past the tier limit: guest 20/min, free key 60/min.
# shortcut: 18/min = one pass over 48 symbols in ~160 s; a free key + INTRADAY_RPM=55 in .env brings it to ~90 s.
PAUSE_SECONDS = 60 / get_settings().intraday_rpm
WINDOW_DAYS = 30


def normalize(rows: list[dict[str, Any]], symbol: str, since: date | None = None) -> list[dict[str, Any]]:
    """vnstock rows (naive HCM time, prices in thousands VND) -> DB rows (timestamptz, VND). Drops incomplete rows."""
    out = []
    for r in rows:
        ts = r.get("time")
        if ts is None or any(r.get(k) is None or r.get(k) != r.get(k) for k in ("open", "high", "low", "close")):
            continue
        ts = ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=HCM)
        if since and ts.astimezone(HCM).date() < since:
            continue
        out.append(
            {
                "symbol": symbol,
                "ts": ts,
                "open": round(float(r["open"]) * 1000),
                "high": round(float(r["high"]) * 1000),
                "low": round(float(r["low"]) * 1000),
                "close": round(float(r["close"]) * 1000),
                "volume": float(r.get("volume") or 0),
            }
        )
    return out


def day_quote(bars: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Running OHLC of the latest day present in `bars`."""
    if not bars:
        return None
    bars = sorted(bars, key=lambda b: b["ts"])
    day = bars[-1]["ts"].astimezone(HCM).date()
    today = [b for b in bars if b["ts"].astimezone(HCM).date() == day]
    return {
        "symbol": today[0]["symbol"],
        "day": day,
        "open": today[0]["open"],
        "high": max(b["high"] for b in today),
        "low": min(b["low"] for b in today),
        "price": today[-1]["close"],
        "volume": sum(b["volume"] for b in today),
        "ts": today[-1]["ts"],
    }


def in_session(now: datetime) -> bool:
    t = now.astimezone(HCM)
    return t.weekday() < 5 and any(a <= t.time() <= b for a, b in SESSIONS)


def fetch(symbol: str, start: date, end: date) -> list[dict[str, Any]]:
    from vnstock import Quote  # heavy import, worker only

    df = Quote(symbol=symbol, source="VCI").history(start=start.isoformat(), end=end.isoformat(), interval="1m")
    return [] if df is None or df.empty else df.to_dict("records")


async def upsert(bars: list[dict[str, Any]], quote: dict[str, Any] | None) -> None:
    from app.db.session import SessionLocal

    async with SessionLocal() as s, s.begin():
        for i in range(0, len(bars), 2000):
            chunk = bars[i : i + 2000]
            stmt = insert(IntradayBar).values(chunk)
            await s.execute(
                stmt.on_conflict_do_update(
                    index_elements=["symbol", "ts"],
                    set_={k: getattr(stmt.excluded, k) for k in ("open", "high", "low", "close", "volume")},
                )
            )
        if quote:
            stmt = insert(LastQuote).values(quote)
            await s.execute(
                stmt.on_conflict_do_update(
                    index_elements=["symbol"], set_={k: getattr(stmt.excluded, k) for k in quote if k != "symbol"}
                )
            )


async def mark(symbol: str, *, ok: bool, last_bar: datetime | None = None, error: str | None = None) -> None:
    from app.db.session import SessionLocal

    now = datetime.now(UTC)
    vals = (
        {"symbol": symbol, "last_ok_at": now, "last_bar_ts": last_bar}
        if ok
        else {"symbol": symbol, "last_error": error, "last_error_at": now}
    )
    async with SessionLocal() as s, s.begin():
        stmt = insert(IntradaySyncState).values(vals)
        await s.execute(
            stmt.on_conflict_do_update(index_elements=["symbol"], set_={k: v for k, v in vals.items() if k != "symbol"})
        )


async def sync_symbol(symbol: str, start: date, end: date, *, with_quote: bool) -> int:
    try:
        bars = normalize(await asyncio.to_thread(fetch, symbol, start, end), symbol, since=start)
        await upsert(bars, day_quote(bars) if with_quote else None)
        await mark(symbol, ok=True, last_bar=bars[-1]["ts"] if bars else None)
        return len(bars)
    except (Exception, SystemExit) as exc:  # one bad symbol must not stop the cycle; vnai raises SystemExit on quota
        log.warning("%s: %s", symbol, str(exc)[:200])
        await mark(symbol, ok=False, error=str(exc)[:500])
        if "limit" in str(exc).lower():
            await asyncio.sleep(61)
        return 0


async def sync_today() -> None:
    today = datetime.now(HCM).date()
    t0 = time.monotonic()
    n = 0
    for sym in SYMBOLS:
        n += await sync_symbol(sym, today, today, with_quote=True)
        await asyncio.sleep(PAUSE_SECONDS)
    log.info("today: %d bars for %d symbols in %.0fs", n, len(SYMBOLS), time.monotonic() - t0)


async def backfill(days: int) -> None:
    end = datetime.now(HCM).date()
    for sym in SYMBOLS:
        start = end - timedelta(days=days)
        total = 0
        while start <= end:
            stop = min(start + timedelta(days=WINDOW_DAYS - 1), end)
            total += await sync_symbol(sym, start, stop, with_quote=stop == end)
            await asyncio.sleep(PAUSE_SECONDS)
            start = stop + timedelta(days=1)
        log.info("backfill %s: %d bars", sym, total)


async def loop() -> None:
    last_eod: date | None = None
    while True:
        now = datetime.now(HCM)
        if in_session(now):
            t0 = time.monotonic()
            await sync_today()
            await asyncio.sleep(max(10.0, CYCLE_SECONDS - (time.monotonic() - t0)))
        elif now.weekday() < 5 and now.time() >= dtime(15, 5) and last_eod != now.date():
            await sync_today()  # final pass once the ATC bar is in
            last_eod = now.date()
        else:
            await asyncio.sleep(300)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--backfill-days", type=int)
    a = ap.parse_args()
    if a.backfill_days:
        asyncio.run(backfill(a.backfill_days))
    elif a.once:
        asyncio.run(sync_today())
    else:
        asyncio.run(loop())


if __name__ == "__main__":
    main()
