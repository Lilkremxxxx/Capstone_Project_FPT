"""Kết nối PostgreSQL dùng chung cho các script pg_*.py. Đọc .env nằm cạnh file này (không phụ thuộc thư mục làm việc).

Biến: PG_HOST, PG_PORT, PG_USER, PG_PASSWORD, PG_DATABASE. Không ghi mật khẩu vào log.
"""
import os
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".env"
# cùng đích với export_db.py: FINSTAR_EXPORT_DIR nếu có, không thì db_export/
EXPORT = Path(os.environ.get("FINSTAR_EXPORT_DIR") or ROOT / "db_export")


def load_env():
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ.setdefault(k, v.strip().strip('"').strip("'"))


def connect(readonly=False, timeout=15):
    load_env()
    con = psycopg2.connect(host=os.environ["PG_HOST"], port=os.environ["PG_PORT"], user=os.environ["PG_USER"],
                           password=os.environ["PG_PASSWORD"], dbname=os.environ["PG_DATABASE"],
                           connect_timeout=timeout)
    if readonly:
        con.set_session(readonly=True)
    return con
