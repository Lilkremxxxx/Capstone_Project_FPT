"""Cổng chế độ thị trường mềm trên MHc: 2 chuyên gia TĂNG / GIẢM cho mỗi kỳ hạn, trộn theo P(thị trường tăng) (NHAT_KY_LAPTOP.md §36).

python run_regime_gate.py  ->  results/laptop/head1_xs/{regime_gate.csv, regime_gate_paired.csv} + preds/GATE_<fold>.parquet
"""
import lightgbm as lgb
import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_xs as R

GP = dict(objective="binary", num_leaves=7, learning_rate=0.03, min_data_in_leaf=20, feature_fraction=0.8,
          bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1)


def gate_prob(G, up, fit_d, inner_d, ev_d):
    """G: cột cấp ngày (một dòng / ngày), up: chế độ thật -> P(TĂNG) cho ngày eval."""
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(G.loc[fit_d], up.loc[fit_d].astype(int))
        d_i = lgb.Dataset(G.loc[inner_d], up.loc[inner_d].astype(int), reference=d_f)
        b = lgb.train(GP | {"seed": s}, d_f, 2000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        P = P + b.predict(G.loc[ev_d], num_iteration=b.best_iteration) / len(R.SEEDS)
    return pd.Series(P, index=ev_d)


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    R.XS.assert_allowed(F.columns)
    d = MX.daily(meta, raw)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
    assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
    sigma = pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index)
    L = MX.labels(meta, d, sigma, (1, 2, 3, 4, 5), False)
    gcols = [c for c in F.columns if c.startswith(("macro.", "cal."))]
    G = F[gcols].groupby(meta["date"].to_numpy()).first()                     # cột cấp ngày
    assert (F[gcols].groupby(meta["date"].to_numpy()).nunique() <= 1).all().all()
    cal = np.sort(meta["date"].unique())
    m = d.groupby("date")["m"].first().reindex(cal)
    cm = {h: sum(m.shift(-k) for k in range(1, h + 1)) for h in range(1, 6)}  # thị trường cộng dồn t+1..t+h (NaN ở cuối)
    y5 = meta["label_direction"].to_numpy()
    dates = meta["date"].to_numpy()
    pos = meta["date"].map({t: i for i, t in enumerate(cal)}).to_numpy()
    rows, prows = [], []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        ids, de = meta["sample_id"].to_numpy()[ev], dates[ev]
        ev_d = np.unique(de)
        rk = {k: [] for k in ("GATE", "SPLIT50", "ORACLE")}
        for h, yl in L.items():
            ok = yl != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            y = np.searchsorted(R.B.CLASSES, np.where(ok, yl, -1))
            up_d = cm[h] > 0
            up_r = up_d.reindex(dates).to_numpy()
            fit_d, inner_d = np.unique(dates[fit]), np.unique(dates[inner])
            p = gate_prob(G, up_d, fit_d, inner_d, ev_d)
            known = cm[h].reindex(ev_d).notna().to_numpy()
            g_auc = R.auc_s(np.where(up_d.reindex(ev_d).to_numpy()[known], 1, 0), p.to_numpy()[known]) if known.any() else np.nan
            s_up = MX.fit_score(F, y, fit[up_r[fit]], inner[up_r[inner]], ev)
            s_dn = MX.fit_score(F, y, fit[~up_r[fit]], inner[~up_r[inner]], ev)
            r_up = pd.Series(s_up).groupby(de).rank(pct=True).to_numpy()
            r_dn = pd.Series(s_dn).groupby(de).rank(pct=True).to_numpy()
            pg = p.reindex(de).to_numpy()
            po = np.where(cm[h].reindex(de).isna(), 0.5, up_d.reindex(de).astype(float)).astype(float)
            for k, w in (("GATE", pg), ("SPLIT50", 0.5), ("ORACLE", po)):
                rk[k].append(w * r_up + (1 - w) * r_dn)
            rows.append({"variant": f"GATE_H{h}", "fold": fold, "AUC": round(R.auc_s(y5[ev], rk["GATE"][-1]), 5),
                         "AUC_up": round(R.auc_s(y5[ev], s_up), 5), "AUC_dn": round(R.auc_s(y5[ev], s_dn), 5),
                         "gate_auc": round(g_auc, 4), "p_mean": round(float(p.mean()), 3), "up_frac_fit": round(float(up_r[fit].mean()), 3)})
            print(rows[-1], flush=True)
        sc = {k: np.mean(v, 0) for k, v in rk.items()}
        sc["MHc"] = pd.read_parquet(R.OUT / "preds" / f"XMH_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()
        pd.DataFrame({"sample_id": ids, "score": sc["GATE"]}).to_parquet(R.OUT / "preds" / f"GATE_{fold}.parquet", index=False)
        for k in ("GATE", "SPLIT50", "ORACLE", "MHc"):
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], sc[k]), 5)})
        for k, base in (("GATE", "MHc"), ("GATE", "SPLIT50"), ("SPLIT50", "MHc"), ("ORACLE", "MHc")):
            lo, hi = R.paired_boot(y5[ev], de, sc[k], sc[base])
            prows.append({"variant": k, "vs": base, "fold": fold, "d_auc": round(R.auc_s(y5[ev], sc[k]) - R.auc_s(y5[ev], sc[base]), 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
            print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "regime_gate.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(R.OUT / "regime_gate_paired.csv", index=False)
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC")[["F2023", "F2024", "Fval"]]
    t["mean"], t["min"] = t.mean(1), t.min(1)
    print(t.round(4).to_string())
    print(p.to_string(index=False))
    print(p.groupby(["variant", "vs"]).d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    main()
