#!/usr/bin/env python3
"""
News/daily/stage_b.py — stage B of the daily News pipeline (DESIGN.md §3 steps 6-13).

Input : stage A rows (state/stage.parquet, stage_status == 'llm_done').
Output: rows with the 102 columns of news.news_articles_v2_4 + pipeline_version, crawled_at,
        processed_at; bge-m3 embeddings (1024-d); media attention rows for the affected
        (ticker, trade_date, decision_regime).

Rules = News V2.3 (bge-m3, clustering 0.787 without the catalyst-family rule, NLI vi = bge-m3);
history = News V2.4 (News/v2/data_v2_4, which already holds every daily row processed before
2026-10-21 under the old V2.2 rules) + the rows processed since (state/live_*.parquet).
All math comes from News/v2 (see v2_steps.py for the reuse / vendoring map).

CLI
  stage_b.py run [--in stage.parquet] [--out DIR] [--device auto|cpu|cuda] [--push-db]
      --out DIR  : file mode. Writes DIR/{articles,embeddings,media}.parquet; touches no state.
      no --out   : production. Upserts state/live_*.parquet, marks the stage rows
                   'processed' in stage.parquet (under state/stage.lock), optionally pushes to DB.
  stage_b.py backfill-labels [--hours 72] [--push-db]   label_cluster_* for rows older than 72 h
  stage_b.py refresh-history [--history-source auto|files|db]
  stage_b.py push-db        push state/live_*.parquet to news.*_live (upsert, one transaction)
  stage_b.py print-ddl      DDL of the three *_live tables (push_to_db runs it first: CREATE ... IF NOT EXISTS)

state/daily_*.parquet and news.*_daily hold the rows processed under V2.2 rules up to 2026-10-21;
they are an archive now (those rows are in V2.4) and are never written again.
"""
from __future__ import annotations

import argparse
import io
import json
import logging
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

DAILY_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DAILY_DIR))
import portable_lock  # noqa: E402
import v2_steps as S  # noqa: E402

log = logging.getLogger("stage_b")

PIPELINE_VERSION = "daily-b/2.0 (V2.3 rules)"
TZ = "Asia/Ho_Chi_Minh"
STATE_DIR = DAILY_DIR / "state"
STAGE_PATH = STATE_DIR / "stage.parquet"
STAGE_LOCK = STATE_DIR / "stage_a.lock"  # same file as stage_a.run_lock: one writer of stage.parquet at a time
HISTORY_CACHE = STATE_DIR / "history_cache_v2_4.parquet"
HISTORY_EMB = STATE_DIR / "history_cache_v2_4_emb.npz"
OHLCV_CACHE = STATE_DIR / "ohlcv_cache.parquet"
LIVE_ARTICLES = STATE_DIR / "live_articles.parquet"
LIVE_EMB = STATE_DIR / "live_embeddings.parquet"
LIVE_MEDIA = STATE_DIR / "live_media.parquet"
BASE_CANONICAL = S.V2_DIR / "data_v2_4" / "full_canonical_news_v2_4.parquet"
BASE_EMB = S.V2_DIR / "data_v2_4" / "embeddings_bgem3_v2_4.npz"
DB_BASE = {"articles": "news.news_articles_v2_4", "context": "news.news_context_v2_4",
           "embeddings": "news.news_embeddings_v2_4", "media": "news.news_media_attention_v2_4"}
DB_LIVE = {"articles": "news.news_articles_live", "embeddings": "news.news_embeddings_live",
           "media": "news.news_media_attention_live"}
PG_SH = DAILY_DIR.parent.parent / "GroundTruth" / "scripts" / "pg.sh"  # bố cục PC1
if not PG_SH.exists():  # bố cục thư mục nộp: data_pipeline/ground_truth/h2_facts/scripts/pg.sh
    PG_SH = DAILY_DIR.parents[3] / "ground_truth" / "h2_facts" / "scripts" / "pg.sh"

# exactly the columns of news.news_articles / news_articles_v2_4 (information_schema, ordinal order)
ARTICLE_COLUMNS = [
    "article_id", "ticker", "publish_time", "source", "url", "title", "content", "primary_subject_entity",
    "target_entity_role", "growth_direction", "is_useful", "rejection_reason", "relevance_scope",
    "catalyst_type", "feat_shares_volume", "feat_deal_value_vnd", "feat_ownership_pct_target",
    "feat_ownership_pct_change", "feat_cash_dividend_pct", "feat_stock_dividend_pct", "feat_revenue_vnd",
    "feat_pre_tax_profit_vnd", "feat_net_profit_vnd", "feat_yoy_growth_pct", "record_date", "ex_rights_date",
    "sum_event_vi", "sum_context_vi", "sum_transmission_vi", "sum_event_en", "sum_context_en",
    "sum_transmission_en", "grounded_evidence", "financial_mechanism", "nli_sim_financial_vi",
    "nli_sim_procedural_vi", "nli_margin_vi", "nli_p_entail_material_en", "nli_p_entail_procedural_en",
    "nli_margin_en", "nli_consensus_score", "is_quality_approved", "data_quality_flag", "market_session_regime",
    "mask_net_profit", "mask_revenue", "mask_pre_tax_profit", "mask_yoy_growth", "mask_cash_dividend",
    "mask_stock_dividend", "mask_shares_volume", "mask_deal_value", "mask_ownership_pct_target",
    "mask_ownership_pct_change", "text_summary_vi", "text_summary_en", "is_entity_aligned", "time_of_day_bucket",
    "effective_trade_date", "effective_session", "is_trading_day_published", "is_company_subject",
    "is_counterparty_news", "is_sector_macro_news", "is_context_relevant", "is_suspected_intraday_lookahead",
    "cluster_id_causal", "cluster_size_causal", "log_cluster_size_causal", "is_cluster_head_causal",
    "minutes_since_first_article", "herfindahl_media_index_causal", "news_velocity_30m_eligible",
    "news_velocity_60m_eligible", "news_velocity_30m_raw", "news_velocity_60m_raw", "publish_time_precision",
    "is_multi_ticker_digest", "digest_target_snippet", "is_dom_contaminated", "feat_sanity_flags",
    "catalyst_group", "label_cluster_final_size", "label_cluster_final_n_sources",
    "label_cluster_final_size_useful", "label_cluster_span_hours", "catalyst_type_fixed",
    "growth_direction_fixed", "relabel_rule_flags", "feat_revenue_vnd_adj", "mask_revenue_adj",
    "adj_source_revenue", "feat_net_profit_vnd_adj", "mask_net_profit_adj", "adj_source_net_profit",
    "feat_pre_tax_profit_vnd_adj", "mask_pre_tax_profit_adj", "adj_source_pre_tax_profit",
    "feat_yoy_growth_pct_adj", "mask_yoy_growth_adj", "adj_source_yoy_growth", "adj_sanity_flags",
]
EXTRA_COLUMNS = ["pipeline_version", "crawled_at", "processed_at"]
OUTPUT_COLUMNS = ARTICLE_COLUMNS + EXTRA_COLUMNS
MEDIA_COLUMNS = [
    "ticker", "trade_date", "decision_regime", "cutoff_timestamp", "window_start_timestamp",
    "company_news_volume_total", "company_news_volume_useful", "company_news_volume_noise", "useful_news_ratio",
    "counterparty_news_volume", "sector_macro_context_volume", "total_context_volume", "unique_sources_count",
    "media_source_hhi", "max_cluster_size_so_far", "max_minutes_since_first_article", "news_velocity_30m_sum",
    "news_velocity_60m_sum", "has_earnings_news", "has_corporate_action", "has_debt_news",
]
MEDIA_KEY = ["ticker", "trade_date", "decision_regime"]
LABEL_COLUMNS = ["label_cluster_final_size", "label_cluster_final_n_sources",
                 "label_cluster_final_size_useful", "label_cluster_span_hours"]
INT_COLUMNS = [c for c in ARTICLE_COLUMNS if c.startswith("mask_")] + [
    "cluster_size_causal", "news_velocity_30m_eligible", "news_velocity_60m_eligible",
    "news_velocity_30m_raw", "news_velocity_60m_raw"]
DATE_COLUMNS = ["record_date", "ex_rights_date", "effective_trade_date"]

# columns a history row needs (clustering replay, media windows, label backfill)
HIST_COLS = ["article_id", "ticker", "publish_time", "source", "catalyst_type", "is_useful",
             "is_company_subject", "is_counterparty_news", "is_sector_macro_news", "is_context_relevant",
             "cluster_id_causal", "is_cluster_head_causal", "cluster_size_causal", "minutes_since_first_article",
             "news_velocity_30m_eligible", "news_velocity_60m_eligible", "effective_trade_date"]
CLUSTER_WINDOW = timedelta(hours=S.MAX_CLUSTER_LIFESPAN_HOURS + 1)


# ==============================================================================
# History (V2.4 + rows processed since, state/live_*)
# ==============================================================================
@dataclass
class History:
    """rows: HIST_COLS + _dt (naive local datetime) + _grp/_key (tie order);
    emb: float32 [len(rows), 1024] aligned with rows."""
    rows: pd.DataFrame
    emb: np.ndarray

    @staticmethod
    def empty() -> "History":
        rows = pd.DataFrame({c: pd.Series(dtype="object") for c in HIST_COLS})
        rows["_dt"] = pd.Series(dtype="datetime64[ns]")
        rows["_grp"] = pd.Series(dtype="int64")
        rows["_key"] = pd.Series(dtype="int64")
        return History(rows, np.zeros((0, S.EMB_DIM), dtype=np.float32))

    def without(self, article_ids) -> "History":
        keep = ~self.rows["article_id"].isin(set(article_ids)).values
        return History(self.rows[keep].reset_index(drop=True), self.emb[keep])

    def concat(self, other: "History") -> "History":
        if len(other.rows) == 0:
            return self
        if len(self.rows) == 0:
            return other
        rows = pd.concat([self.rows, other.rows], ignore_index=True)
        return History(rows, np.vstack([self.emb, other.emb]))


def _finish_history(rows: pd.DataFrame, emb: np.ndarray, grp: int, key: np.ndarray) -> History:
    rows = rows[HIST_COLS].copy().reset_index(drop=True)
    rows["_dt"] = S.parse_dt(rows["publish_time"])
    rows["_grp"] = grp
    rows["_key"] = np.asarray(key, dtype=np.int64)
    return History(rows, np.asarray(emb, dtype=np.float32))


def history_from_files(canonical=BASE_CANONICAL, emb_npz=BASE_EMB) -> History:
    """Complete V2.4 history (all 40,624 canonical rows). Tie order = file order, the order the
    V2.4 clustering broke ties in (build_v2_3_recluster.run_clustering: stable sort by ticker, time)."""
    df = pd.read_parquet(canonical, columns=HIST_COLS)
    z = np.load(emb_npz)
    pos = pd.Series(np.arange(len(z["article_id"])), index=z["article_id"])
    emb = z["emb"][pos.loc[df["article_id"]].values]
    return _finish_history(df, emb, 0, np.arange(len(df)))


def _pg_copy(sql: str) -> pd.DataFrame:
    """Read-only query -> DataFrame. psycopg2 with PG_* env if available, else
    GroundTruth/scripts/pg.sh (ssh minipc, creds stay there)."""
    try:
        import psycopg2  # noqa: F401
        have_pg = bool(os.environ.get("PG_HOST"))
    except ImportError:
        have_pg = False
    if have_pg:
        with _pg_conn() as conn, conn.cursor() as cur:
            buf = io.StringIO()
            cur.copy_expert(f"COPY ({sql}) TO STDOUT WITH CSV HEADER", buf)
            buf.seek(0)
            return pd.read_csv(buf)
    out = subprocess.run([str(PG_SH), "-q"], input=f"\\copy ({sql}) to stdout with csv header\n",
                         capture_output=True, text=True, env={**os.environ, "PGT": "900"})
    if out.returncode != 0:
        raise RuntimeError(f"pg read failed: {out.stderr[-500:]}")
    return pd.read_csv(io.StringIO(out.stdout))


def history_from_db() -> History:
    """V2.4 rows from news.news_articles_v2_4 UNION news.news_context_v2_4 (+ news.news_embeddings_v2_4).
    NOTE: the DB holds only train-ready + context rows (25,747 of 40,624 canonical rows),
    so velocities *_raw and cluster replay near the V2.4 boundary are incomplete."""
    cols = ", ".join(HIST_COLS)
    df = _pg_copy(f"select {cols} from {DB_BASE['articles']} union all select {cols} from {DB_BASE['context']}")
    df = df.drop_duplicates("article_id").sort_values(["ticker", "publish_time", "article_id"]).reset_index(drop=True)
    e = _pg_copy(f"select article_id, emb::text as emb from {DB_BASE['embeddings']}")
    e = e.set_index("article_id")["emb"]
    emb = np.stack([np.asarray(json.loads(v), dtype=np.float32) for v in e.loc[df["article_id"]].values])
    df["publish_time"] = pd.to_datetime(df["publish_time"], utc=True).dt.tz_convert(TZ).dt.strftime("%Y-%m-%dT%H:%M:%S+07:00")
    for b in ("is_useful", "is_company_subject", "is_counterparty_news", "is_sector_macro_news",
              "is_context_relevant", "is_cluster_head_causal"):
        df[b] = df[b].astype(str).str.lower().isin(["t", "true"])
    df["effective_trade_date"] = df["effective_trade_date"].astype(str)
    return _finish_history(df, emb, 0, np.arange(len(df)))


def refresh_history_cache(source: str = "auto") -> History:
    if source == "auto":
        source = "files" if BASE_CANONICAL.exists() and BASE_EMB.exists() else "db"
    h = history_from_files() if source == "files" else history_from_db()
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    rows = h.rows.drop(columns=["_dt"])
    rows.attrs = {}
    _atomic_parquet(rows.assign(_source=source), HISTORY_CACHE)
    np.savez_compressed(HISTORY_EMB, article_id=h.rows["article_id"].to_numpy(np.int64), emb=h.emb)
    log.info("history cache refreshed from %s: %d rows", source, len(h.rows))
    return h


def load_base_history(source: str = "auto", max_age_days: float = 30.0) -> History:
    """Cached V2.4 history; rebuilt when missing or older than max_age_days (V2.4 files do not change)."""
    fresh = HISTORY_CACHE.exists() and HISTORY_EMB.exists() and \
        (time.time() - HISTORY_CACHE.stat().st_mtime) < max_age_days * 86400
    if not fresh:
        return refresh_history_cache(source)
    rows = pd.read_parquet(HISTORY_CACHE).drop(columns=["_source"], errors="ignore")
    rows["_dt"] = S.parse_dt(rows["publish_time"])
    z = np.load(HISTORY_EMB)
    assert (z["article_id"] == rows["article_id"].values).all(), "history cache emb misaligned"
    assert z["emb"].shape[1] == S.EMB_DIM, "history cache has the wrong embedding size"
    return History(rows, z["emb"].astype(np.float32))


def history_from_live(articles: pd.DataFrame, emb: pd.DataFrame) -> History:
    if articles is None or len(articles) == 0:
        return History.empty()
    m = articles[["article_id"]].merge(emb[["article_id", "emb"]], on="article_id", how="left")
    vec = np.stack([np.asarray(v, dtype=np.float32) for v in m["emb"]])
    return _finish_history(articles, vec, 1, articles["article_id"].to_numpy(np.int64))


def load_history(source: str = "auto", include_live: bool = True) -> History:
    h = load_base_history(source)
    if include_live and LIVE_ARTICLES.exists() and LIVE_EMB.exists():
        live = pd.read_parquet(LIVE_ARTICLES)
        live = live[~live["article_id"].isin(set(h.rows["article_id"]))]   # never count a V2.4 row twice
        h = h.concat(history_from_live(live, pd.read_parquet(LIVE_EMB)))
    return h


# ==============================================================================
# OHLCV (F4 / adjudication F4): finstar.ohlcv_daily, read-only, cached locally
# ==============================================================================
def load_ohlcv(csv_path: Optional[str] = None, max_age_hours: float = 6.0) -> pd.DataFrame:
    """Returns prepare_ohlcv_data() output. csv_path = Data_OHLC/ohlcv_daily.csv (what V2.2 used)."""
    if csv_path:
        raw = pd.read_csv(csv_path, usecols=["stock_id", "date", "market_cap", "shares_outstanding"])
    else:
        fresh = OHLCV_CACHE.exists() and (time.time() - OHLCV_CACHE.stat().st_mtime) < max_age_hours * 3600
        if fresh:
            raw = pd.read_parquet(OHLCV_CACHE)
        else:
            raw = _pg_copy("select stock_id, date, market_cap, shares_outstanding from finstar.ohlcv_daily")
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            _atomic_parquet(raw, OHLCV_CACHE)
    raw["date"] = raw["date"].astype(str)
    return S.prepare_ohlcv_data(raw)


# ==============================================================================
# Core
# ==============================================================================
def _local_time_str(v) -> Optional[str]:
    """timestamptz / ISO string / naive local string -> 'YYYY-MM-DD HH:MM:SS' (Asia/Ho_Chi_Minh),
    the form the V2 steps parsed before F2."""
    if v is None or v is pd.NA or (isinstance(v, float) and np.isnan(v)) or v is pd.NaT:
        return None
    ts = pd.Timestamp(v)
    if ts.tzinfo is not None:
        ts = ts.tz_convert(TZ).tz_localize(None)
    return ts.strftime("%Y-%m-%d %H:%M:%S")


def prepare_input(stage_df: pd.DataFrame) -> pd.DataFrame:
    df = stage_df.copy()
    if "stage_status" in df.columns:
        df = df[df["stage_status"] == "llm_done"]
    if "adj_status" in df.columns:  # wait until stage A's financial check is done, not needed, or given up
        import stage_a
        df = stage_a.ready_for_stage_b(df)
    df = df.reset_index(drop=True)
    df["article_id"] = df["article_id"].astype("int64")
    df["publish_time"] = df["publish_time"].map(_local_time_str)
    for c in ("adj_raw_json", "crawled_at"):
        if c not in df.columns:
            df[c] = None
    return df


def _cluster(df: pd.DataFrame, emb: np.ndarray, history: History) -> pd.DataFrame:
    new = df[["article_id", "ticker", "catalyst_type", "source"]].copy()
    new["_dt"] = S.parse_dt(df["publish_time"])
    new["_eligible"] = (df["is_company_subject"] | df["is_context_relevant"]).values
    new["_is_new"] = True
    if "_order_key" in df.columns:  # parity: interleave with V2.4 rows exactly as in V2.4
        new["_grp"], new["_key"] = 0, df["_order_key"].astype("int64").values
    else:
        new["_grp"], new["_key"] = 2, df["article_id"].values
    new["_emb_row"] = np.arange(len(new))
    t_lo = new["_dt"].min() - CLUSTER_WINDOW
    t_hi = new["_dt"].max()

    h = history.rows
    hsel = h[h["ticker"].isin(set(new["ticker"])) & (h["_dt"] >= t_lo) & (h["_dt"] <= t_hi)]
    hist = hsel[["article_id", "ticker", "catalyst_type", "source", "_dt", "_grp", "_key",
                 "cluster_id_causal", "is_cluster_head_causal"]].copy()
    hist["_eligible"] = (hsel["is_company_subject"].astype(bool) | hsel["is_context_relevant"].astype(bool)).values
    hist["_is_new"] = False
    hist["_emb_row"] = -1 - hsel.index.values          # negative -> history.emb row
    results = []
    for ticker, part in pd.concat([x for x in (hist, new) if len(x)], ignore_index=True).groupby("ticker", sort=True):
        tl = part.sort_values(["_dt", "_grp", "_key"], kind="mergesort")
        rows_idx = tl["_emb_row"].values
        emb_list = []
        for r in rows_idx:
            if r >= 0:
                emb_list.append(emb[r])
            else:
                emb_list.append(history.emb[-1 - r])
        embs = np.stack(emb_list)
        res = S.cluster_ticker_with_history(tl, ticker, embs)
        res["_emb_row"] = tl.loc[res.index, "_emb_row"].values
        results.append(res)
    res = pd.concat(results).set_index("_emb_row").sort_index()
    out = df.copy()
    for c in res.columns:
        out[c] = res[c].values
    return out


def _media(df: pd.DataFrame, history: History) -> pd.DataFrame:
    cols = ["article_id", "ticker", "source", "catalyst_type", "is_useful", "is_company_subject",
            "is_counterparty_news", "is_sector_macro_news", "is_context_relevant", "cluster_size_causal",
            "minutes_since_first_article", "news_velocity_30m_eligible", "news_velocity_60m_eligible"]
    new = df[cols + ["effective_trade_date"]].copy()
    new["_dt"] = S.parse_dt(df["publish_time"])
    hist = history.rows[history.rows["ticker"].isin(set(new["ticker"]))][cols + ["_dt"]]
    parts = [x for x in (hist, new[cols + ["_dt"]]) if len(x)]
    allrows = pd.concat(parts, ignore_index=True).dropna(subset=["_dt"])
    records = []
    for (ticker, d_str) in sorted(set(zip(new["ticker"], new["effective_trade_date"]))):
        if d_str == "unknown":
            continue
        d = datetime.strptime(d_str, "%Y-%m-%d").date()
        start = pd.Timestamp(f"{S.prev_trading_day(d)} 14:15:00")
        end = pd.Timestamp(f"{d_str} 14:15:00")
        t = allrows[(allrows["ticker"] == ticker) & (allrows["_dt"] > start) & (allrows["_dt"] <= end)]
        records.extend(S.media_rows_for(t, ticker, d_str))
    return pd.DataFrame(records, columns=MEDIA_COLUMNS)


def run_stage_b(stage_df: pd.DataFrame, history: Optional[History] = None, device: str = "auto",
                ohlcv: Optional[pd.DataFrame] = None, models: Optional[S.Models] = None,
                processed_at: Optional[str] = None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """stage rows (llm_done) -> (articles_df, embeddings_df, media_df). Pure: no I/O
    except loading models (and OHLCV/history when not given)."""
    df = prepare_input(stage_df)
    empty = (pd.DataFrame(columns=OUTPUT_COLUMNS), pd.DataFrame(columns=["article_id", "emb"]),
             pd.DataFrame(columns=MEDIA_COLUMNS))
    if len(df) == 0:
        return empty
    assert df["article_id"].is_unique, "article_id must be unique in the batch"
    history = (history if history is not None else load_history()).without(df["article_id"])
    ohlc_clean = ohlcv if ohlcv is not None else load_ohlcv()
    models = models or S.Models(device)
    t0 = time.time()

    emb = models.encode_vi(S.embedding_texts(df))                   # step 9 (bge-m3; also the NLI vi oracle)
    df = S.phase4_nli(df, models, emb)                              # step 7
    df = S.phase5_export(df)                                        # step 6
    df = S.calendar_and_flags(df)                                   # step 8
    df = _cluster(df, emb, history)                                 # step 10
    iso, prec = S.step_f2_publish_time(df)                          # F2
    df["publish_time"], df["publish_time_precision"] = iso, prec
    df["is_multi_ticker_digest"], df["digest_target_snippet"], df["is_dom_contaminated"] = \
        S.step_f3_multi_ticker_digest(df)                           # F3
    df, _, _ = S.step_f4_apply_plausibility(df, ohlc_clean)        # F4
    df = S.relabel(df)                                              # step 12 relabel
    df["catalyst_group"] = df["catalyst_type_fixed"].map(S.CATALYST_GROUP_MAP).fillna("other_event").astype("string")  # F6
    for c in LABEL_COLUMNS:                                         # step 13: backfill-labels later
        df[c] = np.nan
    df = S.apply_adjudication(df, ohlc_clean)                       # step 12 adjudication
    media = _media(df, history)                                     # step 10 media

    df["pipeline_version"] = PIPELINE_VERSION
    df["processed_at"] = processed_at or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    df["crawled_at"] = df["crawled_at"].map(lambda v: None if v is None or v is pd.NaT or (isinstance(v, float) and np.isnan(v))
                                            else pd.Timestamp(v).isoformat())
    for c in INT_COLUMNS:
        df[c] = df[c].astype("int64")
    articles = df[OUTPUT_COLUMNS].reset_index(drop=True)
    embeddings = pd.DataFrame({"article_id": df["article_id"].values, "emb": list(emb)})
    log.info("stage B: %d articles, %d media rows in %.1fs on %s", len(articles), len(media), time.time() - t0, models.device)
    return articles, embeddings, media


# ==============================================================================
# Label backfill (step 13)
# ==============================================================================
def backfill_labels(articles: pd.DataFrame, history: History, min_age_hours: float = 72.0,
                    now: Optional[pd.Timestamp] = None) -> pd.DataFrame:
    """label_cluster_* via step_f7_media_attention_labels (build_v2_2_hardening.py:289-317)
    over every known row of the cluster, for daily rows older than min_age_hours whose labels
    are still empty. Future-looking: label-only, never model input."""
    now = now or pd.Timestamp.now(tz=TZ)
    pub = pd.to_datetime(articles["publish_time"], format="ISO8601")
    todo = articles["label_cluster_final_size"].isna() & (pub <= now - pd.Timedelta(hours=min_age_hours))
    if not todo.any():
        return articles
    cids = set(articles.loc[todo, "cluster_id_causal"])
    cols = ["cluster_id_causal", "article_id", "source", "publish_time", "is_useful", "cluster_size_causal"]
    parts = [x for x in (history.rows[cols], articles[cols]) if len(x)]
    pool = pd.concat(parts, ignore_index=True).drop_duplicates("article_id", keep="last")
    pool = pool[pool["cluster_id_causal"].isin(cids)]
    labels = S.step_f7_media_attention_labels(pool).set_index("cluster_id_causal")
    out = articles.copy()
    for c in LABEL_COLUMNS:
        out.loc[todo, c] = out.loc[todo, "cluster_id_causal"].map(labels[c]).values
    return out


# ==============================================================================
# Local state + DB push
# ==============================================================================
def _atomic_parquet(df: pd.DataFrame, path: Path) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, path)


@contextmanager
def stage_lock():
    """Shared convention with stage A: hold an exclusive flock on state/stage_a.lock
    while reading-modifying-writing state/stage.parquet."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with open(STAGE_LOCK, "a") as fh:
        portable_lock.lock(fh)
        try:
            yield
        finally:
            portable_lock.unlock(fh)


def _upsert_local(path: Path, new: pd.DataFrame, key: List[str]) -> pd.DataFrame:
    if path.exists():
        old = pd.read_parquet(path)
        new = pd.concat([old, new], ignore_index=True).drop_duplicates(key, keep="last")
    _atomic_parquet(new.reset_index(drop=True), path)
    return new


def mark_stage_processed(article_ids, stage_path: Path = STAGE_PATH) -> int:
    with stage_lock():
        st = pd.read_parquet(stage_path)
        m = st["article_id"].isin(set(article_ids)) & (st["stage_status"] == "llm_done")
        st.loc[m, "stage_status"] = "processed"
        _atomic_parquet(st, stage_path)
    return int(m.sum())


@contextmanager
def _pg_conn():
    import psycopg2  # pip install psycopg2-binary
    conn = psycopg2.connect(host=os.environ["PG_HOST"], port=os.environ.get("PG_PORT", "5432"),
                            user=os.environ["PG_USER"], password=os.environ["PG_PASSWORD"],
                            dbname=os.environ["PG_DATABASE"])
    try:
        yield conn
    finally:
        conn.close()


def _py(v):
    if v is None or v is pd.NA or v is pd.NaT:
        return None
    if isinstance(v, (float, np.floating)) and np.isnan(v):
        return None
    if isinstance(v, np.generic):
        return v.item()
    return v


def _db_rows(df: pd.DataFrame, cols: List[str]) -> List[tuple]:
    df = df[cols].copy()
    for c in DATE_COLUMNS:
        if c in df.columns:
            d = pd.to_datetime(df[c], errors="coerce", format="mixed")
            dates = []
            for x in d:
                if pd.notna(x):
                    dates.append(x.date())
                else:
                    dates.append(None)
            df[c] = dates
    return [tuple(_py(v) for v in row) for row in df.itertuples(index=False, name=None)]


def push_to_db(articles: pd.DataFrame, embeddings: pd.DataFrame, media: pd.DataFrame) -> Dict[str, int]:
    """Upsert into news.news_articles_live / news_embeddings_live / news_media_attention_live
    in ONE transaction (ON CONFLICT DO UPDATE), after the idempotent DDL (CREATE TABLE IF NOT
    EXISTS ... LIKE the *_v2_4 tables). Requires PG_* env and psycopg2."""
    from psycopg2.extras import execute_values

    def upsert(cur, table, cols, key, rows, template=None):
        if not rows:
            return 0
        upd = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols if c not in key)
        sql = (f"INSERT INTO {table} ({', '.join(cols)}) VALUES %s "
               f"ON CONFLICT ({', '.join(key)}) DO UPDATE SET {upd}")
        execute_values(cur, sql, rows, template=template, page_size=500)
        return len(rows)

    emb_rows = [(int(a), "[" + ",".join(f"{x:.8g}" for x in np.asarray(e, dtype=np.float32)) + "]")
                for a, e in zip(embeddings["article_id"], embeddings["emb"])]
    with _pg_conn() as conn:
        with conn:  # one transaction
            with conn.cursor() as cur:
                cur.execute(DDL)
                n_a = upsert(cur, DB_LIVE["articles"], OUTPUT_COLUMNS, ["article_id"], _db_rows(articles, OUTPUT_COLUMNS))
                n_e = upsert(cur, DB_LIVE["embeddings"], ["article_id", "emb"], ["article_id"], emb_rows,
                             template="(%s, %s::vector)")
                n_m = upsert(cur, DB_LIVE["media"], MEDIA_COLUMNS, MEDIA_KEY, _db_rows(media, MEDIA_COLUMNS))
    return {"articles": n_a, "embeddings": n_e, "media": n_m}


DDL = """-- stage B output tables; idempotent, run by push_to_db before every upsert (creates, never drops)
CREATE TABLE IF NOT EXISTS news.news_articles_live
  (LIKE news.news_articles_v2_4 INCLUDING DEFAULTS INCLUDING CONSTRAINTS INCLUDING INDEXES);
ALTER TABLE news.news_articles_live
  ADD COLUMN IF NOT EXISTS pipeline_version text,
  ADD COLUMN IF NOT EXISTS crawled_at timestamptz,
  ADD COLUMN IF NOT EXISTS processed_at timestamptz;
CREATE TABLE IF NOT EXISTS news.news_embeddings_live
  (LIKE news.news_embeddings_v2_4 INCLUDING DEFAULTS INCLUDING CONSTRAINTS INCLUDING INDEXES);
CREATE TABLE IF NOT EXISTS news.news_media_attention_live
  (LIKE news.news_media_attention_v2_4 INCLUDING DEFAULTS INCLUDING CONSTRAINTS INCLUDING INDEXES);
-- the LIKE copies the primary keys (article_id / (ticker, trade_date, decision_regime)) that ON CONFLICT
-- needs, and vector(1024) from news_embeddings_v2_4
"""


# ==============================================================================
# CLI
# ==============================================================================
def _write_outputs(out_dir: Path, articles, embeddings, media):
    out_dir.mkdir(parents=True, exist_ok=True)
    articles.to_parquet(out_dir / "articles.parquet", index=False)
    pd.DataFrame({"article_id": embeddings["article_id"],
                  "emb": [np.asarray(e, dtype=np.float32) for e in embeddings["emb"]]}).to_parquet(
        out_dir / "embeddings.parquet", index=False)
    media.to_parquet(out_dir / "media.parquet", index=False)


def cmd_run(a):
    stage = pd.read_parquet(a.inp)
    if a.limit:
        stage = stage[stage.get("stage_status", "llm_done") == "llm_done"].head(a.limit)
    history = load_history(a.history_source)
    articles, embeddings, media = run_stage_b(stage, history, device=a.device, ohlcv=load_ohlcv(a.ohlcv_csv))
    if a.out:
        _write_outputs(Path(a.out), articles, embeddings, media)
        print(f"file mode: {len(articles)} articles, {len(media)} media rows -> {a.out}")
        return
    if len(articles) == 0:
        print("nothing pending")
        return
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    _upsert_local(LIVE_ARTICLES, articles, ["article_id"])
    _upsert_local(LIVE_EMB, embeddings, ["article_id"])
    _upsert_local(LIVE_MEDIA, media, MEDIA_KEY)
    if a.push_db:
        print("db:", push_to_db(articles, embeddings, media))
    n = mark_stage_processed(articles["article_id"], Path(a.inp))
    print(f"processed {len(articles)} articles ({n} stage rows marked), {len(media)} media rows")


def cmd_backfill(a):
    if not LIVE_ARTICLES.exists():
        print("no live rows")
        return
    arts = pd.read_parquet(LIVE_ARTICLES)
    before = int(arts["label_cluster_final_size"].notna().sum())
    arts = backfill_labels(arts, load_base_history(a.history_source), a.hours)
    _atomic_parquet(arts, LIVE_ARTICLES)
    changed = arts[arts["label_cluster_final_size"].notna()]
    print(f"labels filled: {len(changed) - before}")
    if a.push_db and len(changed):
        emb = pd.read_parquet(LIVE_EMB)
        print("db:", push_to_db(changed, emb[emb["article_id"].isin(changed["article_id"])],
                                pd.DataFrame(columns=MEDIA_COLUMNS)))


def cmd_push(a):
    print("db:", push_to_db(pd.read_parquet(LIVE_ARTICLES), pd.read_parquet(LIVE_EMB), pd.read_parquet(LIVE_MEDIA)))


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--in", dest="inp", default=str(STAGE_PATH))
    r.add_argument("--out", default=None)
    r.add_argument("--device", default="auto")
    r.add_argument("--history-source", default="auto", choices=["auto", "files", "db"])
    r.add_argument("--ohlcv-csv", default=None)
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--push-db", action="store_true")
    r.set_defaults(fn=cmd_run)
    b = sub.add_parser("backfill-labels")
    b.add_argument("--hours", type=float, default=72.0)
    b.add_argument("--history-source", default="auto", choices=["auto", "files", "db"])
    b.add_argument("--push-db", action="store_true")
    b.set_defaults(fn=cmd_backfill)
    h = sub.add_parser("refresh-history")
    h.add_argument("--history-source", default="auto", choices=["auto", "files", "db"])
    h.set_defaults(fn=lambda a: refresh_history_cache(a.history_source))
    sub.add_parser("push-db").set_defaults(fn=cmd_push)
    sub.add_parser("print-ddl").set_defaults(fn=lambda a: print(DDL))
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
