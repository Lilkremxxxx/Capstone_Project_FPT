"""Bản đồ ngành thô (≤ 10 nhóm, mỗi nhóm ≥ 3 mã) từ phân ngành ICB của vnstock (VCI).

Thứ tự ưu tiên: (1) manual_inputs/sector_map.csv do người dùng cung cấp; (2) ICB qua vnstock, ánh xạ theo quy tắc dưới;
(3) không có cả hai → dừng (không tự đoán phân ngành).
"""
from __future__ import annotations

import warnings
from pathlib import Path

import pandas as pd

from ..fetch import RawCache

# Quy tắc ICB (cấp 1/2/4) → nhóm thô. Thứ tự quan trọng: quy tắc đầu tiên khớp được dùng.
RULES = [
    ("Ngân hàng", lambda r: r[1] == "Ngân hàng"),
    ("Chứng khoán", lambda r: r[2] == "Dịch vụ tài chính" and "chứng khoán" in str(r[4]).lower()),
    ("Bất động sản", lambda r: r[2] == "Bất động sản"),
    ("Dầu khí, năng lượng và tiện ích", lambda r: r[1] in ("Dầu khí", "Tiện ích Cộng đồng")),
    ("Vật liệu cơ bản", lambda r: r[1] == "Nguyên vật liệu"),
    ("Tiêu dùng và bán lẻ", lambda r: r[1] in ("Hàng Tiêu dùng", "Dịch vụ Tiêu dùng") and r[4] != "Hàng không"),
    ("Công nghệ", lambda r: r[1] == "Công nghệ Thông tin"),
    ("Vận tải và hàng không", lambda r: r[3] == "Vận tải" or r[4] == "Hàng không"),
]
MIN_PER_SECTOR = 3
OTHER = "Khác"


def fetch_icb(cache: RawCache) -> pd.DataFrame:
    def producer():
        warnings.filterwarnings("ignore")
        from vnstock.api.listing import Listing
        return Listing(source="VCI").symbols_by_industries()

    d, _ = cache.get_frame("vnstock", "ICB_symbols_by_industries_VCI", producer,
                           {"source": "vnstock", "provider": "VCI", "call": "Listing(source='VCI').symbols_by_industries()"})
    return d


def build_sector_map(cache: RawCache, tickers: list[str], manual: Path) -> tuple[pd.DataFrame, dict]:
    info = {}
    if manual.exists():
        m = pd.read_csv(manual)
        m["sector_source"] = "manual_inputs"
        m["verified"] = 1
        info["origin"] = str(manual)
        return m[["stock_id", "sector", "sector_source", "verified"]], info
    icb = fetch_icb(cache)
    piv = icb[icb["symbol"].isin(tickers)].pivot_table(index="symbol", columns="icb_level", values="icb_name", aggfunc="first")
    rows = []
    for t in tickers:
        if t not in piv.index:
            rows.append({"stock_id": t, "sector": OTHER, "sector_source": "không có trong ICB VCI", "verified": 0})
            continue
        r = {lv: piv.loc[t].get(lv) for lv in (1, 2, 3, 4)}
        sec = next((name for name, f in RULES if f(r)), OTHER)
        rows.append({"stock_id": t, "sector": sec, "icb_l1": r[1], "icb_l2": r[2], "icb_l3": r[3], "icb_l4": r[4],
                     "sector_source": "vnstock VCI ICB", "verified": 1})
    m = pd.DataFrame(rows)
    counts = m["sector"].value_counts()
    small = sorted(s for s, n in counts.items() if n < MIN_PER_SECTOR and s != OTHER)
    m.loc[m["sector"].isin(small), "sector"] = OTHER
    info.update(origin="vnstock VCI ICB (raw/vnstock/ICB_symbols_by_industries_VCI.csv)", merged_into_other=small,
                counts=m["sector"].value_counts().to_dict())
    return m, info
