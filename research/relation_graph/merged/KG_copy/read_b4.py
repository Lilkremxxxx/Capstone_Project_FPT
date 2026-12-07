"""Đọc B4 và MHL theo luật §47 / §48 từ preds đã lưu. python KG/read_b4.py -> data/b4_summary.csv"""
import numpy as np
import pandas as pd

import kg_features  # noqa: F401  (thêm đường dẫn)
import run_xs as R

meta, _ = R.build("A_ob")
y, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
sc = {}


def load(tag, fold, ids):
    return pd.read_parquet(R.OUT / "preds" / f"{tag}_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy()


V = {"MHc (da luu)": "XMH", "none (tai lap)": "MHK_none", "real": "MHK_real", "C2 nganh": "MHK_C2", "C3 tuong quan": "MHK_C3", "C4 dong nhac": "MHK_C4",
     **{f"C1 seed {s}": f"MHK_C1s{s}" for s in range(1, 6)}, "L_old": "MHL_old", "L_new": "MHL_new"}
rows = []
for fold in R.B.FOLDS:
    ev = R.B.fold_split(meta, fold)[2]
    ids, de = meta["sample_id"].to_numpy()[ev], dates[ev]
    S = {k: load(t, fold, ids) for k, t in V.items()}
    for k, s in S.items():
        a = R.auc_s(y[ev], s)
        for ref in ("MHc (da luu)", "none (tai lap)"):
            lo, hi = R.paired_boot(y[ev], de, s, S[ref])
            rows.append({"variant": k, "fold": fold, "AUC": a, "ref": ref, "d": a - R.auc_s(y[ev], S[ref]), "lo": lo, "hi": hi})
    for x, z in (("real", "C2 nganh"), ("real", "C3 tuong quan"), ("real", "C4 dong nhac"), ("L_new", "L_old")):
        lo, hi = R.paired_boot(y[ev], de, S[x], S[z])
        rows.append({"variant": x, "fold": fold, "AUC": R.auc_s(y[ev], S[x]), "ref": z, "d": R.auc_s(y[ev], S[x]) - R.auc_s(y[ev], S[z]), "lo": lo, "hi": hi})
t = pd.DataFrame(rows)
t.to_csv("data/b4_summary.csv", index=False)
print(t[t.ref == "MHc (da luu)"].pivot(index="variant", columns="fold", values="AUC").assign(TB=lambda x: x.mean(1)).loc[list(V)].round(4).to_string())
for ref in t.ref.unique():
    z = t[t.ref == ref]
    p = z.pivot(index="variant", columns="fold", values="d")
    print("\nchênh so với", ref)
    print(p.assign(TB=p.mean(1), duong=(p > 0).sum(1)).round(4).to_string())
print("\nKTC ghép cặp (real, L_new, L_old):")
print(t[t.variant.isin(["real", "L_new", "L_old"]) & t.ref.isin(["MHc (da luu)", "none (tai lap)", "L_old"])].round(4).to_string(index=False))
