# Động lượng nhân tố: lợi suất gần đây của nhân tố (tương quan hạng exposure vs lợi suất ngày, trung bình W phiên tới t)
# nhân với hạng exposure của mã. Chỉ dùng dữ liệu <= t. Split train.
import json, numpy as np, pandas as pd, pyarrow.dataset as ds, warnings; warnings.filterwarnings("ignore")
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"; TOK = R + "Seperate_task/data/token_features_v3_oblag1/"
spec = json.load(open(TOK + "token_spec.json"))["groups"]; cols = spec["tech"]["columns"]; f = ds.field("split") == "train"
d = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(columns=["sample_id","ticker","date","excess_return_5d","head1_mask","raw_close","raw_ref_price"], filter=f).to_pandas()
d = d.merge(ds.dataset(TOK+"token_features.parquet").to_table(columns=["sample_id","tech"], filter=f).to_pandas(), on="sample_id")
d["date"] = pd.to_datetime(d.date); A = np.stack(d.tech.to_numpy())
d["r1"] = d.raw_close / d.raw_ref_price - 1
d["r1_rk"] = d.groupby("date").r1.rank(pct=True) - 0.5
out = []
for c in ["size","beta60","dist_lo252","mom_120_20","vol20","obi5","szr5"]:
    d["e"] = d.assign(v=A[:, cols.index(c)]).groupby("date").v.rank(pct=True) - 0.5
    # exposure phải là của hôm trước để "lợi suất nhân tố ngày t" không tự tương quan cơ học
    d["e_prev"] = d.sort_values("date").groupby("ticker").e.shift(1)
    fr = d.dropna(subset=["e_prev"]).groupby("date").apply(lambda q: q.e_prev.corr(q.r1_rk)).sort_index()
    for W in (20, 60):
        fm = fr.rolling(W, min_periods=W).mean()          # đến hết t
        x = d[d.head1_mask == 1].copy(); x["fm"] = x.date.map(fm); x["feat"] = x.e * x.fm
        x = x.dropna(subset=["feat"]); x["a"] = x.groupby("date").feat.rank(pct=True); x["b"] = x.groupby("date").excess_return_5d.rank(pct=True)
        daily = x.groupby("date").apply(lambda q: q.a.corr(q.b)).dropna()
        nn = daily.iloc[::5]; base = x.groupby("date").apply(lambda q: q.e.corr(q.b)).dropna()
        out.append({"factor": c, "W": W, "IC_plain": round(base.mean(), 4), "IC_factor_mom": round(daily.mean(), 4),
                    "t": round(nn.mean()/nn.std()*np.sqrt(len(nn)), 2), **{str(k): round(v, 3) for k, v in daily.groupby(daily.index.year).mean().items()}})
    # tự tương quan lợi suất nhân tố 5 phiên không chồng
    f5 = fr.rolling(5).sum().iloc[::5]; print(c, "autocorr factor 5d ret (non-overlap):", round(f5.autocorr(1), 3), " 20d->next5:", round(pd.concat([fr.rolling(20).mean(), fr.rolling(5).sum().shift(-5)], axis=1).iloc[::5].corr().iloc[0,1], 3))
pd.set_option("display.width", 200); print(pd.DataFrame(out).to_string(index=False))
