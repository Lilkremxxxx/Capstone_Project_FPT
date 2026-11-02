"""Markdown tables for README: mean +- sd over seeds per head x encoder x variant x fold, vs LightGBM v4."""
import pandas as pd

import bakeoff as B

LGBM = {"F2023": (0.064, 0.578), "F2024": (0.018, 0.522), "Fval": (0.029, 0.518)}
df = pd.read_csv(B.OUT / "summary.csv")
df["seed"] = df["seed"].astype(str)
ok = df[(df["status"] == "ok") & df["seed"].isin(["0", "1", "2"])]
print(f"runs: {len(df[df['seed'].isin(['0','1','2'])])}, ok {len(ok)}, fail {(df['status'] != 'ok').sum()}\n")


def ms(s, f):
    return f"{s.mean():{f}} ± {s.std(ddof=1):.3f}" if len(s) > 1 else f"{s.mean():{f}}"


for metric, f in (("AUC_UPDOWN", ".3f"), ("MCC", "+.3f"), ("IC", "+.3f"), ("logloss", ".3f")):
    g = ok.groupby(["head", "encoder", "variant", "fold"])[metric].apply(lambda s: ms(s, f)).unstack("fold")
    m3 = ok.groupby(["head", "encoder", "variant", "fold"])[metric].mean().groupby(["head", "encoder", "variant"]).mean()
    g["mean 3 fold"] = m3.map(lambda v: f"{v:{f}}")
    g = g.reset_index()
    if metric in ("AUC_UPDOWN", "MCC"):
        k = 1 if metric == "AUC_UPDOWN" else 0
        base = {"head": "LightGBM v4", "encoder": "", "variant": "(token gốc)",
                **{fo: f"{LGBM[fo][k]:{f}}" for fo in B.FOLDS},
                "mean 3 fold": f"{sum(v[k] for v in LGBM.values()) / 3:{f}}"}
        g = pd.concat([g, pd.DataFrame([base])])
    print(f"### {metric}\n")
    print(g.to_markdown(index=False))
    print()
ens = df[df["seed"].isin(["ens5", "ens5T"])]
if len(ens):
    print("### top-2, trung bình 5 seed\n")
    print(ens[["head", "encoder", "variant", "fold", "seed", "temperature", "MCC", "AUC_UPDOWN", "IC", "logloss",
               "inner_logloss"]].sort_values(["head", "encoder", "variant", "seed", "fold"])
          .to_markdown(index=False, floatfmt=".4f"))
