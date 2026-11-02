import os
import json
import datetime
import pandas as pd
import psycopg2
from dotenv import dotenv_values

ENV_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\.env"
UNIVERSE_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json"
BACKUP_DIR = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Process\11_Feature_Engineering_FinSTAR\backups"

def main():
    cfg = dotenv_values(ENV_PATH)
    with open(UNIVERSE_PATH, "r", encoding="utf-8") as f:
        symbols_48 = json.load(f)["symbols_list"]

    conn = psycopg2.connect(
        host=cfg["PG_HOST"],
        port=int(cfg["PG_PORT"]),
        user=cfg["PG_USER"],
        password=cfg["PG_PASSWORD"],
        dbname=cfg["PG_DATABASE"],
        connect_timeout=10,
    )
    
    try:
        # Step 1: Check FK
        cur = conn.cursor()
        cur.execute("""
            SELECT tc.table_name, kcu.column_name, ccu.table_name AS foreign_table_name
            FROM information_schema.table_constraints AS tc 
            JOIN information_schema.key_column_usage AS kcu
              ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
              ON ccu.constraint_name = tc.constraint_name AND ccu.table_schema = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY' 
              AND ccu.table_name = 'financial_reports_quarterly';
        """)
        fks = cur.fetchall()
        print(f"Step 1 - FK referencing financial_reports_quarterly: {fks}")
        if len(fks) > 0:
            raise RuntimeError(f"Foreign keys referencing table exist: {fks}. Aborting delete.")

        # Step 2: Fetch 17 rows
        cur.execute("""
            SELECT * FROM public.financial_reports_quarterly
            WHERE stock_id = ANY(%s) AND publication_status = 'UNVERIFIED'
            ORDER BY stock_id, year, quarter;
        """, (symbols_48,))
        rows = cur.fetchall()
        col_names = [desc[0] for desc in cur.description]
        df_17 = pd.DataFrame(rows, columns=col_names)
        print(f"Step 2 - Fetched {len(df_17)} rows with publication_status='UNVERIFIED'")
        if len(df_17) != 17:
            raise ValueError(f"Expected exactly 17 rows to backup, found {len(df_17)}")

        # Timestamp for backup
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        os.makedirs(BACKUP_DIR, exist_ok=True)
        backup_file = os.path.join(BACKUP_DIR, f"db_unverified_17_{stamp}.parquet")
        df_17.to_parquet(backup_file, index=False)
        print(f"Backup saved to: {backup_file}")
        
        # Verify backup on disk
        df_verify = pd.read_parquet(backup_file)
        if len(df_verify) != 17:
            raise RuntimeError(f"Verification of backup failed: {len(df_verify)} rows")
        print(f"Backup verified on disk: {len(df_verify)} rows, {len(df_verify.columns)} columns")

        # Step 3: DELETE in single transaction with assertion
        keys = [(r["stock_id"], int(r["year"]), int(r["quarter"])) for _, r in df_17.iterrows()]
        print(f"Deleting 17 keys: {keys}")

        # Set statement timeout
        cur.execute("SET statement_timeout = '60000'")
        
        # Execute DELETE
        cur.execute("""
            DELETE FROM public.financial_reports_quarterly
            WHERE (stock_id, year, quarter) IN %s
              AND publication_status = 'UNVERIFIED';
        """, (tuple(keys),))
        deleted_count = cur.rowcount
        print(f"Delete executed. Rowcount returned: {deleted_count}")

        if deleted_count != 17:
            conn.rollback()
            raise RuntimeError(f"ASSERTION FAILED: expected rowcount=17, got {deleted_count}. Transaction ROLLED BACK.")

        # Commit transaction
        conn.commit()
        print("Transaction COMMITTED successfully.")

        # Step 4: Verify post-delete counts
        cur.execute("""
            SELECT count(*) FROM public.financial_reports_quarterly
            WHERE stock_id = ANY(%s);
        """, (symbols_48,))
        total_48 = cur.fetchone()[0]

        cur.execute("""
            SELECT publication_status, count(*) 
            FROM public.financial_reports_quarterly
            WHERE stock_id = ANY(%s)
            GROUP BY publication_status ORDER BY 1;
        """, (symbols_48,))
        status_dist = cur.fetchall()

        print(f"\n=== POST-DELETE VERIFICATION ===")
        print(f"Total rows for 48 tickers: {total_48} (Expected: 1226)")
        print(f"Status distribution for 48 tickers: {status_dist} (Expected: [('API_SOURCED', 1226)])")

        if total_48 != 1226:
            raise ValueError(f"Post-delete count expected 1226, got {total_48}")

        print("T04 Database deletion completed and verified 100% PASS.")
        return backup_file, df_17

    except Exception as e:
        conn.rollback()
        print(f"ERROR: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
