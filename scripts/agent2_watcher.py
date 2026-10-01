#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
agent2_watcher.py — Independent watcher for Agent 2 (Benchmark Evaluator).
Monitors output filings and triggers evaluation every 20% completion milestone.
"""

import time
import sys
import os
import subprocess
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_ROOT = ROOT / "BCTC_Theo_Ma" / "PC_Tuan"


def watch_ticker(ticker: str = "MSN", data_root: Path = DEFAULT_DATA_ROOT, interval_sec: int = 45):
    ticker = ticker.upper()
    ticker_dir = data_root / ticker
    raw_dir = ticker_dir / f"{ticker}_raw"
    output_dir = ticker_dir / f"{ticker}_output"
    summary_dir = output_dir / "summary"
    full_text_dir = output_dir / "full_text"
    eval_dir = output_dir / "evaluation"
    eval_dir.mkdir(parents=True, exist_ok=True)

    # Count total PDFs for ticker
    total_pdfs = len(list(raw_dir.glob("*.pdf")))
    if total_pdfs == 0:
        print(f"[AGENT 2 WATCHER] No PDFs found in {raw_dir}")
        return

    milestones = [
        int(total_pdfs * 0.20),
        int(total_pdfs * 0.40),
        int(total_pdfs * 0.60),
        int(total_pdfs * 0.80),
        total_pdfs
    ]
    # Deduplicate and sort
    milestones = sorted(list(set(m for m in milestones if m > 0)))
    checked_milestones = set()

    print(f"[*] [AGENT 2 WATCHER] Monitoring {ticker} (Total: {total_pdfs} filings)")
    print(f"[*] Milestones (every ~20%): {milestones}")

    while True:
        # Count completed pairs (both summary and full_text non-empty)
        completed = 0
        if summary_dir.exists() and full_text_dir.exists():
            for sm in summary_dir.glob(f"{ticker.lower()}_*_summary.md"):
                stem = sm.stem.replace("_summary", "")
                ft = full_text_dir / f"{stem}_full_text.md"
                if sm.stat().st_size > 0 and ft.exists() and ft.stat().st_size > 0:
                    completed += 1

        pct = (completed / total_pdfs) * 100
        # Check against milestones
        for m in milestones:
            if completed >= m and m not in checked_milestones:
                checked_milestones.add(m)
                milestone_pct = int((m / total_pdfs) * 100)
                print(f"\n{'='*65}")
                print(f"🔍 [AGENT 2 BENCHMARK EVALUATOR] MILESTONE REACHED: {milestone_pct}% ({completed}/{total_pdfs} filings)")
                print(f"[*] Executing independent benchmark audit on {completed} completed filings...")

                cmd = [
                    sys.executable,
                    str(ROOT / "scripts" / "evaluate_ticker.py"),
                    "--ticker", ticker,
                    "--data-root", str(data_root),
                    "--only-completed"
                ]
                res = subprocess.run(cmd, cwd=str(ROOT))
                print(f"[*] Milestone {milestone_pct}% audit finished with exit code {res.returncode}")
                print(f"{'='*65}\n")

        if completed >= total_pdfs:
            print(f"[AGENT 2 WATCHER] All {total_pdfs} filings completed. Performing final audit...")
            cmd = [
                sys.executable,
                str(ROOT / "scripts" / "evaluate_ticker.py"),
                "--ticker", ticker,
                "--data-root", str(data_root)
            ]
            subprocess.run(cmd, cwd=str(ROOT))
            print(f"[AGENT 2 WATCHER] Final audit complete. Exiting watcher.")
            break

        time.sleep(interval_sec)


if __name__ == "__main__":
    ticker = sys.argv[1] if len(sys.argv) > 1 else "MSN"
    watch_ticker(ticker)
