#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run financial reports crawl expansion for 2026 Q1 and Q2 across all 225 VN stocks.
Syncs results to CSV, SQLite, and PostgreSQL container.
"""

import os
import sys
import pandas as pd

CRAWLER_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CRAWLER_DIR)

from crawler import (
    crawl_financial_reports,
    save_or_upsert_csv,
    save_or_upsert_sqlite,
    sync_to_postgres
)

def main():
    print("=" * 70)
    print("EXPANDING FINANCIAL REPORTS TO 2026 Q1 & Q2 FOR ALL 225 STOCKS")
    print("=" * 70)

    universe_path = os.path.join(CRAWLER_DIR, "stocks_universe.csv")
    df_universe = pd.read_csv(universe_path)
    tickers = df_universe["stock_id"].tolist()
    print(f"Loaded {len(tickers)} stocks from {universe_path}.")

    # 1. Crawl financial reports for all 225 tickers
    fin_records = crawl_financial_reports(tickers)
    print(f"\n✔ Crawled total {len(fin_records)} financial report records.")

    # 2. Upsert CSV
    csv_path = os.path.join(CRAWLER_DIR, "financial_reports_quarterly.csv")
    save_or_upsert_csv(csv_path, fin_records, ["stock_id", "year", "quarter"])

    # 3. Upsert SQLite
    sqlite_path = os.path.join(CRAWLER_DIR, "capstone_crawler_dataset.sqlite")
    save_or_upsert_sqlite(sqlite_path, "financial_reports_quarterly", fin_records, ["stock_id", "year", "quarter"])

    # 4. Sync PostgreSQL
    print("\nSyncing to PostgreSQL (fin_cap)...")
    sync_to_postgres()

    print("\n" + "=" * 70)
    print("EXPANSION COMPLETED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    main()
