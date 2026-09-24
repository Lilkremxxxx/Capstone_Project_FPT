# -*- coding: utf-8 -*-
"""Text normalization module for Vietnamese financial filings."""

import re
import unicodedata
from typing import List

class TextNormalizer:
    """Normalizes Unicode encoding, cleans spacing, and filters broken layout noise."""

    NAV_HEADERS = [
        "báo cáo tài chính", "báo cáo tài chính hợp nhất", "báo cáo tài chính riêng",
        "mẫu số b 09", "mẫu số b09", "mẫu số b 05", "mẫu số b05", "mẫu số b 01",
        "bản thuyết minh báo cáo tài chính", "trang"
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
    def is_junk_line(cls, line: str) -> bool:
        """Identifies page numbers, stand-alone navigation titles, or digit-dominated matrix rows."""
        s = line.strip()
        if not s:
            return True
        sl = s.lower()

        # Navigation headers under 60 chars
        if any(h in sl for h in cls.NAV_HEADERS) and len(s) < 55:
            return True

        letters = sum(1 for c in s if c.isalpha())
        digits = sum(1 for c in s if c.isdigit())

        # Isolated page numbers
        if letters < 4:
            return True

        # Digit-wall filter: table rows with broken formatting where numbers overpower words
        if digits > (letters * 0.85):
            return True

        return False

    @classmethod
    def clean_text(cls, text: str, filter_digit_walls: bool = True) -> str:
        """Applies complete normalization pipeline across multi-line text."""
        if not text:
            return ""
        norm = cls.normalize_unicode(text)
        lines = norm.split("\n")
        
        cleaned_lines: List[str] = []
        for l in lines:
            if filter_digit_walls and cls.is_junk_line(l):
                continue
            cleaned_lines.append(re.sub(r"[ \t]+", " ", l.strip()))

        result = "\n".join([l for l in cleaned_lines if l])
        result = re.sub(r"\n{3,}", "\n\n", result)
        return result.strip()
