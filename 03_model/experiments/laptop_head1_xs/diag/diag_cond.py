import json, numpy as np, pandas as pd, pyarrow.dataset as ds, warnings; warnings.filterwarnings("ignore")
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"; TOK = R + "Seperate_task/data/token_features_v3_oblag1/"
cols = json.load(open(TOK + "token_spec.json"))["groups"]["tech"]["columns"]; f = ds.field("split") == "train"
d = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(columns=["sample_id","ticker","date","excess_return_5d","forward_return_5d","head1_mask","raw_matched_value","raw_close","raw_ref_price"], filter=f).to_pandas()
d = d.merge(ds.dataset(TOK+"token_features.parquet").to_table(columns=["sample_id","tech"], filter=f).to_pandas(), on="sample_id")
d["date"] = pd.to_datetime(d.date); d = d.sort_values(["ticker","date"]).reset_index(drop=True); A = np.stack(d.tech.to_numpy())
for c in ("ret5","beta60","size","obi5"): d[c] = A[:, cols.index(c)]
g = d.groupby("ticker").raw_matched_value
d["abt"] = np.log(g.transform(lambda s: s.rolling(5).mean())) - np.log(g.transform(lambda s: s.rolling(60).mean()))
d["r1"] = d.raw_close/d.raw_ref_price - 1
mvol = d.groupby("date").r1.median().rolling(20).std()
x = d[d.head1_mask == 1].dropna(subset=["abt"]).copy()
x["mkt_fwd"] = x.groupby("date").forward_return_5d.transform("median")
x["b"] = x.groupby("date").excess_return_5d.rank(pct=True)
def dic(q, c): return q.groupby("date").apply(lambda z: z[c].rank().corr(z.b.rank())).dropna()
# 1) đảo chiều theo tercile khối lượng bất thường (tercile trong ngày)
x["terc"] = x.groupby("date").abt.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=False))
for t in range(3):
    q = x[x.terc == t]; ic = dic(q, "ret5"); print(f"ret5 IC | abn-turnover tercile {t}: {ic.mean():.4f}  t={ic.iloc[::5].mean()/ic.iloc[::5].std()*np.sqrt(len(ic.iloc[::5])):.2f}", ic.groupby(ic.index.year).mean().round(3).to_dict())
# 2) đảo chiều theo biến động thị trường (Nagel)
ic = dic(x, "ret5"); hv = ic.index.map(mvol) > mvol.median()
print("ret5 IC high mkt vol", round(ic[hv].mean(), 4), "low", round(ic[~hv].mean(), 4))
# 3) beta/size: IC theo chiều thị trường 5 phiên tới (không biết lúc t)
for c in ("beta60", "size", "obi5"):
    ic = dic(x, c); up = ic.index.map(x.groupby("date").mkt_fwd.first()) > 0
    print(f"{c}: IC market-up weeks {ic[up].mean():+.3f} (n={up.sum()}), market-down weeks {ic[~up].mean():+.3f}")
print("share of market-up weeks:", round((x.groupby('date').mkt_fwd.first() > 0).mean(), 3))
