"""Bậc 2 §44: bộ kết hợp trên dự báo ngoài mẫu của các chuyên gia (EQ, EQ5, META_LR, META_GBM), so với MHc và EQ.

python run_stack.py  ->  results/laptop/head1_xs/{stack.csv, stack_paired.csv, stack_corr.csv} + preds/STACK_<biến thể>_<fold>.parquet
"""
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import run_experts as E
import run_xs as R

EXPERTS = ["PRICE", "FLOW", "NEWS", "EVENT", "MKT", "FULL"]
CTX = ["macro.vni_ret20", "macro.vni_vol20", "macro.vni_dd252", "cal.days_since_quarter_end", "cal.days_from_tet", "tech.size", "tech.beta60"]
MP = dict(objective="multiclass", num_class=3, num_leaves=7, learning_rate=0.03, min_data_in_leaf=200, feature_fraction=0.8,
          bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1, num_threads=16)
PURGE, FRAC = 5, 0.1


def oof(meta):
    """sample_id -> điểm 6 chuyên gia, chỉ dòng chấm của 5 fold năm."""
    parts = []
    for fold in E.FOLDS:
        ev = R.B.fold_split(meta, fold)[2]
        ids = meta["sample_id"].to_numpy()[ev]
        df = pd.DataFrame({"row": ev, "fold": fold}, index=ids)
        for e in EXPERTS:
            p = pd.read_parquet(R.OUT / "preds" / f"EXP_{e}_{fold}.parquet").set_index("sample_id")
            df[e] = p.loc[ids, "score"].to_numpy()
        parts.append(df)
    return pd.concat(parts)


def main():
    meta, X = R.build("A_ob")
    y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
    cal = np.sort(meta["date"].unique())
    pos = np.searchsorted(cal, dates)
    O = oof(meta)
    corr = O[EXPERTS].corr(method="spearman").round(3)
    corr.to_csv(R.OUT / "stack_corr.csv")
    print(corr.to_string(), flush=True)
    rows, prows = [], []
    for k, fold in enumerate(E.FOLDS):
        for e in EXPERTS:
            o = O[O.fold == fold]
            rows.append({"variant": e, "fold": fold, "AUC": round(R.auc_s(y5[o.row], o[e].to_numpy()), 5)})
    for fold in ("F2023", "F2024", "Fval"):
        ev_o = O[O.fold == fold]
        ev = ev_o["row"].to_numpy()
        first = pos[ev].min()
        tr_o = O[(O.fold < fold if fold != "Fval" else O.fold.isin(["F2021", "F2022", "F2023", "F2024"]))]
        tr_o = tr_o[tr_o.fold.isin(["F2021", "F2022", "F2023", "F2024"])]
        tr_o = tr_o[pos[tr_o["row"].to_numpy()] < first - PURGE]
        tr = tr_o["row"].to_numpy()
        de = dates[ev]
        sc = {"MHc": ev_o["FULL"].to_numpy(), "EQ": ev_o[EXPERTS].mean(1).to_numpy(),
              "EQ5": ev_o[EXPERTS[:-1]].mean(1).to_numpy()}
        yt = np.searchsorted(R.B.CLASSES, y5[tr])
        Z = tr_o[EXPERTS].to_numpy()
        mu, sd = Z.mean(0), Z.std(0)
        lr = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit((Z - mu) / sd, yt)
        P = lr.predict_proba((ev_o[EXPERTS].to_numpy() - mu) / sd)
        sc["META_LR"] = P[:, 2] - P[:, 1]
        M = pd.concat([pd.DataFrame(O[EXPERTS].to_numpy(), columns=EXPERTS, index=O["row"].to_numpy()).loc[np.r_[tr, ev]],
                       X.iloc[np.r_[tr, ev]][CTX + ["sector"]].set_axis(np.r_[tr, ev])], axis=1)
        Mt, Me = M.loc[tr], M.loc[ev]
        td = np.sort(np.unique(dates[tr]))
        n_in = int(np.ceil(FRAC * len(td)))
        fit_m = dates[tr] < td[-n_in - PURGE]
        in_m = dates[tr] >= td[-n_in]
        w = len(yt) / (3 * np.bincount(yt, minlength=3))
        Pg, iters = 0, []
        for s in R.SEEDS:
            d_f = lgb.Dataset(Mt[fit_m], yt[fit_m], weight=w[yt[fit_m]], categorical_feature=["sector"])
            d_i = lgb.Dataset(Mt[in_m], yt[in_m], weight=w[yt[in_m]], reference=d_f)
            b = lgb.train(MP | {"seed": s}, d_f, 2000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
            Pg = Pg + b.predict(Me, num_iteration=b.best_iteration) / len(R.SEEDS)
            iters.append(b.best_iteration)
        sc["META_GBM"] = Pg[:, 2] - Pg[:, 1]
        print(fold, "dòng học", len(tr), "dòng chấm", len(ev), "LR coef UP−DOWN", np.round(lr.coef_[2] - lr.coef_[1], 3), "GBM iters", iters, flush=True)
        for k_, v in sc.items():
            pd.DataFrame({"sample_id": ev_o.index, "score": v}).to_parquet(R.OUT / "preds" / f"STACK_{k_}_{fold}.parquet", index=False)
            if k_ != "MHc":
                rows.append({"variant": k_, "fold": fold, "AUC": round(R.auc_s(y5[ev], v), 5)})
        for k_, base in (("EQ", "MHc"), ("EQ5", "MHc"), ("META_LR", "MHc"), ("META_GBM", "MHc"), ("META_LR", "EQ"), ("META_GBM", "EQ")):
            lo, hi = R.paired_boot(y5[ev], de, sc[k_], sc[base])
            prows.append({"variant": k_, "vs": base, "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc[k_]) - R.auc_s(y5[ev], sc[base]), 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
    t = pd.DataFrame(rows)
    t.to_csv(R.OUT / "stack.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "stack_paired.csv", index=False)
    pv = t.pivot(index="variant", columns="fold", values="AUC")[E.FOLDS]
    pv["TB_dev"] = pv[["F2023", "F2024", "Fval"]].mean(1)
    print(pv.round(4).to_string())
    print(p.to_string(index=False))
    print(p.groupby(["variant", "vs"]).d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())).round(5))


if __name__ == "__main__":
    main()
