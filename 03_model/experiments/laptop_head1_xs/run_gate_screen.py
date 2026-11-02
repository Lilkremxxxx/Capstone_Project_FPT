"""Bước a §37: sàng lọc cổng chế độ thị trường v2, chỉ chấm trên ngày inner (NHAT_KY_LAPTOP.md §37).

python run_gate_screen.py  ->  results/laptop/head1_xs/{gate_screen.csv, gate_screen.log}
"""
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import run_mh_ext as MX
import run_regime_gate as RG
import run_xs as R

SRC = ["tech.ma20gap", "tech.fnet5", "trade.foreign_net_share", "trade.log_matched_value", "tech.volratio", "tech.rs20"]
ES_FRAC = 0.15


def market_block(meta, F, d, lock):
    """17 cột cấp ngày (bộ M), chỉ dữ liệu đến hết t; lim_* lùi 1 phiên."""
    R.XS.assert_allowed(SRC)
    k = meta["date"].to_numpy()
    x = pd.DataFrame({"r": d["r"].loc[meta.index].to_numpy(), "ma": (F["tech.ma20gap"] > 0).astype(float).where(F["tech.ma20gap"].notna()).to_numpy(),
                      "lu": lock & (d["r"].loc[meta.index].to_numpy() > 0), "ld": lock & (d["r"].loc[meta.index].to_numpy() < 0)}
                     | {c: F[c].to_numpy() for c in SRC[1:]})
    g = x.groupby(k)
    G = pd.DataFrame({"br1": g["r"].apply(lambda s: (s > 0).mean()), "ma20": g["ma"].mean(), "m1": g["r"].mean(),
                      "disp1": g["r"].std(), "fnet": g["tech.fnet5"].mean(), "fshare": g["trade.foreign_net_share"].mean(),
                      "lv": g["trade.log_matched_value"].mean(), "volr": g["tech.volratio"].mean(), "rs20": g["tech.rs20"].mean(),
                      "lim_up1": g["lu"].mean().shift(1), "lim_dn1": g["ld"].mean().shift(1)}).sort_index()
    G["br5"], G["br20"] = G["br1"].rolling(5).mean(), G["br1"].rolling(20).mean()
    G["m5"], G["m20"], G["mvol20"] = G["m1"].rolling(5).sum(), G["m1"].rolling(20).sum(), G["m1"].rolling(20).std()
    G["disp5"] = G["disp1"].rolling(5).mean()
    G["liq"] = G["lv"] - G["lv"].rolling(20).mean()
    return G.drop(columns="lv")


def lgb_prob(G, y, tr_d, es_d, sc_d):
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(G.loc[tr_d], y.loc[tr_d].astype(int))
        d_e = lgb.Dataset(G.loc[es_d], y.loc[es_d].astype(int), reference=d_f)
        b = lgb.train(RG.GP | {"seed": s}, d_f, 2000, valid_sets=[d_e], callbacks=[lgb.early_stopping(100, verbose=False)])
        P = P + b.predict(G.loc[sc_d], num_iteration=b.best_iteration) / len(R.SEEDS)
    return P


def lr_prob(G, y, tr_d, sc_d):
    A = G.loc[tr_d]
    med = A.median()
    A = A.fillna(med)
    mu, sd = A.mean(), A.std().replace(0, 1)
    m = LogisticRegression(C=1.0, max_iter=2000).fit((A - mu) / sd, y.loc[tr_d].astype(int))
    return m.predict_proba((G.loc[sc_d].fillna(med) - mu) / sd)[:, 1]


def boot_auc(y, p, n=1000, seed=0):
    from sklearn.metrics import roc_auc_score
    blk = np.arange(len(y)) // 5
    idx = [np.flatnonzero(blk == b) for b in range(blk.max() + 1)]
    rng, v = np.random.default_rng(seed), []
    for _ in range(n):
        ii = np.concatenate([idx[b] for b in rng.integers(0, len(idx), len(idx))])
        if 0 < y[ii].sum() < len(ii):
            v.append(roc_auc_score(y[ii], p[ii]))
    return float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))


def pit_check(meta, F, d, lock, full, n=4):
    days = np.sort(meta["date"].unique())
    for D in np.random.default_rng(0).choice(days[60:], n, replace=False):
        keep = (meta["date"] <= D).to_numpy()
        part = market_block(meta[keep], F[keep], d.loc[meta.index[keep]], lock[keep])
        assert np.allclose(part.loc[D].to_numpy(float), full.loc[D].to_numpy(float), equal_nan=True), f"PIT lỗi {D}"
    print("PIT ok", flush=True)


def main():
    from sklearn.metrics import roc_auc_score
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    d = MX.daily(meta, raw)
    lk = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "limit_lock_t"], filters=R.B.NO_TEST)
    assert lk["sample_id"].tolist() == meta["sample_id"].tolist()
    lock = lk["limit_lock_t"].to_numpy() == 1
    Mk = market_block(meta, F, d, lock)
    pit_check(meta, F, d, lock, Mk)
    old = [c for c in F.columns if c.startswith(("macro.", "cal."))]
    O = F[old].groupby(meta["date"].to_numpy()).first().sort_index()
    sets = {"M": Mk, "MM": pd.concat([Mk, O], axis=1), "OLD": O}
    print({k: v.shape for k, v in sets.items()}, flush=True)
    cal = np.sort(meta["date"].unique())
    pos = pd.Series(np.arange(len(cal)), index=cal)
    m = d.groupby("date")["m"].first().reindex(cal)
    rows = []
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        fd0, id0 = np.unique(meta["date"].to_numpy()[fit0]), np.unique(meta["date"].to_numpy()[inner0])
        ev_first = pos[meta["date"].to_numpy()[ev].min()]
        for h in range(1, 6):
            cm = sum(m.shift(-k) for k in range(1, h + 1))
            up = cm > 0
            fd = fd0[(pos[fd0] + h < pos[id0.min()]).to_numpy() & cm.reindex(fd0).notna().to_numpy()]
            idd = id0[(pos[id0] + h < ev_first).to_numpy()]
            es0 = fd[int(len(fd) * (1 - ES_FRAC))]
            tr = fd[(pos[fd] + h < pos[es0]).to_numpy()]
            es = fd[fd >= es0]
            yi = up.loc[idd].to_numpy().astype(int)
            for sname, G in sets.items():
                for mname in ("LGB", "LR"):
                    if sname == "OLD" and mname == "LR":
                        continue
                    p = lgb_prob(G, up, tr, es, idd) if mname == "LGB" else lr_prob(G, up, fd, idd)
                    lo, hi = boot_auc(yi, p)
                    rows.append({"cand": f"{mname}_{sname}", "fold": fold, "h": h, "auc_inner": round(roc_auc_score(yi, p), 4),
                                 "ci_lo": round(lo, 3), "ci_hi": round(hi, 3), "p_mean": round(float(p.mean()), 3),
                                 "up_frac_inner": round(float(yi.mean()), 3), "n_inner": len(idd), "n_train": len(tr)})
                    print(rows[-1], flush=True)
    t = pd.DataFrame(rows)
    t.to_csv(R.OUT / "gate_screen.csv", index=False)
    s = t.groupby("cand").agg(mean=("auc_inner", "mean"), min=("auc_inner", "min"), n_ge60=("auc_inner", lambda x: int((x >= 0.60).sum())))
    print(t.pivot_table(index=["cand", "h"], columns="fold", values="auc_inner").round(3).to_string())
    print(s.round(4).to_string())
    ok = s[(s.n_ge60 == 15) & (s.index != "LGB_OLD")]
    print("ĐẠT bước a:", ok.sort_values("mean").index[-1] if len(ok) else "KHÔNG ứng viên nào")


if __name__ == "__main__":
    main()
