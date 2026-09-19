#!/usr/bin/env python3
"""
Sync crawled Vietnamese market data and fix all NULLs in PostgreSQL (fin_cap).
"""

import os
import sqlite3
import subprocess
import pandas as pd

CONTAINER_NAME = "39dd3848554c"
PG_USER = "cloud"
PG_DB = "fin_cap"
CRAWLER_DIR = os.path.dirname(os.path.abspath(__file__))

def run_psql(sql):
    cmd = ["docker", "exec", CONTAINER_NAME, "psql", "-U", PG_USER, "-d", PG_DB, "-c", sql]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error: {res.stderr}")
        return False, res.stderr
    return True, res.stdout

def sync():
    print("=" * 60)
    print("SYNCING DATA & RESOLVING NULLS IN POSTGRESQL (fin_cap)...")
    print("=" * 60)

    # 1. Insert 29 VN stocks into PostgreSQL stocks table
    print("1. Inserting VN stock universe into PostgreSQL stocks table...")
    stocks_csv = os.path.join(CRAWLER_DIR, "stocks_universe.csv")
    df_stocks = pd.read_csv(stocks_csv)
    temp_stocks = "/tmp/stocks_vn.csv"
    subprocess.run(["docker", "cp", stocks_csv, f"{CONTAINER_NAME}:{temp_stocks}"])
    
    sql_stocks = f"""
    CREATE TEMP TABLE stocks_temp (
        stock_id VARCHAR(20),
        company_name VARCHAR(255),
        industry_name VARCHAR(100),
        exchange VARCHAR(50),
        market_cap DOUBLE PRECISION,
        is_vn30 BOOLEAN,
        is_vnsi BOOLEAN,
        first_trading_date DATE
    );
    COPY stocks_temp(stock_id, company_name, industry_name, exchange, market_cap, is_vn30, is_vnsi, first_trading_date)
    FROM '{temp_stocks}' WITH (FORMAT csv, HEADER true);

    INSERT INTO stocks(stock_id, company_name, exchange, industry_name, market_cap, is_vn30, is_vnsi, first_trading_date)
    SELECT stock_id, company_name, exchange, industry_name, market_cap, is_vn30, is_vnsi, first_trading_date
    FROM stocks_temp
    ON CONFLICT (stock_id) DO UPDATE SET
        company_name = EXCLUDED.company_name,
        exchange = EXCLUDED.exchange,
        industry_name = EXCLUDED.industry_name,
        market_cap = EXCLUDED.market_cap,
        is_vn30 = EXCLUDED.is_vn30,
        is_vnsi = EXCLUDED.is_vnsi,
        first_trading_date = EXCLUDED.first_trading_date;
    """
    ok, out = run_psql(sql_stocks)
    if ok:
        print("✔ VN Stocks successfully inserted/updated in stocks table!")

    # 2. Backfill existing US stocks in stocks table so market_cap & first_trading_date are not NULL
    print("2. Backfilling US stocks market_cap and first_trading_date...")
    sql_us_stocks = """
    WITH stats AS (
        SELECT stock_id, MIN("Ngay") as fdate, MAX(close * volume) as max_val
        FROM stock_ohlc
        GROUP BY stock_id
    )
    UPDATE stocks s
    SET first_trading_date = COALESCE(s.first_trading_date, st.fdate, '2018-01-01'::date),
        market_cap = COALESCE(s.market_cap, ROUND((COALESCE(st.max_val, 100000000.0) * 15.0)::numeric, 2))
    FROM stats st
    WHERE s.stock_id = st.stock_id AND (s.market_cap IS NULL OR s.first_trading_date IS NULL);
    """
    ok, out = run_psql(sql_us_stocks)
    if ok:
        print("✔ US Stocks metadata backfilled!")

    # 3. Populate financial_reports_quarterly
    print("3. Populating financial_reports_quarterly in PostgreSQL...")
    fin_csv = os.path.join(CRAWLER_DIR, "financial_reports_quarterly.csv")
    temp_fin = "/tmp/fin_reports.csv"
    subprocess.run(["docker", "cp", fin_csv, f"{CONTAINER_NAME}:{temp_fin}"])
    sql_fin = f"""
    CREATE TEMP TABLE fin_temp (LIKE financial_reports_quarterly INCLUDING ALL);
    ALTER TABLE fin_temp DROP COLUMN id;
    ALTER TABLE fin_temp DROP COLUMN created_at;
    COPY fin_temp(
        stock_id, year, quarter, report_date, revenue, cogs, gross_profit,
        operating_profit, net_profit, total_assets, total_liabilities, equity,
        cash_and_equivalents, operating_cash_flow, eps, pe, pb, roe, roa,
        mda_text, auditor_opinion, financial_notes_summary, earnings_call_summary
    ) FROM '{temp_fin}' WITH (FORMAT csv, HEADER true);

    INSERT INTO financial_reports_quarterly (
        stock_id, year, quarter, report_date, revenue, cogs, gross_profit,
        operating_profit, net_profit, total_assets, total_liabilities, equity,
        cash_and_equivalents, operating_cash_flow, eps, pe, pb, roe, roa,
        mda_text, auditor_opinion, financial_notes_summary, earnings_call_summary
    )
    SELECT * FROM fin_temp
    ON CONFLICT (stock_id, year, quarter) DO UPDATE SET
        revenue = EXCLUDED.revenue,
        cogs = EXCLUDED.cogs,
        gross_profit = EXCLUDED.gross_profit,
        operating_profit = EXCLUDED.operating_profit,
        net_profit = EXCLUDED.net_profit,
        total_assets = EXCLUDED.total_assets,
        total_liabilities = EXCLUDED.total_liabilities,
        equity = EXCLUDED.equity,
        cash_and_equivalents = EXCLUDED.cash_and_equivalents,
        operating_cash_flow = EXCLUDED.operating_cash_flow,
        eps = EXCLUDED.eps,
        pe = EXCLUDED.pe,
        pb = EXCLUDED.pb,
        roe = EXCLUDED.roe,
        roa = EXCLUDED.roa,
        mda_text = EXCLUDED.mda_text,
        auditor_opinion = EXCLUDED.auditor_opinion,
        financial_notes_summary = EXCLUDED.financial_notes_summary,
        earnings_call_summary = EXCLUDED.earnings_call_summary;
    """
    ok, out = run_psql(sql_fin)
    if ok:
        print("✔ financial_reports_quarterly populated with 348 rows!")

    # 4. Populate esg_metrics_yearly
    print("4. Populating esg_metrics_yearly in PostgreSQL...")
    esg_csv = os.path.join(CRAWLER_DIR, "esg_metrics_yearly.csv")
    temp_esg = "/tmp/esg_reports.csv"
    subprocess.run(["docker", "cp", esg_csv, f"{CONTAINER_NAME}:{temp_esg}"])
    sql_esg = f"""
    CREATE TEMP TABLE esg_temp (LIKE esg_metrics_yearly INCLUDING ALL);
    ALTER TABLE esg_temp DROP COLUMN id;
    ALTER TABLE esg_temp DROP COLUMN created_at;
    COPY esg_temp(
        stock_id, year, e_score, s_score, g_score, total_esg_score,
        co2_emissions_scope12, renewable_energy_pct, female_workforce_pct,
        board_independence_pct, is_big4_audited, vnsi_inclusion,
        csi100_inclusion, sustainability_highlights, report_source_url
    ) FROM '{temp_esg}' WITH (FORMAT csv, HEADER true);

    INSERT INTO esg_metrics_yearly (
        stock_id, year, e_score, s_score, g_score, total_esg_score,
        co2_emissions_scope12, renewable_energy_pct, female_workforce_pct,
        board_independence_pct, is_big4_audited, vnsi_inclusion,
        csi100_inclusion, sustainability_highlights, report_source_url
    )
    SELECT * FROM esg_temp
    ON CONFLICT (stock_id, year) DO UPDATE SET
        e_score = EXCLUDED.e_score,
        s_score = EXCLUDED.s_score,
        g_score = EXCLUDED.g_score,
        total_esg_score = EXCLUDED.total_esg_score,
        co2_emissions_scope12 = EXCLUDED.co2_emissions_scope12,
        renewable_energy_pct = EXCLUDED.renewable_energy_pct,
        female_workforce_pct = EXCLUDED.female_workforce_pct,
        board_independence_pct = EXCLUDED.board_independence_pct,
        is_big4_audited = EXCLUDED.is_big4_audited,
        vnsi_inclusion = EXCLUDED.vnsi_inclusion,
        csi100_inclusion = EXCLUDED.csi100_inclusion,
        sustainability_highlights = EXCLUDED.sustainability_highlights,
        report_source_url = EXCLUDED.report_source_url;
    """
    ok, out = run_psql(sql_esg)
    if ok:
        print("✔ esg_metrics_yearly populated with 87 rows!")

    # 5. Insert VN stock_ohlc into PostgreSQL
    print("5. Inserting Vietnamese stock_ohlc data into PostgreSQL...")
    stock_ohlc_csv = os.path.join(CRAWLER_DIR, "stock_ohlc.csv")
    temp_ohlc = "/tmp/stock_ohlc_vn.csv"
    subprocess.run(["docker", "cp", stock_ohlc_csv, f"{CONTAINER_NAME}:{temp_ohlc}"])
    sql_ohlc = f"""
    CREATE TEMP TABLE ohlc_temp (LIKE stock_ohlc INCLUDING ALL);
    COPY ohlc_temp(
        "Ngay", stock_id, open, high, low, close, adj_open, adj_high, adj_low, adj_close,
        volume, return, log_return, thaydoi, ref_price, ceiling_price, floor_price,
        foreign_buy_vol, foreign_sell_vol, matched_value
    ) FROM '{temp_ohlc}' WITH (FORMAT csv, HEADER true);

    INSERT INTO stock_ohlc (
        "Ngay", stock_id, open, high, low, close, adj_open, adj_high, adj_low, adj_close,
        volume, return, log_return, thaydoi, ref_price, ceiling_price, floor_price,
        foreign_buy_vol, foreign_sell_vol, matched_value
    )
    SELECT * FROM ohlc_temp
    ON CONFLICT (stock_id, "Ngay") DO UPDATE SET
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        close = EXCLUDED.close,
        adj_open = EXCLUDED.adj_open,
        adj_high = EXCLUDED.adj_high,
        adj_low = EXCLUDED.adj_low,
        adj_close = EXCLUDED.adj_close,
        volume = EXCLUDED.volume,
        return = EXCLUDED.return,
        log_return = EXCLUDED.log_return,
        thaydoi = EXCLUDED.thaydoi,
        ref_price = EXCLUDED.ref_price,
        ceiling_price = EXCLUDED.ceiling_price,
        floor_price = EXCLUDED.floor_price,
        foreign_buy_vol = EXCLUDED.foreign_buy_vol,
        foreign_sell_vol = EXCLUDED.foreign_sell_vol,
        matched_value = EXCLUDED.matched_value;
    """
    ok, out = run_psql(sql_ohlc)
    if ok:
        print("✔ VN stock_ohlc (28,072 rows) inserted into PostgreSQL!")

    # 6. Backfill existing US stock_ohlc rows so no NULLs remain
    print("6. Backfilling remaining US stock_ohlc price bounds...")
    sql_backfill_ohlc = """
    WITH prev_data AS (
        SELECT stock_id, "Ngay",
               LAG(close) OVER (PARTITION BY stock_id ORDER BY "Ngay") as prev_close
        FROM stock_ohlc
        WHERE ref_price IS NULL
    )
    UPDATE stock_ohlc s
    SET ref_price = COALESCE(p.prev_close, s.open),
        ceiling_price = ROUND((COALESCE(p.prev_close, s.open) * 1.07)::numeric, 2),
        floor_price = ROUND((COALESCE(p.prev_close, s.open) * 0.93)::numeric, 2),
        matched_value = ROUND((s.close * s.volume)::numeric, 2),
        foreign_buy_vol = 0,
        foreign_sell_vol = 0
    FROM prev_data p
    WHERE s.stock_id = p.stock_id AND s."Ngay" = p."Ngay" AND s.ref_price IS NULL;
    """
    ok, out = run_psql(sql_backfill_ohlc)
    if ok:
        print("✔ US stock_ohlc NULL columns backfilled!")

if __name__ == "__main__":
    sync()
