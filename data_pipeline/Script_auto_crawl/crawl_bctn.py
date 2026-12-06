"""Tải BCTN (báo cáo thường niên, PDF) cho 48 mã. Dùng lại BCTNCrawler trong Data_Folder/BCTNupdate (chỉ phần CPU).

    python crawl_bctn.py                       # năm tài chính trước + năm nay (mặc định cho timer)
    python crawl_bctn.py --years 2020:2025     # tải bù một lần (máy này chưa có PDF nào)
    python crawl_bctn.py --tickers FPT --years 2024

Kết quả: data/bctn/<mã>/<năm>/raw.pdf + source_meta.json; data/bctn/status.parquet, khóa (stock_id, fiscal_year),
cột khớp esg.esg_report_registry_v32: report_id (REP_<mã>_<năm>_v1), stock_id, fiscal_year, report_type, source_url, pdf_sha256.
Không chạy bước trích xuất ESG (cần GPU/Qwen).
"""
import argparse
import hashlib
import json
import os
from contextlib import contextmanager
from datetime import date

import pandas as pd

from common import DATA, DATA_FOLDER, PROJECT, add_path, setup_log, tickers, upsert_parquet

BCTN = DATA_FOLDER / "BCTNupdate"
if not BCTN.exists():  # bố cục thư mục nộp (data_pipeline/)
    BCTN = PROJECT / "bctn_esg" / "esg_bctn_pipeline"
add_path(BCTN)
os.chdir(BCTN)  # config/ và src.config.get_base_dir() đọc theo gói BCTNupdate
from src.crawler import BCTNCrawler  # noqa: E402  (không import orchestrator/subagent_extractor: kéo torch/GPU)
from src.schemas import SourceTier  # noqa: E402
import src.source_validator as sv  # noqa: E402

OUT = DATA / "bctn"
log = setup_log("bctn")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_years(text):
    if ":" in text:
        a, b = text.split(":")
        return list(range(int(a), int(b) + 1))
    return [int(y) for y in text.split(",")]


@contextmanager
def without_toc_rejection():
    """Mục lục BCTN nào cũng có "Báo cáo quản trị công ty", nhiều BCTN có "Nghị quyết ĐHĐCĐ" nên luật loại của
    validator gốc loại nhầm (vd VNM, PNJ 2025). Chỉ bỏ các luật "quản trị"/"nghị quyết" trong lúc kiểm PDF Vietstock
    *_Baocaothuongnien_* (tên file đã khẳng định loại tài liệu). Các kiểm tra khác (>=10 trang: loại được thông báo
    kèm link như CII/SBT 2025, năm, mã, bản cáo bạch, BCTC quý) giữ nguyên.
    Không kiểm chữ trên bìa được: nhiều BCTN là PDF ảnh hoặc font mã hóa lạ (PVD, DCM, LPB 2025 không trích được chữ)."""
    saved = list(sv.REJECTION_PATTERNS)
    sv.REJECTION_PATTERNS[:] = [p for p in saved if "quản" not in p.pattern and "nghị" not in p.pattern]
    try:
        yield
    finally:
        sv.REJECTION_PATTERNS[:] = saved


def vietstock_static(crawler, ticker, year, target):
    """Nguồn dự phòng: kho PDF tĩnh của Vietstock (các nguồn tìm kiếm trong crawler gốc thường không ra kết quả).
    Kiểm tra bằng bộ validate của crawler gốc. Trả về (metadata hoặc None, lý do)."""
    reason = "Vietstock: không có file"
    for ex in ("HOSE", "HNX", "UPCOM"):
        url = f"https://static2.vietstock.vn/data/{ex}/{year}/BCTN/VN/{ticker}_Baocaothuongnien_{year}.pdf"
        with without_toc_rejection():
            ok, meta, why = crawler.download_and_validate(url, ticker, year, target, "static2.vietstock.vn",
                                                          SourceTier.VIETSTOCK.value)
        if ok:
            return meta, "Vietstock static"
        if "404" not in str(why) and "status" not in str(why).lower():
            reason = f"Vietstock {ex}: {why}"
    return None, reason


def saved_url(meta_file):
    try:
        return json.loads(meta_file.read_text(encoding="utf-8")).get("source_url")
    except (OSError, ValueError):
        return None


def crawl_one(crawler, ticker, year, target):
    """Crawler gốc trước, không được thì kho tĩnh Vietstock. Trả về (status, message, source_url)."""
    try:
        status, meta, msg = crawler.crawl_report(ticker, year, target)
        status = status.value if hasattr(status, "value") else str(status)
        if status != "AVAILABLE":
            vs_meta, vs_msg = vietstock_static(crawler, ticker, year, target)
            if vs_meta:
                status, msg, meta = "AVAILABLE", vs_msg, vs_meta
            else:
                msg = f"{msg}; {vs_msg}"
        return status, msg, getattr(meta, "source_url", None)
    except Exception as e:
        return "ERROR", str(e), None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", nargs="*")
    ap.add_argument("--years", default=None, help="vd 2025 | 2024,2025 | 2020:2025 (mặc định: năm trước, năm nay)")
    a = ap.parse_args(argv)
    this_year = date.today().year
    years = parse_years(a.years) if a.years else [this_year - 1, this_year]
    crawler = BCTNCrawler()
    rows = []
    try:
        for t in tickers(a.tickers):
            for y in years:
                target = OUT / t / str(y)
                if (target / "raw.pdf").exists():  # kiểm tra "đã có" trong crawler gốc hỏng (thiếu import json) nên tự kiểm
                    status, msg, url = "AVAILABLE", "đã có", saved_url(target / "source_meta.json")
                else:
                    status, msg, url = crawl_one(crawler, t, y, target)
                    log.info("%s %s: %s %s", t, y, status, msg)
                pdf = target / "raw.pdf"
                rows.append({"report_id": f"REP_{t}_{y}_v1", "stock_id": t, "fiscal_year": y,
                             "report_type": "ANNUAL_REPORT", "source_url": url,
                             "pdf_sha256": sha256(pdf) if pdf.exists() else None,
                             "pdf_path": str(pdf) if pdf.exists() else None, "crawl_status": status, "message": msg,
                             "checked_at": pd.Timestamp.now(tz="Asia/Ho_Chi_Minh")})
    finally:  # bị dừng giữa chừng vẫn lưu trạng thái các báo cáo đã kiểm
        total, _ = upsert_parquet(OUT / "status.parquet", pd.DataFrame(rows), ["stock_id", "fiscal_year"])
    got = sum(r["crawl_status"] == "AVAILABLE" for r in rows)
    errors = sum(r["crawl_status"] == "ERROR" for r in rows)
    log.info("BCTN: kiểm tra %d (mã, năm), có %d, lỗi %d; status.parquet %d dòng", len(rows), got, errors, total)
    if rows and errors == len(rows):
        raise SystemExit("BCTN: mọi lượt đều lỗi (mạng?)")


if __name__ == "__main__":
    main()
