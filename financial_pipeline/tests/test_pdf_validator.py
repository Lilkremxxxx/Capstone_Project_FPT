# -*- coding: utf-8 -*-
"""Unit tests for PDF validator."""

import pytest
from src.pdf.validator import PdfValidator

def test_reject_empty_bytes():
    validator = PdfValidator()
    res = validator.validate(b"")
    assert not res.is_valid
    assert res.error_code == "EMPTY_CONTENT"

def test_reject_html_error_page():
    validator = PdfValidator()
    fake_html = b"<!DOCTYPE html><html><body>Error 404 Not Found</body></html>"
    res = validator.validate(fake_html)
    assert not res.is_valid
    assert res.error_code == "INVALID_MAGIC_BYTES"

def test_reject_too_small_payload():
    validator = PdfValidator(min_size_bytes=512)
    tiny_pdf = b"%PDF-1.4 header but too short"
    res = validator.validate(tiny_pdf)
    assert not res.is_valid
    assert res.error_code == "FILE_TOO_SMALL"
