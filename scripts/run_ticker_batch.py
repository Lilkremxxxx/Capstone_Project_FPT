#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run_ticker_batch.py — Batch runner cho pipeline OCR theo mã cổ phiếu.

Output structure:
  BCTC_Theo_Ma/{TICKER}/{TICKER}_raw/       <- PDF gốc (đã có sẵn)
  BCTC_Theo_Ma/{TICKER}/{TICKER}_output/
    full_text/   <- {ticker}_{qx}_{yyyy}_full_text.md
    summary/     <- {ticker}_{qx}_{yyyy}_summary.md

Usage:
  python scripts/run_ticker_batch.py --tickers ACB BID CTG
  python scripts/run_ticker_batch.py --dry-run
"""

import os
import sys
import glob
import argparse
import subprocess
import re
from pathlib import Path
import fitz

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── Paths ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent            # BCTC_Crawler/
BASE_TICKERS = ROOT / "BCTC_Theo_Ma"
CACHE_DIR    = ROOT / ".cache_ocr"
PROCESS_PY   = ROOT / "process_bctc.py"
EVALUATE_PY  = ROOT / "scripts" / "evaluate_ticker.py"

# ── Machine partitions (adjust per machine running the job) ─────────────
ALL_TICKERS = ["CII", "DXG", "FPT", "HAG", "HPG", "ITA", "KBC", "MWG",
               "NVL", "SBT", "VHM", "VIC", "VNM", "DGC", "DCM", "DPM"]


def parse_period(pdf_path: str) -> tuple[int, str]:
    """Parse the canonical TICKER_Qn_YYYY filename; fail closed otherwise."""
    match = re.fullmatch(r"[A-Z0-9]+_(Q[1-4])_(20\d{2})", Path(pdf_path).stem.upper())
    if not match:
        raise ValueError(f"Cannot infer period from PDF filename: {Path(pdf_path).name}")
    quarter, year = match.groups()
    return int(year), quarter


def get_missing_quarters(ticker: str, data_root: str | Path | None = None) -> list[str]:
    """Return absent or objectively incomplete/failed outputs for reprocessing."""
    T = ticker.upper()
    ticker_root = Path(data_root) if data_root is not None else BASE_TICKERS
    raw_dir = ticker_root / T / f"{T}_raw"
    output_dir = ticker_root / T / f"{T}_output"
    ft_dir = output_dir / "full_text"
    summary_dir = output_dir / "summary"

    if not raw_dir.exists():
        raise FileNotFoundError(f"{T}: raw dir not found: {raw_dir}")

    pdfs = sorted(glob.glob(str(raw_dir / "*.pdf")))
    missing = []
    for pdf in pdfs:
        stem = Path(pdf).stem.lower()
        ft_file = ft_dir / f"{stem}_full_text.md"
        summary_file = summary_dir / f"{stem}_summary.md"
        complete = False
        if (ft_file.is_file() and ft_file.stat().st_size > 0 and
                summary_file.is_file() and summary_file.stat().st_size > 0):
            try:
                full_text = ft_file.read_text(encoding="utf-8")
                summary = summary_file.read_text(encoding="utf-8")
                with fitz.open(pdf) as doc:
                    page_total = len(doc)
                page_markers = re.findall(r"^##\s+TRANG\s+\d+\s*/\s*(\d+)", full_text,
                                          re.IGNORECASE | re.MULTILINE)
                rule_score = re.search(r"Tổng số quy tắc kiểm định đạt:\*\*\s*\*\*(\d+)/(\d+)\*\*", summary)
                if rule_score:
                    p_r, t_r = int(rule_score.group(1)), int(rule_score.group(2))
                    has_bad_rules = t_r == 0 or (p_r / t_r < 0.70)
                else:
                    has_bad_rules = True
                has_placeholders = bool(re.search(r"(?<![,\d])(?:1,234,567|2,345,678|-?1,234)(?![,\d])", summary))
                complete = len(page_markers) == page_total and not has_bad_rules and not has_placeholders
            except (OSError, RuntimeError, ValueError):
                complete = False
        if not complete:
            missing.append(pdf)
    return missing


def run_pdf(ticker: str, pdf_path: str, host: str, model: str,
            data_root: str | Path | None = None,
            workers: int = 2, dpi: int = 130):
    T = ticker.upper()
    ticker_root = Path(data_root) if data_root is not None else BASE_TICKERS
    out_dir = str(ticker_root / T / f"{T}_output")
    year, quarter = parse_period(pdf_path)
    (Path(out_dir) / "full_text").mkdir(parents=True, exist_ok=True)
    (Path(out_dir) / "summary").mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable, str(PROCESS_PY),
        "--pdf", pdf_path,
        "--ticker", T,
        "--year", str(year),
        "--quarter", quarter,
        "--output-dir", out_dir,
        "--host", host,
        "--model", model,
        "--workers", str(workers),
        "--dpi", str(dpi)
    ]
    print(f"\n  🚀 Running: {Path(pdf_path).name}")
    result = subprocess.run(cmd, cwd=str(ROOT))
    if result.returncode != 0:
        print(f"  ❌ FAILED: {Path(pdf_path).name} (exit {result.returncode})")
        return False
    else:
        print(f"  ✅ Done: {Path(pdf_path).name}")
        return True


def evaluate_after_ticker(ticker: str, data_root: str | Path | None = None) -> bool:
    """Run independent QA and halt the sequence unless the ticker passes."""
    ticker_root = Path(data_root) if data_root is not None else BASE_TICKERS
    result = subprocess.run([
        sys.executable, str(EVALUATE_PY), "--ticker", ticker,
        "--data-root", str(ticker_root),
    ], cwd=str(ROOT))
    if result.returncode != 0:
        return False
    report = ticker_root / ticker / f"{ticker}_output" / "evaluation" / f"{ticker}_evaluation.json"
    try:
        import json
        decision = json.loads(report.read_text(encoding="utf-8")).get("decision")
    except (OSError, ValueError):
        return False
    print(f"  QA {ticker}: {decision}")
    return decision in ("PASSED_PRODUCTION_READY", "PASS (Production Ready)", "PASS")


def evaluate_milestone(ticker: str, data_root: str | Path | None = None) -> bool:
    """Run independent milestone QA on completed filings so far."""
    ticker_root = Path(data_root) if data_root is not None else BASE_TICKERS
    result = subprocess.run([
        sys.executable, str(EVALUATE_PY), "--ticker", ticker,
        "--data-root", str(ticker_root),
        "--only-completed"
    ], cwd=str(ROOT))
    if result.returncode != 0:
        return False
    report = ticker_root / ticker / f"{ticker}_output" / "evaluation" / f"{ticker}_milestone_evaluation.json"
    try:
        import json
        decision = json.loads(report.read_text(encoding="utf-8")).get("decision")
    except (OSError, ValueError):
        return False
    print(f"  [AGENT 2 QA MILESTONE] {ticker}: {decision}")
    return "PASS" in str(decision).upper() and "FAIL" not in str(decision).upper()


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--tickers", nargs="+", default=ALL_TICKERS,
                        help="Tickers to process (default: PC_Bang allocation)")
    parser.add_argument("--host", default="http://localhost:11434",
                        help="Ollama host (or Gemini endpoint)")
    parser.add_argument("--model", default="qwen2.5vl:7b",
                        help="VLM model name")
    parser.add_argument("--data-root", type=Path, default=BASE_TICKERS,
                        help="Root containing one directory per assigned ticker")
    parser.add_argument("--workers", type=int, default=2,
                        help="Số luồng VLM song song (mặc định: 2)")
    parser.add_argument("--dpi", type=int, default=130,
                        help="DPI render ảnh trang (mặc định: 130)")
    parser.add_argument("--continue-on-blocker", action="store_true",
                        help="Tiếp tục sang mã tiếp theo nếu mã trước gặp lỗi blocker")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print what would run, don't execute")
    args = parser.parse_args(argv)

    args.data_root = args.data_root.resolve()
    tickers = [t.upper() for t in args.tickers]
    print(f"=== BATCH PIPELINE ===")
    print(f"Tickers: {tickers}")
    print(f"Model: {args.model} @ {args.host}")
    print(f"Output base: {args.data_root}")
    print(f"Parallel Workers: {args.workers} | DPI: {args.dpi}")
    print()

    total_pdfs = 0
    for ticker in tickers:
        missing = get_missing_quarters(ticker, args.data_root)
        if not missing:
            print(f"  ✅ {ticker}: all quarters done")
            if not args.dry_run and not evaluate_after_ticker(ticker, args.data_root):
                print(f"  ⛔ {ticker}: QA failed; stopping before next ticker.")
                if not args.continue_on_blocker:
                    break
            continue

        total_missing = len(missing)
        step_20 = max(1, round(total_missing * 0.20))
        processed_in_batch = 0

        print(f"\n{'='*60}")
        print(f"  📁 {ticker}: {total_missing} quarter(s) to process (Agent 2 checks every {step_20} quarters ~20%)")
        ticker_ok = True
        for pdf_path in missing:
            total_pdfs += 1
            processed_in_batch += 1
            if args.dry_run:
                print(f"    [DRY] Would process: {Path(pdf_path).name}")
            else:
                if not run_pdf(ticker, pdf_path, args.host, args.model, args.data_root, workers=args.workers, dpi=args.dpi):
                    ticker_ok = False
                    break

                if processed_in_batch % step_20 == 0 or processed_in_batch == total_missing:
                    pct = int((processed_in_batch / total_missing) * 100)
                    print(f"\n{'='*60}")
                    print(f"🔍 [AGENT 2 — BENCHMARK EVALUATOR] MILESTONE CHECK {pct}% ({processed_in_batch}/{total_missing} filings)")
                    if not evaluate_milestone(ticker, args.data_root):
                        print(f"  ⛔ [AGENT 2 ALERT] Milestone {pct}% failed quality threshold! Stopping batch.")
                        ticker_ok = False
                        break
                    else:
                        print(f"  🟢 [AGENT 2 VERDICT] Milestone {pct}% PASSED quality standards.")
                    print(f"{'='*60}\n")
        if not args.dry_run:
            if not ticker_ok or not evaluate_after_ticker(ticker, args.data_root):
                print(f"  ⛔ {ticker}: QA failed; stopping before next ticker.")
                if not args.continue_on_blocker:
                    break

    print(f"\n=== BATCH COMPLETE: {total_pdfs} PDFs processed ===")


if __name__ == "__main__":
    main()
