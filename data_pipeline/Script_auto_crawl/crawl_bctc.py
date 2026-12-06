"""Crawl BCTC theo quý cho 48 mã. Dùng lại code trong Data_Folder/Data_BCTC/code/scripts, không dùng cache URL cũ.

    python crawl_bctc.py                     # cả 3 phần, mọi mã
    python crawl_bctc.py --tickers FPT --skip-pdf

1. Vietcap IQ: BS/IS/CF/Note của mọi quý  -> data/bctc/vietcap_statements_quarterly.parquet  (khóa ticker, year, quarter)
2. CafeF: tin công bố BCTC của doanh nghiệp -> data/bctc/cafef_filings.parquet  (khóa ticker, url)
3. PDF BCTC các quý gần nhất (đoán URL Vietstock/CafeF) -> data/bctc/pdf/<năm>/<Qn>/<mã>/<sha256>.pdf
Khớp schema bctc trong fin_cap: cột ticker, filing_id (= bctc_filing_id, vd ACB_Q2_2026), tên PDF = bctc_pdf_sha256.
Mã thoát 1 nếu Vietcap lỗi ở hơn nửa số mã (nguồn chính hỏng); PDF không tìm thấy chỉ ghi log.
"""
import argparse
import json
import re
import time
from datetime import date

import pandas as pd
import requests

from common import DATA, DATA_FOLDER, PROJECT, add_path, setup_log, tickers, upsert_parquet

add_path(DATA_FOLDER / "Data_BCTC" / "code" / "scripts")
add_path(PROJECT / "bctc" / "scripts")  # bố cục thư mục nộp (data_pipeline/)
from collect_provider_publication_dates import CAFEF_FEED, UA, cafef_period, parse_cafef_events  # noqa: E402
from fetch_vietcap_statements import SECTIONS, URL, rows_from_payload  # noqa: E402
import download_universe_bctc as dl  # noqa: E402

OUT = DATA / "bctc"
log = setup_log("bctc")


def filing_id(ticker, quarter, year):
    """Cùng định dạng bctc.train_ready_v5.bctc_filing_id, vd ACB_Q2_2026."""
    return f"{ticker}_{quarter}_{year}"


def get(session, url, delay):
    """GET trực tiếp (không cache), 3 lần thử."""
    for attempt in range(3):
        try:
            r = session.get(url, timeout=20)
            r.raise_for_status()
            time.sleep(delay)
            return r.text
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def vietcap(codes, delay):
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json",
                      "Origin": "https://trading.vietcap.com.vn", "Referer": "https://trading.vietcap.com.vn/"})
    records, failed = [], []
    for t in codes:
        try:
            merged = {}
            for section in SECTIONS:
                payload = json.loads(get(s, URL.format(ticker=t, section=section), delay))
                for key, row in rows_from_payload(payload, section).items():
                    merged.setdefault(key, {}).update(row)
            records += [{"ticker": t, "year": y, "quarter": q, "filing_id": filing_id(t, q, y), **row}
                        for (y, q), row in merged.items()]
            last = max(merged) if merged else None
            log.info("Vietcap %s: %d quý, mới nhất %s", t, len(merged), last)
        except Exception as e:
            failed.append(t)
            log.warning("Vietcap %s lỗi: %s", t, e)
    df = pd.DataFrame(records)
    if not df.empty:
        df["crawled_at"] = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh")
    return df, failed


def cafef(codes, delay, pages):
    s = requests.Session()
    s.headers.update({"User-Agent": UA})
    rows, failed = [], []
    for t in codes:
        try:
            for page in range(1, pages + 1):
                batch = parse_cafef_events(get(s, CAFEF_FEED.format(ticker=t, page=page), delay))
                for it in batch:
                    period = cafef_period(it["title"], t)
                    if period:
                        rows.append({"ticker": t, "year": period[0], "quarter": period[1],
                                     "filing_id": filing_id(t, period[1], period[0]), **it})
                if not batch:
                    break
        except Exception as e:
            failed.append(t)
            log.warning("CafeF %s lỗi: %s", t, e)
    return pd.DataFrame(rows), failed


NOT_FILING = re.compile(r"hợp\s+đồng\s+kiểm\s+toán|đơn\s+vị\s+kiểm\s+toán|công\s+ty\s+kiểm\s+toán|thường\s+niên",
                        re.IGNORECASE)


def valid_filings(df):
    """cafef_period (code gốc) nhận nhầm tin "ký hợp đồng kiểm toán BCTC năm 2026", "BCTN 2025 (cập nhật theo BCTC)"
    là BCTC. Bỏ tin thuộc các loại đó và tin công bố trước khi kỳ báo cáo kết thúc (không thể là BCTC của kỳ đó)."""
    if df.empty:
        return df
    period_end = pd.PeriodIndex(df["year"].astype(str) + df["quarter"], freq="Q").end_time.normalize()
    ok = (pd.to_datetime(df["date"]) > period_end) & ~df["title"].str.contains(NOT_FILING)
    return df[ok]


def recent_quarters(today, n):
    """n quý đã kết thúc gần nhất, mới nhất trước: [(năm, 'Qk'), ...]."""
    y, q = today.year, (today.month - 1) // 3  # quý hiện tại chưa kết thúc
    out = []
    for _ in range(n):
        if q == 0:
            y, q = y - 1, 4
        out.append((y, f"Q{q}"))
        q -= 1
    return out


def pdfs(codes, quarters):
    dl.DATA_DIR = str(OUT / "pdf")  # module gốc ghi vào Data_BCTC/code/data; đổi sang thư mục của job
    s = requests.Session()
    found = 0
    for y, q in quarters:
        for t in codes:
            _, _, _, status = dl.download_single_target(t, y, q, s)
            if "NOT_FOUND" not in status:
                found += 1
            if "DOWNLOADED" in status:
                log.info("PDF %s %s/%s: %s", t, q, y, status)
    log.info("PDF: có %d/%d (mã x quý) cho %s", found, len(codes) * len(quarters), quarters)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", nargs="*")
    ap.add_argument("--delay", type=float, default=0.6)
    ap.add_argument("--cafef-pages", type=int, default=2)
    ap.add_argument("--pdf-quarters", type=int, default=2, help="số quý gần nhất cần tìm PDF")
    ap.add_argument("--skip-pdf", action="store_true")
    a = ap.parse_args(argv)
    codes = tickers(a.tickers)

    df, failed = vietcap(codes, a.delay)
    total, new = upsert_parquet(OUT / "vietcap_statements_quarterly.parquet", df, ["ticker", "year", "quarter"])
    log.info("Vietcap: %d dòng, %d (mã, quý) mới, lỗi %d mã %s", total, new, len(failed), failed)

    filings, cafef_failed = cafef(codes, a.delay, a.cafef_pages)
    path = OUT / "cafef_filings.parquet"
    old = pd.read_parquet(path) if path.exists() else filings.iloc[:0]
    merged = pd.concat([old, filings], ignore_index=True).drop_duplicates(["ticker", "url"], keep="last")
    kept = valid_filings(merged)  # lọc cả dòng cũ (ghi trước khi có bộ lọc)
    total, _ = upsert_parquet(path, kept, ["ticker", "url"], replace=True)
    log.info("CafeF filings: %d dòng (bỏ %d tin không phải BCTC), lỗi %d mã %s",
             total, len(merged) - len(kept), len(cafef_failed), cafef_failed)

    if not a.skip_pdf:
        pdfs(codes, recent_quarters(date.today(), a.pdf_quarters))

    if len(failed) > len(codes) / 2 or len(cafef_failed) == len(codes):
        raise SystemExit(f"Nguồn chính hỏng: Vietcap lỗi {len(failed)}/{len(codes)} mã, CafeF lỗi {len(cafef_failed)}")


if __name__ == "__main__":
    main()
