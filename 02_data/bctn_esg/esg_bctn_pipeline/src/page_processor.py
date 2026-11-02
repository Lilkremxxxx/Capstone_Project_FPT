"""
SUB-AGENT 1 (Part B): Page Processor & Auto-Repair Controller with Hybrid Vector-First Routing.
Orchestrates:
  1. Hybrid Vector-First Gate:
     - VECTOR_GOOD: Accepted directly as final page transcription (0.01-0.1s, Qwen skipped).
     - VECTOR_SUSPECT / VECTOR_BAD: Hard-fallback to Qwen2.5-VL-7B (4-bit NF4 on CUDA).
  2. Qwen Retry Hierarchy:
     Attempt 0: NORMAL
     Attempt 1: HIGH_RES (300 DPI, expanded token budget)
     Attempt 2: TILE (overlapping vertical split)
     Attempt 3: TARGETED (quadrants)
     After max attempts: MANUAL_REVIEW

Implements instant page-level checkpointing and atomic writes.
"""

from pathlib import Path
import json
import logging
import time
from typing import Dict, Any, Optional, Tuple

import pymupdf
from src.qwen_engine import QwenVLEngine
from src.pdf_utils import render_pdf_page, extract_page_vector_text
from src.text_normalizer import normalize_text
from src.subagent_evaluator import DocumentEvaluator
from src.vector_gate import VectorQualityGate, ExtractionMethod
from src.schemas import PageMetadata, QwenMode

logger = logging.getLogger("bctn.page_processor")


class PageProcessor:
    def __init__(
        self,
        qwen_engine: QwenVLEngine,
        evaluator: DocumentEvaluator,
        max_attempts: int = 4
    ):
        self.qwen = qwen_engine
        self.evaluator = evaluator
        self.max_attempts = max_attempts
        self.vector_gate = VectorQualityGate()

    def process_single_page(
        self,
        pdf_path: Path,
        page_num: int,
        report_dir: Path,
        force_retry: bool = False,
        enable_hybrid: bool = True
    ) -> Tuple[str, PageMetadata, str]:
        """
        Processes a single page through Hybrid Vector-First or Qwen with automatic retry hierarchy.
        Saves page checkpoint immediately (page_XXX.md, page_XXX.json).
        Returns: (transcribed_text, page_metadata, status)
        """
        report_dir = Path(report_dir)
        img_dir = report_dir / "page_images"
        qwen_pages_dir = report_dir / "qwen_pages"
        img_dir.mkdir(parents=True, exist_ok=True)
        qwen_pages_dir.mkdir(parents=True, exist_ok=True)

        md_file = qwen_pages_dir / f"page_{page_num:03d}.md"
        json_file = qwen_pages_dir / f"page_{page_num:03d}.json"

        # Check existing checkpoint
        if not force_retry and md_file.exists() and json_file.exists():
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    meta_dict = json.load(f)
                with open(md_file, "r", encoding="utf-8") as f:
                    cached_text = f.read()
                status = meta_dict.get("status", "COMPLETED")
                if status == "PASSED":
                    logger.debug(f"[PAGE {page_num:03d}] Skipping already completed page.")
                    return cached_text, PageMetadata(**meta_dict), "PASSED"
            except Exception:
                pass

        # Evaluate with VectorQualityGate
        doc = pymupdf.open(str(pdf_path))
        try:
            vector_decision = self.vector_gate.evaluate_page(doc, page_num)
        finally:
            doc.close()

        # Hybrid Decision: If VECTOR_GOOD, accept vector text directly (Qwen skipped)
        if enable_hybrid and vector_decision.vector_status == "VECTOR_GOOD":
            t0 = time.time()
            clean_text = vector_decision.clean_text
            duration = time.time() - t0
            final_status = "PASSED"
            final_meta = PageMetadata(
                page=page_num,
                model="VECTOR",
                quantization="N/A",
                mode="VECTOR",
                dpi=0,
                attempt=0,
                processing_seconds=round(duration, 4),
                status=final_status,
                tokens_generated=0,
                error=None,
                page_type=vector_decision.page_type,
                extraction_method=ExtractionMethod.VECTOR.value,
                vector_quality_score=vector_decision.vector_quality_score,
                valid_word_ratio=vector_decision.valid_word_ratio,
                numeric_integrity=vector_decision.numeric_integrity,
                reading_order_risk=vector_decision.reading_order_risk,
                quality_gate="PASSED"
            )
            logger.info(
                f"[PAGE {page_num:03d}][HYBRID VECTOR_GOOD] Accepted high-confidence vector text "
                f"(score: {vector_decision.vector_quality_score:.3f}, type: {vector_decision.page_type}) "
                f"in {duration:.3f}s. Qwen skipped."
            )
            self._save_page_checkpoint(md_file, json_file, clean_text, final_meta)
            return clean_text, final_meta, final_status

        # If VECTOR_SUSPECT or VECTOR_BAD, fallback to Qwen2.5-VL-7B
        logger.info(
            f"[PAGE {page_num:03d}][HYBRID {vector_decision.vector_status}] "
            f"Routing to Qwen2.5-VL-7B (score: {vector_decision.vector_quality_score:.3f}, type: {vector_decision.page_type})"
        )

        # Extract vector reference for QA
        vector_text = extract_page_vector_text(pdf_path, page_num)

        attempt = 0
        final_text = ""
        final_meta = None
        final_status = "FAILED"

        while attempt < self.max_attempts:
            # Determine profile and DPI for this attempt
            if attempt == 0:
                mode = QwenMode.NORMAL.value
                dpi = 250
            elif attempt == 1:
                mode = QwenMode.HIGH_RES.value
                dpi = 300
            elif attempt == 2:
                mode = QwenMode.TILE.value
                dpi = 300
            else:
                mode = QwenMode.TARGETED.value
                dpi = 300

            logger.info(f"[PAGE {page_num:03d}][ATTEMPT {attempt}][MODE {mode}] Rendering and transcribing...")

            # Render image
            img_filename = f"page_{page_num:03d}.png" if mode == QwenMode.NORMAL.value else f"page_{page_num:03d}_{mode.lower()}.png"
            img_path = img_dir / img_filename
            if not img_path.exists():
                img = render_pdf_page(pdf_path, page_num, dpi=dpi, output_path=img_path)
            else:
                from PIL import Image
                img = Image.open(img_path).convert("RGB")

            # Run Qwen transcription
            t0 = time.time()
            try:
                if mode == QwenMode.TILE.value:
                    raw_text, qwen_meta = self.qwen.transcribe_tiled_page(img, tile_mode="vertical_split")
                elif mode == QwenMode.TARGETED.value:
                    raw_text, qwen_meta = self.qwen.transcribe_tiled_page(img, tile_mode="quadrant")
                else:
                    raw_text, qwen_meta = self.qwen.transcribe_page_image(img, mode=mode)
            except Exception as e:
                logger.error(f"[PAGE {page_num:03d}][ATTEMPT {attempt}] Qwen error: {e}")
                attempt += 1
                continue

            duration = time.time() - t0

            # Normalize text
            clean_text = normalize_text(raw_text)

            # Evaluate quality with Sub-Agent 2
            max_reached = (attempt >= self.max_attempts - 1)
            eval_metric = self.evaluator.evaluate_page(
                page_num=page_num,
                qwen_text=clean_text,
                vector_text=vector_text,
                max_attempt_reached=max_reached
            )

            logger.info(
                f"[PAGE {page_num:03d}][ATTEMPT {attempt}][{mode}] "
                f"Status: {eval_metric.status}, Valid: {eval_metric.valid_ratio:.3f}, Flags: {eval_metric.flags}"
            )

            final_text = clean_text
            final_status = eval_metric.status
            method_str = f"QWEN_{mode}"
            final_meta = PageMetadata(
                page=page_num,
                model="Qwen2.5-VL-7B",
                quantization=self.qwen.quantization,
                mode=mode,
                dpi=dpi,
                attempt=attempt,
                processing_seconds=round(duration, 3),
                status=final_status,
                tokens_generated=qwen_meta.get("tokens_generated"),
                error="; ".join(eval_metric.flags) if eval_metric.flags else None,
                page_type=vector_decision.page_type,
                extraction_method=method_str,
                vector_quality_score=vector_decision.vector_quality_score,
                valid_word_ratio=vector_decision.valid_word_ratio,
                numeric_integrity=vector_decision.numeric_integrity,
                reading_order_risk=vector_decision.reading_order_risk,
                quality_gate=final_status
            )

            if final_status == "PASSED":
                break

            # Need retry
            attempt += 1

        # Checkpoint page atomically
        self._save_page_checkpoint(md_file, json_file, final_text, final_meta)
        return final_text, final_meta, final_status

    def _save_page_checkpoint(self, md_path: Path, json_path: Path, text: str, meta: PageMetadata):
        """Atomically saves page_XXX.md and page_XXX.json."""
        tmp_md = md_path.with_suffix(".tmp")
        tmp_json = json_path.with_suffix(".tmp")

        with open(tmp_md, "w", encoding="utf-8") as f:
            f.write(text)
        tmp_md.replace(md_path)

        with open(tmp_json, "w", encoding="utf-8") as f:
            f.write(meta.model_dump_json(indent=2))
        tmp_json.replace(json_path)

    @staticmethod
    def assemble_content_markdown(report_dir: Path, total_pages: int, output_file: Path) -> Path:
        """
        Assembles individual page markdown files into full content.md
        with standard document page delimiters.
        """
        report_dir = Path(report_dir)
        qwen_pages_dir = report_dir / "qwen_pages"
        pages_content = []

        for p in range(1, total_pages + 1):
            md_file = qwen_pages_dir / f"page_{p:03d}.md"
            json_file = qwen_pages_dir / f"page_{p:03d}.json"

            mode = "NORMAL"
            attempt = 0
            model = "Qwen2.5-VL-7B"
            method = "QWEN_NORMAL"
            if json_file.exists():
                try:
                    with open(json_file, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                        mode = meta.get("mode", "NORMAL")
                        attempt = meta.get("attempt", 0)
                        model = meta.get("model", "Qwen2.5-VL-7B")
                        method = meta.get("extraction_method", f"QWEN_{mode}")
                except Exception:
                    pass

            text = ""
            if md_file.exists():
                with open(md_file, "r", encoding="utf-8") as f:
                    text = f.read().strip()

            header = f"<!-- PAGE:{p} -->\n<!-- ENGINE:{model} -->\n<!-- METHOD:{method} -->\n<!-- MODE:{mode} -->\n<!-- ATTEMPT:{attempt} -->\n"
            pages_content.append(header + text + "\n")

        full_doc = "\n".join(pages_content)
        output_file = Path(output_file)
        tmp_file = output_file.with_suffix(".tmp")
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(full_doc)
        tmp_file.replace(output_file)
        return output_file
