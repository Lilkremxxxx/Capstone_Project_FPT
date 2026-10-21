#!/usr/bin/env python3
"""
News/daily/parity_check.py — does stage B reproduce V2.2? (V2.2 rules, 2026-10-19)

HISTORICAL: since daily-b/2.0 stage B uses the V2.3 rules (bge-m3, 1024-d), so main() below no longer
matches; the check now is parity_check_v2_3.py. The helpers (pick_sample, build_stage_rows,
build_history, compare, compare_media) are reused by it and by tests/test_stage_b.py.

1. Pick ~200 V2.2 canonical articles (stratified by source x ticker, plus forced
   digests, lookahead, earnings, multi-member clusters, adjudication candidates,
   F4 / relabel hits).
2. Rebuild stage-A-style rows for them: crawl columns from V2.2, LLM columns =
   process/phase_2/worker_runner.normalize_llm_record(raw_llm_json) (what stage A
   stores), adj_raw_json = the stored V2.2 adjudication record + the A/B values of
   candidates.parquet (V2.2 candidates had V1 values; new rows will not).
3. History = every other V2.2 row (stored embeddings). Clusters headed by a sampled
   article are renamed to the id stage B will give that head, so history rows
   that joined such a cluster in V2.2 are replayed into it.
4. run_stage_b(...) + backfill_labels(...), then compare every column with V2.2.

Usage: parity_check.py [--n 200] [--device cpu] [--ohlcv csv|db] [--out DIR]
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import sys
import time
import types
from pathlib import Path

import numpy as np
import pandas as pd

DAILY_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DAILY_DIR))
import stage_b as B  # noqa: E402
import v2_steps as S  # noqa: E402

V22 = S.V2_DIR / "data_v2_2"
P2 = S.V2_DIR / "process" / "phase_2_llm_extraction_and_guardrails"
OHLCV_CSV = S.V2_DIR.parent.parent / "Data_OHLC" / "ohlcv_daily.csv"


def load_normalize_llm_record():
    """worker_runner.py imports `v2.prompt_spec`, which only resolves inside the old repo
    layout; register the phase_2 prompt_spec under that name, then import unchanged."""
    def load(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        m = importlib.util.module_from_spec(spec)
        sys.modules[name] = m
        spec.loader.exec_module(m)
        return m
    ps = load("v2.prompt_spec", P2 / "prompt_spec.py")
    sys.modules.setdefault("v2", types.ModuleType("v2")).prompt_spec = ps
    return load("v2_phase2_worker_runner", P2 / "worker_runner.py").normalize_llm_record


def pick_sample(can: pd.DataFrame, n: int, seed: int = 11) -> pd.Index:
    rng = np.random.default_rng(seed)
    forced = {
        "digest": can.index[can["is_multi_ticker_digest"]],
        "lookahead": can.index[can["is_suspected_intraday_lookahead"]],
        "earnings": can.index[can["catalyst_type"] == "earnings_release"],
        "multi_cluster_member": can.index[can["cluster_size_causal"] > 1],
        "multi_cluster_head": can.index[(can["is_cluster_head_causal"]) & (can["label_cluster_final_size"] > 1)],
        "adjudicated": can.index[can["adj_source_revenue"] != "not_adjudicated"],
        "adj_sanity": can.index[can["adj_sanity_flags"] != ""],
        "f4_flag": can.index[can["feat_sanity_flags"] != ""],
        "relabel": can.index[can["relabel_rule_flags"] != ""],
        "weekend": can.index[can["time_of_day_bucket"] == "weekend_or_holiday"],
        "context": can.index[can["is_context_relevant"]],
        "quality_flag": can.index[can["data_quality_flag"] != "APPROVED_STABLE"],
    }
    chosen = []
    for _, idx in forced.items():
        chosen.extend(rng.choice(idx, size=min(8, len(idx)), replace=False).tolist())
    # whole multi-member clusters: pick 4 clusters with >= 3 members, take all members
    big = can[can["label_cluster_final_size"] >= 3]["cluster_id_causal"].drop_duplicates()
    for cid in rng.choice(big.values, size=4, replace=False):
        chosen.extend(can.index[can["cluster_id_causal"] == cid].tolist())
    chosen = list(dict.fromkeys(chosen))
    # fill up stratified by source x ticker
    rest = can.drop(index=chosen)
    need = max(n - len(chosen), 0)
    strata = rest.groupby(["source", "ticker"]).groups
    keys = list(strata.keys())
    rng.shuffle(keys)
    k = 0
    while need > 0 and keys:
        key = keys[k % len(keys)]
        pool = [i for i in strata[key] if i not in chosen]
        if pool:
            chosen.append(int(rng.choice(pool)))
            need -= 1
        k += 1
        if k > 50 * n:
            break
    return pd.Index(sorted(chosen))


def stored_adjudication() -> dict:
    recs = {}
    files = sorted(glob.glob(str(V22 / "adjudication" / "results_shard_*.jsonl"))) + \
        sorted(glob.glob(str(V22 / "adjudication" / "results_sweep_*.jsonl")))
    for f in files:   # same loading/dedup as apply_adjudication_v2_2.load_adjudication_results
        for line in open(f, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                recs.setdefault(int(r["article_id"]), r)
    cand = pd.read_parquet(V22 / "adjudication" / "candidates.parquet").set_index("article_id")
    out = {}
    for aid, r in recs.items():
        if aid not in cand.index:
            continue
        c = cand.loc[aid]
        rec = {"article_id": aid, "key_A": c["key_A"], "key_B": c["key_B"], "adjudication": r["adjudication"]}
        for col in S.FIELDS:
            for side in ("A", "B"):
                v = c[f"{col}_{side}"]
                rec[f"{col}_{side}"] = None if pd.isna(v) else float(v)
        out[aid] = json.dumps(rec, ensure_ascii=False)
    return out


def build_stage_rows(sample: pd.DataFrame, normalize) -> pd.DataFrame:
    adj = stored_adjudication()
    rows = []
    for pos, r in sample.iterrows():
        base = {"article_id": int(r["article_id"]), "ticker": r["ticker"], "publish_time": r["publish_time"],
                "source": r["source"], "url": r["url"], "title": r["title"], "content": r["content"]}
        raw = json.loads(r["raw_llm_json"])
        rec = normalize(base, raw, "gemini-3.8-flash-low", "parity")
        for k in ("status", "model_used", "updated_at", "worker_id", "raw_llm_json"):
            rec.pop(k, None)
        rec["publish_time"] = pd.Timestamp(r["publish_time"])        # timestamptz, +07:00
        rec["crawled_at"] = None
        rec["llm_raw_json"] = r["raw_llm_json"]
        rec["adj_raw_json"] = adj.get(int(r["article_id"]))
        rec["stage_status"] = "llm_done"
        rec["_order_key"] = int(pos)                                  # V2.2 file position (tie order)
        rows.append(rec)
    return pd.DataFrame(rows)


def build_history(can: pd.DataFrame, emb_all: np.ndarray, sample_idx: pd.Index) -> B.History:
    hist_mask = ~can.index.isin(sample_idx)
    h = can.loc[hist_mask, B.HIST_COLS].copy()
    # clusters headed by a sampled article -> the id stage B will assign to that head
    heads = can.loc[sample_idx]
    heads = heads[heads["is_cluster_head_causal"]]
    rename = {r.cluster_id_causal: S.daily_cluster_id(r.ticker, S.parse_dt(pd.Series([r.publish_time]))[0], r.article_id)
              for r in heads.itertuples()}
    h["cluster_id_causal"] = h["cluster_id_causal"].replace(rename)
    return B._finish_history(h, emb_all[hist_mask], 0, np.flatnonzero(hist_mask))


def compare(ours: pd.DataFrame, ref: pd.DataFrame, id_map: dict) -> pd.DataFrame:
    ref = ref.set_index("article_id").loc[ours["article_id"]]
    ours = ours.set_index("article_id")
    rep = []
    for c in B.ARTICLE_COLUMNS:
        if c == "article_id":
            continue
        a, b = ours[c], ref[c]
        if c == "cluster_id_causal":
            a = a.map(lambda x: id_map.get(x, x))
        num = pd.api.types.is_numeric_dtype(b) and not pd.api.types.is_bool_dtype(b)
        if num:
            a_f, b_f = pd.to_numeric(a, errors="coerce").astype(float), b.astype(float)
            eq = (a_f == b_f) | (a_f.isna() & b_f.isna())
            diff = (a_f - b_f).abs()
            maxdiff = float(diff.max()) if diff.notna().any() else 0.0
        else:
            na = a.isna() & b.isna()
            eq = na | (a.astype(str) == b.astype(str))
            maxdiff = None
        bad = eq[~eq].index.tolist()
        rep.append({"column": c, "exact_rate": float(eq.mean()), "n_mismatch": len(bad), "max_abs_diff": maxdiff,
                    "examples": [(int(i), str(ours.at[i, c])[:60], str(ref.at[i, c])[:60]) for i in bad[:3]]})
    return pd.DataFrame(rep)


def compare_media(media: pd.DataFrame, ref_media: pd.DataFrame) -> pd.DataFrame:
    key = B.MEDIA_KEY
    r = ref_media.set_index(key)
    m = media.set_index(key)
    common = m.index.intersection(r.index)
    rep = [{"column": "_rows", "exact_rate": len(common) / max(len(m), 1), "n_mismatch": len(m) - len(common),
            "max_abs_diff": None, "examples": [str(x) for x in m.index.difference(r.index)[:3]]}]
    for c in B.MEDIA_COLUMNS:
        if c in key:
            continue
        a, b = m.loc[common, c], r.loc[common, c]
        eq = a.astype(str) == b.astype(str)
        if pd.api.types.is_numeric_dtype(b):
            eq = eq | (a.astype(float) == b.astype(float))
        rep.append({"column": c, "exact_rate": float(eq.mean()) if len(eq) else 1.0, "n_mismatch": int((~eq).sum()),
                    "max_abs_diff": float((a.astype(float) - b.astype(float)).abs().max()) if pd.api.types.is_numeric_dtype(b) and len(eq) else None,
                    "examples": [(str(i), str(a[i]), str(b[i])) for i in eq[~eq].index[:3]]})
    return pd.DataFrame(rep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--ohlcv", default="csv", choices=["csv", "db"])
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--out", default=str(DAILY_DIR / "parity_out"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    can = pd.read_parquet(V22 / "full_canonical_news_v2_2.parquet")
    z = np.load(V22 / "embeddings_bkai_v2_2.npz")
    pos = pd.Series(np.arange(len(z["article_id"])), index=z["article_id"])
    emb_all = z["emb"][pos.loc[can["article_id"]].values]

    sample_idx = pick_sample(can, a.n, a.seed)
    sample = can.loc[sample_idx]
    stage = build_stage_rows(sample, load_normalize_llm_record())
    history = build_history(can, emb_all, sample_idx)
    ohlcv = B.load_ohlcv(str(OHLCV_CSV) if a.ohlcv == "csv" else None)

    t0 = time.time()
    models = S.Models(a.device)
    articles, embeddings, media = B.run_stage_b(stage, history, device=a.device, ohlcv=ohlcv, models=models)
    t_run = time.time() - t0
    articles = B.backfill_labels(articles, history, now=pd.Timestamp("2027-01-01", tz=B.TZ))

    # our new-head id -> V2.2 id of the same head article
    id_map = {S.daily_cluster_id(r.ticker, S.parse_dt(pd.Series([r.publish_time]))[0], r.article_id): r.cluster_id_causal
              for r in sample.itertuples() if r.is_cluster_head_causal}
    rep = compare(articles, can, id_map)
    ref_media = pd.read_parquet(V22 / "media_attention_by_session_v2_2.parquet")
    rep_media = compare_media(media, ref_media)

    e_ours = np.stack(embeddings["emb"].values)
    e_ref = emb_all[pd.Series(np.arange(len(can)), index=can["article_id"]).loc[embeddings["article_id"]].values]
    cos = (e_ours * e_ref).sum(1)

    articles.to_parquet(out / "articles.parquet", index=False)
    media.to_parquet(out / "media.parquet", index=False)
    rep.to_csv(out / "parity_articles.csv", index=False)
    rep_media.to_csv(out / "parity_media.csv", index=False)
    summary = {
        "n_articles": int(len(articles)), "n_media_rows": int(len(media)), "device": models.device,
        "runtime_sec": round(t_run, 1), "sec_per_100": round(t_run / len(articles) * 100, 1),
        "embedding_cosine": {"min": float(cos.min()), "mean": float(cos.mean())},
        "articles_cols_100pct": int((rep["exact_rate"] == 1).sum()), "articles_cols": int(len(rep)),
        "media_cols_100pct": int((rep_media["exact_rate"] == 1).sum()), "media_cols": int(len(rep_media)),
        "sample_strata": {"sources": sample["source"].value_counts().to_dict(), "tickers": int(sample["ticker"].nunique()),
                          "digest": int(sample["is_multi_ticker_digest"].sum()),
                          "lookahead": int(sample["is_suspected_intraday_lookahead"].sum()),
                          "earnings": int((sample["catalyst_type"] == "earnings_release").sum()),
                          "in_multi_member_cluster": int((sample["label_cluster_final_size"] > 1).sum()),
                          "adjudicated": int((sample["adj_source_revenue"] != "not_adjudicated").sum())},
    }
    (out / "parity_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    pd.set_option("display.width", 250, "display.max_colwidth", 120, "display.max_rows", 200)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(rep[rep["exact_rate"] < 1].to_string())
    print(rep_media[rep_media["exact_rate"] < 1].to_string())


if __name__ == "__main__":
    main()
