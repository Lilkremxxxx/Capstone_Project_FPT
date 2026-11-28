"""
Orchestrator CLI for Vietnam Annual Report (BCTN) Pipeline.
Coordinates single or multi-ticker processing, year ranges, resumption,
and dataset summary generation.

CLI Examples:
  python -m src.orchestrator --ticker FPT --year 2023
  python -m src.orchestrator --ticker FPT --years 2020:2025
  python -m src.orchestrator --all --years 2020:2025
  python -m src.orchestrator --all --year 2026
  python -m src.orchestrator --resume
  python -m src.orchestrator --summary
  python -m src.orchestrator --retry-manual-review
"""

import argparse
import json
import sys
import logging
from pathlib import Path
from typing import List

from src.universe import get_universe_tickers
from src.qwen_engine import QwenVLEngine
from src.subagent_extractor import ReportExtractor
from src.summary import PipelineSummarizer
from src.schemas import PipelineStatus

# Setup root logging
log_dir = Path("logs")
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("bctn.orchestrator")


def parse_year_arg(year_str: str) -> List[int]:
    """Parses year argument like '2023', '2020:2025', or '2020,2021,2022'."""
    if ":" in year_str:
        parts = year_str.split(":")
        start, end = int(parts[0]), int(parts[1])
        return list(range(start, end + 1))
    elif "," in year_str:
        return [int(y.strip()) for y in year_str.split(",")]
    else:
        return [int(year_str)]


def main():
    parser = argparse.ArgumentParser(description="Vietnam Annual Report Qwen2.5-VL-7B Data Pipeline")
    parser.add_argument("--ticker", type=str, help="Specific ticker symbol (e.g. FPT)")
    parser.add_argument("--all", action="store_true", help="Process all 48 tickers in Universe.json")
    parser.add_argument("--year", type=int, help="Single year (e.g. 2023)")
    parser.add_argument("--years", type=str, help="Year range or list (e.g. 2020:2025)")
    parser.add_argument("--force", action="store_true", help="Force re-run even if already PASSED")
    parser.add_argument("--resume", action="store_true", help="Resume pending or failed reports")
    parser.add_argument("--summary", action="store_true", help="Generate and display dataset summary")
    parser.add_argument("--retry-manual-review", action="store_true", help="Retry only reports in MANUAL_REVIEW")
    parser.add_argument("--max-pages", type=int, default=None, help="Maximum number of pages to process per report (for testing)")

    args = parser.parse_args()
    summarizer = PipelineSummarizer()

    if args.summary:
        logger.info("Generating pipeline summary...")
        summarizer.save_summary()
        summarizer.print_summary_stats()
        return

    # Determine tickers to process
    if args.all or args.resume:
        tickers = get_universe_tickers()
    elif args.ticker:
        tickers = [args.ticker.strip().upper()]
    else:
        logger.error("Must specify --ticker, --all, --resume, or --summary")
        parser.print_help()
        sys.exit(1)

    # Determine years to process
    if args.years:
        years = parse_year_arg(args.years)
    elif args.year:
        years = [args.year]
    elif args.resume:
        years = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
    else:
        years = [2023]  # Default year

    logger.info(f"Target Tickers ({len(tickers)}): {', '.join(tickers[:10])}...")
    logger.info(f"Target Years: {years}")

    # Initialize Qwen Singleton Model on GPU
    qwen = QwenVLEngine.get_instance()
    extractor = ReportExtractor(qwen_engine=qwen)

    # Prioritize in-progress reports first (e.g. FPT-2021)
    in_progress_jobs = []
    other_jobs = []
    for ticker in tickers:
        for year in years:
            p_state = Path(f"data/{ticker}/{year}/page_state.json")
            eval_rep = Path(f"data/{ticker}/{year}/eval_report.json")
            if p_state.exists():
                is_passed = False
                if eval_rep.exists():
                    try:
                        with open(eval_rep, "r", encoding="utf-8") as f:
                            ev = json.load(f)
                        if ev.get("status") == "PASSED":
                            is_passed = True
                    except Exception:
                        pass
                if not is_passed:
                    in_progress_jobs.append((ticker, year))
                    continue
            other_jobs.append((ticker, year))

    # Ensure FPT-2021 runs first as requested
    in_progress_jobs.sort(key=lambda x: (0 if (x[0] == "FPT" and x[1] == 2021) else 1))
    jobs = in_progress_jobs + other_jobs
    if in_progress_jobs:
        logger.info(f"Prioritizing {len(in_progress_jobs)} in-progress jobs: {in_progress_jobs}")

    # Execution Loop with Failure Isolation
    for ticker, year in jobs:
        try:
            logger.info(f"\n>>> STARTING [{ticker}][{year}] <<<")
            status, msg = extractor.process_report(ticker, year, force=args.force, max_pages=args.max_pages)
            logger.info(f">>> COMPLETED [{ticker}][{year}] with status: {status} ({msg}) <<<\n")
            summarizer.save_summary()
        except Exception as e:
            logger.error(f"[ERROR][{ticker}][{year}] Unhandled exception: {e}", exc_info=True)
            # Failure isolation: continue with other tickers
            continue

    # Update summary after run
    summarizer.save_summary()
    summarizer.print_summary_stats()


if __name__ == "__main__":
    main()
