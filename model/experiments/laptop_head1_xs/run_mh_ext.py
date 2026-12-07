"""Mở rộng nhiều kỳ hạn (h = 10, 20) và chuyên gia lợi suất riêng trung tính beta (NHAT_KY_LAPTOP.md §33).

python run_mh_ext.py  ->  results/laptop/head1_xs/{mh_ext.csv, mh_ext_paired.csv} + preds/{MH7,MHR,MH+R}_<fold>.parquet
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_multih as M
import run_xs as R

H_RAW, H_RES = (1, 2, 3, 4, 5, 10, 20), (1, 2, 3, 4, 5)


def daily(meta, raw):
    close = raw["raw_close"].to_numpy()
    ref_price = raw["raw_ref_price"].to_numpy()
    ret = (close / ref_price - 1).clip(-0.2, 0.2)
    d = pd.DataFrame({"ticker": raw["ticker"].to_numpy(), "date": meta["date"].to_numpy(),
                      "r": ret}, index=meta.index)
    r_by_day = d.groupby("date")["r"]
    d["rx"] = 100 * (d["r"] - r_by_day.transform("median"))   # điểm %
    d["m"] = 100 * r_by_day.transform("mean")                 # thị trường: TB đều 48 mã
    d = d.sort_values(["ticker", "date"])
    g = d.groupby("ticker")
    d["r100"] = 100 * d["r"]
    cov = g.apply(lambda x: x["r100"].rolling(60, min_periods=40).cov(x["m"])).reset_index(level=0, drop=True)
    var = g["m"].transform(lambda s: s.rolling(60, min_periods=40).var())
    d["beta"] = (cov / var).reindex(d.index)                                  # PIT: dữ liệu đến hết t
    beta_by_day = d.groupby("date")["beta"]
    d["bdev"] = d["beta"] - beta_by_day.transform("median")
    return d


def labels(meta, d, sigma, hs, resid):
    g = d.groupby("ticker")
    out, crx, cm = {}, 0, 0
    for k in range(1, max(hs) + 1):
        crx = crx + g["rx"].shift(-k)
        cm = cm + g["m"].shift(-k)
        if k in hs:
            ex = (crx - d["bdev"] * cm) if resid else crx
            ex = ex.loc[meta.index]
            ok = ex.notna() & (meta["head1_mask"] == 1)
            day_median = ex.where(ok).groupby(meta["date"]).transform("median")
            ex = ex - day_median   # trừ trung vị cùng ngày của giá trị cộng dồn
            if k == 5 and not resid:
                out[k] = meta["label_direction"].to_numpy()
                continue
            flat_band = M.K * sigma * np.sqrt(k)
            lab = np.select([ex.abs() < flat_band, ex > 0], [-1, 1], 0)
            valid = ex.notna() & sigma.notna()
            out[k] = np.where(valid, lab, -9)
    return out


def fit_score(F, y, fit, inner, ev):
    class_counts = np.bincount(y[fit], minlength=3)
    w = len(fit) / (3 * class_counts)
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=["sector"])
        d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
        b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        seed_pred = b.predict(F.iloc[ev], num_iteration=b.best_iteration)
        P = P + seed_pred / len(R.SEEDS)
    return P[:, 2] - P[:, 1]


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    d = daily(meta, raw)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    sigma = pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index)
    L = {("raw", h): v for h, v in labels(meta, d, sigma, H_RAW, False).items()}
    L |= {("res", h): v for h, v in labels(meta, d, sigma, H_RES, True).items()}
    y5 = meta["label_direction"].to_numpy()
    dates = meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    lock_df = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "limit_lock_t"], filters=R.B.NO_TEST)
    lk = lock_df["limit_lock_t"].to_numpy() == 1
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        de = dates[ev]
        rk = {}
        for (kind, h), yl in L.items():
            ok = yl != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]          # purge theo kỳ hạn
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            y = np.searchsorted(R.B.CLASSES, np.where(ok, yl, -1))
            s_ = fit_score(F, y, fit, inner, ev)
            rk[(kind, h)] = pd.Series(s_).groupby(de).rank(pct=True).to_numpy()
            rows.append({"variant": f"{kind}_H{h}", "fold": fold, "AUC": round(R.auc_s(y5[ev], s_), 5), "n_fit": len(fit), "n_inner": len(inner)})
            print(rows[-1], flush=True)
        sc = {"MH": np.mean([rk[("raw", h)] for h in H_RES], 0),  # MHc: nhãn đã sửa
              "MH7": np.mean([rk[("raw", h)] for h in H_RAW], 0),
              "MHR": np.mean([rk[("res", h)] for h in H_RES], 0)}
        sc["MH+R"] = np.mean([sc["MH"], sc["MHR"]], 0)
        nl = ~lk[ev]
        ev_ids = meta["sample_id"].to_numpy()[ev]
        old_preds = pd.read_parquet(R.OUT / "preds" / f"MH_{fold}.parquet").set_index("sample_id")
        old = old_preds.loc[ev_ids, "score"].to_numpy()
        rows.append({"variant": "MH_s31", "fold": fold, "AUC": round(R.auc_s(y5[ev], old), 5)})
        for k, v in sc.items():
            pd.DataFrame({"sample_id": ev_ids, "score": v}).to_parquet(R.OUT / "preds" / f"X{k}_{fold}.parquet", index=False)
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], v), 5), "AUC_khongkhoa": round(R.auc_s(y5[ev][nl], v[nl]), 5)})
            print(rows[-1], flush=True)
        for k in ("MH7", "MHR", "MH+R"):
            lo, hi = R.paired_boot(y5[ev], de, sc[k], sc["MH"])
            auc_k = R.auc_s(y5[ev], sc[k])
            auc_mh = R.auc_s(y5[ev], sc["MH"])
            prows.append({"variant": k, "vs": "MH", "fold": fold, "d_auc": round(auc_k - auc_mh, 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "mh_ext.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "mh_ext_paired.csv", index=False)
    auc_df = pd.DataFrame(rows)
    t = auc_df.pivot(index="variant", columns="fold", values="AUC")
    t = t[["F2023", "F2024", "Fval"]]
    t["mean"], t["min"] = t.mean(1), t.min(1)
    print(t.round(4).to_string())
    print(p.to_string(index=False))
    print(p.groupby("variant").d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    main()
