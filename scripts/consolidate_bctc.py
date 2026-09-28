"""
Consolidates all Vietnamese Financial Statement (BCTC) PDF files from 2020-2026
into a single root directory organized by stock ticker:
Destination: BCTC_Theo_Ma/{TICKER}/ (inside this repository)
Filename: {TICKER}_{QUARTER}_{YEAR}.pdf

Also copies any available extracted markdown files (_full_text.md, _summary.md)
matching {TICKER}_{QUARTER}_{YEAR}_*.md into the same folder.
"""

import os
from pathlib import Path
import sys
import glob
import shutil
import time
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(__file__).resolve().parents[1]
DEST_ROOT = str(BASE_DIR / "BCTC_Theo_Ma")
SRC_RAW_PDF = str(BASE_DIR / "data" / "raw" / "pdf")
SRC_OUTPUT = str(BASE_DIR / "output")


def consolidate_bctc():
    os.makedirs(DEST_ROOT, exist_ok=True)
    print(f"[*] Destination Directory: {DEST_ROOT}")

    years = [str(y) for y in range(2020, 2027)]
    pdf_files = []
    for y in years:
        pattern = os.path.join(SRC_RAW_PDF, y, "**", "*.pdf")
        pdf_files.extend(glob.glob(pattern, recursive=True))

    print(f"[*] Found {len(pdf_files)} PDF files across {len(years)} years (2020-2026).")

    stats = defaultdict(lambda: {"pdf_count": 0, "quarters": [], "md_count": 0})
    start_time = time.time()
    copied_pdfs = 0

    # 1. Consolidate PDFs
    for pdf_path in pdf_files:
        norm = os.path.normpath(pdf_path)
        parts = norm.split(os.sep)
        try:
            pdf_idx = parts.index("pdf")
            year = parts[pdf_idx + 1]
            quarter = parts[pdf_idx + 2].upper()
            ticker = parts[pdf_idx + 3].upper()
        except (ValueError, IndexError):
            continue

        ticker_dir = os.path.join(DEST_ROOT, ticker, f"{ticker}_raw")
        os.makedirs(ticker_dir, exist_ok=True)

        dest_filename = f"{ticker}_{quarter}_{year}.pdf"
        dest_path = os.path.join(ticker_dir, dest_filename)

        shutil.copy2(pdf_path, dest_path)
        copied_pdfs += 1
        stats[ticker]["pdf_count"] += 1
        stats[ticker]["quarters"].append(f"{year}_{quarter}")

    # 2. Consolidate Extracted Markdown Outputs if available
    copied_mds = 0
    if os.path.exists(SRC_OUTPUT):
        md_files = glob.glob(os.path.join(SRC_OUTPUT, "*.md"))
        for md_path in md_files:
            fname = os.path.basename(md_path)
            # Match {ticker}_{quarter}_{year}_full_text.md or {ticker}_{quarter}_{year}_summary.md
            parts = fname.split("_")
            if len(parts) >= 4:
                ticker = parts[0].upper()
                quarter = parts[1].upper()
                year = parts[2]
                rest = "_".join(parts[3:])

                ticker_root = os.path.join(DEST_ROOT, ticker)
                if os.path.exists(ticker_root):
                    output_type = "full_text" if rest.endswith("_full_text.md") else "summary" if rest.endswith("_summary.md") else None
                    if not output_type:
                        continue
                    ticker_dir = os.path.join(ticker_root, f"{ticker}_output", output_type)
                    os.makedirs(ticker_dir, exist_ok=True)
                    dest_filename = f"{ticker}_{quarter}_{year}_{rest}"
                    dest_path = os.path.join(ticker_dir, dest_filename)
                    shutil.copy2(md_path, dest_path)
                    copied_mds += 1
                    stats[ticker]["md_count"] += 1

    elapsed = time.time() - start_time
    print(f"\n[OK] Successfully consolidated {copied_pdfs} PDFs and {copied_mds} Markdown reports in {elapsed:.2f}s!")
    print(f"[*] Total Tickers: {len(stats)} stocks.")

    # 3. Create a README index in DEST_ROOT
    readme_path = os.path.join(DEST_ROOT, "README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("# KHO LƯU TRỮ BÁO CÁO TÀI CHÍNH TỔNG HỢP THEO MÃ CỔ PHIẾU (2020 – 2026)\n\n")
        f.write(f"- **Tổng số mã cổ phiếu:** {len(stats)} mã\n")
        f.write(f"- **Tổng số tệp BCTC PDF:** {copied_pdfs:,} tệp\n")
        f.write(f"- **Tổng số tệp Markdown trích xuất/kiểm toán:** {copied_mds:,} tệp\n")
        f.write(f"- **Thời gian tổng hợp:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        f.write("## Danh mục BCTC chi tiết theo từng mã\n\n")
        f.write("| STT | Mã Cổ Phiếu | Số lượng BCTC (PDF) | Dải thời gian | Số file MD trích xuất | Thư mục |\n")
        f.write("|:---:|:---:|:---:|:---:|:---:|:---|\n")

        for idx, ticker in enumerate(sorted(stats.keys()), 1):
            s = stats[ticker]
            quarters_sorted = sorted(s["quarters"])
            first_q = quarters_sorted[0] if quarters_sorted else "N/A"
            last_q = quarters_sorted[-1] if quarters_sorted else "N/A"
            time_range = f"{first_q} -> {last_q}"
            f.write(f"| {idx:02d} | **{ticker}** | {s['pdf_count']} kỳ | {time_range} | {s['md_count']} files | `/{ticker}/` |\n")

    print(f"[+] Created index ledger at: {readme_path}")
    return copied_pdfs, copied_mds, len(stats)


if __name__ == "__main__":
    consolidate_bctc()
