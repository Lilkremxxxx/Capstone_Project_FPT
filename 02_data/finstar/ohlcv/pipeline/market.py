"""Chỉ số thị trường cho beta60/rs20 (FINAL macro mục 9): `--market vnindex` dùng r_mkt = ln(1 + ret VN-Index).

VN-Index lấy từ `vni_returns.parquet` của pipeline macro (đã qua nghiệm thu: 1.684 phiên, khớp lịch OHLCV). Bản mặc định
(TB đều các mã) giữ nguyên ở `out/`; bản VN-Index ghi vào `out_vnindex/` kèm `market_compare.json` so sánh cạnh nhau.
"""
import numpy as np
import pandas as pd

from . import clean, features
from . import io as pio

COMPARE = ["beta60", "rs20"]


def load_vnindex(cfg):
    v = pd.read_parquet(pio.path(cfg, "vni_returns"))
    s = pd.Series(np.log1p(v["ret"].to_numpy("float64")), index=pd.DatetimeIndex(v["date"]).normalize(), name="vnindex")
    if s.index.duplicated().any() or s.isna().any():
        raise ValueError("vni_returns.parquet có ngày trùng hoặc ret thiếu")
    return s


def _rank_ic(feat, samples, calendar, cfg, col, offset):
    step, min_n = cfg["checks"]["ic_step"], cfg["checks"]["ic_min_names"]
    s = samples[samples["date"].isin(set(calendar[offset::step]))]
    d = pd.DataFrame({"date": s["date"].to_numpy(), "x": feat[col].to_numpy()[s["row"].to_numpy()],
                      "fwd": s["fwd_ret_5d"].to_numpy()}).dropna()
    ics = np.array([g["x"].rank().corr(g["fwd"].rank()) for _, g in d.groupby("date")
                    if len(g) >= min_n and g["x"].nunique() > 1])
    return float(ics.mean()), float(ics.mean() / ics.std(ddof=1) * np.sqrt(len(ics))), int(len(ics))


def compare(R, cfg, input_path):
    """So sánh beta60, rs20 của bản VN-Index (R) với bản TB đều tính lại trên cùng đầu vào, trên các mẫu hợp lệ.
    Báo: tương quan Pearson/Spearman giữa hai bản; rank IC (như acceptance, offset 0) kèm t và IC TB 5 offset."""
    c_ew, _ = clean.clean(pio.read_input(input_path), cfg)
    f_ew, _ = features.compute(c_ew, cfg)
    f_vn, s, cal = R["feat"], R["samples"], R["calendar"]
    if not (f_ew[["stock_id", "date"]].values == f_vn[["stock_id", "date"]].values).all():
        raise ValueError("khóa (stock_id, date) của hai bản khác nhau")
    rows = s["row"].to_numpy()
    mk = pd.DataFrame({"ew": c_ew.groupby("date")["r_mkt"].first(), "vni": R["market"]}).dropna()
    out = {"market_series_corr_daily": float(mk["ew"].corr(mk["vni"])), "n_sessions": int(len(mk)),
           "n_samples": int(len(s)), "ic_step": cfg["checks"]["ic_step"], "features": {}}
    for col in COMPARE:
        a = f_ew[col].to_numpy("float64")[rows]
        b = f_vn[col].to_numpy("float64")[rows]
        ok = np.isfinite(a) & np.isfinite(b)
        ic_ew, t_ew, n_ew = _rank_ic(f_ew, s, cal, cfg, col, 0)
        ic_vn, t_vn, n_vn = _rank_ic(f_vn, s, cal, cfg, col, 0)
        off_ew = [_rank_ic(f_ew, s, cal, cfg, col, o)[0] for o in range(cfg["checks"]["ic_step"])]
        off_vn = [_rank_ic(f_vn, s, cal, cfg, col, o)[0] for o in range(cfg["checks"]["ic_step"])]
        out["features"][col] = {
            "n_pairs": int(ok.sum()), "corr_pearson": float(np.corrcoef(a[ok], b[ok])[0, 1]),
            "corr_spearman": float(pd.Series(a[ok]).rank().corr(pd.Series(b[ok]).rank())),
            "mean_ew": float(np.mean(a[ok])), "mean_vni": float(np.mean(b[ok])),
            "ic_ew": ic_ew, "t_ew": t_ew, "ic_vni": ic_vn, "t_vni": t_vn, "n_dates": n_ew,
            "ic_ew_offsets": off_ew, "ic_vni_offsets": off_vn,
            "ic_ew_mean_offsets": float(np.mean(off_ew)), "ic_vni_mean_offsets": float(np.mean(off_vn))}
    return out


def compare_text(cmp):
    L = [f"So sánh r_mkt: TB đều các mã trong danh sách vs VN-Index — tương quan r_mkt theo phiên {cmp['market_series_corr_daily']:.4f} "
         f"({cmp['n_sessions']} phiên); {cmp['n_samples']:,} mẫu hợp lệ",
         "| Feature | Pearson (EW, VNI) | Spearman | TB EW | TB VNI | IC EW (t) | IC VNI (t) | IC EW TB 5 offset | IC VNI TB 5 offset |",
         "|---|---|---|---|---|---|---|---|---|"]
    for k, v in cmp["features"].items():
        L.append(f"| {k} | {v['corr_pearson']:.4f} | {v['corr_spearman']:.4f} | {v['mean_ew']:+.4f} | {v['mean_vni']:+.4f} | "
                 f"{v['ic_ew']:+.4f} ({v['t_ew']:+.2f}) | {v['ic_vni']:+.4f} ({v['t_vni']:+.2f}) | "
                 f"{v['ic_ew_mean_offsets']:+.4f} | {v['ic_vni_mean_offsets']:+.4f} |")
    return "\n".join(L)
