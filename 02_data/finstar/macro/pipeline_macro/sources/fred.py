"""FRED: chỉ dùng để đối chiếu (ngoại lệ: thay lợi suất Brent ngày nghi đổi hợp đồng)."""
from __future__ import annotations

import io

import pandas as pd

from ..fetch import RawCache


def fetch_fred(cache: RawCache, base_url: str, series_id: str, start: str, unit: str, tag: str = "") -> pd.DataFrame:
    """`tag` (thường là ngày cuối T) đưa vào khóa cache: mỗi ngày chạy kéo lại, không dùng bản cũ mãi."""
    params = {"id": series_id, "cosd": start}
    key = f"{series_id}_{tag}" if tag else series_id
    body, meta = cache.get("fred", key, base_url, params=params, ext="csv")
    df = pd.read_csv(io.BytesIO(body))
    df.columns = ["obs_date", "value"]
    df["obs_date"] = pd.to_datetime(df["obs_date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")  # "." = không có quan sát
    df = df.dropna(subset=["value"])
    df["unit"] = unit
    df["source"] = f"FRED:{series_id}"
    df["source_url"] = f"{base_url}?id={series_id}"
    df["fetched_at"] = meta["fetched_at"]
    df["published_at"] = pd.NaT
    return df.reset_index(drop=True)
