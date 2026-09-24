# -*- coding: utf-8 -*-
"""Section detector identifying major accounting schedules without duplicating page text."""

import re
from typing import Dict, List, Optional
from ..pdf.extractor import ExtractedPage

class SectionDetector:
    """Scans page streams to tag and extract non-overlapping accounting sections."""

    SECTION_PATTERNS = {
        "balance_sheet": [
            r"BẢNG\s+CÂN\s+ĐỐI\s+KẾ\s+TOÁN",
            r"BÁO\s+CÁO\s+TÌNH\s+HÌNH\s+TÀI\s+CHÍNH",
            r"BANG\s+CAN\s+DOI\s+KE\s+TOAN"
        ],
        "income_statement": [
            r"BÁO\s+CÁO\s+KẾT\s+QUẢ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"KẾT\s+QUẢ\s+HOẠT\s+ĐỘNG\s+KINH\s+DOANH",
            r"BAO\s+CAO\s+KET\s+QUA\s+HOAT\s+DONG\s+KINH\s+DOANH"
        ],
        "cash_flow": [
            r"BÁO\s+CÁO\s+LƯU\s+CHUYỂN\s+TIỀN\s+TỆ",
            r"LƯU\s+CHUYỂN\s+TIỀN\s+TỆ",
            r"BAO\s+CAO\s+LUU\s+CHUYEN\s+TIEN\s+TE"
        ],
        "notes": [
            r"THUYẾT\s+MINH\s+BÁO\s+CÁO\s+TÀI\s+CHÍNH",
            r"BẢN\s+THUYẾT\s+MINH\s+BÁO\s+CÁO\s+TÀI\s+CHÍNH",
            r"THUYET\s+MINH\s+BAO\s+CAO\s+TAI\s+CHINH"
        ],
        "explanation": [
            r"GIẢI\s+TRÌNH\s+CHÊNH\s+LỆCH\s+KẾT\s+QUẢ",
            r"GIẢI\s+TRÌNH\s+BIẾN\s+ĐỘNG\s+LỢI\s+NHUẬN",
            r"GIẢI\s+TRÌNH\s+LỢI\s+NHUẬN\s+SAU\s+THUẾ",
            r"CONG\s+VAN\s+GIAI\s+TRINH"
        ]
    }

    def detect_sections(self, pages: List[ExtractedPage]) -> Dict[str, Optional[str]]:
        """
        Locates heading start pages and extracts text strictly within boundaries to prevent duplication.
        Returns: Dict with keys: balance_sheet, income_statement, cash_flow, notes, explanation.
        """
        if not pages:
            return {k: None for k in self.SECTION_PATTERNS}

        # Step 1: Detect start page for each section
        section_starts: Dict[str, int] = {}
        for p_idx, page in enumerate(pages):
            text_upper = page.text.upper()
            for sec_name, patterns in self.SECTION_PATTERNS.items():
                if sec_name not in section_starts:
                    for pat in patterns:
                        if re.search(pat, text_upper):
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

            # Cap notes section to reasonable span if unbounded
            if sec_name == "notes" and (end_idx - start_idx) > 35:
                end_idx = start_idx + 35

            section_pages = pages[start_idx:end_idx]
            text = "\n\n".join([p.text for p in section_pages if p.text.strip()])
            results[sec_name] = text if len(text.strip()) > 40 else None

        return results
