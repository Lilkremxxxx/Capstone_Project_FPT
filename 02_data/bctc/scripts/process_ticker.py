# -*- coding: utf-8 -*-
"""Batch processor for all financial reports of a specific ticker (2020-2026)."""

import os
import sys
import glob
import time
import argparse
from typing import List, Tuple

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from process_bctc import process_single_pdf


def find_ticker_pdfs(ticker: str, start_year: int = 2020, end_year: int = 2026) -> List[Tuple[str, str, int, str]]:
    """Finds and sorts all PDF filings for a given ticker within specified year range."""
    results = []
    pattern = os.path.join("data", "raw", "pdf", "**", ticker.upper(), "*.pdf")
    matches = glob.glob(pattern, recursive=True)

    for p in matches:
        norm = os.path.normpath(p)
        parts = norm.split(os.sep)
        # expected: data/raw/pdf/<YEAR>/<QUARTER>/<TICKER>/<hash>.pdf
        year = None
        quarter = None
        for i, part in enumerate(parts):
            if part.isdigit() and len(part) == 4:
                year = int(part)
                if i + 1 < len(parts) and parts[i + 1].upper().startswith("Q"):
                    quarter = parts[i + 1].upper()
                break

        if year and start_year <= year <= end_year:
            results.append((p, ticker.upper(), year, quarter or "Q1"))

    # Sort chronologically by year, quarter
    q_order = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}
    results.sort(key=lambda x: (x[2], q_order.get(x[3], 0)))
    return results


def main():
    parser = argparse.ArgumentParser(description="Process all BCTC reports for a ticker")
    parser.add_argument("--ticker", type=str, required=True, help="Stock ticker (e.g., HPG, FPT, MWG)")
    parser.add_argument("--start-year", type=int, default=2020, help="Start year (default 2020)")
    parser.add_argument("--end-year", type=int, default=2026, help="End year (default 2026)")
    parser.add_argument("--model", type=str, default="qwen2.5vl:7b", help="VLM model name")
    parser.add_argument("--host", type=str, default="http://localhost:11434", help="Ollama host")
    parser.add_argument("--output-dir", type=str, default="output", help="Output directory")
    parser.add_argument("--force-refresh", action="store_true", help="Force refresh OCR cache")
    parser.add_argument("--skip-existing", action="store_true", default=True, help="Skip if full_text and summary already exist (default: True)")

    args = parser.parse_args()
    ticker = args.ticker.upper()
    pdfs = find_ticker_pdfs(ticker, args.start_year, args.end_year)

    print(f"============================================================")
    print(f"[*] BATCH PROCESSING TICKER: {ticker}")
    print(f"[*] Found {len(pdfs)} filings between {args.start_year} and {args.end_year}")
    print(f"============================================================")

    if not pdfs:
        print(f"[-] No PDFs found for ticker {ticker} in range {args.start_year}-{args.end_year}")
        sys.exit(1)

    for idx, (p, t, y, q) in enumerate(pdfs, 1):
        full_text_path = os.path.join(args.output_dir, f"{t.lower()}_{q.lower()}_{y}_full_text.md")
        summary_path = os.path.join(args.output_dir, f"{t.lower()}_{q.lower()}_{y}_summary.md")
        if args.skip_existing and not args.force_refresh and os.path.exists(full_text_path) and os.path.exists(summary_path):
            print(f"\n⏩ [{idx}/{len(pdfs)}] SKIP {t} {q}/{y} - output already exists ({summary_path})")
            continue

        print(f"\n---> [{idx}/{len(pdfs)}] Processing {t} {q}/{y} ({p})")
        t0 = time.time()
        try:
            res = process_single_pdf(
                pdf_path=p,
                ticker=t,
                year=y,
                quarter=q,
                model=args.model,
                host=args.host,
                output_dir=args.output_dir,
                force_refresh=args.force_refresh
            )
            elapsed = time.time() - t0
            is_valid = res.get("audit_passed", False)
            rules_p = res.get("audit_rules_passed", 0)
            status_sym = "✅" if is_valid else "⚠️"
            print(f"{status_sym} Finished {t} {q}/{y} in {elapsed:.1f}s | Accounting rules passed: {rules_p}")
        except Exception as e:
            print(f"❌ Error processing {t} {q}/{y}: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n============================================================")
    print(f"[*] FINISHED ALL {len(pdfs)} FILINGS FOR {ticker}")
    print(f"============================================================")


if __name__ == "__main__":
    main()
