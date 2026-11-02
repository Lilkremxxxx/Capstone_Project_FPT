"""Xuất dữ liệu FinSTAR thành các bảng gọn để nhập database.

python export_db.py  ->  db_export/{*.csv, finstar.sqlite, schema_postgres.sql, load_postgres.sql, MANIFEST.json, README.md}

Nguồn: ohlcv/out/*.parquet và macro/out_macro/*.parquet (đã qua pipeline). Không gọi mạng, không sửa nguồn.
Không xuất: windows_X.npy / macro_X.npy (tensor), evidence_cards (2,86 triệu fact), scaler.
"""
import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
OH, MA = os.path.join(ROOT, "ohlcv", "out"), os.path.join(ROOT, "macro", "out_macro")
# Đích xuất: FINSTAR_EXPORT_DIR (minipc: .../Data_Folder/Data_OHLC) hoặc db_export/ trong dự án.
OUT = os.environ.get("FINSTAR_EXPORT_DIR") or os.path.join(ROOT, "db_export")
STAGE = OUT.rstrip("/\\") + ".tmp"  # ghi vào đây trước, xong mới hoán đổi nguyên tử (xem cuối file)
if os.path.exists(STAGE):
    import shutil
    shutil.rmtree(STAGE)
os.makedirs(STAGE, exist_ok=True)
VN_TZ = timezone(timedelta(hours=7))
# danh sách mã lấy từ config của OHLCV, không gắn cứng số lượng; rỗng = không kiểm tra theo danh sách
TICKERS = yaml.safe_load(open(os.path.join(ROOT, "ohlcv", "config.yaml"), encoding="utf-8"))["fetch"]["tickers"]

OHLCV_COLS = [
    "stock_id", "date", "open", "high", "low", "close", "volume", "matched_value", "avg_price", "ref_price",
    "ceiling_price", "floor_price", "return", "log_return", "adj_close_pit", "deal_volume", "deal_value",
    "foreign_buy_vol", "foreign_sell_vol", "foreign_buy_val", "foreign_sell_val", "foreign_owned_pct",
    "foreign_current_room", "foreign_total_room", "shares_outstanding", "market_cap", "adv20",
    "buy_order_count", "buy_order_vol", "sell_order_count", "sell_order_vol", "band_pct", "ret_method",
    "src_ohlcv", "src_band", "src_foreign", "flag_no_trade", "flag_row_inserted", "flag_px_disagree",
    "flag_ref_fixed", "flag_band_computed", "flag_foreign_disagree", "foreign_zero_confirmed",
    "flag_order_bad", "m_foreign"]
INT_COLS = {"flag_no_trade", "flag_row_inserted", "flag_px_disagree", "flag_ref_fixed", "flag_band_computed",
            "flag_foreign_disagree", "foreign_zero_confirmed", "flag_order_bad", "m_foreign", "m_orderbook",
            "y_5d", "y_5d_rel", "is_flat", "sample_id", "n_sessions", "n_traded", "n_no_trade", "year", "verified",
            "m_fx", "m_usd", "m_brent", "m_petrol", "m_spx", "m_vni", "is_partial_year", "hit_up5", "hit_dn5"}
SMALL_INT_COLS = {"foreign_zero_confirmed", "y_5d", "y_5d_rel", "is_flat", "hit_up5", "hit_dn5", "verified",
                  "is_partial_year", "year"}
PK = {"dim_stock": ["stock_id"], "ohlcv_daily": ["stock_id", "date"], "features_daily": ["stock_id", "date"],
      "features_explain": ["stock_id", "date"], "labels": ["stock_id", "date"],  # sample_id đổi khi thêm ngày, không làm khóa
      "annual_summary": ["stock_id", "year"],
      "macro_daily": ["date"], "macro_events": ["event_date", "type", "name"],
      "macro_series": ["series", "obs_date"]}
T = {}


def rd(base, name):
    return pd.read_parquet(os.path.join(base, name))


def dates(df, cols):
    for c in cols:
        if c in df:
            df[c] = pd.to_datetime(df[c]).dt.tz_localize(None).dt.strftime("%Y-%m-%d").where(df[c].notna())
    return df


# ---- ohlcv_daily
c = rd(OH, "ohlcv_clean.parquet")
v = rd(OH, "valuation_inputs.parquet")[["stock_id", "date", "adv20"]]
c = c.merge(v, on=["stock_id", "date"], how="left", validate="1:1")
T["ohlcv_daily"] = dates(c[OHLCV_COLS].copy(), ["date"]).sort_values(["stock_id", "date"])

# ---- dim_stock
g = c.groupby("stock_id")
dim = pd.DataFrame({
    "stock_id": list(g.groups),
    "exchange_current": g["exchange_current"].last().values,
    "first_date": g["date"].min().dt.strftime("%Y-%m-%d").values,
    "last_date": g["date"].max().dt.strftime("%Y-%m-%d").values,
    "n_rows": g.size().values,
    "n_traded": g["flag_no_trade"].apply(lambda s: int((s == 0).sum())).values})
T["dim_stock"] = dim

# ---- features
T["features_daily"] = dates(rd(OH, "features_raw.parquet"), ["date"]).sort_values(["stock_id", "date"])
T["features_explain"] = dates(rd(OH, "features_explain.parquet"), ["date"]).sort_values(["stock_id", "date"])
T["labels"] = dates(rd(OH, "samples_index.parquet"), ["date", "label_end_date"]).drop(columns=["row", "xrow"])  # chỉ mục nội bộ
T["annual_summary"] = dates(rd(OH, "annual_summary.parquet"), ["first_date", "last_date"])

# ---- macro
mf = rd(MA, "macro_features_raw.parquet")
me = rd(MA, "macro_explain.parquet")
mt = rd(MA, "macro_context_text.parquet")
md = mf.merge(me, on="date", how="left", validate="1:1", suffixes=("", "_lvl")).merge(
    mt, on="date", how="left", validate="1:1")
T["macro_daily"] = dates(md, ["date", "policy_last_change_date"])
T["macro_events"] = dates(rd(MA, "macro_events.parquet"), ["event_date", "effective_session"])
ms = rd(MA, "macro_series_clean.parquet")
for col in ("fetched_at", "published_at"):
    ms[col] = pd.to_datetime(ms[col], utc=True).dt.strftime("%Y-%m-%dT%H:%M:%SZ").where(ms[col].notna())
T["macro_series"] = dates(ms, ["obs_date", "avail_date"])

# ---- kiểu dữ liệu
for name, df in T.items():
    for col in df.columns:
        if col in INT_COLS and df[col].dtype != object:
            df[col] = df[col].astype("Int64") if df[col].isna().any() else df[col].astype("int64")
        elif df[col].dtype == "float32":
            df[col] = df[col].astype("float64").round(7)
        elif df[col].dtype == "float64":
            df[col] = df[col].round(10)
    T[name] = df.reset_index(drop=True)

# ---- kiểm tra
checks, errors = [], []


def chk(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    if not ok:
        errors.append(name)


for t, pk in PK.items():
    d = T[t].duplicated(pk).sum()
    chk(f"PK duy nhất {t}{pk}", d == 0, f"{int(d)} trùng")
    chk(f"PK không NULL {t}", not T[t][pk].isna().any().any())
o = T["ohlcv_daily"]
per_stock = o.groupby("stock_id").size()
chk("ohlcv_daily: mọi mã có cùng số phiên và đủ mã trong config",
    per_stock.nunique() == 1 and (not TICKERS or set(per_stock.index) == set(TICKERS)),
    f"{len(o)} dòng, {len(per_stock)} mã, mỗi mã {per_stock.min()}–{per_stock.max()} phiên")
tr = o[o.flag_no_trade == 0]
chk("OHLC hợp lệ (low<=open,close<=high, low>0)",
    not ((tr.low > tr.open) | (tr.open > tr.high) | (tr.low > tr.close) | (tr.close > tr.high) | (tr.low <= 0)).any())
chk("close trong trần/sàn", not ((tr.close > tr.ceiling_price) | (tr.close < tr.floor_price)).any())
nt = o[o.flag_no_trade == 1]
chk("phiên no_trade: giá/volume là NULL (không điền bù)", nt[["open", "close", "volume"]].isna().all().all(),
    f"{len(nt)} dòng")
chk("volume > 0 ở phiên có giao dịch", (tr.volume > 0).all())
chk("foreign_owned_pct trong [0,1]", ((tr.foreign_owned_pct.dropna() >= 0) & (tr.foreign_owned_pct.dropna() <= 1)).all())
keys = set(zip(o.stock_id, o.date))
for t in ("features_daily", "features_explain"):
    chk(f"FK {t} -> ohlcv_daily", set(zip(T[t].stock_id, T[t].date)) == keys)
lab = T["labels"]
chk("FK labels -> ohlcv_daily", set(zip(lab.stock_id, lab.date)) <= keys, f"{len(lab)} mẫu")
chk("labels: label_end_date > date", (lab.label_end_date > lab.date).all())
chk("labels: split hợp lệ", set(lab.split.unique()) <= {"train", "val", "test", "none"}, str(lab.split.value_counts().to_dict()))
chk("annual_summary FK -> dim_stock", set(T["annual_summary"].stock_id) <= set(dim.stock_id))
chk("macro_daily phủ mọi phiên ohlcv", set(o.date) <= set(T["macro_daily"].date),
    f"{T['macro_daily'].date.nunique()} ngày")
chk("macro_events effective_session thuộc lịch phiên",
    T["macro_events"].effective_session.dropna().isin(set(o.date)).all())
TODAY = datetime.now(VN_TZ).strftime("%Y-%m-%d")
chk(f"không có ngày tương lai (> {TODAY})", all((T[t][c_].dropna() <= TODAY).all() for t, c_ in
    [("ohlcv_daily", "date"), ("macro_daily", "date"), ("labels", "date")]))
chk("chuỗi macro: avail_date >= obs_date", (T["macro_series"].avail_date >= T["macro_series"].obs_date).all())
if errors:
    print("KIỂM TRA THẤT BẠI:", errors)
    sys.exit(1)

# ---- ghi CSV (utf-8, dấu phẩy, NULL = ô trống) + SQLite
db_path = os.path.join(STAGE, "finstar.sqlite")
if os.path.exists(db_path):
    os.remove(db_path)
con = sqlite3.connect(db_path)
sha = {}
for name, df in T.items():
    p = os.path.join(STAGE, f"{name}.csv")
    df.to_csv(p, index=False, encoding="utf-8", lineterminator="\n", float_format="%.10g")
    df.to_sql(name, con, index=False)
    sha[name] = {"rows": int(len(df)), "cols": int(df.shape[1]),
                 "csv_sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
                 "csv_bytes": os.path.getsize(p)}
for t, pk in PK.items():
    con.execute(f"CREATE UNIQUE INDEX ux_{t} ON {t}({','.join(pk)})")
con.execute("CREATE INDEX ix_labels_key ON labels(stock_id, date)")
con.execute("CREATE INDEX ix_labels_split ON labels(split)")
con.commit()
chk_n = con.execute("select count(*) from ohlcv_daily").fetchone()[0]
con.close()


# ---- DDL PostgreSQL
def pgtype(col, s):
    if col in ("date", "first_date", "last_date", "label_end_date", "event_date", "effective_session", "obs_date",
               "avail_date", "policy_last_change_date"):
        return "DATE"
    if col in ("fetched_at", "published_at"):
        return "TIMESTAMPTZ"
    if col in INT_COLS or pd.api.types.is_integer_dtype(s):
        # kiểu cố định theo tên cột (không phụ thuộc giá trị hiện tại) để schema không đổi giữa các lần xuất
        small = col.startswith(("flag_", "m_")) or col in SMALL_INT_COLS
        return "SMALLINT" if small else "BIGINT"
    if pd.api.types.is_float_dtype(s):
        return "DOUBLE PRECISION"
    return "TEXT"


ddl, load = [], []
for name, df in T.items():
    cols = ",\n  ".join(f'"{c_}" {pgtype(c_, df[c_])}' for c_ in df.columns)
    pk = ", ".join(f'"{k}"' for k in PK[name])
    ddl.append(f"CREATE TABLE {name} (\n  {cols},\n  PRIMARY KEY ({pk})\n);")
    load.append(f"\\copy {name} FROM '{name}.csv' WITH (FORMAT csv, HEADER true, NULL '')")
ddl.append("CREATE INDEX ix_labels_key ON labels(stock_id, date);\nCREATE INDEX ix_labels_split ON labels(split);")
ddl.append("ALTER TABLE ohlcv_daily ADD FOREIGN KEY (stock_id) REFERENCES dim_stock(stock_id);")
ddl.append("ALTER TABLE labels ADD FOREIGN KEY (stock_id, date) REFERENCES ohlcv_daily(stock_id, date);")
open(os.path.join(STAGE, "schema_postgres.sql"), "w", encoding="utf-8", newline="\n").write("\n\n".join(ddl) + "\n")
open(os.path.join(STAGE, "load_postgres.sql"), "w", encoding="utf-8", newline="\n").write(
    "-- chạy trong thư mục chứa các file CSV: psql -d <db> -f schema_postgres.sql -f load_postgres.sql\n"
    + "\n".join(load) + "\n")
json.dump({"tables": sha, "checks": checks, "source_manifest": {
    "ohlcv_out_manifest_sha256": hashlib.sha256(open(os.path.join(OH, "manifest.json"), "rb").read()).hexdigest()}},
    open(os.path.join(STAGE, "MANIFEST.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# ---- README tự sinh (từ số liệu thật, không ghi tay)
readme = [f"# FinSTAR — bộ dữ liệu xuất", "",
          f"Xuất lúc {datetime.now(VN_TZ):%Y-%m-%d %H:%M} (giờ VN). Phiên OHLCV cuối: {T['ohlcv_daily'].date.max()}.",
          "Chi tiết kiểm tra và checksum: MANIFEST.json. Nạp Postgres: schema_postgres.sql rồi load_postgres.sql.", "",
          "| Bảng | Dòng | Cột |", "|---|---:|---:|"]
readme += [f"| {n} | {s['rows']:,} | {s['cols']} |" for n, s in sha.items()]
open(os.path.join(STAGE, "README.md"), "w", encoding="utf-8", newline="\n").write("\n".join(readme) + "\n")

# ---- hoán đổi nguyên tử: STAGE -> OUT, bản cũ giữ ở OUT.prev (một bản lùi)
import shutil
PREV = OUT.rstrip("/\\") + ".prev"
if os.path.exists(PREV):
    shutil.rmtree(PREV)
if os.path.exists(OUT):
    os.rename(OUT, PREV)
os.rename(STAGE, OUT)
print(f"OK: {len(T)} bảng, {len(checks)} kiểm tra đạt, sqlite ohlcv_daily={chk_n} dòng -> {OUT}")
for n, s in sha.items():
    print(f"  {n:18s} {s['rows']:>7,} dòng x {s['cols']:>2} cột  {s['csv_bytes']/1e6:7.2f} MB")
