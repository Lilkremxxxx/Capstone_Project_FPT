# -*- coding: utf-8 -*-
"""Page-by-page text extraction pipeline with hybrid OCR fallback and quality evaluation."""

import os
import io
from dataclasses import dataclass, field
from typing import List, Optional
import pymupdf
from PIL import Image, ImageEnhance
from .ocr import BaseOcrEngine, DummyOcrEngine
from .classifier import PdfClassificationResult
from ..models.enums import PdfType
from ..utils.logging import setup_logger

logger = setup_logger("pdf_extractor")

@dataclass
class ExtractedPage:
    page_number: int
    text: str
    is_ocr: bool
    char_count: int
    word_count: int

@dataclass
class TextQualityMetrics:
    total_chars: int
    total_words: int
    alpha_ratio: float
    digit_ratio: float
    avg_chars_per_page: float
    pages_with_text: int
    quality_score: float

@dataclass
class ExtractionResult:
    pages: List[ExtractedPage]
    full_text: str
    metrics: TextQualityMetrics
    ocr_pages: List[int]
    is_ocr_used: bool

class HybridPdfExtractor:
    """Extracts text page-by-page. Dispatches low-density scan pages to OCR without duplicating text."""

    def __init__(self, ocr_engine: Optional[BaseOcrEngine] = None, min_native_chars: int = 100):
        self.ocr_engine = ocr_engine or DummyOcrEngine()
        self.min_native_chars = min_native_chars

    def extract(self, pdf_bytes: bytes, classification: PdfClassificationResult) -> ExtractionResult:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        pages: List[ExtractedPage] = []
        ocr_pages_list: List[int] = []

        for idx, page in enumerate(doc):
            pno = idx + 1
            native_text = page.get_text().strip()
            images = page.get_images()

            # Condition to trigger OCR:
            # 1. Native text is below threshold
            # 2. Or page has large image and very sparse text (under 120 chars)
            # 3. Document is classified as IMAGE_SCAN or HYBRID or OCR_PDF with low native chars
            needs_ocr = False
            if len(native_text) < self.min_native_chars:
                needs_ocr = True
            elif len(images) > 0 and len(native_text) < 150:
                needs_ocr = True
            elif classification.pdf_type in {PdfType.IMAGE_SCAN, PdfType.HYBRID} and len(native_text) < 200:
                needs_ocr = True

            if needs_ocr and self.ocr_engine and self.ocr_engine.is_available():
                logger.info(f"Page {pno} lacks sufficient text ({len(native_text)} chars). Triggering OCR engine [{self.ocr_engine.name}]...")
                ocr_dpi = int(os.environ.get("OCR_DPI", "140"))
                try:
                    # Dynamic auto-orientation detection in < 2ms
                    from .orientation import PageOrientationManager
                    probe_pix = page.get_pixmap(dpi=50)
                    needed_rot = PageOrientationManager.detect_landscape_rotation(probe_pix, page_no=pno)
                    del probe_pix

                    if needed_rot != 0:
                        logger.info(f"Page {pno} is landscape rotated. Applying auto-rotation {needed_rot}° before OCR.")
                        matrix = pymupdf.Matrix(needed_rot)
                        pix = page.get_pixmap(dpi=ocr_dpi, matrix=matrix)
                    else:
                        pix = page.get_pixmap(dpi=ocr_dpi)

                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                    # Enhance contrast slightly to resolve fine Vietnamese diacritics
                    enhancer = ImageEnhance.Contrast(img)
                    enhanced_img = enhancer.enhance(1.2)
                    ocr_text = self.ocr_engine.ocr_page_image(enhanced_img).strip()
                    del pix
                except Exception as e:
                    logger.warning(f"OCR failed on page {pno}: {e}")
                    ocr_text = ""

                # Prefer OCR text if it captured more substance than sparse native text
                if ocr_text and (len(ocr_text) > len(native_text) or len(native_text) < self.min_native_chars):
                    ocr_pages_list.append(pno)
                    words = len(ocr_text.split())
                    pages.append(ExtractedPage(pno, ocr_text, True, len(ocr_text), words))
                    continue

            # Fallback to native text if present or if OCR was not superior
            words = len(native_text.split())
            pages.append(ExtractedPage(pno, native_text, False, len(native_text), words))

        doc.close()

        full_text = "\n\n".join([p.text for p in pages if p.text])
        metrics = self._calculate_quality_metrics(full_text, pages)

        return ExtractionResult(
            pages=pages,
            full_text=full_text,
            metrics=metrics,
            ocr_pages=ocr_pages_list,
            is_ocr_used=len(ocr_pages_list) > 0
        )

    def _calculate_quality_metrics(self, text: str, pages: List[ExtractedPage]) -> TextQualityMetrics:
        total_chars = len(text)
        words = len(text.split())
        if total_chars == 0:
            return TextQualityMetrics(0, 0, 0.0, 0.0, 0.0, 0, 0.0)

        alphas = sum(1 for c in text if c.isalpha())
        digits = sum(1 for c in text if c.isdigit())

        alpha_ratio = round(alphas / total_chars, 2)
        digit_ratio = round(digits / total_chars, 2)
        pages_with_text = sum(1 for p in pages if p.char_count > 30)
        avg_chars = round(total_chars / max(len(pages), 1), 1)

        # Quality score heuristic: higher text density & reasonable alpha ratio
        score = min(1.0, (alpha_ratio * 0.6) + (min(avg_chars, 1000) / 1000 * 0.4))

        return TextQualityMetrics(
            total_chars=total_chars,
            total_words=words,
            alpha_ratio=alpha_ratio,
            digit_ratio=digit_ratio,
            avg_chars_per_page=avg_chars,
            pages_with_text=pages_with_text,
            quality_score=round(score, 2)
        )
