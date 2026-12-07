"""Nghiên cứu sự kiện theo driver, hướng, trạng thái (mục 7.6).

Sự kiện lớn tại phiên t: |x5(t)| ≥ Q90 của |x5| trên các phiên ≤ t−1 (tối thiểu 250 quan sát; lịch phiên VN mở rộng về trước
2020 bằng lịch VN-Index nên đã có ngưỡng từ đầu 2020). Xăng: mỗi lần công bố có thay đổi ≠ 0, phiên phản ứng = phiên VN đầu
tiên sau ngày công bố. Gộp đợt: các sự kiện CÙNG driver, CÙNG hướng cách nhau ≤ 5 phiên thuộc một đợt; phiên neo t* = phiên
đầu tiên. Bảng ở as_of chỉ dùng đợt có t* + 5 ≤ as_of.

Mỗi ô (ngành, driver, hướng, basis, trạng thái, cửa sổ R0|F5): n_episodes, mean, median, share_pos, baseline (trung bình
vô điều kiện của y trên các phiên ≤ as_of − 5), lift = mean − baseline, CI95 của lift bằng bootstrap theo đợt (2.000 lần,
seed xác định từ (seed gốc, as_of, driver, hướng, trạng thái)), p thô (t-test một mẫu của y − baseline), q_fdr
(Benjamini–Hochberg trên mọi ô không ẩn cùng as_of, cùng cửa sổ). Ẩn ô: n < 8 (all) hoặc < 5 (trạng thái).
strong: q < 0,10 và CI không chứa 0; weak: p < 0,05; còn lại none.
"""
from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd
from scipy import stats

from .shocks import forward_sum, prepared_returns

REGIMES = [("all", None, None), ("trend=up", "trend", "up"), ("trend=down", "trend", "down"),
           ("vol=hi", "vol", "hi"), ("vol=lo", "vol", "lo"), ("dd=drawdown", "dd", "drawdown")]
N_BOOT, MIN_ALL, MIN_REG, GAP, H = 2000, 8, 5, 5, 5
Q, MIN_HIST = 0.90, 250


def big_events(x5: pd.Series) -> pd.DataFrame:
    a = x5.abs()
    thr = a.shift(1).expanding(min_periods=MIN_HIST).quantile(Q)
    ev = (a >= thr) & thr.notna() & a.notna()
    d = pd.DataFrame({"x5": x5[ev], "thr": thr[ev]})
    d["direction"] = np.where(d["x5"] > 0, "up", "down")
    return d


def petrol_events(petrol: pd.DataFrame | None, T: pd.DatetimeIndex) -> pd.DataFrame:
    """Mỗi kỳ công bố có thay đổi ≠ 0; phiên phản ứng = phiên VN đầu tiên > ngày công bố (period_date < t).
    Thay đổi = ln(P / P_prev), P_prev = P − mức thay đổi ghi trong thông báo (nếu thiếu: kỳ liền trước trong chuỗi)."""
    if petrol is None or len(petrol) < 2:
        return pd.DataFrame(columns=["date", "x5", "thr", "direction", "period"])
    p = petrol.sort_values("obs_date").drop_duplicates("obs_date", keep="last").reset_index(drop=True)
    prev = p["value"].shift(1)
    if "delta_stated" in p:  # thay đổi theo chính thông báo gốc (đúng kể cả khi chuỗi thiếu kỳ ở giữa)
        prev = (p["value"] - p["delta_stated"]).where(p["delta_stated"].notna(), prev)
    chg = np.log(p["value"] / prev)
    pos = T.searchsorted(p["obs_date"].values, side="right")
    rows = []
    for o, c, k in zip(p["obs_date"], chg, pos):
        if pd.notna(c) and c != 0 and k < len(T):
            if c > 0:
                direction = "up"
            else:
                direction = "down"
            rows.append({"date": T[k], "x5": float(c), "thr": 0.0, "direction": direction, "period": o})
    return pd.DataFrame(rows)


def episodes(ev: pd.DataFrame, cal: pd.DatetimeIndex) -> pd.DataFrame:
    """Gộp sự kiện cùng hướng cách nhau ≤ GAP phiên (theo lịch `cal`). Trả mỗi đợt: anchor (t*), hướng, số sự kiện."""
    out = []
    if len(ev) == 0:
        return pd.DataFrame(columns=["anchor", "direction", "n_events", "x5_anchor", "thr_anchor"])
    ev = ev.copy()
    ev["pos"] = cal.get_indexer(pd.DatetimeIndex(ev["date"] if "date" in ev else ev.index))
    for dirn, g in ev.sort_values("pos").groupby("direction"):
        prev, cur = None, None
        for r in g.itertuples():
            if prev is None or r.pos - prev > GAP:
                if cur:
                    out.append(cur)
                cur = {"anchor": cal[r.pos], "direction": dirn, "n_events": 1, "x5_anchor": r.x5, "thr_anchor": r.thr}
            else:
                cur["n_events"] += 1
            prev = r.pos
        out.append(cur)
    return pd.DataFrame(out).sort_values("anchor").reset_index(drop=True)


def _seed(base: int, *parts) -> int:
    h = hashlib.sha256(("|".join(map(str, (base,) + parts))).encode()).hexdigest()
    return int(h[:15], 16)


def _bh(p: np.ndarray) -> np.ndarray:
    n = len(p)
    if n == 0:
        return p
    o = np.argsort(p)
    q = p[o] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(n)
    out[o] = np.minimum(q, 1.0)
    return out


def cell_stats(V: np.ndarray, base: np.ndarray, rng_seed: int, min_n: int) -> dict:
    """V: (số đợt × số cột); base: (số cột). Trả thống kê theo cột (NaN ở cột bị ẩn)."""
    n = np.isfinite(V).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.nanmean(V, axis=0) if V.shape[0] else np.full(V.shape[1], np.nan)
        med = np.nanmedian(V, axis=0) if V.shape[0] else np.full(V.shape[1], np.nan)
        pos = np.where(n > 0, (V > 0).sum(axis=0) / np.maximum(n, 1), np.nan)
        sd = np.nanstd(V, axis=0, ddof=1) if V.shape[0] > 1 else np.full(V.shape[1], np.nan)
        tstat = (mean - base) / (sd / np.sqrt(n))
    pval = 2 * stats.t.sf(np.abs(tstat), np.maximum(n - 1, 1))
    lo = np.full(V.shape[1], np.nan)
    hi = np.full(V.shape[1], np.nan)
    if V.shape[0] >= min_n:
        rng = np.random.default_rng(rng_seed)
        idx = rng.integers(0, V.shape[0], size=(N_BOOT, V.shape[0]))
        with np.errstate(invalid="ignore"):
            bm = np.nanmean(V[idx], axis=1) - base  # (N_BOOT, cột)
        lo, hi = np.nanpercentile(bm, 2.5, axis=0), np.nanpercentile(bm, 97.5, axis=0)
    sup = n < min_n
    res = {"n_episodes": n, "mean": mean, "median": med, "share_pos": pos, "baseline": base, "lift": mean - base,
           "ci_lo": lo, "ci_hi": hi, "p": pval, "suppressed": sup.astype(int)}
    for k in ("mean", "median", "share_pos", "lift", "ci_lo", "ci_hi", "p"):
        res[k] = np.where(sup, np.nan, res[k])
    return res


def event_table_at(p: int, T: pd.DatetimeIndex, R: pd.DataFrame, r_m: pd.Series, smap: pd.DataFrame,
                   eps: dict[str, pd.DataFrame], regimes: pd.DataFrame, seed: int, P: dict | None = None) -> pd.DataFrame:
    """Bảng phản ứng ngành tại as_of = T[p]; chỉ dùng dữ liệu phiên 0..p và đợt có t*+5 ≤ p."""
    P = P or prepared_returns(R, r_m, smap, p)
    sectors = P["sectors"]
    Y = {("raw", "R0"): P["sector_raw"], ("excess", "R0"): P["sector_excess"]}
    Y[("raw", "F5")] = forward_sum(P["sector_raw"])
    Y[("excess", "F5")] = forward_sum(P["sector_excess"])
    keys = [(b, w) for b in ("raw", "excess") for w in ("R0", "F5")]
    with np.errstate(invalid="ignore"):
        base = np.concatenate([np.nanmean(Y[k][: p - 5 + 1], axis=0) for k in keys])
    reg = regimes.reindex(T[: p + 1])
    rows = []
    as_of = T[p]
    for d, E in eps.items():
        if E is None:
            continue
        pos = T.get_indexer(pd.DatetimeIndex(E["anchor"]))
        keep = (pos >= 0) & (pos + H <= p)
        E, pos = E[keep], pos[keep]
        if len(pos):
            y_parts = []
            for bw in keys:
                y_parts.append(Y[bw][pos])
            V_all = np.concatenate(y_parts, axis=1)
        else:
            V_all = np.empty((0, len(base)))
        rstate = reg.iloc[pos] if len(pos) else reg.iloc[:0]
        for dirn in ("up", "down"):
            m_dir = (E["direction"] == dirn).to_numpy()
            for rname, col, val in REGIMES:
                m = m_dir & ((rstate[col] == val).to_numpy() if col else True)
                V = V_all[m]
                st = cell_stats(V, base, _seed(seed, as_of.date(), d, dirn, rname), MIN_ALL if col is None else MIN_REG)
                first = E["anchor"][m].min() if m.any() else pd.NaT
                for j, (b, w) in enumerate(keys):
                    for k, s in enumerate(sectors):
                        c = j * len(sectors) + k
                        st_values = {}
                        for key, v in st.items():
                            if hasattr(v[c], "item"):
                                st_values[key] = v[c].item()
                            else:
                                st_values[key] = v[c]
                        rows.append({"as_of_date": as_of, "entity_type": "sector", "entity": s, "driver": d, "direction": dirn,
                                     "basis": b, "regime": rname, "window": w,
                                     **st_values,
                                     "data_from": first, "n_episodes_total_dir": int(m_dir.sum())})
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["q_fdr"] = np.nan
    for w in ("R0", "F5"):
        sel = (df["window"] == w) & (df["suppressed"] == 0) & df["p"].notna()
        df.loc[sel, "q_fdr"] = _bh(df.loc[sel, "p"].to_numpy())
    excl0 = (df["ci_lo"] > 0) | (df["ci_hi"] < 0)
    df["strength"] = np.where((df["q_fdr"] < 0.10) & excl0, "strong", np.where(df["p"] < 0.05, "weak", "none"))
    df.loc[df["suppressed"] == 1, "strength"] = "suppressed"
    return df
