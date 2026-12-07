"""T-029 ablation head 1 (luật chốt trước: RESULTS.md). Chỉ dev 3 fold, không đọc test.

python run_ablation.py logo   ->  logo_auc.csv, logo_paired.csv, preds/LOGO_<nhóm>_<fold>.parquet
python run_ablation.py leak   ->  leak.csv
"""
import os
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "26_10_2026_Data_method" / "eval_mhqc"))
import run_mhqc_ext as E  # noqa: E402  (đặt FINSTAR_PARQUET + sys.path code laptop)

R, MX = E.R, E.MX
FLOW = {"tech.obi5", "tech.szr5", "tech.fnet5", "tech.fown", "tech.fown_chg20", "tech.m_foreign",
        "trade.foreign_net_share", "trade.foreign_gross_share"}


def groups(cols):
    g = {"PRICE": [c for c in cols if (c == "tab_0" or c.startswith(("tech.", "trade."))) and c not in FLOW],
         "FLOW": [c for c in cols if c in FLOW],
         "NEWS": [c for c in cols if c.startswith("media.") or c in {f"tab_{j}" for j in range(1, 6)}],
         "MACRO": [c for c in cols if c.startswith("macro.")],
         "CAL": [c for c in cols if c.startswith("cal.")],
         "SECTOR": ["sector"]}
    assert sorted(sum(g.values(), [])) == sorted(cols), "nhóm phải phủ đúng mọi cột một lần"
    return g


def setup():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F0 = X.drop(columns=["ticker"])
    sig = pd.read_parquet(R.B.PARQUET, columns=["sigma_idio60"], filters=R.B.NO_TEST)["sigma_idio60"]
    sig.index = meta.index
    return meta, raw, F0, sig


def logo():
    meta, raw, F0, sig = setup()
    L = MX.labels(meta, MX.daily(meta, raw), sig, (1, 2, 3, 4, 5), False)
    y5, dates, ids = meta["label_direction"].to_numpy(), meta["date"].to_numpy(), meta["sample_id"].to_numpy()
    (HERE / "preds").mkdir(exist_ok=True)
    rows, prows = [], []
    for fold in R.B.FOLDS:
        ev = R.B.fold_split(meta, fold)[2]
        base = pd.read_parquet(E.HERE / "preds" / f"MHQc_{fold}.parquet")
        assert base["sample_id"].tolist() == ids[ev].tolist()
        s0 = base["score"].to_numpy()
        a0 = R.auc_s(y5[ev], s0)
        rows.append({"variant": "MHQc", "fold": fold, "AUC": round(a0, 5), "n_drop": 0})
        for gname, cols in groups(list(F0.columns)).items():
            p = HERE / "preds" / f"LOGO_{gname}_{fold}.parquet"
            if p.exists():
                pred_df = pd.read_parquet(p)
                sc = pred_df["score"].to_numpy()
            else:
                F = F0.drop(columns=cols)
                if "sector" not in F:  # rolling luôn khai báo sector là cột phân loại: thay bằng hằng số
                    F = F.assign(sector=pd.Categorical(np.zeros(len(F), int)))
                print(f"== LOGO_{gname} {fold} {F.shape}", flush=True)
                sc = E.mhq(F, L, meta, fold, ev)
                pd.DataFrame({"sample_id": ids[ev], "score": sc}).to_parquet(p, index=False)
            a = R.auc_s(y5[ev], sc)
            lo, hi = R.paired_boot(y5[ev], dates[ev], sc, s0)
            rows.append({"variant": f"-{gname}", "fold": fold, "AUC": round(a, 5), "n_drop": len(cols)})
            prows.append({"drop": gname, "fold": fold, "d_auc": round(a - a0, 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
            print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(HERE / "logo_auc.csv", index=False)
    p = pd.DataFrame(prows)
    p.to_csv(HERE / "logo_paired.csv", index=False)
    print(p.pivot(index="drop", columns="fold", values="d_auc").assign(mean=lambda t: t.mean(1)).sort_values("mean").round(4))


def fit_p(F, y, fit, inner, ev):
    class_counts = np.bincount(y[fit], minlength=3)
    w = len(fit) / (3 * class_counts)
    P = 0
    for s in R.SEEDS:
        d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=["sector"])
        d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
        b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
        seed_pred = b.predict(F.iloc[ev], num_iteration=b.best_iteration)
        P = P + seed_pred / len(R.SEEDS)
    return P


def leak():
    meta, raw, F0, _ = setup()
    y5 = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y5)
    d = MX.daily(meta, raw)
    rx_by_ticker = d.groupby("ticker")["rx"]
    fwd1 = rx_by_ticker.shift(-1).reindex(meta.index)  # lợi suất vượt phiên t+1: THÔNG TIN TƯƠNG LAI (cố ý)
    rng = np.random.default_rng(0)
    rows = []
    for fold in R.B.FOLDS:
        fit, inner, ev = R.B.fold_split(meta, fold)
        perm = rng.permutation(np.concatenate([fit, inner, ev]))
        ev_r, rest = np.sort(perm[:len(ev)]), perm[len(ev):]
        n_rest = len(rest)
        n_in = int(0.1 * n_rest)
        cases = {"OK": (F0, fit, inner, ev),
                 "L1_random": (F0, np.sort(rest[n_in:]), np.sort(rest[:n_in]), ev_r),
                 "L2_future": (F0.assign(**{"leak.fwd1": fwd1.to_numpy()}), fit, inner, ev),
                 "L4_nopurge": (F0, *R.B.fold_split(meta, fold, purge=0))}
        for k, (F, f, i, e) in cases.items():
            P = fit_p(F, y, f, i, e)
            rows.append({"variant": k, "fold": fold, "n_eval": len(e), "AUC": round(R.auc_s(y5[e], P[:, 2] - P[:, 1]), 4),
                         "acc3": round(float((P.argmax(1) == y[e]).mean()), 4)})
            print(rows[-1], flush=True)
    r = pd.DataFrame(rows)
    r.to_csv(HERE / "leak.csv", index=False)
    for m in ("AUC", "acc3"):
        print(r.pivot(index="variant", columns="fold", values=m).assign(mean=lambda t: t.mean(1)).round(4))


if __name__ == "__main__":
    os.sys.stdout.reconfigure(encoding="utf-8")
    {"logo": logo, "leak": leak}[sys.argv[1]]()
