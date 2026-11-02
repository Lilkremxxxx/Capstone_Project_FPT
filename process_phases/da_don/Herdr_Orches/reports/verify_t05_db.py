import os
import sys
import json
import psycopg2
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

crawler_dir = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler"
load_dotenv(os.path.join(crawler_dir, ".env"))

conn = psycopg2.connect(
    host=os.environ["PG_HOST"],
    port=int(os.environ["PG_PORT"]),
    user=os.environ["PG_USER"],
    password=os.environ["PG_PASSWORD"],
    dbname=os.environ["PG_DATABASE"],
    connect_timeout=10
)

# Load 48 universe tickers
universe_path = r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json"
with open(universe_path, "r", encoding="utf-8") as f:
    u_data = json.load(f)
if isinstance(u_data, list):
    universe = u_data
elif isinstance(u_data, dict):
    universe = u_data.get("symbols_list") or u_data.get("tickers") or list(u_data.keys())

print("=" * 80)
print(f"KIỂM THỬ TRỰC TIẾP TRÊN DATABASE POSTGRESQL fin_cap (48 MÃ UNIVERSE)")
print("=" * 80)

with conn.cursor() as cur:
    # 1. Total rows in financial_reports_quarterly
    cur.execute("SELECT publication_status, count(*) FROM public.financial_reports_quarterly WHERE stock_id = ANY(%s) GROUP BY publication_status", (universe,))
    frq_status = dict(cur.fetchall())
    print(f"1. financial_reports_quarterly theo publication_status: {frq_status}")
    total_frq = sum(frq_status.values())
    print(f"   Tổng số dòng của 48 mã: {total_frq} (Kỳ vọng: 1230)")
    assert total_frq == 1230, f"Sai số dòng: {total_frq}"
    assert frq_status == {"API_SOURCED": 1230}, f"Sai status: {frq_status}"

    # 2. Total NULL available_at
    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id = ANY(%s) AND available_at IS NULL", (universe,))
    null_avail = cur.fetchone()[0]
    print(f"2. Số dòng available_at IS NULL: {null_avail} (Kỳ vọng: 109 = 105 cũ + 4 KDH)")
    assert null_avail == 109, f"Sai số dòng available_at NULL: {null_avail}"

    # 3. financial_report_features count
    cur.execute("SELECT count(*) FROM public.financial_report_features WHERE stock_id = ANY(%s)", (universe,))
    n_features = cur.fetchone()[0]
    print(f"3. Số dòng trong financial_report_features: {n_features} (Kỳ vọng: 1230)")
    assert n_features == 1230, f"Sai số features: {n_features}"

    # 4. Check legacy vnstock fields are 100% NULL
    legacy_cols = ["eps", "pe", "pb", "cogs", "gross_profit", "operating_profit", "cash_and_equivalents", "auditor_opinion", "financial_notes_summary", "earnings_call_summary"]
    non_null_checks = []
    for col in legacy_cols:
        cur.execute(f"SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id = ANY(%s) AND {col} IS NOT NULL", (universe,))
        cnt = cur.fetchone()[0]
        if cnt > 0:
            non_null_checks.append((col, cnt))
    print(f"4. Các cột vnstock bịa có dữ liệu non-null: {len(non_null_checks)} (Kỳ vọng: 0)")
    assert len(non_null_checks) == 0, f"Có cột vnstock bịa chứa giá trị non-null: {non_null_checks}"

    # 5. Detail for the 4 KDH rows in DB
    kdh_keys = [("KDH", 2023, 1), ("KDH", 2023, 3), ("KDH", 2024, 1), ("KDH", 2024, 2)]
    print("\n5. Chi tiết 4 kỳ KDH trong financial_reports_quarterly:")
    for stk, yr, qtr in kdh_keys:
        cur.execute("""
            SELECT stock_id, year, quarter, revenue, net_profit, total_assets, equity, operating_cash_flow, publication_status, available_at
            FROM public.financial_reports_quarterly
            WHERE stock_id = %s AND year = %s AND quarter = %s
        """, (stk, yr, qtr))
        row = cur.fetchone()
        desc = [d[0] for d in cur.description]
        print(f"   --- {stk} {yr} Q{qtr} ---")
        for k, v in zip(desc, row):
            print(f"     {k}: {v}")
        assert row is not None, f"Thiếu dòng {stk} {yr} Q{qtr}"
        assert row[desc.index("publication_status")] == "API_SOURCED"
        assert row[desc.index("available_at")] is None

    # 6. Non-universe stocks count
    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE NOT (stock_id = ANY(%s))", (universe,))
    non_universe_count = cur.fetchone()[0]
    print(f"\n6. Số dòng các mã ngoài 48 mã universe: {non_universe_count} (Bảo toàn nguyên vẹn)")

conn.close()
print("\n" + "=" * 80)
print("🎉 TOÀN BỘ KIỂM TRA POSTGRESQL fin_cap ĐÃ ĐẠT 100% PASS!")
print("=" * 80)
