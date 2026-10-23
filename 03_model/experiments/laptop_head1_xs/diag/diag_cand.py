# Ứng viên đặc trưng mới dựng từ raw_* (chỉ dữ liệu <= t), IC hạng trong ngày, chỉ split train.
import json, numpy as np, pandas as pd, pyarrow.dataset as ds, warnings; warnings.filterwarnings("ignore")
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"
TOK = R + "Seperate_task/data/token_features_v3_oblag1/"
f = ds.field("split") == "train"
d = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(columns=["sample_id","ticker","date","excess_return_5d","head1_mask",
    "raw_open","raw_high","raw_low","raw_close","raw_ref_price","raw_volume","raw_matched_value"], filter=f).to_pandas()
d = d.merge(ds.dataset(TOK+"token_features.parquet").to_table(columns=["sample_id","sector_id"], filter=f).to_pandas(), on="sample_id")
d["date"] = pd.to_datetime(d.date); d = d.sort_values(["ticker","date"]).reset_index(drop=True)
r = d.raw_close/d.raw_ref_price - 1                      # đã điều chỉnh quyền vì ref_price điều chỉnh ở ngày GDKHQ
on = d.raw_open/d.raw_ref_price - 1; intra = d.raw_close/d.raw_open - 1
d["r1"] = r; g = d.groupby("ticker")
roll = lambda s, w, fn="sum": getattr(s.groupby(d.ticker).rolling(w, min_periods=w), fn)().reset_index(level=0, drop=True)
mkt = d.groupby("date").r1.transform("median")
F = {}
F["ret1_dm"] = r - mkt
F["ret5_dm"] = roll(r, 5) - roll(mkt, 5)
F["ret20_dm"] = roll(r, 20) - roll(mkt, 20)
F["overnight5"] = roll(on, 5); F["intraday5"] = roll(intra, 5)
F["overnight20"] = roll(on, 20); F["intraday20"] = roll(intra, 20)
F["max20"] = roll(r, 20, "max"); F["min20"] = roll(r, 20, "min")
F["ivol20_dm"] = roll(r - mkt, 20, "std")
F["absvol"] = np.log(d.raw_matched_value + 1) - np.log(roll(d.raw_matched_value, 20, "mean") + 1)
F["absvol5"] = np.log(roll(d.raw_matched_value, 5, "mean") + 1) - np.log(roll(d.raw_matched_value, 60, "mean") + 1)
F["close_loc"] = (d.raw_close - d.raw_low) / (d.raw_high - d.raw_low).replace(0, np.nan)
F["limit_up_hit20"] = roll((r > 0.065).astype(float), 20); F["limit_dn_hit20"] = roll((r < -0.065).astype(float), 20)
# ngành: lợi suất 5/20 phiên trung vị ngành trừ trung vị thị trường (gồm cả mã — 47 mã, ngành nhỏ)
d["r5"] = roll(r, 5); d["r20"] = roll(r, 20)
F["sec_ret5"] = d.groupby(["date","sector_id"]).r5.transform("median") - d.groupby("date").r5.transform("median")
F["sec_ret20"] = d.groupby(["date","sector_id"]).r20.transform("median") - d.groupby("date").r20.transform("median")
F["ret5_secdm"] = d.r5 - d.groupby(["date","sector_id"]).r5.transform("median")
F["rev5_x_absvol"] = F["ret5_dm"] * F["absvol5"]
X = pd.DataFrame(F); X["date"] = d.date; X["y"] = d.excess_return_5d; X["year"] = d.date.dt.year
X = X[d.head1_mask.values == 1]
yr = X.groupby("date").y.rank(pct=True); out = []
days = np.array(sorted(X.date.unique()))[::5]
for c in F:
    a = X.groupby("date")[c].rank(pct=True)
    tmp = pd.DataFrame({"d": X.date, "a": a, "b": yr, "yr": X.year}).dropna()
    daily = tmp.groupby("d").apply(lambda q: q.a.corr(q.b)).dropna()
    nn = daily[daily.index.isin(days)]
    by = daily.groupby(daily.index.year).mean()
    out.append({"feat": c, "IC": round(daily.mean(), 4), "t_nonov": round(nn.mean()/nn.std()*np.sqrt(len(nn)), 2),
                **{str(k): round(v, 3) for k, v in by.items()}})
pd.set_option("display.width", 220); print(pd.DataFrame(out).sort_values("t_nonov", key=abs, ascending=False).to_string(index=False))
print("sectors/day:", d.groupby("date").sector_id.nunique().median(), "tickers/sector:", d.groupby(["date","sector_id"]).size().median())
