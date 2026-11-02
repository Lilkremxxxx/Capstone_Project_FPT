# -*- coding: utf-8 -*-
"""Unit tests for text normalizer."""

import pytest
from src.processing.text_normalizer import TextNormalizer

def test_unicode_nfc_normalization():
    # Decomposed a + acute
    decomposed = "ba\u0301o ca\u0301o ta\u0300i chi\u0301nh"
    normalized = TextNormalizer.normalize_unicode(decomposed)
    assert normalized == "báo cáo tài chính"

def test_junk_line_filter_navigation_header():
    assert TextNormalizer.is_junk_line("BÁO CÁO TÀI CHÍNH HỢP NHẤT")
    assert TextNormalizer.is_junk_line("Trang 12")
    assert not TextNormalizer.is_junk_line("Doanh thu thuần về bán hàng và cung cấp dịch vụ trong quý 1 đạt mức tăng trưởng 24.5%.")

def test_digit_wall_filter():
    matrix_row = "1.1 120.450.000 340.500.000 900.200.000 12.5"
    assert TextNormalizer.is_junk_line(matrix_row)
