# Chẩn đoán trước khi làm đặc trưng mặt cắt ngang: chỉ split train, head1_mask=1.
import json, numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.dataset as ds
R = "/home/zafkiel/Workspace/CapstoneProject/New_method_training/"
TOK = R + "Seperate_task/data/token_features_v3_oblag1/"
spec = json.load(open(TOK + "token_spec.json"))["groups"]
f = ds.field("split") == "train"
df = ds.dataset(R + "ready_to_train_v4_4.parquet").to_table(
    columns=["sample_id", "ticker", "date", "split", "excess_return_5d", "label_direction", "head1_mask"], filter=f).to_pandas()
tk = ds.dataset(TOK + "token_features.parquet").to_table(columns=["sample_id", "sector_id", "tech", "trade", "macro"], filter=f).to_pandas()
df = df.merge(tk, on="sample_id")
df = df[df.head1_mask == 1].reset_index(drop=True)
cols = {}
for g in ("tech", "trade"):
    A = np.stack(df[g].to_numpy())
    for i, c in enumerate(spec[g]["columns"]):
        cols[f"{g}.{c}"] = A[:, i]
X = pd.DataFrame(cols); X["date"] = pd.to_datetime(df.date); y = df.excess_return_5d.to_numpy()
print("rows", len(df), "days", X.date.nunique(), "tickers/day", round(len(df) / X.date.nunique(), 1),
      "label dist", df.label_direction.value_counts(normalize=True).round(3).to_dict())
half = (X.date.dt.year.astype(str) + "H" + ((X.date.dt.month > 6) + 1).astype(str))
rows = []
yr = pd.Series(y).groupby(X.date).rank(pct=True)
for c in cols:
    v = X[c]
    if v.nunique() < 3: continue
    dm = v.groupby(X.date).transform("mean")
    between = float(np.var(dm) / np.var(v)) if np.var(v) > 0 else np.nan
    pooled = pd.Series(v).corr(pd.Series(y), method="spearman")
    vr = v.groupby(X.date).rank(pct=True)
    d = pd.DataFrame({"d": X.date, "a": vr, "b": yr, "h": half})
    daily = d.groupby("d").apply(lambda g: g.a.corr(g.b))
    days = sorted(daily.index); nonov = daily.loc[days[::5]].dropna()  # bỏ chồng cửa sổ 5 phiên
    t = nonov.mean() / nonov.std() * np.sqrt(len(nonov))
    hy = daily.groupby(pd.Series(half.values, index=X.date).groupby(level=0).first()).mean()
    rows.append({"feat": c, "between_day_var": round(between, 2), "IC_pooled": round(pooled, 4),
                 "IC_daily": round(daily.mean(), 4), "t_nonoverlap": round(t, 2),
                 "halves_same_sign": f"{int((np.sign(hy) == np.sign(daily.mean())).sum())}/{len(hy)}"})
out = pd.DataFrame(rows).sort_values("t_nonoverlap", key=abs, ascending=False)
pd.set_option("display.width", 200); print(out.to_string(index=False))
