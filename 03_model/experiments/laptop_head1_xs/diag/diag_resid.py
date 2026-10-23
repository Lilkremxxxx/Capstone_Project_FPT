# Phân rã nhãn: excess = (beta_i - beta_median) * mkt_fwd + residual. beta tự tính 60 phiên tới t (PIT).
import json, numpy as np, pandas as pd, pyarrow.dataset as ds, warnings; warnings.filterwarnings("ignore")
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"; TOK = R + "Seperate_task/data/token_features_v3_oblag1/"
spec = json.load(open(TOK + "token_spec.json"))["groups"]; cols = spec["tech"]["columns"]; f = ds.field("split") == "train"
d = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(columns=["sample_id","ticker","date","excess_return_5d","forward_return_5d","head1_mask","label_direction","raw_close","raw_ref_price"], filter=f).to_pandas()
d = d.merge(ds.dataset(TOK+"token_features.parquet").to_table(columns=["sample_id","tech","trade"], filter=f).to_pandas(), on="sample_id")
d["date"] = pd.to_datetime(d.date); d = d.sort_values(["ticker","date"]).reset_index(drop=True)
d["r1"] = d.raw_close/d.raw_ref_price - 1; d["m1"] = d.groupby("date").r1.transform("median")
g = d.groupby("ticker")
cov = g.apply(lambda q: q.r1.rolling(60, min_periods=40).cov(q.m1)).reset_index(level=0, drop=True)
var = g.m1.transform(lambda s: s.rolling(60, min_periods=40).var())
d["beta"] = (cov / var).clip(-1, 3)
x = d[d.head1_mask == 1].dropna(subset=["beta"]).copy()
x["mkt"] = x.groupby("date").forward_return_5d.transform("median")
x["bdm"] = x.beta - x.groupby("date").beta.transform("median")
x["sys"] = x.bdm * x.mkt
x["resid"] = x.excess_return_5d - x.sys
v = np.var(x.excess_return_5d); print("share of excess variance from (beta-med)*mkt:", round(1 - np.var(x.resid)/v, 3))
print("label agreement if sys removed: frac rows whose sign(excess) flips:", round((np.sign(x.excess_return_5d) != np.sign(x.resid)).mean(), 3))
A = np.stack(x.tech.to_numpy()); T = np.stack(x.trade.to_numpy())
feats = {c: A[:, i] for i, c in enumerate(cols)} | {f"trade.{c}": T[:, i] for i, c in enumerate(spec["trade"]["columns"])}
rows = []
for tgt in ("excess_return_5d", "resid"):
    x["b"] = x.groupby("date")[tgt].rank(pct=True)
    for c in ["obi5","szr5","hit_up5","dist_lo252","size","beta60","mom_120_20","bbw","vol20","rs20","ret5","ma20gap","trade.foreign_net_share"]:
        x["a"] = feats[c]; ic = x.groupby("date").apply(lambda q: q.a.rank().corr(q.b.rank())).dropna()
        by = ic.groupby(ic.index.year).mean(); nn = ic.iloc[::5]
        rows.append({"target": tgt[:6], "feat": c, "IC": round(ic.mean(), 4), "t": round(nn.mean()/nn.std()*np.sqrt(len(nn)), 2),
                     "yr_sd": round(by.std(), 3), **{str(k): round(vv, 3) for k, vv in by.items()}})
pd.set_option("display.width", 220); print(pd.DataFrame(rows).to_string(index=False))
