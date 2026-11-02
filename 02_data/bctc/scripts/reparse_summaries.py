"""
Utility script to re-parse tables and re-generate summary.md files from existing full_text.md files
using the latest TableValueParser and AccountingMathValidator rules.
Zero VLM inference cost; runs deterministically in < 1 second.
"""

import os
import sys
import glob
import re
import argparse
from typing import Dict

# Set utf-8 stdout
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.abspath("."))

from financial_pipeline.src.processing.table_parser import TableValueParser
from financial_pipeline.src.pipeline.accounting_math_validator import AccountingMathValidator
from process_bctc import write_grounded_summary


def reparse_ticker(ticker: str, output_dir: str = "output"):
    ft_dir = os.path.join(output_dir, "full_text") if os.path.isdir(os.path.join(output_dir, "full_text")) else output_dir
    sm_dir = os.path.join(output_dir, "summary") if os.path.isdir(os.path.join(output_dir, "summary")) else output_dir
    pattern = os.path.join(ft_dir, f"{ticker.lower()}_*_full_text.md")
    files = glob.glob(pattern)
    print(f"[*] Found {len(files)} full_text files for {ticker.upper()} in {ft_dir}")

    updated = 0
    for full_text_path in sorted(files):
        filename = os.path.basename(full_text_path)
        # Match pattern: {ticker}_{quarter}_{year}_full_text.md
        m = re.match(rf"^{ticker.lower()}_(q\d)_(\d{{4}})_full_text\.md$", filename)
        if not m:
            continue
        quarter = m.group(1).upper()
        year = int(m.group(2))

        summary_path = os.path.join(sm_dir, f"{ticker.lower()}_{quarter.lower()}_{year}_summary.md")

        with open(full_text_path, "r", encoding="utf-8") as f:
            full_text_content = f.read()

        stmts = TableValueParser.parse_all_statements(full_text_content)
        bs = stmts["bs"]
        inc = stmts["inc"]
        cf = stmts["cf"]

        audit_report = AccountingMathValidator.run_full_audit(
            bs=bs,
            inc=inc,
            cf=cf,
            notes={"cash_total": bs.get("110", 0)}
        )

        write_grounded_summary(
            summary_path=summary_path,
            ticker=ticker.upper(),
            year=year,
            quarter=quarter,
            model="qwen2.5vl:7b",
            bs=bs,
            inc=inc,
            cf=cf,
            audit=audit_report,
            full_text_content=full_text_content
        )
        updated += 1
        print(f"  [+] Reparsed {ticker.upper()} {quarter}/{year}: {audit_report.rules_passed}/{audit_report.rules_total} rules passed ({'PASS' if audit_report.is_critical_valid else 'FAIL'})")

    print(f"[OK] Completed re-parsing {updated} files for {ticker.upper()}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reparse tables from existing full_text markdown files")
    parser.add_argument("--ticker", required=True, help="Stock ticker (e.g., FPT, HPG)")
    parser.add_argument("--output-dir", default="output", help="Output directory containing files")
    args = parser.parse_args()

    reparse_ticker(args.ticker, args.output_dir)
