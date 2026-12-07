"""
Import FinSTAR ESG v3.2.0 (data/esg_v3_2) into PostgreSQL schema finstar as NEW *_v32 objects.

Non-destructive: refuses to run if any *_v32 object already exists; everything (CREATE, COPY, PK, indexes,
view, metadata) happens in ONE transaction that is committed only if every validation check passes.
Source parquet/JSON files are only read. (src/import_to_database.py is the legacy UPSERT importer.)

Run:     python -m src.import_esg_v32_postgres            (import + validate, commit or rollback)
Verify:  python -m src.import_esg_v32_postgres verify     (read-only checks on the committed import)
"""
import csv
import io
import json
import math
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from src.features.export_canonical_esg import _connect, sha256_file

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "esg_v3_2"
SCHEMA = "finstar"
VIEW = "v_esg_model_ready_v32"
META_TABLE = "esg_dataset_manifest_v32"

TABLES = {  # table -> (source file, primary key or None)
    "esg_canonical_raw_v32": ("esg_canonical_raw.parquet", "report_id"),
    "esg_report_registry_v32": ("report_registry_verified.parquet", "report_id"),
    "esg_boolean_evidence_v32": ("boolean_evidence.parquet", ("report_id", "feature_name")),
    "esg_features_report_level_v32": ("esg_features_report_level.parquet", "report_id"),
    "esg_daily_asof_strict_v32": ("esg_daily_asof_strict.parquet", "sample_id"),
    "esg_daily_asof_estimated_v32": ("esg_daily_asof_estimated_sensitivity.parquet", "sample_id"),
    "esg_evidence_corpus_v32": ("evidence_corpus.parquet", None),
    "esg_evidence_contexts_v32": ("evidence_contexts.parquet", "report_id"),
}
INDEXES = {
    "esg_report_registry_v32": [("stock_id", "effective_session"), ("publication_verified",)],
    "esg_features_report_level_v32": [("stock_id", "fiscal_year")],
    "esg_daily_asof_strict_v32": [("stock_id", "prediction_date"), ("report_id",), ("prediction_date",)],
    "esg_daily_asof_estimated_v32": [("stock_id", "prediction_date"), ("report_id",)],
    "esg_evidence_corpus_v32": [("report_id",), ("stock_id", "fiscal_year")],
    "esg_boolean_evidence_v32": [("stock_id", "fiscal_year")],
}
INTEGER_HINT = {"fiscal_year", "page", "conflict_negative_page", "report_age_days"}  # NaN-padded integer columns
LEGACY = ["overall_esg_score", "e_score", "s_score", "g_score", "g_esg_score", "total_esg_score",
          "csi100_inclusion", "is_big4_audited", "vnsi_inclusion", "scope1_tco2e", "scope2_tco2e",
          "log_scope1", "log_scope2", "delta_scope1", "delta_scope2", "ghg_intensity"]
MODEL_FACING = ["esg_features_report_level_v32", "esg_daily_asof_strict_v32"]


def pg_type(col: str, s: pd.Series) -> str:
    dt = str(s.dtype)
    nn = s.dropna()
    if col.endswith("_json"):
        return "JSONB"
    if dt in ("bool", "boolean"):
        return "BOOLEAN"
    if dt.startswith(("int", "Int", "uint")):
        return "BIGINT" if dt in ("int64", "Int64", "uint64") else "INTEGER"
    if dt.startswith("datetime64"):
        return "TIMESTAMPTZ" if "UTC" in dt or "," in dt else "TIMESTAMP"
    if dt.startswith(("float", "Float")):
        if col in INTEGER_HINT and (nn % 1 == 0).all():
            return "BIGINT"
        return "DOUBLE PRECISION"
    kinds = {type(v) for v in nn}
    if kinds and kinds <= {date}:
        return "DATE"
    if kinds and kinds <= {bool}:
        return "BOOLEAN"
    if not kinds and col in INTEGER_HINT:
        return "BIGINT"
    return "TEXT"


def _cell(v, typ: str):
    if v is None or v is pd.NA or v is pd.NaT or (isinstance(v, float) and math.isnan(v)):
        return None
    if typ == "BOOLEAN":
        return "t" if bool(v) else "f"
    if typ == "BIGINT":
        return str(int(v))
    if isinstance(v, (datetime, pd.Timestamp, date)):
        return v.isoformat()
    if isinstance(v, (float, np.floating)):
        if math.isinf(v):
            raise ValueError("infinite value cannot be preserved")
        return repr(float(v))  # numpy 2 repr would be 'np.float64(...)'
    return str(v)


def copy_frame(cur, table: str, df: pd.DataFrame, types: dict):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    cols = list(df.columns)
    for row in df.itertuples(index=False, name=None):
        csv_row = []
        for v, col in zip(row, cols):
            c = _cell(v, types[col])
            if c is None:
                csv_row.append("\\N")
            else:
                csv_row.append(c)
        w.writerow(csv_row)
    buf.seek(0)
    col_sql = ", ".join(f'"{c}"' for c in cols)
    cur.copy_expert(f"COPY {SCHEMA}.{table} ({col_sql}) FROM STDIN WITH (FORMAT csv, NULL '\\N')", buf)


def model_view_sql(token_map: dict) -> str:
    feats = [c for t in ("ESG_E", "ESG_S", "ESG_G", "ESG_META") for c in token_map["tokens"][t]]
    ids = ["sample_id", "stock_id", "prediction_date", "report_id", "fiscal_year", "effective_session", "report_age_days"]
    cols = ids + [c for c in feats if c not in ids]
    return (f"CREATE VIEW {SCHEMA}.{VIEW} AS SELECT " + ", ".join(f'"{c}"' for c in cols)
            + f" FROM {SCHEMA}.esg_daily_asof_strict_v32")


def scalar(cur, sql: str):
    cur.execute(sql)
    return cur.fetchone()[0]


def verify(cur, frames=None) -> dict:
    """All checks; any non-zero violation fails the import. frames: source DataFrames (default: re-read)."""
    frames = frames or {t: pd.read_parquet(SRC / f) for t, (f, _) in TABLES.items()}
    out = {"row_counts": {}, "null_mismatches": {}, "duplicate_keys": {}}
    for t, (_, pk) in TABLES.items():
        out["row_counts"][t] = {"db": scalar(cur, f"SELECT COUNT(*) FROM {SCHEMA}.{t}"), "source": len(frames[t])}
        mism = {}
        for c in frames[t].columns:
            n_null = scalar(cur, f'SELECT COUNT(*) FROM {SCHEMA}.{t} WHERE "{c}" IS NULL')
            if n_null != int(frames[t][c].isna().sum()):
                mism[c] = {"db_nulls": n_null, "source_nulls": int(frames[t][c].isna().sum())}
        out["null_mismatches"][t] = mism
        if pk:
            keys = ", ".join(f'"{k}"' for k in ((pk,) if isinstance(pk, str) else pk))
            out["duplicate_keys"][t] = scalar(cur, f"SELECT COUNT(*) FROM (SELECT {keys} FROM {SCHEMA}.{t} GROUP BY {keys} HAVING COUNT(*) > 1) d")
    for t in ("esg_daily_asof_strict_v32", "esg_daily_asof_estimated_v32"):
        out["duplicate_keys"][f"{t}(stock_id,prediction_date)"] = scalar(
            cur, f"SELECT COUNT(*) FROM (SELECT stock_id, prediction_date FROM {SCHEMA}.{t} GROUP BY 1,2 HAVING COUNT(*) > 1) d")
    d, r = f"{SCHEMA}.esg_daily_asof_strict_v32", f"{SCHEMA}.esg_report_registry_v32"
    out["pit"] = {
        "unverified_report_in_strict": scalar(cur, f"SELECT COUNT(*) FROM {d} s JOIN {r} g USING (report_id) WHERE s.report_available = 1 AND NOT g.publication_verified"),
        "estimated_record_in_strict": scalar(cur, f"SELECT COUNT(*) FROM {d} WHERE report_available = 1 AND pit_mode_used IS DISTINCT FROM 'VERIFIED'"),
        "non_strict_dataset_mode": scalar(cur, f"SELECT COUNT(*) FROM {d} WHERE dataset_mode <> 'STRICT'"),
        "effective_session_after_prediction_date": scalar(cur, f"SELECT COUNT(*) FROM {d} WHERE effective_session > prediction_date"),
        "registry_effective_session_not_after_publication": scalar(cur, f"SELECT COUNT(*) FROM {r} WHERE publication_verified AND NOT (effective_session > published_at)"),
        "sample_on_or_before_publication": scalar(cur, f"SELECT COUNT(*) FROM {d} s JOIN {r} g USING (report_id) WHERE s.report_available = 1 AND s.prediction_date <= g.published_at"),
        "negative_report_age": scalar(cur, f"SELECT COUNT(*) FROM {d} WHERE report_age_days < 0"),
        "available_without_report": scalar(cur, f"SELECT COUNT(*) FROM {d} WHERE (report_available = 1) <> (report_id IS NOT NULL)"),
        "future_report_fiscal_year": scalar(cur, f"SELECT COUNT(*) FROM {d} WHERE report_available = 1 AND fiscal_year >= EXTRACT(YEAR FROM prediction_date)"),
    }
    cur.execute("SELECT table_name, column_name FROM information_schema.columns WHERE table_schema = %s AND table_name = ANY(%s)",
                (SCHEMA, MODEL_FACING + [VIEW, "esg_canonical_raw_v32"]))
    out["legacy_columns"] = sorted(f"{t}.{c}" for t, c in cur.fetchall() if c in LEGACY)
    cur.execute(f"SELECT token_feature_map_json -> 'tokens', manifest_json -> 'artifacts', source_provenance FROM {SCHEMA}.{META_TABLE}")
    tokens, artifacts, prov = cur.fetchone()
    out["token_dims"] = {t: len(v) for t, v in tokens.items()}
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = %s AND table_name = %s", (SCHEMA, VIEW))
    view_cols = {c for (c,) in cur.fetchall()}
    out["view_missing_token_features"] = sorted({c for v in tokens.values() for c in v} - view_cols)
    out["view_forbidden_columns"] = sorted((view_cols & {"dataset_mode", "pit_mode_used", "label_end_date", "estimated_available_at",
                                                          "effective_session_estimated", "summary_rationale"})
                                           | {c for c in view_cols if c.startswith("audit_")})
    out["checksum_mismatches"] = sorted(t for t, p in prov.items() if p["sha256"] != sha256_file(SRC / p["source_file"])
                                        or p["sha256"] != artifacts[p["source_file"]]["sha256"])
    out["violations"] = (
        sum(v["db"] != v["source"] for v in out["row_counts"].values())
        + sum(len(m) for m in out["null_mismatches"].values())
        + sum(out["duplicate_keys"].values()) + sum(out["pit"].values()) + len(out["legacy_columns"])
        + len(out["view_missing_token_features"]) + len(out["view_forbidden_columns"]) + len(out["checksum_mismatches"]))
    return out


def run_import():
    manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
    tmap = json.loads((SRC / "esg_token_feature_map.json").read_text(encoding="utf-8"))
    schema = json.loads((SRC / "feature_schema.json").read_text(encoding="utf-8"))
    frames = {t: pd.read_parquet(SRC / f) for t, (f, _) in TABLES.items()}
    conn = _connect()
    conn.set_session(readonly=False, autocommit=False)
    cur = conn.cursor()
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = %s AND table_name LIKE %s",
                (SCHEMA, "%\\_v32"))
    existing = [r[0] for r in cur.fetchall()]
    if existing:
        conn.close()
        raise SystemExit(f"v32 objects already exist, refusing to overwrite: {existing}")
    imported_at = datetime.now(timezone.utc).isoformat()
    provenance, ddl = {}, {}
    try:
        for t, (f, pk) in TABLES.items():
            df = frames[t]
            types = {c: pg_type(c, df[c]) for c in df.columns}
            cur.execute(f"CREATE TABLE {SCHEMA}.{t} (" + ", ".join(f'"{c}" {types[c]}' for c in df.columns) + ")")
            copy_frame(cur, t, df, types)
            if pk:
                keys = ", ".join(f'"{k}"' for k in ((pk,) if isinstance(pk, str) else pk))
                cur.execute(f"ALTER TABLE {SCHEMA}.{t} ADD PRIMARY KEY ({keys})")
            for i, idx in enumerate(INDEXES.get(t, [])):
                cur.execute(f"CREATE INDEX {t}_ix{i} ON {SCHEMA}.{t} (" + ", ".join(f'"{c}"' for c in idx) + ")")
            cur.execute(f"COMMENT ON TABLE {SCHEMA}.{t} IS %s",
                        (f"FinSTAR ESG v3.2.0 | source data/esg_v3_2/{f} | sha256 {manifest['artifacts'][f]['sha256']}"
                         + (" | ESTIMATED_SENSITIVITY - NOT PRIMARY, never use for strict PIT" if "estimated" in t else ""),))
            provenance[t] = {"source_file": f, "source_path": str(SRC / f), "sha256": sha256_file(SRC / f),
                             "rows": len(df), "imported_at": imported_at}
            ddl[t] = types
        cur.execute(f"""CREATE TABLE {SCHEMA}.{META_TABLE} (
            dataset_version TEXT PRIMARY KEY, manifest_json JSONB NOT NULL, token_feature_map_json JSONB NOT NULL,
            feature_schema_json JSONB NOT NULL, source_provenance JSONB NOT NULL, column_types JSONB NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
        cur.execute(f"INSERT INTO {SCHEMA}.{META_TABLE} VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (manifest["dataset_version"], json.dumps(manifest, ensure_ascii=False), json.dumps(tmap),
                     json.dumps(schema, ensure_ascii=False), json.dumps(provenance), json.dumps(ddl), imported_at))
        cur.execute(model_view_sql(tmap))
        cur.execute(f"COMMENT ON VIEW {SCHEMA}.{VIEW} IS %s",
                    ("FinSTAR ESG v3.2.0 strict model-facing view: identifiers, PIT join keys, default E/S/G/META features "
                     "(unscaled; fit scaling per fold on training reports only)",))
        result = verify(cur, frames)
        if result["violations"]:
            conn.rollback()
            print(json.dumps(result, indent=2, default=str))
            raise SystemExit(f"validation failed ({result['violations']} violations): ROLLED BACK")
        conn.commit()
        print(json.dumps(result, indent=2, default=str))
        print("COMMITTED")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def run_verify():
    conn = _connect()  # readonly session
    try:
        print(json.dumps(verify(conn.cursor()), indent=2, default=str))
    finally:
        conn.close()


if __name__ == "__main__":
    run_verify() if sys.argv[1:] == ["verify"] else run_import()
