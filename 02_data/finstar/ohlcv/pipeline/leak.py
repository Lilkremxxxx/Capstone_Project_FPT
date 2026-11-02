"""Test không rò rỉ: cắt đầu vào tại ngày t, tính lại feature + cửa sổ, so với bản tính toàn bộ."""
import numpy as np

from . import clean, features, windows
from .features import EXPLAIN_FEATURES, MODEL_FEATURES


def check(raw, built, cfg, n=None, seed=None):
    n = n or cfg["checks"]["leak_samples"]
    tol = cfg["checks"]["leak_tol"]
    seed = cfg["seed"] if seed is None else seed
    s = built["samples"]
    pick = s.sample(n=n, random_state=seed)
    L = cfg["window"]["length"]
    full_f, full_e, X = built["feat"], built["explain"], built["X"]
    cols = MODEL_FEATURES + ["m_orderbook", "m_foreign", "m_hilo", "m_mom"]
    worst, fails = 0.0, []
    for d, grp in pick.groupby("date"):
        tr = raw[raw["date"] <= d]
        c, _ = clean.clean(tr, cfg, built.get("market"))
        f, e = features.compute(c, cfg)
        ch = windows.channels(c, cfg)
        ok = windows.window_ok(c, ch, cfg)
        key = {(a, b): i for i, (a, b) in enumerate(zip(c["stock_id"], c["date"]))}
        for _, smp in grp.iterrows():
            i = key[(smp.stock_id, smp.date)]
            j = smp.row
            a = np.r_[f.iloc[i][cols].to_numpy(float), e.iloc[i][EXPLAIN_FEATURES].to_numpy(float)]
            b = np.r_[full_f.iloc[j][cols].to_numpy(float), full_e.iloc[j][EXPLAIN_FEATURES].to_numpy(float)]
            w_a = ch[i - L + 1: i + 1].astype(np.float32)
            w_b = X[smp.xrow]
            same_nan = np.array_equal(np.isnan(a), np.isnan(b))
            diff = np.nanmax(np.abs(a - b)) if np.isfinite(a).any() else 0.0
            wdiff = float(np.max(np.abs(w_a - w_b)))
            worst = max(worst, diff, wdiff)
            if not same_nan or diff > tol or wdiff > tol or not ok[i]:
                fails.append((smp.stock_id, str(smp.date.date()), diff, wdiff, same_nan, bool(ok[i])))
    return {"n_samples": int(n), "n_dates": int(pick["date"].nunique()), "max_abs_diff": float(worst),
            "fails": fails}
