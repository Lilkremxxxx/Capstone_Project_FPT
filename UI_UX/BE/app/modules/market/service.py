"""Market reads: fin_cap (daily, read-only via fin_read) + finstar_app.market (intraday from the worker)."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession

from app.core.exceptions import AppError
from app.modules.market.universe import SECTOR_OF, SECTORS, SYMBOLS

SPARK_DAYS = 30


def bar(t, o, h, lo, c, v) -> dict:
    return {"t": t, "o": o, "h": h, "l": lo, "c": c, "v": v}


INTRADAY_BUCKET = {"1m": 60, "5m": 300, "15m": 900}


def pct(a: float | None, b: float | None) -> float | None:
    return None if not a or not b else round((a / b - 1) * 100, 2)


def require_symbol(symbol: str) -> str:
    sym = symbol.upper()
    if sym not in SYMBOLS:
        raise AppError("unknown_symbol", f"Mã {sym} không thuộc 48 mã nghiên cứu.", 404)
    return sym


# daily = backlog to 21/10/2026, live = news pipeline since (disjoint ids and urls, same schema)
NEWS_ALL = (
    "(SELECT ticker, title, publish_time, source, catalyst_type, url, sum_event_vi, sum_context_vi, is_useful "
    "FROM news.news_articles_daily UNION ALL "
    "SELECT ticker, title, publish_time, source, catalyst_type, url, sum_event_vi, sum_context_vi, is_useful "
    "FROM news.news_articles_live) n"
)


def shape_overview(
    last_rows: list[dict[str, Any]], hist_rows: list[dict[str, Any]], vni: list[dict], macro: dict, news: list[dict]
) -> dict[str, Any]:
    """Pure: `last_rows` = one ohlcv_daily row per symbol at as_of; `hist_rows` = (stock_id, date, close) ascending."""
    closes: dict[str, list[tuple[date, float]]] = defaultdict(list)
    for r in hist_rows:
        closes[r["stock_id"]].append((r["date"], r["close"]))
    as_of = max((r["date"] for r in last_rows), default=None)  # suspended tickers (ITA) keep an older last_date
    stocks = []
    for r in sorted(last_rows, key=lambda r: r["stock_id"]):
        hist = closes.get(r["stock_id"], [])
        prev = next((c for d, c in reversed(hist) if d < r["date"]), None)
        ref = r.get("ref_price") or prev
        stocks.append(
            {
                "symbol": r["stock_id"],
                "sector": SECTOR_OF.get(r["stock_id"], "other"),
                "last_date": r["date"].isoformat(),
                "open": r["open"],
                "high": r["high"],
                "low": r["low"],
                "close": r["close"],
                "prev_close": prev,
                "ref": ref,
                "ceiling": r.get("ceiling_price"),
                "floor": r.get("floor_price"),
                "change": None if not ref else round(r["close"] - ref, 0),
                "pct": pct(r["close"], ref),
                "volume": r.get("volume") or 0,
                "rvol": None if not r.get("adv20") else round((r.get("volume") or 0) / r["adv20"], 2),
                "value": r.get("matched_value") or 0,
                "foreign_net_val": (r.get("foreign_buy_val") or 0) - (r.get("foreign_sell_val") or 0),
                "market_cap": r.get("market_cap") or 0,
                "fown_pct": r.get("foreign_owned_pct"),
                "rsi14": r.get("rsi14"),
                "spark": [c for _, c in hist[-SPARK_DAYS:]],
            }
        )
    trading = [s for s in stocks if s["last_date"] == (as_of.isoformat() if as_of else None)]  # skip suspended (ITA)
    up = sum(1 for s in trading if (s["pct"] or 0) > 0)
    down = sum(1 for s in trading if (s["pct"] or 0) < 0)
    return {
        "as_of": as_of.isoformat() if as_of else None,
        "unit": "VND",
        "breadth": {
            "up": up,
            "down": down,
            "flat": len(trading) - up - down,
            "total_value": sum(s["value"] for s in stocks),
            "foreign_net": sum(s["foreign_net_val"] for s in stocks),
        },
        "vnindex": vni,
        "macro": macro,
        "sectors": SECTORS,
        "stocks": stocks,
        "news": news,
    }


async def overview(fincap: AsyncConnection) -> dict[str, Any]:
    last = (
        await fincap.execute(
            text(
                """
                WITH w AS (
                    SELECT o.*, avg(o.volume) OVER (PARTITION BY o.stock_id ORDER BY o.date
                                                    ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING) adv20
                    FROM finstar.ohlcv_daily o WHERE o.close IS NOT NULL
                )
                SELECT DISTINCT ON (w.stock_id) w.*, f.rsi14 FROM w
                LEFT JOIN finstar.features_explain f ON f.stock_id = w.stock_id AND f.date = w.date
                ORDER BY w.stock_id, w.date DESC
                """
            )
        )
    ).mappings()
    hist = (
        await fincap.execute(
            text(
                """
                SELECT stock_id, date, close FROM finstar.ohlcv_daily
                WHERE close IS NOT NULL AND date > (SELECT max(date) FROM finstar.ohlcv_daily) - INTERVAL '60 days'
                ORDER BY stock_id, date
                """
            )
        )
    ).mappings()
    vni = (
        await fincap.execute(
            text(
                "SELECT obs_date, value FROM finstar.macro_series WHERE series = 'vnindex' "
                "ORDER BY obs_date DESC LIMIT 60"
            )
        )
    ).all()
    macro = (
        await fincap.execute(
            text(
                "SELECT DISTINCT ON (series) series, value FROM finstar.macro_series "
                "WHERE series IN ('brent', 'dxy', 'spx', 'usdvnd_vcb_sell') ORDER BY series, obs_date DESC"
            )
        )
    ).all()
    news = (
        await fincap.execute(
            text(
                f"""
                SELECT ticker, title, publish_time, source, catalyst_type, url, sum_event_vi
                FROM {NEWS_ALL} WHERE is_useful ORDER BY publish_time DESC LIMIT 12
                """
            )
        )
    ).mappings()
    return shape_overview(
        [dict(r) for r in last],
        [dict(r) for r in hist],
        [{"t": d.isoformat(), "v": v} for d, v in reversed(vni)],
        {s: v for s, v in macro},
        [
            {
                "ticker": n["ticker"],
                "title": n["title"],
                "time": n["publish_time"].isoformat() if n["publish_time"] else None,
                "source": n["source"],
                "catalyst": n["catalyst_type"],
                "url": n["url"],
                "summary": n["sum_event_vi"],
            }
            for n in news
        ],
    )


async def quotes(session: AsyncSession, fincap: AsyncConnection) -> dict[str, Any]:
    """Live prices while the daily table lags: only returned for a day newer than fin_cap's latest."""
    as_of = (await fincap.execute(text("SELECT max(date) FROM finstar.ohlcv_daily WHERE close IS NOT NULL"))).scalar()
    rows = (await session.execute(text("SELECT * FROM market.last_quotes"))).mappings().all()
    state = (
        await session.execute(text("SELECT max(last_ok_at) ok, max(last_error_at) err FROM market.intraday_sync_state"))
    ).one()
    err = (
        await session.execute(
            text(
                "SELECT last_error FROM market.intraday_sync_state WHERE last_error_at IS NOT NULL "
                "ORDER BY last_error_at DESC LIMIT 1"
            )
        )
    ).scalar()
    day = max((r["day"] for r in rows), default=None)
    out: dict[str, Any] = {
        "as_of": as_of.isoformat() if as_of else None,
        "day": day.isoformat() if day else None,
        "updated_at": state.ok.isoformat() if state.ok else None,
        "last_error": err if state.err and (not state.ok or state.err > state.ok) else None,
        "quotes": {},
    }
    if not day or (as_of and day <= as_of):
        return out
    prev = dict(
        (
            await fincap.execute(
                text(
                    "SELECT DISTINCT ON (stock_id) stock_id, close FROM finstar.ohlcv_daily "
                    "WHERE close IS NOT NULL AND date < :day ORDER BY stock_id, date DESC"
                ),
                {"day": day},
            )
        ).all()
    )
    for r in rows:
        if r["day"] != day:
            continue
        ref = prev.get(r["symbol"])
        out["quotes"][r["symbol"]] = {
            "price": r["price"],
            "open": r["open"],
            "high": r["high"],
            "low": r["low"],
            "volume": r["volume"],
            "ref": ref,
            "change": None if not ref else round(r["price"] - ref, 0),
            "pct": pct(r["price"], ref),
            "ts": r["ts"].isoformat(),
        }
    return out


async def ohlcv(
    session: AsyncSession, fincap: AsyncConnection, symbol: str, interval: str, limit: int, with_index: bool = False
) -> dict:
    sym = require_symbol(symbol)
    meta = (
        (
            await fincap.execute(
                text(
                    "SELECT date, ref_price, ceiling_price, floor_price FROM finstar.ohlcv_daily "
                    "WHERE stock_id = :s AND close IS NOT NULL ORDER BY date DESC LIMIT 1"
                ),
                {"s": sym},
            )
        )
        .mappings()
        .first()
    )
    out: dict[str, Any] = {
        "symbol": sym,
        "interval": interval,
        "ref": meta["ref_price"] if meta else None,
        "ceiling": meta["ceiling_price"] if meta else None,
        "floor": meta["floor_price"] if meta else None,
    }
    if interval in ("1D", "1W"):
        q = (
            "SELECT date t, open o, high h, low l, close c, volume v FROM finstar.ohlcv_daily "
            "WHERE stock_id = :s AND close IS NOT NULL ORDER BY date DESC LIMIT :n"
            if interval == "1D"
            else """
            SELECT date_trunc('week', date)::date t, (array_agg(open ORDER BY date))[1] o, max(high) h, min(low) l,
                   (array_agg(close ORDER BY date DESC))[1] c, sum(volume) v
            FROM finstar.ohlcv_daily WHERE stock_id = :s AND close IS NOT NULL
            GROUP BY 1 ORDER BY 1 DESC LIMIT :n
            """
        )
        rows = (await fincap.execute(text(q), {"s": sym, "n": limit})).all()
        bars = [bar(r[0].isoformat(), *r[1:]) for r in reversed(rows)]
        # Today's candle from the intraday bars until the 18:00 pipeline writes the daily row.
        live = (
            await session.execute(
                text(
                    """
                    SELECT (ts AT TIME ZONE 'Asia/Ho_Chi_Minh')::date d, (array_agg(open ORDER BY ts))[1] o,
                           max(high) h, min(low) l, (array_agg(close ORDER BY ts DESC))[1] c, sum(volume) v
                    FROM market.intraday_bars WHERE symbol = :s AND (ts AT TIME ZONE 'Asia/Ho_Chi_Minh')::date > :d
                    GROUP BY 1 ORDER BY 1
                    """
                ),
                {"s": sym, "d": meta["date"] if meta else date.min},
            )
        ).all()
        if interval == "1D":
            bars += [bar(r[0].isoformat(), *r[1:]) for r in live]
        elif live and bars:
            d, _o, h, lo, c, v = live[-1]
            last = bars[-1]
            if date.fromisoformat(last["t"]) + timedelta(days=7) > d:
                last.update(h=max(last["h"], h), l=min(last["l"], lo), c=c, v=last["v"] + v)
    else:
        sec = INTRADAY_BUCKET[interval]
        rows = (
            await session.execute(
                text(
                    """
                    SELECT to_timestamp(floor(extract(epoch FROM ts) / :sec) * :sec) t,
                           (array_agg(open ORDER BY ts))[1] o,
                           max(high) h, min(low) l, (array_agg(close ORDER BY ts DESC))[1] c, sum(volume) v
                    FROM market.intraday_bars WHERE symbol = :s GROUP BY 1 ORDER BY 1 DESC LIMIT :n
                    """
                ),
                {"s": sym, "sec": sec, "n": limit},
            )
        ).all()
        bars = [bar(int(r[0].timestamp()), *r[1:]) for r in reversed(rows)]
    out["bars"] = bars
    # shortcut: only the 1D chart overlays VN-Index for now; 1W and intraday would need their own date alignment.
    if with_index and interval == "1D" and bars:
        idx = (
            await fincap.execute(
                text(
                    "SELECT obs_date, value FROM finstar.macro_series "
                    "WHERE series = 'vnindex' AND obs_date >= :d ORDER BY obs_date"
                ),
                {"d": date.fromisoformat(bars[0]["t"])},
            )
        ).all()
        out["index"] = [{"t": d.isoformat(), "v": v} for d, v in idx]
    return out


# Exactly the columns the stock page reads (FE StockDetailPage); a new column is opt-in, never leaked by SELECT *.
DAILY_COLS = (
    "date, close, open, high, low, avg_price, volume, matched_value, deal_value, adv20, foreign_buy_val, "
    "foreign_sell_val, foreign_owned_pct, foreign_current_room, buy_order_vol, sell_order_vol, shares_outstanding, "
    "market_cap"
)
FEATURE_COLS = "date, rsi14, macd_h, pctb, ma50gap, obv20, fnet20, rng20, downvol20, ret1, ret20, ret60, obc5"
ANNUAL_COLS = (
    "year, is_partial_year, annual_return, volatility_ann, max_drawdown, avg_matched_value, fown_change, n_traded"
)
ESG_COLS = (  # the page shows fiscal_year and every norm_ / state_ / log_ column
    "fiscal_year, state_has_ghg_inventory, state_has_renewable_energy, state_has_gri_standards, "
    "state_has_sdgs_alignment, state_has_independent_assurance, norm_female_workforce_ratio, "
    "norm_independent_board_ratio, norm_board_attendance_rate, norm_female_board_ratio, log_total_employee_count, "
    "log_board_size, log_board_meetings"
)


async def stock_detail(fincap: AsyncConnection, symbol: str) -> dict[str, Any]:
    sym = require_symbol(symbol)
    p = {"s": sym}
    daily = (
        (
            await fincap.execute(
                text(
                    f"SELECT {DAILY_COLS} FROM finstar.ohlcv_daily WHERE stock_id = :s AND close IS NOT NULL "  # noqa: S608
                    "ORDER BY date DESC LIMIT 2"
                ),
                p,
            )
        )
        .mappings()
        .all()
    )
    feats = (
        (
            await fincap.execute(
                text(
                    f"SELECT {FEATURE_COLS} FROM finstar.features_explain "
                    "WHERE stock_id = :s ORDER BY date DESC LIMIT 1"
                ),  # noqa: S608
                p,
            )
        )
        .mappings()
        .first()
    )
    annual = (
        (
            await fincap.execute(
                text(
                    f"SELECT {ANNUAL_COLS} FROM finstar.annual_summary WHERE stock_id = :s ORDER BY year DESC LIMIT 7"
                ),  # noqa: S608
                p,
            )
        )
        .mappings()
        .all()
    )
    news = (
        (
            await fincap.execute(
                text(
                    f"""
                SELECT title, publish_time, source, catalyst_type, url, sum_event_vi,
                       sum_context_vi, is_useful
                FROM {NEWS_ALL} WHERE ticker = :s ORDER BY publish_time DESC LIMIT 20
                """
                ),
                p,
            )
        )
        .mappings()
        .all()
    )
    esg = (
        (
            await fincap.execute(
                text(
                    f"SELECT {ESG_COLS} FROM esg.esg_features_report_level_v32 WHERE stock_id = :s "  # noqa: S608
                    "ORDER BY fiscal_year DESC LIMIT 1"
                ),
                p,
            )
        )
        .mappings()
        .first()
    )
    archive = (
        (
            await fincap.execute(
                text(
                    "SELECT a.article_id AS id, a.title, a.publish_time, a.source, a.catalyst_type, a.url, "
                    "a.sum_event_vi, a.sum_context_vi, a.is_useful FROM news.news_articles a "
                    "JOIN news.news_embeddings e USING (article_id) WHERE a.ticker = :s "
                    "ORDER BY a.publish_time DESC LIMIT 10"
                ),
                p,
            )
        )
        .mappings()
        .all()
    )
    js = lambda r: {k: (v.isoformat() if isinstance(v, (date, datetime)) else v) for k, v in dict(r).items()}  # noqa: E731
    return {
        "symbol": sym,
        "sector": SECTOR_OF.get(sym),
        "sector_name": SECTORS.get(SECTOR_OF.get(sym, ""), ""),
        "daily": js(daily[0]) if daily else None,
        "prev_close": daily[1]["close"] if len(daily) > 1 else None,
        "features": js(feats) if feats else None,
        "annual": [js(r) for r in annual],
        "news": [js(r) for r in news],
        "archive": [js(r) for r in archive],
        "esg": js(esg) if esg else None,
    }


async def foreign_flow(fincap: AsyncConnection, weeks: int) -> list[dict[str, Any]]:
    """Net foreign value (buy - sell, VND) summed over the 48 tickers per ISO week, oldest first."""
    rows = (
        await fincap.execute(
            text(
                """
                SELECT date_trunc('week', date)::date w, sum(foreign_buy_val - foreign_sell_val) net,
                       sum(foreign_buy_val) buy, sum(foreign_sell_val) sell
                FROM finstar.ohlcv_daily WHERE close IS NOT NULL AND foreign_buy_val IS NOT NULL
                GROUP BY 1 ORDER BY 1 DESC LIMIT :n
                """
            ),
            {"n": weeks},
        )
    ).all()
    return [{"week": w.isoformat(), "net": n, "buy": b, "sell": s} for w, n, b, s in reversed(rows)]


async def foreign_flow_daily(fincap: AsyncConnection, days: int) -> list[dict[str, Any]]:
    """Net foreign value per session (VND) with a running total from the first session in fin_cap."""
    rows = (
        await fincap.execute(
            text(
                """
                SELECT date, net, buy, sell, sum(net) OVER (ORDER BY date) cum FROM (
                    SELECT date, sum(foreign_buy_val - foreign_sell_val) net,
                           sum(foreign_buy_val) buy, sum(foreign_sell_val) sell
                    FROM finstar.ohlcv_daily WHERE close IS NOT NULL AND foreign_buy_val IS NOT NULL GROUP BY date
                ) d ORDER BY date DESC LIMIT :n
                """
            ),
            {"n": days},
        )
    ).all()
    return [{"date": d.isoformat(), "net": n, "buy": b, "sell": s, "cum": c} for d, n, b, s, c in reversed(rows)]


async def macro_events(fincap: AsyncConnection, limit: int) -> list[dict[str, Any]]:
    rows = (
        await fincap.execute(
            text(
                "SELECT event_date, type, name, value, change_pct FROM finstar.macro_events "
                "ORDER BY event_date DESC LIMIT :n"
            ),
            {"n": limit},
        )
    ).all()
    return [{"date": d.isoformat(), "type": t, "name": n, "value": v, "change_pct": c} for d, t, n, v, c in rows]


async def similar_news(fincap: AsyncConnection, article_id: int, limit: int) -> list[dict[str, Any]]:
    """Nearest archive articles (news.news_articles, embedded up to 2026-09-24) by cosine distance."""
    rows = (
        (
            await fincap.execute(
                text(
                    """
                SELECT a.article_id AS id, a.ticker, a.title, a.publish_time, a.source, a.catalyst_type, a.url,
                       a.sum_event_vi AS summary, 1 - (e.emb <=> q.emb) AS similarity
                FROM (SELECT emb FROM news.news_embeddings WHERE article_id = :id) q,
                     news.news_embeddings e JOIN news.news_articles a ON a.article_id = e.article_id
                WHERE e.article_id <> :id ORDER BY e.emb <=> q.emb LIMIT :n
                """
                ),
                {"id": article_id, "n": limit},
            )
        )
        .mappings()
        .all()
    )
    return [
        {
            **{k: v for k, v in r.items() if k != "publish_time"},
            "time": r["publish_time"].isoformat() if r["publish_time"] else None,
        }
        for r in rows
    ]
