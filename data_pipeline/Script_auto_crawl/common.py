"""Dùng chung cho các job crawl: đường dẫn, log, danh mục mã, ghi parquet kiểu upsert (ghi file tạm rồi thay)."""
import json
import logging
import signal
import sys
from pathlib import Path

import pandas as pd
import pyarrow as pa

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
DATA = HERE / "data"
DATA_FOLDER = PROJECT / "Data_Folder"
UNIVERSE = DATA_FOLDER / "Data_News" / "stocks_universe.json"
if not UNIVERSE.exists():  # bố cục thư mục nộp: Stock_universe.json ở gốc repo (cùng định dạng)
    UNIVERSE = PROJECT.parent / "Stock_universe.json"


def setup_log(name):
    sys.stdout.reconfigure(encoding="utf-8")
    # systemd dừng job bằng SIGTERM; đổi thành SystemExit để các khối finally kịp lưu kết quả dở dang
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
                        stream=sys.stdout, force=True)  # force: module crawler gốc có thể đã gắn handler -> log lặp
    return logging.getLogger(name)


def tickers(only=None):
    """48 mã của đồ án (Data_News/stocks_universe.json); `only` = danh sách mã để lọc."""
    data = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    all_ = sorted({s for cat in data["categories"].values() for s in cat["symbols"]})
    if only:
        want = {t.upper() for t in only}
        all_ = [t for t in all_ if t in want]
        if not all_:
            raise SystemExit(f"Không mã nào trong {sorted(want)} thuộc danh mục 48 mã")
    return all_


def pg_connect():
    """Kết nối fin_cap chỉ đọc, luôn dùng .env gốc của dự án (ghi đè biến PG_* có sẵn, kể cả finstar/.env)."""
    from dotenv import load_dotenv
    load_dotenv(PROJECT / ".env", override=True)
    add_path(PROJECT / "finstar")
    from pg_common import connect  # load_env() của nó dùng setdefault nên không đè lại giá trị trên
    return connect(readonly=True)


def add_path(path):
    """Cho phép import code crawler sẵn có mà không copy sang đây."""
    p = str(path)
    if p not in sys.path:
        sys.path.insert(0, p)


def upsert_parquet(path, new, keys, replace=False):
    """Gộp `new` vào parquet tại `path` theo `keys` (dòng mới thắng). Trả về (tổng số dòng, số khóa mới).
    replace=True: `new` đã là toàn bộ dữ liệu (cho phép xóa dòng), ghi đè file (vẫn ghi tạm rồi thay)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if new.empty and not replace:
        return (len(pd.read_parquet(path)) if path.exists() else 0), 0
    if path.exists() and not replace:
        old = pd.read_parquet(path)
        n_new = len(new.drop_duplicates(keys).merge(old[keys].drop_duplicates(), on=keys, how="left", indicator=True)
                    .query("_merge == 'left_only'"))
        merged = pd.concat([old, new], ignore_index=True).drop_duplicates(keys, keep="last")
    else:
        merged = new.drop_duplicates(keys, keep="last")
        n_new = len(merged)
    tmp = path.with_suffix(".parquet.tmp")
    try:
        merged.to_parquet(tmp, index=False)
    except (pa.ArrowTypeError, pa.ArrowInvalid):
        # cột đổi kiểu giữa các lần chạy (vd lần trước toàn số, lần này có chữ) -> lưu cột object dạng chuỗi
        obj = merged.select_dtypes("object").columns
        merged[obj] = merged[obj].astype("string")
        merged.to_parquet(tmp, index=False)
    tmp.replace(path)
    return len(merged), n_new
