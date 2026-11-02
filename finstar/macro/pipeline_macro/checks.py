"""Kiểm thử nghiệm thu (mục 10): rò rỉ, căn lịch, độ phủ, đối chiếu nguồn, số tham chiếu, chẩn đoán lùi lịch."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .features import FEATURES, GROUPS, compute_features

US_GROUPS = ["usd", "brent", "spx"]


def _input_frames(inp: dict) -> list[str]:
    return [k for k, v in inp.items() if isinstance(v, pd.DataFrame) and not k.startswith("_") and "avail_date" in v]


def _cols(ext_cols=()) -> list[str]:
    return FEATURES + list(ext_cols) + [f"{g}_age_days" for g in GROUPS] + [f"m_{g}" for g in GROUPS]


def _same(a: pd.Series, b: pd.Series, tol=1e-9) -> bool:
    a, b = a.astype("float64").values, b.astype("float64").values
    both_nan = np.isnan(a) & np.isnan(b)
    return bool(np.all(both_nan | (np.abs(a - b) <= tol)))


def leak_tests(inp: dict, full: pd.DataFrame, max_age: dict, n: int, seed: int) -> dict:
    """(1) cắt cụt: chỉ giữ quan sát khả dụng tại t; (2) nhiễu đối kháng: phóng đại mọi quan sát sau mốc cắt."""
    rng = np.random.default_rng(seed)
    T = full.index
    pick = pd.DatetimeIndex(np.sort(rng.choice(T.values, size=min(n, len(T)), replace=False)))
    keys = _input_frames(inp)
    cols = _cols()
    res = {"n_sessions": len(pick), "trunc_mismatch": [], "adv_mismatch": [], "n_values_compared": 0,
           "n_nonnull_compared": 0}
    for t in pick:
        trunc = dict(inp)
        adv = dict(inp)
        for k in keys:
            d = inp[k]
            keep = d["avail_date"] <= t
            trunc[k] = d[keep]
            noisy = d.copy()
            noisy["value"] = noisy["value"].astype("float64")
            fut = ~keep
            noisy.loc[fut, "value"] = noisy.loc[fut, "value"] * rng.uniform(1e3, 1e6, size=int(fut.sum()))
            adv[k] = noisy
        a = compute_features(trunc, [t], max_age).iloc[0]
        b = compute_features(adv, [t], max_age).iloc[0]
        ref = full.loc[t]
        for c in cols:
            res["n_values_compared"] += 1
            res["n_nonnull_compared"] += int(pd.notna(ref[c]))
            if not _same(pd.Series([a[c]]), pd.Series([ref[c]])):
                res["trunc_mismatch"].append((str(t.date()), c, a[c], ref[c]))
            if not _same(pd.Series([b[c]]), pd.Series([ref[c]])):
                res["adv_mismatch"].append((str(t.date()), c, b[c], ref[c]))
    res["pass_trunc"] = not res["trunc_mismatch"]
    res["pass_adv"] = not res["adv_mismatch"]
    return res


def calendar_test(full: pd.DataFrame, fx_lag: int) -> dict:
    t = full.index.to_series()
    out = {}
    for g in GROUPS:
        od = full[f"{g}_obs_date"]
        has = od.notna()
        age = full[f"{g}_age_days"]
        neg = int((age < 0).sum())
        if g in US_GROUPS:
            viol = int((has & ~(od < t)).sum())
            rule = "obs_date < t (age >= 1)"
        elif g == "petrol":
            viol = int((has & ~(od < t)).sum())
            rule = "period_date < t"
        elif g == "vni":
            viol = int((has & ~(od <= t)).sum())
            rule = "obs_date <= t; dùng được chỉ khi obs_date == t (ngưỡng tuổi 0)"
        else:
            viol = int((has & ~(od <= t - pd.Timedelta(days=fx_lag))).sum())
            rule = f"obs_date <= t - {fx_lag} ngày (+ lùi 1 ngày nếu SBV đăng sau 09:00)"
        out[g] = {"rule": rule, "n_rows_with_obs": int(has.sum()), "violations": viol, "negative_age": neg,
                  "min_age": float(age.min()) if has.any() else None}
    out["pass"] = all(v["violations"] == 0 and v["negative_age"] == 0 for k, v in out.items() if isinstance(v, dict))
    return out


def coverage(series: dict, full: pd.DataFrame, T: pd.DatetimeIndex) -> pd.DataFrame:
    rows = []
    gmap = {"usdvnd_sbv": "fx", "dxy": "usd", "brent_yahoo": "brent", "e5ron92_retail": "petrol",
            "do005s_retail": None, "spx": "spx", "vnindex": "vni"}
    for k, g in gmap.items():
        d = series.get(k)
        if d is None or len(d) == 0:
            rows.append({"series": k, "first": None, "last": None, "n_obs": 0, "n_obs_in_T_range": 0,
                         "pct_sessions_obs_valid": 0.0, "pct_sessions_all_features": 0.0, "n_verified": 0})
            continue
        in_rng = d[(d["obs_date"] >= T[0]) & (d["obs_date"] <= T[-1])]
        r = {"series": k, "first": str(d["obs_date"].min().date()), "last": str(d["obs_date"].max().date()),
             "n_obs": int(len(d)), "n_obs_in_T_range": int(len(in_rng)), "n_verified": int(d["verified"].sum())}
        if g:
            from .features import GROUP_FEATURES
            r["pct_sessions_obs_valid"] = round(100 * float((full[f"m_{g}"] == 0).mean()), 2)
            r["pct_sessions_all_features"] = round(100 * float(full[GROUP_FEATURES[g]].notna().all(axis=1).mean()), 2)
        rows.append(r)
    return pd.DataFrame(rows)


def _common_returns(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Lợi suất log trên các ngày chung liên tiếp (cùng khoảng)."""
    m = a[["obs_date", "value"]].merge(b[["obs_date", "value"]], on="obs_date", suffixes=("_a", "_b")).sort_values("obs_date")
    m["ra"] = np.log(m["value_a"] / m["value_a"].shift(1))
    m["rb"] = np.log(m["value_b"] / m["value_b"].shift(1))
    return m.dropna()


def crosscheck(series: dict, audit: dict, ew: pd.Series, T: pd.DatetimeIndex) -> dict:
    out = {}
    # DXY vs FRED broad dollar index
    m = _common_returns(series["dxy"], series["ref_dxy_fred"])
    out["dxy"] = {"n_common": len(m), "corr_daily_ret": float(m["ra"].corr(m["rb"])), "threshold": 0.7}
    out["dxy"]["pass"] = out["dxy"]["corr_daily_ret"] >= 0.7
    m5 = series["dxy"][["obs_date", "value"]].merge(series["ref_dxy_fred"][["obs_date", "value"]], on="obs_date")
    out["dxy"]["corr_level"] = float(m5["value_x"].corr(m5["value_y"]))
    # SPX vs FRED SP500: |chênh| <= 0.1%
    m = series["spx"][["obs_date", "value"]].merge(series["ref_spx_fred"][["obs_date", "value"]], on="obs_date")
    rel = (m["value_x"] / m["value_y"] - 1).abs()
    bad = m[rel > 0.001]
    out["spx"] = {"n_common": len(m), "max_abs_rel_diff": float(rel.max()), "n_over_0.1pct": int(len(bad)),
                  "examples": [(str(d.date()), float(x), float(y)) for d, x, y in bad.head(5).itertuples(index=False)]}
    out["spx"]["pass"] = len(bad) == 0
    # Vòng 2 (mục 5): ngưỡng 0,1% giữ nguyên; tối đa 1 ngày lệch ≤ 0,15% → "đạt có ghi chú", không sửa mã/ngưỡng
    out["spx"]["status"] = "Đạt" if len(bad) == 0 else ("Đạt có ghi chú" if len(bad) <= 1 and rel.max() <= 0.0015 else "Không đạt")
    # Brent: tương quan lợi suất ngày, số ngày roll_suspect
    m = _common_returns(series["brent_yahoo"], series["brent_fred"])
    log = audit["brent_roll_log"]
    rep = log[log["replaced"]]
    out["brent"] = {"n_common": len(m), "corr_daily_ret": float(m["ra"].corr(m["rb"])), "n_roll_suspect": int(len(rep)),
                    "roll_dates": [str(d.date()) for d in rep["obs_date"]],
                    "n_spot_futures_gap": int((~log["replaced"]).sum()),
                    "n_replaced_v1": int(len(audit["brent_roll_log_v1"]))}
    # VN-Index vs trung bình đều 48 mã
    v = series["vnindex"].set_index("obs_date")["value"]
    vT = v[(v.index >= T[0]) & (v.index <= T[-1])]
    only_vni = sorted(set(vT.index) - set(T))
    only_ohlcv = sorted(set(T) - set(vT.index))
    rv = np.log(v / v.shift(1))
    j = pd.concat([rv.rename("vni"), ew.rename("ew")], axis=1, join="inner").dropna()
    big = rv[(rv.abs() > np.log(1.07)) & (rv.index >= T[0])]
    out["vnindex"] = {"n_sessions_in_T_range": int(len(vT)), "n_T": int(len(T)),
                      "only_vnindex": [str(d.date()) for d in only_vni], "only_ohlcv": [str(d.date()) for d in only_ohlcv],
                      "corr_daily_ret_vs_ew48": float(j["vni"].corr(j["ew"])), "n_common": len(j),
                      "abs_ret_gt_7pct": [(str(d.date()), round(float(np.expm1(x)), 4)) for d, x in big.items()]}
    out["vnindex"]["pass"] = (out["vnindex"]["corr_daily_ret_vs_ew48"] >= 0.8 and not only_vni and not only_ohlcv)
    # Tỷ giá SBV vs Yahoo VND=X (chỉ kiểm tra độ hợp lý: tỷ giá thị trường nằm quanh biên độ quanh tỷ giá trung tâm)
    s = series["usdvnd_sbv"][["obs_date", "value"]]
    y = series["ref_usdvnd_yahoo"][["obs_date", "value"]]
    m = s.merge(y, on="obs_date", suffixes=("_sbv", "_yahoo"))
    ratio = m["value_yahoo"] / m["value_sbv"] - 1
    out["usdvnd_sbv"] = {"n_common": len(m), "ratio_min": float(ratio.min()), "ratio_median": float(ratio.median()),
                         "ratio_max": float(ratio.max()), "n_outside_pm6pct": int((ratio.abs() > 0.06).sum()),
                         "cross_checked_with": "single_source"}
    vc = audit.get("vcb_check") or {}
    sell = (vc.get("by_col") or {}).get("sell")
    if sell:
        out["usdvnd_sbv"]["cross_checked_with"] = "vcb"
        out["usdvnd_sbv"]["vcb"] = {k: sell[k] for k in ("corr_daily_logret", "level_dev_mean", "n_return_pairs",
                                                          "n_abs_ret_diff_gt_1pct", "longest_unchanged_sessions")}
    out["usdvnd_sbv"]["pass_plausibility"] = out["usdvnd_sbv"]["n_outside_pm6pct"] == 0
    return out


def reference_values(series: dict, T: pd.DatetimeIndex) -> list[dict]:
    rows = []
    s = series["usdvnd_sbv"].set_index("obs_date")["value"]
    v = s.get(pd.Timestamp("2026-06-12"))
    rows.append({"check": "SBV trung tâm 12/06/2026 = 25.155 (±5)", "value": v,
                 "pass": v is not None and abs(v - 25155) <= 5})
    w = s[(s.index >= "2026-02-03") & (s.index <= "2026-06-12")]
    rows.append({"check": "SBV 03/02–12/06/2026 trong [25.038; 25.155]", "value": f"[{w.min()}; {w.max()}] n={len(w)}",
                 "pass": bool(len(w) and w.min() >= 25038 and w.max() <= 25155)})
    b = series["brent_yahoo"].set_index("obs_date")["value"].get(pd.Timestamp("2020-04-21"))
    rows.append({"check": "Brent (Yahoo BZ=F) 21/04/2020 ≈ 19,33 (±1)", "value": b, "pass": b is not None and abs(b - 19.33) <= 1})
    p = series.get("e5ron92_retail")
    if p is None:
        rows.append({"check": "E5RON92 21/01/2022–17/09/2026 trong [18.233; 31.302], 117 kỳ", "value": "không có dữ liệu",
                     "pass": False})
    else:
        q = p[(p["obs_date"] >= "2022-01-21") & (p["obs_date"] <= "2026-09-17")]
        rows.append({"check": "E5RON92 21/01/2022–17/09/2026 trong [18.233; 31.302], 117 kỳ",
                     "value": f"[{q['value'].min()}; {q['value'].max()}] n={len(q)}",
                     "pass": bool(len(q) == 117 and q["value"].min() >= 18233 and q["value"].max() <= 31302)})
    d = series["dxy"]
    d = d[(d["obs_date"] >= "2020-01-01") & (d["obs_date"] <= "2025-12-31")]["value"]
    rows.append({"check": "DXY 2020–2025 trong [85; 120]", "value": f"[{d.min():.2f}; {d.max():.2f}]",
                 "pass": bool(d.min() >= 85 and d.max() <= 120)})
    v = series["vnindex"]
    n = int(((v["obs_date"] >= T[0]) & (v["obs_date"] <= T[-1])).sum())
    rows.append({"check": f"Số phiên VN-Index = số phiên OHLCV ({len(T)})", "value": n, "pass": n == len(T)})
    return rows


def lag_diagnostic(full: pd.DataFrame, series: dict, ew: pd.Series) -> dict:
    """Spearman(spx_ret1 đã lùi, r_mkt_t) so với Spearman(S&P cùng ngày dương lịch t, r_mkt_t) — bản sai."""
    s = series["spx"].sort_values("obs_date").set_index("obs_date")["value"]
    same_day = np.log(s / s.shift(1))
    j = pd.DataFrame({"lagged": full["spx_ret1"].astype("float64"), "r_mkt": ew}).dropna()
    k = pd.concat([same_day.rename("same"), ew.rename("r_mkt")], axis=1, join="inner").dropna()
    a = spearmanr(j["lagged"], j["r_mkt"]).statistic
    b = spearmanr(k["same"], k["r_mkt"]).statistic
    return {"spearman_lagged": float(a), "n_lagged": len(j), "spearman_same_calendar_day": float(b), "n_same": len(k),
            "lagged_clearly_larger": bool(a > b + 0.1)}


# ---------------------------------------------------------------------------------------------------- vòng 2
def fx_coverage(series: dict, full: pd.DataFrame, cal: pd.DatetimeIndex, start: str = "2020-01-02") -> dict:
    """Độ phủ SBV theo năm từ `start`: (i) phiên có quan sát đúng ngày, (ii) m_fx = 0 (tuổi ≤ ngưỡng), (iii) fx_ret5/20
    khác NaN; fx_ret20 theo hai cách: theo phiên VN (cách đang dùng) và theo quan sát SBV (k bản ghi trước)."""
    T = full.index[full.index >= pd.Timestamp(start)]
    s = series["usdvnd_sbv"].sort_values("obs_date").drop_duplicates("obs_date", keep="last")
    have = set(s["obs_date"])
    obs = s.set_index("obs_date")["value"]
    by_obs20 = np.log(obs / obs.shift(20))
    # cách (ii) đi qua cùng as-of join: giá trị tại quan sát mới nhất khả dụng, NaN nếu m_fx = 1
    od = full.loc[T, "fx_obs_date"]
    alt = pd.Series(by_obs20.reindex(od.values).values, index=T).where(full.loc[T, "m_fx"] == 0)
    df = pd.DataFrame({"exact_day": [d in have for d in T], "m_fx_0": (full.loc[T, "m_fx"] == 0).values,
                       "fx_ret5": full.loc[T, "fx_ret5"].notna().values, "fx_ret20": full.loc[T, "fx_ret20"].notna().values,
                       "fx_ret20_by_obs": alt.notna().values}, index=T)
    yr = df.groupby(df.index.year).mean().mul(100).round(2)
    yr.insert(0, "n_sessions", df.groupby(df.index.year).size())
    tot = df.mean().mul(100).round(2).to_dict()
    return {"start": start, "n_sessions": int(len(T)), "by_year": yr, "total": tot,
            "pass_coverage_98": tot["exact_day"] >= 98.0,
            "pass_ret_95": tot["fx_ret5"] >= 95.0 and tot["fx_ret20"] >= 95.0}


def brent_rule_compare(series: dict, thr: float, T: pd.DatetimeIndex, max_age: int) -> dict:
    """So hai quy tắc làm sạch Brent: số ngày thay, danh sách, tương quan feature (tại lịch phiên VN)."""
    from .asof import asof_join
    from .clean import clean_brent
    y, f = series["brent_yahoo"], series["brent_fred"]
    out = {}
    feats = {}
    for rule in ("v1", "v2"):
        b, log = clean_brent(y, f, thr, rule=rule)
        rep = log[log["replaced"]] if "replaced" in log else log
        out[f"n_replaced_{rule}"] = int(len(rep))
        out[f"dates_{rule}"] = [str(d.date()) for d in rep["obs_date"]]
        d = b.sort_values("obs_date")
        lr = np.log(d["B"] / d["B"].shift(1))
        d = d.assign(brent_ret5=np.log(d["B"] / d["B"].shift(5)), brent_ret20=np.log(d["B"] / d["B"].shift(20)),
                     brent_vol20=lr.rolling(20, min_periods=20).std())
        feats[rule] = asof_join(T, d, ["brent_ret5", "brent_ret20", "brent_vol20"], max_age)
        if rule == "v2":
            out["n_spot_futures_gap"] = int((~log["replaced"]).sum())
            out["gap_dates"] = [str(x.date()) for x in log.loc[~log["replaced"], "obs_date"]]
            out["B_2020_04_21_yahoo_close"] = float(y.set_index("obs_date")["value"].get(pd.Timestamp("2020-04-21"), np.nan))
    for c in ("brent_ret5", "brent_ret20", "brent_vol20"):
        j = pd.concat([feats["v1"][c].rename("a"), feats["v2"][c].rename("b")], axis=1).dropna()
        out[f"corr_{c}"] = float(j["a"].corr(j["b"]))
        out[f"n_diff_{c}"] = int((~np.isclose(j["a"], j["b"], atol=1e-12)).sum())
    return out


def overnight_diagnostic(series: dict, reps: int, seed: int) -> dict:
    """CHỈ ĐỂ BÁO CÁO, KHÔNG PHẢI FEATURE: Spearman(lợi suất S&P ngày Mỹ d, lợi suất VN-Index phiên VN đầu tiên sau d).

    Lợi suất S&P ngày d chỉ biết lúc ~03–04h sáng giờ VN ngày d+1, tức SAU thời điểm quyết định 14:45 ngày d, nên giá trị
    này không được đưa vào feature hay mẫu."""
    from scipy.stats import spearmanr as _sp
    s = series["spx"].sort_values("obs_date").set_index("obs_date")["value"]
    v = series["vnindex"].sort_values("obs_date").set_index("obs_date")["value"]
    rs = np.log(s / s.shift(1)).dropna()
    rv = np.log(v / v.shift(1)).dropna()
    vd = rv.index.values
    pos = np.searchsorted(vd, rs.index.values, side="right")
    ok_ = pos < len(vd)
    d = pd.DataFrame({"spx": rs.values[ok_], "vn_next": rv.values[pos[ok_]]}, index=rs.index[ok_])
    d = d[d.index >= pd.Timestamp("2020-01-01")]
    rho = float(_sp(d["spx"], d["vn_next"]).statistic)
    rng = np.random.default_rng(seed)
    months = d.index.to_period("M").astype(str).values
    uniq = np.unique(months)
    idx = {m: np.flatnonzero(months == m) for m in uniq}
    x, y = d["spx"].values, d["vn_next"].values
    vals = []
    for _ in range(reps):
        ii = np.concatenate([idx[m] for m in rng.choice(uniq, size=len(uniq), replace=True)])
        vals.append(_sp(x[ii], y[ii]).statistic)
    return {"n": int(len(d)), "spearman": rho, "ci_lo": float(np.percentile(vals, 2.5)), "ci_hi": float(np.percentile(vals, 97.5))}


# Độ tin cậy nguồn: "verified" chỉ khi có nguồn độc lập CÙNG đại lượng khớp trong dung sai
SOURCE_TRUST = {
    "fx": ("unverified", "chưa có nguồn độc lập CÙNG định nghĩa tỷ giá trung tâm; đối chiếu chéo với tỷ giá Vietcombank (cross_checked_with=vcb, khác định nghĩa)"),
    "usd": ("unverified", "FRED DTWEXBGS là rổ rộng, khác định nghĩa DXY; chỉ đối chiếu tương quan"),
    "brent": ("unverified", "FRED DCOILBRENTEU là giá giao ngay, khác công cụ BZ=F; chỉ đối chiếu tương quan"),
    "petrol": ("unverified", "single_source: giá đọc trực tiếp từ thông báo gốc MOIT (verified = 1 từng dòng); không có nguồn thứ hai để đối chiếu mẫu, chỉ kiểm tra nhất quán nội tại"),
    "spx": ("verified", "khớp FRED SP500 (đạt có ghi chú: 1 ngày lệch 0,119%)"),
    "vni": ("unverified", "không có nguồn VN-Index độc lập; chỉ đối chiếu với trung bình đều 48 mã"),
}


def feature_status(full: pd.DataFrame, ctx: dict, start: str = "2020-01-02", ready_min: float = 95.0) -> dict:
    """Mỗi feature: ready (phủ ≥ 95% phiên từ `start`), degraded (0 < phủ < 95%), blocked (0%), kèm phủ theo năm và trust."""
    from .features import FEATURE_GROUP
    T = full.index[full.index >= pd.Timestamp(start)]
    yr = T.year
    fx_cov = ctx.get("fx_cov", {})
    petrol_verified = False  # vòng 3: không có nguồn thứ hai cho giá xăng (không dùng VietDataverse) → single_source
    feats, groups = {}, {}
    for c in FEATURES:
        g = FEATURE_GROUP[c]
        nn = full.loc[T, c].notna()
        cov = float(nn.mean() * 100)
        by_year = {int(y): round(float(v) * 100, 2) for y, v in nn.groupby(yr).mean().items()}
        st = "ready" if cov >= ready_min else ("degraded" if cov > 0 else "blocked")
        if g == "fx" and st != "ready":
            vc = ctx["audit"].get("vcb_check") or {}
            why = (f"nguồn fx = {ctx['audit'].get('fx_src', 'sbv')}; cổng SBV thiếu bản ghi (cuối tháng 2019–2024, 25/12/2024–10/06/2025, "
                   f"phủ đúng ngày {fx_cov.get('total', {}).get('exact_day')}%); VCB chưa đạt điều kiện làm nguồn chính "
                   f"(lịch sử ≥ 2 năm: {vc.get('pass_history_2y')}, nhất quán: {vc.get('pass_consistency')}, phủ ≥ 98%: {vc.get('pass_coverage_98')})")
        elif g == "petrol" and st == "blocked":
            why = "chưa đọc được thông báo gốc MOIT nào; không điền số"
        elif g == "petrol":
            first = full.loc[T, c].first_valid_index()
            why = (f"chuỗi từ thông báo gốc MOIT, có giá trị từ {first.date() if first is not None else '—'}; trước đó không có "
                   f"thông báo đọc được nên m_petrol = 1 (không điền 2020–2021)")
        elif st == "ready":
            why = f"phủ {cov:.2f}% phiên từ {start}"
        else:
            why = f"phủ {cov:.2f}% phiên từ {start}"
        trust, trust_why = SOURCE_TRUST[g]
        if g == "petrol" and petrol_verified:
            trust, trust_why = "verified", "mẫu kiểm tra khớp thông báo gốc MOIT"
        fv = nn[nn].index.min() if nn.any() else None
        cov_first = float(nn[nn.index >= fv].mean() * 100) if fv is not None else 0.0
        xc = {"fx": "vcb" if (ctx["audit"].get("vcb_check") or {}).get("by_col") else "single_source", "usd": "fred:DTWEXBGS",
              "brent": "fred:DCOILBRENTEU", "spx": "fred:SP500", "vni": "ew48 (không phải nguồn độc lập)", "petrol": "single_source"}[g]
        feats[c] = {"group": g, "status": st, "reason": why, "coverage_pct": round(cov, 2), "coverage_by_year": by_year,
                    "cross_checked_with": xc,
                    "coverage_since_first_pct": round(cov_first, 2), "first_valid": str(fv.date()) if fv is not None else None,
                    "trust": trust, "trust_reason": trust_why}
    for g in GROUPS:
        sts = [feats[c]["status"] for c in FEATURES if FEATURE_GROUP[c] == g]
        groups[g] = {"status": "blocked" if all(s == "blocked" for s in sts) else ("ready" if all(s == "ready" for s in sts) else "degraded"),
                     "trust": SOURCE_TRUST[g][0] if not (g == "petrol" and petrol_verified) else "verified"}
    return {"coverage_from": start, "ready_threshold_pct": ready_min, "features": feats, "groups": groups}


def use_in_model(status: dict, cfg: dict) -> dict:
    """Chính sách đã chốt (mục 5): fx chỉ vào mô hình khi fx_ret5 và fx_ret20 ≥ 95% phiên; usd/brent/spx/vni khi ready;
    petrol khi có chuỗi và phủ ≥ 95% phiên kể từ kỳ đầu tiên (trước đó có mặt nạ). age/mask chỉ đưa vào với nhóm trong
    `include_age_in_model` (mặc định petrol, fx) và nhóm đó đang được dùng."""
    F = status["features"]
    out = {}
    fx_ok = all(F[c]["coverage_pct"] >= 95.0 for c in ("fx_ret5", "fx_ret20"))
    for c, v in F.items():
        g = v["group"]
        if g == "fx":
            out[c] = fx_ok
        elif g == "petrol":
            out[c] = v["status"] != "blocked" and v["coverage_since_first_pct"] >= 95.0
        else:
            out[c] = v["status"] == "ready"
    inc = cfg.get("include_age_in_model", {"petrol": True, "fx": True})
    groups = sorted({v["group"] for v in F.values()})
    age = {g: bool(inc.get(g, False)) and any(out[c] for c, v in F.items() if v["group"] == g) for g in groups}
    return {"features": out, "age_mask_inputs": age, "impact_features_group_E": False,
            "note": "age và mask của mọi nhóm vẫn được xuất (macro_age.npy, macro_mask.npy, macro_tokens.parquet) để ablation."}


# ------------------------------------------------------------------------------------------------- vòng 3: VCB
STALE_MAX_SESSIONS = 10  # chuỗi tỷ giá ngân hàng không đổi > 10 phiên liên tiếp = "đứng yên kéo dài"


def vcb_consistency(series: dict, T: pd.DatetimeIndex, audit: dict, start: str = "2020-01-02") -> dict:
    """Vòng 3 mục 1: thăm dò + nhất quán SBV–VCB + PIT + độ phủ. Không trộn mức hai nguồn trong một return."""
    raw = audit.get("vcb_raw")
    out = {"available": raw is not None and len(raw) > 0}
    if not out["available"]:
        return out
    ok = raw[raw["ok"]]
    out.update(n_requested=int(len(raw)), n_ok=int(len(ok)), n_empty=int((raw["count"] == 0).sum()),
               n_wrong_date=int((raw["count"].fillna(0) > 0).sum() - len(ok)),
               n_trailing_bytes=int((raw.get("trailing_bytes", pd.Series(0, index=raw.index)).fillna(0) > 0).sum()),
               n_not_json=int(raw["count"].isna().sum()) if "count" in raw else 0,
               empty_by_year={int(y): int(n) for y, n in raw.loc[raw["count"] == 0, "requested"].dt.year.value_counts().sort_index().items()},
               first_ok=str(ok["requested"].min().date()) if len(ok) else None,
               last_empty_before_first_ok=str(raw.loc[(raw["count"] == 0) & (raw["requested"] < ok["requested"].min()), "requested"].max().date())
               if len(ok) and ((raw["count"] == 0) & (raw["requested"] < ok["requested"].min())).any() else None,
               fields=sorted({f for x in raw["fields"].dropna() for f in x}),
               data_fields=sorted({f for x in raw["data_fields"].dropna() for f in x}),
               updated_times=ok["updated_vn"].dt.strftime("%H:%M").value_counts().to_dict(),
               updated_same_day=int((ok["updated_vn"].dt.normalize() == ok["requested"]).sum()))
    out["history_years"] = round((ok["requested"].max() - ok["requested"].min()).days / 365.25, 2) if len(ok) else 0.0
    out["pit_rule"] = ("UpdatedDate luôn 23:00 giờ VN của chính ngày dữ liệu (> 14:45) → coi là bản cuối ngày, chỉ dùng từ phiên t+1 (d < t)")
    s = series["usdvnd_sbv"].set_index("obs_date")["value"]
    Tt = T[T >= pd.Timestamp(start)]
    rows = {}
    for col in ("sell", "transfer"):
        k = f"usdvnd_vcb_{col}"
        if k not in series:
            continue
        v = series[k].set_index("obs_date")["value"]
        cov = float(pd.Index(Tt).isin(v.index).mean() * 100)
        # return ngày trên phiên VN: cả hai nguồn có số ở phiên t và phiên VN liền trước
        j = pd.DataFrame({"sbv": s.reindex(T), "vcb": v.reindex(T)})
        r = np.log(j / j.shift(1)).dropna()
        r = r[r.index >= pd.Timestamp(start)]
        lvl = (j["vcb"] / j["sbv"] - 1).dropna()
        dv = v.reindex(Tt)
        same = (dv.diff() == 0) & dv.notna() & dv.shift(1).notna()
        run, longest = 0, 0
        for x in same.to_numpy():
            run = run + 1 if x else 0
            longest = max(longest, run)
        big = (r["vcb"] - r["sbv"]).abs() > 0.01
        rows[col] = {"coverage_exact_day_pct": round(cov, 2), "n_return_pairs": int(len(r)),
                     "corr_daily_logret": float(r["sbv"].corr(r["vcb"])) if len(r) > 2 else np.nan,
                     "corr_5d_logret_nonoverlap": float(np.log(j / j.shift(5)).iloc[::5].dropna().corr().iloc[0, 1]),
                     "level_dev_mean": float(lvl.mean()), "level_dev_p05": float(lvl.quantile(0.05)),
                     "level_dev_p95": float(lvl.quantile(0.95)), "n_abs_ret_diff_gt_1pct": int(big.sum()),
                     "big_dev_dates": [str(d.date()) for d in r.index[big]][:10],
                     "longest_unchanged_sessions": int(longest)}
    out["by_col"] = rows
    sell = rows.get("sell", {})
    out["pass_history_2y"] = out["history_years"] >= 2
    out["pass_consistency"] = bool(sell and sell["corr_daily_logret"] >= 0.8 and sell["longest_unchanged_sessions"] <= STALE_MAX_SESSIONS)
    out["pass_coverage_98"] = bool(sell and sell["coverage_exact_day_pct"] >= 98.0)
    out["use_vcb_primary"] = bool(out["pass_history_2y"] and out["pass_consistency"] and out["pass_coverage_98"])
    return out


def join_checks(smp: pd.DataFrame, raw: pd.DataFrame, Z: pd.DataFrame, X: np.ndarray, age: np.ndarray, mask: np.ndarray,
                fcols: list[str], inp: dict, max_age: dict, scaler_stats: dict, date_split: pd.Series, train_end: str,
                n: int, seed: int, impact_X: np.ndarray | None = None) -> dict:
    """Vòng 3 mục 5.2: kiểm tra macro_X/age/mask (và macro_impact_X) sau khi ghép vào samples_index.

    - số dòng = số mẫu; thứ tự: dòng i đúng giá trị của ngày samples_index.date[i] (so toàn bộ, NaN = NaN);
    - không NaN trừ nơi mặt nạ ghi thiếu (NaN mà mask = 0 phải bằng 0);
    - chuẩn hóa chỉ fit trên ngày train: mọi ngày fit scaler có mọi mẫu split = train, và ≤ train_end;
    - cắt cụt trên đầu ra cuối: n mẫu ngẫu nhiên, tính lại feature tại t chỉ với quan sát avail_date ≤ t, chuẩn hóa bằng
      cùng scaler, so với đúng dòng của macro_X (float32, phải trùng tuyệt đối)."""
    from .scale import transform
    dates = pd.to_datetime(smp["date"]).dt.normalize()
    res = {"n_samples": int(len(smp)), "X_shape": list(X.shape), "age_shape": list(age.shape), "mask_shape": list(mask.shape)}
    res["pass_rows"] = bool(X.shape[0] == age.shape[0] == mask.shape[0] == len(smp) and X.shape[1] == len(fcols))
    key = "xrow" if "xrow" in smp else "sample_id"  # sample_id là khóa ổn định (hash); vị trí trong X là cột xrow
    res["sample_id_is_row_order"] = bool((smp[key].to_numpy() == np.arange(len(smp))).all()) if key in smp else None
    ref = Z[fcols].reindex(dates).to_numpy(dtype="float32")
    same = (ref == X) | (np.isnan(ref) & np.isnan(X))
    res["n_order_mismatch"] = int((~same).sum())
    res["pass_order"] = res["n_order_mismatch"] == 0 and bool(res["sample_id_is_row_order"] in (True, None))
    nan_x = np.isnan(X)
    res["n_nan"] = int(nan_x.sum())
    res["n_nan_without_mask"] = int((nan_x & (mask == 0)).sum())
    res["n_mask_with_value"] = int((~nan_x & (mask == 1)).sum())  # chỉ báo cáo: giá trị có nhưng nhóm bị mask (quá tuổi)
    res["pass_nan_mask"] = res["n_nan_without_mask"] == 0
    res["nan_pct_by_feature"] = {c: round(float(nan_x[:, k].mean() * 100), 2) for k, c in enumerate(fcols)}
    res["mask_pct_by_feature"] = {c: round(float((mask[:, k] == 1).mean() * 100), 2) for k, c in enumerate(fcols)}
    # Ngày fit scaler phải là ngày train của samples_index
    split_by_date = smp.groupby(dates)["split"].agg(lambda s: ",".join(sorted(set(s))))
    fit_dates = date_split.index[date_split == "train"]
    on_smp = split_by_date.reindex(fit_dates).dropna()
    res["scaler_fit_dates"] = [str(fit_dates.min().date()), str(fit_dates.max().date()), int(len(fit_dates))]
    res["scaler_dates_not_train_in_samples"] = int((on_smp != "train").sum())
    lab_on_smp = date_split.reindex(split_by_date.index)
    res["n_dates_split_label_mismatch"] = int((lab_on_smp.replace("embargo", "none") != split_by_date).sum())
    res["pass_scaler_train_only"] = bool(fit_dates.max() <= pd.Timestamp(train_end) and res["scaler_dates_not_train_in_samples"] == 0)
    # Cắt cụt trên đầu ra cuối
    rng = np.random.default_rng(seed)
    pick = np.sort(rng.choice(len(smp), size=min(n, len(smp)), replace=False))
    keys = _input_frames(inp)
    mism = []
    for i in pick:
        t = dates.iloc[i]
        trunc = dict(inp)
        for k in keys:
            trunc[k] = inp[k][inp[k]["avail_date"] <= t]
        a = compute_features(trunc, [t], max_age)
        z = transform(a[fcols], scaler_stats, fcols).to_numpy(dtype="float32")[0]
        x = X[i]
        bad = ~((z == x) | (np.isnan(z) & np.isnan(x)))
        if bad.any():
            mism += [(int(i), str(t.date()), fcols[k], float(z[k]), float(x[k])) for k in np.flatnonzero(bad)]
    res["trunc_n_samples"] = int(len(pick))
    res["trunc_mismatch"] = mism[:20]
    res["trunc_n_mismatch"] = len(mism)
    res["pass_trunc_final"] = not mism
    if impact_X is not None:
        res["impact_X_shape"] = list(impact_X.shape)
        res["pass_impact_rows"] = bool(impact_X.shape[0] == len(smp))
        res["impact_nan_pct"] = round(float(np.isnan(impact_X).mean() * 100), 2)
    res["pass"] = bool(res["pass_rows"] and res["pass_order"] and res["pass_nan_mask"] and res["pass_scaler_train_only"]
                       and res["pass_trunc_final"] and res.get("pass_impact_rows", True))
    return res
