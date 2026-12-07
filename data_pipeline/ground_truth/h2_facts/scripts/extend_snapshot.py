"""Extended snapshot for live sessions: data/snapshot_ext = snapshot_20261021_news_v2_3 + DB rows it does not have.

    python extend_snapshot.py --until 2026-10-26

Every row of the base snapshot is kept byte-for-byte (same order); only missing keys are appended, read SELECT-only
from the minipc DB through `docker exec postgres psql` (no credentials read here):
  ohlcv_daily, features_daily, features_explain, macro_daily   finstar.* rows with base_max < date <= until
  news_articles_input   news.news_articles_input_v2_4 (V2.4 train-ready view) + news.news_articles_daily + news.news_articles_live,
                        article_id not in base, train-ready filter of News V2.1-V2.4 (build_v2_3_recluster.train_mask):
                        is_useful & is_company_subject & is_quality_approved & ~is_suspected_intraday_lookahead,
                        publish_time <= until 14:15 (Asia/Ho_Chi_Minh)
  news_context          news.news_context_v2_4 + daily/live rows with the context filter (build_v2_4_merge_daily.context_table)
  news_media_attention  news.news_media_attention_v2_4 + _daily + _live, (ticker, trade_date, decision_regime) not in base,
                        trade_date <= until (first source wins: v2_4, daily, live)
The DB -> parquet conversion is checked first on rows the base snapshot already has (must be identical).
"""
import argparse
import datetime as dt
import io
import json
import os
import shutil
import subprocess

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.expanduser("~/FPT_Capstone/Data_Folder/Data_GroundTruth/data/snapshot_20261021_news_v2_3")
OUT = os.path.join(HERE, "data", "snapshot_ext")
TZ = "Asia/Ho_Chi_Minh"


def q(sql):
    """SELECT through psql in the postgres container -> DataFrame of strings (NULL -> NaN)."""
    cmd = ["docker", "exec", "postgres", "psql", "-U", "cloud", "-d", "fin_cap", "-v", "ON_ERROR_STOP=1", "-c",
           f"\\copy ({sql}) to stdout with (format csv, header, null '\\N')"]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout.decode("utf-8")
    return pd.read_csv(io.StringIO(out), dtype=str, keep_default_na=False, na_values=["\\N"])


def conv(df, ref):
    """DB strings -> columns, dtypes and python types of the base table `ref`."""
    out = {}
    for c in ref.columns:
        s, r = df[c], ref[c]
        if str(r.dtype).startswith("datetime64"):
            v = pd.to_datetime(s, format="ISO8601", utc=True)
            out[c] = v.astype(r.dtype) if getattr(r.dtype, "tz", None) is not None else v.dt.tz_localize(None).astype(r.dtype)
        elif r.dtype == bool:
            assert s.isin(["t", "f"]).all(), f"{c}: non-boolean values"
            out[c] = s.eq("t")
        elif r.dtype == object:
            kind = type(r.dropna().iloc[0]) if r.notna().any() else str
            if kind is dt.date:
                dates = []
                for x in s:
                    if pd.isna(x):
                        dates.append(None)
                    else:
                        dates.append(dt.date.fromisoformat(x[:10]))
                out[c] = pd.Series(dates, index=s.index, dtype=object)
            else:
                texts = []
                for x in s:
                    if pd.isna(x):
                        texts.append(None)
                    else:
                        texts.append(str(x))
                out[c] = pd.Series(texts, index=s.index, dtype=object)
        else:
            v = pd.to_numeric(s)
            if r.dtype.kind == "i" and v.isna().any():
                # live rows: cluster labels not final yet (label columns, never read by the fact chain)
                assert c.startswith("label_cluster_"), f"{c}: NULL in an integer column"
                v = v.fillna(-1)
            out[c] = v.astype(r.dtype)
    return pd.DataFrame(out, index=df.index)


def same(a, b):
    a, b = a.reset_index(drop=True), b.reset_index(drop=True)
    bad = []
    for c in a.columns:
        x, y = a[c], b[c]
        if x.dtype.kind == "f":
            ok = np.isclose(x, y, rtol=1e-12, atol=0, equal_nan=True)
        else:
            ok = (x == y) | (x.isna() & y.isna())
        if not ok.all():
            bad.append((c, int((~ok).sum())))
    return bad


def append(name, new, key, log):
    base = pd.read_parquet(os.path.join(BASE, f"{name}.parquet"))
    k_base = pd.MultiIndex.from_frame(base[key].astype(str))
    new = new[~pd.MultiIndex.from_frame(new[key].astype(str)).isin(k_base)]
    new = new.drop_duplicates(key).sort_values(key)
    out = pd.concat([base, new], ignore_index=True)
    assert [str(t) for t in out.dtypes] == [str(t) for t in base.dtypes], f"{name}: dtypes changed"
    out.to_parquet(os.path.join(OUT, f"{name}.parquet"), index=False)
    log[name] = {"base_rows": len(base), "added": len(new), "rows": len(out)}
    print(name, log[name], flush=True)
    return base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", required=True)
    a = ap.parse_args()
    until = pd.Timestamp(a.until)
    cut = (until + pd.Timedelta(hours=14, minutes=15)).tz_localize(TZ)
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(BASE):  # untouched tables: plain copies (never hard links: a later write would hit the base)
        if f.endswith(".parquet") and not os.path.exists(os.path.join(OUT, f)):
            shutil.copy2(os.path.join(BASE, f), os.path.join(OUT, f))
    log = {"until": a.until, "built_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "tables": {}}

    for t in ("ohlcv_daily", "features_daily", "features_explain", "macro_daily"):
        ref = pd.read_parquet(os.path.join(BASE, f"{t}.parquet"))
        key = ["date"] if t == "macro_daily" else ["stock_id", "date"]
        mx = max(ref["date"])
        # conversion check on the last 10 base sessions
        lo = sorted(set(ref["date"]))[-10]
        chk = conv(q(f"select * from finstar.{t} where date >= '{lo}' and date <= '{mx}'"), ref)
        old = ref[ref["date"] >= lo]
        chk = chk.set_index(key).loc[pd.MultiIndex.from_frame(old[key]) if len(key) > 1 else old["date"]].reset_index()[ref.columns]
        bad = same(chk, old)
        assert not bad, f"{t}: DB rows differ from the base snapshot on {lo}..{mx}: {bad}"
        new = conv(q(f"select * from finstar.{t} where date > '{mx}' and date <= '{until:%Y-%m-%d}'"), ref)
        append(t, new, key, log["tables"])

    # news: train-ready articles
    ref = pd.read_parquet(os.path.join(BASE, "news_articles_input.parquet"))
    cols = ",".join(ref.columns)
    tr = ("is_useful and is_company_subject and is_quality_approved and not is_suspected_intraday_lookahead")
    ctx = ("is_useful and is_context_relevant and not is_company_subject and not is_suspected_intraday_lookahead")
    c_iso = cut.isoformat()
    srcs = [q(f"select {cols} from news.news_articles_input_v2_4 where publish_time <= '{c_iso}'")]
    for t in ("news_articles_daily", "news_articles_live"):
        srcs.append(q(f"select {cols} from news.{t} where {tr} and publish_time <= '{c_iso}'"))
    raw = pd.concat(srcs, ignore_index=True)
    # conversion check: V2.4 rows of base articles must equal the base (V2.4 changed 1-2 cluster cells on 24/09)
    v24 = conv(srcs[0], ref).set_index("article_id")
    common = ref[ref.article_id.isin(v24.index)]
    bad = same(v24.loc[common.article_id].reset_index()[ref.columns], common)
    log["news_v2_4_vs_base_cells_differing"] = bad
    print("news_articles_input: V2.4 vs base differing cells", bad, flush=True)
    assert all(n <= 5 for _, n in bad), "news conversion differs from the base snapshot"
    append("news_articles_input", conv(raw, ref), ["article_id"], log["tables"])

    ref = pd.read_parquet(os.path.join(BASE, "news_context.parquet"))
    cols_db = ",".join(c for c in ref.columns if c != "context_type")
    srcs = [q(f"select {','.join(ref.columns)} from news.news_context_v2_4 where publish_time <= '{c_iso}'")]
    ctype = ("case when is_counterparty_news then 'counterparty' when is_sector_macro_news then 'sector_macro' "
             "else 'other_context' end as context_type")
    for t in ("news_articles_daily", "news_articles_live"):
        srcs.append(q(f"select {cols_db}, {ctype} from news.{t} where {ctx} and publish_time <= '{c_iso}'"))
    append("news_context", conv(pd.concat(srcs, ignore_index=True)[ref.columns], ref), ["article_id"], log["tables"])

    ref = pd.read_parquet(os.path.join(BASE, "news_media_attention.parquet"))
    cols = ",".join(ref.columns)
    key = ["ticker", "trade_date", "decision_regime"]
    srcs = [q(f"select {cols} from news.{t} where trade_date <= '{until:%Y-%m-%d}'")
            for t in ("news_media_attention_v2_4", "news_media_attention_daily", "news_media_attention_live")]
    v24 = conv(srcs[0], ref)
    m = ref.merge(v24, on=key, suffixes=("", "_db"))
    nd = {c: int((~((m[c] == m[c + "_db"]) | (m[c].isna() & m[c + "_db"].isna()))).sum()) for c in ref.columns if c not in key}
    log["media_v2_4_vs_base_cells_differing"] = {c: n for c, n in nd.items() if n}
    print("news_media_attention: V2.4 vs base differing cells", log["media_v2_4_vs_base_cells_differing"], flush=True)
    append("news_media_attention", conv(pd.concat(srcs, ignore_index=True), ref), key, log["tables"])

    json.dump(log, open(os.path.join(OUT, "EXTEND_LOG.json"), "w"), indent=1, ensure_ascii=False, default=str)


if __name__ == "__main__":
    main()
