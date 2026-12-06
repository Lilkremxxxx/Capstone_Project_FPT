"""VN-Index qua vnstock (nguồn VCI), 1D."""
from __future__ import annotations

import warnings

import pandas as pd

from ..fetch import RawCache


def fetch_vnindex(cache: RawCache, start: str, end_inclusive: str) -> pd.DataFrame:
    def producer():
        warnings.filterwarnings("ignore")
        from vnstock.api.quote import Quote

        d = Quote(symbol="VNINDEX", source="VCI").history(start=start, end=end_inclusive, interval="1D")
        d = d.copy()
        d["time"] = pd.to_datetime(d["time"]).dt.strftime("%Y-%m-%d")
        return d[["time", "open", "high", "low", "close", "volume"]]

    try:
        from importlib.metadata import version
        lib = f"vnstock {version('vnstock')}"
    except Exception:
        lib = "vnstock"
    raw, meta = cache.get_frame("vnstock", f"VNINDEX_VCI_{start}_{end_inclusive}", producer,
                                {"source": "vnstock", "symbol": "VNINDEX", "provider": "VCI",
                                 "start": start, "end_inclusive": end_inclusive, "lib": lib})
    df = pd.DataFrame({"obs_date": pd.to_datetime(raw["time"]), "value": pd.to_numeric(raw["close"], errors="coerce")})
    df = df[(df["obs_date"] >= pd.Timestamp(start)) & (df["obs_date"] <= pd.Timestamp(end_inclusive))]
    df = df.dropna(subset=["value"])
    df["unit"] = "điểm"
    df["source"] = "vnstock:VCI:VNINDEX"
    df["source_url"] = "vnstock.api.quote.Quote(symbol='VNINDEX', source='VCI').history(interval='1D')"
    df["fetched_at"] = meta["fetched_at"]
    df["published_at"] = pd.NaT
    return df.reset_index(drop=True)
