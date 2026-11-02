"""Chuẩn hóa bền vững: chỉ fit trên các NGÀY duy nhất của train (không nhân theo số mã).

z = (clip(x, p1, p99) - median) / (1.4826 * MAD), giữ NaN. age_log = ln(1 + age_days).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def fit_scaler(X: pd.DataFrame, train_dates, cols: list[str]) -> dict:
    sub = X.loc[X.index.isin(pd.DatetimeIndex(train_dates)), cols]
    stats = {}
    for c in cols:
        v = sub[c].dropna().astype("float64").values
        if len(v) == 0:
            stats[c] = {"n": 0, "p01": None, "p99": None, "median": None, "mad": None, "scale": None, "scale_kind": "none"}
            continue
        p01, p99 = np.quantile(v, [0.01, 0.99])
        w = np.clip(v, p01, p99)
        med = float(np.median(w))
        mad = float(np.median(np.abs(w - med)))
        scale, kind = 1.4826 * mad, "mad"
        if not scale > 0:
            sd = float(np.std(w, ddof=1)) if len(w) > 1 else 0.0
            scale, kind = (sd, "std_fallback") if sd > 0 else (1.0, "unit_fallback")
        stats[c] = {"n": int(len(v)), "p01": float(p01), "p99": float(p99), "median": med, "mad": mad,
                    "scale": float(scale), "scale_kind": kind}
    return stats


def transform(X: pd.DataFrame, stats: dict, cols: list[str]) -> pd.DataFrame:
    Z = pd.DataFrame(index=X.index)
    for c in cols:
        s = stats[c]
        x = X[c].astype("float64")
        if s["scale"] is None:
            Z[c] = np.nan
        else:
            Z[c] = (x.clip(s["p01"], s["p99"]) - s["median"]) / s["scale"]
    return Z.astype("float32")
