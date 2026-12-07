"""b2: dựng đặc trưng head 1 (MHQc_live, 65 cột) cho phiên mới từ DB fin_cap trên minipc, dùng scaler đóng băng.

Chạy trên minipc (cần `docker exec postgres`), python = ~/FPT_Capstone/.venv/bin/python:
  python build_live_features.py --start 2026-10-21 --end 2026-10-26 --out live_feats.parquet
  python build_live_features.py --check            # so với token train 01/08–16/09/2026, báo từng cột

Luật (giống lúc train, token_features_v3_oblag1):
- giá trị = clip((x − center)/scale, ±5), slog = sign·log1p|x| trước; binary giữ nguyên; thiếu = NaN (mask 0).
- 8 cột sổ lệnh / khối ngoại lấy giá trị đã scale của phiên trước cùng mã (lag_ob_v4.py).
- Bỏ `tab_*`, `macro.mt_*` (không có nguồn sau 23/09; eval_mhqc/RESULTS.md, MHQc_live).

Biến môi trường (mặc định = bố cục máy của nhóm):
- FINSTAR_TOKEN_SPEC: scaler đóng băng, mặc định bản trong repo (giống token_features_v3_oblag1/token_spec.json).
- FINSTAR_TOKENS_DIR, FINSTAR_PARQUET: token train và bảng train, chỉ `--check` cần.
- FINSTAR_PG_CONTAINER, PG_USER, PG_DATABASE: container PostgreSQL và DB để đọc dữ liệu phiên mới.
"""
import argparse
import io
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

H = Path.home() / "FPT_Capstone"  # production layout on the data server; override with the variables below
REPO = Path(__file__).resolve().parents[2]
TOKDIR = Path(os.environ.get("FINSTAR_TOKENS_DIR", H / "New_method_training/Seperate_task/data/token_features_v3_oblag1"))
TABLE = Path(os.environ.get("FINSTAR_PARQUET", H / "New_method_training/ready_to_train_v4_4.parquet"))
SPEC_PATH = Path(os.environ.get("FINSTAR_TOKEN_SPEC", REPO / "data_pipeline/package_v4/token_features_v3/token_spec.json"))
SPEC = json.load(open(SPEC_PATH, encoding="utf-8"))
PG = (os.environ.get("FINSTAR_PG_CONTAINER", "postgres"), os.environ.get("PG_USER", "cloud"), os.environ.get("PG_DATABASE", "fin_cap"))
G = SPEC["groups"]
LAG = {"tech": ["obi5", "szr5", "fnet5", "fown", "fown_chg20", "m_foreign"], "trade": ["foreign_net_share", "foreign_gross_share"]}
TET = pd.to_datetime(["2019-02-05", "2020-01-25", "2021-02-12", "2022-02-01", "2023-01-22", "2024-02-10", "2025-01-29",
                      "2026-02-17", "2027-02-06"])
NO_ROW_NAN = ("media_useful_news_ratio", "media_source_hhi", "media_max_minutes_since_first_article")
POLICY_FROZEN = ("policy_last_change_pp", "policy_recent_change")  # không có trong macro_daily; lấy phiên train cuối


def q(sql):
    out = subprocess.run(["docker", "exec", PG[0], "psql", "-U", PG[1], "-d", PG[2], "-c",
                          f"COPY ({sql}) TO STDOUT CSV HEADER"], capture_output=True, text=True, check=True).stdout
    return pd.read_csv(io.StringIO(out))


def scale(x, s):
    x = np.asarray(x, float)
    if s["kind"] in ("binary", "prescaled"):
        return x
    if s.get("transform") == "slog":
        x_sign = np.sign(x)
        x_log = np.log1p(np.abs(x))
        x = x_sign * x_log
    return np.clip((x - s["center"]) / s["scale"], -SPEC["clip"], SPEC["clip"])


def features(start, end):
    """-> DataFrame (ticker, date, <group>.<col> …) cho mọi phiên trong [start, end]; NaN = thiếu."""
    start_day = pd.Timestamp(start)
    lo_day = start_day - pd.Timedelta(days=20)
    lo = lo_day.date()  # đủ phiên trước cho lag và cửa sổ tin 5 phiên
    o = q(f"select * from finstar.ohlcv_daily where date between '{lo}' and '{end}'").rename(columns={"stock_id": "ticker"})
    f = q(f"select * from finstar.features_daily where date between '{lo}' and '{end}'").rename(columns={"stock_id": "ticker"})
    m = q(f"select * from finstar.macro_daily where date between '{lo}' and '{end}'")
    for d in (o, f, m):
        d["date"] = pd.to_datetime(d["date"])
    X = o[["ticker", "date"]].merge(f, on=["ticker", "date"], how="left")
    out = X[["ticker", "date"]].copy()
    for c in G["tech"]["columns"]:
        out[f"tech.{c}"] = scale(X[c], G["tech"]["scalers"][c])
    r = o.ref_price
    tr = pd.DataFrame({"close_vs_ref": o.close / r - 1, "range_vs_ref": (o.high - o.low) / r, "body_vs_ref": (o.close - o.open) / r,
                       "log_matched_value": np.log(o.matched_value.where(o.matched_value > 0)),
                       "foreign_net_share": (o.foreign_buy_val - o.foreign_sell_val) / o.matched_value,
                       "foreign_gross_share": (o.foreign_buy_val + o.foreign_sell_val) / o.matched_value})
    for c in G["trade"]["columns"]:
        out[f"trade.{c}"] = scale(tr[c].replace([np.inf, -np.inf], np.nan), G["trade"]["scalers"][c])
    out = out.sort_values(["ticker", "date"]).reset_index(drop=True)
    for g, cols in LAG.items():
        for c in cols:
            col = f"{g}.{c}"
            out[col] = out.groupby("ticker")[col].shift(1)
    m = m.rename(columns={"policy_rate_refi": "policy_refi_rate"})
    mac = m[["date"]].copy()
    for c in G["macro"]["columns"]:
        if c.startswith("mt_") or c in POLICY_FROZEN:
            continue
        mac[f"macro.{c}"] = scale(m[c], G["macro"]["scalers"][c])
    out = out.merge(mac, on="date", how="left")
    out = out.merge(media(out, lo, end), on=["ticker", "date"], how="left")
    out = out.merge(cal(out["date"].drop_duplicates()), on="date", how="left")
    return out[(out.date >= pd.Timestamp(start)) & (out.date <= pd.Timestamp(end))].reset_index(drop=True)


def media(keys, lo, end):
    sql = ("select * from news.{t} where decision_regime = 'intraday_atc' and trade_date between '%s' and '%s'" % (lo, end))
    ma = pd.concat([q(sql.format(t="news_media_attention_v2_4")).assign(src=0), q(sql.format(t="news_media_attention_live")).assign(src=1)])
    ma["date"] = pd.to_datetime(ma.trade_date)
    ma = ma.sort_values("src").drop_duplicates(["ticker", "date"])  # v2_4 trước, live chỉ bù ngày v2_4 chưa có
    k = keys[["ticker", "date"]].merge(ma, on=["ticker", "date"], how="left")
    has = k["trade_date"].notna()
    res = keys[["ticker", "date"]].copy()
    for c in G["media"]["columns"]:
        if c == "media_has_row":
            x = has.astype(float)
        elif c == "news_n_articles_5s":
            continue
        else:
            src = c if c == "media_source_hhi" else c.replace("media_", "", 1)
            x = k[src].astype(float)
            x = x.where(has, np.nan if c in NO_ROW_NAN else 0.0)
            if c in NO_ROW_NAN:  # train: không có bài nào (total = 0) thì tỷ lệ / hhi / số phút là thiếu
                x = x.where(k["company_news_volume_total"].fillna(0) > 0)
        res[f"media.{c}"] = scale(x, G["media"]["scalers"][c])
    res["media.news_n_articles_5s"] = scale(n_articles_5s(keys, lo, end), G["media"]["scalers"]["news_n_articles_5s"])
    return res


def n_articles_5s(keys, lo, end):
    """Số bài (news_articles_input) có effective_trade_date trong 5 phiên gần nhất tới t (v6_news.build_news_by_sample)."""
    # input dừng 25/09, live từ 21/10 11:33: 26/09–21/10 không có bài -> đếm thiếu cho phiên 22–23/10 (README)
    a = q(f"select article_id, ticker, effective_trade_date from news.news_articles_input where effective_trade_date between '{lo}' and '{end}' "
          f"union select article_id, ticker, effective_trade_date from news.news_articles_live where effective_trade_date between '{lo}' and '{end}'")
    a["date"] = pd.to_datetime(a.effective_trade_date)
    cnt = a.groupby(["ticker", "date"]).size().rename("n")
    cal_dates = np.sort(keys["date"].unique())
    k = keys[["ticker", "date"]].copy()
    pos = np.searchsorted(cal_dates, k["date"].to_numpy())
    n = np.zeros(len(k))
    for back in range(5):
        p = pos - back
        ok = p >= 0
        d = np.where(ok, cal_dates[np.clip(p, 0, None)], np.datetime64("NaT"))
        n += np.where(ok, cnt.reindex(pd.MultiIndex.from_arrays([k["ticker"], d])).fillna(0).to_numpy(), 0)
    return n


def cal(dates):
    d = pd.to_datetime(dates)
    quarter_start = d.dt.to_period("Q").dt.start_time
    qe = quarter_start - pd.Timedelta(days=1)
    ds = (d - qe).dt.days
    nxt = np.searchsorted(TET.values, d.values)  # Tết gần nhất; cách đều thì lấy Tết sau (khớp train, vd 13/08/2026)
    tet = np.where((TET.values[nxt] - d.values) <= (d.values - TET.values[nxt - 1]), TET.values[nxt], TET.values[nxt - 1])
    reporting_window = (ds <= 45).astype(float)
    days_to_tet = (d.values - tet) / np.timedelta64(1, "D")
    days_from_tet = np.clip(days_to_tet / 60, -1, 1)
    return pd.DataFrame({"date": d, "cal.days_since_quarter_end": ds / 91,  # train không cắt trên: 30/09, 31/12 = 92/91
                         "cal.reporting_window": reporting_window,
                         "cal.days_from_tet": days_from_tet})


def train_tokens(lo, hi):
    """Token train (đã ob_lag1) cho [lo, hi], dạng giống features(): NaN khi mask 0."""
    for need in (TOKDIR / "token_features.parquet", TABLE):
        if not need.exists():
            raise SystemExit(f"missing {need}: set FINSTAR_TOKENS_DIR (token_features_v3_oblag1) and FINSTAR_PARQUET")
    tok = pd.read_parquet(TOKDIR / "token_features.parquet")
    t = pd.read_parquet(TABLE, columns=["sample_id", "ticker", "date"])
    tok = tok.merge(t, on="sample_id")
    tok["date"] = pd.to_datetime(tok["date"])
    tok = tok[(tok.date >= lo) & (tok.date <= hi)].reset_index(drop=True)
    res = tok[["ticker", "date", "sector_id"]].copy()
    for g in ("tech", "trade", "media", "macro", "cal"):
        V, M = np.stack(tok[g]), np.stack(tok[f"{g}_mask"])
        for j, c in enumerate(G[g]["columns"]):
            res[f"{g}.{c}"] = np.where(M[:, j] > 0, V[:, j], np.nan)
    return res


def check(lo="2026-08-01", hi="2026-09-16"):
    ref = train_tokens(pd.Timestamp(lo), pd.Timestamp(hi))
    new = features(lo, hi)
    m = ref.merge(new, on=["ticker", "date"], suffixes=("_ref", ""))
    print(f"dòng train {len(ref)}, dựng {len(new)}, khớp khoá {len(m)}")
    rows = []
    for c in [c for c in new.columns if c not in ("ticker", "date") and f"{c}_ref" in m]:
        a, b = m[c].to_numpy(float), m[f"{c}_ref"].to_numpy(float)
        a_ok = np.isfinite(a)
        b_ok = np.isfinite(b)
        both = a_ok & b_ok
        rows.append({"col": c, "maxdiff": float(np.abs(a[both] - b[both]).max()) if both.any() else np.nan,
                     "share_diff>1e-4": float((np.abs(a[both] - b[both]) > 1e-4).mean()) if both.any() else np.nan,
                     "nan_mismatch": int((np.isfinite(a) != np.isfinite(b)).sum())})
    r = pd.DataFrame(rows)
    pd.set_option("display.width", 200)
    print(r.to_string(index=False))
    bad = r[(r.maxdiff > 1e-4) | (r.nan_mismatch > 0)]
    print(f"\n{len(r)} cột so; lệch: {len(bad)} -> {bad.col.tolist()}")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.check:
        check()
    else:
        features(a.start, a.end).to_parquet(a.out, index=False)
