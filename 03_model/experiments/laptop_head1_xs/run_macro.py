"""Cách xử lý cột chung macro (NHAT_KY_LAPTOP.md §16): M0 thô, M1 bỏ, M2 gọn, M3 chỉ tương tác, M4 trộn ngày, M5 điều chuẩn mạnh.
Hai nền: A_ob đầy đủ ("full") và A_ob bỏ ticker ("noticker"). Cùng LightGBM/fold/seed như run_xs.

python run_macro.py  ->  results/laptop/head1_xs/{macro.csv, macro_paired.csv}
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_xs as R

COMPACT = ["macro.vni_ret20", "macro.vni_vol20", "macro.vni_dd252", "macro.policy_refi_rate"]
STOCK = ["tech.beta60", "tech.size", "tech.vol20", "tech.mom_120_20", "tech.ret5", "tech.dist_lo252"]
MKT = ["macro.vni_ret20", "macro.vni_vol20", "macro.vni_dd252"]


def variant(X, dates, name):
    macro = [c for c in X if c.startswith("macro.")]
    base = X.drop(columns=macro)
    if name == "M0" or name == "M5":
        return X
    if name == "M1":
        return base
    if name == "M2":
        return pd.concat([base, X[COMPACT]], axis=1)
    if name == "M3":
        inter = {f"x.{s.split('.')[1]}*{m.split('.')[1]}": X[s] * X[m] for s in STOCK for m in MKT}
        return pd.concat([base, pd.DataFrame(inter, index=X.index)], axis=1)
    if name == "M4":
        days = np.sort(np.unique(dates))
        perm = dict(zip(days, np.random.default_rng(0).permutation(days)))
        day_macro = X[macro].groupby(dates).first()
        shuffled = day_macro.reindex([perm[d] for d in dates]).to_numpy()
        return pd.concat([base, pd.DataFrame(shuffled, columns=macro, index=X.index)], axis=1)
    raise ValueError(name)


def main():
    meta, X0 = R.build("A_ob")
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    rows, prows, preds = [], [], {}
    for basename, Xb in (("full", X0), ("noticker", X0.drop(columns=["ticker"]))):
        for name in ("M0", "M1", "M2", "M3", "M4", "M5"):
            F = variant(Xb, dates, name)
            R.XS.assert_allowed(F.columns)
            cat = [c for c in ("ticker", "sector") if c in F]
            prm = R.PARAMS | ({"min_data_in_leaf": 1000} if name == "M5" else {})
            for fold in R.B.FOLDS:
                fit, inner, ev = R.B.fold_split(meta, fold)
                w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
                P = 0
                for s in R.SEEDS:
                    d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=cat)
                    d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
                    b = lgb.train(prm | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
                    P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(R.SEEDS)
                sc = P[:, 2] - P[:, 1]
                preds[(basename, name, fold)] = sc
                r = R.B.score(y_lab[ev], P, sc, dates[ev], exc[ev])
                rows.append({"base": basename, "variant": name, "fold": fold, "n_feat": F.shape[1],
                             **{k: round(v, 5) for k, v in r.items() if k in ("AUC_UPDOWN", "IC", "MCC", "logloss")}})
                if name != "M0":
                    sa = preds[(basename, "M0", fold)]
                    lo, hi = R.paired_boot(y_lab[ev], dates[ev], sc, sa)
                    prows.append({"base": basename, "variant": name, "fold": fold,
                                  "d_auc": round(r["AUC_UPDOWN"] - R.auc_s(y_lab[ev], sa), 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
                print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "macro.csv", index=False)
    pd.DataFrame(prows).to_csv(R.OUT / "macro_paired.csv", index=False)
    t = pd.DataFrame(rows).pivot_table(index=["base", "variant"], columns="fold", values="AUC_UPDOWN")
    t["mean"] = t.mean(1)
    p = pd.DataFrame(prows).groupby(["base", "variant"]).d_auc.agg(mean_d="mean", n_better=lambda x: int((x > 0).sum()))
    print(t.join(p).round(4).to_string())


if __name__ == "__main__":
    main()
