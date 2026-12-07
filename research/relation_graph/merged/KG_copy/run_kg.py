"""B4: MHK = MHc + cột đồ thị, và các đối chứng (NHAT_KY §47, §47b, §47h). Khung run_sector/run_mh_ext: 5 kỳ hạn, 3 fold dev, 5 seed.

python KG/run_kg.py real C1:1 ... C4   -> results/laptop/head1_xs/{mhk.csv, mhk_paired.csv} (nối dòng) + preds/MHK_<đồ thị>_<fold>.parquet
Không đọc test. Baseline MHc = preds XMH_<fold>.parquet đã có (§33).
"""
import sys

import numpy as np
import pandas as pd

import kg_features as K

MX, R = K.MX, K.R
E = K.env()
meta, F = E["meta"], E["F"]
sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"], filters=R.B.NO_TEST)
assert sig["sample_id"].tolist() == meta["sample_id"].tolist()
L = MX.labels(meta, E["d"], pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index), (1, 2, 3, 4, 5), False)
y5, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
OUT = K.KG.parent / "results_retrain"  # [PC1 retrain] was K.KG / "results" ([PC1 copy fix] of R.OUT); keeps the Nam-graph reproduction untouched
(OUT / "preds").mkdir(parents=True, exist_ok=True)  # [PC1 retrain]
for graph in sys.argv[1:]:
    S = K.block(E, graph)
    tag = graph.replace(":", "s")
    FS = pd.concat([F, S], axis=1)
    R.XS.assert_allowed(FS.columns)
    rows, prows = [], []
    print(graph, "độ phủ TB cột kg:", round(float(S.notna().mean().mean()), 3) if S.shape[1] else 0, flush=True)
    for fold in R.B.FOLDS:
        fit0, inner0, ev = R.B.fold_split(meta, fold)
        de, ids = dates[ev], meta["sample_id"].to_numpy()[ev]
        rk = []
        for h in range(1, 6):
            ok = L[h] != -9
            fit = fit0[ok[fit0] & (pos[fit0] + h < pos[inner0].min())]
            inner = inner0[ok[inner0] & (pos[inner0] + h < pos[ev].min())]
            y = np.searchsorted(R.B.CLASSES, np.where(ok, L[h], -1))
            rk.append(pd.Series(MX.fit_score(FS, y, fit, inner, ev)).groupby(de).rank(pct=True).to_numpy())
        s = np.mean(rk, 0)
        base = pd.read_parquet(K.KG / "results/preds" / f"XMH_{fold}.parquet")  # [PC1 retrain] MHc preds stay in KG_copy/results
        base = base.set_index("sample_id").loc[ids, "score"].to_numpy()
        pd.DataFrame({"sample_id": ids, "score": s}).to_parquet(OUT / "preds" / f"MHK_{tag}_{fold}.parquet", index=False)
        a, b = R.auc_s(y5[ev], s), R.auc_s(y5[ev], base)
        lo, hi = R.paired_boot(y5[ev], de, s, base)
        rows.append({"graph": graph, "fold": fold, "AUC": round(a, 5), "AUC_MHc": round(b, 5)})
        prows.append({"graph": graph, "fold": fold, "d_auc": round(a - b, 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
        print(graph, fold, "xong", flush=True)
    for name, r in (("mhk.csv", rows), ("mhk_paired.csv", prows)):
        f = OUT / name
        pd.DataFrame(r).to_csv(f, mode="a", header=not f.exists(), index=False)
