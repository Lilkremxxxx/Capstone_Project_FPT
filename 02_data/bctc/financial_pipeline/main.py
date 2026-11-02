#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Command-line interface for production financial document collection pipeline."""

import argparse
import sys
import os

# Add local package root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pipeline.quarterly_pipeline import QuarterlyFinancialPipeline
from src.utils.logging import setup_logger

logger = setup_logger("cli")

def main():
    parser = argparse.ArgumentParser(
        description="Production-Grade Multi-Source Financial Statement Pipeline (Vietnam Equities)"
    )
    parser.add_argument("--year", type=int, nargs="+", default=None, help="Specific target year(s), e.g. --year 2025 2026")
    parser.add_argument("--from-year", type=int, default=None, help="Start year for range query")
    parser.add_argument("--to-year", type=int, default=None, help="End year for range query")
    parser.add_argument("--quarters", type=str, nargs="+", default=["Q1", "Q2"], help="Target quarters, e.g. --quarters Q1 Q2")
    parser.add_argument("--tickers", type=str, nargs="+", default=None, help="Target ticker list, e.g. --tickers FPT VCB HPG")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent worker threads (default: 4)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate source resolution without downloading full files")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    parser.add_argument("--config", type=str, default=os.path.join(base_dir, "config", "pipeline.yaml"), help="Path to pipeline configuration YAML")
    parser.add_argument("--universe", type=str, default=os.path.join(base_dir, "stocks_universe.json"), help="Path to ticker universe JSON")

    args = parser.parse_args()

    # Determine years list
    if args.year:
        years = args.year
    elif args.from_year and args.to_year:
        years = list(range(args.from_year, args.to_year + 1))
    else:
        years = [2026]

    pipeline = QuarterlyFinancialPipeline(config_path=args.config, universe_path=args.universe)
    pipeline.run(
        years=years,
        quarters=args.quarters,
        tickers=args.tickers,
        max_workers=args.workers,
        dry_run=args.dry_run
    )

if __name__ == "__main__":
    main()
