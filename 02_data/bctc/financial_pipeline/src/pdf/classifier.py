# -*- coding: utf-8 -*-
"""Classifier for distinguishing native text, scan, hybrid, and OCR-layered PDFs."""

from dataclasses import dataclass
from typing import List, Dict, Any
import pymupdf
from ..models.enums import PdfType

@dataclass
class PdfClassificationResult:
    pdf_type: PdfType
    text_page_ratio: float
    image_page_ratio: float
    avg_chars_per_page: float
    total_pages: int
    scan_page_indices: List[int]
    creator: str = ""
    producer: str = ""

class PdfClassifier:
    """Evaluates text density and image distribution across all pages to select extraction path."""

    def __init__(self, min_chars_threshold: int = 120):
        self.min_chars_threshold = min_chars_threshold

    def classify(self, pdf_bytes: bytes) -> PdfClassificationResult:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        total_pages = len(doc)
        if total_pages == 0:
            doc.close()
            return PdfClassificationResult(PdfType.CORRUPTED, 0.0, 0.0, 0.0, 0, [])

        text_pages_count = 0
        image_pages_count = 0
        total_chars = 0
        scan_indices: List[int] = []

        meta = doc.metadata or {}
        creator = str(meta.get("creator", ""))
        producer = str(meta.get("producer", ""))

        for idx, page in enumerate(doc):
            text = page.get_text().strip()
            char_len = len(text)
            total_chars += char_len
            images = page.get_images()

            has_text = char_len >= self.min_chars_threshold
            has_image = len(images) > 0

            if has_text:
                text_pages_count += 1
            else:
                scan_indices.append(idx)

            if has_image:
                image_pages_count += 1

        doc.close()

        text_ratio = text_pages_count / total_pages
        image_ratio = image_pages_count / total_pages
        avg_chars = total_chars / total_pages

        if text_ratio >= 0.80:
            p_type = PdfType.NATIVE_TEXT
        elif text_ratio <= 0.15 and image_ratio >= 0.40:
            p_type = PdfType.IMAGE_SCAN
        elif text_ratio > 0.15 and text_ratio < 0.80:
            p_type = PdfType.HYBRID
        elif text_ratio >= 0.60 and ("scan" in creator.lower() or "scan" in producer.lower()):
            p_type = PdfType.OCR_PDF
        else:
            p_type = PdfType.HYBRID

        return PdfClassificationResult(
            pdf_type=p_type,
            text_page_ratio=round(text_ratio, 2),
            image_page_ratio=round(image_ratio, 2),
            avg_chars_per_page=round(avg_chars, 1),
            total_pages=total_pages,
            scan_page_indices=scan_indices,
            creator=creator,
            producer=producer
        )
