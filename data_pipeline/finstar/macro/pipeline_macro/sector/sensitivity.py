"""Độ nhạy cuốn chiếu (mục 7.4): OLS có hằng số, sai số chuẩn Newey–West (Bartlett, không hiệu chỉnh mẫu nhỏ —
trùng quy ước mặc định của statsmodels `cov_type='HAC'`), khoảng tin cậy chuẩn 95%.

  beta0 (horizon R0): y_t theo x1(t), t trong 252 phiên cuối đến as_of, độ trễ NW = 1.
  beta5f (horizon F5): F5(t) theo x5(t), chỉ cặp có t+5 ≤ as_of (252 vị trí cuối thỏa điều kiện), độ trễ NW = 5, n_eff = ⌈n/5⌉.
Tối thiểu 120 quan sát hợp lệ. Các dòng thiếu bị bỏ trước khi hồi quy; HAC tính trên chuỗi còn lại theo thứ tự thời gian.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .shocks import DRIVERS, forward_sum, prepared_returns

WINDOW, MIN_OBS, Z = 252, 120, 1.959963984540054


def ols_nw(x: np.ndarray, y: np.ndarray, lags: int):
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    n = len(x)
    if n < MIN_OBS or np.ptp(x) == 0:
        return None
    X = np.column_stack([np.ones(n), x])
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ (X.T @ y)
    u = y - X @ b
    g = X * u[:, None]
    S = g.T @ g
    for l in range(1, lags + 1):
        G = g[l:].T @ g[:-l]
        S += (1 - l / (lags + 1)) * (G + G.T)
    V = XtXi @ S @ XtXi
    se = math.sqrt(V[1, 1])
    return {"beta": float(b[1]), "se": se, "t": float(b[1] / se) if se > 0 else np.nan,
            "ci_lo": float(b[1] - Z * se), "ci_hi": float(b[1] + Z * se), "n": n}


def sensitivity_at(p: int, R: pd.DataFrame, r_m: pd.Series, smap: pd.DataFrame, sh: dict, T: pd.DatetimeIndex) -> list[dict]:
    """Mọi ô độ nhạy tại as_of = T[p], chỉ dùng dữ liệu ở các phiên 0..p."""
    P = prepared_returns(R, r_m, smap, p)
    rows = []
    ents = [("sector", P["sectors"], P["sector_raw"], P["sector_excess"]),
            ("ticker", P["tickers"], P["ticker_raw"], P["ticker_excess"])]
    lo0 = max(0, p - WINDOW + 1)
    hi5 = p - 5                       # t + 5 ≤ p
    lo5 = max(0, hi5 - WINDOW + 1)
    F = {(etype, basis): forward_sum(Y) for etype, _, raw, exc in ents for basis, Y in (("raw", raw), ("excess", exc))}
    for d in DRIVERS:
        x1 = sh[d]["x1"].to_numpy()[: p + 1]
        x5 = sh[d]["x5"].to_numpy()[: p + 1]
        for etype, names, raw, exc in ents:
            for basis, Y in (("raw", raw), ("excess", exc)):
                F5 = F[(etype, basis)]
                for k, name in enumerate(names):
                    for hz, xx, yy, a, b, lags in (("R0", x1, Y[:, k], lo0, p, 1), ("F5", x5, F5[:, k], lo5, hi5, 5)):
                        if b < a:
                            continue
                        r = ols_nw(xx[a: b + 1], yy[a: b + 1], lags)
                        if r is None:
                            continue
                        rows.append({"as_of_date": T[p], "entity_type": etype, "entity": name, "driver": d, "basis": basis,
                                     "horizon": hz, **r, "n_eff": math.ceil(r["n"] / 5) if hz == "F5" else r["n"],
                                     "window": f"{T[a].date()}..{T[b].date()}"})
    return rows


def month_end_positions(T: pd.DatetimeIndex, start_pos: int = 0) -> list[int]:
    s = pd.Series(np.arange(len(T)), index=T)
    me = s.groupby(T.to_period("M")).max().to_numpy()
    if T[-1] != T[-1] + pd.offsets.BMonthEnd(0):  # tháng cuối chưa kết thúc → không có as_of
        me = me[:-1]
    return [int(p) for p in me if p >= start_pos]
