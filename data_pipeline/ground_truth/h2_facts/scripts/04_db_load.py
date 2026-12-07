"""Load parquet/npz files into PostgreSQL module schemas (runs ON the minipc).

    python 04_db_load.py spec.json

spec.json: {"schema": "news", "schema_comment": "...", "tables": [
   {"table": "news_articles", "source": "/path/file.parquet", "comment": "...",
    "types": {"publish_time": "timestamptz"}, "primary_key": ["article_id"],
    "indexes": [["ticker", "effective_trade_date"]], "npz_vector": false}, ...],
 "views": [{"name": "news_articles_input", "sql": "SELECT ... FROM news.news_articles"}]}

Safety: one transaction per spec; CREATE SCHEMA IF NOT EXISTS but CREATE TABLE without
IF NOT EXISTS, so an existing table makes the whole load fail and roll back (nothing is
overwritten). Never touches other schemas. Checks: row count and per-column non-null
count of every table equal the source file.
"""
import datetime as dt
import hashlib
import io
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd
import psycopg2


def read_env(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def infer_type(s):
    if pd.api.types.is_bool_dtype(s):
        return "boolean"
    if pd.api.types.is_integer_dtype(s):
        return "bigint"
    if pd.api.types.is_float_dtype(s):
        return "double precision"
    if isinstance(s.dtype, pd.DatetimeTZDtype):
        return "timestamptz"
    if pd.api.types.is_datetime64_any_dtype(s):
        return "timestamp"
    v = s.dropna()
    v = v.iloc[0] if len(v) else None
    if isinstance(v, (bool, np.bool_)):
        return "boolean"
    if isinstance(v, dt.date) and not isinstance(v, dt.datetime):
        return "date"
    if isinstance(v, (dict, list)):
        return "jsonb"
    return "text"


def pg_array(x):
    """JSON array text or list -> Postgres array literal ('[[1,2],[3,4]]' -> '{{1,2},{3,4}}')."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
    a = json.loads(x) if isinstance(x, str) else (x.tolist() if hasattr(x, "tolist") else x)
    return json.dumps(a).replace("[", "{").replace("]", "}").replace("null", "NULL")


def load_frame(t):
    if t.get("npz_vector"):
        z = np.load(t["source"])
        return pd.DataFrame({"article_id": z["article_id"].astype("int64"),
                             "emb": ["[" + ",".join(f"{v:.7g}" for v in row) + "]" for row in z["emb"]]})
    return pd.read_parquet(t["source"])


def frames(t, chunk=5000):
    """The source as one frame, or (spec "chunked": true) as parquet batches of `chunk` rows: a whole text-heavy table
    in pandas (ground_truth_v7, about 5 GB) does not fit the minipc memory. Types are inferred on the first batch."""
    if t.get("chunked"):
        import pyarrow.parquet as pq
        for b in pq.ParquetFile(t["source"]).iter_batches(batch_size=chunk):
            yield b.to_pandas()
    else:
        yield load_frame(t)


def copy_frame(cur, fq, df, types, chunk=5000):
    """COPY in chunks of rows: one CSV buffer of a whole text-heavy table (ground_truth_v7) ran the minipc out of memory."""
    for i in range(0, len(df), chunk):
        copy_chunk(cur, fq, df.iloc[i:i + chunk], types)


def copy_chunk(cur, fq, df, types):
    out = df.copy()
    for c, ty in types.items():
        if ty.endswith("[]"):
            out[c] = out[c].map(pg_array)
        elif ty == "jsonb":
            out[c] = out[c].map(lambda x: None if x is None or (isinstance(x, float) and np.isnan(x))
                                else (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)))
    buf = io.StringIO()
    out.to_csv(buf, index=False, header=False, na_rep="\\N")
    buf.seek(0)
    cols = ", ".join(f'"{c}"' for c in out.columns)
    cur.copy_expert(f"COPY {fq} ({cols}) FROM STDIN WITH (FORMAT csv, NULL '\\N')", buf)


def main(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    schema = spec["schema"]
    env = read_env(os.path.expanduser("~/FPT_Capstone/.env"))
    con = psycopg2.connect(host=env["PG_HOST"], port=env["PG_PORT"], user=env["PG_USER"],
                           password=env["PG_PASSWORD"], dbname=env["PG_DATABASE"])
    report = []
    try:
        cur = con.cursor()
        cur.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}"')
        if spec.get("schema_comment"):
            cur.execute(f'COMMENT ON SCHEMA "{schema}" IS %s', (spec["schema_comment"],))
        for t in spec["tables"]:
            t["source"] = os.path.expanduser(t["source"])
            parts = frames(t)
            df = next(parts)
            types = {}
            for c in df.columns:
                col_type = t.get("types", {}).get(c)
                if not col_type:
                    if t.get("npz_vector") and c == "emb":
                        col_type = f'vector({t.get("vector_dim", 768)})'
                    else:
                        col_type = infer_type(df[c])
                types[c] = col_type
            fq = f'"{schema}"."{t["table"]}"'
            cols = ", ".join(f'"{c}" {ty}' for c, ty in types.items())
            pk = t.get("primary_key")
            cur.execute(f"CREATE TABLE {fq} ({cols}{', PRIMARY KEY (' + ', '.join(pk) + ')' if pk else ''})")
            n_rows, nonnull = 0, dict.fromkeys(df.columns, 0)
            for part in itertools.chain([df], parts):
                copy_frame(cur, fq, part, types)
                n_rows += len(part)
                for c in part.columns:
                    nonnull[c] += int(part[c].notna().sum())
            for i, idx in enumerate(t.get("indexes", [])):
                cur.execute(f'CREATE INDEX "{t["table"][:40]}_idx{i}" ON {fq} ({", ".join(idx)})')
            src_sha = sha256(t["source"])
            cur.execute(f"COMMENT ON TABLE {fq} IS %s",
                        (f"{t.get('comment', '')} | source: {os.path.basename(t['source'])} sha256={src_sha} "
                         f"| loaded {dt.datetime.now().isoformat(timespec='seconds')} by GroundTruth/scripts/04_db_load.py",))
            # checks: rows and non-null count per column
            cur.execute("SELECT count(*), " + ", ".join(f'count("{c}")' for c in df.columns) + f" FROM {fq}")
            got = cur.fetchone()
            want = (n_rows,) + tuple(nonnull[c] for c in df.columns)
            bad = [c for c, g, w in zip(["<rows>"] + list(df.columns), got, want) if g != w]
            assert not bad, f"{fq}: mismatch in {bad[:5]}"
            report.append({"table": f"{schema}.{t['table']}", "rows": n_rows, "cols": len(df.columns),
                           "source_sha256": src_sha})
            print(f"  {schema}.{t['table']}: {n_rows:,} rows x {len(df.columns)} cols OK", flush=True)
        for v in spec.get("views", []):
            cur.execute(f'CREATE VIEW "{schema}"."{v["name"]}" AS {v["sql"]}')
            print(f"  view {schema}.{v['name']} OK", flush=True)
        con.commit()
        print(f"COMMIT schema {schema}")
    except Exception:
        con.rollback()
        print("ROLLBACK: nothing written")
        raise
    finally:
        con.close()
    json.dump(report, open(spec_path.replace(".json", "_report.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
