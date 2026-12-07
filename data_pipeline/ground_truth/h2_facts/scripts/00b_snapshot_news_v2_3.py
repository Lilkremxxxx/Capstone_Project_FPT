"""Snapshot for ground truth with News V2.3 (News/v2/README_V2_3.md).

Input:  data/snapshot_20261017/ (DB export of V2.2, not modified) + News/v2/data_v2_3/*.parquet
Output: data/snapshot_20261021_news_v2_3/ = the old snapshot with the 3 news tables replaced by V2.3;
        other tables are hard links to the old files. Use it with GT_SNAPSHOT=snapshot_20261021_news_v2_3.

The DB round trip changed dtypes (string -> object, publish_time -> datetime64[ns, UTC], date strings ->
datetime.date) and row order. to_snapshot_format() repeats those changes; it is checked by rebuilding the old
snapshot tables from the V2.2 files, cell for cell, before it is applied to V2.3. Existing rows keep the old
snapshot order; rows new in V2.3 (140 train-ready articles) are appended sorted by article_id.
"""
import datetime as dt
import hashlib
import json
import os
import shutil

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "data", "snapshot_20261017")
NEW = os.path.join(ROOT, "data", "snapshot_20261021_news_v2_3")
NEWS = os.path.join(os.path.dirname(ROOT), "News", "v2")
TABLES = {  # snapshot table -> (file stem without version, key)
    "news_articles_input": ("train_ready_multimodal_news", ["article_id"]),
    "news_context": ("context_news", ["article_id"]),
    "news_media_attention": ("media_attention_by_session", ["ticker", "trade_date", "decision_regime"]),
}


def to_snapshot_format(df: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    """Columns and dtypes of `ref` (an old snapshot table) applied to a News parquet table."""
    out = {}
    for c in ref.columns:
        s, r = df[c], ref[c]
        sample = r.dropna()
        if str(r.dtype).startswith("datetime64") and getattr(r.dtype, "tz", None) is not None:
            out[c] = pd.to_datetime(s, format="ISO8601", utc=True).astype(r.dtype)
        elif r.dtype == object and len(sample) and isinstance(sample.iloc[0], dt.date):
            d = pd.to_datetime(s, errors="coerce")
            dates = []
            for x in d:
                if pd.notna(x):
                    dates.append(x.date())
                else:
                    dates.append(None)
            out[c] = pd.Series(dates, index=s.index, dtype=object)
        elif r.dtype == object:
            texts = []
            for x in s:
                if pd.isna(x):
                    texts.append(None)
                else:
                    texts.append(str(x))
            out[c] = pd.Series(texts, index=s.index, dtype=object)
        else:
            out[c] = s.astype(r.dtype)
    return pd.DataFrame(out, index=df.index)


def ordered_like(df: pd.DataFrame, ref: pd.DataFrame, key: list) -> pd.DataFrame:
    """Rows of df in the row order of ref; keys absent from ref appended, sorted by key."""
    kd = pd.MultiIndex.from_frame(df[key])
    kr = pd.MultiIndex.from_frame(ref[key])
    pos = pd.Series(np.arange(len(df)), index=kd)
    old = pos.reindex(kr).dropna().astype(int).values
    new = df.iloc[np.setdiff1d(np.arange(len(df)), old)].sort_values(key)
    return pd.concat([df.iloc[old], new], ignore_index=True)


def frames_equal(a: pd.DataFrame, b: pd.DataFrame) -> list:
    """Columns whose values differ (NaN == NaN)."""
    bad = []
    for c in a.columns:
        x, y = a[c].reset_index(drop=True), b[c].reset_index(drop=True)
        if not (x.equals(y) or ((x == y) | (x.isna() & y.isna())).all()):
            bad.append(c)
    return bad


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def main():
    os.makedirs(NEW, exist_ok=True)
    man = json.load(open(os.path.join(OLD, "SNAPSHOT_MANIFEST.json")))
    for fn in os.listdir(OLD):
        if fn.endswith(".parquet") and fn[:-8] not in TABLES:
            dst = os.path.join(NEW, fn)
            if not os.path.exists(dst):
                try:
                    os.link(os.path.join(OLD, fn), dst)
                except OSError:
                    shutil.copy2(os.path.join(OLD, fn), dst)

    report = {}
    for table, (stem, key) in TABLES.items():
        ref = pd.read_parquet(os.path.join(OLD, f"{table}.parquet"))
        # 1. the converter must rebuild the old snapshot table from the V2.2 file
        v22 = pd.read_parquet(os.path.join(NEWS, "data_v2_2", f"{stem}_v2_2.parquet"))
        rebuilt = ordered_like(to_snapshot_format(v22, ref), ref, key)
        assert len(rebuilt) == len(ref), f"{table}: V2.2 rows {len(rebuilt)} != snapshot {len(ref)}"
        bad = frames_equal(rebuilt, ref)
        assert not bad, f"{table}: converter does not reproduce snapshot columns {bad}"
        assert [str(t) for t in rebuilt.dtypes] == [str(t) for t in ref.dtypes], f"{table}: dtypes differ"
        # 2. V2.3 in snapshot format
        v23 = pd.read_parquet(os.path.join(NEWS, "data_v2_3", f"{stem}_v2_3.parquet"))
        out = ordered_like(to_snapshot_format(v23, ref), ref, key)
        common = out.iloc[: len(ref)]
        assert (pd.MultiIndex.from_frame(common[key]) == pd.MultiIndex.from_frame(ref[key])).all()
        changed = frames_equal(common, ref)
        path = os.path.join(NEW, f"{table}.parquet")
        out.to_parquet(path, index=False)
        man["tables"][table] = {"rows": len(out), "cols": len(out.columns), "sha256": sha256(path)}
        report[table] = {"rows_old": len(ref), "rows_new": len(out), "rows_added": len(out) - len(ref),
                         "columns_changed": {c: int((~((common[c].reset_index(drop=True) == ref[c].reset_index(drop=True))
                                                      | (common[c].isna().values & ref[c].isna().values))).sum())
                                             for c in changed}}
        print(table, json.dumps(report[table], ensure_ascii=False))

    man["derived_from"] = {"snapshot": "snapshot_20261017",
                           "news": "News/v2/data_v2_3 (README_V2_3.md); other tables = hard links to snapshot_20261017",
                           "built_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                           "news_changes": report}
    json.dump(man, open(os.path.join(NEW, "SNAPSHOT_MANIFEST.json"), "w"), indent=1, ensure_ascii=False)
    print("wrote", NEW)


if __name__ == "__main__":
    main()
