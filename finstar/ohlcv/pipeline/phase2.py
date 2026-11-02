"""Giai đoạn 2: tầng cầu nối + evidence cards.

valuation_inputs.parquet  (stock_id, date, close, shares_outstanding, market_cap, adv<N>)
annual_summary.parquet    theo (stock_id, year)
evidence_cards.jsonl[.gz] mỗi mẫu 1 dòng {sample_id, stock_id, date, facts}; fact.source = "<bảng>.<cột>",
                          giá trị lấy tại (stock_id, date) của thẻ -> truy ngược được về file gốc trong out/
"""
import gzip
import io
import json
import os

import numpy as np
import pandas as pd

from . import io as pio
from .features import EXPLAIN_FEATURES, MODEL_FEATURES, doc

OHLCV_FACTS = {  # cột -> (đơn vị, mô tả)
    "close": ("VND", "Giá đóng cửa"),
    "ref_price": ("VND", "Giá tham chiếu"),
    "volume": ("cổ phiếu", "Khối lượng khớp lệnh"),
    "matched_value": ("VND", "Giá trị khớp lệnh"),
    "foreign_owned_pct": ("tỷ lệ (0–1)", "Tỷ lệ sở hữu nước ngoài"),
}


def valuation_inputs(c, cfg):
    n = cfg["phase2"]["adv_window"]
    v = c[["stock_id", "date", "close", "shares_outstanding", "market_cap"]].copy()
    v[f"adv{n}"] = c.groupby("stock_id", sort=False)["matched_value"].transform(
        lambda x: x.rolling(n, min_periods=n).mean())
    return v


def annual_summary(c, cfg):
    days = cfg["phase2"]["trading_days_per_year"]
    d = c.assign(year=c["date"].dt.year)
    rows = []
    for (sym, y), g in d.groupby(["stock_id", "year"], sort=True):
        t = g[g["flag_no_trade"] == 0]
        A = t["adj_close_pit"]
        fown = t["foreign_owned_pct"].dropna()
        rows.append({
            "stock_id": sym, "year": int(y),
            "first_date": g["date"].min(), "last_date": g["date"].max(),
            "n_sessions": int(len(g)), "n_traded": int(len(t)), "n_no_trade": int(g["flag_no_trade"].sum()),
            "annual_return": float(np.expm1(t["r"].sum(min_count=1))) if t["r"].notna().any() else np.nan,
            "volatility_ann": float(t["r"].std() * np.sqrt(days)) if t["r"].notna().sum() > 1 else np.nan,
            "max_drawdown": float((A / A.cummax() - 1).min()) if len(A) else np.nan,
            "avg_matched_value": float(t["matched_value"].mean()) if len(t) else np.nan,
            "fown_change": float(fown.iloc[-1] - fown.iloc[0]) if len(fown) else np.nan,
        })
    out = pd.DataFrame(rows)
    out["is_partial_year"] = out["year"] == c["date"].max().year  # năm hiện tại chưa kết thúc
    return out


def _fmt(v, dec):
    return f"{v:,.{dec}f}" if abs(v) < 1e6 else f"{v:,.0f}"


def evidence_cards(c, feat, expl, samples, cfg, path):
    """Ghi JSONL. Trả về số dòng và số fact."""
    ev = cfg["phase2"]["evidence"]
    dec = ev["decimals_text"]
    f_cols = MODEL_FEATURES if ev["from_features"] == "all" else ev["from_features"]
    e_cols = EXPLAIN_FEATURES if ev["from_explain"] == "all" else ev["from_explain"]
    o_cols = ev["from_ohlcv"]
    rows = samples["row"].to_numpy()
    blocks = [("features_raw", feat, f_cols), ("features_explain", expl, e_cols), ("ohlcv_clean", c, o_cols)]
    arrays = [(tbl, col, df[col].to_numpy()[rows]) for tbl, df, cols in blocks for col in cols]
    meta = {}
    for tbl, col, _ in arrays:
        if tbl == "ohlcv_clean":
            unit, label = OHLCV_FACTS[col]
        else:
            _, _, unit, label, _ = doc(col, cfg)
            label = label.split(";")[0]
        meta[col] = (unit, label)
    sid = samples["sample_id"].to_numpy()
    stock = samples["stock_id"].to_numpy()
    dates = samples["date"].dt.strftime("%Y-%m-%d").to_numpy()
    n_facts = 0
    # mtime=0 để file nén có cùng sha256 giữa các lần chạy
    raw = gzip.GzipFile(path, mode="wb", mtime=0, compresslevel=ev["gzip_level"]) if ev["gzip"] else open(path, "wb")
    with io.TextIOWrapper(raw, encoding="utf-8", newline="\n") as fh:
        for i in range(len(samples)):
            facts = []
            for tbl, col, arr in arrays:
                v = arr[i]
                if v is None or not np.isfinite(v):
                    continue
                v = float(v)
                unit, label = meta[col]
                facts.append({"id": f"{sid[i]}:{col}", "field": col, "value": v, "unit": unit, "as_of": dates[i],
                              "source": f"{tbl}.{col}", "text_vi": f"{label}: {_fmt(v, dec)} ({unit})"})
            n_facts += len(facts)
            fh.write(json.dumps({"sample_id": int(sid[i]), "stock_id": stock[i], "date": dates[i], "facts": facts},
                                ensure_ascii=False) + "\n")
    return len(samples), n_facts


def build(R, cfg, out_dir):
    c = R["clean"]
    pio.write_parquet(valuation_inputs(c, cfg), os.path.join(out_dir, "valuation_inputs.parquet"))
    pio.write_parquet(annual_summary(c, cfg), os.path.join(out_dir, "annual_summary.parquet"))
    return evidence_cards(c, R["feat"], R["explain"], R["samples"], cfg,
                          os.path.join(out_dir, evidence_name(cfg)))


def evidence_name(cfg):
    return "evidence_cards.jsonl.gz" if cfg["phase2"]["evidence"]["gzip"] else "evidence_cards.jsonl"
