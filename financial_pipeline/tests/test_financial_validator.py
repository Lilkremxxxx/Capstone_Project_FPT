# -*- coding: utf-8 -*-
"""Unit tests for FinancialCoverageValidator across Corporate and Banking schemas."""

import pytest
from src.pipeline.financial_validator import FinancialCoverageValidator

def test_corporate_validator_full_coverage():
    sample_hpg_text = """
    CÔNG TY CỔ PHẦN TẬP ĐOÀN HÒA PHÁT
    BẢNG CÂN ĐỐI KẾ TOÁN HỢP NHẤT
    Tài sản ngắn hạn: 120.000.000.000
    Tài sản dài hạn: 80.000.000.000
    Nợ phải trả: 90.000.000.000
    Vốn chủ sở hữu: 110.000.000.000
    Tổng cộng tài sản: 200.000.000.000
    Tổng cộng nguồn vốn: 200.000.000.000

    BÁO CÁO KẾT QUẢ KINH DOANH HỢP NHẤT
    Doanh thu bán hàng và cung cấp dịch vụ: 35.000.000.000
    Doanh thu thuần: 34.500.000.000
    Giá vốn hàng bán: 28.000.000.000
    Lợi nhuận gộp: 6.500.000.000
    Doanh thu hoạt động tài chính: 500.000.000
    Chi phí tài chính: 800.000.000
    Chi phí bán hàng: 1.200.000.000
    Chi phí quản lý doanh nghiệp: 900.000.000
    Lợi nhuận trước thuế: 4.100.000.000
    Lợi nhuận sau thuế: 3.200.000.000

    BÁO CÁO LƯU CHUYỂN TIỀN TỆ HỢP NHẤT
    Lưu chuyển tiền từ hoạt động kinh doanh: 5.000.000.000
    Lưu chuyển tiền từ hoạt động đầu tư: -2.000.000.000
    Lưu chuyển tiền từ hoạt động tài chính: -1.000.000.000
    Tiền và tương đương tiền cuối kỳ: 12.000.000.000

    THUYẾT MINH BÁO CÁO TÀI CHÍNH
    1. Tiền và các khoản tương đương tiền: 12.000.000.000
    2. Phải thu ngắn hạn của khách hàng: 8.000.000.000
    3. Hàng tồn kho: chi phí sản xuất kinh doanh dở dang, thành phẩm, hàng hóa: 42.000.000.000
    4. Vay và nợ thuê tài chính ngắn hạn: 25.000.000.000
    5. Tài sản cố định hữu hình, xây dựng cơ bản dở dang: 70.000.000.000
    6. Báo cáo bộ phận theo khu vực địa lý và lĩnh vực kinh doanh thép.
    7. Giải trình biến động lợi nhuận sau thuế quý này tăng so với cùng kỳ năm trước.
    """ + (" Dữ liệu chi tiết bổ sung tài chính doanh nghiệp hợp nhất." * 60)

    res = FinancialCoverageValidator.validate("HPG", sample_hpg_text)
    assert res.industry_type == "CORPORATE"
    assert res.core_coverage_score == 1.0
    assert res.total_coverage_score >= 0.85
    assert res.ocr_garbage_ratio < 0.05
    assert res.quality_gate_passed is True

def test_failure_mode_1_hpg_missing_sections():
    # Only Balance Sheet and Notes 1-5, missing Income Statement and Cash Flow (HPG failure mode 1)
    incomplete_hpg_text = """
    CÔNG TY CỔ PHẦN TẬP ĐOÀN HÒA PHÁT
    BẢNG CÂN ĐỐI KẾ TOÁN HỢP NHẤT
    Tài sản ngắn hạn: 120.000.000.000
    Tài sản dài hạn: 80.000.000.000
    Nợ phải trả: 90.000.000.000
    Vốn chủ sở hữu: 110.000.000.000
    Tổng cộng tài sản: 200.000.000.000
    THUYẾT MINH BÁO CÁO TÀI CHÍNH
    1. Tiền và tương đương tiền.
    """ + (" Nội dung thuyết minh lặp lại rất dài." * 150)

    res = FinancialCoverageValidator.validate("HPG", incomplete_hpg_text)
    assert res.industry_type == "CORPORATE"
    assert res.core_coverage_score < 1.0  # Fails because Income Statement & Cash Flow are missing!
    assert res.quality_gate_passed is False
    assert any("income_statement" in r for r in res.failure_reasons)
    assert any("cash_flow" in r for r in res.failure_reasons)

def test_banking_validator_full_coverage():
    sample_mbb_text = """
    NGÂN HÀNG THƯƠNG MẠI CỔ PHẦN QUÂN ĐỘI
    BẢNG CÂN ĐỐI KẾ TOÁN HỢP NHẤT
    Tiền mặt, vàng bạc: 3.500.000 triệu đồng
    Tiền gửi tại NHNN: 15.000.000 triệu đồng
    Cho vay khách hàng: 450.000.000 triệu đồng
    Dự phòng rủi ro cho vay khách hàng: -6.500.000 triệu đồng
    Tiền gửi của khách hàng: 400.000.000 triệu đồng
    Phát hành giấy tờ có giá: 70.000.000 triệu đồng
    Vốn chủ sở hữu và vốn điều lệ: 45.000.000 triệu đồng
    Tổng tài sản: 650.000.000 triệu đồng
    Tổng nợ phải trả và vốn chủ sở hữu: 650.000.000 triệu đồng

    BÁO CÁO KẾT QUẢ KINH DOANH HỢP NHẤT
    Thu nhập lãi và các khoản thu nhập tương tự: 12.000.000 triệu đồng
    Chi phí lãi và các chi phí tương tự: 5.500.000 triệu đồng
    Thu nhập lãi thuần: 6.500.000 triệu đồng
    Lãi thuần từ hoạt động dịch vụ: 1.200.000 triệu đồng
    Hoạt động kinh doanh ngoại hối và chứng khoán đầu tư: 800.000 triệu đồng
    Chi phí hoạt động: 2.100.000 triệu đồng
    Chi phí dự phòng rủi ro tín dụng: 1.500.000 triệu đồng
    Tổng lợi nhuận trước thuế: 4.900.000 triệu đồng
    Lợi nhuận sau thuế TNDN: 3.920.000 triệu đồng
    Lãi cơ bản trên cổ phiếu EPS: 1.250 đồng

    BÁO CÁO LƯU CHUYỂN TIỀN TỆ
    Lưu chuyển tiền thuần từ hoạt động kinh doanh: 10.000.000 triệu đồng
    Tiền và tương đương tiền cuối kỳ: 35.000.000 triệu đồng

    THUYẾT MINH BÁO CÁO TÀI CHÍNH
    Phân loại nợ: Nhóm 1, Nợ cần chú ý nhóm 2, Nợ dưới tiêu chuẩn nhóm 3, Nợ nghi ngờ nhóm 4, Nợ có khả năng mất vốn nhóm 5.
    Chứng khoán sẵn sàng để bán và giữ đến ngày đáo hạn.
    Quản lý rủi ro tín dụng, quản trị rủi ro thanh khoản, rủi ro lãi suất.
    Giải trình biến động lợi nhuận sau thuế tăng trưởng do thu nhập tín dụng và dịch vụ.
    """ + (" Thuyết minh ngân hàng bổ sung." * 60)

    res = FinancialCoverageValidator.validate("MBB", sample_mbb_text)
    assert res.industry_type == "BANKING"
    assert res.core_coverage_score == 1.0
    assert res.total_coverage_score >= 0.80
    assert res.quality_gate_passed is True

def test_failure_mode_2_mbb_ocr_garbage():
    # Long text with broken OCR tokens (MBB failure mode 2)
    garbage_text = """
    NGÂN HÀNG MBB BCTC
    888g82ẵẵ98 9992389//-- ksdjf0234
    gi20 dich hẳl doải ng0a1 te dẳi ngcai té kíẺm tojn
    x8x8293 kskdkf00293 /// \\\ 88237499
    ===---+++___ 8382928374 8283749929283
    """ * 100

    res = FinancialCoverageValidator.validate("MBB", garbage_text)
    assert res.industry_type == "BANKING"
    assert res.ocr_garbage_ratio > 0.18
    assert res.quality_gate_passed is False
    assert any("garbage" in r.lower() for r in res.failure_reasons)
