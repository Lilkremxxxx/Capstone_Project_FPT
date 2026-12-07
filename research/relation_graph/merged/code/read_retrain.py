"""[PC1 retrain] Đọc kết quả PREREG_RETRAIN.md từ preds đã lưu, giống KG_copy/read_b4.py (auc_s, paired_boot của Nam).
Chạy từ merged/KG_copy với cùng env như run_kg.py -> merged/results_retrain/retrain_summary.csv. Không đọc test."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "KG_copy"))
import kg_features  # noqa: F401  (thêm đường dẫn)
import run_xs as R

M = Path(__file__).resolve().parents[1]
PR, BASE = M / "results_retrain/preds", M / "KG_copy/results/preds"
meta, _ = R.build("A_ob")
y, dates = meta["label_direction"].to_numpy(), meta["date"].to_numpy()
V = {"MHc": BASE / "XMH", "none (PC1)": PR / "MHK_none", "MHK_merged": PR / "MHK_real", "MHK Nam (PC1)": BASE / "MHK_real",
     **{f"C1 seed {s}": PR / f"MHK_C1s{s}" for s in range(1, 6)}, "C2": PR / "MHK_C2", "C3": PR / "MHK_C3",
     "MHL_new (PC1)": PR / "MHL_new", "MHL_alias": PR / "MHL_alias"}
PAIRS = [(k, "MHc") for k in V] + [("MHK_merged", "C2"), ("MHK_merged", "C3"), ("MHK_merged", "MHK Nam (PC1)"), ("MHL_alias", "MHL_new (PC1)")]
rows = []
for fold in R.B.FOLDS:
    ev = R.B.fold_split(meta, fold)[2]
    ids, de = meta["sample_id"].to_numpy()[ev], dates[ev]
    S = {k: pd.read_parquet(f"{p}_{fold}.parquet").set_index("sample_id").loc[ids, "score"].to_numpy() for k, p in V.items()}
    for x, z in PAIRS:
        lo, hi = R.paired_boot(y[ev], de, S[x], S[z])
        a, b = R.auc_s(y[ev], S[x]), R.auc_s(y[ev], S[z])
        rows.append({"variant": x, "fold": fold, "AUC": a, "ref": z, "d": a - b, "lo": lo, "hi": hi})
t = pd.DataFrame(rows)
t.to_csv(M / "results_retrain/retrain_summary.csv", index=False)
p = t[t.ref == "MHc"].pivot(index="variant", columns="fold", values="AUC").loc[list(V)]
d = t[t.ref == "MHc"].pivot(index="variant", columns="fold", values="d").loc[list(V)]
print(p.assign(TB=p.mean(1), dTB=d.mean(1), duong=(d > 0).sum(1)).round(5).to_string())
print(t[t.ref != "MHc"].round(5).to_string(index=False))
