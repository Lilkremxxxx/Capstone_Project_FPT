"""Đo giá trị thực (vòng 2, mục 3). Chỉ báo cáo; KHÔNG dùng để chọn/loại feature.

Nguyên tắc vòng 2:
  - Mọi AUC/MCC/IC báo theo TỪNG FOLD (2023–2026) kèm trung bình các fold; không gộp điểm số giữa các fold.
  - Mọi biến thể được so trên CÙNG tập dòng test (giao các dòng đủ dữ liệu cho mọi biến thể), có báo số dòng.
  - Kiểm thử bộ đánh giá trước (điểm ngẫu nhiên / hằng số / bằng nhãn); không đạt thì dừng.
  - Placebo ≥ 50 lần; kiểm tra rò rỉ qua mặt nạ (chỉ m_* và age).
  - Mô hình OHLCV chỉ dùng 21 feature thật từ features_z.parquet của pipeline OHLCV; không có thì "chưa đánh giá".
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import matthews_corrcoef, roc_auc_score

from .features import GROUP_FEATURES, GROUPS
from .scale import fit_scaler, transform
from .splits import walk_forward_folds

HGB = dict(max_depth=3, learning_rate=0.05, max_iter=150, min_samples_leaf=200, l2_regularization=5.0, random_state=0)


def market_returns(ohlcv: pd.DataFrame) -> pd.Series:
    """r_mkt = ln(1 + trung bình đều lợi suất đơn của các mã)."""
    r = ohlcv.pivot(index="date", columns="stock_id", values="return")
    return np.log1p(r.mean(axis=1, skipna=True)).rename("r_mkt_ew")


def label_panel(ohlcv: pd.DataFrame, T: pd.DatetimeIndex, horizon: int) -> pd.DataFrame:
    """(date, stock_id, fwd, y, label_end_date); y = 1{ln(adj_close_{t+h}/adj_close_t) > 0}. Không có feature OHLCV."""
    px = ohlcv.pivot(index="date", columns="stock_id", values="adj_close").reindex(T)
    fwd = np.log(px.shift(-horizon) / px)
    long = fwd.stack(future_stack=True).rename("fwd").reset_index()
    long.columns = ["date", "stock_id", "fwd"]
    pos = pd.Series(np.arange(len(T)), index=T)
    p = pos[long["date"]].values + horizon
    long["label_end_date"] = pd.DatetimeIndex(np.where(p < len(T), T.values[np.minimum(p, len(T) - 1)], np.datetime64("NaT")))
    long = long.dropna(subset=["fwd", "label_end_date"]).reset_index(drop=True)
    long["y"] = (long["fwd"] > 0).astype(int)
    return long


# ------------------------------------------------------------------------------------------------ chỉ số cơ bản
def _auc(y, p):
    return float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else np.nan


def _mcc(y, p, thr):
    return float(matthews_corrcoef(y, (np.asarray(p) >= thr).astype(int)))


def _ic_cs(dates, fwd, p) -> float:
    d = pd.DataFrame({"date": dates, "f": fwd, "p": p})
    ics = [spearmanr(g["p"], g["f"]).statistic for _, g in d.groupby("date") if g["p"].nunique() > 1 and len(g) > 5]
    return float(np.nanmean(ics)) if ics else np.nan


def _month_boot(groups: np.ndarray, stat, reps: int, seed: int):
    rng = np.random.default_rng(seed)
    uniq = np.unique(groups)
    idx_by = {g: np.flatnonzero(groups == g) for g in uniq}
    vals = []
    for _ in range(reps):
        ii = np.concatenate([idx_by[g] for g in rng.choice(uniq, size=len(uniq), replace=True)])
        v = stat(ii)
        if v is not None and np.isfinite(v):
            vals.append(v)
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))) if vals else (np.nan, np.nan)


def daily_level(te: pd.DataFrame, p: np.ndarray, T: pd.DatetimeIndex, horizon: int, reps: int, seed: int) -> dict:
    """Chỉ số mức ngày: ngày cách nhau `horizon` phiên (không chồng lấn) trong fold; Spearman giữa điểm dự báo trung bình
    theo ngày và lợi suất `horizon` phiên tới trung bình đều của các mã. CI: bootstrap khối tháng."""
    d = pd.DataFrame({"date": te["date"].values, "p": p, "fwd": te["fwd"].values}).groupby("date").mean()
    dates = d.index
    pos = T.get_indexer(dates)
    keep = (pos - pos[0]) % horizon == 0
    d = d[keep]
    if len(d) < 10 or d["p"].nunique() < 3:
        return {"n_days": int(len(d)), "spearman": np.nan, "ci_lo": np.nan, "ci_hi": np.nan}
    x, y = d["p"].values, d["fwd"].values
    months = d.index.to_period("M").astype(str).values
    lo, hi = _month_boot(months, lambda ii: spearmanr(x[ii], y[ii]).statistic, reps, seed)
    return {"n_days": int(len(d)), "spearman": float(spearmanr(x, y).statistic), "ci_lo": lo, "ci_hi": hi}


def fold_metrics(te: pd.DataFrame, p: np.ndarray, thr: float, T, horizon, reps, seed, with_ci=True) -> dict:
    y = te["y"].values
    r = {"n": int(len(te)), "auc": _auc(y, p), "mcc": _mcc(y, p, thr), "ic_cs": _ic_cs(te["date"].values, te["fwd"].values, p),
         "ic_pooled_in_fold": float(spearmanr(p, te["fwd"].values).statistic) if np.unique(p).size > 1 else np.nan}
    if with_ci:
        months = pd.DatetimeIndex(te["date"]).to_period("M").astype(str).values
        r["auc_ci"] = _month_boot(months, lambda ii: _auc(y[ii], p[ii]), reps, seed)
        r["daily"] = daily_level(te, p, T, horizon, reps, seed)
    return r


# --------------------------------------------------------------------------------------- 3.1 kiểm thử bộ đánh giá
def evaluator_selftest(panel: pd.DataFrame, folds: list[dict], n_random: int = 100, tol: float = 0.01) -> dict:
    """Điểm ngẫu nhiên (n_random seed): AUC gộp và từng fold có trung bình trong 0,5 ± tol; hằng số: AUC 0,5, MCC 0;
    bằng nhãn: AUC 1. Chỉ kiểm tra bộ đánh giá — AUC gộp KHÔNG được dùng để báo kết quả mô hình."""
    te_sets = [panel[panel["date"].isin(f["test_dates"])] for f in folds]
    per_fold = np.zeros((n_random, len(folds)))
    pooled = np.zeros(n_random)
    mcc_rand = np.zeros((n_random, len(folds)))
    for s in range(n_random):
        rng = np.random.default_rng(10_000 + s)
        ps = [rng.random(len(te)) for te in te_sets]
        for k, (te, p) in enumerate(zip(te_sets, ps)):
            per_fold[s, k] = _auc(te["y"].values, p)
            mcc_rand[s, k] = _mcc(te["y"].values, p, 0.5)
        pooled[s] = _auc(np.concatenate([te["y"].values for te in te_sets]), np.concatenate(ps))
    const = [{"auc": _auc(te["y"].values, np.full(len(te), 0.5)), "mcc": _mcc(te["y"].values, np.full(len(te), 0.5), 0.6)}
             for te in te_sets]
    perfect = [_auc(te["y"].values, te["y"].values.astype(float)) for te in te_sets]
    names = [f["name"] for f in folds]
    res = {
        "n_random": n_random,
        "random_auc_mean_by_fold": dict(zip(names, per_fold.mean(axis=0).round(5).tolist())),
        "random_auc_sd_by_fold": dict(zip(names, per_fold.std(axis=0, ddof=1).round(5).tolist())),
        "random_auc_mean_of_fold_means": float(per_fold.mean()),
        "random_auc_pooled_mean": float(pooled.mean()),
        "random_mcc_mean_by_fold": dict(zip(names, mcc_rand.mean(axis=0).round(5).tolist())),
        "constant_by_fold": dict(zip(names, const)),
        "label_auc_by_fold": dict(zip(names, perfect)),
    }
    res["pass_random"] = bool(all(abs(v - 0.5) <= tol for v in res["random_auc_mean_by_fold"].values())
                              and abs(res["random_auc_pooled_mean"] - 0.5) <= tol)
    res["pass_constant"] = bool(all(abs(c["auc"] - 0.5) < 1e-12 and abs(c["mcc"]) < 1e-12 for c in const))
    res["pass_label"] = bool(all(abs(a - 1.0) < 1e-12 for a in perfect))
    res["pass"] = res["pass_random"] and res["pass_constant"] and res["pass_label"]
    return res


# ------------------------------------------------------------------------------------------------ walk-forward
def _block_permute_dates(dates: pd.DatetimeIndex, block: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    blocks = [dates[i:i + block] for i in range(0, len(dates), block)]
    order = rng.permutation(len(blocks))
    src = pd.DatetimeIndex(np.concatenate([blocks[i].values for i in order]))
    return dict(zip(dates, src[:len(dates)]))


def informative(tr: pd.DataFrame, cols: list[str]) -> list[str]:
    """Cột có ≥ 2 giá trị khác nhau (không NaN) trong train; cột hằng/toàn NaN không mang thông tin và làm HGB lỗi."""
    return [c for c in cols if tr[c].nunique(dropna=True) >= 2]


def _fit_predict(tr: pd.DataFrame, te: pd.DataFrame, cols: list[str]) -> np.ndarray:
    m = HistGradientBoostingClassifier(**HGB).fit(tr[cols], tr["y"])
    return m.predict_proba(te[cols])[:, 1]


def ohlcv_fold_z(ohlcv_raw: pd.DataFrame, stats: dict) -> pd.DataFrame:
    """z của 21 feature OHLCV theo đúng công thức pipeline OHLCV (report.apply_scaler): clip [p1, p99] → (x − median)/scale.
    `stats` = scaler.json["folds"][năm] (fit trên train của fold) hoặc ["main"]."""
    Z = ohlcv_raw[["stock_id", "date"]].copy()
    for c, st in stats.items():
        Z[c] = ((ohlcv_raw[c].astype("float64").clip(st["clip_low"], st["clip_high"]) - st["median"]) / st["scale"]).astype("float32")
    return Z


def _paired_delta_ci(months: np.ndarray, y: np.ndarray, pc: np.ndarray, pb: np.ndarray, thr: float, reps: int, seed: int) -> dict:
    """ΔAUC, ΔMCC của (c) so với (b) trên cùng dòng; CI 95% bootstrap khối tháng GHÉP CẶP (cùng chỉ số cho hai mô hình)."""
    d_auc = _auc(y, pc) - _auc(y, pb)
    d_mcc = _mcc(y, pc, thr) - _mcc(y, pb, thr)
    lo_a, hi_a = _month_boot(months, lambda ii: _auc(y[ii], pc[ii]) - _auc(y[ii], pb[ii]), reps, seed)
    lo_m, hi_m = _month_boot(months, lambda ii: _mcc(y[ii], pc[ii], thr) - _mcc(y[ii], pb[ii], thr), reps, seed)
    return {"d_auc": float(d_auc), "d_auc_ci": (lo_a, hi_a), "d_mcc": float(d_mcc), "d_mcc_ci": (lo_m, hi_m),
            "d_auc_ci_excludes_0": bool(lo_a > 0 or hi_a < 0), "d_mcc_ci_excludes_0": bool(lo_m > 0 or hi_m < 0)}


def walk_forward(panel: pd.DataFrame, macro_raw: pd.DataFrame, macro_cols: list[str], T: pd.DatetimeIndex,
                 splits: dict, horizon: int, reps: int, block: int, seed: int, n_placebo: int,
                 group_status: dict, ohlcv_features: pd.DataFrame | None, ohlcv_scaler: dict | None = None,
                 inmodel_cols: list[str] | None = None) -> dict:
    """group_status: nhóm -> 'ready'|'degraded'|'blocked'. Nhóm 'blocked' không có dữ liệu nên không vào điều kiện dòng.

    ohlcv_features: features_raw.parquet của pipeline OHLCV (21 feature thô, khóa stock_id/date); ohlcv_scaler:
    scaler.json của OHLCV. Mỗi fold dùng scaler fit trên train của CHÍNH fold đó (scaler.json["folds"]), không dùng
    features_z (fit trên train chính đến 2024, sẽ lộ thống kê tương lai cho fold 2023/2024)."""
    folds = walk_forward_folds(T, splits, horizon)
    live_groups = [g for g in GROUPS if group_status.get(g) != "blocked"]
    variants = {
        "macro_all": [c for c in macro_cols],
        "macro_no_fx": [c for c in macro_cols if c not in GROUP_FEATURES["fx"]],
        "macro_no_petrol": [c for c in macro_cols if c not in GROUP_FEATURES["petrol"]],
    }
    ocols = []
    if ohlcv_features is not None:
        ocols = [c for c in ohlcv_scaler["main"]]
        variants["ohlcv_only"] = list(ocols)
        variants["ohlcv_macro"] = list(ocols) + list(macro_cols)
        if inmodel_cols is not None:
            variants["ohlcv_macro_inmodel"] = list(ocols) + [c for c in macro_cols if c in inmodel_cols]
    notes = {}
    if "ohlcv_macro_inmodel" in variants:
        notes["ohlcv_macro_inmodel"] = ("biến thể thêm (không có trong đặc tả): OHLCV + chỉ các feature vĩ mô "
                                        "use_in_model = true; ghi là 1 phép thử thêm trong DECISIONS.md")
    if group_status.get("petrol") == "blocked":
        notes["macro_no_petrol"] = "trùng macro_all: nhóm petrol bị chặn (toàn NaN) nên không đóng góp gì"
    ohlcv_note = None
    if ohlcv_features is None:
        ohlcv_note = "chưa đánh giá — thiếu out/features_z.parquet của pipeline OHLCV (cấm thay bằng feature tạm)"
    # Điều kiện "đủ dữ liệu" cho MỌI biến thể: nhãn xác định + mọi nhóm không bị chặn có quan sát hợp lệ (m_g = 0)
    ok_dates = macro_raw.index[(macro_raw[[f"m_{g}" for g in live_groups]] == 0).all(axis=1)]
    mask_cols = [f"m_{g}" for g in GROUPS] + [f"{g}_age_days" for g in GROUPS]
    res = {"folds": [], "variants": {k: v for k, v in variants.items()}, "variant_notes": notes, "ohlcv_note": ohlcv_note,
           "row_rule": f"nhãn xác định và m_g = 0 với mọi nhóm {live_groups} (nhóm bị chặn bỏ qua)", "n_placebo": n_placebo}
    for f in folds:
        tr_dates, te_dates = f["train_dates"], f["test_dates"]
        stats = fit_scaler(macro_raw, tr_dates, macro_cols)
        Z = transform(macro_raw, stats, macro_cols)
        P = panel.merge(Z, left_on="date", right_index=True, how="left")
        P = P.merge(macro_raw[mask_cols], left_on="date", right_index=True, how="left")
        if ocols:
            Zo = ohlcv_fold_z(ohlcv_features, ohlcv_scaler["folds"][str(f["test_year"])])
            P = P.merge(Zo, on=["stock_id", "date"], how="left", validate="one_to_one")
        tr_all = P[P["date"].isin(tr_dates) & (P["label_end_date"] < te_dates[0])]
        te_all = P[P["date"].isin(te_dates)]
        tr = tr_all[tr_all["date"].isin(ok_dates)]
        te = te_all[te_all["date"].isin(ok_dates)].reset_index(drop=True)
        thr = float(tr["y"].mean())
        fr = {"name": f["name"], "n_train": int(len(tr)), "n_test_common": int(len(te)), "n_test_all_labelled": int(len(te_all)),
              "n_test_dates_common": int(te["date"].nunique()), "train_last_date": str(tr["date"].max().date()),
              "test_first_date": str(te["date"].min().date()), "base_rate_train": thr, "base_rate_test": float(te["y"].mean()),
              "models": {}}
        for key, cols in variants.items():
            usable = informative(tr, cols)
            p = _fit_predict(tr, te, usable)
            fr["models"][key] = fold_metrics(te, p, thr, T, horizon, reps, seed) | {
                "n_features_used": len(usable), "dropped_uninformative": sorted(set(cols) - set(usable))}
            if key == "macro_all":
                p_real = p
                cols_real = usable
        # Placebo: hoán vị ngày của feature vĩ mô trong train theo khối `block` phiên, n_placebo seed
        tr_dates_u = pd.DatetimeIndex(sorted(tr["date"].unique()))
        pl = []
        for s in range(n_placebo):
            mp = _block_permute_dates(tr_dates_u, block, seed + 1000 * f["test_year"] + s)
            Zp = Z.reindex(pd.DatetimeIndex(tr["date"].map(mp))).set_axis(tr.index)
            tr_pl = tr.copy()
            tr_pl[cols_real] = Zp[cols_real].values
            pl.append(_auc(te["y"].values, _fit_predict(tr_pl, te, cols_real)))
        pl = np.array(pl)
        real = fr["models"]["macro_all"]["auc"]
        if ocols:
            # (c) so với (b): Δ trên cùng dòng, CI ghép cặp; placebo của phần vĩ mô trong (c) (giữ nguyên OHLCV)
            months = pd.DatetimeIndex(te["date"]).to_period("M").astype(str).values
            yv = te["y"].values
            pb = _fit_predict(tr, te, informative(tr, variants["ohlcv_only"]))
            cols_c = informative(tr, variants["ohlcv_macro"])
            pc = _fit_predict(tr, te, cols_c)
            fr["delta_c_vs_b"] = _paired_delta_ci(months, yv, pc, pb, thr, reps, seed)
            if "ohlcv_macro_inmodel" in variants:
                pci = _fit_predict(tr, te, informative(tr, variants["ohlcv_macro_inmodel"]))
                fr["delta_inmodel_vs_b"] = _paired_delta_ci(months, yv, pci, pb, thr, reps, seed)
            mac_c = [c for c in cols_c if c in macro_cols]
            plc = []
            for s_ in range(n_placebo):
                mp = _block_permute_dates(tr_dates_u, block, seed + 1000 * f["test_year"] + s_)
                Zp = Z.reindex(pd.DatetimeIndex(tr["date"].map(mp))).set_axis(tr.index)
                tr_pl = tr.copy()
                tr_pl[mac_c] = Zp[mac_c].values
                plc.append(_auc(yv, _fit_predict(tr_pl, te, cols_c)))
            plc = np.array(plc)
            rc = fr["models"]["ohlcv_macro"]["auc"]
            fr["placebo_c"] = {"auc_mean": float(plc.mean()), "auc_sd": float(plc.std(ddof=1)), "auc_min": float(plc.min()),
                               "auc_max": float(plc.max()), "real_auc": rc, "real_percentile": float((plc < rc).mean() * 100),
                               "auc_b": fr["models"]["ohlcv_only"]["auc"], "values": plc.round(5).tolist()}
        fr["placebo"] = {"auc_mean": float(pl.mean()), "auc_sd": float(pl.std(ddof=1)), "auc_min": float(pl.min()),
                         "auc_max": float(pl.max()), "real_auc": real, "real_percentile": float((pl < real).mean() * 100),
                         "values": pl.round(5).tolist()}
        # Rò rỉ qua mặt nạ: chỉ m_* và age, trên mọi dòng có nhãn của fold (không lọc theo mặt nạ)
        mcols = informative(tr_all, mask_cols)
        pm = _fit_predict(tr_all, te_all, mcols)
        fr["mask_only"] = {"n_test": int(len(te_all)), "auc": _auc(te_all["y"].values, pm), "cols": mcols,
                           "auc_ci": _month_boot(pd.DatetimeIndex(te_all["date"]).to_period("M").astype(str).values,
                                                 (lambda yy, pp: (lambda ii: _auc(yy[ii], pp[ii])))(te_all["y"].values, pm), reps, seed)}
        # Phân rã: mô hình chỉ một cột mặt nạ/tuổi, để biết cột nào mang thông tin lịch
        fr["mask_only"]["by_col"] = {c: _auc(te_all["y"].values, _fit_predict(tr_all, te_all, [c])) for c in mcols}
        res["folds"].append(fr)
    keys = list(variants)
    res["fold_mean"] = {k: {m: float(np.nanmean([fr["models"][k][m] for fr in res["folds"]])) for m in ("auc", "mcc", "ic_pooled_in_fold")}
                        for k in keys}
    for k in keys:
        res["fold_mean"][k]["daily_spearman"] = float(np.nanmean([fr["models"][k]["daily"]["spearman"] for fr in res["folds"]]))
    res["placebo_mean_auc"] = float(np.mean([fr["placebo"]["auc_mean"] for fr in res["folds"]]))
    res["placebo_ok"] = abs(res["placebo_mean_auc"] - 0.5) <= 0.01
    res["mask_mean_auc"] = float(np.mean([fr["mask_only"]["auc"] for fr in res["folds"]]))
    res["mask_ok"] = all(abs(fr["mask_only"]["auc"] - 0.5) <= 0.02 for fr in res["folds"])
    res["leak_alarm_auc_gt_0.58"] = any(fr["models"]["macro_all"]["auc"] > 0.58 for fr in res["folds"])
    if ocols:
        res["delta_c_vs_b_mean"] = {k: float(np.mean([fr["delta_c_vs_b"][k] for fr in res["folds"]])) for k in ("d_auc", "d_mcc")}
        res["n_folds_d_auc_ci_excludes_0"] = int(sum(fr["delta_c_vs_b"]["d_auc_ci_excludes_0"] for fr in res["folds"]))
        res["placebo_c_mean_auc"] = float(np.mean([fr["placebo_c"]["auc_mean"] for fr in res["folds"]]))
    return res


# ---------------------------------------------------------------------------------- Spearman chuỗi thời gian
def ts_spearman(feat: pd.DataFrame, cols: list[str], r_mkt: pd.Series, horizon: int, reps: int, seed: int) -> pd.DataFrame:
    T = feat.index
    fwd = r_mkt.reindex(T).rolling(horizon).sum().shift(-horizon)
    rows = []
    sub_dates = T[::horizon]
    for c in cols:
        d = pd.DataFrame({"x": feat.loc[sub_dates, c].astype("float64"), "y": fwd.loc[sub_dates]}).dropna()
        if len(d) < 30 or d["x"].nunique() < 3:
            rows.append({"feature": c, "n": len(d), "spearman": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "ci_excludes_0": None})
            continue
        rho = spearmanr(d["x"], d["y"]).statistic
        months = d.index.to_period("M").astype(str).values
        x, y = d["x"].values, d["y"].values
        lo, hi = _month_boot(months, lambda ii: spearmanr(x[ii], y[ii]).statistic, reps, seed)
        rows.append({"feature": c, "n": len(d), "spearman": float(rho), "ci_lo": lo, "ci_hi": hi,
                     "ci_excludes_0": bool(lo > 0 or hi < 0)})
    return pd.DataFrame(rows)


def alarm_diagnostic(panel: pd.DataFrame, macro_raw: pd.DataFrame, macro_cols: list[str], T: pd.DatetimeIndex, splits: dict,
                     horizon: int, test_year: int, group_status: dict) -> dict:
    """Khi AUC chỉ-vĩ-mô > 0,58 ở một fold: chẩn đoán (không đổi mô hình/ngưỡng). Dựng lại đúng fold đó với cùng tập dòng,
    rồi đo AUC khi bỏ từng tháng, khi bỏ/giữ từng nhóm, trần AUC nếu chỉ biết tỷ lệ tăng của ngày, và Spearman mức ngày."""
    f = [x for x in walk_forward_folds(T, splits, horizon) if x["test_year"] == test_year][0]
    live = [g for g in GROUPS if group_status.get(g) != "blocked"]
    ok_dates = macro_raw.index[(macro_raw[[f"m_{g}" for g in live]] == 0).all(axis=1)]
    Z = transform(macro_raw, fit_scaler(macro_raw, f["train_dates"], macro_cols), macro_cols)
    P = panel.merge(Z, left_on="date", right_index=True)
    tr = P[P["date"].isin(f["train_dates"]) & (P["label_end_date"] < f["test_dates"][0]) & P["date"].isin(ok_dates)]
    te = P[P["date"].isin(f["test_dates"]) & P["date"].isin(ok_dates)].reset_index(drop=True)
    cols = informative(tr, macro_cols)
    p = _fit_predict(tr, te, cols)
    m = te["date"].dt.to_period("M").astype(str).to_numpy()
    y = te["y"].to_numpy()
    loo = {k: _auc(y[m != k], p[m != k]) for k in sorted(set(m))}
    drop = {g: _auc(y, _fit_predict(tr, te, [c for c in cols if c not in GROUP_FEATURES[g]])) for g in GROUPS}
    only = {g: _auc(y, _fit_predict(tr, te, [c for c in cols if c in GROUP_FEATURES[g]]))
            for g in GROUPS if any(c in GROUP_FEATURES[g] for c in cols)}
    dd = pd.DataFrame({"date": te["date"], "p": p, "y": y}).groupby("date").mean()
    return {"fold": f"wf{test_year}", "auc": _auc(y, p), "n_test": int(len(te)), "n_days": int(te["date"].nunique()),
            "auc_leave_one_month_out_min": float(min(loo.values())), "auc_leave_one_month_out_max": float(max(loo.values())),
            "auc_drop_group": drop, "auc_only_group": only,
            "auc_ceiling_date_level": _auc(y, te.groupby("date")["y"].transform("mean").to_numpy()),
            "spearman_daily_score_vs_up_rate": float(dd["p"].corr(dd["y"], method="spearman"))}
