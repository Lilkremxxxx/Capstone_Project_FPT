"""Assert-based self-check for bars_1m_dnse.parquet and every snapshot file. Run: python check_intraday.py"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent


def check(df, name, snapshot=False):
    assert len(df), f"{name}: empty"
    assert str(df.ts.dt.tz) == "Asia/Ho_Chi_Minh", f"{name}: tz {df.ts.dt.tz}"
    assert not df.duplicated(["ticker", "ts"]).any(), f"{name}: duplicate (ticker, ts)"
    assert df.groupby("ticker").ts.apply(lambda s: s.is_monotonic_increasing).all(), f"{name}: ts not sorted"
    assert (df.volume >= 0).all(), f"{name}: negative volume"
    ok = (df.low <= df[["open", "close"]].min(axis=1)) & (df[["open", "close"]].max(axis=1) <= df.high)
    assert ok.all(), f"{name}: OHLC out of order in {(~ok).sum()} rows"
    hm = df.ts.dt.strftime("%H:%M")
    assert hm.between("09:00", "14:45").all(), f"{name}: bars outside 09:00-14:45: {sorted(set(hm[~hm.between('09:00', '14:45')]))}"
    assert not hm.between("14:31", "14:44").any(), f"{name}: bars inside ATC window 14:31-14:44"
    stocks = df[df.kind == "stock"]
    dv = stocks.groupby(["ticker", stocks.ts.dt.date]).volume.sum()
    assert (dv > 0).all(), f"{name}: all-zero volume days {dv[dv == 0].index.tolist()[:5]}"
    if snapshot:  # leakage guard: nothing collected may carry a bar later than its own collection time
        assert (df.ts <= df.collected_at).all(), f"{name}: bar ts after collected_at"
        assert df.ts.dt.date.nunique() == 1, f"{name}: snapshot holds more than one day"
    print(f"OK {name}: rows={len(df)} tickers={df.ticker.nunique()} {df.ts.min()} -> {df.ts.max()}")


check(pd.read_parquet(HERE / "bars_1m_dnse.parquet"), "bars_1m_dnse")
for f in sorted((HERE / "snapshots").glob("*/*.parquet")):
    check(pd.read_parquet(f), f"{f.parent.name}/{f.name}", snapshot=True)
