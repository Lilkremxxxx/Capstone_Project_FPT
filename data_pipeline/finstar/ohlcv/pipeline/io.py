"""Cấu hình, đường dẫn, đọc/ghi và băm file (dùng chung cho datafetch và pipeline)."""
import hashlib
import json
import os
import sys

import pandas as pd
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "config.yaml")

REQUIRED = [
    "Ngay", "stock_id", "open", "high", "low", "close", "adj_close", "volume", "return",
    "ref_price", "ceiling_price", "floor_price", "foreign_buy_vol", "foreign_sell_vol", "matched_value",
    "foreign_owned_pct", "foreign_current_room", "foreign_total_room", "buy_order_vol", "sell_order_vol",
    "buy_order_count", "sell_order_count", "market_cap", "shares_outstanding", "ret_method", "band_pct",
    "flag_no_trade", "flag_row_inserted", "foreign_zero_confirmed",
]


def utf8_console():
    """Console Windows mặc định cp1252 -> in tiếng Việt bị lỗi; ép UTF-8."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def load_config(path=None):
    with open(path or CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)


def path(cfg, key):
    """Đường dẫn tuyệt đối của cfg['paths'][key] (tương đối theo thư mục gốc dự án)."""
    p = cfg["paths"][key]
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def read_input(p):
    """Đọc CSV đã hợp nhất (không sửa file). Sắp theo (stock_id, date), cột ngày đổi tên thành `date`."""
    df = pd.read_csv(p, sep=";", encoding="utf-8-sig")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Thiếu cột trong đầu vào: {missing}")
    df["date"] = pd.to_datetime(df.pop("Ngay"))
    df = df.sort_values(["stock_id", "date"], kind="mergesort").reset_index(drop=True)
    if df.duplicated(["stock_id", "date"]).any():
        raise ValueError("Trùng khóa (stock_id, date)")
    return df


def sha256_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def write_parquet(df, p):
    df.to_parquet(p, index=False, engine="pyarrow", compression="snappy")


def write_json(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True, default=str)


def write_text(txt, p):
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)
