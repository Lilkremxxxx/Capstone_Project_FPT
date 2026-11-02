"""Lọc đặc trưng bằng null importance (NHAT_KY_LAPTOP.md §18). Chọn chỉ trên fit + inner của từng fold, rồi chấm.

python run_select.py  ->  results/laptop/head1_xs/{select.csv, select_paired.csv, select_features.csv}
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_xs as R

N_NULL = 20


def fit_models(F, y, fit, inner, cat, seeds=R.SEEDS, rounds=None):
    w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
    out = []
    for s in seeds:
        d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=cat)
        if rounds is None:
            d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
            b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        else:
            b = lgb.train(R.PARAMS | {"seed": s}, d_f, rounds)
        out.append(b)
    return out


def gain(models, cols):
    return pd.Series(np.mean([m.feature_importance("gain") for m in models], axis=0), index=cols)


def shuffle_within_date(y, dates, rng):
    out = y.copy()
    for ix in pd.Series(np.arange(len(y))).groupby(dates).groups.values():
        ix = np.asarray(ix)
        out[ix] = y[rng.permutation(ix)]
    return out


def main():
    meta, X = R.build("A_ob")
    F0 = X.drop(columns=["ticker"])
    cols = list(F0.columns)
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    rows, prows, keep_log = [], [], []
    for fold in R.B.FOLDS:
        fit, inner, ev = R.B.fold_split(meta, fold)
        real = fit_models(F0, y, fit, inner, ["sector"])
        g_real = gain(real, cols)
        rounds = int(np.median([m.best_iteration for m in real])) or 1
        rng = np.random.default_rng(0)
        nulls = []
        for k in range(N_NULL):
            ys = y.copy()
            ys[fit] = shuffle_within_date(y[fit], dates[fit], rng)
            nulls.append(gain(fit_models(F0, ys, fit, inner, ["sector"], seeds=[k], rounds=rounds), cols))
        N = pd.concat(nulls, axis=1)
        keep = {"N90": [c for c in cols if g_real[c] > N.loc[c].quantile(0.9)],
                "K20": list((g_real / (N.mean(1) + 1e-9)).sort_values(ascending=False).index[:20])}
        for c in cols:
            keep_log.append({"fold": fold, "feature": c, "gain_real": g_real[c], "gain_null_p90": N.loc[c].quantile(0.9),
                             "N90": c in keep["N90"], "K20": c in keep["K20"]})
        print(f"{fold}: rounds {rounds}, N90 giữ {len(keep['N90'])}, K20 {len(keep['K20'])}", flush=True)
        variants = {"S_nt": cols, **keep}
        sc = {}
        for name, use in variants.items():
            F = F0[use]
            cat = ["sector"] if "sector" in use else []
            ms = fit_models(F, y, fit, inner, cat)
            P = np.mean([m.predict(F.iloc[ev], num_iteration=m.best_iteration) for m in ms], axis=0)
            sc[name] = P[:, 2] - P[:, 1]
            R.B.write_preds(meta, ev, P, sc[name], R.OUT / "preds" / f"SEL_{name}_{fold}.parquet")
            r = R.B.score(y_lab[ev], P, sc[name], dates[ev], exc[ev])
            m = y_lab[ev] != -1
            rows.append({"variant": name, "fold": fold, "n_feat": len(use),
                         **{k: round(r[k], 5) for k in ("AUC_UPDOWN", "IC", "MCC", "logloss")},
                         "hit": round(float(((sc[name][m] > 0) == (y_lab[ev][m] == 1)).mean()), 4)})
            print(rows[-1], flush=True)
            if name != "S_nt":
                lo, hi = R.paired_boot(y_lab[ev], dates[ev], sc[name], sc["S_nt"])
                prows.append({"variant": name, "fold": fold, "d_auc": round(r["AUC_UPDOWN"] - R.auc_s(y_lab[ev], sc["S_nt"]), 5),
                              "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    pd.DataFrame(rows).to_csv(R.OUT / "select.csv", index=False)
    pd.DataFrame(prows).to_csv(R.OUT / "select_paired.csv", index=False)
    K = pd.DataFrame(keep_log)
    K.to_csv(R.OUT / "select_features.csv", index=False)
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC_UPDOWN")[["F2023", "F2024", "Fval"]]
    t["mean"] = t.mean(1)
    h = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="hit")[["F2023", "F2024", "Fval"]]
    t["hit_mean"], t["hit_min"] = h.mean(1), h.min(1)
    p = pd.DataFrame(prows).groupby("variant").d_auc.agg(mean_d="mean", n_better=lambda x: int((x > 0).sum()))
    print(t.join(p).round(4).to_string())
    for v in ("N90", "K20"):
        n = K[K[v]].groupby("feature").size()
        print(v, "giữ ở cả 3 fold:", sorted(n[n == 3].index))


if __name__ == "__main__":
    main()
