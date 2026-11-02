"""
SUB-AGENT 1: Extraction & Repair Agent.
Coordinates document downloading, page rendering, Qwen2.5-VL-7B transcription,
auto-repair retry hierarchy, and full document assembly.
"""

from pathlib import Path
from datetime import datetime, timezone
import json
import logging
from typing import Optional, Tuple, Dict, Any

from src.crawler import BCTNCrawler
from src.page_processor import PageProcessor
from src.qwen_engine import QwenVLEngine
from src.subagent_evaluator import DocumentEvaluator
from src.schemas import PipelineStatus, ProcessingMeta
from src.pdf_utils import validate_pdf_file, extract_vector_reference

logger = logging.getLogger("bctn.extractor")


class ReportExtractor:
    def __init__(
        self,
        qwen_engine: QwenVLEngine,
        crawler: Optional[BCTNCrawler] = None,
        evaluator: Optional[DocumentEvaluator] = None,
        data_dir: Optional[Path] = None
    ):
        from src.config import get_base_dir
        self.base_dir = get_base_dir()
        self.data_dir = data_dir or (self.base_dir / "data")
        self.crawler = crawler or BCTNCrawler()
        self.evaluator = evaluator or DocumentEvaluator()
        self.qwen = qwen_engine
        self.page_processor = PageProcessor(self.qwen, self.evaluator)

    def process_report(
        self,
        ticker: str,
        year: int,
        force: bool = False,
        max_pages: Optional[int] = None
    ) -> Tuple[PipelineStatus, str]:
        """
        Processes a full Annual Report for (ticker, year):
          1. Check if already PASSED -> skip (idempotent resume).
          2. Crawl & download raw.pdf if not present.
          3. Validate PDF page count.
          4. Process each page sequentially with Qwen and page-level checkpoints.
          5. Assemble content.md.
          6. Run document-level evaluation with Sub-Agent 2.
          7. Record processing_meta.json.
        """
        ticker_up = ticker.upper()
        report_dir = self.data_dir / ticker_up / str(year)
        report_dir.mkdir(parents=True, exist_ok=True)

        eval_report_file = report_dir / "eval_report.json"
        content_md_file = report_dir / "content.md"
        raw_pdf_file = report_dir / "raw.pdf"

        # 1. Resume check: If fully passed, skip unless more pages are requested
        if not force and eval_report_file.exists() and content_md_file.exists():
            try:
                with open(eval_report_file, "r", encoding="utf-8") as f:
                    ev = json.load(f)
                if ev.get("status") == "PASSED":
                    completed_pages = ev.get("total_pages", 0)
                    if max_pages is not None and completed_pages >= max_pages:
                        logger.info(f"[{ticker_up}][{year}] Report already completed with status PASSED ({completed_pages} pages). Skipping.")
                        return PipelineStatus.PASSED, "Already PASSED"
                    elif max_pages is None and raw_pdf_file.exists():
                        is_val, full_pages, _, _, _ = validate_pdf_file(raw_pdf_file)
                        if is_val and completed_pages >= full_pages:
                            logger.info(f"[{ticker_up}][{year}] All {full_pages} pages already completed with status PASSED. Skipping.")
                            return PipelineStatus.PASSED, "Already PASSED"
            except Exception:
                pass

        # 2. Crawler stage: Ensure raw.pdf exists
        if not raw_pdf_file.exists():
            logger.info(f"[{ticker_up}][{year}] Discovering and downloading Annual Report...")
            status, meta, reason = self.crawler.crawl_report(ticker_up, year, report_dir)
            if status != PipelineStatus.AVAILABLE:
                logger.warning(f"[{ticker_up}][{year}] Report unavailable: {status} ({reason})")
                return status, reason

        # 3. Validate PDF
        is_valid, page_count, sha256_hash, file_size, err = validate_pdf_file(raw_pdf_file)
        if not is_valid:
            logger.error(f"[{ticker_up}][{year}] Corrupt PDF: {err}")
            return PipelineStatus.FAILED, f"Corrupt PDF: {err}"

        # 3b. Generate vector_reference.md if not present
        vec_ref_file = report_dir / "vector_reference.md"
        if not vec_ref_file.exists():
            logger.info(f"[{ticker_up}][{year}] Extracting vector_reference.md...")
            extract_vector_reference(raw_pdf_file, vec_ref_file)

        pages_to_process = min(page_count, max_pages) if max_pages is not None else page_count
        logger.info(f"[{ticker_up}][{year}] Processing {pages_to_process}/{page_count} pages with Qwen2.5-VL-7B...")

        start_time_iso = datetime.now(timezone.utc).isoformat()
        processing_pages_meta: Dict[str, Any] = {}

        # 4. Page-level extraction with checkpoint resume
        page_state_file = report_dir / "page_state.json"
        page_states = {}
        if page_state_file.exists():
            try:
                with open(page_state_file, "r", encoding="utf-8") as f:
                    page_states = json.load(f)
            except Exception:
                page_states = {}

        for p in range(1, pages_to_process + 1):
            p_str = str(p)
            # Check if this page already evaluated (passed or manual review)
            if not force and page_states.get(p_str, {}).get("status") in ("PASSED", "MANUAL_REVIEW"):
                continue

            text, p_meta, p_status = self.page_processor.process_single_page(
                pdf_path=raw_pdf_file,
                page_num=p,
                report_dir=report_dir,
                force_retry=force
            )
            page_states[p_str] = {
                "status": p_status,
                "attempt": p_meta.attempt,
                "mode": p_meta.mode,
                "seconds": p_meta.processing_seconds,
                "page_type": p_meta.page_type,
                "extraction_method": p_meta.extraction_method,
                "vector_quality_score": p_meta.vector_quality_score,
                "valid_word_ratio": p_meta.valid_word_ratio,
                "numeric_integrity": p_meta.numeric_integrity,
                "reading_order_risk": p_meta.reading_order_risk
            }
            logger.info(
                f"[{ticker_up}][{year}][PAGE {p:03d}/{pages_to_process:03d}] "
                f"Status: {p_status} | Method: {p_meta.extraction_method} | "
                f"Type: {p_meta.page_type} | Time: {p_meta.processing_seconds}s"
            )
            processing_pages_meta[p_str] = p_meta.model_dump()

            # Save page state checkpoint immediately
            tmp_state = page_state_file.with_suffix(".tmp")
            with open(tmp_state, "w", encoding="utf-8") as f:
                json.dump(page_states, f, indent=2)
            tmp_state.replace(page_state_file)

        # 5. Full document assembly into content.md
        self.page_processor.assemble_content_markdown(
            report_dir=report_dir,
            total_pages=pages_to_process,
            output_file=content_md_file
        )
        logger.info(f"[{ticker_up}][{year}] content.md assembled successfully.")

        # 6. Sub-Agent 2 Document Evaluation
        eval_report = self.evaluator.evaluate_full_document(
            ticker=ticker_up,
            year=year,
            report_dir=report_dir,
            pdf_path=raw_pdf_file,
            total_pages=pages_to_process
        )
        self.evaluator.save_eval_report(eval_report, report_dir)

        # 7. Save processing_meta.json
        proc_meta = ProcessingMeta(
            ticker=ticker_up,
            year=year,
            model="Qwen2.5-VL-7B",
            quantization=self.qwen.quantization,
            gpu="NVIDIA GeForce RTX 5060 Ti",
            cuda="12.8",
            started_at=start_time_iso,
            completed_at=datetime.now(timezone.utc).isoformat(),
            pages=processing_pages_meta
        )
        proc_file = report_dir / "processing_meta.json"
        tmp_proc = proc_file.with_suffix(".tmp")
        with open(tmp_proc, "w", encoding="utf-8") as f:
            f.write(proc_meta.model_dump_json(indent=2))
        tmp_proc.replace(proc_file)

        final_status = PipelineStatus.PASSED if eval_report.status == "PASSED" else PipelineStatus.MANUAL_REVIEW
        logger.info(f"[{ticker_up}][{year}] Completed with status: {final_status}")
        return final_status, f"Completed: {eval_report.status}"
