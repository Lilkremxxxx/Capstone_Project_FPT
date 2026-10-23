import re, numpy as np, pandas as pd, pyarrow.dataset as ds, warnings; warnings.filterwarnings("ignore")
# Sửa 23/10: DOWN = label_direction 0 (bản đầu lấy nhầm -1 = FLAT).
S = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/Seperate_task/results/laptop/head1_xs/diag_data/"
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"
d = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(columns=["ticker","date","excess_return_5d","label_direction","head1_mask"], filter=ds.field("split") == "train").to_pandas()
d["date"] = pd.to_datetime(d.date); d = d.sort_values(["ticker","date"]).reset_index(drop=True)
n = pd.read_csv(S + "insider_titles.csv", parse_dates=["effective_trade_date"]); t = n.title.str.lower()
n["kind"] = np.select([t.str.contains("quỹ") & t.str.contains("mua"), t.str.contains("quỹ") & t.str.contains("bán"),
                       t.str.contains(r"đăng k[ýí] mua"), t.str.contains(r"đăng k[ýí] bán")], ["buyback","treasury_sell","reg_buy","reg_sell"], "other")
print(n.kind.value_counts().to_dict())
cal = np.array(sorted(d.date.unique())); pos = {x: i for i, x in enumerate(cal)}; d["i"] = d.date.map(pos)
for k in ["buyback","treasury_sell","reg_buy","reg_sell"]:
    m = np.zeros(len(d), bool); grp = d.groupby("ticker").groups
    for _, e in n[n.kind == k].iterrows():
        j = np.searchsorted(cal, np.datetime64(e.effective_trade_date))
        if e.ticker not in grp or j >= len(cal): continue
        sub = d.loc[grp[e.ticker]]; mm = (sub.i >= j) & (sub.i < j + 5)   # biết từ phiên hiệu lực, giữ 5 phiên
        m[sub.index[mm]] = True
    x = d[d.head1_mask == 1]; mk = m[x.index]
    q = x[mk]; print(f"{k}: rows {mk.sum()} UP {(q.label_direction==1).mean():.3f} DOWN {(q.label_direction==0).mean():.3f} med_ex {q.excess_return_5d.median():+.3f} | base UP {(x.label_direction==1).mean():.3f} DOWN {(x.label_direction==0).mean():.3f}",
          q.groupby(q.date.dt.year).label_direction.apply(lambda s: round((s==1).mean()-(s==0).mean(), 2)).to_dict())
o = pd.read_csv(S + "ohlcv_deal_value.csv", parse_dates=["date"]).sort_values(["ticker","date"])
o["pt"] = o.deal_value / (o.deal_value + o.matched_value); o["pt5"] = o.groupby("ticker").pt.transform(lambda s: s.rolling(5).mean())
o["pt_lag"] = o.groupby("ticker").pt5.shift(0)   # thoả thuận cuối ngày t: biết sau đóng cửa -> dùng t-1
o["pt_lag1"] = o.groupby("ticker").pt5.shift(1)
x = d[d.head1_mask == 1].merge(o[["ticker","date","pt_lag1"]], on=["ticker","date"], how="left").dropna(subset=["pt_lag1"])
x["b"] = x.groupby("date").excess_return_5d.rank(pct=True)
ic = x.groupby("date").apply(lambda z: z.pt_lag1.corr(z.b, method="spearman")).dropna(); nn = ic.iloc[::5]
print(f"put-through share 5d (lag1) IC {ic.mean():+.4f} t={nn.mean()/nn.std()*np.sqrt(len(nn)):.2f}", ic.groupby(ic.index.year).mean().round(3).to_dict())
