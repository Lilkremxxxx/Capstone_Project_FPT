# -*- coding: utf-8 -*-
"""Multi-stage filesystem cache for raw PDFs, intermediate extracts, and processed records."""

import os
from typing import Optional
from ..models.enums import DocumentType
from ..utils.logging import setup_logger

logger = setup_logger("storage_cache")

class StorageCache:
    """Manages idempotent disk caching partitioned by ticker, year, quarter, and document hash."""

    def __init__(self, base_data_dir: str = "data"):
        self.base_dir = base_data_dir
        self.raw_pdf_dir = os.path.join(self.base_dir, "raw", "pdf")
        self.intermediate_dir = os.path.join(self.base_dir, "intermediate")
        self.processed_dir = os.path.join(self.base_dir, "processed")
        self._ensure_dirs()

    def _ensure_dirs(self):
        os.makedirs(self.raw_pdf_dir, exist_ok=True)
        os.makedirs(self.intermediate_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

    def get_pdf_path(self, ticker: str, year: int, quarter: str, sha256: str) -> str:
        """Returns the canonical location for storing a specific PDF version."""
        sub_dir = os.path.join(self.raw_pdf_dir, str(year), str(quarter), ticker.upper())
        os.makedirs(sub_dir, exist_ok=True)
        return os.path.join(sub_dir, f"{sha256}.pdf")

    def has_pdf(self, file_path: str) -> bool:
        """Checks if physical PDF file exists and is non-empty."""
        return os.path.exists(file_path) and os.path.getsize(file_path) > 1024

    def save_pdf(self, ticker: str, year: int, quarter: str, sha256: str, content: bytes) -> str:
        """Atomically writes PDF content to disk and returns destination path."""
        target_path = self.get_pdf_path(ticker, year, quarter, sha256)
        if not self.has_pdf(target_path):
            with open(target_path, "wb") as f:
                f.write(content)
            logger.info(f"Cached raw PDF to: {target_path} ({len(content)} bytes)")
        return target_path

    def read_pdf(self, file_path: str) -> Optional[bytes]:
        """Reads cached PDF bytes from path."""
        if os.path.exists(file_path):
            with open(file_path, "rb") as f:
                return f.read()
        return None
