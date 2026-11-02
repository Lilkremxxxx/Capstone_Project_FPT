"""Nạp db_export/*.csv vào PostgreSQL, idempotent, trong MỘT transaction. Lỗi bất kỳ bước nào: ROLLBACK, dữ liệu cũ giữ nguyên.

Mặc định (hằng đêm): giữ nguyên schema `finstar` -> TRUNCATE các bảng -> COPY theo thứ tự cha trước con -> ANALYZE -> COMMIT.
Không bao giờ DROP: quyền đọc (fin_read), chủ sở hữu và mọi thứ tham chiếu tới bảng đều giữ nguyên.
Nếu cột của CSV khác cột của bảng (pipeline đổi cấu trúc) thì dừng, không nạp; người vận hành tự ALTER bảng theo
db_export/schema_postgres.sql rồi chạy lại.

Chỉ đụng các bảng trong schema finstar; không đụng bảng public.* của cùng database.
Thông tin kết nối đọc từ .env (xem pg_common.py), không in mật khẩu.
"""
import csv
import sys

from pg_common import EXPORT, connect

LIVE = "finstar"
# thứ tự cha trước con (dim_stock trước ohlcv_daily; ohlcv_daily trước labels)
ORDER = ["dim_stock", "ohlcv_daily", "features_daily", "features_explain", "labels", "annual_summary",
         "macro_daily", "macro_events", "macro_series"]
READERS = ["fin_read"]


def copy_all(cur, schema):
    for t in ORDER:
        with open(EXPORT / f"{t}.csv", encoding="utf-8", newline="") as f:
            cur.copy_expert(f"COPY {schema}.{t} FROM STDIN WITH (FORMAT csv, HEADER true, NULL '')", f)
        cur.execute(f"SELECT count(*) FROM {schema}.{t}")
        print(f"  {t}: {cur.fetchone()[0]:,} dòng", flush=True)


def grant_readers(cur):
    # idempotent: tự lành nếu quyền từng bị mất
    for r in READERS:
        cur.execute(f"GRANT USAGE ON SCHEMA {LIVE} TO {r}")
        cur.execute(f"GRANT SELECT ON ALL TABLES IN SCHEMA {LIVE} TO {r}")


def column_mismatches(cur):
    """Bảng thiếu hoặc có cột (đúng thứ tự) khác dòng tiêu đề CSV. COPY ... HEADER ghép theo vị trí, không theo tên."""
    bad = []
    for t in ORDER:
        with open(EXPORT / f"{t}.csv", encoding="utf-8", newline="") as f:
            header = next(csv.reader(f))
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = %s AND table_name = %s "
                    "ORDER BY ordinal_position", (LIVE, t))
        if [c for (c,) in cur.fetchall()] != header:
            bad.append(t)
    return bad


def reload(cur):
    bad = column_mismatches(cur)
    if bad:
        raise RuntimeError(f"cột CSV khác bảng {LIVE}: {', '.join(bad)}. ALTER bảng theo schema_postgres.sql rồi chạy lại")
    cur.execute("SET LOCAL lock_timeout = '60s'")  # không chờ mãi nếu có truy vấn dài đang giữ bảng
    cur.execute("TRUNCATE " + ", ".join(f"{LIVE}.{t}" for t in ORDER))
    copy_all(cur, LIVE)
    cur.execute(f"ANALYZE {LIVE}.ohlcv_daily")


def main():
    con = connect()
    try:
        cur = con.cursor()
        reload(cur)
        grant_readers(cur)
        con.commit()
        print(f"COMMIT: finstar đã cập nhật, quyền đọc cho {', '.join(READERS)} đã cấp.", flush=True)
    except Exception as e:  # noqa: BLE001
        con.rollback()
        print("LỖI -> ROLLBACK, dữ liệu finstar cũ giữ nguyên:", repr(e)[:600])
        sys.exit(1)
    finally:
        con.close()


if __name__ == "__main__":
    main()
