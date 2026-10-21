#!/usr/bin/env python3
"""
News/daily/parity_check_v2_3.py — does stage B (V2.3 rules) reproduce News V2.4 for new rows?

1. Pick ~200 of the daily articles that V2.4 already holds (News/v2/data_v2_4/source/daily_articles.parquet):
   forced strata (multi-member clusters taken whole, earnings, context, digest, adjudicated, quality flag,
   weekend) + fill stratified by source x ticker (parity_check.pick_sample).
2. Stage rows = their stored stage A rows (state/stage.parquet: LLM output + adj_raw_json), set back to
   'llm_done'; _order_key = V2.4 canonical position (tie order as in V2.4).
3. History = every other V2.4 canonical row with its V2.4 embedding; clusters headed by a sampled article are
   renamed to the id stage B gives that head (parity_check.build_history).
4. run_stage_b + backfill_labels, compare every article column, the media rows and the embeddings with V2.4.

OHLCV for F4 / adjudication = state/ohlcv_cache.parquet (what the daily runs used), whatever its age.
Usage: parity_check_v2_3.py [--n 200] [--device auto] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

DAILY_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DAILY_DIR))
import parity_check as P  # noqa: E402
import stage_b as B  # noqa: E402
import v2_steps as S  # noqa: E402

V24 = S.V2_DIR / "data_v2_4"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--out", default=str(DAILY_DIR / "parity_out_v2_3"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    can = pd.read_parquet(V24 / "full_canonical_news_v2_4.parquet")
    z = np.load(V24 / "embeddings_bgem3_v2_4.npz")
    assert (z["article_id"] == can["article_id"].values).all()
    emb_all = z["emb"].astype(np.float32)
    daily_ids = set(pd.read_parquet(V24 / "source" / "daily_articles.parquet", columns=["article_id"])["article_id"])
    sub = can[can["article_id"].isin(daily_ids)]
    sample_idx = P.pick_sample(sub, a.n, a.seed)
    sample = can.loc[sample_idx]

    st = pd.read_parquet(B.STAGE_PATH)
    stage = st[st["article_id"].isin(set(sample["article_id"]))].copy()
    assert len(stage) == len(sample), f"stage rows {len(stage)} != sample {len(sample)}"
    stage["stage_status"] = "llm_done"
    stage["_order_key"] = stage["article_id"].map(pd.Series(sample.index, index=sample["article_id"])).astype("int64")

    history = P.build_history(can, emb_all, sample_idx)
    raw = pd.read_parquet(B.OHLCV_CACHE)
    raw["date"] = raw["date"].astype(str)
    ohlcv = S.prepare_ohlcv_data(raw)

    t0 = time.time()
    models = S.Models(a.device)
    articles, embeddings, media = B.run_stage_b(stage, history, device=a.device, ohlcv=ohlcv, models=models)
    t_run = time.time() - t0
    articles = B.backfill_labels(articles, history, now=pd.Timestamp("2027-01-01", tz=B.TZ))

    id_map = {S.daily_cluster_id(r.ticker, S.parse_dt(pd.Series([r.publish_time]))[0], r.article_id): r.cluster_id_causal
              for r in sample.itertuples() if r.is_cluster_head_causal}
    rep = P.compare(articles, can, id_map)
    rep_media = P.compare_media(media, pd.read_parquet(V24 / "media_attention_by_session_v2_4.parquet"))
    e_ours = np.stack(embeddings["emb"].values)
    e_ref = emb_all[pd.Series(np.arange(len(can)), index=can["article_id"]).loc[embeddings["article_id"]].values]
    cos = (e_ours * e_ref).sum(1) / (np.linalg.norm(e_ours, axis=1) * np.linalg.norm(e_ref, axis=1))

    groups = {"cluster": ["cluster_id_causal", "cluster_size_causal", "log_cluster_size_causal", "is_cluster_head_causal",
                          "minutes_since_first_article", "herfindahl_media_index_causal", "news_velocity_30m_eligible",
                          "news_velocity_60m_eligible", "news_velocity_30m_raw", "news_velocity_60m_raw"],
              "nli": ["nli_sim_financial_vi", "nli_sim_procedural_vi", "nli_margin_vi", "nli_p_entail_material_en",
                      "nli_p_entail_procedural_en", "nli_margin_en", "nli_consensus_score", "is_quality_approved",
                      "data_quality_flag"],
              "labels": B.LABEL_COLUMNS}
    r = rep.set_index("column")
    articles.to_parquet(out / "articles.parquet", index=False)
    media.to_parquet(out / "media.parquet", index=False)
    rep.to_csv(out / "parity_articles.csv", index=False)
    rep_media.to_csv(out / "parity_media.csv", index=False)
    summary = {
        "n_articles": int(len(articles)), "n_media_rows": int(len(media)), "device": models.device,
        "runtime_sec": round(t_run, 1),
        "embedding_cosine": {"min": float(cos.min()), "mean": float(cos.mean()),
                             "bit_identical_share": float(np.mean(np.all(e_ours == e_ref, axis=1)))},
        "articles_cols_100pct": int((rep["exact_rate"] == 1).sum()), "articles_cols": int(len(rep)),
        "group_min_exact_rate": {g: float(r.loc[c, "exact_rate"].min()) for g, c in groups.items()},
        "media_cols_100pct": int((rep_media["exact_rate"] == 1).sum()), "media_cols": int(len(rep_media)),
        "sample": {"tickers": int(sample["ticker"].nunique()), "in_multi_member_cluster": int((sample["label_cluster_final_size"] > 1).sum()),
                   "context": int(sample["is_context_relevant"].sum()),
                   "useful_company": int(((sample["is_useful"] == True) & (sample["is_company_subject"] == True)).sum())},  # noqa: E712
    }
    (out / "parity_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    pd.set_option("display.width", 250, "display.max_colwidth", 120, "display.max_rows", 200)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(rep[rep["exact_rate"] < 1].to_string())
    print(rep_media[rep_media["exact_rate"] < 1].to_string())


if __name__ == "__main__":
    main()
