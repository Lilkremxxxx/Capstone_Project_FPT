"""Hai model nhị phân UP / DOWN cho mỗi kỳ hạn (NHAT_KY_LAPTOP.md §42), so với MHc; kèm đặc trưng quan trọng của từng bên.

python run_updown.py  ->  results/laptop/head1_xs/{mhb.csv, mhb_paired.csv, mhb_importance.csv} + preds/MHB_<fold>.parquet
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_xs as R

BP = {k: v for k, v in R.PARAMS.items() if k not in ("objective", "num_class")} | {"objective": "binary"}


def fit_bin(F, t, fit, inner, ev, imp=None):
    w = np.where(t == 1, len(t[fit]) / (2 * t[fit].sum()), len(t[fit]) / (2 * (1 - t[fit]).sum()))
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(F.iloc[fit], t[fit], weight=w[fit], categorical_feature=["sector"])
        d_i = lgb.Dataset(F.iloc[inner], t[inner], weight=w[inner], reference=d_f)
        b = lgb.train(BP | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
        if imp is not None:
            g = b.feature_importance("gain", iteration=b.best_iteration)
            imp.append(pd.Series(g / g.sum(), index=F.columns))
    return P


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    d = MX.daily(meta, raw)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    L = MX.labels(meta, d, pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), (1, 2, 3, 4, 5), False)
    y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    rows, prows, imp = [], [], {"UP": [], "DOWN": []}
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        de, ids = dates[ev], meta["sample_id"].to_numpy()[ev]
        rk = []
        for h in range(1, 6):
            ok = L[h] != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            pu = fit_bin(F, (L[h] == 1).astype(int), fit, inner, ev, imp["UP"] if h == 5 else None)
            pdn = fit_bin(F, (L[h] == 0).astype(int), fit, inner, ev, imp["DOWN"] if h == 5 else None)
            s_ = pu - pdn
            rk.append(pd.Series(s_).groupby(de).rank(pct=True).to_numpy())
            rows.append({"variant": f"MHB_H{h}", "fold": fold, "AUC": round(R.auc_s(y5[ev], s_), 5),
                         "AUC_up_only": round(R.auc_s(y5[ev], pu), 5), "AUC_down_only": round(R.auc_s(y5[ev], -pdn), 5)})
            print(rows[-1], flush=True)
        sc = {"MHB": np.mean(rk, 0), "MHc": pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()}
        pd.DataFrame({"sample_id": ids, "score": sc["MHB"]}).to_parquet(R.OUT / "preds" / f"MHB_{fold}.parquet", index=False)
        for k, v in sc.items():
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], v), 5)})
        lo, hi = R.paired_boot(y5[ev], de, sc["MHB"], sc["MHc"])
        prows.append({"variant": "MHB", "vs": "MHc", "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc["MHB"]) - R.auc_s(y5[ev], sc["MHc"]), 5),
                      "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
        print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "mhb.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "mhb_paired.csv", index=False)
    I = pd.DataFrame({k: pd.concat(v, axis=1).mean(1) for k, v in imp.items()})
    I.sort_values("UP", ascending=False).to_csv(R.OUT / "mhb_importance.csv")
    top = {k: I[k].nlargest(15) for k in I}
    print(pd.DataFrame({k: [f"{c} {v:.3f}" for c, v in s.items()] for k, s in top.items()}).to_string())
    print("trùng top 15:", len(set(top["UP"].index) & set(top["DOWN"].index)))
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC")[["F2023", "F2024", "Fval"]]
    t["mean"], t["min"] = t.mean(1), t.min(1)
    print(t.round(4).to_string())
    print(p.to_string(index=False))
    print("TB", round(p.d_auc.mean(), 5), "số fold tốt hơn", int((p.d_auc > 0).sum()))


if __name__ == "__main__":
    main()
