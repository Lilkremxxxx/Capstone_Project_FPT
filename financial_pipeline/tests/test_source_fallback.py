# -*- coding: utf-8 -*-
"""Unit tests for multi-level source fallback and rejection handling."""

import pytest
from unittest.mock import MagicMock
import pymupdf

from src.models.document import DocumentQuery, DocumentCandidate
from src.models.enums import DocumentType, SourcePriority
from src.sources.base import BaseFinancialSource
from src.sources.resolver import FinancialDocumentResolver
from src.pdf.validator import PdfValidator

class MockFailingSource(BaseFinancialSource):
    def search_candidates(self, query: DocumentQuery):
        return [DocumentCandidate(
            ticker=query.ticker, year=query.year, quarter=query.quarter,
            document_type=query.document_type, source="source_a",
            source_url="https://source-a.vn/404.pdf", priority=SourcePriority.OFFICIAL_EXCHANGE
        )]

class MockHtmlSource(BaseFinancialSource):
    def search_candidates(self, query: DocumentQuery):
        return [DocumentCandidate(
            ticker=query.ticker, year=query.year, quarter=query.quarter,
            document_type=query.document_type, source="source_b",
            source_url="https://source-b.vn/fake_html.pdf", priority=SourcePriority.COMPANY_IR
        )]

class MockWorkingSource(BaseFinancialSource):
    def search_candidates(self, query: DocumentQuery):
        return [DocumentCandidate(
            ticker=query.ticker, year=query.year, quarter=query.quarter,
            document_type=query.document_type, source="source_c",
            source_url="https://source-c.vn/valid.pdf", priority=SourcePriority.VIETSTOCK
        )]

def test_source_fallback_orchestration():
    # Generate a real minimal 1-page PDF using PyMuPDF
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 50), "BÁO CÁO TÀI CHÍNH HỢP NHẤT QUÝ 1 NĂM 2026")
    valid_pdf_bytes = doc.tobytes()
    doc.close()

    # Mock HTTP client
    mock_http = MagicMock()
    def mock_download(url, max_bytes=157286400):
        if "404" in url:
            return False, None, 404, "Not Found"
        elif "fake_html" in url:
            return False, None, 200, "Invalid magic bytes (not %PDF)"
        elif "valid" in url:
            return True, valid_pdf_bytes, 200, None
        return False, None, 500, "Unknown"

    mock_http.download_pdf.side_effect = mock_download

    validator = PdfValidator(min_size_bytes=100)
    sources = [
        MockFailingSource("source_a", SourcePriority.OFFICIAL_EXCHANGE),
        MockHtmlSource("source_b", SourcePriority.COMPANY_IR),
        MockWorkingSource("source_c", SourcePriority.VIETSTOCK)
    ]

    resolver = FinancialDocumentResolver(sources, mock_http, validator)
    query = DocumentQuery("FPT", 2026, "Q1", DocumentType.CONSOLIDATED)

    candidate, content, val_res = resolver.resolve(query)

    assert candidate is not None
    assert candidate.source == "source_c"
    assert val_res.is_valid
    assert val_res.page_count == 1
    assert content == valid_pdf_bytes
