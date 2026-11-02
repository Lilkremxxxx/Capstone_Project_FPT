import re
from typing import Tuple
from .models import StatementType, EvidenceStatus

class SemanticClassifier:
    """
    Classifies sentence semantics into StatementType and EvidenceStatus
    with Vietnamese grammatical and negative polarity detection.
    """

    NEGATIVE_PATTERNS = [
        r'(?:chưa|không|chưa từng|chưa có kế hoạch|không áp dụng|chưa áp dụng|chưa thực hiện)\s+(?:áp dụng|kiểm kê|ban hành|lắp đặt|sử dụng|thực hiện|công bố)',
        r'(?:không phát sinh|không có|không xảy ra)\s+(?:tai nạn|sự cố|vi phạm|tranh chấp)',
        r'(?:chưa hoàn thành|chưa ghi nhận|chưa đo lường)'
    ]

    PLANNED_PATTERNS = [
        r'(?:dự kiến|kế hoạch|sẽ triển khai|sẽ thực hiện|chuẩn bị triển khai|lộ trình|đang nghiên cứu|từng bước triển khai)',
        r'(?:trong năm tới|trong giai đoạn tới|thời gian tới sẽ)'
    ]

    TARGET_PATTERNS = [
        r'(?:mục tiêu|cam kết|phấn đấu|hướng tới|định hướng đến năm|tầm nhìn đến năm|net zero vào năm)',
        r'(?:giảm phát thải \d+%.*vào năm)'
    ]

    POLICY_PATTERNS = [
        r'(?:chính sách|quy chế|quy định|nguyên tắc|cam kết tuân thủ|chủ trương|hướng dẫn)'
    ]

    ACTUAL_PATTERNS = [
        r'(?:đã hoàn thành|đã kiểm kê|đã thực hiện|đã áp dụng|đạt mức|chi trả|tổng số|chiếm tỷ lệ|ghi nhận|trong năm \d{4})',
        r'(?:được cấp chứng chỉ|đạt chứng nhận)'
    ]

    INDICATOR_MAP = {
        # Environment
        "CHÍNH SÁCH MÔI TRƯỜNG VÀ PHÁT THẢI": "E01",
        "ESG_ENVIRONMENT_TEXT": "E01",
        "KHÍ NHÀ KÍNH": "E01",
        "PHÁT THẢI": "E01",
        "TIÊU THỤ NĂNG LƯỢNG": "E02",
        "NĂNG LƯỢNG": "E02",
        "NĂNG LƯỢNG TÁI TẠO": "E03",
        "ĐIỆN MẶT TRỜI": "E03",
        "NƯỚC THẢI": "E04",
        "CHẤT THẢI": "E04",
        "TUÂN THỦ MÔI TRƯỜNG": "E05",
        "RỦI RO MÔI TRƯỜNG": "E05",
        "MỤC TIÊU XANH": "E06",
        # Social
        "PHÁT TRIỂN NGUỒN NHÂN LỰC VÀ ĐÀO TẠO": "S01",
        "ESG_SOCIAL_TEXT": "S01",
        "LAO ĐỘNG": "S01",
        "NHÂN SỰ": "S01",
        "BÌNH ĐẲNG GIỚI": "S02",
        "LAO ĐỘNG NỮ": "S02",
        "ĐÀO TẠO": "S03",
        "GIỜ ĐÀO TẠO": "S03",
        "AN TOÀN LAO ĐỘNG": "S04",
        "SỨC KHỎE": "S04",
        "PHÚC LỢI": "S05",
        "CHẾ ĐỘ": "S05",
        "CỘNG ĐỒNG": "S06",
        "TRÁCH NHIỆM XÃ HỘI": "S06",
        "KHÁCH HÀNG": "S06",
        # Governance
        "CƠ CẤU QUẢN TRỊ VÀ HOẠT ĐỘNG HĐQT": "G01",
        "ESG_GOVERNANCE_TEXT": "G01",
        "HỘI ĐỒNG QUẢN TRỊ": "G01",
        "THÀNH VIÊN ĐỘC LẬP": "G01",
        "CHỦ TỊCH VÀ TỔNG GIÁM ĐỐC": "G02",
        "KIÊM NHIỆM": "G02",
        "NỮ GIỚI HĐQT": "G03",
        "ĐA DẠNG HĐQT": "G03",
        "HỌP HĐQT": "G04",
        "PHIÊN HỌP": "G04",
        "QUẢN TRỊ RỦI RO": "G05",
        "KIỂM SOÁT NỘI BỘ": "G05",
        "ĐẠO ĐỨC": "G06",
        "MINH BẠCH": "G06",
        "XUNG ĐỘT LỢI ÍCH": "G06",
        # Default narratives
        "CHIẾN LƯỢC VÀ ĐỊNH HƯỚNG PHÁT TRIỂN": "G05",
        "STRATEGY_TEXT": "G05",
        "PHÂN TÍCH KẾT QUẢ HOẠT ĐỘNG KINH DOANH": "G04",
        "MDA_MANAGEMENT_TEXT": "G04",
        "KẾ HOẠCH VÀ MỤC TIÊU TƯƠNG LAI": "G05",
        "BUSINESS_PLAN_TEXT": "G05",
        "NHẬN DIỆN VÀ QUẢN TRỊ RỦI RO DOANH NGHIỆP": "G05",
        "RISK_FACTORS_TEXT": "G05",
        "DỰ ÁN ĐẦU TƯ VÀ XÂY DỰNG CƠ BẢN": "E02",
        "CAPEX_PROJECTS_TEXT": "E02"
    }

    def classify_statement_type(self, text: str, is_target_flag: bool = False) -> str:
        text_lower = text.lower()
        if is_target_flag:
            return StatementType.TARGET.value

        for p in self.TARGET_PATTERNS:
            if re.search(p, text_lower):
                return StatementType.TARGET.value

        for p in self.PLANNED_PATTERNS:
            if re.search(p, text_lower):
                return StatementType.PLANNED.value

        for p in self.POLICY_PATTERNS:
            if re.search(p, text_lower):
                return StatementType.POLICY.value

        for p in self.ACTUAL_PATTERNS:
            if re.search(p, text_lower):
                return StatementType.ACTUAL.value

        # Historical comparison check
        if re.search(r'(?:so với năm \d{4}|tăng trưởng so với cùng kỳ|năm trước)', text_lower):
            return StatementType.HISTORICAL.value

        return StatementType.ACTUAL.value if len(text) > 40 else StatementType.UNKNOWN.value

    def classify_evidence_status(self, text: str) -> str:
        text_lower = text.lower()
        # Check negative/not-implemented patterns
        for p in self.NEGATIVE_PATTERNS:
            if re.search(p, text_lower):
                return EvidenceStatus.EXPLICITLY_NOT_IMPLEMENTED.value

        if len(text.strip()) < 15:
            return EvidenceStatus.UNKNOWN.value

        return EvidenceStatus.REPORTED.value

    def map_indicator(self, topic: str, section: str = "") -> str:
        topic_clean = topic.strip().upper()
        if topic_clean in self.INDICATOR_MAP:
            return self.INDICATOR_MAP[topic_clean]
        
        section_clean = section.strip().upper()
        if section_clean in self.INDICATOR_MAP:
            return self.INDICATOR_MAP[section_clean]

        for k, v in self.INDICATOR_MAP.items():
            if k in topic_clean:
                return v

        return "G06" # Fallback to Governance/Transparency
