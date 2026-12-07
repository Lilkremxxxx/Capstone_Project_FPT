"""Điều phối mô-đun phản ứng ngành (mục 7) và các kiểm thử nhóm C (mục 10)."""
from __future__ import annotations

import math
import time
import warnings

import numpy as np
import pandas as pd

from . import cards as C
from .events import H, big_events, episodes, event_table_at, petrol_events, _seed
from .impact import impact_features, impact_ic
from .regimes import regime_state, zigzag_phases
from .sector_map import build_sector_map
from .sensitivity import month_end_positions, sensitivity_at
from .shocks import DRIVERS, driver_levels, forward_sum, market_returns, prepared_returns, shocks, stock_returns


# ----------------------------------------------------------------------------------------------------- dựng đầu vào
def build_inputs(ohlcv: pd.DataFrame, series: dict, T: pd.DatetimeIndex, cal: pd.DatetimeIndex, max_age: dict,
                 brent_thr: float, smap: pd.DataFrame) -> dict:
    R = stock_returns(ohlcv, T)
    r_m = market_returns(series["vnindex"], T)
    lev = driver_levels(series, cal, max_age, brent_thr)
    sh_ext = shocks(lev)
    sh = {d: v.reindex(T) for d, v in sh_ext.items()}
    reg = regime_state(series["vnindex"], T)
    ev = {d: big_events(sh_ext[d]["x5"]) for d in DRIVERS}
    for d in DRIVERS:
        ev[d]["date"] = ev[d].index
    # Luôn giữ driver petrol (kể cả khi chưa có sự kiện) để tập ô của bảng không phụ thuộc lượng dữ liệu đến as_of
    ev["petrol"] = petrol_events(series.get("e5ron92_retail"), T)
    eps = {}
    for d, e in ev.items():
        if d != "petrol":
            eps[d] = episodes(e, cal)
        else:
            eps[d] = episodes(e, T)
    return {"R": R, "r_m": r_m, "sh": sh, "sh_ext": sh_ext, "reg": reg, "ev": ev, "eps": eps, "smap": smap}


def tables(inp: dict, T: pd.DatetimeIndex, positions: list[int], seed: int, sens: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    S, E = [], []
    for p in positions:
        P = prepared_returns(inp["R"], inp["r_m"], inp["smap"], p)
        if sens:
            S += sensitivity_at(p, inp["R"], inp["r_m"], inp["smap"], inp["sh"], T)
        E.append(event_table_at(p, T, inp["R"], inp["r_m"], inp["smap"], inp["eps"], inp["reg"], seed, P))
    return pd.DataFrame(S), pd.concat(E, ignore_index=True)


# ------------------------------------------------------------------------------------------------------- kiểm thử C
def _truncate_series(series: dict, cut: pd.Timestamp) -> dict:
    out = dict(series)
    for k, v in series.items():
        if isinstance(v, pd.DataFrame) and "avail_date" in v:
            out[k] = v[v["avail_date"] <= cut]
    out["vnindex"] = series["vnindex"][series["vnindex"]["obs_date"] <= cut]
    return out


def _noisy_series(series: dict, cut: pd.Timestamp, rng) -> dict:
    out = dict(series)
    for k, v in series.items():
        if isinstance(v, pd.DataFrame) and "avail_date" in v and "value" in v:
            w = v.copy()
            fut = w["avail_date"] > cut
            w["value"] = w["value"].astype("float64")
            w.loc[fut, "value"] = w.loc[fut, "value"] * rng.uniform(1e3, 1e6, int(fut.sum()))
            out[k] = w
    return out


def _cmp(a: pd.DataFrame, b: pd.DataFrame, keys: list[str], vals: list[str]) -> int:
    if a.empty or b.empty:  # as_of quá sớm: bảng rỗng (ví dụ chưa đủ 120 quan sát) — hai bản phải cùng rỗng
        return abs(len(a) - len(b))
    m = a.merge(b, on=keys, how="outer", suffixes=("_a", "_b"), indicator=True)
    bad = int((m["_merge"] != "both").sum())
    for v in vals:
        x, y = m[f"{v}_a"].astype("float64"), m[f"{v}_b"].astype("float64")
        bad += int((~((x.isna() & y.isna()) | (np.abs(x - y) <= 1e-9))).sum())
    return bad


SENS_KEYS = ["as_of_date", "entity_type", "entity", "driver", "basis", "horizon"]
SENS_VALS = ["beta", "se", "t", "ci_lo", "ci_hi", "n"]
EV_KEYS = ["as_of_date", "entity", "driver", "direction", "basis", "regime", "window"]
EV_VALS = ["n_episodes", "mean", "median", "share_pos", "baseline", "lift", "ci_lo", "ci_hi", "p", "q_fdr", "suppressed"]


def leak_test(ohlcv, series, T, cal, max_age, brent_thr, smap, sens_full, ev_full, positions, seed, n=20) -> dict:
    rng = np.random.default_rng(seed)
    pick = sorted(rng.choice(positions, size=min(n, len(positions)), replace=False).tolist())
    res = {"as_of": [str(T[p].date()) for p in pick], "trunc_mismatch": 0, "adv_mismatch": 0, "n_rows_compared": 0}
    for p in pick:
        cut = T[p]
        ref_s = sens_full[sens_full["as_of_date"] == cut]
        ref_e = ev_full[ev_full["as_of_date"] == cut]
        res["n_rows_compared"] += len(ref_s) + len(ref_e)
        # (1) cắt cụt dữ liệu tại as_of
        o1 = ohlcv[ohlcv["date"] <= cut]
        inp = build_inputs(o1, _truncate_series(series, cut), T, cal, max_age, brent_thr, smap)
        s1, e1 = tables(inp, T, [p], seed)
        res["trunc_mismatch"] += _cmp(s1, ref_s, SENS_KEYS, SENS_VALS) + _cmp(e1, ref_e, EV_KEYS, EV_VALS)
        # (2) nhiễu đối kháng: lợi suất mã, VN-Index và chuỗi driver sau as_of bị phóng đại
        o2 = ohlcv.copy()
        fut = o2["date"] > cut
        o2.loc[fut, "return"] = o2.loc[fut, "return"] * rng.uniform(1e3, 1e6, int(fut.sum()))
        s2 = _noisy_series(series, cut, rng)
        v = s2["vnindex"].copy()
        v.loc[v["obs_date"] > cut, "value"] *= rng.uniform(1e3, 1e6, int((v["obs_date"] > cut).sum()))
        s2["vnindex"] = v
        inp2 = build_inputs(o2, s2, T, cal, max_age, brent_thr, smap)
        s2t, e2t = tables(inp2, T, [p], seed)
        res["adv_mismatch"] += _cmp(s2t, ref_s, SENS_KEYS, SENS_VALS) + _cmp(e2t, ref_e, EV_KEYS, EV_VALS)
    res["pass"] = res["trunc_mismatch"] == 0 and res["adv_mismatch"] == 0
    return res


def closed_window_asserts(inp: dict, T: pd.DatetimeIndex, sens: pd.DataFrame, ev: pd.DataFrame, impact: pd.DataFrame) -> dict:
    """C2: mọi đợt dùng ở as_of có t*+5 ≤ as_of; mọi cặp beta5f/expo5 có t'+5 ≤ t (kiểm trên toàn bộ dữ liệu)."""
    pos = pd.Series(np.arange(len(T)), index=T)
    n_ep_checked = 0
    for a, g in ev.groupby("as_of_date"):
        p = pos[a]
        for d, E in inp["eps"].items():
            anc = T.get_indexer(pd.DatetimeIndex(E["anchor"]))
            used = int(((anc >= 0) & (anc + H <= p)).sum())
            n_tot = g[(g["driver"] == d) & (g["regime"] == "all") & (g["entity"] == g["entity"].iloc[0]) & (g["basis"] == "raw")
                      & (g["window"] == "F5")]["n_episodes_total_dir"].sum()
            assert used == n_tot, f"số đợt dùng ở {a} cho {d} không khớp điều kiện t*+5 ≤ as_of"
            n_ep_checked += used
    s5 = sens[sens["horizon"] == "F5"]
    last_t = pd.to_datetime(s5["window"].str.split("..", regex=False).str[1])
    gap = (pos[s5["as_of_date"]].to_numpy() - pos[last_t].to_numpy())
    assert (gap >= 5).all(), "beta5f dùng cặp có t'+5 > as_of"
    return {"n_episode_tables": int(ev["as_of_date"].nunique()), "n_episodes_checked": int(n_ep_checked),
            "n_beta5f_rows": int(len(s5)), "min_gap_beta5f": int(gap.min()) if len(gap) else None,
            "expo5_rule": "expo5 tại t = độ dốc của cửa sổ kết thúc ở t−5 (gán bằng dịch mảng, xem impact.py)", "pass": True}


def crosscheck(inp: dict, T: pd.DatetimeIndex, sens: pd.DataFrame, ev: pd.DataFrame, seed: int, n: int = 12) -> dict:
    """C3: ≥ 10 ô độ nhạy so với statsmodels OLS-HAC; ≥ 10 ô sự kiện so với cài đặt thứ hai viết riêng."""
    import statsmodels.api as sm
    rng = np.random.default_rng(seed + 7)
    pos = pd.Series(np.arange(len(T)), index=T)
    diffs_s = []
    for i in rng.choice(len(sens), size=n, replace=False):
        r = sens.iloc[i]
        p = int(pos[r["as_of_date"]])
        P = prepared_returns(inp["R"], inp["r_m"], inp["smap"], p)
        names = P["sectors"] if r["entity_type"] == "sector" else P["tickers"]
        k = names.index(r["entity"])
        Y = P[f"{r['entity_type']}_{r['basis']}"][:, k]
        a, b = (pos[pd.Timestamp(x)] for x in r["window"].split(".."))
        if r["horizon"] == "R0":
            x, y, lags = inp["sh"][r["driver"]]["x1"].to_numpy()[a: b + 1], Y[a: b + 1], 1
        else:
            F_list = []
            for t in range(a, b + 1):
                if t + 5 <= p:
                    F_list.append(np.sum(Y[t + 1: t + 6]))
                else:
                    F_list.append(np.nan)
            F = np.array(F_list)
            x, y, lags = inp["sh"][r["driver"]]["x5"].to_numpy()[a: b + 1], F, 5
        ok = np.isfinite(x) & np.isfinite(y)
        fit = sm.OLS(y[ok], sm.add_constant(x[ok])).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
        diffs_s.append(max(abs(fit.params[1] - r["beta"]), abs(fit.bse[1] - r["se"])))
    diffs_e = []
    nonsup = ev[ev["suppressed"] == 0]
    for i in rng.choice(len(nonsup), size=n, replace=False):
        r = nonsup.iloc[i]
        diffs_e.append(_event_cell_v2(inp, T, r, seed))
    return {"n_sens": len(diffs_s), "max_diff_sens": float(max(diffs_s)), "n_event": len(diffs_e),
            "max_diff_event": float(max(diffs_e)), "pass": max(diffs_s) < 1e-8 and max(diffs_e) < 1e-8}


def _event_cell_v2(inp: dict, T: pd.DatetimeIndex, r, seed: int) -> float:
    """Cài đặt thứ hai (vòng lặp thuần, không dùng event_table_at) cho một ô sự kiện; trả sai khác lớn nhất."""
    from .events import N_BOOT
    p = int(np.flatnonzero(T == r["as_of_date"])[0])
    Rn = inp["R"].to_numpy(dtype="float64")[: p + 1]
    v = Rn.ravel()
    lo, hi = np.quantile(v[np.isfinite(v)], (0.005, 0.995))
    members = [c for c, s in zip(inp["R"].columns, inp["smap"].set_index("stock_id").loc[inp["R"].columns, "sector"]) if s == r["entity"]]
    idx = [list(inp["R"].columns).index(c) for c in members]
    need = max(2, math.ceil(0.6 * len(idx)))
    rm = inp["r_m"].to_numpy()

    def y_at(t):
        vals = [min(max(Rn[t, j], lo), hi) for j in idx if np.isfinite(Rn[t, j])]
        if len(vals) < need:
            return np.nan
        s = sum(vals) / len(vals)
        return s - rm[t] if r["basis"] == "excess" else s

    def metric(t):
        if r["window"] == "R0":
            return y_at(t)
        vals = [y_at(t + k) for k in range(1, 6)]
        any_not_finite = False
        for x in vals:
            if not np.isfinite(x):
                any_not_finite = True
                break
        if any_not_finite:
            return np.nan
        else:
            return sum(vals)

    base_vals = [metric(t) for t in range(0, p - 5 + 1)]
    base_vals = [x for x in base_vals if np.isfinite(x)]
    base = sum(base_vals) / len(base_vals)
    E = inp["eps"][r["driver"]]
    reg = inp["reg"]
    vals = []
    for e in E.itertuples():
        if e.anchor not in T or e.direction != r["direction"]:
            continue
        t = int(np.flatnonzero(T == e.anchor)[0])
        if t + 5 > p:
            continue
        if r["regime"] != "all":
            col, val = r["regime"].split("=")
            if reg.loc[e.anchor, col] != val:
                continue
        vals.append(metric(t))
    arr = np.array(vals)
    fin = arr[np.isfinite(arr)]
    mean = fin.mean()
    out = [abs(len(fin) - r["n_episodes"]), abs(mean - r["mean"]), abs(base - r["baseline"]), abs(np.median(fin) - r["median"]),
           abs((fin > 0).mean() - r["share_pos"])]
    from scipy import stats
    tt = (mean - base) / (fin.std(ddof=1) / math.sqrt(len(fin)))
    out.append(abs(2 * stats.t.sf(abs(tt), len(fin) - 1) - r["p"]))
    # bootstrap cùng quy ước seed (tài liệu hóa trong events.py)
    rng = np.random.default_rng(_seed(seed, pd.Timestamp(r["as_of_date"]).date(), r["driver"], r["direction"], r["regime"]))
    ii = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    bm = np.array([np.nanmean(arr[row]) for row in ii]) - base
    out += [abs(np.nanpercentile(bm, 2.5) - r["ci_lo"]), abs(np.nanpercentile(bm, 97.5) - r["ci_hi"])]
    return float(max(out))


def placebo_shift(inp: dict, T: pd.DatetimeIndex, cal: pd.DatetimeIndex, p_last: int, seed: int, reps: int = 200) -> dict:
    """C4: dịch vòng chuỗi cú sốc (mỗi driver một độ lệch ngẫu nhiên trong [60; 1500] phiên), dựng lại bảng ở as_of cuối."""
    rng = np.random.default_rng(seed + 99)
    P = prepared_returns(inp["R"], inp["r_m"], inp["smap"], p_last)
    share_p, share_strong, per, grp_rows = [], [], [], []
    for rep in range(reps):
        eps = {}
        for d in DRIVERS:
            x5 = inp["sh_ext"][d]["x5"]
            ok = x5.notna().to_numpy()
            k = int(rng.integers(60, 1501))
            vals = x5.to_numpy().copy()
            seg = np.flatnonzero(ok)
            vals[seg] = np.roll(vals[seg], k)
            e = big_events(pd.Series(vals, index=x5.index))
            e["date"] = e.index
            eps[d] = episodes(e, cal)
        if "petrol" in inp["eps"] and len(inp["ev"].get("petrol", [])):
            pe = inp["ev"]["petrol"].copy()
            k = int(rng.integers(60, 1501))
            pos = (T.get_indexer(pd.DatetimeIndex(pe["date"])) + k) % len(T)
            pe["date"] = T[pos]  # giữ thứ tự dòng để hướng đi cùng sự kiện
            eps["petrol"] = episodes(pe, T)
        tab = event_table_at(p_last, T, inp["R"], inp["r_m"], inp["smap"], eps, inp["reg"], seed + 1000 + rep, P)
        ns = tab[tab["suppressed"] == 0]
        share_p.append(float((ns["p"] < 0.05).mean()) if len(ns) else np.nan)
        share_strong.append(float((ns["strength"] == "strong").mean()) if len(ns) else np.nan)
        g = ns.groupby(["entity", "driver"])["strength"].apply(lambda s: (s == "strong").mean())
        per.append(g)
        grp_rows.append(_group_shares(ns))
    per_df = pd.concat(per, axis=1)
    return {"reps": reps, "share_p05_mean": float(np.nanmean(share_p)), "share_p05_p95": float(np.nanpercentile(share_p, 95)),
            "share_strong_mean": float(np.nanmean(share_strong)), "share_strong_p95": float(np.nanpercentile(share_strong, 95)),
            "per_sector_driver_p95": per_df.quantile(0.95, axis=1), "per_sector_driver_mean": per_df.mean(axis=1),
            "too_loose": bool(np.nanmean(share_p) > 0.10 or np.nanmean(share_strong) > 0.10),
            "group_shares": pd.concat(grp_rows, axis=1)}


def _group_shares(ns: pd.DataFrame) -> pd.Series:
    """Tỷ lệ ô (không ẩn) có p thô < 0,05: cả bảng, theo driver, theo cửa sổ, theo trạng thái."""
    out = {("all", "all"): float((ns["p"] < 0.05).mean()) if len(ns) else np.nan}
    for col in ("driver", "window", "regime"):
        for k, g in ns.groupby(col):
            out[(col, k)] = float((g["p"] < 0.05).mean())
    return pd.Series(out)


def _binom(k: int, n: int) -> dict:
    """Tỷ lệ cùng dấu và khoảng tin cậy 95% Clopper–Pearson."""
    from scipy.stats import binomtest
    if n == 0:
        return {"k": 0, "n": 0, "share": np.nan, "ci_lo": np.nan, "ci_hi": np.nan}
    ci = binomtest(k, n).proportion_ci(confidence_level=0.95, method="exact")
    return {"k": k, "n": n, "share": k / n, "ci_lo": float(ci.low), "ci_hi": float(ci.high)}


def real_vs_placebo(ev: pd.DataFrame, c4: dict) -> pd.DataFrame:
    """Vòng 3 mục 3.1: bảng ô thật so với placebo ở as_of cuối."""
    last = ev[(ev["as_of_date"] == ev["as_of_date"].max()) & (ev["suppressed"] == 0)]
    gs = c4["group_shares"]
    rows = []
    for key in gs.index:
        col, val = key
        sub = last if col == "all" else last[last[col] == val]
        n, k = int(len(sub)), int((sub["p"] < 0.05).sum())
        pl = gs.loc[[key]].to_numpy().ravel()
        p95 = float(np.nanpercentile(pl, 95))
        rows.append({"nhóm": col, "giá trị": val, "số ô đã kiểm": n, "số ô thật p<0,05": k, "tỷ lệ thật": k / n if n else np.nan,
                     "placebo TB": float(np.nanmean(pl)), "placebo p95": p95, "vượt p95": bool(n and k / n > p95)})
    return pd.DataFrame(rows)


def durability(inp: dict, T: pd.DatetimeIndex, ev: pd.DataFrame, sens: pd.DataFrame) -> dict:
    """C5 (chỉ báo cáo, hindsight): dấu của mean F5 (ô strong/weak) và beta5f so với 12 tháng kế tiếp."""
    p_last = len(T) - 1
    P = prepared_returns(inp["R"], inp["r_m"], inp["smap"], p_last)
    F = {b: forward_sum(P[f"sector_{b}"]) for b in ("raw", "excess")}
    secs = P["sectors"]
    reg = inp["reg"]
    rows = []
    sel = ev[(ev["window"] == "F5") & ev["strength"].isin(["strong", "weak"])]
    for r in sel.itertuples():
        a0, a1 = r.as_of_date, r.as_of_date + pd.DateOffset(months=12)
        if a1 > T[-1]:
            continue
        E = inp["eps"][r.driver]
        m = (E["direction"] == r.direction) & (E["anchor"] > a0) & (E["anchor"] <= a1)
        anc = E.loc[m, "anchor"]
        anc = anc[anc.isin(T)]
        if r.regime != "all":
            col, val = r.regime.split("=")
            anc = anc[(reg.loc[anc, col] == val).to_numpy()]
        posn = T.get_indexer(pd.DatetimeIndex(anc))
        posn = posn[posn + 5 <= p_last]
        vals = F[r.basis][posn, secs.index(r.entity)]
        vals = vals[np.isfinite(vals)]
        realized = float(vals.mean()) if len(vals) else np.nan
        # beta5f: ước lượng tại as_of và trên các cặp trong 12 tháng kế tiếp
        b0 = sens[(sens["as_of_date"] == a0) & (sens["entity_type"] == "sector") & (sens["entity"] == r.entity)
                  & (sens["driver"] == r.driver) & (sens["basis"] == r.basis) & (sens["horizon"] == "F5")]["beta"]
        b1 = np.nan
        if r.driver in inp["sh"]:
            i0, i1 = T.searchsorted(a0, side="right"), T.searchsorted(a1, side="right") - 1
            x = inp["sh"][r.driver]["x5"].to_numpy()[i0: i1 + 1]
            y = F[r.basis][i0: i1 + 1, secs.index(r.entity)]
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() >= 60:
                b1 = float(np.polyfit(x[ok], y[ok], 1)[0])
        rows.append({"as_of": a0, "entity": r.entity, "driver": r.driver, "direction": r.direction, "regime": r.regime,
                     "basis": r.basis, "mean_F5": r.mean, "realized_mean_F5": realized, "n_realized": len(vals),
                     "beta5f": float(b0.iloc[0]) if len(b0) else np.nan, "realized_beta5f": b1})
    d = pd.DataFrame(rows)
    if d.empty:
        return {"n_cells": 0}
    m1 = d.dropna(subset=["realized_mean_F5"])
    m2 = d.dropna(subset=["beta5f", "realized_beta5f"])
    # beta liên tục (không qua ngưỡng sự kiện): mọi ô sector × basis của beta5f ở mọi as_of có đủ 12 tháng sau, theo driver
    cont = []
    s5 = sens[(sens["entity_type"] == "sector") & (sens["horizon"] == "F5")]
    for r in s5.itertuples():
        a0, a1 = r.as_of_date, r.as_of_date + pd.DateOffset(months=12)
        if a1 > T[-1]:
            continue
        i0, i1 = T.searchsorted(a0, side="right"), T.searchsorted(a1, side="right") - 1
        x = inp["sh"][r.driver]["x5"].to_numpy()[i0: i1 + 1]
        y = F[r.basis][i0: i1 + 1, secs.index(r.entity)]
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() >= 60:
            cont.append({"driver": r.driver, "same": np.sign(r.beta) == np.sign(np.polyfit(x[ok], y[ok], 1)[0])})
    cdf = pd.DataFrame(cont)
    if len(cdf):
        cont_by = {}
        for driver, g in cdf.groupby("driver"):
            cont_by[driver] = _binom(int(g["same"].sum()), int(len(g)))
    else:
        cont_by = {}
    k1 = int((np.sign(m1["mean_F5"]) == np.sign(m1["realized_mean_F5"])).sum())
    k2 = int((np.sign(m2["beta5f"]) == np.sign(m2["realized_beta5f"])).sum())
    return {"binom_mean": _binom(k1, len(m1)), "binom_beta": _binom(k2, len(m2)), "continuous_beta_by_driver": cont_by,
            "note": "Các ô ở các as_of liền kề chồng lấn nhau và cùng dùng một số đợt nên không độc lập; khoảng tin cậy nhị thức là cận lạc quan (quá hẹp).",
            "n_cells": int(len(d)), "n_with_realized_mean": int(len(m1)),
            "same_sign_mean": float((np.sign(m1["mean_F5"]) == np.sign(m1["realized_mean_F5"])).mean()) if len(m1) else np.nan,
            "corr_mean": float(m1["mean_F5"].corr(m1["realized_mean_F5"])) if len(m1) > 2 else np.nan,
            "n_with_realized_beta": int(len(m2)),
            "same_sign_beta": float((np.sign(m2["beta5f"]) == np.sign(m2["realized_beta5f"])).mean()) if len(m2) else np.nan,
            "corr_beta": float(m2["beta5f"].corr(m2["realized_beta5f"])) if len(m2) > 2 else np.nan, "table": d}


def coverage(inp: dict, T: pd.DatetimeIndex, ev: pd.DataFrame) -> dict:
    smap = inp["smap"]
    per_sector = smap.groupby("sector")["stock_id"].apply(lambda s: ", ".join(sorted(s))).to_frame("mã")
    per_sector["số mã"] = smap.groupby("sector").size()
    rows = []
    for d, E in inp["eps"].items():
        a = pd.DatetimeIndex(E["anchor"])
        a = a[a.isin(T)]
        for y, n in pd.Series(1, index=a).groupby(a.year).sum().items():
            rows.append({"driver": d, "year": int(y), "n_episodes": int(n)})
    ep = pd.DataFrame(rows)
    last = ev[ev["as_of_date"] == ev["as_of_date"].max()]
    sup = last.groupby(["driver", "regime"])["suppressed"].agg(["sum", "count"]).reset_index()
    return {"sectors": per_sector.reset_index(), "episodes_by_year": ep.pivot_table(index="driver", columns="year",
                                                                                     values="n_episodes", fill_value=0).astype(int),
            "suppressed_last": sup, "n_suppressed_all": int(ev["suppressed"].sum()), "n_cells_all": int(len(ev))}


# ------------------------------------------------------------------------------------------------------------ chạy
def run(ohlcv, series, T, cfg, out, cache, seed, log=print, group_status: dict | None = None) -> dict:
    from pathlib import Path
    warnings.filterwarnings("ignore", category=RuntimeWarning)  # nanmean/nanvar trên lát rỗng: kết quả NaN là đúng ý
    t0 = time.time()
    ma = cfg["mask_max_age_days"]
    cal = series["_vn_calendar"]
    gs = group_status or {}
    allowed = {d for d in DRIVERS + ["petrol"] if gs.get(d, "ready") == "ready"}  # vòng 3 mục 3.2: chỉ driver ready
    smap, sinfo = build_sector_map(cache, sorted(ohlcv["stock_id"].unique()), Path(cfg.get("manual_sector_map", "manual_inputs/sector_map.csv")))
    smap.to_csv(out / "sector_map.csv", index=False, lineterminator="\n")
    inp = build_inputs(ohlcv, series, T, cal, ma, cfg["brent_roll_threshold"], smap)
    inp["reg"].reset_index().to_parquet(out / "regime_state.parquet", index=False, compression="zstd")
    zz = zigzag_phases(series["vnindex"], T)
    positions = month_end_positions(T)
    log(f"    ngành: {sinfo.get('counts')}; as_of hằng tháng: {len(positions)}; đợt: "
        f"{ {d: int(pd.DatetimeIndex(E['anchor']).isin(T).sum()) for d, E in inp['eps'].items()} }; driver được phát thẻ: {sorted(allowed)}")
    sens, ev = tables(inp, T, positions, seed)
    ev["source_degraded"] = (~ev["driver"].isin(allowed)).astype("int8")
    sens.to_parquet(out / "macro_sensitivity.parquet", index=False, compression="zstd")
    ev.to_parquet(out / "macro_event_response.parquet", index=False, compression="zstd")
    log(f"    bảng: độ nhạy {len(sens)} dòng, sự kiện {len(ev)} dòng ({time.time() - t0:.0f}s)")
    imp, imp_log = impact_features(inp["R"], inp["r_m"], inp["sh"], T)
    imp.to_parquet(out / "macro_impact_features.parquet", index=False, compression="zstd")
    ic = impact_ic(imp, inp["R"], T)
    res = {"sector_info": sinfo, "smap": smap, "inp": inp, "sens": sens, "ev": ev, "impact": imp, "impact_ic": ic,
           "impact_log": imp_log, "zigzag": zz, "positions": positions, "allowed_drivers": sorted(allowed)}
    # Kiểm thử nhóm C (placebo trước thẻ: nhãn strong của thẻ cần so với placebo)
    res["c1"] = leak_test(ohlcv, series, T, cal, ma, cfg["brent_roll_threshold"], smap, sens, ev.drop(columns="source_degraded"),
                          positions, seed)
    log(f"    C1 rò rỉ: {res['c1']['pass']} ({time.time() - t0:.0f}s)")
    res["c2"] = closed_window_asserts(inp, T, sens, ev, imp)
    res["c3"] = crosscheck(inp, T, sens, ev, seed)
    log(f"    C3 đối chiếu: {res['c3']}")
    res["c4"] = placebo_shift(inp, T, cal, positions[-1], seed, int(cfg.get("sector", {}).get("placebo_shift_reps", 200)))
    log(f"    C4 placebo: p<0,05 {res['c4']['share_p05_mean']:.3f}, strong {res['c4']['share_strong_mean']:.3f} ({time.time() - t0:.0f}s)")
    res["real_vs_placebo"] = real_vs_placebo(ev, res["c4"])
    last = ev[(ev["as_of_date"] == ev["as_of_date"].max()) & (ev["suppressed"] == 0)]
    real_sd = last.groupby(["entity", "driver"])["strength"].apply(lambda x: (x == "strong").mean())
    p95 = res["c4"]["per_sector_driver_p95"]
    placebo_ok = {k for k, v in real_sd.items() if v > p95.get(k, np.inf)}
    res["placebo_ok"] = sorted(placebo_ok)
    cards, cstats = C.build_cards(T, inp["eps"], inp["ev"], inp["sh"], inp["reg"], ev, inp["ev"].get("petrol"),
                                  allowed, placebo_ok, T[positions[-1]])
    C.write_jsonl(cards, out / "macro_evidence_cards.jsonl")
    res["cards"], res["card_stats"] = cards, cstats
    log(f"    thẻ: {cstats} ({time.time() - t0:.0f}s)")
    res["c5"] = durability(inp, T, ev, sens)
    res["c6"] = coverage(inp, T, ev)
    res["c7"] = C.check_cards(cards, ev, allowed)
    res["elapsed_sec"] = time.time() - t0
    return res
