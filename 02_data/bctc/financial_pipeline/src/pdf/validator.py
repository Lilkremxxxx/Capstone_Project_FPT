# -*- coding: utf-8 -*-
"""Validation for downloaded PDF documents."""

from dataclasses import dataclass
from typing import Optional
import pymupdf

@dataclass
class PdfValidationResult:
    """Outcome of structural validation on PDF binary stream."""
    is_valid: bool
    page_count: int = 0
    error_code: Optional[str] = None
    error_message: Optional[str] = None

class PdfValidator:
    """Checks magic bytes, minimum file size, and PyMuPDF document loadability."""

    def __init__(self, min_size_bytes: int = 5120):
        self.min_size_bytes = min_size_bytes

    def validate(self, content: bytes) -> PdfValidationResult:
        if not content:
            return PdfValidationResult(False, 0, "EMPTY_CONTENT", "Downloaded byte buffer is empty")

        if not content.startswith(b"%PDF"):
            return PdfValidationResult(
                False, 0, "INVALID_MAGIC_BYTES", "File does not start with standard %PDF signature"
            )

        if len(content) < self.min_size_bytes:
            return PdfValidationResult(
                False, 0, "FILE_TOO_SMALL", f"Size ({len(content)} bytes) below minimum {self.min_size_bytes} bytes"
            )

        try:
            doc = pymupdf.open(stream=content, filetype="pdf")
            page_count = len(doc)
            if page_count == 0:
                doc.close()
                return PdfValidationResult(False, 0, "ZERO_PAGES", "PDF contains 0 pages")
            doc.close()
            return PdfValidationResult(True, page_count, None, None)
        except Exception as e:
            return PdfValidationResult(False, 0, "CORRUPT_PDF", f"PyMuPDF failed to parse document: {e}")
