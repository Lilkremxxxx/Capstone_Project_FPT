#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sync supplementary stock_data_v2 tables into PostgreSQL (database: fin_cap):
1. macro_indicators: DXY, US10Y, Brent Oil, USD/VND.
2. news_links: Financial news titles, links & publish timestamps.
3. stock_prices_vnstock: Daily OHLCV price series from vnstock.
"""

import os
import subprocess
import sys

CONTAINER_NAME = "postgres"  # docker container name
PG_USER = "cloud"
PG_DB = "fin_cap"
CRAWLER_DIR = os.path.dirname(os.path.abspath(__file__))

def run_psql(sql: str) -> bool:
    cmd = ["docker", "exec", CONTAINER_NAME, "psql", "-U", PG_USER, "-d", PG_DB, "-c", sql]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[ERROR] psql failed:\n{res.stderr}")
        return False
    print(res.stdout.strip())
    return True

def sync():
    print("=" * 70)
    print(f"SYNCING DATA TO POSTGRESQL (Container: {CONTAINER_NAME}, DB: {PG_DB})")
    print("=" * 70)

    # -------------------------------------------------------------
    # 1. Table DDL Statements
    # -------------------------------------------------------------
    ddl_statements = """
    -- 1. Macroeconomic Indicators
    CREATE TABLE IF NOT EXISTS macro_indicators (
        date DATE PRIMARY KEY,
        time TIMESTAMPTZ,
        dxy DOUBLE PRECISION,
        us10y DOUBLE PRECISION,
        brent_oil DOUBLE PRECISION,
        usdvnd DOUBLE PRECISION,
        created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_macro_date ON macro_indicators(date);

    -- 2. News Articles and Links
    CREATE TABLE IF NOT EXISTS news_links (
        id BIGSERIAL PRIMARY KEY,
        ticker VARCHAR(20) NOT NULL,
        title TEXT NOT NULL,
        publish_time TIMESTAMPTZ,
        url TEXT NOT NULL,
        source VARCHAR(50) NOT NULL,
        created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_news_links_ticker ON news_links(ticker);
    CREATE INDEX IF NOT EXISTS idx_news_links_publish_time ON news_links(publish_time);
    CREATE INDEX IF NOT EXISTS idx_news_links_source ON news_links(source);

    -- 3. Stock Prices (Vnstock)
    CREATE TABLE IF NOT EXISTS stock_prices_vnstock (
        ticker VARCHAR(20) NOT NULL,
        date DATE NOT NULL,
        time TIMESTAMPTZ NOT NULL,
        open DOUBLE PRECISION,
        high DOUBLE PRECISION,
        low DOUBLE PRECISION,
        close DOUBLE PRECISION,
        volume BIGINT,
        created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (ticker, time)
    );
    CREATE INDEX IF NOT EXISTS idx_stock_prices_vnstock_date ON stock_prices_vnstock(date);
    CREATE INDEX IF NOT EXISTS idx_stock_prices_vnstock_ticker_date ON stock_prices_vnstock(ticker, date);
    """
    print("\n[+] Creating tables and indexes in PostgreSQL if not exist...")
    if not run_psql(ddl_statements):
        sys.exit(1)

    # -------------------------------------------------------------
    # 2. Copy CSVs to Container & Execute COPY
    # -------------------------------------------------------------
    # A. Macro
    print("\n[+] Loading 'macro_indicators'...")
    macro_csv = os.path.join(CRAWLER_DIR, "macro_indicators.csv")
    subprocess.run(["docker", "cp", macro_csv, f"{CONTAINER_NAME}:/tmp/macro_indicators.csv"], check=True)
    sql_copy_macro = """
    TRUNCATE TABLE macro_indicators;
    COPY macro_indicators(time, date, dxy, us10y, brent_oil, usdvnd)
    FROM '/tmp/macro_indicators.csv'
    WITH (FORMAT csv, HEADER true, NULL '');
    """
    run_psql(sql_copy_macro)

    # B. News Links
    print("\n[+] Loading 'news_links'...")
    news_csv = os.path.join(CRAWLER_DIR, "news_links.csv")
    # Clean corrupt publish_time strings (e.g. invalid month/day from bad scraping)
    import pandas as pd
    df_news = pd.read_csv(news_csv)
    parsed_dates = pd.to_datetime(df_news['publish_time'], errors='coerce')
    df_news['publish_time'] = parsed_dates.dt.strftime('%Y-%m-%d %H:%M:%S').fillna('')
    df_news.to_csv(news_csv, index=False)

    subprocess.run(["docker", "cp", news_csv, f"{CONTAINER_NAME}:/tmp/news_links.csv"], check=True)
    sql_copy_news = """
    TRUNCATE TABLE news_links;
    COPY news_links(ticker, title, publish_time, url, source)
    FROM '/tmp/news_links.csv'
    WITH (FORMAT csv, HEADER true, NULL '');
    """
    run_psql(sql_copy_news)

    # C. Stock Prices Vnstock
    print("\n[+] Loading 'stock_prices_vnstock'...")
    prices_csv = os.path.join(CRAWLER_DIR, "stock_prices_vnstock.csv")
    subprocess.run(["docker", "cp", prices_csv, f"{CONTAINER_NAME}:/tmp/stock_prices_vnstock.csv"], check=True)
    sql_copy_prices = """
    TRUNCATE TABLE stock_prices_vnstock;
    COPY stock_prices_vnstock(time, open, high, low, close, volume, ticker, date)
    FROM '/tmp/stock_prices_vnstock.csv'
    WITH (FORMAT csv, HEADER true, NULL '');
    """
    run_psql(sql_copy_prices)

    # Clean temp files in container
    subprocess.run(["docker", "exec", CONTAINER_NAME, "rm", "-f", 
                    "/tmp/macro_indicators.csv", "/tmp/news_links.csv", "/tmp/stock_prices_vnstock.csv"])

    # -------------------------------------------------------------
    # 3. Verification Queries
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print("VERIFICATION IN POSTGRESQL (fin_cap):")
    print("=" * 70)
    verify_sql = """
    SELECT 'macro_indicators' AS table_name, count(*) AS total_rows, min(date)::text AS min_date, max(date)::text AS max_date FROM macro_indicators
    UNION ALL
    SELECT 'news_links' AS table_name, count(*) AS total_rows, min(publish_time)::text AS min_date, max(publish_time)::text AS max_date FROM news_links
    UNION ALL
    SELECT 'stock_prices_vnstock' AS table_name, count(*) AS total_rows, min(date)::text AS min_date, max(date)::text AS max_date FROM stock_prices_vnstock;
    """
    run_psql(verify_sql)

if __name__ == "__main__":
    sync()
