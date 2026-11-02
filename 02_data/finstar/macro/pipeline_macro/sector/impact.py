"""Feature phản ứng theo từng mã — nhóm E (mục 7.7). Mặc định use_in_model = false.

expo0_<d>(t)   = độ dốc OLS của e_i (lợi suất vượt trội của mã) theo x1_d trên 252 phiên đến t (tối thiểu 120 cặp).
expo5_<d>(t)   = độ dốc OLS của F5 vượt trội của mã theo x5_d trên 252 cặp (t') có t'+5 ≤ t (tối thiểu 120).
impact5_<d>(t) = expo5_<d>(t) × x5_d(t).
Cắt đuôi lợi suất mã: ngưỡng phân vị 0,5%/99,5% tính tại phiên cuối tháng TRƯỚC (as_of ≤ t−1), áp dụng cho cả tháng
(cùng nhịp với bảng hằng tháng); tháng đầu tiên chưa có ngưỡng → NaN.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .sensitivity import MIN_OBS, WINDOW, month_end_positions
from .shocks import DRIVERS, forward_sum, winsor_bounds


def _rolling_slope(x: np.ndarray, Y: np.ndarray, win: int, min_obs: int) -> np.ndarray:
    m = np.isfinite(x)[:, None] & np.isfinite(Y)
    xm = np.where(m, x[:, None], 0.0)
    ym = np.where(m, Y, 0.0)
    roll = lambda a: pd.DataFrame(a).rolling(win, min_periods=1).sum().to_numpy()
    n, sx, sy, sxx, sxy = roll(m.astype(float)), roll(xm), roll(ym), roll(xm * xm), roll(xm * ym)
    with np.errstate(invalid="ignore", divide="ignore"):
        den = n * sxx - sx * sx
        b = (n * sxy - sx * sy) / den
    return np.where((n >= min_obs) & (np.abs(den) > 1e-18), b, np.nan)


def impact_features(R: pd.DataFrame, r_m: pd.Series, sh: dict, T: pd.DatetimeIndex) -> tuple[pd.DataFrame, list[dict]]:
    Rn = R.to_numpy(dtype="float64")
    rm = r_m.to_numpy(dtype="float64")
    tickers = list(R.columns)
    out = {f"{k}_{d}": np.full(Rn.shape, np.nan) for d in DRIVERS for k in ("expo0", "expo5", "impact5")}
    me = month_end_positions(T)
    months = T.to_period("M")
    log = []
    for prev_me in me:
        # tháng kế tiếp sau phiên cuối tháng prev_me
        a = prev_me + 1
        if a >= len(T):
            break
        b = int(np.flatnonzero(months == months[a])[-1])
        lo, hi = winsor_bounds(Rn, prev_me)
        E = np.clip(Rn[: b + 1], lo, hi) - rm[: b + 1, None]
        F5 = forward_sum(E)
        for d in DRIVERS:
            x1 = sh[d]["x1"].to_numpy()[: b + 1]
            x5 = sh[d]["x5"].to_numpy()[: b + 1]
            e0 = _rolling_slope(x1, E, WINDOW, MIN_OBS)
            s5 = _rolling_slope(x5, F5, WINDOW, MIN_OBS)
            e5 = np.full_like(s5, np.nan)
            e5[5:] = s5[:-5]  # tại t dùng cửa sổ kết thúc ở t−5 (mọi F5 đã khép lại ≤ t)
            out[f"expo0_{d}"][a: b + 1] = e0[a: b + 1]
            out[f"expo5_{d}"][a: b + 1] = e5[a: b + 1]
            out[f"impact5_{d}"][a: b + 1] = e5[a: b + 1] * x5[a: b + 1, None]
        log.append({"month": str(months[a]), "winsor_as_of": str(T[prev_me].date()), "lo": lo, "hi": hi})
    frames = []
    for k, M in out.items():
        frames.append(pd.DataFrame(M, index=T, columns=tickers).stack(future_stack=True).rename(k))
    df = pd.concat(frames, axis=1)
    df.index.names = ["date", "stock_id"]
    df = df.reset_index()
    cols = [c for c in out]
    df[cols] = df[cols].astype("float32")
    for c in cols:
        df[f"m_{c}"] = df[c].isna().astype("int8")
    return df.sort_values(["stock_id", "date"]).reset_index(drop=True), log


def impact_ic(df: pd.DataFrame, R: pd.DataFrame, T: pd.DatetimeIndex, h: int = 5) -> pd.DataFrame:
    """CHỈ BÁO CÁO: rank IC theo ngày (mẫu cách h phiên) giữa impact5_<d> và lợi suất log h phiên tới của mã, theo năm."""
    fwd = pd.DataFrame(forward_sum(R.to_numpy(dtype="float64"), h), index=T, columns=R.columns)
    rows = []
    sub = T[::h]
    for d in DRIVERS:
        piv = df.pivot(index="date", columns="stock_id", values=f"impact5_{d}").reindex(T)
        ics = []
        for t in sub:
            x, y = piv.loc[t], fwd.loc[t]
            ok = x.notna() & y.notna()
            if ok.sum() >= 10 and x[ok].nunique() > 2:
                ics.append((t, spearmanr(x[ok], y[ok]).statistic))
        s = pd.Series(dict(ics))
        for yr, g in s.groupby(s.index.year):
            rows.append({"driver": d, "year": int(yr), "n_dates": int(len(g)), "mean_ic": float(g.mean()),
                         "t": float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) > 2 else np.nan})
        rows.append({"driver": d, "year": "all", "n_dates": int(len(s)), "mean_ic": float(s.mean()) if len(s) else np.nan,
                     "t": float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))) if len(s) > 2 else np.nan})
    return pd.DataFrame(rows)
