"""Quarterly fundamentals straight from Vietcap IQ, cached in memory. TTM ratios on the latest share count."""

from __future__ import annotations

import asyncio
import time
from datetime import date, timedelta
from typing import Any

import httpx

from app.core.exceptions import AppError
from app.modules.market.universe import SECTOR_OF

BASE = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Origin": "https://trading.vietcap.com.vn",
    "Referer": "https://trading.vietcap.com.vn/",
}
SECTIONS = ("BALANCE_SHEET", "INCOME_STATEMENT", "CASH_FLOW")
# shortcut: cache lost on restart; a cold ticker is 4 Vietcap calls paced at DELAY, move to a table when this hurts
TTL = 6 * 3600
DELAY = 0.6  # the pace Script_auto_crawl/crawl_bctc.py uses
HISTORY_DAYS = 1095  # 3 years of prices fit in one Vietcap page (745 rows measured)

_cache: dict[str, tuple[float, tuple[dict[str, list], list[dict]]]] = {}  # raw statements + prices per ticker
_lock = asyncio.Lock()  # one upstream pass at a time, so parallel requests don't multiply the calls
_inflight: dict[str, asyncio.Task] = {}  # background fetch per ticker, so requests return at once
_failed: set[str] = set()


def _div(a: float | None, b: float | None) -> float | None:
    return None if a is None or not b else a / b


def _merge(sections: dict[str, list[dict]]) -> list[tuple[tuple[int, int], dict]]:
    """Join the three statements per (year, quarter); annual rows (lengthReport 5) are dropped."""
    merged: dict[tuple[int, int], dict] = {}
    for rows in sections.values():
        for r in rows:
            q = r.get("lengthReport")
            if q in (1, 2, 3, 4) and r.get("yearReport") is not None:
                merged.setdefault((r["yearReport"], q), {}).update(r)
    return [(k, merged[k]) for k in sorted(merged)]


def build(symbol: str, is_bank: bool, sections: dict[str, list[dict]], price: dict | None) -> dict[str, Any]:
    """Pure: statements + the latest price-history row -> TTM figures, ratios and the last 8 quarters."""
    qs = _merge(sections)
    if not qs:
        raise ValueError(f"no quarters for {symbol}")
    rows = [r for _, r in qs]
    last = rows[-1]
    rev = "isb38" if is_bank else "isa3"  # banks report total operating income, not net revenue
    last4 = rows[-4:]
    ttm = {
        "revenue": None if len(rows) < 4 or any(r.get(rev) is None for r in last4) else sum(r[rev] for r in last4),
        "npat": None if len(rows) < 4 or any(r.get("isa22") is None for r in last4) else sum(r["isa22"] for r in last4),
        "cfo": None if is_bank or len(rows) < 4 else sum(r.get("cfa18") or 0 for r in last4),
    }
    shares = price.get("totalShares") if price else None
    px = price.get("closePrice") if price else None
    equity, assets = last.get("bsa78"), last.get("bsa53")
    debt = None if is_bank or last.get("bsa56") is None else (last.get("bsa56") or 0) + (last.get("bsa71") or 0)
    eps, bvps = _div(ttm["npat"], shares), _div(equity, shares)
    ratios = {
        "eps": eps,
        "bvps": bvps,
        "pe": _div(px, eps) if (eps or 0) > 0 else None,
        "pb": _div(px, bvps) if (bvps or 0) > 0 else None,
        "roe": _div(ttm["npat"], equity),
        "roa": _div(ttm["npat"], assets),
        "debt_to_equity": _div(debt, equity),
    }
    (y, q), _ = qs[-1]
    keys = dict(qs)
    prev = keys.get((y - 1, q))  # same quarter last year
    yoy = None
    if prev and prev.get("isa22") and last.get("isa22") is not None and prev["isa22"] > 0:
        yoy = round((last["isa22"] / prev["isa22"] - 1) * 100, 2)
    return {
        "symbol": symbol,
        "is_bank": is_bank,
        "latest": f"{y}Q{q}",
        "public_date": last.get("publicDate"),
        "price": px,
        "price_date": price.get("tradingDate") if price else None,
        "shares": shares,
        "ttm": ttm,
        "ratios": ratios,
        "yoy_npat_pct": yoy,
        "quarters": _series(qs, rev, is_bank),
    }


def _growth(cur: float | None, prev: float | None) -> float | None:
    return round((cur / prev - 1) * 100, 2) if cur is not None and prev and prev > 0 else None


def _series(qs: list[tuple[tuple[int, int], dict]], rev: str, is_bank: bool) -> list[dict[str, Any]]:
    """Last 8 quarters with YoY growth, TTM ROE and debt/equity computed at each quarter (not just the latest)."""
    keys = dict(qs)
    rows = [r for _, r in qs]
    out = []
    for i, ((y, q), r) in enumerate(qs):
        window = rows[i - 3 : i + 1] if i >= 3 else []
        npat_ttm = (
            sum(x["isa22"] for x in window)
            if len(window) == 4 and all(x.get("isa22") is not None for x in window)
            else None
        )
        debt = None if is_bank or r.get("bsa56") is None else (r.get("bsa56") or 0) + (r.get("bsa71") or 0)
        prev = keys.get((y - 1, q))
        out.append(
            {
                "year": y,
                "q": q,
                "revenue": r.get(rev),
                "npat": r.get("isa22"),
                "cfo": None if is_bank else r.get("cfa18"),
                "equity": r.get("bsa78"),
                "assets": r.get("bsa53"),
                "yoy_npat_pct": _growth(r.get("isa22"), prev.get("isa22") if prev else None),
                "roe_ttm": _div(npat_ttm, r.get("bsa78")),
                "debt_to_equity": _div(debt, r.get("bsa78")),
            }
        )
    return out[-8:]


def history(sections: dict[str, list[dict]], prices: list[dict]) -> list[dict[str, Any]]:
    """Pure: daily P/E and P/B. A quarter counts only from its publicDate, so no value uses a report not yet out."""
    qs = [r for _, r in _merge(sections)]
    usable = []  # (publicDate, TTM npat, equity) for each quarter with four quarters of history behind it
    for i in range(3, len(qs)):
        window = qs[i - 3 : i + 1]
        if any(r.get("isa22") is None for r in window) or not qs[i].get("publicDate"):
            continue
        usable.append((qs[i]["publicDate"][:10], sum(r["isa22"] for r in window), qs[i].get("bsa78")))
    out = []
    for p in sorted(prices, key=lambda r: r["tradingDate"]):
        d = p["tradingDate"][:10]
        cur = None
        for pub, npat, eq in usable:  # usable is in publication order: keep the latest one already out
            if pub <= d:
                cur = (npat, eq)
        if cur is None or not p.get("totalShares") or not p.get("closePrice"):
            continue
        npat, eq = cur
        eps, bv = _div(npat, p["totalShares"]), _div(eq, p["totalShares"])
        out.append(
            {
                "date": d,
                "pe": round(p["closePrice"] / eps, 2) if eps and eps > 0 else None,
                "pb": round(p["closePrice"] / bv, 2) if bv and bv > 0 else None,
            }
        )
    return out


async def _get(client: httpx.AsyncClient, url: str, params: dict | None = None) -> dict:
    for attempt in range(3):  # same retry shape as Script_auto_crawl/crawl_bctc.py
        try:
            r = await client.get(url, params=params, headers=HEADERS, timeout=30)
            r.raise_for_status()
            return r.json()
        except httpx.HTTPError:
            if attempt == 2:
                raise
            await asyncio.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


class Loading(Exception):
    """Raised while the upstream fetch runs in the background; the router answers 202 so no DB session is held."""


async def _fill(symbol: str) -> None:
    try:
        async with _lock:
            async with httpx.AsyncClient() as client:
                sections = {}
                for s in SECTIONS:
                    data = await _get(client, f"{BASE}/{symbol}/financial-statement", {"section": s})
                    sections[s] = data["data"]["quarters"]
                    await asyncio.sleep(DELAY)
                today = date.today()
                ph = await _get(
                    client,
                    f"{BASE}/{symbol}/price-history",
                    {
                        "timeFrame": "ONE_DAY",
                        "fromDate": (today - timedelta(days=HISTORY_DAYS)).strftime("%Y%m%d"),
                        "toDate": today.strftime("%Y%m%d"),
                        "size": 1000,
                        "page": 0,
                    },
                )
        _cache[symbol] = (time.monotonic(), (sections, ph["data"]["content"]))
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        _failed.add(symbol)  # the next request reports 503 once, then starts a fresh fetch
    finally:
        _inflight.pop(symbol, None)


async def _raw(symbol: str) -> tuple[dict[str, list], list[dict]]:
    hit = _cache.get(symbol)
    if hit and time.monotonic() - hit[0] < TTL:
        return hit[1]
    if symbol in _inflight:
        raise Loading
    if symbol in _failed:
        _failed.discard(symbol)
        raise AppError("fundamentals_unavailable", "Không lấy được BCTC từ nguồn ngoài, thử lại sau.", 503)
    _inflight[symbol] = asyncio.create_task(_fill(symbol))
    raise Loading


async def load(symbol: str) -> dict[str, Any]:
    sections, prices = await _raw(symbol)
    price = max(prices, key=lambda r: r["tradingDate"]) if prices else None
    try:
        return build(symbol, SECTOR_OF.get(symbol) == "banking", sections, price)
    except ValueError as e:
        raise AppError("fundamentals_unavailable", "Không lấy được BCTC từ nguồn ngoài, thử lại sau.", 503) from e


async def load_history(symbol: str) -> list[dict[str, Any]]:
    sections, prices = await _raw(symbol)
    return history(sections, prices)
