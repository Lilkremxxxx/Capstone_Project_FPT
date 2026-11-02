"""Assert-based self-checks for the CafeF parquet tables + cross-check vs the local training table.

    python check_tables.py
"""
from pathlib import Path

import pandas as pd
import pyarrow.dataset as ds

HERE = Path(__file__).resolve().parent
# the file was at New_method_training/ on 2026-10-26 morning, then only under Seperate_task/data/ -> take the first that exists
LOCAL = next(p for p in [HERE.parents[1] / "ready_to_train_v4_1.parquet",
                         HERE.parents[1] / "Seperate_task" / "data" / "ready_to_train_v4_1.parquet"] if p.exists())
START, END = pd.Timestamp("2020-01-01"), pd.Timestamp("2026-10-26")
FILES = ["tu_doanh", "price_putthrough", "order_stats", "foreign_room"]
pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30)

t = {f: pd.read_parquet(HERE / f"{f}.parquet") for f in FILES}
price = t["price_putthrough"]

# market calendar for coverage %
cal = price.groupby("date").ticker.nunique()
cal = cal[cal >= 0.5 * price.ticker.nunique()].index  # days on which at least half the tickers have a price row
print(f"market calendar: {len(cal)} trading days {cal.min().date()}..{cal.max().date()}\n")

# ---- 1. structure: unique keys, date range, coverage ----
for f, df in t.items():
    assert not df.duplicated(["ticker", "date"]).any(), f"{f}: duplicate (ticker,date)"
    assert df.date.between(START, END).all(), f"{f}: date outside requested range"
    assert df.available_at.dt.tz is not None and (df.available_at.dt.tz_localize(None) > df.date).all()
    print(f"===== {f}: {len(df)} rows, {df.ticker.nunique()} tickers, {df.date.min().date()}..{df.date.max().date()}")
    print("rows per ticker per year:")
    print(df.pivot_table(index="ticker", columns=df.date.dt.year, values="date", aggfunc="size", fill_value=0))
    first = df.groupby("ticker").date.min()
    cov = {}
    for tk, g in df.groupby("ticker"):
        days = cal[cal >= first[tk]]  # coverage measured from the ticker's first date in this source
        cov[tk] = g.date.isin(days).sum() / max(len(days), 1)
    summ = pd.DataFrame({"first_date": first.dt.date, "last_date": df.groupby("ticker").date.max().dt.date,
                         "pct_trading_days_covered_since_first": (pd.Series(cov) * 100).round(1)})
    print("first date / coverage per ticker:")
    print(summ.to_string())
    summ.to_csv(HERE / f"coverage_{f}.csv")
    print()

# ---- 2. sanity ----
od = t["order_stats"].merge(price[["ticker", "date", "matched_volume_shares"]], on=["ticker", "date"])
traded = od[od.matched_volume_shares > 0]
bad = traded[(traded.buy_order_count + traded.sell_order_count) <= 0]
print(f"order_stats: {len(bad)} / {len(traded)} traded days with buy+sell order count <= 0")
assert len(bad) == 0, bad.head()
na = traded.buy_order_count.isna()
print(f"order_stats: {na.sum()} / {len(traded)} traded days have no order stats (CafeF sent all zeros -> NaN); by year:",
      traded[na].groupby(traded[na].date.dt.year).size().to_dict())
imb = t["order_stats"].dropna(subset=["order_volume_imbalance_shares"])
ok = (imb.order_volume_imbalance_shares == imb.buy_order_volume_shares - imb.sell_order_volume_shares).mean()
print(f"order_stats: order_volume_imbalance == buy_vol - sell_vol on {ok:.2%} of rows")

assert (price.pt_value_vnd.dropna() >= 0).all() and (price.pt_volume_shares.dropna() >= 0).all(), "negative put-through"
assert (price.matched_volume_shares.dropna() >= 0).all()
print("price_putthrough: put-through value/volume >= 0 OK")

td = t["tu_doanh"]
cols = ["prop_buy_volume_shares", "prop_sell_volume_shares", "prop_buy_value_vnd", "prop_sell_value_vnd"]
assert (td[cols].fillna(0) >= 0).all().all(), "negative proprietary buy/sell"
assert (td.prop_net_value_vnd == td.prop_buy_value_vnd - td.prop_sell_value_vnd).all()
assert (td.prop_net_volume_shares == td.prop_buy_volume_shares - td.prop_sell_volume_shares).all()
print("tu_doanh: buy/sell >= 0, net = buy - sell OK")

fr = t["foreign_room"]
net_ok = (fr.foreign_net_volume_shares == fr.foreign_buy_volume_shares - fr.foreign_sell_volume_shares).mean()
print(f"foreign_room: net_volume == buy - sell on {net_ok:.2%} of rows")
fx = fr.merge(price[["ticker", "date", "close_vnd"]], on=["ticker", "date"], suffixes=("", "_px"))
vol = fx.foreign_buy_volume_shares + fx.foreign_sell_volume_shares
fx = fx[vol > 0].assign(implied=lambda d: (d.foreign_buy_value_vnd + d.foreign_sell_value_vnd)
                        / (d.foreign_buy_volume_shares + d.foreign_sell_volume_shares))
off = (fx.implied / fx.close_vnd_px - 1).abs() > 0.30
print(f"foreign_room: implied price (value/volume) off by >30% from close on {off.mean():.2%} of {len(fx)} rows; by year:")
print(off.groupby(fx.date.dt.year).mean().round(4).to_string())
print(f"foreign_room: (ticker,date) collapsed from duplicate rows: {(fr.n_raw_rows > 1).sum()}, by year:")
print(fr[fr.n_raw_rows > 1].groupby(fr.date.dt.year).size().to_string())
print()

# ---- 3. cross-check vs local training table (never read split == 'test') ----
local = ds.dataset(LOCAL).to_table(
    columns=["ticker", "date", "raw_close", "raw_volume", "raw_matched_value", "raw_foreign_buy_val", "raw_foreign_sell_val"],
    filter=ds.field("split") != "test").to_pandas()
local["date"] = pd.to_datetime(local.date)
m = local.merge(price, on=["ticker", "date"], how="inner")
print(f"cross-check vs {LOCAL} (split != test): {len(local)} local rows, {len(m)} joined "
      f"({len(m) / len(local):.2%} of local rows found in CafeF)")
def rate(mask): return f"{mask.mean():.2%}"
print("  close_vnd == raw_close (+-1 VND):          ", rate((m.close_vnd - m.raw_close).abs() <= 1))
print("  matched_volume == raw_volume:              ", rate(m.matched_volume_shares == m.raw_volume))
print("  matched_volume within 1% of raw_volume:    ", rate((m.raw_volume / m.matched_volume_shares - 1).abs() <= 0.01))
print("  matched+pt volume == raw_volume:           ", rate(m.matched_volume_shares + m.pt_volume_shares == m.raw_volume))
yr = m.groupby(m.date.dt.year)
print("  by year (exact vol / vol within 1% / close exact):")
print(pd.DataFrame({"exact_vol": yr.apply(lambda g: (g.matched_volume_shares == g.raw_volume).mean()),
                    "vol_1pct": yr.apply(lambda g: ((g.raw_volume / g.matched_volume_shares - 1).abs() <= 0.01).mean()),
                    "close": yr.apply(lambda g: ((g.close_vnd - g.raw_close).abs() <= 1).mean())}).round(4).to_string())
print("  matched_value within 0.5% of raw_matched:  ", rate((m.matched_value_vnd / m.raw_matched_value - 1).abs() <= 0.005))
mf = local.merge(fr, on=["ticker", "date"])
print("  foreign buy value within 1% (both > 0):    ",
      rate(((mf.foreign_buy_value_vnd / mf.raw_foreign_buy_val - 1).abs() <= 0.01)[(mf.raw_foreign_buy_val > 0)]))
mism = m[(m.close_vnd - m.raw_close).abs() > 1]
print(f"  close mismatches: {len(mism)}; examples:")
print(mism[["ticker", "date", "close_vnd", "raw_close", "adj_close_vnd", "matched_volume_shares", "raw_volume"]].head(10).to_string())
vm = m[(m.raw_volume / m.matched_volume_shares - 1).abs() > 0.01]
print(f"  volume mismatches > 1%: {len(vm)}; most common dates:", vm.date.dt.date.value_counts().head(10).to_dict())
print(vm[["ticker", "date", "matched_volume_shares", "pt_volume_shares", "raw_volume"]].head(10).to_string())
missing = local.merge(price[["ticker", "date"]], on=["ticker", "date"], how="left", indicator=True)
missing = missing[missing._merge == "left_only"]
print(f"  local rows with no CafeF price row: {len(missing)}; by ticker (top):",
      missing.ticker.value_counts().head(10).to_dict())
assert (m.close_vnd - m.raw_close).abs().le(1).mean() > 0.95, "close match rate below 95%"
print("\nALL CHECKS PASSED")
