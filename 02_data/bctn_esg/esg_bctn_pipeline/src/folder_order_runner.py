"""
DETERMINISTIC FOLDER-ORDER QWEN RUNNER
Processes corporate annual reports in strictly deterministic folder order:
1. Ticker alphabetical ascending: ACB -> BID -> BVH -> ... -> VRE (from C:/Users/MSI/Desktop/BCTN/data)
2. Year ascending: 2020 -> 2021 -> 2022 -> 2023 -> 2024 -> 2025
3. Finishes all unfinished Qwen pages in a report before advancing to the next report.
4. Preserves all checkpoints, skips already PASSED pages.
5. Limits retries to 4 modes (NORMAL -> HIGH_RES -> TILE -> TARGETED) and marks MANUAL_REVIEW to prevent infinite loops.
6. Assembles content.md and triggers DocumentEvaluator full document QA gate upon report completion.
7. Keeps exactly 1 Qwen2.5-VL-7B resident CUDA worker (4-bit NF4).
"""

import sys
import time
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple

project_root = Path("C:/Users/MSI/Desktop/BCTN")
sys.path.insert(0, str(project_root))

import pymupdf
from src.config import get_base_dir
from src.qwen_engine import QwenVLEngine
from src.page_processor import PageProcessor
from src.subagent_evaluator import DocumentEvaluator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [folder_order] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(get_base_dir() / "data" / "folder_order.log", mode="a", encoding="utf-8")
    ]
)
logger = logging.getLogger("folder_order")


class FolderOrderQwenRunner:
    def __init__(self):
        self.base_dir = get_base_dir()
        self.data_dir = self.base_dir / "data"

        self.qwen = QwenVLEngine.get_instance()
        self.evaluator = DocumentEvaluator()
        self.page_processor = PageProcessor(qwen_engine=self.qwen, evaluator=self.evaluator)

        self.queue_file = self.data_dir / "qwen_fallback_queue.json"
        self.manifest_file = self.data_dir / "qwen_pending_manifest.json"

        self.is_running = True

    def get_ticker_directories(self) -> List[str]:
        """Returns all 3-letter ticker directories in data/ sorted alphabetically."""
        tickers = sorted([
            d.name for d in self.data_dir.iterdir()
            if d.is_dir() and len(d.name) == 3 and d.name.isupper()
        ])
        return tickers

    def sync_completed_task(self, ticker: str, year: int, page_number: int, status: str = "PASSED"):
        """Safely updates active queue and pending manifest on disk when a task completes."""
        try:
            if self.queue_file.exists():
                with open(self.queue_file, "r", encoding="utf-8") as f:
                    q = json.load(f)
                new_q = [it for it in q if not (it.get("ticker") == ticker and it.get("year") == year and it.get("page_number") == page_number)]
                tmp_q = self.queue_file.with_suffix(".tmp")
                with open(tmp_q, "w", encoding="utf-8") as f:
                    json.dump(new_q, f, indent=2, ensure_ascii=False)
                tmp_q.replace(self.queue_file)
        except Exception:
            pass

        try:
            if self.manifest_file.exists():
                with open(self.manifest_file, "r", encoding="utf-8") as f:
                    m = json.load(f)
                new_m = [it for it in m if not (it.get("ticker") == ticker and it.get("year") == year and it.get("page_number") == page_number)]
                tmp_m = self.manifest_file.with_suffix(".tmp")
                with open(tmp_m, "w", encoding="utf-8") as f:
                    json.dump(new_m, f, indent=2, ensure_ascii=False)
                tmp_m.replace(self.manifest_file)
        except Exception:
            pass

    def try_finalize_report(self, ticker: str, year: int, total_pages: int) -> bool:
        """Assembles content.md and runs full document evaluation when all pages are PASSED."""
        report_dir = self.data_dir / ticker / str(year)
        pdf_path = report_dir / "raw.pdf"
        state_file = report_dir / "page_state.json"

        if not state_file.exists():
            return False

        try:
            with open(state_file, "r", encoding="utf-8") as f:
                st = json.load(f)
        except Exception:
            return False

        page_items = {k: v for k, v in st.items() if k.isdigit()}
        if len(page_items) < total_pages:
            return False

        passed_count = sum(1 for v in page_items.values() if v.get("status") == "PASSED")
        manual_count = sum(1 for v in page_items.values() if v.get("status") == "MANUAL_REVIEW")
        failed_count = sum(1 for v in page_items.values() if v.get("status") in ("FAILED", "ERROR"))

        if passed_count == total_pages and manual_count == 0 and failed_count == 0:
            eval_file = report_dir / "eval_report.json"
            if eval_file.exists():
                try:
                    with open(eval_file, "r", encoding="utf-8") as f:
                        ev = json.load(f)
                    if ev.get("status") == "PASSED":
                        return True
                except Exception:
                    pass

            logger.info(f"[FINALIZER] Assembling content.md for [{ticker}][{year}] ({total_pages} pages)...")
            content_md = report_dir / "content.md"
            self.page_processor.assemble_content_markdown(report_dir, total_pages, content_md)

            logger.info(f"[FINALIZER] Running DocumentEvaluator for [{ticker}][{year}]...")
            eval_report = self.evaluator.evaluate_full_document(
                ticker=ticker,
                year=year,
                report_dir=report_dir,
                pdf_path=pdf_path,
                total_pages=total_pages
            )
            self.evaluator.save_eval_report(eval_report, report_dir)

            if eval_report.status == "PASSED":
                logger.info(f"*** [{ticker}][{year}] REPORT_PASS ACHIEVED! All {total_pages}/{total_pages} pages PASSED. ***")
                st["report_pass"] = True
                tmp_st = state_file.with_suffix(".tmp")
                with open(tmp_st, "w", encoding="utf-8") as f:
                    json.dump(st, f, indent=2, ensure_ascii=False)
                tmp_st.replace(state_file)
                return True
            else:
                logger.warning(f"[{ticker}][{year}] Eval status: {eval_report.status} (manual: {len(eval_report.manual_review_pages)})")
        return False

    def process_report(self, ticker: str, year: int):
        """Processes all unfinished Qwen fallback pages of a single report sequentially."""
        report_dir = self.data_dir / ticker / str(year)
        pdf_path = report_dir / "raw.pdf"

        if not pdf_path.exists():
            return

        state_file = report_dir / "page_state.json"
        st = {}
        if state_file.exists():
            try:
                with open(state_file, "r", encoding="utf-8") as f:
                    st = json.load(f)
            except Exception:
                st = {}

        try:
            doc = pymupdf.open(str(pdf_path))
            total_pages = len(doc)
            doc.close()
        except Exception as e:
            logger.error(f"Error reading PDF {pdf_path}: {e}")
            return

        # Check if already complete
        eval_file = report_dir / "eval_report.json"
        if eval_file.exists():
            try:
                with open(eval_file, "r", encoding="utf-8") as f:
                    ev = json.load(f)
                if ev.get("status") == "PASSED":
                    logger.info(f"[{ticker}][{year}] Already REPORT_PASS. Skipping.")
                    return
            except Exception:
                pass

        # Identify unfinished pages
        unfinished_pages = []
        for p in range(1, total_pages + 1):
            p_data = st.get(str(p), {})
            p_status = p_data.get("status")
            p_attempt = p_data.get("attempt", 0)

            # Skip if PASSED
            if p_status == "PASSED":
                continue
            # Skip if MANUAL_REVIEW and already exhausted 4 attempts (do not loop infinitely)
            if p_status == "MANUAL_REVIEW" and p_attempt >= 3:
                continue

            unfinished_pages.append(p)

        if not unfinished_pages:
            self.try_finalize_report(ticker, year, total_pages)
            return

        logger.info(f">>> [{ticker}][{year}] Starting {len(unfinished_pages)} unfinished Qwen pages out of {total_pages} pages total <<<")

        for p in unfinished_pages:
            if not self.is_running:
                break

            logger.info(f"[{ticker}][{year}][PAGE {p:03d}/{total_pages}] Processing with Qwen2.5-VL-7B...")
            t0 = time.time()
            try:
                text, meta, status = self.page_processor.process_single_page(
                    pdf_path=pdf_path,
                    page_num=p,
                    report_dir=report_dir,
                    force_retry=True,
                    enable_hybrid=False
                )
                dur = time.time() - t0

                # Update page_state.json atomically
                st[str(p)] = {
                    "status": status,
                    "attempt": meta.attempt,
                    "mode": meta.mode,
                    "seconds": round(dur, 3),
                    "page_type": meta.page_type,
                    "extraction_method": meta.extraction_method,
                    "vector_quality_score": meta.vector_quality_score,
                    "valid_word_ratio": meta.valid_word_ratio,
                    "numeric_integrity": meta.numeric_integrity
                }
                tmp_st = state_file.with_suffix(".tmp")
                with open(tmp_st, "w", encoding="utf-8") as f:
                    json.dump(st, f, indent=2, ensure_ascii=False)
                tmp_st.replace(state_file)

                # Sync queue and disk manifest
                self.sync_completed_task(ticker, year, p, status)

                logger.info(f"[{ticker}][{year}][PAGE {p:03d}] Finished: {status} | Mode: {meta.mode} | Time: {dur:.2f}s")

            except Exception as e:
                logger.error(f"Error processing [{ticker}][{year}][PAGE {p}]: {e}")

        # Finalize report when all unfinished pages in this report have been processed
        self.try_finalize_report(ticker, year, total_pages)

    def run(self):
        tickers = self.get_ticker_directories()
        years = [2020, 2021, 2022, 2023, 2024, 2025]

        logger.info(f"Starting Sequential Folder Order Qwen Processing on {len(tickers)} tickers across years 2020-2025...")
        logger.info(f"First 10 tickers: {tickers[:10]}")

        for ticker in tickers:
            if not self.is_running:
                break
            for year in years:
                if not self.is_running:
                    break
                self.process_report(ticker, year)

        logger.info("All reports in Universe folder order processed!")


if __name__ == "__main__":
    runner = FolderOrderQwenRunner()
    runner.run()
