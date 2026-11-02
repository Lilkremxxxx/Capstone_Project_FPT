#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Import script to integrate supplementary data from stock_data_v2/data into SQLite and CSV:
1. macro_indicators: Macroeconomic financial indicators (DXY, US10Y, Brent Oil, USD/VND).
2. news_links: Financial news articles metadata & links (CafeF, Vietstock).
3. stock_prices_vnstock: Daily OHLCV price series from vnstock for cross-validation with stock_ohlc.
"""

import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_V2_DIR = os.path.join(BASE_DIR, "stock_data_v2", "data")
CRAWLER_DIR = os.path.join(BASE_DIR, "crawler_Data")
DB_PATH = os.path.join(CRAWLER_DIR, "capstone_crawler_dataset.sqlite")

def import_macro(conn: sqlite3.Connection):
    print("\n--- 1. Importing Macro Indicators (macro.parquet) ---")
    parquet_path = os.path.join(DATA_V2_DIR, "macro.parquet")
    df = pd.read_parquet(parquet_path)
    
    # Clean data types
    df['date'] = df['date'].astype(str)
    df['time'] = df['time'].astype(str)
    
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS macro_indicators;")
    cur.execute("""
        CREATE TABLE macro_indicators (
            date TEXT PRIMARY KEY,
            time TEXT,
            dxy REAL,
            us10y REAL,
            brent_oil REAL,
            usdvnd REAL
        );
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_macro_date ON macro_indicators(date);")
    
    df[['date', 'time', 'dxy', 'us10y', 'brent_oil', 'usdvnd']].to_sql(
        'macro_indicators', conn, if_exists='append', index=False
    )
    
    # Save CSV copy in crawler_Data
    csv_path = os.path.join(CRAWLER_DIR, "macro_indicators.csv")
    df.to_csv(csv_path, index=False)
    
    print(f"✔ Successfully loaded {len(df):,} rows into 'macro_indicators' table.")
    print(f"  Date range: {df['date'].min()} -> {df['date'].max()}")
    print(f"  Exported CSV to: {csv_path}")

def import_news_links(conn: sqlite3.Connection):
    print("\n--- 2. Importing Financial News Links (news_links.parquet) ---")
    parquet_path = os.path.join(DATA_V2_DIR, "news_links.parquet")
    df = pd.read_parquet(parquet_path)
    
    df['ticker'] = df['ticker'].astype(str).str.strip().str.upper()
    df['title'] = df['title'].astype(str).str.strip()
    df['publish_time'] = df['publish_time'].fillna("").astype(str).str.strip()
    df['url'] = df['url'].astype(str).str.strip()
    df['source'] = df['source'].astype(str).str.strip()
    
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS news_links;")
    cur.execute("""
        CREATE TABLE news_links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            title TEXT NOT NULL,
            publish_time TEXT,
            url TEXT NOT NULL,
            source TEXT NOT NULL
        );
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_news_ticker_time ON news_links(ticker, publish_time);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_news_source ON news_links(source);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_news_url ON news_links(url);")
    
    df[['ticker', 'title', 'publish_time', 'url', 'source']].to_sql(
        'news_links', conn, if_exists='append', index=False
    )
    
    csv_path = os.path.join(CRAWLER_DIR, "news_links.csv")
    df.to_csv(csv_path, index=False)
    
    print(f"✔ Successfully loaded {len(df):,} rows into 'news_links' table.")
    print(f"  Unique tickers: {df['ticker'].nunique():,}")
    print(f"  Sources: {dict(df['source'].value_counts())}")
    print(f"  Exported CSV to: {csv_path}")

def import_prices_vnstock(conn: sqlite3.Connection):
    print("\n--- 3. Importing Vnstock OHLCV Prices (prices.parquet) ---")
    parquet_path = os.path.join(DATA_V2_DIR, "prices.parquet")
    df = pd.read_parquet(parquet_path)
    
    # Extract date part YYYY-MM-DD from time
    df['ticker'] = df['ticker'].astype(str).str.strip().str.upper()
    df['date'] = pd.to_datetime(df['time']).dt.strftime('%Y-%m-%d')
    df['time'] = df['time'].astype(str)
    
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS stock_prices_vnstock;")
    cur.execute("""
        CREATE TABLE stock_prices_vnstock (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume INTEGER,
            PRIMARY KEY (ticker, time)
        );
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prices_vnstock_ticker_date ON stock_prices_vnstock(ticker, date);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prices_vnstock_date ON stock_prices_vnstock(date);")
    
    df[['ticker', 'date', 'time', 'open', 'high', 'low', 'close', 'volume']].to_sql(
        'stock_prices_vnstock', conn, if_exists='append', index=False
    )
    
    csv_path = os.path.join(CRAWLER_DIR, "stock_prices_vnstock.csv")
    df.to_csv(csv_path, index=False)
    
    print(f"✔ Successfully loaded {len(df):,} rows into 'stock_prices_vnstock' table.")
    print(f"  Unique tickers: {df['ticker'].nunique():,}")
    print(f"  Date range: {df['date'].min()} -> {df['date'].max()}")
    print(f"  Exported CSV to: {csv_path}")

def run():
    print("=" * 70)
    print(f"DATABASE TARGET: {DB_PATH}")
    print("=" * 70)
    
    conn = sqlite3.connect(DB_PATH)
    try:
        import_macro(conn)
        import_news_links(conn)
        import_prices_vnstock(conn)
        conn.commit()
    finally:
        conn.close()
        
    print("\n" + "=" * 70)
    print("IMPORT COMPLETE & COMMITTED TO SQLITE!")
    print("=" * 70)

if __name__ == "__main__":
    run()
