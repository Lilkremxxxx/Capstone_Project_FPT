"""Yahoo Finance qua yfinance (auto_adjust=False), giá đóng cửa ngày."""
from __future__ import annotations

import pandas as pd

from ..fetch import RawCache


def fetch_yahoo(cache: RawCache, ticker: str, start: str, end_inclusive: str, unit: str) -> pd.DataFrame:
    import yfinance as yf

    end_excl = (pd.Timestamp(end_inclusive) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    def producer():
        d = yf.download(ticker, start=start, end=end_excl, auto_adjust=False,
                        progress=False, actions=False, threads=False)
        if d.empty:
            raise RuntimeError(f"yfinance trả rỗng cho {ticker}")
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.reset_index()
        d["Date"] = pd.to_datetime(d["Date"]).dt.strftime("%Y-%m-%d")
        return d[["Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]]

    key = f"{ticker.replace('^', 'IDX_').replace('=', '_').replace('.', '_')}_{start}_{end_inclusive}"
    raw, meta = cache.get_frame("yahoo", key, producer,
                                {"source": "yahoo", "ticker": ticker, "start": start,
                                 "end_inclusive": end_inclusive, "lib": f"yfinance {yf.__version__}",
                                 "auto_adjust": False})
    df = pd.DataFrame({"obs_date": pd.to_datetime(raw["Date"]), "value": pd.to_numeric(raw["Close"], errors="coerce")})
    df = df.dropna(subset=["value"])
    df = df[df["obs_date"] <= pd.Timestamp(end_inclusive)]
    df["unit"] = unit
    df["source"] = f"Yahoo:{ticker}"
    df["source_url"] = f"https://finance.yahoo.com/quote/{ticker}/history"
    df["fetched_at"] = meta["fetched_at"]
    df["published_at"] = pd.NaT
    return df.reset_index(drop=True)
