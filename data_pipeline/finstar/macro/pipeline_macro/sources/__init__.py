"""Bộ lấy dữ liệu theo nguồn. Mỗi hàm trả DataFrame chuẩn:
obs_date (datetime64, ngày), value, unit, source, source_url, fetched_at, published_at (UTC, có thể NaT).
"""
STD_COLS = ["obs_date", "value", "unit", "source", "source_url", "fetched_at", "published_at"]
