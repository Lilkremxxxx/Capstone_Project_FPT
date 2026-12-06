"""Package ground truth v6 (final columns + manifest) and write the DB load specs.

Output: data/ground_truth_v6.parquet, data/GT_V6_MANIFEST.json, data/db_specs/*.json
"""
import hashlib
import json
import os

import pandas as pd

from common import ROOT, SNAP, WORK

KEYS = ["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d", "forward_return_5d",
        "prediction_at"]
MODEL_ARRAYS = ["ohlcv_window", "tabular_feature_vector", "tabular_mask_vector", "macro_tabular"]
ARRAY_TYPES = {"ohlcv_window": "double precision[]", "macro_tabular": "double precision[]",
               "tabular_feature_vector": "real[]", "tabular_mask_vector": "real[]"}  # same types as v5
TEXT = ["text_prompt_prefix", "ground_truth_explanation", "n_tokens_prompt", "n_tokens_explanation"]
JSON_COLS = ["news_all_article_ids", "news_selected_article_ids", "news_catalyst_types", "news_facts_json",
             "esg_facts_json", "tech_facts_json", "explanation_signals_json"]
REMOTE_SNAP = "/tmp/claude_db_load/snapshot"
REMOTE_NEWS = os.environ.get("FINSTAR_REMOTE_NEWS", "~/FPT_Capstone/Data_Folder/Data_News/v2/data_v2_2")  # ~ mở ở máy DB (04_db_load)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def package():
    g = pd.read_parquet(os.path.join(WORK, "ground_truth_v6.parquet"))
    bctc = [c for c in g.columns if c.startswith("bctc_") and c not in ("bctc_prompt_vi", "bctc_pillar_vi")]
    raw = [c for c in g.columns if c.startswith("raw_")]
    news = ["news_n_articles_5s"] + [c for c in g.columns if c.startswith("media_")]
    esg = [c for c in g.columns if c.startswith("esg_") and c not in ("esg_pillar_vi", "esg_prompt_vi", "esg_facts_json")]
    cols = KEYS + MODEL_ARRAYS + bctc + raw + news + esg + JSON_COLS + TEXT
    out = g[cols].copy()
    out["date"] = out["date"].dt.date
    out["esg_effective_session"] = pd.to_datetime(out["esg_effective_session"]).dt.date
    path = os.path.join(ROOT, "data", "ground_truth_v6.parquet")
    out.to_parquet(path, index=False)
    audit = json.load(open(os.path.join(ROOT, "reports", "v6_audit.json")))
    manifest = {"dataset": "FinSTAR ground truth v6", "rows": len(out), "cols": len(out.columns),
                "sha256": sha256(path), "snapshot": os.path.basename(SNAP),
                "built_from": "finstar.BCTC_train_ready_v5 skeleton/labels + News V2.2 + ESG v32 strict + raw OHLCV",
                "label_direction": "-1 FLAT, 0 DOWN, 1 UP (excess vs cross-sectional median of 48 tickers, +-1% deadband)",
                "audit": {k: v for k, v in audit.items() if not k.endswith("examples")}}
    json.dump(manifest, open(os.path.join(ROOT, "data", "GT_V6_MANIFEST.json"), "w"), ensure_ascii=False, indent=1)
    print(len(out), "rows x", len(out.columns), "cols ->", path)
    return path, manifest


def specs(gt_path, manifest):
    d = os.path.join(ROOT, "data", "db_specs")
    os.makedirs(d, exist_ok=True)
    gt = {"schema": "finstar_gt",
          "schema_comment": "Ground truth / train-ready datasets built from module schemas. Owner: GroundTruth pipeline. Not touched by the finstar daily cron.",
          "tables": [{"table": "ground_truth_v6", "source": f"/tmp/claude_db_load/{os.path.basename(gt_path)}",
                      "comment": f"FinSTAR ground truth v6 ({manifest['rows']} rows). label_direction: -1 FLAT, 0 DOWN, 1 UP. "
                                 "Docs: CapstoneProject/GroundTruth/README.md",
                      "types": {**ARRAY_TYPES, **{c: "jsonb" for c in JSON_COLS}, "label_direction": "smallint"},
                      "primary_key": ["sample_id"], "indexes": [["split"], ["ticker", "date"]]}]}
    snap_tables = json.load(open(os.path.join(SNAP, "SNAPSHOT_MANIFEST.json")))["tables"]
    esg = {"schema": "esg", "schema_comment": "ESG / BCTN v32 (owner: ESG module). Restored 2026-10-17 from snapshot_20261017 after the finstar schema wipe.",
           "tables": [{"table": t, "source": f"{REMOTE_SNAP}/{t}.parquet",
                       "comment": "ESG v32, restored from finstar snapshot 2026-10-17 15:38",
                       "types": {"manifest_json": "jsonb", "token_feature_map_json": "jsonb", "feature_schema_json": "jsonb",
                                 "source_provenance": "jsonb", "column_types": "jsonb", "chunks_json": "jsonb"}}
                      for t in snap_tables if t.startswith("esg_")]}
    bctc = {"schema": "bctc", "schema_comment": "BCTC module (owner: BCTC). Restored 2026-10-17 from snapshot_20261017 after the finstar schema wipe.",
            "tables": [{"table": "train_ready_v5", "source": f"{REMOTE_SNAP}/BCTC_train_ready_v5.parquet",
                        "comment": "finstar_train_ready_v5 (was finstar.\"BCTC_train_ready_v5\"); label_direction: -1 FLAT, 0 DOWN, 1 UP",
                        "types": {**ARRAY_TYPES, "label_direction": "smallint"}, "primary_key": ["sample_id"],
                        "indexes": [["split"], ["ticker", "date"]]},
                       {"table": "train_ready_meta", "source": f"{REMOTE_SNAP}/train_ready_meta.parquet",
                        "comment": "parquet sha256 + scaler of train_ready_v5", "types": {"scaler": "jsonb"}}]}
    nt = {"publish_time": "timestamptz", "effective_trade_date": "date", "effective_session": "text",
          "record_date": "date", "ex_rights_date": "date"}
    arts = pd.read_parquet(os.path.join(ROOT, "..", "News", "v2", "data_v2_2", "train_ready_multimodal_news_v2_2.parquet")).columns
    input_cols = ", ".join(f'"{c}"' for c in arts if not c.startswith("label_cluster_"))
    news = {"schema": "news", "schema_comment": "News V2.2 frozen 2026-10-16 (owner: News module). Restored 2026-10-17 from the V2.2 files (sha256 = MANIFEST.json).",
            "tables": [{"table": "news_articles", "source": f"{REMOTE_NEWS}/train_ready_multimodal_news_v2_2.parquet",
                        "comment": "News V2.2 train-ready articles; label_cluster_* columns are labels, never model inputs",
                        "types": nt, "primary_key": ["article_id"], "indexes": [["ticker", "effective_trade_date"]]},
                       {"table": "news_media_attention", "source": f"{REMOTE_NEWS}/media_attention_by_session_v2_2.parquet",
                        "comment": "News V2.2 media attention per (ticker, trade_date, decision_regime)",
                        "types": {"trade_date": "date"}, "primary_key": ["ticker", "trade_date", "decision_regime"]},
                       {"table": "news_context", "source": f"{REMOTE_NEWS}/context_news_v2_2.parquet",
                        "comment": "News V2.2 counterparty / sector context articles", "types": nt},
                       {"table": "news_embeddings", "source": f"{REMOTE_NEWS}/embeddings_bkai_v2_2.npz", "npz_vector": True,
                        "comment": "bkai vietnamese-bi-encoder, text = title + '. ' + sum_event_vi", "primary_key": ["article_id"]}],
            "views": [{"name": "news_articles_input", "sql": f"SELECT {input_cols} FROM news.news_articles"}]}
    for s in (gt, esg, bctc, news):
        json.dump(s, open(os.path.join(d, f"{s['schema']}.json"), "w"), ensure_ascii=False, indent=1)
    print("specs ->", d)


if __name__ == "__main__":
    p, m = package()
    specs(p, m)
