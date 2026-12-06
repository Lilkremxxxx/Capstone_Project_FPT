# -*- coding: utf-8 -*-
"""Text normalization and OCR error correction module for Vietnamese financial filings."""

import re
import unicodedata
from typing import List

class TextNormalizer:
    """Normalizes Unicode encoding, cleans spacing, repairs OCR anomalies, and filters broken layout noise."""

    NAV_HEADERS = [
        "báo cáo tài chính", "báo cáo tài chính hợp nhất", "báo cáo tài chính riêng",
        "mẫu số b 09", "mẫu số b09", "mẫu số b 05", "mẫu số b05", "mẫu số b 01",
        "bản thuyết minh báo cáo tài chính", "trang"
    ]

    # Vietnamese OCR character and ligature error repair mapping
    OCR_REPLACEMENTS = [
        (re.compile(r"\bKINII\b", re.IGNORECASE), "KINH"),
        (re.compile(r"\bDOANII\b", re.IGNORECASE), "DOANH"),
        (re.compile(r"\bIỢP\b"), "HỢP"),
        (re.compile(r"\bNIIÁT\b"), "NHẤT"),
        (re.compile(r"\bNIIÂT\b"), "NHẤT"),
        (re.compile(r"\bTHÀNII\b", re.IGNORECASE), "THÀNH"),
        (re.compile(r"\bCIÍNHI\b", re.IGNORECASE), "CHÍNH"),
        (re.compile(r"\bCIUYỂN\b", re.IGNORECASE), "CHUYỂN"),
        (re.compile(r"\bCIUYEN\b", re.IGNORECASE), "CHUYEN"),
        (re.compile(r"\bTHUẨN\b", re.IGNORECASE), "THUẦN"),
        (re.compile(r"\bIOẠT\b", re.IGNORECASE), "HOẠT"),
        (re.compile(r"\bDỘNG\b"), "ĐỘNG"),
        (re.compile(r"\bDẦUTƯ\b", re.IGNORECASE), "ĐẦU TƯ"),
        (re.compile(r"\bKÉT\b"), "KẾT"),
        (re.compile(r"\bĐÓI\b"), "ĐỐI"),
        (re.compile(r"\bCẴN\b"), "CÂN"),
        (re.compile(r"\bcẢC\b"), "CÁC"),
        (re.compile(r"\bkíẺm\s+tojn\b", re.IGNORECASE), "kiểm toán"),
        (re.compile(r"\bđa\s+kíẺm\s+tojn\b", re.IGNORECASE), "đã kiểm toán"),
        (re.compile(r"\bgi20\s+dich\b", re.IGNORECASE), "giao dịch"),
        (re.compile(r"\bng0a1\s+te\b", re.IGNORECASE), "ngoại tệ"),
        (re.compile(r"\btneu\s+ding\b", re.IGNORECASE), "triệu đồng"),
        (re.compile(r"\btrieu\s+dong\b", re.IGNORECASE), "triệu đồng"),
        (re.compile(r"\btrieu\s+Dong\b", re.IGNORECASE), "triệu đồng"),
        (re.compile(r"\bty\s+dong\b", re.IGNORECASE), "tỷ đồng"),
        (re.compile(r"\bTCTD\b"), "TCTD"),
    ]

    @staticmethod
    def normalize_unicode(text: str) -> str:
        """Converts text into standard Unicode NFC form and replaces common ligature anomalies."""
        if not text:
            return ""
        # Resolve /uniXXXX or decomposed sequences
        text = unicodedata.normalize("NFC", text)
        text = text.replace("\x00", "")
        text = re.sub(r"/uni([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), text)
        return text

    @classmethod
    def repair_ocr_artifacts(cls, text: str) -> str:
        """Fixes common OCR character splits, broken ligatures, and misread financial terms."""
        if not text:
            return ""
        for pattern, replacement in cls.OCR_REPLACEMENTS:
            text = pattern.sub(replacement, text)
        return text

    @classmethod
    def is_junk_line(cls, line: str) -> bool:
        """Identifies page numbers, stand-alone navigation titles, or corrupted OCR lines."""
        s = line.strip()
        if not s:
            return True
        sl = s.lower()

        # Navigation headers under 55 chars
        if any(h in sl for h in cls.NAV_HEADERS) and len(s) < 55:
            return True

        letters = sum(1 for c in s if c.isalpha())
        digits = sum(1 for c in s if c.isdigit())

        # Isolated page numbers or lines with very few letters
        if letters < 4:
            return True

        # Digit-wall filter: table rows with broken formatting where numbers overpower words
        if digits > (letters * 0.85):
            return True

        # Heavy OCR noise lines (e.g. '888g82ẵẵ98... / /')
        symbols = sum(1 for c in s if not c.isalnum() and not c.isspace())
        if symbols > (letters + digits) and len(s) > 10:
            return True

        return False

    @classmethod
    def clean_text(cls, text: str, filter_digit_walls: bool = False) -> str:
        """Applies complete normalization and OCR repair pipeline across multi-line text."""
        if not text:
            return ""
        norm = cls.normalize_unicode(text)
        repaired = cls.repair_ocr_artifacts(norm)
        lines = repaired.split("\n")
        
        cleaned_lines: List[str] = []
        for l in lines:
            if filter_digit_walls and cls.is_junk_line(l):
                continue
            cleaned_lines.append(re.sub(r"[ \t]+", " ", l.strip()))

        result = "\n".join([l for l in cleaned_lines if l])
        result = re.sub(r"\n{3,}", "\n\n", result)
        return result.strip()
