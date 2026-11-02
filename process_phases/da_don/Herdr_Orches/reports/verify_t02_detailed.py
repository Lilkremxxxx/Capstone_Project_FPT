import os
import json
import datetime
import numpy as np
import pandas as pd
import psycopg2
from dotenv import dotenv_values

ENV_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\.env"
DATASET_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\bctc_multimodal_dataset.parquet"
VIETCAP_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\vietcap_statements_quarterly.parquet"
VERSIONS_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\bctc_multimodal_versions.parquet"
UNIVERSE_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json"

def main():
    cfg = dotenv_values(ENV_PATH)
    conn = psycopg2.connect(
        host=cfg["PG_HOST"],
        port=int(cfg["PG_PORT"]),
        user=cfg["PG_USER"],
        password=cfg["PG_PASSWORD"],
        dbname=cfg["PG_DATABASE"],
        connect_timeout=10,
    )
    conn.set_session(readonly=True)

    with open(UNIVERSE_PATH, "r", encoding="utf-8") as f:
        symbols_48 = json.load(f)["symbols_list"]

    ds = pd.read_parquet(DATASET_PATH)
    api = pd.read_parquet(VIETCAP_PATH)
    versions = pd.read_parquet(VERSIONS_PATH)

    print("=== FILE METADATA ===")
    ds_mtime = datetime.datetime.fromtimestamp(os.path.getmtime(DATASET_PATH), tz=datetime.timezone.utc)
    print(f"bctc_multimodal_dataset.parquet: mtime={ds_mtime.isoformat()}, size={os.path.getsize(DATASET_PATH):,} bytes, rows={len(ds)}")

    print("\n=== 1. DB CONNECTION CHECK ===")
    cur = conn.cursor()
    cur.execute("SELECT current_database(), current_user, inet_server_addr(), version();")
    db_info = cur.fetchone()
    print(f"Connected to DB: {db_info[0]} as user: {db_info[1]}, IP: {db_info[2]}")
    print(f"PostgreSQL version: {db_info[3]}")

    print("\n=== 2. financial_reports_quarterly AUDIT ===")
    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly;")
    total_frq = cur.fetchone()[0]

    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id = ANY(%s);", (symbols_48,))
    u48_frq = cur.fetchone()[0]

    cur.execute("SELECT count(*) FROM public.financial_reports_quarterly WHERE stock_id != ALL(%s);", (symbols_48,))
    other_frq = cur.fetchone()[0]

    print(f"Total rows in financial_reports_quarterly: {total_frq}")
    print(f"Rows belonging to 48 tickers: {u48_frq}")
    print(f"Rows belonging to other tickers: {other_frq}")

    cur.execute("""
        SELECT publication_status, count(*)
        FROM public.financial_reports_quarterly
        WHERE stock_id = ANY(%s)
        GROUP BY publication_status ORDER BY 1;
    """, (symbols_48,))
    status_counts = cur.fetchall()
    print("publication_status distribution for 48 tickers:", status_counts)

    # Legacy NULL fields check for API_SOURCED
    cur.execute("""
        SELECT 
            count(eps) as non_null_eps,
            count(pe) as non_null_pe,
            count(pb) as non_null_pb,
            count(cogs) as non_null_cogs,
            count(gross_profit) as non_null_gp,
            count(operating_profit) as non_null_op,
            count(cash_and_equivalents) as non_null_cash,
            count(auditor_opinion) as non_null_audit,
            count(financial_notes_summary) as non_null_notes,
            count(earnings_call_summary) as non_null_call,
            count(*) filter (where available_at is null) as null_avail
        FROM public.financial_reports_quarterly
        WHERE stock_id = ANY(%s) AND publication_status = 'API_SOURCED';
    """, (symbols_48,))
    api_null_stats = cur.fetchone()
    print("Legacy NULL check & available_at for API_SOURCED (1226 rows):")
    print(f"  non_null_eps: {api_null_stats[0]}")
    print(f"  non_null_pe: {api_null_stats[1]}")
    print(f"  non_null_pb: {api_null_stats[2]}")
    print(f"  non_null_cogs: {api_null_stats[3]}")
    print(f"  non_null_gross_profit: {api_null_stats[4]}")
    print(f"  non_null_operating_profit: {api_null_stats[5]}")
    print(f"  non_null_cash: {api_null_stats[6]}")
    print(f"  null_available_at: {api_null_stats[10]}")

    print("\n=== 3. financial_report_features AUDIT ===")
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_name = 'financial_report_features'
        );
    """)
    feat_exists = cur.fetchone()[0]
    print(f"Table financial_report_features exists: {feat_exists}")

    cur.execute("SELECT count(*) FROM public.financial_report_features;")
    feat_total = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM public.financial_report_features WHERE stock_id = ANY(%s);", (symbols_48,))
    feat_u48 = cur.fetchone()[0]
    print(f"Total rows: {feat_total}, 48 tickers: {feat_u48}")

    cur.execute("""
        SELECT count(*) FROM (
            SELECT stock_id, year, quarter, count(*) 
            FROM public.financial_report_features
            GROUP BY stock_id, year, quarter
            HAVING count(*) > 1
        ) sub;
    """)
    feat_dups = cur.fetchone()[0]
    print(f"Duplicate (stock_id, year, quarter) count: {feat_dups}")

    print("\n=== 4. financial_report_versions AUDIT ===")
    cur.execute("SELECT count(*) FROM public.financial_report_versions;")
    v_total = cur.fetchone()[0]
    cur.execute("""
        SELECT publication_status, count(*) 
        FROM public.financial_report_versions
        GROUP BY publication_status ORDER BY 1;
    """)
    v_dist = cur.fetchall()
    print(f"Total rows in financial_report_versions: {v_total}")
    print(f"Distribution: {v_dist}")

    print("\n=== 5. VALUE RECONCILIATION: Parquet vs DB financial_reports_quarterly ===")
    # Load all API_SOURCED rows from DB
    cur.execute("""
        SELECT stock_id, year, quarter, revenue, net_profit, operating_cash_flow,
               total_assets, equity, available_at, published_at, version_id
        FROM public.financial_reports_quarterly
        WHERE publication_status = 'API_SOURCED';
    """)
    db_rows = cur.fetchall()
    col_names = [desc[0] for desc in cur.description]
    db_df = pd.DataFrame(db_rows, columns=col_names)
    db_df["quarter_str"] = "Q" + db_df["quarter"].astype(str)

    # Merge with dataset parquet
    merged = ds.merge(
        db_df,
        left_on=["ticker", "year", "quarter"],
        right_on=["stock_id", "year", "quarter_str"],
        how="outer",
        suffixes=("_ds", "_db"),
        indicator=True
    )
    print(f"Merge status ds vs db:\n{merged['_merge'].value_counts()}")

    # Compare columns:
    # Notice: In dataset parquet, we have:
    # 1. OCR values: revenue_ty_vnd, npat_parent_ty_vnd, cfo_ty_vnd, total_assets_ty_vnd, equity_ty_vnd
    # 2. API values: api_revenue_ty_vnd, api_npat_parent_ty_vnd, api_cfo_q_ty_vnd, etc.
    # In DB: revenue, net_profit, operating_cash_flow, total_assets, equity, available_at

    def check_diff(col_name, s1, s2, atol=1e-3):
        # s1: ds, s2: db
        both_null = s1.isna() & s2.isna()
        one_null = (s1.isna() & ~s2.isna()) | (~s1.isna() & s2.isna())
        both_num = ~s1.isna() & ~s2.isna()
        diff = np.abs(s1[both_num] - s2[both_num])
        mismatch_val = diff > atol
        n_match = both_null.sum() + (~mismatch_val).sum()
        n_mismatch = one_null.sum() + mismatch_val.sum()
        return n_match, n_mismatch, one_null, mismatch_val

    # Comparison 1: DB vs API fields in dataset parquet
    print("\n--- A. DB vs Vietcap API fields in bctc_multimodal_dataset.parquet ---")
    
    # Revenue: db 'revenue' vs ds 'api_revenue_ty_vnd'
    m_rev, mis_rev, o_rev, v_rev = check_diff("revenue", merged["api_revenue_ty_vnd"], merged["revenue"])
    print(f"Revenue (api_revenue_ty_vnd vs db.revenue): match={m_rev}, mismatch={mis_rev}")

    # Net Profit: db 'net_profit' vs ds 'api_npat_parent_ty_vnd'
    m_npat, mis_npat, o_npat, v_npat = check_diff("net_profit", merged["api_npat_parent_ty_vnd"], merged["net_profit"])
    print(f"LNST (api_npat_parent_ty_vnd vs db.net_profit): match={m_npat}, mismatch={mis_npat}")

    # CFO: db 'operating_cash_flow' vs ds 'api_cfo_q_ty_vnd'
    m_cfo, mis_cfo, o_cfo, v_cfo = check_diff("cfo", merged["api_cfo_q_ty_vnd"], merged["operating_cash_flow"])
    print(f"CFO (api_cfo_q_ty_vnd vs db.operating_cash_flow): match={m_cfo}, mismatch={mis_cfo}")

    # Total Assets: db 'total_assets' vs ds 'total_assets_ty_vnd'
    m_ta, mis_ta, o_ta, v_ta = check_diff("total_assets", merged["total_assets_ty_vnd"], merged["total_assets"])
    print(f"Total Assets (total_assets_ty_vnd vs db.total_assets): match={m_ta}, mismatch={mis_ta}")

    # Equity: db 'equity' vs ds 'equity_ty_vnd'
    m_eq, mis_eq, o_eq, v_eq = check_diff("equity", merged["equity_ty_vnd"], merged["equity"])
    print(f"Equity (equity_ty_vnd vs db.equity): match={m_eq}, mismatch={mis_eq}")

    # Available_at: db 'available_at' vs ds 'available_at_eff'
    # Convert to timestamps UTC
    ts_ds = pd.to_datetime(merged["available_at_eff"], utc=True)
    ts_db = pd.to_datetime(merged["available_at_db"], utc=True)
    ts_match = (ts_ds == ts_db) | (ts_ds.isna() & ts_db.isna())
    print(f"available_at (available_at_eff vs db.available_at): match={ts_match.sum()}, mismatch={(~ts_match).sum()}")

    # Comparison 1b: If compared to OCR fields in dataset parquet
    print("\n--- B. DB vs OCR fields in bctc_multimodal_dataset.parquet (to show why DB is updated with API) ---")
    m_ocr_rev, mis_ocr_rev, _, _ = check_diff("revenue_ocr", merged["revenue_ty_vnd"], merged["revenue"])
    m_ocr_npat, mis_ocr_npat, _, _ = check_diff("npat_ocr", merged["npat_parent_ty_vnd"], merged["net_profit"])
    m_ocr_cfo, mis_ocr_cfo, _, _ = check_diff("cfo_ocr", merged["cfo_ty_vnd"], merged["operating_cash_flow"])
    print(f"Revenue (revenue_ty_vnd [OCR] vs db.revenue): match={m_ocr_rev}, mismatch={mis_ocr_rev}")
    print(f"LNST (npat_parent_ty_vnd [OCR] vs db.net_profit): match={m_ocr_npat}, mismatch={mis_ocr_npat}")
    print(f"CFO (cfo_ty_vnd [OCR] vs db.operating_cash_flow): match={m_ocr_cfo}, mismatch={mis_ocr_cfo}")

    # Show first 10 rows where any of the API vs DB fields differ (if any)
    any_api_mismatch = (
        (np.abs(merged["api_revenue_ty_vnd"].fillna(-999999) - merged["revenue"].fillna(-999999)) > 1e-3) |
        (np.abs(merged["api_npat_parent_ty_vnd"].fillna(-999999) - merged["net_profit"].fillna(-999999)) > 1e-3) |
        (np.abs(merged["api_cfo_q_ty_vnd"].fillna(-999999) - merged["operating_cash_flow"].fillna(-999999)) > 1e-3) |
        (np.abs(merged["total_assets_ty_vnd"].fillna(-999999) - merged["total_assets"].fillna(-999999)) > 1e-3) |
        (np.abs(merged["equity_ty_vnd"].fillna(-999999) - merged["equity"].fillna(-999999)) > 1e-3) |
        (~ts_match)
    )
    print(f"\nTotal rows with any discrepancy between DB and expected API/PIT: {any_api_mismatch.sum()}")
    if any_api_mismatch.sum() > 0:
        print("First 10 discrepancy rows:")
        cols_to_print = ["ticker", "year", "quarter", "api_revenue_ty_vnd", "revenue",
                         "api_npat_parent_ty_vnd", "net_profit", "api_cfo_q_ty_vnd", "operating_cash_flow",
                         "total_assets_ty_vnd", "total_assets", "equity_ty_vnd", "equity",
                         "available_at_eff", "available_at_db"]
        print(merged.loc[any_api_mismatch, cols_to_print].head(10).to_string())

    # First 10 discrepancy rows vs OCR (to document differences between OCR and DB)
    ocr_mismatch = (
        (np.abs(merged["revenue_ty_vnd"].fillna(-999999) - merged["revenue"].fillna(-999999)) > 1e-3) |
        (np.abs(merged["npat_parent_ty_vnd"].fillna(-999999) - merged["net_profit"].fillna(-999999)) > 1e-3) |
        (np.abs(merged["cfo_ty_vnd"].fillna(-999999) - merged["operating_cash_flow"].fillna(-999999)) > 1e-3)
    )
    print(f"\nTotal rows where DB differs from OCR fields (due to Vietcap quarterly API): {ocr_mismatch.sum()}")
    print("First 10 rows showing OCR vs DB (API-sourced):")
    cols_ocr = ["ticker", "year", "quarter", "revenue_ty_vnd", "revenue", "npat_parent_ty_vnd", "net_profit", "cfo_ty_vnd", "operating_cash_flow"]
    print(merged.loc[ocr_mismatch, cols_ocr].head(10).to_string())

    print("\n=== 6. TIMESTAMP COMPARISON ===")
    cur.execute("SELECT min(updated_at), max(updated_at) FROM public.financial_report_features;")
    feat_ts_min, feat_ts_max = cur.fetchone()
    print(f"financial_report_features updated_at: min={feat_ts_min}, max={feat_ts_max}")
    print(f"bctc_multimodal_dataset.parquet mtime: {ds_mtime}")
    if feat_ts_max > ds_mtime:
        print("RESULT: DB is NEWER than parquet file (DB updated after parquet export).")
    else:
        print("RESULT: DB is OLDER than parquet file.")

    conn.close()

if __name__ == "__main__":
    main()
