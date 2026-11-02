# -*- coding: utf-8 -*-
"""Unit tests for section detector ensuring zero text duplication between accounting schedules."""

import pytest
from src.pdf.extractor import ExtractedPage
from src.processing.section_detector import SectionDetector

def test_non_overlapping_section_detection():
    detector = SectionDetector()
    pages = [
        ExtractedPage(1, "BÁO CÁO CỦA TỔNG GIÁM ĐỐC\nTổng quan hoạt động doanh nghiệp.", False, 60, 10),
        ExtractedPage(2, "BẢNG CÂN ĐỐI KẾ TOÁN HỢP NHẤT\nTài sản ngắn hạn: 120.000 tỷ.", False, 60, 10),
        ExtractedPage(3, "BÁO CÁO KẾT QUẢ HOẠT ĐỘNG KINH DOANH\nDoanh thu thuần: 35.000 tỷ.", False, 65, 10),
        ExtractedPage(4, "BÁO CÁO LƯU CHUYỂN TIỀN TỆ\nLưu chuyển tiền từ HĐKD: dương 5.000 tỷ.", False, 70, 11),
        ExtractedPage(5, "BẢN THUYẾT MINH BÁO CÁO TÀI CHÍNH\n1. Đặc điểm hoạt động...", False, 60, 10),
        ExtractedPage(6, "THUYẾT MINH (tiếp theo)\nChi tiết các khoản vay ngắn hạn và lãi suất.", False, 70, 12),
        ExtractedPage(7, "GIẢI TRÌNH BIẾN ĐỘNG LỢI NHUẬN SAU THUẾ\nLợi nhuận quý này tăng 15% do mở rộng thị trường.", False, 80, 14),
    ]

    sections = detector.detect_sections(pages)
    
    assert sections["balance_sheet"] is not None
    assert "Tài sản ngắn hạn" in sections["balance_sheet"]
    assert "Doanh thu thuần" not in sections["balance_sheet"]  # Zero duplication!

    assert sections["income_statement"] is not None
    assert "Doanh thu thuần" in sections["income_statement"]
    assert "Tài sản ngắn hạn" not in sections["income_statement"]

    assert sections["notes"] is not None
    assert "Đặc điểm hoạt động" in sections["notes"]
    assert "Lợi nhuận quý này tăng 15%" not in sections["notes"]

    assert sections["explanation"] is not None
    assert "Lợi nhuận quý này tăng 15%" in sections["explanation"]
