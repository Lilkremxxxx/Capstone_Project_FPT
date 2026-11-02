import os
import sys
import json
import datetime
import pandas as pd
import psycopg2
from dotenv import dotenv_values

REPORTS_DIR = r"D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\reports"
ENV_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\.env"
UNIVERSE_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json"
DATASET_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\bctc_multimodal_dataset.parquet"
VERSIONS_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\bctc_multimodal_versions.parquet"

def get_connection():
    cfg = dotenv_values(ENV_PATH)
    conn = psycopg2.connect(
        host=cfg["PG_HOST"],
        port=int(cfg["PG_PORT"]),
        user=cfg["PG_USER"],
        password=cfg["PG_PASSWORD"],
        dbname=cfg["PG_DATABASE"],
        connect_timeout=10,
    )
    conn.set_session(readonly=True, autocommit=True)
    return conn

def run_checks():
    with open(UNIVERSE_PATH, "r", encoding="utf-8") as f:
        universe_data = json.load(f)
    symbols_48 = sorted(universe_data["symbols_list"])
    print(f"Loaded {len(symbols_48)} tickers from Stock_universe.json")

    conn = get_connection()
    cur = conn.cursor()

    # Verify read-only
    cur.execute("SHOW transaction_read_only")
    print("DB transaction_read_only:", cur.fetchone()[0])

    # Check tables in public schema
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        ORDER BY table_name;
    """)
    public_tables = [r[0] for r in cur.fetchall()]
    print(f"Public tables ({len(public_tables)}): {public_tables}")

    # Check financial_reports_quarterly
    print("\n--- 1. financial_reports_quarterly ---")
    cur.execute("""
        SELECT count(*) FROM public.financial_reports_quarterly;
    """)
    total_frq = cur.fetchone()[0]
    print(f"Total rows in financial_reports_quarterly: {total_frq}")

    cur.execute("""
        SELECT count(*) FROM public.financial_reports_quarterly
        WHERE stock_id = ANY(%s);
    """, (symbols_48,))
    u48_frq = cur.fetchone()[0]
    print(f"Rows for 48 tickers: {u48_frq}")

    cur.execute("""
        SELECT count(*) FROM public.financial_reports_quarterly
        WHERE stock_id != ALL(%s);
    """, (symbols_48,))
    other_frq = cur.fetchone()[0]
    print(f"Rows for other tickers: {other_frq}")

    cur.execute("""
        SELECT publication_status, count(*) 
        FROM public.financial_reports_quarterly
        WHERE stock_id = ANY(%s)
        GROUP BY publication_status ORDER BY 1;
    """, (symbols_48,))
    frq_status_dist = cur.fetchall()
    print("publication_status dist (48 tickers):", frq_status_dist)

    cur.execute("""
        SELECT 
            count(eps) as non_null_eps,
            count(pe) as non_null_pe,
            count(pb) as non_null_pb,
            count(cogs) as non_null_cogs,
            count(*) filter (where available_at is null) as null_available_at
        FROM public.financial_reports_quarterly
        WHERE stock_id = ANY(%s);
    """, (symbols_48,))
    null_checks = cur.fetchone()
    print("Null checks for 48 tickers (eps, pe, pb, cogs non-null, available_at null):", null_checks)

    # Check financial_report_features
    print("\n--- 2. financial_report_features ---")
    has_features = "financial_report_features" in public_tables
    print(f"Table financial_report_features exists: {has_features}")
    if has_features:
        cur.execute("SELECT count(*) FROM public.financial_report_features;")
        total_feat = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM public.financial_report_features WHERE stock_id = ANY(%s);", (symbols_48,))
        u48_feat = cur.fetchone()[0]
        print(f"Total rows: {total_feat}, 48 tickers: {u48_feat}")

        cur.execute("""
            SELECT count(*) FROM (
                SELECT stock_id, year, quarter, count(*) 
                FROM public.financial_report_features
                GROUP BY stock_id, year, quarter
                HAVING count(*) > 1
            ) sub;
        """)
        dup_keys_feat = cur.fetchone()[0]
        print(f"Duplicate (stock_id, year, quarter) count: {dup_keys_feat}")

        # Check updated_at timestamps
        cur.execute("""
            SELECT min(updated_at), max(updated_at) 
            FROM public.financial_report_features;
        """)
        ts_feat = cur.fetchone()
        print(f"financial_report_features updated_at min={ts_feat[0]}, max={ts_feat[1]}")

    # Check financial_report_versions
    print("\n--- 3. financial_report_versions ---")
    cur.execute("SELECT count(*) FROM public.financial_report_versions;")
    total_versions = cur.fetchone()[0]
    print(f"Total rows in financial_report_versions: {total_versions}")

    cur.execute("""
        SELECT publication_status, count(*) 
        FROM public.financial_report_versions
        GROUP BY publication_status ORDER BY 1;
    """)
    versions_status_dist = cur.fetchall()
    print("publication_status dist in financial_report_versions:", versions_status_dist)

    conn.close()

if __name__ == "__main__":
    run_checks()
