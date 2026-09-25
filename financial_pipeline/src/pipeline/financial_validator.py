# -*- coding: utf-8 -*-
"""Financial Information Coverage and Quality Gate Validator.

Differentiates between Corporate (non-financial) and Banking institutions
with weighted coverage schemas to guarantee completeness and semantic integrity
of financial statements instead of relying on naive character length or page counts.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple

@dataclass
class SectionCoverageItem:
    name: str
    weight: float
    is_core: bool
    detected: bool
    matched_term: Optional[str] = None

@dataclass
class FinancialCoverageResult:
    ticker: str
    industry_type: str
    core_coverage_score: float
    total_coverage_score: float
    ocr_garbage_ratio: float
    quality_gate_passed: bool
    coverage_details: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    failure_reasons: List[str] = field(default_factory=list)

class FinancialCoverageValidator:
    """Evaluates extraction completeness based on domain-specific financial line items and disclosure schemas."""

    BANKING_TICKERS = {
        "VCB", "BID", "CTG", "TCB", "MBB", "ACB", "VPB", "HDB",
        "STB", "VIB", "SHB", "LPB", "MSB", "OCB", "SSB", "EIB", "TPB"
    }

    SECURITIES_TICKERS = {
        "SSI", "VND", "VCI", "HCM", "SHS", "MBS", "VIX", "FTS", "BSI"
    }

    # Schema definitions with keyword regexes
    # Corporate (Non-Financial) Schema (e.g. HPG, FPT, VNM, MWG, VIC)
    CORPORATE_SCHEMA = [
        # Core Financial Statements (Weight 1.0)
        ("balance_sheet", 1.0, True, [
            r"TÀI\s+SẢN\s+NGẮN\s+HẠN", r"TÀI\s+SẢN\s+DÀI\s+HẠN", r"NỢ\s+PHẢI\s+TRẢ",
            r"VỐN\s+CHỦ\s+SỞ\s+HỮU", r"TỔNG\s+CỘNG\s+TÀI\s+SẢN", r"TỔNG\s+CỘNG\s+NGUỒN\s+VỐN",
            r"TAI\s+SAN\s+NGAN\s+HAN", r"VON\s+CHU\s+SO\s+HUU"
        ]),
        ("income_statement", 1.0, True, [
            r"DOANH\s+THU\s+BÁN\s+HÀNG", r"DOANH\s+THU\s+THUẦN", r"GIÁ\s+VỐN\s+HÀNG\s+BÁN",
            r"LỢI\s+NHUẬN\s+GỘP", r"CHI\s+PHÍ\s+TÀI\s+CHÍNH", r"CHI\s+PHÍ\s+BÁN\s+HÀNG",
            r"CHI\s+PHÍ\s+QUẢN\s+LÝ", r"LỢI\s+NHUẬN\s+TRƯỚC\s+THUẾ", r"LỢI\s+NHUẬN\s+SAU\s+THUẾ",
            r"DOANH\s+THU\s+THUAN", r"LOI\s+NHUAN\s+SAU\s+THUE"
        ]),
        ("cash_flow", 1.0, True, [
            r"[LI]ƯU\s+CHUY[ỂEÊ]N\s+TIỀN\s+T[ỆE]",
            r"[LI]UU\s+CHUYEN\s+TIEN\s+TE",
            r"LƯU\s+CHUYỂN\s+TIỀN\s+TỪ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"LƯU\s+CHUYỂN\s+TIỀN\s+TỪ\s+HOẠT\s+ĐỘNG\s+ĐẦU\s+TƯ",
            r"LƯU\s+CHUYỂN\s+TIỀN\s+TỪ\s+HOẠT\s+ĐỘNG\s+TÀI\s+CHÍNH",
            r"TIỀN\s+VÀ\s+TƯƠNG\s+ĐƯƠNG\s+TIỀN\s+CUỐI\s+KỲ",
            r"LUU\s+CHUYEN\s+TIEN\s+TU\s+HOAT\s+DONG\s+KINH\s+DOANH",
            r"TIEN\s+VA\s+TUONG\s+DUONG\s+TIEN"
        ]),
        # Detailed Disclosures
        ("revenue_breakdown", 0.9, False, [
            r"DOANH\s+THU\s+BÁN\s+THÀNH\s+PHẨM", r"DOANH\s+THU\s+CUNG\s+CẤP\s+DỊCH\s+VỤ",
            r"DOANH\s+THU\s+BÁN\s+HÀNG\s+HÓA", r"CÁC\s+KHOẢN\s+GIẢM\s+TRỪ\s+DOANH\s+THU",
            r"DOANH\s+THU\s+THEO\s+BỘ\s+PHẬN", r"CHI\s+TIẾT\s+DOANH\s+THU"
        ]),
        ("cogs_breakdown", 0.9, False, [
            r"GIÁ\s+VỐN\s+CỦA\s+THÀNH\s+PHẨM", r"GIÁ\s+VỐN\s+CỦA\s+HÀNG\s+HÓA",
            r"CHI\s+PHÍ\s+NGUYÊN\s+LIỆU", r"CHI\s+PHÍ\s+NHÂN\s+CÔNG",
            r"CHI\s+PHÍ\s+SẢN\s+XUẤT\s+KINH\s+DOANH\s+THEO\s+YẾU\s+TỐ"
        ]),
        ("financial_income_expense", 0.9, False, [
            r"DOANH\s+THU\s+HOẠT\s+ĐỘNG\s+TÀI\s+CHÍNH", r"CHI\s+PHÍ\s+TÀI\s+CHÍNH",
            r"CHI\s+PHÍ\s+LÃI\s+VAY", r"LÃI\s+TIỀN\s+GỬI", r"LỖ\s+CHÊNH\s+LỆCH\s+TỶ\s+GIÁ"
        ]),
        ("selling_expense", 0.8, False, [
            r"CHI\s+PHÍ\s+BÁN\s+HÀNG", r"CHI\s+PHÍ\s+VẬN\s+CHUYỂN",
            r"CHI\s+PHÍ\s+QUẢNG\s+CÁO", r"CHI\s+PHÍ\s+NHÂN\s+VIÊN\s+BÁN\s+HÀNG"
        ]),
        ("ga_expense", 0.8, False, [
            r"CHI\s+PHÍ\s+QUẢN\s+LÝ\s+DOANH\s+NGHIỆP", r"CHI\s+PHÍ\s+NHÂN\s+VIÊN\s+QUẢN\s+LÝ",
            r"CHI\s+PHÍ\s+DỤNG\s+CỤ\s+ĐỒ\s+DÙNG", r"CHI\s+PHÍ\s+DỊCH\s+VỤ\s+MUA\s+NGOÀI"
        ]),
        ("cash", 0.8, False, [
            r"TIỀN\s+MẶT", r"TIỀN\s+GỬI\s+NGÂN\s+HÀNG", r"CÁC\s+KHOẢN\s+TƯƠNG\s+ĐƯƠNG\s+TIỀN",
            r"TIỀN\s+VÀ\s+CÁC\s+KHOẢN\s+TƯƠNG\s+ĐƯƠNG\s+TIỀN"
        ]),
        ("receivables", 0.8, False, [
            r"PHẢI\s+THU\s+NGẮN\s+HẠN\s+CỦA\s+KHÁCH\s+HÀNG", r"TRẢ\s+TRƯỚC\s+CHO\s+NGƯỜI\s+BÁN",
            r"DỰ\s+PHÒNG\s+PHẢI\s+THU\s+NGẮN\s+HẠN\s+KHÓ\s+ĐÒI", r"PHẢI\s+THU\s+KHÁC"
        ]),
        ("inventory", 0.8, False, [
            r"HÀNG\s+TỒN\s+KHO", r"NGUYÊN\s+LIỆU,\s+VẬT\s+LIỆU", r"CHI\s+PHÍ\s+SẢN\s+XUẤT\s+KINH\s+DOANH\s+DỞ\s+DANG",
            r"THÀNH\s+PHẨM", r"HÀNG\s+HÓA", r"DỰ\s+PHÒNG\s+GIẢM\s+GIÁ\s+HÀNG\s+TỒN\s+KHO"
        ]),
        ("debt", 0.9, False, [
            r"VAY\s+VÀ\s+NỢ\s+THUÊ\s+TÀI\s+CHÍNH\s+NGẮN\s+HẠN",
            r"VAY\s+VÀ\s+NỢ\s+THUÊ\s+TÀI\s+CHÍNH\s+DÀI\s+HẠN",
            r"TRÁI\s+PHIẾU\s+PHÁT\s+HÀNH", r"VAY\s+NGẮN\s+HẠN", r"VAY\s+DÀI\s+HẠN"
        ]),
        ("capex", 0.8, False, [
            r"TÀI\s+SẢN\s+CỐ\s+ĐỊNH\s+HỮU\s+HÌNH", r"TÀI\s+SẢN\s+CỐ\s+ĐỊNH\s+VÔ\s+HÌNH",
            r"CHI\s+PHÍ\s+XÂY\s+DỰNG\s+CƠ\s+BẢN\s+DỞ\s+DANG", r"XÂY\s+DỰNG\s+CƠ\s+BẢN\s+DỞ\s+DANG",
            r"TIỀN\s+CHI\s+MUA\s+SẮM,\s+XÂY\s+DỰNG\s+TÀI\s+SẢN\s+CỐ\s+ĐỊNH"
        ]),
        ("segment_info", 0.7, False, [
            r"BÁO\s+CÁO\s+BỘ\s+PHẬN", r"THÔNG\s+TIN\s+BỘ\s+PHẬN", r"THEO\s+KHU\s+VỰC\s+ĐỊA\s+LÝ",
            r"THEO\s+LĨNH\s+VỰC\s+KINH\s+DOANH", r"BỘ\s+PHẬN\s+KINH\s+DOANH"
        ]),
        ("profit_explanation", 0.9, False, [
            r"GIẢI\s+TRÌNH\s+BIẾN\s+ĐỘNG\s+LỢI\s+NHUẬN", r"GIẢI\s+TRÌNH\s+CHÊNH\s+LỆCH\s+KẾT\s+QUẢ",
            r"GIẢI\s+TRÌNH\s+LỢI\s+NHUẬN\s+SAU\s+THUẾ", r"CÔNG\s+VĂN\s+GIẢI\s+TRÌNH",
            r"BIẾN\s+ĐỘNG\s+LỢI\s+NHUẬN\s+SAU\s+THUẾ", r"LỢI\s+NHUẬN\s+SAU\s+THUẾ\s+TĂNG",
            r"LỢI\s+NHUẬN\s+SAU\s+THUẾ\s+GIẢM"
        ])
    ]

    # Banking Schema (e.g. MBB, VCB, CTG, BID, TCB, VPB)
    BANKING_SCHEMA = [
        # Core Financial Statements (Weight 1.0)
        ("balance_sheet", 1.0, True, [
            r"TIỀN\s+MẶT,\s+VÀNG\s+BẠC", r"TIỀN\s+GỬI\s+TẠI\s+NHNN", r"TIỀN\s+GỬI\s+TẠI\s+CÁC\s+TCTD",
            r"CHO\s+VAY\s+KHÁCH\s+HÀNG", r"TIỀN\s+GỬI\s+CỦA\s+KHÁCH\s+HÀNG",
            r"PHÁT\s+HÀNH\s+GIẤY\s+TỜ\s+CÓ\s+GIÁ", r"VỐN\s+VÀ\s+CÁC\s+QUỸ",
            r"TỔNG\s+NỢ\s+PHẢI\s+TRẢ\s+VÀ\s+VỐN\s+CHỦ\s+SỞ\s+HỮU", r"TỔNG\s+TÀI\s+SẢN"
        ]),
        ("income_statement", 1.0, True, [
            r"THU\s+NHẬP\s+LÃI\s+VÀ\s+CÁC\s+KHOẢN\s+THU\s+NHẬP\s+TƯƠNG\s+TỰ",
            r"CHI\s+PHÍ\s+LÃI\s+VÀ\s+CÁC\s+CHI\s+PHÍ\s+TƯƠNG\s+TỰ",
            r"THU\s+NHẬP\s+LÃI\s+THUẦN", r"LÃI\s+THUẦN\s+TỪ\s+HOẠT\s+ĐỘNG\s+DỊCH\s+VỤ",
            r"LỢI\s+NHUẬN\s+THUẦN\s+TỪ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"TỔNG\s+LỢI\s+NHUẬN\s+TRƯỚC\s+THUẾ", r"LỢI\s+NHUẬN\s+SAU\s+THUẾ"
        ]),
        ("cash_flow", 1.0, True, [
            r"[LI]ƯU\s+CHUY[ỂEÊ]N\s+TIỀN\s+T[ỆE]",
            r"[LI]UU\s+CHUYEN\s+TIEN\s+TE",
            r"LƯU\s+CHUYỂN\s+TIỀN\s+TỆ",
            r"[LI]ƯU\s+CHUY[ỂEÊ]N\s+TIỀN\s+THUẦN\s+TỪ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"TIỀN\s+VÀ\s+TƯƠNG\s+ĐƯƠNG\s+TIỀN\s+ĐẦU\s+KỲ",
            r"TIỀN\s+VÀ\s+TƯƠNG\s+ĐƯƠNG\s+TIỀN\s+CUỐI\s+KỲ"
        ]),
        # Banking Specific Income & Operating Items
        ("net_interest_income", 1.0, False, [
            r"THU\s+NHẬP\s+LÃI\s+THUẦN", r"THU\s+NHẬP\s+TỪ\s+LÃI", r"CHI\s+PHÍ\s+TRẢ\s+LÃI",
            r"THU\s+LAI\s+THUAN"
        ]),
        ("fee_income", 0.9, False, [
            r"LÃI\s+THUẦN\s+TỪ\s+HOẠT\s+ĐỘNG\s+DỊCH\s+VỤ", r"THU\s+NHẬP\s+TỪ\s+HOẠT\s+ĐỘNG\s+DỊCH\s+VỤ",
            r"CHI\s+PHÍ\s+HOẠT\s+ĐỘNG\s+DỊCH\s+VỤ"
        ]),
        ("fx_securities_income", 0.9, False, [
            r"HOẠT\s+ĐỘNG\s+KINH\s+DOANH\s+NGOẠI\s+HỐI", r"CHỨNG\s+KHOÁN\s+KINH\s+DOANH",
            r"CHỨNG\s+KHOÁN\s+ĐẦU\s+TƯ", r"LÃI\s+THUẦN\s+TỪ\s+MUA\s+BÁN\s+CHỨNG\s+KHOÁN"
        ]),
        ("operating_expenses", 0.9, False, [
            r"CHI\s+PHÍ\s+HOẠT\s+ĐỘNG", r"CHI\s+CHO\s+NHÂN\s+VIÊN", r"CHI\s+PHÍ\s+QUẢN\s+LÝ\s+CÔNG\s+VỤ",
            r"CHI\s+VỀ\s+TÀI\s+SẢN"
        ]),
        ("provision_expense", 0.9, False, [
            r"CHI\s+PHÍ\s+DỰ\s+PHÒNG\s+RỦI\s+RO\s+TÍN\s+DỤNG", r"DỰ\s+PHÒNG\s+RỦI\s+RO\s+CHO\s+VAY",
            r"CHI\s+PHÍ\s+DỰ\s+PHÒNG"
        ]),
        ("profit_before_tax", 1.0, False, [
            r"TỔNG\s+LỢI\s+NHUẬN\s+TRƯỚC\s+THUẾ", r"LỢI\s+NHUẬN\s+TRƯỚC\s+THUẾ"
        ]),
        ("profit_after_tax", 1.0, False, [
            r"LỢI\s+NHUẬN\s+SAU\s+THUẾ\s+TNDN", r"LỢI\s+NHUẬN\s+SAU\s+THUẾ",
            r"LỢI\s+NHUẬN\s+THUẦN\s+SAU\s+THUẾ"
        ]),
        # Banking Asset & Credit Items
        ("gross_loans", 0.9, False, [
            r"CHO\s+VAY\s+KHÁCH\s+HÀNG", r"DƯ\s+NỢ\s+CHO\s+VAY", r"CÁC\s+KHOẢN\s+CHO\s+VAY"
        ]),
        ("loan_loss_reserve", 0.9, False, [
            r"DỰ\s+PHÒNG\s+RỦI\s+RO\s+CHO\s+VAY\s+KHÁCH\s+HÀNG", r"DỰ\s+PHÒNG\s+CỤ\s+THỂ",
            r"DỰ\s+PHÒNG\s+CHUNG"
        ]),
        ("npl_groups", 0.9, False, [
            r"NỢ\s+CẦN\s+CHÚ\s+Ý", r"NỢ\s+DƯỚI\s+TIÊU\s+CHUẨN", r"NỢ\s+NGHI\s+NGỜ",
            r"NỢ\s+CÓ\s+KHẢ\s+NĂNG\s+MẤT\s+VỐN", r"PHÂN\s+LOẠI\s+NỢ",
            r"NHÓM\s+1", r"NHÓM\s+2", r"NHÓM\s+3", r"NHÓM\s+4", r"NHÓM\s+5"
        ]),
        ("customer_deposits", 0.9, False, [
            r"TIỀN\s+GỬI\s+CỦA\s+KHÁCH\s+HÀNG", r"TIỀN\s+GỬI\s+KHÔNG\s+KỲ\s+HẠN",
            r"TIỀN\s+GỬI\s+CÓ\s+KỲ\s+HẠN", r"TIEN\s+GUI\s+CUA\s+KHACH\s+HANG"
        ]),
        ("issued_papers", 0.8, False, [
            r"PHÁT\s+HÀNH\s+GIẤY\s+TỜ\s+CÓ\s+GIÁ", r"CHỨNG\s+CHỈ\s+TIỀN\s+GỬI",
            r"TRÁI\s+PHIẾU\s+CHUYỂN\s+ĐỔI", r"GIẤY\s+TỜ\s+CÓ\s+GIÁ"
        ]),
        ("securities_portfolio", 0.8, False, [
            r"CHỨNG\s+KHOÁN\s+ĐẦU\s+TƯ", r"CHỨNG\s+KHOÁN\s+SẴN\s+SÀNG\s+ĐỂ\s+BÁN",
            r"CHỨNG\s+KHOÁN\s+GIỮ\s+ĐẾN\s+NGÀY\s+ĐÁO\s+HẠN", r"CHỨNG\s+KHOÁN\s+NỢ"
        ]),
        ("capital_equity", 0.9, False, [
            r"VỐN\s+CHỦ\s+SỞ\s+HỮU", r"VỐN\s+ĐIỀU\s+LỆ", r"CÁC\s+QUỸ\s+CỦA\s+TCTD",
            r"LỢI\s+NHUẬN\s+CHƯA\s+PHÂN\s+PHỐI"
        ]),
        ("eps", 0.8, False, [
            r"LÃI\s+CƠ\s+BẢN\s+TRÊN\s+CỔ\s+PHIẾU", r"EPS", r"THU\s+NHẬP\s+TRÊN\s+MỖI\s+CỔ\s+PHIẾU"
        ]),
        # Risk Management Disclosures
        ("credit_risk_disclosure", 0.8, False, [
            r"QUẢN\s+LÝ\s+RỦI\s+RO\s+TÍN\s+DỤNG", r"RỦI\s+RO\s+TÍN\s+DỤNG",
            r"TÀI\s+SẢN\s+BẢO\s+ĐẢM", r"CHẤT\s+LƯỢNG\s+TÍN\s+DỤNG"
        ]),
        ("liquidity_risk_disclosure", 0.8, False, [
            r"QUẢN\s+LÝ\s+RỦI\s+RO\s+THANH\s+KHOẢN", r"RỦI\s+RO\s+THANH\s+KHOẢN",
            r"KỲ\s+HẠN\s+CÒN\s+LẠI", r"CHÊNH\s+LỆCH\s+THANH\s+KHOẢN"
        ]),
        ("interest_rate_risk", 0.8, False, [
            r"RỦI\s+RO\s+LÃI\s+SUẤT", r"ĐỊNH\s+GIÁ\s+LẠI\s+LÃI\s+SUẤT",
            r"ĐỘ\s+NHẠY\s+LÃI\s+SUẤT"
        ]),
        ("profit_explanation", 0.9, False, [
            r"GIẢI\s+TRÌNH\s+BIẾN\s+ĐỘNG\s+LỢI\s+NHUẬN", r"GIẢI\s+TRÌNH\s+CHÊNH\s+LỆCH\s+KẾT\s+QUẢ",
            r"GIẢI\s+TRÌNH\s+LỢI\s+NHUẬN\s+SAU\s+THUẾ", r"CÔNG\s+VĂN\s+GIẢI\s+TRÌNH",
            r"BIẾN\s+ĐỘNG\s+LỢI\s+NHUẬN\s+SAU\s+THUẾ"
        ])
    ]

    @classmethod
    def get_industry_type(cls, ticker: str) -> str:
        """Categorizes ticker as BANKING, SECURITIES, or CORPORATE."""
        t = ticker.upper().strip()
        if t in cls.BANKING_TICKERS:
            return "BANKING"
        elif t in cls.SECURITIES_TICKERS:
            return "SECURITIES"
        return "CORPORATE"

    @classmethod
    def normalize_text_for_search(cls, text: Any) -> str:
        """Produces uppercase text with simplified accents to survive OCR noise."""
        if not text or not isinstance(text, str):
            return ""
        # Unicode NFC
        t = unicodedata.normalize("NFC", text).upper()
        # Common OCR fixes
        t = re.sub(r"\bKINII\b", "KINH", t)
        t = re.sub(r"\bDOANII\b", "DOANH", t)
        t = re.sub(r"\bIỢP\b", "HỢP", t)
        t = re.sub(r"\bNIIÁT\b", "NHẤT", t)
        t = re.sub(r"\bNIIÂT\b", "NHẤT", t)
        t = re.sub(r"\bTHÀNII\b", "THÀNH", t)
        t = re.sub(r"\bCIÍNHI\b", "CHÍNH", t)
        t = re.sub(r"\bCIUYỂN\b", "CHUYỂN", t)
        t = re.sub(r"\bCIUYEN\b", "CHUYEN", t)
        t = re.sub(r"\bTHUẨN\b", "THUẦN", t)
        t = re.sub(r"\bTHUN\b", "THUẦN", t)
        t = re.sub(r"\bIOẠT\b", "HOẠT", t)
        t = re.sub(r"\bDỘNG\b", "ĐỘNG", t)
        t = re.sub(r"\bDẦUTƯ\b", "ĐẦU TƯ", t)
        t = re.sub(r"\bKÉT\b", "KẾT", t)
        t = re.sub(r"\bĐÓI\b", "ĐỐI", t)
        t = re.sub(r"\bCẴN\b", "CÂN", t)
        t = re.sub(r"\bCẢC\b", "CÁC", t)
        t = re.sub(r"\bIƯU\b", "LƯU", t)
        t = re.sub(r"\bIUU\b", "LUU", t)
        t = re.sub(r"\bCHUYÊN\b", "CHUYỂN", t)
        t = re.sub(r"\bIỢI\b", "LỢI", t)
        return t

    @classmethod
    def calculate_ocr_garbage_ratio(cls, text: Any) -> float:
        """
        Calculates ratio of garbage tokens.
        Garbage tokens include:
        - Words with mixed digits and letters (e.g. '888g82ẵẵ98', 'gi20', 'ng0a1')
        - Sequences of strange symbols or non-Vietnamese clusters
        - Extremely short broken lines
        """
        if not text or not isinstance(text, str):
            return 1.0
        words = text.split()
        if not words:
            return 1.0

        garbage_count = 0
        for w in words:
            # Strip outer punctuation
            clean_w = w.strip(".,;:()[]{}\"'`!?-/\\")
            if not clean_w:
                continue

            # Check mixed alpha & numeric within a single token (excluding valid form codes like Q1, B01, B02)
            has_alpha = any(c.isalpha() for c in clean_w)
            has_digit = any(c.isdigit() for c in clean_w)
            
            if has_alpha and has_digit:
                if clean_w.upper() not in {"Q1", "Q2", "Q3", "Q4", "B01", "B02", "B03", "B09", "B05", "TT200", "TT202"}:
                    garbage_count += 1
                    continue

            # Check repeated consonant clusters or absurd punctuation inside token
            if re.search(r"[^\w\s]{2,}", clean_w):
                garbage_count += 1
                continue

            # Check single isolated consonants without meaning (e.g. 'j', 'z', 'f' in Vietnamese)
            if len(clean_w) == 1 and clean_w.lower() in {'j', 'w', 'f', 'z'}:
                garbage_count += 1
                continue

        return round(garbage_count / max(len(words), 1), 3)

    @classmethod
    def validate(
        cls,
        ticker: str,
        full_text: str,
        sections: Optional[Dict[str, Optional[str]]] = None
    ) -> FinancialCoverageResult:
        """
        Validates the extracted text and detected sections against the industry schema.
        Returns detailed coverage metrics and pass/fail gate decision.
        """
        industry = cls.get_industry_type(ticker)
        schema = cls.BANKING_SCHEMA if industry == "BANKING" else cls.CORPORATE_SCHEMA

        norm_full = cls.normalize_text_for_search(full_text)
        sections = sections or {}

        # Also search in individual detected section texts
        norm_sections = {
            k: cls.normalize_text_for_search(v) if v else ""
            for k, v in sections.items()
        }

        coverage_details: Dict[str, Dict[str, Any]] = {}
        failure_reasons: List[str] = []

        total_weight = sum(item[1] for item in schema)
        achieved_weight = 0.0
        core_items_count = sum(1 for item in schema if item[2])
        core_items_achieved = 0

        for name, weight, is_core, patterns in schema:
            matched_term = None
            
            # Check 1: In dedicated section if it exists
            target_text = norm_full
            if name in norm_sections and norm_sections[name]:
                # Combine section text with full text
                target_text = norm_sections[name] + "\n" + norm_full

            for pat in patterns:
                m = re.search(pat, target_text)
                if m:
                    matched_term = m.group(0)
                    break

            detected = (matched_term is not None)
            
            if detected:
                achieved_weight += weight
                if is_core:
                    core_items_achieved += 1
            else:
                if is_core:
                    failure_reasons.append(f"Missing core financial schedule: [{name}]")

            coverage_details[name] = {
                "weight": weight,
                "is_core": is_core,
                "detected": detected,
                "matched_term": matched_term
            }

        core_score = round(core_items_achieved / max(core_items_count, 1), 2)
        total_score = round(achieved_weight / max(total_weight, 1.0), 3)
        garbage_ratio = cls.calculate_ocr_garbage_ratio(full_text)

        # Quality Gate Criteria:
        # 1. Core financial statements must ALL be present (core_score == 1.0)
        # 2. Total weighted financial coverage must be at least 65% (0.65)
        # 3. OCR garbage ratio must be under 18% (0.18)
        # 4. Total text length must be reasonable for financial reports (> 3000 chars)
        gate_passed = True

        if core_score < 1.0:
            gate_passed = False
        if total_score < 0.65:
            gate_passed = False
            failure_reasons.append(f"Financial coverage score ({total_score*100:.1f}%) is below 65.0% threshold")
        if garbage_ratio > 0.18:
            gate_passed = False
            failure_reasons.append(f"OCR garbage ratio ({garbage_ratio*100:.1f}%) exceeds acceptable 18.0% limit")
        if len(full_text.strip()) < 3000:
            gate_passed = False
            failure_reasons.append(f"Extracted text too short ({len(full_text.strip())} chars)")

        return FinancialCoverageResult(
            ticker=ticker.upper(),
            industry_type=industry,
            core_coverage_score=core_score,
            total_coverage_score=total_score,
            ocr_garbage_ratio=garbage_ratio,
            quality_gate_passed=gate_passed,
            coverage_details=coverage_details,
            failure_reasons=failure_reasons
        )
