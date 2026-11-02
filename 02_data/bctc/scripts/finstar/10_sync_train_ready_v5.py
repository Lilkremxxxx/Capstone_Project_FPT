"""
Phase 10: load finstar_train_ready_v5.parquet into PostgreSQL `fin_cap` (credentials: BCTC_Crawler/.env, PG_* keys).
  finstar.train_ready_v5    one row per sample_id (79,676 rows, 25 columns, arrays kept as arrays)
  finstar.train_ready_meta  parquet sha256, row count and the scaler JSON that belongs to it
With --drop-old, also drops the three legacy BCTC tables (public.financial_report_features / _versions / financial_reports_quarterly)
after backing them up to BCTC_Process/11_Feature_Engineering_FinSTAR/backups/. Everything (create, load, read-back compare, drop) runs
in ONE transaction: any mismatch rolls back and leaves the database untouched. --dry-run runs it all and then rolls back.
label_direction is the raw skeleton label (-1 FLAT, 0 DOWN, 1 UP); the PyTorch remap lives in dataset_loader.LABEL_MAP.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import psycopg2
from dotenv import load_dotenv

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
V5 = os.path.join(BASE, "BCTC_Done", "finstar", "finstar_train_ready_v5.parquet")
SCALER = os.path.join(BASE, "BCTC_Done", "finstar", "finstar_v5_tabular_scaler.json")
BACKUPS = os.path.join(BASE, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "backups")
OLD_TABLES = ["financial_report_features", "financial_report_versions", "financial_reports_quarterly"]  # none is referenced by another object
NULL = r"\N"
CHUNK = 4000

COLUMNS = {  # name -> PostgreSQL type, in parquet order
    "sample_id": "text PRIMARY KEY", "ticker": "text NOT NULL", "date": "date NOT NULL", "split": "text NOT NULL",
    "label_direction": "smallint NOT NULL", "excess_return_5d": "double precision", "forward_return_5d": "double precision",
    "ground_truth_explanation": "text", "text_prompt_prefix": "text",
    "tabular_feature_vector": "real[]", "tabular_mask_vector": "real[]", "ohlcv_window": "double precision[]",
    "macro_tabular": "double precision[]", "close": "double precision", "news_7d_count": "integer",
    "prediction_at": "timestamptz", "bctc_filing_id": "text", "bctc_version_id": "text", "bctc_published_at": "timestamptz",
    "bctc_available_at": "timestamptz", "bctc_published_precision": "text", "bctc_publication_status": "text",
    "bctc_pdf_sha256": "text", "bctc_payload_sha256": "text", "bctc_age_days": "integer"}
F32_ARRAYS, F64_ARRAYS = ("tabular_feature_vector", "tabular_mask_vector"), ("ohlcv_window", "macro_tabular")
TS_COLS = ("prediction_at", "bctc_published_at", "bctc_available_at")
TEXT_COLS = ("sample_id", "ticker", "split", "ground_truth_explanation", "text_prompt_prefix", "bctc_filing_id", "bctc_version_id",
             "bctc_published_precision", "bctc_publication_status", "bctc_pdf_sha256", "bctc_payload_sha256")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def as_array(v, dtype):
    """Parquet list columns arrive as object arrays of arrays (ohlcv_window); stack them before casting."""
    return (np.stack(v) if getattr(v, "dtype", None) == object else np.asarray(v)).astype(dtype)


def arr_literal(a):
    """PostgreSQL array literal ({{..},{..}} when 2-D); shortest round-trip repr per element; rejects NaN/Inf."""
    assert np.isfinite(a).all(), "NaN/Inf in array column"
    lit = lambda x: "{" + ",".join(lit(i) for i in x) + "}" if x.ndim else (repr(x.item()) if x.dtype == np.float64 else str(x))  # noqa: E731
    return lit(a)


def cell(col, v):
    if col in F32_ARRAYS:
        return arr_literal(as_array(v, np.float32))
    if col in F64_ARRAYS:
        return arr_literal(as_array(v, np.float64))
    if v is None or v is pd.NaT or v is pd.NA or (isinstance(v, float) and np.isnan(v)):
        return NULL
    if col == "date":
        return pd.Timestamp(v).strftime("%Y-%m-%d")
    if col in TS_COLS:
        return pd.Timestamp(v).isoformat()
    if col in ("label_direction", "news_7d_count", "bctc_age_days"):
        return str(int(v))
    return repr(float(v)) if isinstance(v, (float, np.floating)) else str(v)


def copy_rows(cur, df, table):
    for i in range(0, len(df), CHUNK):
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        part = df.iloc[i:i + CHUNK]
        for row in zip(*(part[c].tolist() for c in COLUMNS)):
            w.writerow([cell(c, v) for c, v in zip(COLUMNS, row)])
        buf.seek(0)
        cur.copy_expert(f"COPY {table} ({', '.join(COLUMNS)}) FROM STDIN WITH (FORMAT csv, NULL '\\N')", buf)


def norm_text(seq):
    return [None if (x is None or x is pd.NA or (isinstance(x, float) and np.isnan(x))) else x for x in seq]


def verify(conn, df, table):
    """Server-side cursor read-back of every row, compared column by column with the parquet. Raises on the first difference."""
    ref = df.sort_values("sample_id").reset_index(drop=True)
    seen = 0
    with conn.cursor(name="verify_cur") as cur:
        cur.itersize = 2000
        cur.execute(f"SELECT {', '.join(COLUMNS)} FROM {table} ORDER BY sample_id")
        while rows := cur.fetchmany(2000):
            got = pd.DataFrame(rows, columns=list(COLUMNS))
            exp = ref.iloc[seen:seen + len(got)].reset_index(drop=True)
            for c in COLUMNS:
                if c in TEXT_COLS:
                    ok = norm_text(got[c]) == norm_text(exp[c])
                elif c == "date":
                    ok = pd.to_datetime(got[c]).reset_index(drop=True).equals(pd.to_datetime(exp[c]).reset_index(drop=True))
                elif c in TS_COLS:
                    a, b = pd.to_datetime(got[c], utc=True), pd.to_datetime(exp[c], utc=True)
                    ok = ((a.astype("datetime64[ns, UTC]") == b.astype("datetime64[ns, UTC]")) | (a.isna() & b.isna())).all()
                elif c in F32_ARRAYS + F64_ARRAYS:
                    dt = np.float32 if c in F32_ARRAYS else np.float64
                    ok = np.array_equal(np.array(got[c].tolist(), dtype=dt), np.stack([as_array(x, dt) for x in exp[c]]))
                else:
                    ok = np.array_equal(got[c].astype("float64").to_numpy(), exp[c].astype("float64").to_numpy(), equal_nan=True)
                if not ok:
                    raise AssertionError(f"read-back mismatch in column {c} (rows {seen}..{seen + len(got)})")
            seen += len(got)
    assert seen == len(ref), f"read-back rows {seen} != {len(ref)}"
    return seen


def backup_old(conn, stamp):
    os.makedirs(BACKUPS, exist_ok=True)
    for t in OLD_TABLES:
        data = pd.read_sql(f"SELECT * FROM public.{t}", conn)
        with conn.cursor() as cur:
            cur.execute(f"SELECT count(*) FROM public.{t}")
            n = cur.fetchone()[0]
        path = os.path.join(BACKUPS, f"db_drop_{stamp}_{t}.parquet")
        data.to_parquet(path, index=False)
        assert len(pd.read_parquet(path)) == n == len(data), f"backup of {t} incomplete"
        print(f"backup {t}: {n:,} rows -> {os.path.basename(path)}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="do everything, verify, then roll back")
    ap.add_argument("--drop-old", action="store_true", help="back up and drop the legacy public.financial_report* tables")
    args = ap.parse_args()

    load_dotenv(os.path.join(BASE, ".env"))
    df = pd.read_parquet(V5)
    assert list(df.columns) == list(COLUMNS), f"parquet columns differ from DDL: {set(df.columns) ^ set(COLUMNS)}"
    assert df.sample_id.is_unique and df.label_direction.isin([-1, 0, 1]).all()
    digest, scaler = sha256(V5), json.load(open(SCALER, encoding="utf-8"))
    print(f"v5: {len(df):,} rows x {df.shape[1]} cols, sha256 {digest[:16]}...")

    conn = psycopg2.connect(host=os.environ["PG_HOST"], port=int(os.environ["PG_PORT"]), user=os.environ["PG_USER"],
                            password=os.environ["PG_PASSWORD"], dbname=os.environ["PG_DATABASE"], connect_timeout=15)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    if args.drop_old and not args.dry_run:
        backup_old(conn, stamp)
        conn.rollback()
    try:
        with conn.cursor() as cur:
            cur.execute("DROP TABLE IF EXISTS finstar.train_ready_v5")
            cur.execute("CREATE TABLE finstar.train_ready_v5 (" + ", ".join(f"{c} {t}" for c, t in COLUMNS.items()) + ")")
            cur.execute("COMMENT ON COLUMN finstar.train_ready_v5.label_direction IS 'raw skeleton label: -1 FLAT, 0 DOWN, 1 UP'")
            t0 = time.time()
            copy_rows(cur, df, "finstar.train_ready_v5")
            print(f"loaded in {time.time() - t0:.0f}s")
            cur.execute("CREATE INDEX train_ready_v5_split_idx ON finstar.train_ready_v5 (split)")
            cur.execute("CREATE INDEX train_ready_v5_ticker_date_idx ON finstar.train_ready_v5 (ticker, date)")
            cur.execute("CREATE TABLE IF NOT EXISTS finstar.train_ready_meta (version text PRIMARY KEY, parquet_sha256 text NOT NULL, "
                        "n_rows integer NOT NULL, scaler jsonb NOT NULL, loaded_at timestamptz NOT NULL DEFAULT now())")
            cur.execute("INSERT INTO finstar.train_ready_meta (version, parquet_sha256, n_rows, scaler) VALUES ('v5', %s, %s, %s) "
                        "ON CONFLICT (version) DO UPDATE SET parquet_sha256 = EXCLUDED.parquet_sha256, n_rows = EXCLUDED.n_rows, "
                        "scaler = EXCLUDED.scaler, loaded_at = now()", (digest, len(df), json.dumps(scaler)))
        print(f"read-back compare: {verify(conn, df, 'finstar.train_ready_v5'):,} rows identical to the parquet")
        if args.drop_old:
            with conn.cursor() as cur:
                for t in OLD_TABLES:
                    cur.execute(f"DROP TABLE public.{t}")  # no CASCADE: fails loudly if anything depends on it
            print("dropped:", ", ".join(OLD_TABLES))
        if args.dry_run:
            conn.rollback()
            print("DRY RUN: rolled back, database unchanged.")
        else:
            conn.commit()
            print("COMMITTED.")
    except Exception:
        conn.rollback()
        print("ERROR: rolled back, database unchanged.")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
