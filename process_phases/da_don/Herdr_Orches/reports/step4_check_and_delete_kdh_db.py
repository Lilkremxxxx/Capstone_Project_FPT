import os
import sys
import psycopg2
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

crawler_dir = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler"
load_dotenv(os.path.join(crawler_dir, ".env"))

BACKUP_DIR = r"D:\Learning\FPT\Semester 9\AI Capstone\_backup\KDH_manual_T05_20261015\database"
os.makedirs(BACKUP_DIR, exist_ok=True)

conn = psycopg2.connect(
    host=os.environ["PG_HOST"],
    port=int(os.environ["PG_PORT"]),
    user=os.environ["PG_USER"],
    password=os.environ["PG_PASSWORD"],
    dbname=os.environ["PG_DATABASE"],
    connect_timeout=10
)

# 4 target keys: (year, quarter)
# Let's inspect column types first
with conn.cursor() as cur:
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_schema = 'public' AND table_name = 'financial_reports_quarterly' 
          AND column_name IN ('stock_id', 'year', 'quarter')
    """)
    cols = cur.fetchall()
    print("Column types in financial_reports_quarterly:", cols)

    # Check the 4 rows in financial_reports_quarterly
    cur.execute("""
        SELECT stock_id, year, quarter, publication_status, available_at, revenue, net_profit, total_assets
        FROM public.financial_reports_quarterly
        WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
    """)
    frq_rows = cur.fetchall()
    print(f"Found {len(frq_rows)} rows in financial_reports_quarterly:")
    for r in frq_rows:
        print("  ", r)

    # Check the 4 rows in financial_report_features
    cur.execute("""
        SELECT stock_id, year, quarter, c_sue, c_npat_yoy, c_rev_yoy, api_revenue_ty_vnd
        FROM public.financial_report_features
        WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
    """)
    frf_rows = cur.fetchall()
    print(f"Found {len(frf_rows)} rows in financial_report_features:")
    for r in frf_rows:
        print("  ", r)

    # Check financial_report_versions (just in case)
    cur.execute("""
        SELECT count(*) 
        FROM public.financial_report_versions 
        WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
    """)
    frv_count = cur.fetchone()[0]
    print(f"Rows in financial_report_versions (should be 0 since KDH was UNVERIFIED): {frv_count}")

# 1. Backup all columns of the 4 rows from both tables
print("\n=== 1. SAO LƯU 4 DÒNG TRƯỚC KHI XÓA ===")
df_frq = pd.read_sql("""
    SELECT * FROM public.financial_reports_quarterly
    WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
""", conn)
ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
backup_frq_path = os.path.join(BACKUP_DIR, f"db_kdh_frq_4_backup_{ts}.parquet")
df_frq.to_parquet(backup_frq_path, index=False)
print(f"  [+] Saved {len(df_frq)} rows to {backup_frq_path} ({len(df_frq.columns)} columns)")

df_frf = pd.read_sql("""
    SELECT * FROM public.financial_report_features
    WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
""", conn)
backup_frf_path = os.path.join(BACKUP_DIR, f"db_kdh_frf_4_backup_{ts}.parquet")
df_frf.to_parquet(backup_frf_path, index=False)
print(f"  [+] Saved {len(df_frf)} rows to {backup_frf_path} ({len(df_frf.columns)} columns)")

assert len(df_frq) == 4, f"Expected 4 rows in frq, got {len(df_frq)}"
assert len(df_frf) == 4, f"Expected 4 rows in frf, got {len(df_frf)}"

# 2. Xóa trong 1 transaction an toàn có assert rowcount
print("\n=== 2. XÓA 4 DÒNG TRONG 1 TRANSACTION VỚI ASSERT ROWCOUNT ===")
try:
    with conn: # opens a transaction
        with conn.cursor() as cur:
            # Delete from financial_report_features first (child)
            cur.execute("""
                DELETE FROM public.financial_report_features
                WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
            """)
            frf_deleted = cur.rowcount
            print(f"  Deleted from financial_report_features: rowcount = {frf_deleted}")
            assert frf_deleted == 4, f"FAIL: Expected rowcount = 4, got {frf_deleted}! Rolling back!"

            # Delete from financial_reports_quarterly (parent)
            cur.execute("""
                DELETE FROM public.financial_reports_quarterly
                WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2))
            """)
            frq_deleted = cur.rowcount
            print(f"  Deleted from financial_reports_quarterly: rowcount = {frq_deleted}")
            assert frq_deleted == 4, f"FAIL: Expected rowcount = 4, got {frq_deleted}! Rolling back!"
            
    print("  TRANSACTION COMMITTED THÀNH CÔNG!")
except Exception as e:
    print(f"  LỖI KHI XÓA: {e} -> TRANSACTION ROLLED BACK!")
    raise e

# 3. Kiểm tra lại sau khi xóa
print("\n=== 3. KIỂM THỬ LẠI SAU KHI XÓA ===")
universe_path = r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json"
import json
with open(universe_path, "r", encoding="utf-8") as f:
    u_data = json.load(f)
universe = u_data if isinstance(u_data, list) else (u_data.get("symbols_list") or u_data.get("tickers") or list(u_data.keys()))

with conn.cursor() as cur:
    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id = ANY(%s)", (universe,))
    tot_frq = cur.fetchone()[0]
    print(f"  Tổng số dòng của 48 mã trong financial_reports_quarterly: {tot_frq} (Kỳ vọng: 1.226)")
    assert tot_frq == 1226, f"Expected 1226, got {tot_frq}"

    cur.execute("SELECT count(*) FROM public.financial_report_features WHERE stock_id = ANY(%s)", (universe,))
    tot_frf = cur.fetchone()[0]
    print(f"  Tổng số dòng của 48 mã trong financial_report_features: {tot_frf} (Kỳ vọng: 1.226)")
    assert tot_frf == 1226, f"Expected 1226, got {tot_frf}"

    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id = ANY(%s) AND available_at IS NULL", (universe,))
    null_avail = cur.fetchone()[0]
    print(f"  Số dòng available_at IS NULL của 48 mã: {null_avail} (Kỳ vọng: 105 = 109 - 4 KDH)")
    assert null_avail == 105, f"Expected 105, got {null_avail}"

    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id NOT IN %s", (tuple(universe),))
    non_u = cur.fetchone()[0]
    print(f"  Số dòng của các mã ngoài universe (bảo toàn): {non_u} (Kỳ vọng: 2.505)")
    assert non_u == 2505, f"Expected 2505, got {non_u}"

print("\nALL VERIFICATIONS PASSED 100%!")
