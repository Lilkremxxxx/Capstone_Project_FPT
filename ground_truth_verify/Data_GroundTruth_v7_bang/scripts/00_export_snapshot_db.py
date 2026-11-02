"""Export every table the ground-truth pipeline reads from DB fin_cap to data/snapshot_<tag>/ (read-only).

v7_bang: runs on the local machine with the credentials in BCTC_Crawler/.env (path in $FINCAP_ENV), and reads each
table from the schema that owns it today (finstar = OHLC + macro, rebuilt daily by cron; news / esg / bctc frozen;
finstar_gt = ground-truth references). File names stay the snapshot_20261017 names so every script runs unchanged.
usage: FINCAP_ENV=<path to .env> python 00_export_snapshot_db.py [tag]
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd
import psycopg2

from common import ROOT

TABLES = {  # snapshot file name -> schema.table
    "BCTC_train_ready_v5": "bctc.train_ready_v5",
    "train_ready_meta": "bctc.train_ready_meta",
    "labels": "finstar.labels",
    "ohlcv_daily": "finstar.ohlcv_daily",
    "features_daily": "finstar.features_daily",
    "features_explain": "finstar.features_explain",
    "macro_daily": "finstar.macro_daily",
    "dim_stock": "finstar.dim_stock",
    "news_articles_input": "news.news_articles_input",
    "news_media_attention": "news.news_media_attention",
    "news_context": "news.news_context",
    "esg_daily_asof_strict_v32": "esg.esg_daily_asof_strict_v32",
    "esg_daily_asof_estimated_v32": "esg.esg_daily_asof_estimated_v32",
    "esg_features_report_level_v32": "esg.esg_features_report_level_v32",
    "esg_report_registry_v32": "esg.esg_report_registry_v32",
    "esg_canonical_raw_v32": "esg.esg_canonical_raw_v32",
    "esg_evidence_corpus_v32": "esg.esg_evidence_corpus_v32",
    "esg_boolean_evidence_v32": "esg.esg_boolean_evidence_v32",
    "esg_dataset_manifest_v32": "esg.esg_dataset_manifest_v32",
    "esg_evidence_contexts_v32": "esg.esg_evidence_contexts_v32",
    "sbv_policy_rate_events": "finstar_gt.sbv_policy_rate_events",
    "ground_truth_v6": "finstar_gt.ground_truth_v6",
}


def read_env(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main(tag):
    env = read_env(os.environ["FINCAP_ENV"])
    conn = psycopg2.connect(host=env["PG_HOST"], port=env["PG_PORT"], user=env["PG_USER"], password=env["PG_PASSWORD"],
                            dbname=env["PG_DATABASE"], options="-c default_transaction_read_only=on")
    conn.set_session(readonly=True)
    out_dir = os.path.join(ROOT, "data", f"snapshot_{tag}")
    os.makedirs(out_dir, exist_ok=False)  # never overwrite a frozen snapshot
    manifest = {"exported_at": datetime.now(timezone.utc).isoformat(), "source": "fin_cap (module schemas)", "tables": {}}
    for name, table in TABLES.items():
        df = pd.read_sql(f"SELECT * FROM {table}", conn)
        for c in df.columns:  # jsonb / arrays / vector come back as python objects
            if df[c].dtype == object and df[c].map(lambda x: isinstance(x, (dict, list))).any():
                df[c] = df[c].map(lambda x: None if x is None else json.dumps(x, ensure_ascii=False))
        path = os.path.join(out_dir, f"{name}.parquet")
        df.to_parquet(path, index=False)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        manifest["tables"][name] = {"table": table, "rows": len(df), "cols": len(df.columns), "sha256": sha}
        print(f"{table} -> {name}: {len(df)} x {len(df.columns)}", flush=True)
    conn.close()
    json.dump(manifest, open(os.path.join(out_dir, "SNAPSHOT_MANIFEST.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y%m%d"))
