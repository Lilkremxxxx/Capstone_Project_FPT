"""Tỷ giá trung tâm VND/USD từ API công khai của cổng sbv.gov.vn.

Đây là endpoint mà chính trang https://sbv.gov.vn/bieu-do-ty-gia-trung-tam gọi (Liferay headless-delivery,
content-structure 137473). Mỗi bản ghi là một thông báo tỷ giá: NgayBatDau (ngày áp dụng), TyGiaSo,
SoVanBan (số thông báo), NgayBanHanh, cùng datePublished (thời điểm đăng trên cổng).
"""
from __future__ import annotations

import json

import pandas as pd

from ..fetch import RawCache

VN_TZ = "Asia/Ho_Chi_Minh"


def _windows(start: str, end: str):
    lo = pd.Timestamp(start) - pd.Timedelta(days=31)
    hi = pd.Timestamp(end) + pd.Timedelta(days=1)
    for y in range(lo.year, hi.year + 1):
        a = max(lo, pd.Timestamp(f"{y}-01-01"))
        b = min(hi, pd.Timestamp(f"{y + 1}-01-01"))
        if a < b:
            yield a, b


def fetch_sbv_central(cache: RawCache, api_url: str, start: str, end_inclusive: str) -> pd.DataFrame:
    rows = []
    for a, b in _windows(start, end_inclusive):
        key = f"centralrate_{a:%Y%m%d}_{b:%Y%m%d}"
        params = {"pageSize": 500, "page": 1, "sort": "datePublished:asc",
                  "filter": f"datePublished ge {a:%Y-%m-%d}T00:00:00Z and datePublished lt {b:%Y-%m-%d}T00:00:00Z"}
        body, meta = cache.get("sbv", key, api_url, params=params, headers={"Accept": "application/json"}, ext="json")
        j = json.loads(body)
        if j.get("lastPage", 1) > 1:
            raise RuntimeError(f"SBV: cửa sổ {key} vượt 500 bản ghi, cần chia nhỏ hơn")
        for it in j.get("items", []):
            f = {c["name"]: c.get("contentFieldValue", {}).get("data") for c in it.get("contentFields", [])}
            rows.append({
                "item_id": it["id"], "title": it.get("title"),
                "eff_utc": f.get("NgayBatDau"), "issue_utc": f.get("NgayBanHanh"),
                "value": f.get("TyGiaSo"), "doc_no": f.get("SoVanBan"),
                "published_at": it.get("datePublished"), "created_at": it.get("dateCreated"),
                "fetched_at": meta["fetched_at"],
                "source_url": f"{api_url}  (item {it['id']}; trang: https://sbv.gov.vn/bieu-do-ty-gia-trung-tam)",
            })
    df = pd.DataFrame(rows)
    # NgayBatDau lưu dạng 17:00Z ngày hôm trước = 00:00 giờ VN -> đổi sang ngày VN.
    df["obs_date"] = pd.to_datetime(df["eff_utc"], utc=True).dt.tz_convert(VN_TZ).dt.tz_localize(None).dt.normalize()
    df["issue_date"] = pd.to_datetime(df["issue_utc"], utc=True).dt.tz_convert(VN_TZ).dt.tz_localize(None).dt.normalize()
    df["published_at"] = pd.to_datetime(df["published_at"], utc=True)
    df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
    df["value"] = pd.to_numeric(df["value"], errors="coerce").astype("float64")
    df["unit"] = "VND/USD"
    df["source"] = "SBV:ty-gia-trung-tam"
    return df.drop_duplicates("item_id").sort_values(["obs_date", "item_id"]).reset_index(drop=True)
