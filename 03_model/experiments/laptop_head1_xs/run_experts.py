"""Bậc 1 §44: chuyên gia nhẹ theo nguồn dữ liệu, dự báo ngoài mẫu theo năm (F2021..F2024, Fval).

python run_experts.py  ->  results/laptop/head1_xs/{experts.csv, experts.log} + preds/EXP_<chuyên gia>_<fold>.parquet
                           (sample_id, s1..s5 = hạng trong ngày theo kỳ hạn, score = TB 5 hạng)
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import ev_features as EV
import run_mh_ext as MX
import run_tone as T
import run_xs as R

FOLDS = ["F2021", "F2022", "F2023", "F2024", "Fval"]
FLOW = ["tech.obi5", "tech.szr5", "tech.fnet5", "tech.fown", "tech.fown_chg20", "tech.m_foreign",
        "trade.foreign_net_share", "trade.foreign_gross_share"]
SEEDS3 = range(3)


def groups(F, extra):
    c = list(F.columns)
    return {
        "PRICE": [x for x in c if x.startswith("tab_") or (x.startswith("tech.") and x not in FLOW)]
                 + ["trade.close_vs_ref", "trade.range_vs_ref", "trade.body_vs_ref", "trade.log_matched_value"],
        "FLOW": FLOW,
        "NEWS": [x for x in c if x.startswith("media.")] + [x for x in extra if x.startswith("tone.")],
        "EVENT": [x for x in extra if x.startswith("ev.")],
        "MKT": [x for x in c if x.startswith(("macro.", "cal."))] + ["tech.beta60", "tech.size"],
        "FULL": [x for x in c if x != "sector"],
    }


def fit_score(F, y, fit, inner, ev, seeds):
    w = len(fit) / (3 * np.bincount(y[fit], minlength=3))
    P = 0
    for s in seeds:
        d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=["sector"])
        d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
        b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        P = P + b.predict(F.iloc[ev], num_iteration=b.best_iteration) / len(seeds)
    return P[:, 2] - P[:, 1]


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    extra = pd.concat([T.tone_block(meta, raw), EV.ev_block(raw, EV.load_events())], axis=1)
    A = pd.concat([F, extra], axis=1)
    R.XS.assert_allowed(A.columns)
    G = groups(F, extra.columns)
    print({k: len(v) for k, v in G.items()}, flush=True)
    d = MX.daily(meta, raw)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    L = MX.labels(meta, d, pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), (1, 2, 3, 4, 5), False)
    y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    rows = []
    for fold in FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        de, ids = dates[ev], meta["sample_id"].to_numpy()[ev]
        print(R.B.describe(meta, (fit0, inner0, ev), fold), flush=True)
        for name, cols in G.items():
            out = R.OUT / "preds" / f"EXP_{name}_{fold}.parquet"
            if name == "FULL" and fold in ("F2023", "F2024", "Fval"):
                s = pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()
                pd.DataFrame({"sample_id": ids, "score": s}).to_parquet(out, index=False)
                rows.append({"expert": name, "fold": fold, "AUC": round(R.auc_s(y5[ev], s), 5), "n_feat": len(cols), "note": "XMH"})
                continue
            Fe = A[cols + ["sector"]]
            res = {"sample_id": ids}
            for h in range(1, 6):
                ok = L[h] != -9
                fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
                inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
                y = np.searchsorted(R.B.CLASSES, np.where(ok, L[h], -1))
                s_ = fit_score(Fe, y, fit, inner, ev, R.SEEDS if name == "FULL" else SEEDS3)
                res[f"s{h}"] = pd.Series(s_).groupby(de).rank(pct=True).to_numpy()
            res = pd.DataFrame(res)
            res["score"] = res[[f"s{h}" for h in range(1, 6)]].mean(1)
            res.to_parquet(out, index=False)
            rows.append({"expert": name, "fold": fold, "AUC": round(R.auc_s(y5[ev], res["score"].to_numpy()), 5), "n_feat": len(cols)})
            print(rows[-1], flush=True)
    t = pd.DataFrame(rows)
    t.to_csv(R.OUT / "experts.csv", index=False)
    print(t.pivot(index="expert", columns="fold", values="AUC")[FOLDS].round(4).to_string())


if __name__ == "__main__":
    main()
