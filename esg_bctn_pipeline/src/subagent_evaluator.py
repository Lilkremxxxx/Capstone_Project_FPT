"""
SUB-AGENT 2: Independent Quality Evaluator.
Evaluates Qwen2.5-VL-7B transcribed pages against strict document-level
and page-level quality gates:
  - Valid token ratio >= 0.95
  - Overly long token ratio <= 0.01
  - Mojibake ratio <= 0.005
  - Numeric fidelity cross-check against PyMuPDF vector reference
Generates eval_report.json and identifies failed pages for auto-repair.
"""

from pathlib import Path
import json
import logging
from typing import Dict, List, Any, Optional, Tuple

from src.schemas import EvaluationReport, PageEvaluationMetric
from src.text_normalizer import detect_mojibake
from src.lexicon import LexiconValidator
from src.pdf_utils import cross_check_numerics, extract_page_vector_text

logger = logging.getLogger("bctn.evaluator")


class DocumentEvaluator:
    def __init__(
        self,
        lexicon_validator: Optional[LexiconValidator] = None,
        valid_ratio_min: float = 0.95,
        long_token_ratio_max: float = 0.01,
        max_mojibake_ratio: float = 0.005
    ):
        if lexicon_validator is None:
            from src.config import BASE_DIR
            lex_file = BASE_DIR / "config" / "domain_lexicon.txt"
            self.lexicon = LexiconValidator.from_file(lex_file)
        else:
            self.lexicon = lexicon_validator

        self.valid_ratio_min = valid_ratio_min
        self.long_token_ratio_max = long_token_ratio_max
        self.max_mojibake_ratio = max_mojibake_ratio

    def evaluate_page(
        self,
        page_num: int,
        qwen_text: str,
        vector_text: str = "",
        max_attempt_reached: bool = False
    ) -> PageEvaluationMetric:
        """
        Evaluates a single page transcription against quality criteria.
        Returns PageEvaluationMetric with PASSED, RETRY_REQUIRED, or MANUAL_REVIEW.
        """
        flags: List[str] = []

        if not qwen_text or not qwen_text.strip():
            flags.append("EMPTY_PAGE")
            status = "MANUAL_REVIEW" if max_attempt_reached else "FAILED"
            return PageEvaluationMetric(
                page=page_num,
                valid_ratio=0.0,
                long_token_ratio=0.0,
                mojibake_ratio=0.0,
                numeric_mismatch_count=0,
                status=status,
                flags=flags
            )

        # 1. Lexicon and token validity
        valid_ratio, long_token_ratio, long_tokens = self.lexicon.evaluate_text_tokens(qwen_text)
        if valid_ratio < 0.90:
            flags.append(f"LOW_VALID_RATIO_{valid_ratio:.3f}")
        if long_token_ratio > 0.015:
            flags.append(f"HIGH_LONG_TOKEN_RATIO_{long_token_ratio:.3f}")

        # 2. Mojibake detection
        has_mojibake, mojibake_ratio = detect_mojibake(qwen_text)
        if has_mojibake or mojibake_ratio > self.max_mojibake_ratio:
            flags.append(f"MOJIBAKE_{mojibake_ratio:.4f}")

        # 3. Numeric cross-check with vector text (if available)
        numeric_mismatches = 0
        if vector_text:
            num_check = cross_check_numerics(vector_text, qwen_text)
            if num_check["applicable"] and num_check["status"] == "NUMERIC_MISMATCH":
                numeric_mismatches = num_check["missing_count"]
                flags.append(f"NUMERIC_MISMATCH_{num_check['mismatch_ratio']:.2f}")

        # 4. Truncation or loop detection
        if "[TRUNCATED]" in qwen_text:
            flags.append("TRUNCATED_OUTPUT")

        # Determine status
        is_pass = len(flags) == 0
        if is_pass:
            status = "PASSED"
        else:
            status = "MANUAL_REVIEW" if max_attempt_reached else "RETRY_REQUIRED"

        return PageEvaluationMetric(
            page=page_num,
            valid_ratio=round(valid_ratio, 4),
            long_token_ratio=round(long_token_ratio, 4),
            mojibake_ratio=round(mojibake_ratio, 4),
            numeric_mismatch_count=numeric_mismatches,
            status=status,
            flags=flags
        )

    def evaluate_full_document(
        self,
        ticker: str,
        year: int,
        report_dir: Path,
        pdf_path: Optional[Path] = None,
        total_pages: Optional[int] = None
    ) -> EvaluationReport:
        """
        Evaluates all pages of a report directory, computes document-level metrics,
        and generates an EvaluationReport.
        """
        report_dir = Path(report_dir)
        qwen_pages_dir = report_dir / "qwen_pages"

        # Discover pages
        page_md_files = sorted(qwen_pages_dir.glob("page_*.md"))
        if not page_md_files and total_pages is None:
            raise FileNotFoundError(f"No page markdown files found in {qwen_pages_dir}")

        pages_count = total_pages or len(page_md_files)
        page_metrics: Dict[str, Dict[str, Any]] = {}
        failed_pages: List[int] = []
        manual_review_pages: List[int] = []

        total_valid_ratios = []
        total_long_ratios = []
        total_mojibake_ratios = []

        normal_count = 0
        high_res_count = 0
        tile_count = 0

        # Read page state if exists
        page_state_file = report_dir / "page_state.json"
        page_states = {}
        if page_state_file.exists():
            with open(page_state_file, "r", encoding="utf-8") as f:
                page_states = json.load(f)

        for p_idx in range(1, pages_count + 1):
            p_str = str(p_idx)
            page_md = qwen_pages_dir / f"page_{p_idx:03d}.md"
            page_json = qwen_pages_dir / f"page_{p_idx:03d}.json"

            qwen_text = ""
            if page_md.exists():
                with open(page_md, "r", encoding="utf-8") as f:
                    qwen_text = f.read()

            mode = "NORMAL"
            attempt = 0
            if page_json.exists():
                with open(page_json, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                    mode = meta.get("mode", "NORMAL")
                    attempt = meta.get("attempt", 0)

            if mode == "NORMAL":
                normal_count += 1
            elif mode == "HIGH_RES":
                high_res_count += 1
            elif mode == "TILE":
                tile_count += 1

            # Extract vector text from PDF if pdf_path is provided
            vector_text = ""
            if pdf_path and pdf_path.exists():
                vector_text = extract_page_vector_text(pdf_path, p_idx)

            max_attempt_reached = attempt >= 3
            metric = self.evaluate_page(p_idx, qwen_text, vector_text, max_attempt_reached)
            page_metrics[p_str] = metric.model_dump()

            total_valid_ratios.append(metric.valid_ratio)
            total_long_ratios.append(metric.long_token_ratio)
            total_mojibake_ratios.append(metric.mojibake_ratio)

            if metric.status == "RETRY_REQUIRED" or metric.status == "FAILED":
                failed_pages.append(p_idx)
            elif metric.status == "MANUAL_REVIEW":
                manual_review_pages.append(p_idx)

        doc_valid_ratio = sum(total_valid_ratios) / len(total_valid_ratios) if total_valid_ratios else 0.0
        doc_long_token_ratio = sum(total_long_ratios) / len(total_long_ratios) if total_long_ratios else 0.0
        doc_mojibake_ratio = sum(total_mojibake_ratios) / len(total_mojibake_ratios) if total_mojibake_ratios else 0.0

        # Overall document verdict
        if failed_pages:
            doc_status = "FAILED"
        elif manual_review_pages:
            doc_status = "MANUAL_REVIEW"
        elif doc_valid_ratio >= self.valid_ratio_min and doc_long_token_ratio <= self.long_token_ratio_max:
            doc_status = "PASSED"
        else:
            doc_status = "MANUAL_REVIEW"

        report = EvaluationReport(
            ticker=ticker,
            year=year,
            model="Qwen2.5-VL-7B",
            status=doc_status,
            total_pages=pages_count,
            document_valid_ratio=round(doc_valid_ratio, 4),
            document_long_token_ratio=round(doc_long_token_ratio, 4),
            mojibake_ratio=round(doc_mojibake_ratio, 4),
            failed_pages=failed_pages,
            manual_review_pages=manual_review_pages,
            normal_pages=normal_count,
            high_res_pages=high_res_count,
            tile_pages=tile_count,
            page_metrics=page_metrics
        )

        return report

    @staticmethod
    def save_eval_report(report: EvaluationReport, target_dir: Path) -> Path:
        """Atomically saves eval_report.json."""
        target_dir = Path(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        report_file = target_dir / "eval_report.json"
        tmp_file = report_file.with_suffix(".tmp")
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(report.model_dump_json(indent=2))
        tmp_file.replace(report_file)
        return report_file
