"""
Summary generator for Vietnam Annual Report (BCTN) Pipeline.
Collects and aggregates status across all 48 universe tickers for years 2020-2026.
Exports:
  data/pipeline_summary.json
  data/pipeline_summary.csv
"""

from pathlib import Path
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd

from src.universe import get_universe_tickers
from src.schemas import PipelineSummaryRow, PipelineStatus

logger = logging.getLogger("bctn.summary")


class PipelineSummarizer:
    def __init__(self, data_dir: Optional[Path] = None, years: Optional[List[int]] = None):
        from src.config import get_base_dir
        self.base_dir = get_base_dir()
        self.data_dir = data_dir or (self.base_dir / "data")
        self.years = years or [2020, 2021, 2022, 2023, 2024, 2025, 2026]
        self.tickers = get_universe_tickers()

    def generate_summary(self) -> List[PipelineSummaryRow]:
        """Scans data/ directory and builds summary row for each (ticker, year)."""
        rows: List[PipelineSummaryRow] = []

        for ticker in self.tickers:
            ticker_dir = self.data_dir / ticker
            for year in self.years:
                year_dir = ticker_dir / str(year)
                row = self._inspect_report_dir(ticker, year, year_dir)
                rows.append(row)

        return rows

    def _inspect_report_dir(self, ticker: str, year: int, year_dir: Path) -> PipelineSummaryRow:
        """Inspects single report directory to extract current status and metrics."""
        if not year_dir.exists():
            default_status = PipelineStatus.NOT_YET_AVAILABLE.value if year == 2026 else PipelineStatus.PENDING.value
            return PipelineSummaryRow(
                ticker=ticker,
                year=year,
                availability="NOT_AVAILABLE" if year == 2026 else "UNKNOWN",
                status=default_status
            )

        source_meta_file = year_dir / "source_meta.json"
        eval_report_file = year_dir / "eval_report.json"
        processing_meta_file = year_dir / "processing_meta.json"
        raw_pdf = year_dir / "raw.pdf"

        source_url = ""
        source_tier = None
        page_count = 0
        availability = "AVAILABLE" if raw_pdf.exists() else "NOT_AVAILABLE"

        if source_meta_file.exists():
            try:
                with open(source_meta_file, "r", encoding="utf-8") as f:
                    sm = json.load(f)
                source_url = sm.get("source_url", "")
                source_tier = sm.get("source_tier")
                page_count = sm.get("page_count", 0)
            except Exception:
                pass

        if eval_report_file.exists():
            try:
                with open(eval_report_file, "r", encoding="utf-8") as f:
                    ev = json.load(f)
                return PipelineSummaryRow(
                    ticker=ticker,
                    year=year,
                    availability=availability,
                    source_url=source_url,
                    source_tier=source_tier,
                    page_count=ev.get("total_pages", page_count),
                    document_valid_ratio=ev.get("document_valid_ratio", 0.0),
                    long_token_ratio=ev.get("document_long_token_ratio", 0.0),
                    normal_pages=ev.get("normal_pages", 0),
                    high_res_pages=ev.get("high_res_pages", 0),
                    tile_pages=ev.get("tile_pages", 0),
                    manual_review_pages=len(ev.get("manual_review_pages", [])),
                    failed_pages=len(ev.get("failed_pages", [])),
                    attempts=0,
                    status=ev.get("status", "EVALUATING")
                )
            except Exception:
                pass

        # If raw.pdf exists but eval_report does not
        if raw_pdf.exists():
            return PipelineSummaryRow(
                ticker=ticker,
                year=year,
                availability="AVAILABLE",
                source_url=source_url,
                source_tier=source_tier,
                page_count=page_count,
                status=PipelineStatus.DOWNLOADED.value
            )

        status_val = PipelineStatus.NOT_YET_AVAILABLE.value if year == 2026 else PipelineStatus.NOT_FOUND.value
        return PipelineSummaryRow(
            ticker=ticker,
            year=year,
            availability="NOT_AVAILABLE",
            status=status_val
        )

    def save_summary(self, rows: Optional[List[PipelineSummaryRow]] = None) -> Tuple[Path, Path]:
        """Saves summary to pipeline_summary.json and pipeline_summary.csv atomically."""
        if rows is None:
            rows = self.generate_summary()

        self.data_dir.mkdir(parents=True, exist_ok=True)
        json_path = self.data_dir / "pipeline_summary.json"
        csv_path = self.data_dir / "pipeline_summary.csv"

        # JSON
        dict_rows = [r.model_dump() for r in rows]
        tmp_json = json_path.with_suffix(".tmp")
        with open(tmp_json, "w", encoding="utf-8") as f:
            json.dump(dict_rows, f, indent=2, ensure_ascii=False)
        tmp_json.replace(json_path)

        # CSV
        df = pd.DataFrame(dict_rows)
        tmp_csv = csv_path.with_suffix(".tmp")
        df.to_csv(tmp_csv, index=False, encoding="utf-8-sig")
        tmp_csv.replace(csv_path)

        logger.info(f"Pipeline summary saved: {json_path} and {csv_path}")
        return json_path, csv_path

    def print_summary_stats(self, rows: Optional[List[PipelineSummaryRow]] = None):
        """Prints formatted console summary of dataset progress."""
        if rows is None:
            rows = self.generate_summary()

        total = len(rows)
        passed = sum(1 for r in rows if r.status == "PASSED")
        manual = sum(1 for r in rows if r.status == "MANUAL_REVIEW")
        not_found = sum(1 for r in rows if r.status == "NOT_FOUND")
        not_yet = sum(1 for r in rows if r.status == "NOT_YET_AVAILABLE")
        pending = sum(1 for r in rows if r.status in ("PENDING", "DOWNLOADED", "PROCESSING"))

        print("\n================ PIPELINE SUMMARY ================")
        print(f"Total Universe Tickers: {len(self.tickers)}")
        print(f"Total Ticker-Year Tasks: {total}")
        print(f"PASSED:             {passed} / {total}")
        print(f"MANUAL_REVIEW:      {manual}")
        print(f"NOT_YET_AVAILABLE:  {not_yet}")
        print(f"NOT_FOUND:          {not_found}")
        print(f"PENDING/IN-PROG:    {pending}")
        print("==================================================\n")
