# -*- coding: utf-8 -*-
"""Section detector identifying major accounting schedules without duplicating page text."""

import re
import unicodedata
from typing import Dict, List, Optional
from ..pdf.extractor import ExtractedPage
from .text_normalizer import TextNormalizer

class SectionDetector:
    """Scans page streams to tag and extract non-overlapping accounting sections with OCR-resilient matching."""

    SECTION_PATTERNS = {
        "balance_sheet": [
            r"BẢNG\s+CÂN\s+ĐỐI\s+KẾ\s+TOÁN",
            r"BẢNG\s+CÂN\s+ĐÓI\s+KẾ\s+TOÁN",
            r"BÁO\s+CÁO\s+TÌNH\s+HÌNH\s+TÀI\s+CHÍNH",
            r"BANG\s+CAN\s+DOI\s+KE\s+TOAN",
            r"BAO\s+CAO\s+TINH\s+HINH\s+TAI\s+CHINH",
            r"MẪU\s+B\s*01",
            r"MAU\s+B\s*01",
            r"MẪU\s+SỐ\s+B\s*01"
        ],
        "income_statement": [
            r"BÁO\s+CÁO\s+KẾT\s+QUẢ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"BÁO\s+CÁO\s+KẾT\s+QUẢ\s+KINH\s+DOANH",
            r"BÁO\s+CÁO\s+KÉT\s+QUẢ\s+KINH\s+DOANH",
            r"KẾT\s+QUẢ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"KẾT\s+QUẢ\s+KINH\s+DOANH",
            r"BAO\s+CAO\s+KET\s+QUA\s+HOAT\s+DONG\s+KINH\s+DOANH",
            r"BAO\s+CAO\s+KET\s+QUA\s+KINH\s+DOANH",
            r"KET\s+QUA\s+HOAT\s+DONG\s+KINH\s+DOANH",
            r"KET\s+QUA\s+KINH\s+DOANH",
            r"MẪU\s+B\s*02",
            r"MAU\s+B\s*02",
            r"MẪU\s+SỐ\s+B\s*02"
        ],
        "cash_flow": [
            r"BÁO\s+CÁO\s+LƯU\s+CHUYỂN\s+TIỀN\s+TỆ",
            r"BÁO\s+CÁO\s+LƯU\s+CHUYEN\s+TIỀN\s+TỆ",
            r"LƯU\s+CHUYỂN\s+TIỀN\s+TỆ",
            r"BAO\s+CAO\s+LUU\s+CHUYEN\s+TIEN\s+TE",
            r"LUU\s+CHUYEN\s+TIEN\s+TE",
            r"MẪU\s+B\s*03",
            r"MAU\s+B\s*03",
            r"MẪU\s+SỐ\s+B\s*03"
        ],
        "notes": [
            r"THUYẾT\s+MINH\s+BÁO\s+CÁO\s+TÀI\s+CHÍNH",
            r"BẢN\s+THUYẾT\s+MINH\s+BÁO\s+CÁO\s+TÀI\s+CHÍNH",
            r"THUYET\s+MINH\s+BAO\s+CAO\s+TAI\s+CHINH",
            r"BAN\s+THUYET\s+MINH\s+BAO\s+CAO\s+TAI\s+CHINH",
            r"MẪU\s+B\s*09",
            r"MAU\s+B\s*09",
            r"MẪU\s+B\s*05",
            r"MẪU\s+SỐ\s+B\s*09"
        ],
        "explanation": [
            r"GIẢI\s+TRÌNH\s+CHÊNH\s+LỆCH\s+KẾT\s+QUẢ",
            r"GIẢI\s+TRÌNH\s+BIẾN\s+ĐỘNG\s+LỢI\s+NHUẬN",
            r"GIẢI\s+TRÌNH\s+LỢI\s+NHUẬN\s+SAU\s+THUẾ",
            r"CÔNG\s+VĂN\s+GIẢI\s+TRÌNH",
            r"CONG\s+VAN\s+GIAI\s+TRINH",
            r"GIAI\s+TRINH\s+BIEN\s+DONG",
            r"GIAI\s+TRINH\s+CHENH\s+LECH"
        ]
    }

    @staticmethod
    def _strip_accents(text: str) -> str:
        """Removes diacritics for fallback fuzzy title matching."""
        nfkd = unicodedata.normalize('NFKD', text)
        return "".join([c for c in nfkd if not unicodedata.combining(c)])

    def _is_table_of_contents_or_opinion(self, text_upper: str, p_idx: int) -> bool:
        """Determines if the current page is a table of contents or auditor's opinion letter."""
        if p_idx > 3:
            return False
        if "MỤC LỤC" in text_upper or "MUC LUC" in text_upper:
            return True
        if "Ý KIẾN CỦA KIỂM TOÁN VIÊN" in text_upper or "Y KIEN CUA KIEM TOAN VIEN" in text_upper:
            return True
        if "KÍNH GỬI: CÁC CỔ ĐÔNG" in text_upper and "BÁO CÁO CỦA CÔNG TY KIỂM TOÁN" in text_upper:
            return True
        return False

    def detect_sections(self, pages: List[ExtractedPage]) -> Dict[str, Optional[str]]:
        """
        Locates heading start pages and extracts text strictly within boundaries to prevent duplication.
        Uses normalized, OCR-repaired text to match headings robustly.
        """
        if not pages:
            return {k: None for k in self.SECTION_PATTERNS}

        # Step 1: Detect start page for each section
        section_starts: Dict[str, int] = {}
        
        for p_idx, page in enumerate(pages):
            # Preprocess and repair page text
            repaired_text = TextNormalizer.repair_ocr_artifacts(page.text)
            text_upper = repaired_text.upper()
            text_no_accents = self._strip_accents(text_upper)

            # Skip table of contents or auditor letters in early pages
            if self._is_table_of_contents_or_opinion(text_upper, p_idx):
                continue

            for sec_name, patterns in self.SECTION_PATTERNS.items():
                if sec_name not in section_starts:
                    for pat in patterns:
                        # Match both accented and unaccented representations
                        if re.search(pat, text_upper) or re.search(self._strip_accents(pat), text_no_accents):
                            section_starts[sec_name] = p_idx
                            break

        # Step 2: Sort detected sections by start page order
        sorted_sections = sorted(section_starts.items(), key=lambda x: x[1])

        # Step 3: Determine non-overlapping page spans
        results: Dict[str, Optional[str]] = {k: None for k in self.SECTION_PATTERNS}

        for i, (sec_name, start_idx) in enumerate(sorted_sections):
            # End index is start of next section or end of document
            if i + 1 < len(sorted_sections):
                end_idx = sorted_sections[i + 1][1]
            else:
                end_idx = len(pages)

            section_pages = pages[start_idx:end_idx]
            text = "\n\n".join([p.text for p in section_pages if p.text.strip()])
            results[sec_name] = text if len(text.strip()) > 40 else None

        return results
