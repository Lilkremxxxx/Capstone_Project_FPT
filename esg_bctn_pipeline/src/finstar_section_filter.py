"""
FinSTAR Dynamic Semantic Section Filter.
Uses TF-IDF and Anchor Lexicon Scoring to identify the 2-3 most focal pages
for each of the 8 canonical narrative sections across corporate annual reports.
Zero hard-coding: works purely via semantic analysis of document text.
"""

import re
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import pymupdf

SECTION_KEYWORDS = {
    "strategy_text": [
        "chiến lược phát triển", "tầm nhìn", "sứ mệnh", "định hướng chiến lược",
        "mục tiêu dài hạn", "tái cấu trúc", "chiến lược 5 năm", "định hướng 20",
        "mở rộng chuỗi", "chuyển dịch mô hình", "trụ cột chiến lược", "chiến lược kinh doanh"
    ],
    "esg_environment_text": [
        "môi trường", "phát thải", "khí nhà kính", "scope 1", "scope 2", "net zero",
        "iso 14001", "tiết kiệm năng lượng", "điện mặt trời", "năng lượng tái tạo",
        "nước thải", "chất thải", "gri", "giảm phát thải", "kinh tế tuần hoàn", "bảo vệ môi trường"
    ],
    "esg_social_text": [
        "nguồn nhân lực", "cán bộ nhân viên", "lao động nữ", "nhân sự", "bình đẳng giới",
        "đào tạo", "giờ đào tạo", "chỉ tiêu đào tạo", "thu nhập bình quân", "tiền lương",
        "an toàn lao động", "chế độ phúc lợi", "tỷ lệ nhân viên", "cơ cấu nhân lực", "hoạt động xã hội"
    ],
    "esg_governance_text": [
        "quản trị công ty", "hội đồng quản trị", "thành viên hđqt", "thành viên độc lập",
        "chủ tịch hđqt", "tổng giám đốc", "ban kiểm soát", "kiểm toán độc lập",
        "phiên họp hđqt", "tỷ lệ tham dự", "thù lao hđqt", "bổ nhiệm", "miễn nhiệm", "cơ cấu hđqt"
    ],
    "mda_management_text": [
        "báo cáo của ban giám đốc", "báo cáo ban tổng giám đốc", "đánh giá của ban giám đốc",
        "kết quả hoạt động kinh doanh", "phân tích hoạt động kinh doanh", "doanh thu thuần",
        "lợi nhuận sau thuế", "biến động doanh thu", "biên lợi nhuận", "tình hình tài chính"
    ],
    "business_plan_text": [
        "kế hoạch kinh doanh", "kế hoạch năm", "mục tiêu năm", "chỉ tiêu kế hoạch",
        "kế hoạch doanh thu", "kế hoạch lợi nhuận", "dự kiến cổ tức", "định hướng kế hoạch",
        "nhiệm vụ trọng tâm", "kế hoạch 20"
    ],
    "risk_factors_text": [
        "quản trị rủi ro", "nhận diện rủi ro", "rủi ro thị trường", "rủi ro lãi suất",
        "rủi ro tỷ giá", "rủi ro pháp lý", "rủi ro tín dụng", "an ninh mạng",
        "kiểm soát nội bộ", "biện pháp giảm thiểu rủi ro", "rủi ro hoạt động"
    ],
    "capex_projects_text": [
        "dự án đầu tư", "dự án trọng điểm", "tiến độ xây dựng", "tổng mức đầu tư",
        "xây dựng cơ bản", "nhà máy mới", "khu công nghiệp", "mua sắm tscđ",
        "giải ngân đầu tư", "dự án bất động sản", "khởi công", "bàn giao dự án"
    ]
}

class SectionFilter:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir

    def extract_document_pages(self, ticker: str, year: int) -> List[Tuple[int, str]]:
        """Extract text page by page with OCR fallback if native text is sparse."""
        report_dir = self.data_dir / ticker / str(year)
        pdf_path = report_dir / "raw.pdf"
        pages: List[Tuple[int, str]] = []

        if not pdf_path.exists():
            return pages

        try:
            doc = pymupdf.open(pdf_path)
            for pidx in range(len(doc)):
                pnum = pidx + 1
                txt = doc[pidx].get_text()

                # If text is too sparse, check OCR cache
                if len(txt.strip()) < 50:
                    ocr_p = report_dir / "qwen_pages" / f"page_{pnum:03d}.md"
                    if ocr_p.exists():
                        try:
                            txt = ocr_p.read_text(encoding="utf-8")
                        except Exception:
                            pass

                pages.append((pnum, txt))
            doc.close()
        except Exception:
            pass

        return pages

    def score_pages_for_sections(self, pages: List[Tuple[int, str]]) -> Dict[str, List[int]]:
        """
        Calculates TF-IDF anchor relevance score for each page across the 8 sections.
        Returns the top 2-3 most focal page numbers for each section.
        """
        N = len(pages)
        if N == 0:
            return {sec: [] for sec in SECTION_KEYWORDS}

        # Compute document frequency for terms
        df = Counter()
        cleaned_pages = []
        for pnum, txt in pages:
            txt_lower = txt.lower()
            cleaned_pages.append((pnum, txt_lower, len(txt_lower.split())))
            for sec, kw_list in SECTION_KEYWORDS.items():
                for kw in kw_list:
                    if kw in txt_lower:
                        df[kw] += 1

        top_pages: Dict[str, List[int]] = {}

        for sec, kw_list in SECTION_KEYWORDS.items():
            scored_pages: List[Tuple[int, float]] = []

            for pnum, txt_lower, word_count in cleaned_pages:
                if word_count < 20:
                    continue

                score = 0.0
                for kw in kw_list:
                    # Count occurrences
                    count = txt_lower.count(kw)
                    if count > 0:
                        # TF: count / log(word_count + 10)
                        tf = count / (1.0 + math.log(max(1, word_count)))
                        # IDF: log((N + 1) / (df + 1)) + 1
                        idf = math.log((N + 1.0) / (df[kw] + 1.0)) + 1.0
                        score += tf * idf

                        # Bonus for section title appearance (first 200 chars)
                        if kw in txt_lower[:200]:
                            score += 2.0 * idf

                if score > 0.0:
                    scored_pages.append((pnum, score))

            # Sort descending by score
            scored_pages.sort(key=lambda x: x[1], reverse=True)
            # Pick top 2-3 pages
            best_pages = [p for p, s in scored_pages[:3]]
            top_pages[sec] = best_pages

        return top_pages
