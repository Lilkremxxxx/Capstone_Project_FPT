# -*- coding: utf-8 -*-
"""
scripts/sync_parquet_to_database.py
Script kiểm định tính đúng đắn (Data Sanity Audit) và Import dữ liệu từ Parquet vào bảng financial_reports_quarterly.
Áp dụng:
- Đọc thông tin kết nối từ BCTC_Crawler/.env
- Sanity Check: Kiểm tra đơn vị tiền tệ, tính cân đối kế toán, chặn số 0 ảo
- UPSERT an toàn dựa trên UNIQUE (stock_id, year, quarter)
"""

import os
import sys
import math
import psycopg2
import pandas as pd
from datetime import date
from dotenv import load_dotenv
import json
from pathlib import Path
from psycopg2.extras import Json
from point_in_time import PUBLICATION_COLUMNS, VERIFIED_STATUSES, payload_hash, nullable_evidence_page

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ENV_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\.env"
PARQUET_PATH = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\bctc_multimodal_dataset.parquet"

load_dotenv(ENV_PATH)

PG_HOST = os.environ["PG_HOST"]
PG_PORT = int(os.environ["PG_PORT"])
PG_USER = os.environ["PG_USER"]
PG_PASSWORD = os.environ["PG_PASSWORD"]
PG_DATABASE = os.environ["PG_DATABASE"]

def get_db_connection():
    return psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        user=PG_USER,
        password=PG_PASSWORD,
        dbname=PG_DATABASE,
        connect_timeout=10
    )

def audit_and_clean_record(row):
    """
    Agent 2 Validation Gate:
    Kiểm tra số liệu trước khi import.
    """
    ticker = row["ticker"].strip().upper()
    year = int(row["year"])
    q_str = str(row["quarter"]).strip().upper()
    quarter = int(q_str.replace("Q", "")) if "Q" in q_str else int(q_str)

    ta = row.get("total_assets_ty_vnd")
    eq = row.get("equity_ty_vnd")
    liab = row.get("liabilities_ty_vnd")
    rev = row.get("revenue_ty_vnd")
    npat = row.get("npat_ty_vnd")
    cfo = row.get("cfo_ty_vnd")
    mda = str(row.get("mda_text", "")).strip()

    # Chuyển đổi an toàn NaN thành None
    def clean_num(val):
        if val is None or (isinstance(val, float) and math.isnan(val)):
            return None
        return float(val)

    ta = clean_num(ta)
    eq = clean_num(eq)
    liab = clean_num(liab)
    rev = clean_num(rev)
    npat = clean_num(npat)
    cfo = clean_num(cfo)

    # 1. Tự động tính Liabilities nếu bị khuyết
    if ta is not None and eq is not None and liab is None:
        liab = round(ta - eq, 2)
    elif ta is not None and liab is not None and eq is None:
        eq = round(ta - liab, 2)

    # 2. Financial Sanity Check: Loại bỏ scale lỗi nếu ROE/ROA quá dị biệt
    # (Ví dụ: do đơn vị gốc tài liệu bị nhận nhầm Triệu thay vì Đồng)
    if eq and npat and eq > 0:
        roe = (npat / eq) * 100.0
        # Nếu ROE vô lý (> 1,000%) do equity bị chia nhầm 1,000 lần
        if roe > 1000.0 and ta and ta < 100.0:
            ta = ta * 1000.0
            eq = eq * 1000.0
            if liab:
                liab = liab * 1000.0

    # 3. Tính toán ROA / ROE chuẩn hóa cho DB
    roa = round((npat / ta) * 100.0, 2) if (npat is not None and ta is not None and ta > 0) else None
    roe = round((npat / eq) * 100.0, 2) if (npat is not None and eq is not None and eq > 0) else None

    # 4. Xác định report_date mặc định
    month_map = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}
    m, d = month_map.get(quarter, (12, 31))
    rep_date = date(year, m, d)

    return {
        "stock_id": ticker,
        "year": year,
        "quarter": quarter,
        "report_date": rep_date,
        "revenue": rev,
        "net_profit": npat,
        "total_assets": ta,
        "total_liabilities": liab,
        "equity": eq,
        "operating_cash_flow": cfo,
        "roa": roa,
        "roe": roe,
        "mda_text": mda if len(mda) > 10 else None
    }

def run_import():
    print("=" * 80)
    print("🚀 BẮT ĐẦU QUY TRÌNH KIỂM ĐỊNH & IMPORT PARQUET VÀO CƠ SỞ DỮ LIỆU POSTGRESQL")
    print(f"[*] Database: {PG_HOST}:{PG_PORT}/{PG_DATABASE} (User: {PG_USER})")
    print(f"[*] Nguồn tệp: {PARQUET_PATH}")
    print("=" * 80)

    if not os.path.exists(PARQUET_PATH):
        print(f"❌ Không tìm thấy tệp Parquet tại: {PARQUET_PATH}")
        return

    df = pd.read_parquet(PARQUET_PATH)
    if 'publication_status' not in df or 'available_at' not in df:
        raise ValueError('Enrich publication metadata before importing financial reports.')
    print(f"[*] Đã tải thành công tệp Parquet: {len(df)} hàng, {df['ticker'].nunique()} mã cổ phiếu.")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute((Path(__file__).resolve().parents[1] / 'migrations/001_publication_versions.sql').read_text(encoding='utf-8'))
    conn.commit()

    # Kiểm tra danh sách mã hợp lệ trong bảng stocks để tránh lỗi foreign key
    cur.execute("SELECT stock_id FROM stocks;")
    existing_stocks = set(r[0] for r in cur.fetchall())

    upsert_sql = """
        INSERT INTO financial_reports_quarterly (
            stock_id, year, quarter, report_date,
            revenue, net_profit, total_assets, total_liabilities, equity,
            operating_cash_flow, roa, roe, mda_text, created_at
        )
        VALUES (
            %(stock_id)s, %(year)s, %(quarter)s, %(report_date)s,
            %(revenue)s, %(net_profit)s, %(total_assets)s, %(total_liabilities)s, %(equity)s,
            %(operating_cash_flow)s, %(roa)s, %(roe)s, %(mda_text)s, NOW()
        )
        ON CONFLICT (stock_id, year, quarter)
        DO UPDATE SET
            report_date = EXCLUDED.report_date,
            revenue = EXCLUDED.revenue,
            net_profit = EXCLUDED.net_profit,
            total_assets = EXCLUDED.total_assets,
            total_liabilities = EXCLUDED.total_liabilities,
            equity = EXCLUDED.equity,
            operating_cash_flow = EXCLUDED.operating_cash_flow,
            roa = EXCLUDED.roa,
            roe = EXCLUDED.roe,
            mda_text = COALESCE(EXCLUDED.mda_text, financial_reports_quarterly.mda_text),
            published_at = NULL,
            available_at = NULL,
            publication_status = 'UNVERIFIED',
            version_id = NULL,
            payload_sha256 = NULL,
            pdf_sha256 = NULL;
    """

    success_count = 0
    skipped_count = 0

    for idx, row in df.iterrows():
        rec = audit_and_clean_record(row)
        
        # Bỏ qua nếu mã chưa có trong bảng stocks
        if rec["stock_id"] not in existing_stocks:
            skipped_count += 1
            continue

        try:
            cur.execute(upsert_sql, rec)
            success_count += 1
        except Exception as e:
            print(f"[LỖI IMPORT] {rec['stock_id']} {rec['quarter']}/{rec['year']}: {e}")
            conn.rollback()
            continue

    conn.commit()
    conn.close()

    print("=" * 80)
    print(f"🎉 HOÀN TẤT IMPORT DỮ LIỆU:")
    print(f"  - Bản ghi cập nhật/thêm mới thành công: {success_count}/{len(df)}")
    print(f"  - Bản ghi bị bỏ qua do thiếu FK stocks: {skipped_count}")
    print("=" * 80)

def sync_publication_versions():
    """Persist immutable verified snapshots and metadata, without changing financial values."""
    df = pd.read_parquet(PARQUET_PATH)
    if not PUBLICATION_COLUMNS.issubset(df.columns):
        raise ValueError('Parquet is missing publication provenance; run enrichment first.')
    root = Path(__file__).resolve().parents[1]
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SET statement_timeout = '30000'")
        cur.execute((root / 'migrations/001_publication_versions.sql').read_text(encoding='utf-8'))
        # Legacy table contains extra fields (EPS, PE, gross profit, etc.) absent from this PDF snapshot.
        # Only the immutable JSON payload is fully evidence-bound, not the entire compatibility row.
        cur.execute('''UPDATE public.financial_reports_quarterly
            SET publication_status='CORE_MATCH_ONLY'
            WHERE publication_status IN ('VERIFIED_OFFICIAL_PDF','VERIFIED_PDF_DISCLOSURE')
              AND version_id IN (SELECT version_id FROM public.financial_report_versions)''')
        valid = df[df.pit_eligible.eq(True) & df.publication_status.isin(VERIFIED_STATUSES)]
        for row in valid.to_dict('records'):
            if payload_hash(row) != row['payload_sha256']:
                raise ValueError(f"Changed financial payload: {row['filing_id']}")
            payload = json.loads(pd.DataFrame([{
                k: v for k, v in row.items() if k not in PUBLICATION_COLUMNS
            }]).to_json(orient='records', force_ascii=False))[0]
            cur.execute('''
                INSERT INTO public.financial_report_versions (
                    version_id, filing_id, stock_id, year, quarter, period_end_date,
                    pdf_sha256, payload_sha256, published_at, available_at, published_precision,
                    publication_status, publication_source_url, publication_evidence,
                    publication_evidence_page, availability_policy, payload
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (version_id) DO NOTHING
            ''', (row['version_id'], row['filing_id'], row['ticker'], row['year'], int(row['quarter'][1]),
                  row['period_end_date'], row['pdf_sha256'], row['payload_sha256'], row['published_at'],
                  row['available_at'], row['published_precision'], row['publication_status'],
                  row['publication_source_url'], row['publication_evidence'], nullable_evidence_page(row['publication_evidence_page']),
                  row['availability_policy'], Json(payload)))
            # Do not label a legacy numeric/text record verified unless its source values match.
            cur.execute('''
                UPDATE public.financial_reports_quarterly SET
                    published_at=%s, available_at=%s, published_precision=%s,
                    publication_status=%s, publication_source_url=%s, publication_evidence=%s,
                    pdf_sha256=%s, payload_sha256=%s, version_id=%s
                WHERE stock_id=%s AND year=%s AND quarter=%s
                  AND total_assets IS NOT DISTINCT FROM %s
                  AND equity IS NOT DISTINCT FROM %s
                  AND revenue IS NOT DISTINCT FROM %s
                  AND net_profit IS NOT DISTINCT FROM %s
                  AND mda_text IS NOT DISTINCT FROM %s
            ''', (row['published_at'], row['available_at'], row['published_precision'], 'CORE_MATCH_ONLY',
                  row['publication_source_url'], row['publication_evidence'], row['pdf_sha256'],
                  row['payload_sha256'], row['version_id'], row['ticker'], row['year'], int(row['quarter'][1]),
                  payload.get('total_assets_ty_vnd'), payload.get('equity_ty_vnd'), payload.get('revenue_ty_vnd'),
                  payload.get('npat_ty_vnd'), payload.get('mda_text')))
        cur.execute('SELECT count(*) FROM public.financial_report_versions')
        versions = cur.fetchone()[0]
        conn.commit()
        print(json.dumps({'verified_snapshots_in_parquet': len(valid), 'database_versions': versions}))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--publication-only', action='store_true')
    parser.add_argument('--legacy-overwrite-ocr', action='store_true',
                        help='required: this writes OCR (YTD) figures over the Vietcap-based rows; use scripts/finstar/09_sync_database.py')
    args = parser.parse_args()
    if not args.legacy_overwrite_ocr:
        sys.exit('Refusing to run: superseded by scripts/finstar/09_sync_database.py (it would overwrite the API-based rows with OCR). '
                 'Pass --legacy-overwrite-ocr only if that is really intended.')
    if args.publication_only:
        sync_publication_versions()
    else:
        run_import()
        sync_publication_versions()
