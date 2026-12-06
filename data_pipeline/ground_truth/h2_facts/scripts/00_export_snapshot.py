"""Export the finstar tables needed for ground truth v6 to parquet (read-only).

Runs ON the minipc (DB creds come from ~/FPT_Capstone/.env and never leave it).
Usage (from the local machine): scripts/00_snapshot.sh
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd
import psycopg2

TABLES = [
    "BCTC_train_ready_v5",
    "train_ready_meta",
    "labels",
    "ohlcv_daily",
    "features_daily",
    "features_explain",
    "macro_daily",
    "dim_stock",
    "news_articles_input",
    "news_media_attention",
    "news_context",
    "esg_daily_asof_strict_v32",
    "esg_daily_asof_estimated_v32",
    "esg_features_report_level_v32",
    "esg_report_registry_v32",
    "esg_canonical_raw_v32",
    "esg_evidence_corpus_v32",
    "esg_boolean_evidence_v32",
    "esg_dataset_manifest_v32",
]


def read_env(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main(out_dir):
    env = read_env(os.path.expanduser("~/FPT_Capstone/.env"))
    conn = psycopg2.connect(host=env["PG_HOST"], port=env["PG_PORT"], user=env["PG_USER"],
                            password=env["PG_PASSWORD"], dbname=env["PG_DATABASE"])
    conn.set_session(readonly=True)
    os.makedirs(out_dir, exist_ok=True)
    manifest = {"exported_at": datetime.now(timezone.utc).isoformat(), "schema": "finstar", "tables": {}}
    for t in TABLES:
        df = pd.read_sql(f'SELECT * FROM finstar."{t}"', conn)
        for c in df.columns:  # jsonb / arrays / vector come back as python objects
            if df[c].dtype == object and df[c].map(lambda x: isinstance(x, (dict, list))).any():
                df[c] = df[c].map(lambda x: None if x is None else json.dumps(x, ensure_ascii=False))
        path = os.path.join(out_dir, f"{t}.parquet")
        df.to_parquet(path, index=False)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        manifest["tables"][t] = {"rows": len(df), "cols": len(df.columns), "sha256": sha}
        print(f"{t}: {len(df)} x {len(df.columns)}", flush=True)
    conn.close()
    json.dump(manifest, open(os.path.join(out_dir, "SNAPSHOT_MANIFEST.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
