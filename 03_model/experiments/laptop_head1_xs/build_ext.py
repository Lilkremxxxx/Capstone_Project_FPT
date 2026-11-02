"""Dựng token tech/trade (ob_lag1) + nhãn v4 cho mã HOSE ngoài 48 mã (NHAT_KY_LAPTOP.md §15), chỉ để train head 1.

Đầu vào: Seperate_task/data/ext_hose/raw/<SYM>.json (fetch_ext_hose.py). Quy trình (rút gọn reconcile của nhóm, chỉ Vietcap):
  lưới phiên = lịch của 48 mã; phiên thiếu / khối lượng 0 = no_trade; return = close/ref − 1 (no_trade 0);
  khối ngoại 0 có khớp lệnh coi là thật (foreign_zero_confirmed = 1); market_cap = close × shares;
  r_mkt = TB đều log(1 + return) của 48 mã (chuỗi lấy từ bảng v4_4) -> clean.clean -> features.compute của nhóm;
  trade như Training_model/scripts/build_token_features.py; chuẩn hoá bằng token_spec.json hiện có; lùi sổ lệnh/ngoại 1 phiên.
Nhãn: fwd từ adj_close_pit; trung vị cùng ngày lấy từ 48 mã; k = 0,270749 (labels_v4.manifest).

python build_ext.py [raw_dir] [out]  ->  Seperate_task/data/ext_hose/ext_tokens.parquet
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
sys.path.insert(0, str(HERE / "ext/finstar_ohlcv_copy"))
from datafetch.vietcap import COLS  # noqa: E402
from pipeline import clean as CL  # noqa: E402
from pipeline import features as FE  # noqa: E402

TABLE = TASK.parent / "ready_to_train_v4_4.parquet"
SPEC = TASK / "data/token_features_v3/token_spec.json"
CFG = yaml.safe_load(open(HERE / "ext/finstar_ohlcv_copy/config.yaml", encoding="utf-8"))
K, H, CLIP = 0.270749, 5, 5.0
LAG = {"tech": ["obi5", "szr5", "fnet5", "fown", "fown_chg20", "m_foreign"], "trade": ["foreign_net_share", "foreign_gross_share"]}
HOSE_BAND = (0.065, 0.075)


def base48():
    """Lịch phiên, trung vị fwd, ADV20 phân vị 25% theo ngày (bảng v4_4, không test); r_mkt, trung vị return (DB)."""
    t = pd.read_parquet(TABLE, columns=["ticker", "date", "raw_close", "raw_ref_price", "raw_matched_value", "forward_return_5d",
                                        "head1_mask"], filters=[("split", "!=", "test")])
    t["date"] = pd.to_datetime(t["date"])
    t = t.sort_values(["ticker", "date"])
    ret = t["raw_close"] / t["raw_ref_price"] - 1
    g = t.assign(r=np.log1p(ret), ret=ret).groupby("date")
    adv = t.groupby("ticker")["raw_matched_value"].transform(lambda s: s.rolling(20, min_periods=20).mean())
    # r_mkt / med_ret đúng như pipeline gốc, lấy từ finstar.ohlcv_daily (bảng v4_4 thiếu vài dòng so với nguồn)
    base = pd.read_parquet(TASK / "data/ext_hose/base48_series.parquet").set_index("date")
    return {"cal": np.sort(t["date"].unique()), "r_mkt": base["r_mkt"], "med_ret": base["med_ret"],
            "med_fwd": t[t["head1_mask"] == 1].groupby("date")["forward_return_5d"].median(),
            "adv_q25": adv.groupby(t["date"]).quantile(0.25)}


def load_raw(p):
    rows = json.loads(Path(p).read_text())
    if not rows:
        return None
    df = pd.DataFrame(rows)
    df = df[[c for c in COLS if c in df.columns]].rename(columns=COLS)
    df["date"] = pd.to_datetime(pd.to_datetime(df.pop("Ngay"), format="ISO8601").dt.date)
    return df.drop_duplicates("date").sort_values("date").reset_index(drop=True)


def to_grid(df, cal):
    """Lưới phiên chung từ phiên đầu tới phiên cuối có dữ liệu; điền no_trade như reconcile của nhóm."""
    sym = df["stock_id"].iloc[0]
    days = cal[(cal >= df["date"].min()) & (cal <= df["date"].max())]
    g = df.set_index("date").reindex(days)
    g.index.name = "date"
    g["stock_id"] = sym
    nt = g["volume"].fillna(0) <= 0
    last_close = g["close"].where(~nt).ffill()
    inserted = g["ref_price"].isna()
    for c in ("open", "high", "low", "close"):
        g.loc[nt, c] = last_close[nt]
    g.loc[nt, ["volume", "matched_value"]] = 0
    for c in ("shares_outstanding", "foreign_owned_pct", "foreign_total_room", "foreign_current_room"):
        if c in g:
            g[c] = g[c].ffill()
    g.loc[inserted, "ref_price"] = last_close[inserted]
    band = 0.07
    g.loc[inserted, "ceiling_price"] = g.loc[inserted, "ref_price"] * (1 + band)
    g.loc[inserted, "floor_price"] = g.loc[inserted, "ref_price"] * (1 - band)
    fcols = [c for c in g.columns if c.startswith("foreign_") and c not in ("foreign_owned_pct", "foreign_total_room", "foreign_current_room")]
    g.loc[nt, fcols] = g.loc[nt, fcols].fillna(0)
    g["flag_no_trade"] = nt.astype(int)
    ret = (g["close"] / g["ref_price"] - 1).where(~nt, 0.0)
    ret.iloc[0] = np.nan
    g["return"] = ret
    g["log_return"] = np.log1p(ret)
    g["market_cap"] = g["close"] * g["shares_outstanding"]
    zero = (g["foreign_buy_vol"].fillna(0) + g["foreign_sell_vol"].fillna(0)) == 0
    g["foreign_zero_confirmed"] = (zero & (g["volume"] > 0)).astype(int)  # chỉ có Vietcap: coi 0 là thật
    return g.reset_index()


def apply_col(x, spec):  # = build_token_features.apply_col
    v = np.asarray(x, dtype=float)
    mask = np.isfinite(v)
    if spec["kind"] == "binary":
        out = v
    else:
        out = np.clip((v - spec["center"]) / spec["scale"], -CLIP, CLIP)
    return np.where(mask, out, 0.0).astype(np.float32), mask.astype(np.uint8)


def tokens(f, raw, spec):
    """f: features (MODEL_FEATURES + m_foreign); raw: dữ liệu lưới. Trả {group: (value [N,k], mask [N,k])}."""
    ref = raw["ref_price"].where(raw["ref_price"] > 0)
    val = raw["matched_value"].where(raw["matched_value"] > 0)
    tr = pd.DataFrame({
        "close_vs_ref": raw["close"] / ref - 1, "range_vs_ref": (raw["high"] - raw["low"]) / ref,
        "body_vs_ref": (raw["close"] - raw["open"]) / ref, "log_matched_value": np.log1p(val),
        "foreign_net_share": (raw["foreign_buy_val"] - raw["foreign_sell_val"]) / val,
        "foreign_gross_share": (raw["foreign_buy_val"] + raw["foreign_sell_val"]) / val})
    out = {}
    for g, src in (("tech", f), ("trade", tr)):
        cols = spec[g]["columns"]
        vm = [apply_col(src[c].to_numpy(), spec[g]["scalers"][c]) for c in cols]
        out[g] = (np.stack([a for a, _ in vm], 1), np.stack([m for _, m in vm], 1))
    return out


def lag1(tok, keep_dates, cal):
    """ob_lag1 (lag_ob_v4.py): cột LAG lấy dòng mẫu của phiên liền trước trên lịch chung; không có -> 0 / mask 0."""
    pos = np.searchsorted(cal, keep_dates)
    prev_ok = np.r_[False, pos[1:] == pos[:-1] + 1]
    spec = json.load(open(SPEC))["groups"]
    for g, cols in LAG.items():
        v, m = tok[g]
        v, m = v.copy(), m.copy()
        for c in cols:
            j = spec[g]["columns"].index(c)
            pv, pm = np.r_[0, v[:-1, j]], np.r_[0, m[:-1, j]]
            v[:, j] = np.where(prev_ok, pv, 0)
            m[:, j] = np.where(prev_ok, pm, 0)
        tok[g] = (v, m)
    return tok


def labels(raw, b):
    A = raw["adj_close_pit"]
    fwd = A.shift(-H) / A - 1
    nt = raw["flag_no_trade"].astype(float)
    nt_fwd = sum(nt.shift(-k) for k in range(1, H + 1))
    ok = fwd.notna() & (nt_fwd == 0) & (nt == 0)
    ret = raw["return"].where(raw["flag_no_trade"] == 0, 0.0)
    res = ret - raw["date"].map(b["med_ret"])
    sigma = res.rolling(60, min_periods=20).std() * 100
    ex = fwd * 100 - raw["date"].map(b["med_fwd"])
    mask = ok & sigma.notna() & (sigma > 0) & ex.notna()
    z = (ex / (sigma * np.sqrt(H))).abs()
    lab = np.select([z < K, ex > 0], [-1, 1], 0)
    return pd.DataFrame({"label_direction": np.where(mask, lab, -9).astype("int8"), "excess_return_5d": ex,
                         "forward_return_5d": fwd * 100, "sigma_idio60": sigma, "head1_mask": mask.astype("int8")})


def build_one(p, b, spec):
    df = load_raw(p)
    if df is None or len(df) < 60:
        return None, "ít dữ liệu"
    band = (df["ceiling_price"] / df["ref_price"] - 1).median()
    if not HOSE_BAND[0] <= band <= HOSE_BAND[1]:
        return None, f"biên độ {band:.3f} (không phải HOSE)"
    df = df[df["date"] <= b["cal"][-1]]
    if len(df) < 60:
        return None, "ít dữ liệu trong lịch"
    raw = to_grid(df, b["cal"])
    c, _ = CL.clean(raw, CFG)
    c["r_mkt"] = c["date"].map(b["r_mkt"]).astype("float64")  # chuỗi 48 mã; NaN ở phiên đầu như bản gốc (clean() không nhận NaN)
    f, _ = FE.compute(c, CFG)
    keep = (raw["flag_no_trade"] == 0).to_numpy()  # mẫu = phiên có giao dịch (như bảng gốc)
    tok = tokens(f[keep].reset_index(drop=True), raw[keep].reset_index(drop=True), spec)
    dates = raw.loc[keep, "date"].to_numpy()
    tok = lag1(tok, dates, b["cal"])
    lab = labels(c.assign(flag_no_trade=raw["flag_no_trade"]), b)[keep].reset_index(drop=True)
    adv = raw["matched_value"].rolling(20, min_periods=20).mean()[keep].to_numpy()
    sym = raw["stock_id"].iloc[0]
    out = pd.DataFrame({"sample_id": [f"{sym}_{pd.Timestamp(d):%Y%m%d}" for d in dates], "ticker": sym, "date": dates,
                        "adv20": adv, "liquid": adv >= pd.Series(dates).map(b["adv_q25"]).to_numpy()})
    for g in ("tech", "trade"):
        out[g], out[f"{g}_mask"] = list(tok[g][0]), list(tok[g][1])
    return pd.concat([out, lab], axis=1), "ok"


def main(raw_dir=TASK / "data/ext_hose/raw", out=TASK / "data/ext_hose/ext_tokens.parquet"):
    b = base48()
    spec = json.load(open(SPEC))["groups"]
    parts, log = [], {}
    files = sorted(Path(raw_dir).glob("*.json"))
    for i, p in enumerate(files, 1):
        try:
            d, why = build_one(p, b, spec)
        except Exception as e:  # noqa: BLE001
            d, why = None, f"lỗi {e!r}"
        log[p.stem] = why
        if d is not None:
            parts.append(d)
        if i % 50 == 0:
            print(i, len(files), flush=True)
    res = pd.concat(parts, ignore_index=True)
    res.to_parquet(out, index=False)
    pd.Series(log).to_csv(Path(out).with_suffix(".log.csv"))
    print(res.shape, res["ticker"].nunique(), "mã;", pd.Series(log).str.split(" ").str[0].value_counts().to_dict())
    print("dòng liquid & head1_mask:", int((res.liquid & (res.head1_mask == 1)).sum()))


if __name__ == "__main__":
    main(*sys.argv[1:])
