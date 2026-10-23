# Tín hiệu "sắp GDKHQ trong 5 phiên tới" chỉ từ tin đã đăng (effective_trade_date <= t). Split train.
# LƯU Ý: bản chạy 23/10 lọc split != "test" nên đã xem cả val (2025) cho đặc trưng này; khi chạy lại chỉ nên dùng train.
import numpy as np, pandas as pd, pyarrow.dataset as ds, warnings; warnings.filterwarnings("ignore")
S = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/Seperate_task/results/laptop/head1_xs/diag_data/"
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"
ev = pd.read_csv(S + "corp_events.csv", parse_dates=["effective_trade_date", "record_date", "ex_rights_date"])
d = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(columns=["ticker","date","split","excess_return_5d","label_direction","head1_mask","raw_close","raw_ref_price","news_n_articles_5s"],
    filter=ds.field("split") != "test").to_pandas()
d["date"] = pd.to_datetime(d.date); d = d.sort_values(["ticker","date"]).reset_index(drop=True)
cal = np.array(sorted(d.date.unique()))
pos = {t: i for i, t in enumerate(cal)}
def prev_session(x):
    i = np.searchsorted(cal, np.datetime64(x)); return cal[max(i - 1, 0)]
ev["ex"] = ev.ex_rights_date.where(ev.ex_rights_date.notna(), ev.record_date.map(lambda x: prev_session(x) if pd.notna(x) else pd.NaT))
ev = ev.dropna(subset=["ex"])
# mỗi sự kiện (ticker, ex): ngày biết sớm nhất + cổ tức cổ phiếu?
E = ev.groupby(["ticker","ex"]).agg(known=("effective_trade_date","min"), stock=("feat_stock_dividend_pct", "max"), cash=("feat_cash_dividend_pct","max")).reset_index()
E["ex"] = E.ex.map(lambda x: cal[min(np.searchsorted(cal, np.datetime64(x)), len(cal)-1)])  # ex rơi vào ngày nghỉ -> phiên kế
# ref-price thực tế để kiểm khớp
d["prev"] = d.groupby("ticker").raw_close.shift(1); d["drop"] = (d.prev - d.raw_ref_price)/d.prev
act = set(map(tuple, d.loc[d["drop"] > 0.002, ["ticker","date"]].values.tolist()))
E["matched"] = [(t, pd.Timestamp(x)) in act or (t, pd.Timestamp(cal[min(pos[x]+1, len(cal)-1)])) in act for t, x in zip(E.ticker, E.ex)]
print("events", len(E), "match real ref drop (±1)", round(E.matched.mean(), 3), "lead days median", (E.ex - E.known).dt.days.median())
print("actual ex-days captured by news events:", round(len(set(zip(E.ticker, E.ex.map(pd.Timestamp))) & act) / len(act), 3))
# đặc trưng PIT: tồn tại sự kiện biết tại t với ex trong (t, t+5 phiên]
d["i"] = d.date.map(pos); feat = np.zeros(len(d), bool); big = np.zeros(len(d), bool)
idx = d.groupby("ticker").groups
for _, e in E.iterrows():
    rows = idx.get(e.ticker);
    if rows is None: continue
    sub = d.loc[rows]; k = pos[e.ex]
    m = (sub.i >= k - 5) & (sub.i < k) & (sub.date >= e.known)
    feat[sub.index[m]] = True
    if (e.stock or 0) > 0: big[sub.index[m]] = True
d["ev5"] = feat; d["ev5_stock"] = big
x = d[d.head1_mask == 1]; x["yr"] = x.date.dt.year
agg = lambda q: pd.Series({"n": len(q), "UP": (q.label_direction == 1).mean(), "DOWN": (q.label_direction == -1).mean(), "med_ex": q.excess_return_5d.median()})
print(x.groupby(["split","ev5"]).apply(agg).round(3))
print(x[x.ev5].groupby("ev5_stock").apply(agg).round(3))
print(x[x.ev5].groupby("yr").apply(agg).round(3))
# Jiang-Li-Wang: ret5 tương đối có tin vs không tin (news_n_articles_5s)
r = x.raw_close/x.raw_ref_price - 1
