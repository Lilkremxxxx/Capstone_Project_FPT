"""Stage A of the daily News pipeline (DESIGN.md section 3, steps 1-5): crawl -> per-source cleaning -> Phase-1
filter -> LLM extraction (V2 prompt, verbatim) -> LLM financial check. Output: a local staging parquet keyed by
(url, ticker) that stage B reads (run_stage_a() returns the rows ready for it).

    python stage_a.py                                   # all 48 tickers, depth from time since last crawl
    python stage_a.py --tickers FPT,VCB --pages 1 --max-llm-calls 2 --agy-cmd "agy-as acc4"
    python stage_a.py --dry-run                          # no LLM call: prompts are written to state/dry_run/
    python stage_a.py --db                               # also upsert the touched rows into news.news_daily_stage

Statuses (stage_status): pending_fetch -> fetched | filtered_out -> llm_done | llm_failed (retried, max attempts)
-> processed (set by stage B through mark_processed). adj_status: not_needed | pending | done | failed.
Idempotent and resumable: every step only takes rows in the right status; the parquet is rewritten atomically
after each step and every few LLM calls; one run at a time (flock on state/stage_a.lock).
Times: publish_time is Asia/Ho_Chi_Minh (explicitly, never the host zone); crawled_at/llm_at/... are UTC.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import logging
import os
import shlex
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean_sources  # noqa: E402
import legacy  # noqa: E402
import portable_lock  # noqa: E402
from agy_client import AgyClient, QuotaExhausted  # noqa: E402

HERE = Path(__file__).resolve().parent
NEWS_DIR = HERE.parent
STATE_DIR = Path(os.environ.get("NEWS_DAILY_STATE", HERE / "state"))
UNIVERSE = Path(os.environ.get("NEWS_UNIVERSE", NEWS_DIR / "stocks_universe.json"))
CANONICAL_V2_2 = legacy.V2_DIR / "data_v2_2" / "full_canonical_news_v2_2.parquet"
PG_SH = NEWS_DIR.parent / "GroundTruth" / "scripts" / "pg.sh"  # bố cục PC1
if not PG_SH.exists():  # bố cục thư mục nộp: data_pipeline/ground_truth/h2_facts/scripts/pg.sh
    PG_SH = NEWS_DIR.parents[2] / "ground_truth" / "h2_facts" / "scripts" / "pg.sh"
PG_SH = Path(os.environ.get("NEWS_PG_SH", PG_SH))
VN_TZ = clean_sources.VN_TZ
KEYS = ["url", "ticker"]
MODEL = "gemini-3.8-flash-low"
V2_2_END = pd.Timestamp("2026-09-24", tz=VN_TZ)  # last publish day in news.news_articles (V2.2)
MAX_FETCH_ATTEMPTS = 4
MAX_LLM_ATTEMPTS = 3
MAX_ADJ_ATTEMPTS = 3
HTTP_HEADERS = {  # as the V1 content populators
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}
FIN_FIELDS = ["feat_revenue_vnd", "feat_net_profit_vnd", "feat_pre_tax_profit_vnd", "feat_yoy_growth_pct"]
FEAT_COLS = ["feat_shares_volume", "feat_deal_value_vnd", "feat_ownership_pct_target", "feat_ownership_pct_change",
             "feat_cash_dividend_pct", "feat_stock_dividend_pct", "feat_revenue_vnd", "feat_pre_tax_profit_vnd",
             "feat_net_profit_vnd", "feat_yoy_growth_pct"]
# LLM columns: names and types of news.news_articles (V2.2); audit_reasoning is in the V2.2 canonical parquet only
LLM_TEXT = ["primary_subject_entity", "target_entity_role", "growth_direction", "audit_reasoning", "rejection_reason",
            "relevance_scope", "catalyst_type", "sum_event_vi", "sum_context_vi", "sum_transmission_vi",
            "sum_event_en", "sum_context_en", "sum_transmission_en", "grounded_evidence", "financial_mechanism"]
LLM_COLS = (["primary_subject_entity", "target_entity_role", "growth_direction", "audit_reasoning", "is_useful",
             "rejection_reason", "relevance_scope", "catalyst_type"] + FEAT_COLS + ["record_date", "ex_rights_date"]
            + ["sum_event_vi", "sum_context_vi", "sum_transmission_vi", "sum_event_en", "sum_context_en",
               "sum_transmission_en", "grounded_evidence", "financial_mechanism"])

LLM_KINDS = {}
for col in LLM_COLS:
    if col == "is_useful":
        LLM_KINDS[col] = "bool"
    elif col in FEAT_COLS:
        LLM_KINDS[col] = "float"
    elif col in ("record_date", "ex_rights_date"):
        LLM_KINDS[col] = "date"
    else:
        LLM_KINDS[col] = "str"

# column -> kind; kinds: str, int, float, bool, ts_vn, ts_utc, date. Postgres types in PG_TYPES.
SCHEMA = {
    "url": "str", "ticker": "str", "article_id": "int", "source": "str", "title": "str", "sapo": "str",
    "publish_time": "ts_vn", "publish_time_raw": "str", "publish_time_source": "str", "listing_time_raw": "str",
    "content": "str", "content_cleaner": "str",
    "fetch_status": "str", "fetch_attempts": "int", "fetch_last_try": "ts_utc",
    "crawled_at": "ts_utc", "stage_status": "str", "filter_reason": "str",
    "llm_model": "str", "llm_at": "ts_utc", "llm_attempts": "int", "llm_error": "str", "llm_worker": "str",
    "llm_raw_json": "str",
    **LLM_KINDS,
    "adj_status": "str", "adj_attempts": "int", "adj_at": "ts_utc", "adj_error": "str", "adj_raw_json": "str",
    "updated_at": "ts_utc",
}
PG_TYPES = {"str": "text", "int": "bigint", "float": "double precision", "bool": "boolean",
            "ts_vn": "timestamptz", "ts_utc": "timestamptz", "date": "date"}
log = logging.getLogger("stage_a")


# ----------------------------------------------------------------------------------------------- basics
def article_id(url, ticker):
    """First 60 bits of sha1(url|ticker): unique per (url, ticker), always a positive int64."""
    return int(hashlib.sha1(f"{url}|{ticker}".encode("utf-8")).hexdigest()[:15], 16)


def now_utc():
    return pd.Timestamp.now(tz="UTC")


def universe(only=None):
    data = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    all_ = sorted({s for cat in data["categories"].values() for s in cat["symbols"]})
    if only:
        want = {t.strip().upper() for t in only if t.strip()}
        bad = want - set(all_)
        if bad:
            raise SystemExit(f"not in the 48-ticker universe: {sorted(bad)}")
        all_ = [t for t in all_ if t in want]
    return all_


@contextmanager
def vn_clock():
    """V1 crawlers turn epoch times into strings with datetime.fromtimestamp (host local zone): pin the process zone
    to Asia/Ho_Chi_Minh while they run so those strings are Vietnam time whatever the machine's zone is."""
    old = os.environ.get("TZ")
    os.environ["TZ"] = VN_TZ
    time.tzset()
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = old
        time.tzset()


def empty_frame():
    return coerce(pd.DataFrame({c: [] for c in SCHEMA}))


def coerce(df):
    """Enforce SCHEMA column set, order and dtypes (extra columns are kept at the end)."""
    df = df.copy()
    for c, kind in SCHEMA.items():
        s = df[c] if c in df else pd.Series([None] * len(df), index=df.index, dtype="object")
        if kind == "str":
            s = s.astype("object").where(s.notna(), None)
            s = s.map(lambda v: v if v is None or isinstance(v, str) else
                      (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)))
            s = s.astype("string")
        elif kind == "int":
            s = pd.to_numeric(s, errors="coerce").fillna(0).astype("int64")
        elif kind == "float":
            s = pd.to_numeric(s, errors="coerce").astype("float64")
        elif kind == "bool":
            s = s.map(to_bool).astype("boolean")
        elif kind == "ts_vn":
            s = pd.to_datetime(s, errors="coerce", utc=True).dt.tz_convert(VN_TZ)
        elif kind == "ts_utc":
            s = pd.to_datetime(s, errors="coerce", utc=True)
        elif kind == "date":
            s = s.map(to_date).astype("object")
        df[c] = s
    return df[list(SCHEMA) + [c for c in df.columns if c not in SCHEMA]]


def to_bool(v):
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA:
        return pd.NA
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    s = str(v).strip().lower()
    return True if s in ("true", "1", "yes") else False if s in ("false", "0", "no") else pd.NA


def to_date(v):
    """'YYYY-MM-DD' (LLM output) -> datetime.date, anything else (null, 'null', bad dates) -> None."""
    if v is None or v is pd.NA or (isinstance(v, float) and np.isnan(v)):
        return None
    if hasattr(v, "year") and not isinstance(v, str):
        return v.date() if hasattr(v, "date") and callable(v.date) else v
    ts = pd.to_datetime(str(v).strip()[:10], format="%Y-%m-%d", errors="coerce")
    return None if pd.isna(ts) else ts.date()


def load_state(path):
    return coerce(pd.read_parquet(path)) if Path(path).exists() else empty_frame()


def save_state(df, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".parquet.tmp")
    coerce(df).to_parquet(tmp, index=False)
    tmp.replace(path)


def read_meta(state_dir):
    p = Path(state_dir) / "meta.json"
    return json.loads(p.read_text()) if p.exists() else {}


def write_meta(state_dir, **kv):
    meta = {**read_meta(state_dir), **kv}
    p = Path(state_dir) / "meta.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(meta, indent=1, default=str))
    tmp.replace(p)


# ----------------------------------------------------------------------------------------------- DB (read)
def pg_query_text(sql):
    """Run one read-only query and return psql -At style text. psycopg2 + PG_* env vars if available, else the
    project's pg.sh (ssh to the DB host; credentials never leave it). Only SELECT/COPY(SELECT) is allowed."""
    head = sql.lstrip().lower()
    if not (head.startswith("select") or head.startswith("copy (select")):
        raise ValueError("read-only helper: SELECT only")
    if os.environ.get("PG_HOST"):
        try:
            import psycopg2
        except ImportError:
            psycopg2 = None
        if psycopg2:
            con = psycopg2.connect(host=os.environ["PG_HOST"], port=os.environ.get("PG_PORT", 5432),
                                   user=os.environ.get("PG_USER"), password=os.environ.get("PG_PASSWORD"),
                                   dbname=os.environ.get("PG_DATABASE"))
            try:
                con.set_session(readonly=True)
                cur = con.cursor()
                if head.startswith("copy"):
                    import io
                    buf = io.StringIO()
                    cur.copy_expert(sql, buf)
                    return buf.getvalue()
                cur.execute(sql)
                row_lines = []
                for r in cur.fetchall():
                    cells = []
                    for v in r:
                        if v is None:
                            cells.append("")
                        else:
                            cells.append(str(v))
                    row_lines.append("|".join(cells))
                return "\n".join(row_lines)
            finally:
                con.close()
    if not PG_SH.exists():
        raise RuntimeError("no DB access: set PG_* env vars (with psycopg2) or NEWS_PG_SH")
    out = subprocess.run([str(PG_SH), "-At", "-v", "ON_ERROR_STOP=1"], input=sql, capture_output=True, text=True,
                         timeout=300)
    if out.returncode != 0:
        raise RuntimeError(f"pg.sh failed (rc={out.returncode}): {out.stderr.strip()[:300]}")
    return out.stdout


def load_known_pairs(state_dir, refresh_days=30, use_db=True):
    """(url, ticker) pairs already in V2.2, read once and cached in state/known_v2_2.parquet (V2.2 is frozen).
    Sources: news.news_articles + news.news_context (DB, read-only) and the V2.2 canonical parquet (39,397 rows,
    which also holds articles V2.2 judged not useful) when it is on disk."""
    cache = Path(state_dir) / "known_v2_2.parquet"
    if cache.exists() and time.time() - cache.stat().st_mtime < refresh_days * 86400:
        k = pd.read_parquet(cache)
        return set(zip(k["url"], k["ticker"]))
    parts = []
    if use_db:
        try:
            import io
            txt = pg_query_text("copy (select url, ticker from news.news_articles union "
                                "select url, ticker from news.news_context) to stdout with csv header")
            parts.append(pd.read_csv(io.StringIO(txt), dtype=str))
            log.info("known V2.2 pairs from DB: %d", len(parts[-1]))
        except Exception as e:  # noqa: BLE001
            log.warning("V2.2 pairs from DB unavailable (%s)", str(e)[:200])
    if CANONICAL_V2_2.exists():
        parts.append(pd.read_parquet(CANONICAL_V2_2, columns=["url", "ticker"]).astype(str))
    if not parts:
        if cache.exists():
            log.warning("using stale cache %s", cache)
            k = pd.read_parquet(cache)
            return set(zip(k["url"], k["ticker"]))
        log.warning("no V2.2 pair list at all: nothing is skipped as already-known")
        return set()
    k = pd.concat(parts).drop_duplicates()
    cache.parent.mkdir(parents=True, exist_ok=True)
    k.to_parquet(cache, index=False)
    return set(zip(k["url"], k["ticker"]))


# ----------------------------------------------------------------------------------------------- 1. links
def pages_for_gap(hours):
    """Listing pages per source from the hours since the last successful crawl (catch-up after days off)."""
    if hours is None:
        hours = 10 ** 6
    for limit, pages in ((12, 1), (36, 2), (96, 4), (240, 8)):
        if hours <= limit:
            return pages
    return 15


def crawl_links(tickers, pages, alias_pages=None, min_year=None):
    """Listing rows from the V1 crawlers (CafeF search + aliases, TNCK tag API, Vietstock news API)."""
    cnl, tnck = legacy.v1_crawlers()
    alias_pages = alias_pages if alias_pages is not None else max(1, pages // 2)
    min_year = min_year or datetime.now(timezone.utc).year - 1
    rows = []
    with vn_clock():
        for t in tickers:
            try:
                rows += cnl.crawl_cafef_ticker(t, max_pages=pages, alias_pages=alias_pages)
            except Exception as e:  # noqa: BLE001
                log.warning("CafeF %s: %s", t, e)
            if t in tnck.TAG_MAP:
                try:
                    rows += tnck.crawl_ticker_tnck(t, tnck.TAG_MAP[t], min_year=min_year, max_pages=pages)
                except Exception as e:  # noqa: BLE001
                    log.warning("TNCK %s: %s", t, e)
        try:
            rows += cnl.crawl_vietstock(tickers, max_pages=pages)
        except Exception as e:  # noqa: BLE001
            log.warning("Vietstock: %s", e)
    return pd.DataFrame(rows)


def links_to_rows(links, known, since, crawled_at):
    """Listing rows -> new staging rows (status pending_fetch). Drops rows without http url, already in V2.2,
    or listed before `since` (CafeF listing time is the URL time; its real time comes from the page later)."""
    if links is None or links.empty:
        return empty_frame()
    df = links.copy()
    df = df[df["url"].fillna("").str.startswith("http")]
    df["ticker"] = df["ticker"].str.upper()
    df = df.drop_duplicates(KEYS)
    df["listing_time_raw"] = df["publish_time"].astype("object")
    lt = df["listing_time_raw"].map(clean_sources.to_vn)
    keep = lt.isna() | (lt >= since)
    df = df[keep]
    in_v2 = [(u, t) in known for u, t in zip(df["url"], df["ticker"])]
    n_known = int(np.sum(in_v2))
    df = df[~np.array(in_v2, dtype=bool)] if len(df) else df
    out = pd.DataFrame({
        "url": df["url"], "ticker": df["ticker"], "source": df["source"], "title": df["title"].fillna("").str.strip(),
        "sapo": df["sapo"] if "sapo" in df else None, "listing_time_raw": df["listing_time_raw"],
        "publish_time_raw": df["listing_time_raw"],
        "publish_time_source": df["source"].map({"vietstock": "vietstock_api", "tinnhanhchungkhoan": "tnck_api",
                                                  "cafef_search": "cafef_url"}),
        "publish_time": [clean_sources.to_vn(v) for v in df["listing_time_raw"]],
        "stage_status": "pending_fetch", "crawled_at": crawled_at, "adj_status": None,
    })
    out["article_id"] = [article_id(u, t) for u, t in zip(out["url"], out["ticker"])]
    log.info("links: %d listed, %d already in V2.2, %d older than %s dropped, %d candidate rows",
             len(links), n_known, int((~keep).sum()), since.date(), len(out))
    return coerce(out)


def merge_new(state, new):
    """Append rows whose (url, ticker) is not in the state yet (existing rows are never overwritten)."""
    if new.empty:
        return state, 0
    have = set(zip(state["url"], state["ticker"]))
    fresh = new[[(u, t) not in have for u, t in zip(new["url"], new["ticker"])]]
    if fresh.empty:
        return state, 0
    return coerce(pd.concat([state, fresh], ignore_index=True)), len(fresh)


# ----------------------------------------------------------------------------------------------- 2. content
def apply_page(df, idx, raw_html, url):
    """Fill content (+ CafeF page time) for rows idx of one URL from its HTML."""
    for i in idx:
        r = df.loc[i]
        res = clean_sources.article_from_html(raw_html, url, r["source"], r["ticker"], r["title"])
        df.at[i, "content"] = res["content"]
        df.at[i, "content_cleaner"] = res["content_cleaner"]
        if r["source"] == "cafef_search":
            ts = clean_sources.to_vn(res["page_time_raw"])
            if pd.notna(ts):
                df.at[i, "publish_time"] = ts
                df.at[i, "publish_time_raw"] = res["page_time_raw"]
                df.at[i, "publish_time_source"] = res["page_time_source"]
        df.at[i, "fetch_status"] = "ok"
        df.at[i, "stage_status"] = "fetched"


def fetch_contents(df, limit=0, delay=1.0, session=None, save=None, save_every=25):
    """Fetch every pending URL once (shared by the tickers of that URL). Temporary failures stay pending_fetch
    and are retried by later runs, up to MAX_FETCH_ATTEMPTS; dead links and exhausted retries -> filtered_out."""
    pend = df.index[df["stage_status"] == "pending_fetch"]
    urls = list(dict.fromkeys(df.loc[pend, "url"]))
    if limit:
        urls = urls[:limit]
    sess = session or requests.Session()
    sess.headers.update(HTTP_HEADERS)
    ok = 0
    for n, url in enumerate(urls, 1):
        idx = df.index[(df["url"] == url) & (df["stage_status"] == "pending_fetch")]
        df.loc[idx, "fetch_attempts"] = df.loc[idx, "fetch_attempts"] + 1
        df.loc[idx, "fetch_last_try"] = now_utc()
        try:
            resp = sess.get(clean_sources.fetch_url(url), timeout=15)
            reason = clean_sources.block_reason(resp.status_code, resp.text)
            raw = resp.text
        except Exception as e:  # noqa: BLE001
            reason, raw = f"error:{type(e).__name__}", None
        if reason is None:
            apply_page(df, idx, raw, url)
            ok += 1
        else:
            df.loc[idx, "fetch_status"] = reason
            final = reason.startswith("dead_link") or df.loc[idx, "fetch_attempts"].max() >= MAX_FETCH_ATTEMPTS
            if final:
                df.loc[idx, "stage_status"] = "filtered_out"
                df.loc[idx, "filter_reason"] = f"fetch_failed:{reason}"
            log.info("fetch %s -> %s%s", url, reason, " (final)" if final else "")
        df.loc[idx, "updated_at"] = now_utc()
        if save and n % save_every == 0:
            save(df)
        time.sleep(delay)
    log.info("content: %d urls tried, %d ok", len(urls), ok)
    return ok


# ----------------------------------------------------------------------------------------------- 3. Phase 1
def phase1_reason(publish_time, title, content, now=None, min_year=2020):
    """V2 Phase-1 rules (filter_stubs_and_dates.py) for one row; None = keep. Upper year bound = current year + 1
    (V2 used 2026); a publish time in the future and a bot-block/error page left in the text are also rejected."""
    stub = legacy.v2_phase1().is_pure_stub
    now = now if now is not None else pd.Timestamp.now(tz=VN_TZ)
    max_year = now.year + 1
    reasons = []
    if publish_time is None or pd.isna(publish_time):
        reasons.append("Thời gian xuất bản không xác định / Lỗi định dạng")
    elif publish_time.year < min_year:
        reasons.append(f"Mốc thời gian trước năm {min_year} (Năm {publish_time.year})")
    elif publish_time.year > max_year:
        reasons.append(f"Mốc thời gian ngoài năm {max_year} (Năm {publish_time.year})")
    elif publish_time > now + pd.Timedelta(hours=1):
        reasons.append(f"Thời gian xuất bản ở tương lai ({publish_time.isoformat()})")
    is_stub, detail = stub(title, content)
    if is_stub:
        reasons.append(detail)
    low = (content or "")[:3000].lower()
    hit = next((m for m in clean_sources.BLOCK_MARKERS if m in low), None)
    if hit:
        reasons.append(f"Trang chặn bot / trang lỗi ({hit})")
    return " | ".join(reasons) or None


def apply_phase1(df, now=None):
    idx = df.index[df["stage_status"] == "fetched"]
    n = 0
    for i in idx:
        reason = phase1_reason(df.at[i, "publish_time"], df.at[i, "title"], df.at[i, "content"], now)
        if reason:
            df.at[i, "stage_status"] = "filtered_out"
            df.at[i, "filter_reason"] = reason
            df.at[i, "updated_at"] = now_utc()
            n += 1
    log.info("phase 1: %d checked, %d filtered out", len(idx), n)
    return n


# ----------------------------------------------------------------------------------------------- 4. LLM extraction
def prompt_row(r):
    pt = r["publish_time"]
    return {"article_id": int(r["article_id"]), "ticker": r["ticker"], "title": r["title"],
            "publish_time": pt.isoformat() if pd.notna(pt) else "", "source": r["source"], "url": r["url"],
            "content": r["content"]}


def llm_todo(df):
    m = (df["stage_status"] == "fetched") | ((df["stage_status"] == "llm_failed")
                                             & (df["llm_attempts"] < MAX_LLM_ATTEMPTS))
    return df[m].sort_values("publish_time", ascending=False, na_position="last")


def make_batches(rows):
    """V2 dynamic batching, verbatim (run_shard_agy.build_dynamic_batches): 1-5 articles, <= 12,000 content chars,
    articles >= 8,000 chars alone, no truncation."""
    rsa = legacy.v2_phase2()[2]
    return rsa.build_dynamic_batches(rows, max_chars=12000, max_articles=5)


def match_items(batch, items):
    """Map LLM array items to batch rows by article_id; when the array has exactly one item per article, items
    whose id was mangled fall back to their position (the prompt asks for the same order)."""
    ids = [r["article_id"] for r in batch]
    got = {}
    for k, it in enumerate(items or []):
        if not isinstance(it, dict):
            continue
        try:
            aid = int(str(it.get("article_id")).strip())
        except (TypeError, ValueError):
            aid = None
        if aid in ids and aid not in got:
            got[aid] = it
    if items and len(items) == len(batch):
        for k, aid in enumerate(ids):
            it = items[k]
            if aid not in got and isinstance(it, dict) and it not in got.values():
                log.warning("article_id %s: matched by position (LLM wrote %r)", aid, it.get("article_id"))
                got[aid] = it
    return got


def flatten_llm(orig, item, model, worker):
    """worker_runner.normalize_llm_record (verbatim) -> the LLM columns of the staging row."""
    wr = legacy.v2_phase2()[1]
    rec = wr.normalize_llm_record(orig, item, model, worker)
    out = {}
    for c in LLM_COLS:  # V2.2 types: text / boolean / double precision / date
        v = rec.get(c)
        kind = SCHEMA[c]
        if kind == "float":
            v = pd.to_numeric(v, errors="coerce") if v is not None and not isinstance(v, (list, dict)) else np.nan
            v = float(v) if pd.notna(v) else np.nan
        elif kind == "bool":
            v = to_bool(v)
        elif kind == "date":
            v = to_date(v)
        elif v is not None and not isinstance(v, str):
            v = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)
        out[c] = v
    out["llm_raw_json"] = rec["raw_llm_json"]
    return out


def needs_adjudication(row):
    vals = [row.get(c) for c in FIN_FIELDS]
    nonzero = any(v is not None and not pd.isna(v) and float(v) != 0.0 for v in vals)
    return nonzero or row.get("catalyst_type") == "earnings_release"


def apply_llm_result(df, batch, res, model):
    """Write one extraction call's outcome into df. Returns number of articles done."""
    rsa = legacy.v2_phase2()[2]
    items = rsa.extract_json_array(res.text) if res.ok else None
    got = match_items(batch, items) if isinstance(items, list) else {}
    done = 0
    t = now_utc()
    for r in batch:
        i = df.index[df["article_id"] == r["article_id"]][0]
        df.at[i, "llm_attempts"] = int(df.at[i, "llm_attempts"]) + 1
        df.at[i, "llm_at"] = t
        df.at[i, "llm_model"] = model
        df.at[i, "llm_worker"] = f"stage_a_{res.account}"
        df.at[i, "updated_at"] = t
        if r["article_id"] in got:
            flat = flatten_llm(r, got[r["article_id"]], model, f"stage_a_{res.account}")
            for c, v in flat.items():
                df.at[i, c] = v
            df.at[i, "stage_status"] = "llm_done"
            df.at[i, "llm_error"] = None
            df.at[i, "adj_status"] = "pending" if needs_adjudication(flat) else "not_needed"
            done += 1
        else:
            df.at[i, "stage_status"] = "llm_failed"
            df.at[i, "llm_error"] = (res.error or ("unparsable output" if items is None else "id missing in output"))[:500]
    return done


# ----------------------------------------------------------------------------------------------- 5. financial check
def adj_sides(aid):
    """Which side (A/B) shows the V2-style value: fixed per article (sha1), like the seeded shuffle of V2.2."""
    return ("v2", "v1") if int(hashlib.sha1(str(aid).encode()).hexdigest(), 16) % 2 else ("v1", "v2")


def adjudication_row(r):
    """Input of adjudicate_financials_v2_2.build_adjudication_prompt with the V1 side empty (new articles have no
    V1 extraction): the empty side prints as 'null'. key_A/key_B keep the V2.2 meaning (v1/v2), so
    merge_adjudication_v2_2 can be reused unchanged in stage B."""
    key_a, key_b = adj_sides(r["article_id"])
    row = {"article_id": int(r["article_id"]), "ticker": r["ticker"], "title": r["title"], "content": r["content"],
           "key_A": key_a, "key_B": key_b}
    for c in FIN_FIELDS:
        v2 = r[c] if pd.notna(r[c]) else None
        row[f"{c}_A"] = v2 if key_a == "v2" else None
        row[f"{c}_B"] = v2 if key_b == "v2" else None
    return row


def adj_todo(df):
    m = (df["stage_status"].isin(["llm_done", "processed"]) & (df["adj_status"] == "pending")) | (
        (df["adj_status"] == "failed") & (df["adj_attempts"] < MAX_ADJ_ATTEMPTS))
    return df[m].sort_values("publish_time", ascending=False, na_position="last")


def apply_adj_result(df, row, res):
    adj = legacy.v2_adjudication()
    parsed = adj.extract_adjudication_json(res.text) if res.ok else None
    i = df.index[df["article_id"] == row["article_id"]][0]
    t = now_utc()
    df.at[i, "adj_attempts"] = int(df.at[i, "adj_attempts"]) + 1
    df.at[i, "adj_at"] = t
    df.at[i, "updated_at"] = t
    if parsed and "adjudication" in parsed:
        rec = {"article_id": row["article_id"], "ticker": row["ticker"], "key_A": row["key_A"], "key_B": row["key_B"],
               "adjudication": parsed["adjudication"], "duration_sec": res.seconds, "timestamp": t.isoformat(),
               "account": res.account, "variant": "v1_empty",
               **{k: v for k, v in row.items() if k.endswith("_A") or k.endswith("_B")}}
        df.at[i, "adj_raw_json"] = json.dumps(rec, ensure_ascii=False, default=str)
        df.at[i, "adj_status"] = "done"
        df.at[i, "adj_error"] = None
        return 1
    df.at[i, "adj_status"] = "failed"
    df.at[i, "adj_error"] = (res.error or "unparsable adjudication output")[:500]
    return 0


# ----------------------------------------------------------------------------------------------- LLM driver
def run_jobs(jobs, workers, on_result):
    """Run (payload, fn) jobs with at most `workers` in flight; results are applied in this thread.
    Stops submitting on QuotaExhausted (the remaining rows stay in their status for the next run)."""
    it = iter(jobs)
    inflight, stop = {}, False
    with cf.ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        while True:
            while not stop and len(inflight) < max(1, workers):
                job = next(it, None)
                if job is None:
                    break
                inflight[ex.submit(job[1])] = job
            if not inflight:
                return stop
            done, _ = cf.wait(inflight, return_when=cf.FIRST_COMPLETED)
            for f in done:
                job = inflight.pop(f)
                try:
                    on_result(job[0], f.result())
                except QuotaExhausted as e:
                    log.warning("LLM stopped: %s", e)
                    stop = True


def llm_steps(df, client, budget, workers=1, model=MODEL, save=None, dry_run_dir=None):
    """Adjudications pending from earlier runs, then extraction, then the new adjudications; at most `budget`
    LLM calls in total. dry_run_dir: write prompts there instead of calling the LLM."""
    ps = legacy.v2_phase2()[0]
    adj = legacy.v2_adjudication()
    used = {"calls": 0, "done": 0, "adj": 0}

    def adj_pass():
        rows = [adjudication_row(r) for _, r in adj_todo(df).iterrows()]
        rows = rows[:max(0, budget - used["calls"])]
        if not rows:
            return
        if dry_run_dir:
            for row in rows:
                (dry_run_dir / f"adj_{row['article_id']}.txt").write_text(adj.build_adjudication_prompt(row))
            used["calls"] += len(rows)
            return
        used["calls"] += len(rows)

        def on(row, res):
            used["adj"] += apply_adj_result(df, row, res)
            log.info("adjudication %s %s: %s (%s, %.0fs)", row["article_id"], row["ticker"],
                     "ok" if df.loc[df["article_id"] == row["article_id"], "adj_status"].iloc[0] == "done"
                     else "FAILED", res.account, res.seconds)
            if save:
                save(df)
        run_jobs([(row, (lambda p=adj.build_adjudication_prompt(row): client.call(p))) for row in rows], workers, on)

    adj_pass()
    rows = [prompt_row(r) for _, r in llm_todo(df).iterrows()]
    batches = make_batches(rows)[:max(0, budget - used["calls"])]
    if batches:
        used["calls"] += len(batches)
        if dry_run_dir:
            for k, b in enumerate(batches):
                (dry_run_dir / f"batch_{k:03d}.txt").write_text(ps.format_batch_prompt(b))
        else:
            def on_batch(batch, res):
                n = apply_llm_result(df, batch, res, model)
                used["done"] += n
                log.info("extraction batch of %d (%d chars): %d ok (%s, %.0fs)%s", len(batch),
                         sum(len(r["content"]) for r in batch), n, res.account, res.seconds,
                         "" if res.ok else f" error={res.error[:120]}")
                if save:
                    save(df)
            run_jobs([(b, (lambda p=ps.format_batch_prompt(b): client.call(p))) for b in batches], workers, on_batch)
    adj_pass()
    log.info("LLM: %d calls planned, %d articles extracted, %d adjudicated", used["calls"], used["done"], used["adj"])
    return used


# ----------------------------------------------------------------------------------------------- DB (write, optional)
def ddl():
    col_defs = []
    for c, k in SCHEMA.items():
        col_def = f"{c} {PG_TYPES[k]}"
        if c in KEYS + ["article_id", "stage_status"]:
            col_def = col_def + " NOT NULL"
        col_defs.append(col_def)
    cols = ",\n  ".join(col_defs)
    return f"CREATE TABLE IF NOT EXISTS news.news_daily_stage (\n  {cols},\n  PRIMARY KEY (url, ticker)\n);"


def upsert_sql():
    cols = list(SCHEMA)
    upd = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols if c not in KEYS)
    return (f"INSERT INTO news.news_daily_stage ({', '.join(cols)}) VALUES %s "
            f"ON CONFLICT (url, ticker) DO UPDATE SET {upd}")


def db_values(df):
    out = []
    for r in coerce(df)[list(SCHEMA)].itertuples(index=False):
        vals = []
        for v in r:
            if v is pd.NA or v is pd.NaT or (isinstance(v, float) and np.isnan(v)):
                vals.append(None)
            elif isinstance(v, pd.Timestamp):
                vals.append(v.to_pydatetime())
            elif isinstance(v, np.generic):
                vals.append(v.item())
            else:
                vals.append(v)
        out.append(tuple(vals))
    return out


def upsert_db(df):
    """Upsert rows into news.news_daily_stage (psycopg2, PG_* env). Only with --db; the table must exist (ddl())."""
    import psycopg2
    from psycopg2.extras import execute_values
    con = psycopg2.connect(host=os.environ["PG_HOST"], port=os.environ.get("PG_PORT", 5432),
                           user=os.environ["PG_USER"], password=os.environ.get("PG_PASSWORD"),
                           dbname=os.environ["PG_DATABASE"])
    try:
        with con, con.cursor() as cur:
            execute_values(cur, upsert_sql(), db_values(df), page_size=200)
    finally:
        con.close()
    return len(df)


# ----------------------------------------------------------------------------------------------- orchestration
def ready_for_stage_b(df):
    """Rows stage B should process: LLM done, financial check finished or not needed (or given up)."""
    adj_final = df["adj_status"].isin(["done", "not_needed"]) | (
        (df["adj_status"] == "failed") & (df["adj_attempts"] >= MAX_ADJ_ATTEMPTS))
    return df[(df["stage_status"] == "llm_done") & adj_final].copy()


def mark_processed(keys, state_path=None):
    """Called by stage B after it stored rows: stage_status -> processed for these (url, ticker) pairs."""
    state_path = Path(state_path or STATE_DIR / "stage.parquet")
    with run_lock(state_path.parent):
        df = load_state(state_path)
        want = set(map(tuple, keys))
        m = [(u, t) in want for u, t in zip(df["url"], df["ticker"])]
        df.loc[m, "stage_status"] = "processed"
        df.loc[m, "updated_at"] = now_utc()
        save_state(df, state_path)
    return int(np.sum(m))


@contextmanager
def run_lock(state_dir, wait=False):
    Path(state_dir).mkdir(parents=True, exist_ok=True)
    fh = open(Path(state_dir) / "stage_a.lock", "a")
    try:
        portable_lock.lock(fh, block=wait)
    except BlockingIOError:
        fh.close()
        raise SystemExit(2)
    try:
        yield
    finally:
        portable_lock.unlock(fh)
        fh.close()


def setup_logging(state_dir):
    logs = Path(state_dir) / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    f = logs / f"stage_a_{datetime.now(timezone.utc):%Y%m%d_%H%M%S}.log"
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    for h in (logging.FileHandler(f, encoding="utf-8"), logging.StreamHandler(sys.stdout)):
        h.setFormatter(fmt)
        root.addHandler(h)
    return f


def run_stage_a(tickers=None, pages=None, since=None, max_llm_calls=400, agy_cmds=("agy-as acc4",), workers=1,
                state_path=None, dry_run=False, skip_crawl=False, content_limit=0, delay=1.0, use_db_known=True,
                db=False, timeout=240, max_quota_wait=3600):
    """One stage-A run. Returns the rows ready for stage B (see ready_for_stage_b). For run_daily.py."""
    state_path = Path(state_path or STATE_DIR / "stage.parquet")
    state_dir = state_path.parent
    with run_lock(state_dir):
        df = load_state(state_path)
        before = df[["url", "ticker", "updated_at"]].copy()
        meta = read_meta(state_dir)
        save = (lambda d: save_state(d, state_path))
        t_run = now_utc()
        if not skip_crawl:
            last = pd.Timestamp(meta["last_crawl_ok_utc"]) if meta.get("last_crawl_ok_utc") else None
            gap_h = (t_run - last).total_seconds() / 3600 if last is not None else None
            n_pages = pages or pages_for_gap(gap_h)
            since = pd.Timestamp(since, tz=VN_TZ) if since else (
                (last.tz_convert(VN_TZ) - pd.Timedelta(days=3)) if last is not None else V2_2_END)
            codes = universe(tickers)
            log.info("crawl %d tickers, %d page(s)/source (last ok crawl %s), listings since %s", len(codes),
                     n_pages, last, since)
            known = load_known_pairs(state_dir, use_db=use_db_known)
            links = crawl_links(codes, n_pages)
            df, n_new = merge_new(df, links_to_rows(links, known, since, t_run))
            log.info("state: %d new rows, %d total", n_new, len(df))
            save(df)
            if len(links):
                write_meta(state_dir, last_crawl_ok_utc=t_run.isoformat(), last_pages=n_pages)
        fetch_contents(df, limit=content_limit, delay=delay, save=save)
        apply_phase1(df)
        save(df)
        dry_dir = None
        if dry_run:
            dry_dir = state_dir / "dry_run"
            dry_dir.mkdir(exist_ok=True)
            llm_steps(df, None, max_llm_calls, dry_run_dir=dry_dir)
            log.info("dry run: prompts written to %s, no LLM call", dry_dir)
        elif max_llm_calls > 0:
            client = AgyClient([shlex.split(c) for c in agy_cmds], model=MODEL, timeout=timeout,
                               max_quota_wait=max_quota_wait)
            llm_steps(df, client, max_llm_calls, workers=workers, save=save)
        save(df)
        log.info("status counts: %s", df["stage_status"].value_counts().to_dict())
        log.info("adj counts: %s", df["adj_status"].value_counts(dropna=False).to_dict())
        if db and not dry_run:
            touched = df.merge(before, on=KEYS, how="left", suffixes=("", "_old"))
            touched = touched[touched["updated_at_old"].isna() | (touched["updated_at"] != touched["updated_at_old"])]
            log.info("DB upsert: %d rows", upsert_db(touched[list(SCHEMA)]))
        write_meta(state_dir, last_run_utc=now_utc().isoformat())
        return ready_for_stage_b(df)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tickers", help="comma list (default: all 48)")
    ap.add_argument("--pages", type=int, help="listing pages per source (default: from hours since last crawl)")
    ap.add_argument("--since", help="drop listings older than this date (default: last crawl - 3 days, "
                                    "or the end of V2.2 on the first run)")
    ap.add_argument("--max-llm-calls", type=int, default=400)
    ap.add_argument("--agy-cmd", default=os.environ.get("STAGE_A_AGY_CMD", "agy-as acc4"),
                    help='command prefix; several comma-separated prefixes rotate (e.g. "agy-as acc4,agy-as acc5")')
    ap.add_argument("--workers", type=int, default=1, help="LLM calls in flight")
    ap.add_argument("--timeout", type=int, default=240, help="hard limit per LLM call (s)")
    ap.add_argument("--out", help="staging parquet (default state/stage.parquet)")
    ap.add_argument("--db", action="store_true", help="also upsert touched rows into news.news_daily_stage")
    ap.add_argument("--dry-run", action="store_true", help="no LLM call (prompts written to state/dry_run/), no DB")
    ap.add_argument("--skip-crawl", action="store_true", help="only process rows already in the state")
    ap.add_argument("--content-limit", type=int, default=0, help="max URLs fetched this run (0 = all)")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between article fetches")
    ap.add_argument("--no-db-known", action="store_true", help="do not read V2.2 (url, ticker) pairs from the DB")
    ap.add_argument("--print-ddl", action="store_true", help="print CREATE TABLE for news.news_daily_stage and exit")
    a = ap.parse_args(argv)
    if a.print_ddl:
        print(ddl())
        return 0
    state_path = Path(a.out) if a.out else STATE_DIR / "stage.parquet"
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # finally-blocks and save() still run
    logf = setup_logging(state_path.parent)
    log.info("log file %s", logf)
    ready = run_stage_a(tickers=a.tickers.split(",") if a.tickers else None, pages=a.pages, since=a.since,
                        max_llm_calls=a.max_llm_calls, agy_cmds=[c.strip() for c in a.agy_cmd.split(",") if c.strip()],
                        workers=a.workers, state_path=state_path, dry_run=a.dry_run, skip_crawl=a.skip_crawl,
                        content_limit=a.content_limit, delay=a.delay, use_db_known=not a.no_db_known, db=a.db,
                        timeout=a.timeout)
    log.info("rows ready for stage B: %d", len(ready))
    return 0


if __name__ == "__main__":
    sys.exit(main())
