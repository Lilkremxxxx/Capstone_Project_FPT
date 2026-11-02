"""Chuẩn hóa, chọn feature, báo cáo chất lượng dữ liệu, manifest."""
import platform

import numpy as np
import pandas as pd

from .features import MODEL_FEATURES


def fit_scaler(X, cfg):
    """X: DataFrame feature thô của tập train. Trả về dict thống kê theo feature."""
    sc = cfg["scaler"]
    out = {}
    for col in X.columns:
        x = X[col].dropna().astype("float64")
        lo, hi = np.quantile(x, sc["clip_low"]), np.quantile(x, sc["clip_high"])
        xc = x.clip(lo, hi)
        med = float(np.median(xc))
        mad = float(np.median(np.abs(xc - med)))
        scale = sc["mad_const"] * mad
        if scale == 0:  # feature rời rạc (vd hit_up5 phần lớn = 0) -> dùng độ lệch chuẩn
            scale = float(xc.std()) or 1.0
        out[col] = {"clip_low": float(lo), "clip_high": float(hi), "median": med, "mad": mad, "scale": scale,
                    "n_fit": int(len(x))}
    return out


def apply_scaler(X, stats):
    Z = pd.DataFrame(index=X.index)
    for col, s in stats.items():
        Z[col] = ((X[col].astype("float64").clip(s["clip_low"], s["clip_high"]) - s["median"]) / s["scale"]
                  ).astype("float32")
    return Z


def feature_selection(X, Z, cfg):
    """X: thô (train), Z: chuẩn hóa (train). Spearman, VIF, cặp |corr| > ngưỡng."""
    thr = cfg["feature_selection"]["corr_threshold"]
    corr = X.astype("float64").corr(method="spearman")
    pairs = []
    cols = list(corr.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            v = corr.iloc[i, j]
            if abs(v) > thr:
                pairs.append({"a": cols[i], "b": cols[j], "spearman": round(float(v), 4)})
    D = Z.dropna().astype("float64").to_numpy()
    vif = {}
    for j, col in enumerate(cols):
        y = D[:, j]
        Xo = np.column_stack([np.ones(len(D)), np.delete(D, j, axis=1)])
        beta, *_ = np.linalg.lstsq(Xo, y, rcond=None)
        resid = y - Xo @ beta
        r2 = 1 - resid.var() / y.var()
        vif[col] = float(1 / (1 - r2)) if r2 < 1 else float("inf")
    return {"spearman": {a: {b: round(float(corr.loc[a, b]), 4) for b in cols} for a in cols},
            "vif": {k: round(v, 3) for k, v in vif.items()}, "vif_n_rows": int(len(D)),
            "corr_threshold": thr, "pairs_above_threshold": pairs}


def dq_report(c, stats, feat, samples, folds, bounds, bad_dates):
    L = []
    L.append("# Báo cáo chất lượng dữ liệu (giai đoạn 1)\n")
    L.append(f"- Dòng đầu vào: {len(c):,}; mã: {c.stock_id.nunique()}; phiên: {c.date.nunique()} "
             f"({c.date.min().date()} → {c.date.max().date()})")
    L.append(f"- Mẫu hợp lệ: **{len(samples):,}**; tỷ lệ y_5d=1: {samples.y_5d.mean():.2%}; "
             f"is_flat: {samples.is_flat.mean():.2%}; y_5d_rel=1: {samples.y_5d_rel.mean():.2%}\n")

    L.append("## Dòng bị mask và lý do\n")
    L.append("| Lý do | Số dòng |\n|---|---|")
    L.append(f"| flag_no_trade (giá/volume/lệnh/ngoại → NaN) | {stats['no_trade_rows']} |")
    L.append(f"| flag_order_bad tổng (sổ lệnh → NaN) | {stats['order_bad_rows']} |")
    L.append(f"| — sổ lệnh ≤ 0 hoặc thiếu | {stats['order_bad_reason_nonpositive_or_missing']} |")
    L.append(f"| — order_vol < volume (lô lẻ) | {stats['order_bad_reason_order_vol_lt_volume']} |")
    L.append(f"| — ngày {', '.join(d.strftime('%d/%m/%Y') for d in bad_dates)} (hai nguồn lệch) | {stats['order_bad_reason_bad_date']} |")
    L.append(f"| m_foreign (ngoại = 0 chưa xác nhận, giữ số liệu) | {stats['m_foreign_rows']} |")
    L.append("\n(Các lý do của flag_order_bad có thể chồng nhau.)\n")
    L.append("no_trade theo mã: " + ", ".join(f"{k} {v}" for k, v in stats["no_trade_by_stock"].items()) + "\n")

    L.append("## Độ phủ theo mã\n")
    L.append("| Mã | Dòng | Có GD | no_trade | order_bad | m_foreign | Mẫu | Mẫu đầu | Mẫu cuối |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    sg = samples.groupby("stock_id")["date"]
    for sym, g in c.groupby("stock_id"):
        n_s = int(sg.size().get(sym, 0))
        first = sg.min().get(sym)
        last = sg.max().get(sym)
        L.append(f"| {sym} | {len(g)} | {int((g.flag_no_trade == 0).sum())} | {int(g.flag_no_trade.sum())} | "
                 f"{int(g.flag_order_bad.sum())} | {int(g.m_foreign.sum())} | {n_s} | "
                 f"{first.date() if first is not None and pd.notna(first) else '-'} | "
                 f"{last.date() if last is not None and pd.notna(last) else '-'} |")

    L.append("\n## Tỷ lệ NaN của feature\n")
    traded = c["flag_no_trade"].to_numpy() == 0
    rows = samples["row"].to_numpy()
    L.append("| Feature | NaN / phiên có GD | NaN / mẫu hợp lệ |\n|---|---|---|")
    for col in MODEL_FEATURES:
        v = feat[col].to_numpy()
        L.append(f"| {col} | {np.isnan(v[traded]).mean():.2%} | {np.isnan(v[rows]).mean():.2%} |")

    L.append("\n## Số mẫu theo năm và tập\n")
    tab = pd.crosstab(samples["date"].dt.year, samples["split"])
    L.append("| Năm | " + " | ".join(tab.columns) + " | Tổng |")
    L.append("|---|" + "---|" * (len(tab.columns) + 1))
    for y, r in tab.iterrows():
        L.append(f"| {y} | " + " | ".join(str(int(v)) for v in r) + f" | {int(r.sum())} |")
    L.append("\nRanh giới: " + "; ".join(f"{k}: {v}" for k, v in bounds.items()))

    L.append("\n## Tỷ lệ nhãn tăng theo năm\n")
    L.append("| Năm | Mẫu | y_5d=1 | is_flat | TB fwd_ret_5d |\n|---|---|---|---|---|")
    for y, g in samples.groupby(samples["date"].dt.year):
        L.append(f"| {y} | {len(g)} | {g.y_5d.mean():.2%} | {g.is_flat.mean():.2%} | {g.fwd_ret_5d.mean():+.4f} |")

    L.append("\n## Walk-forward\n")
    L.append("| Năm test | Train: label_end_date < | Mẫu train | Mẫu test |\n|---|---|---|---|")
    for f in folds:
        L.append(f"| {f['test_year']} | {f['train_label_end_before']} | {f['n_train']} | {f['n_test']} |")
    L.append("\n## Lưu ý\n")
    L.append("- `r_mkt` là trung bình đều r của các mã có giao dịch thật trong danh sách mã, KHÔNG phải VN-Index. "
             "Cần thay khi có dữ liệu chỉ số.")
    L.append("- `buy/sell_unmatched_vol` đã bị loại khỏi bản sạch (cột suy ra, không phải dư mua/bán cuối phiên).")
    return "\n".join(L) + "\n"


def versions():
    import pyarrow
    import sklearn
    import yaml
    return {"python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
            "pyarrow": pyarrow.__version__, "scikit-learn": sklearn.__version__, "pyyaml": yaml.__version__}
