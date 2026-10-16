"""
Vector Text Quality Gate and Hybrid Router for Vietnam Annual Reports (BCTN).
Performs strict native vector text evaluation to determine whether native PDF text
can be used as the final page transcription or must hard-fallback to Qwen2.5-VL-7B.

Strict Quality Standards:
- printable_ratio >= 0.995
- replacement_char_ratio <= 0.001
- control_char_ratio <= 0.001
- valid_word_ratio >= 0.97
- broken_line_ratio <= 0.05
- suspicious_mojibake == false
- reading_order_risk == LOW
- numeric_integrity >= 0.98 (for TABLE / financial pages)
"""

import re
import unicodedata
from enum import Enum
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from pydantic import BaseModel, Field
import pymupdf

from src.lexicon import LexiconValidator
from src.text_normalizer import normalize_text, MOJIBAKE_PATTERNS
from src.config import get_base_dir


class PageType(str, Enum):
    COVER = "COVER"
    TEXT = "TEXT"
    TABLE = "TABLE"
    INFOGRAPHIC = "INFOGRAPHIC"
    IMAGE_SCAN = "IMAGE_SCAN"
    MIXED = "MIXED"


class VectorQualityStatus(str, Enum):
    VECTOR_GOOD = "VECTOR_GOOD"
    VECTOR_SUSPECT = "VECTOR_SUSPECT"
    VECTOR_BAD = "VECTOR_BAD"


class ExtractionMethod(str, Enum):
    VECTOR = "VECTOR"
    QWEN_NORMAL = "QWEN_NORMAL"
    QWEN_HIGH_RES = "QWEN_HIGH_RES"
    QWEN_TILE = "QWEN_TILE"
    QWEN_TARGETED = "QWEN_TARGETED"


class VectorPageDecision(BaseModel):
    page_number: int
    page_type: str
    vector_status: str
    extraction_method: str
    vector_quality_score: float
    valid_word_ratio: float
    numeric_integrity: float
    reading_order_risk: str
    flags: List[str] = Field(default_factory=list)
    clean_text: str = ""
    reconstructed_text: str = ""


# TCVN3 / VNI-Windows / Legacy font mojibake indicators
LEGACY_FONT_MOJIBAKE = [
    re.compile(r"b[¸\xb8]o\s*c[¸\xb8]o", re.IGNORECASE),
    re.compile(r"th[êng\xeang]+\s*ni[ªn\xean]+", re.IGNORECASE),
    re.compile(r"c[«\xab]ng\s*ty", re.IGNORECASE),
    re.compile(r"c[æ\xe6]\s*ph[Çn\xe7n]+", re.IGNORECASE),
    re.compile(r"[a-z]\s*[¸µ¶·º»¼½¾¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ]{2,}", re.IGNORECASE),
]

# Numeric regex: integers, decimals with dot/comma, negative in parens e.g. (12.345), percentages
NUMERIC_PATTERN = re.compile(r"(?:\(?\b\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?%?\)?|\b\d+%)")


class VectorQualityGate:
    def __init__(self, lexicon_validator: Optional[LexiconValidator] = None):
        if lexicon_validator is None:
            lex_path = get_base_dir() / "config" / "domain_lexicon.txt"
            lexicon_validator = LexiconValidator.from_file(lex_path)
        self.lexicon = lexicon_validator

    def evaluate_page(self, doc: pymupdf.Document, page_num: int) -> VectorPageDecision:
        """
        Extracts native vector text, performs coordinate-aware layout analysis,
        applies strict quality gate tests, and decides whether page can be VECTOR_GOOD.
        """
        page_idx = page_num - 1
        if page_idx < 0 or page_idx >= len(doc):
            return VectorPageDecision(
                page_number=page_num,
                page_type=PageType.IMAGE_SCAN.value,
                vector_status=VectorQualityStatus.VECTOR_BAD.value,
                extraction_method=ExtractionMethod.QWEN_NORMAL.value,
                vector_quality_score=0.0,
                valid_word_ratio=0.0,
                numeric_integrity=0.0,
                reading_order_risk="HIGH",
                flags=["PAGE_INDEX_OUT_OF_BOUNDS"]
            )

        page = doc[page_idx]
        flags: List[str] = []

        # 1. Inspect visual elements (images, vector drawings, text blocks)
        images = page.get_images()
        drawings = page.get_drawings()
        blocks = page.get_text("blocks")  # (x0, y0, x1, y1, text, block_no, block_type)
        text_blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]
        
        raw_text = "".join(b[4] for b in text_blocks)
        norm_text = normalize_text(raw_text)

        # 2. Classify Page Type
        page_type = self._classify_page_type(
            page_num=page_num,
            norm_text=norm_text,
            text_blocks_count=len(text_blocks),
            images_count=len(images),
            drawings_count=len(drawings)
        )

        # Immediate hard rejection for pure scanned page
        if page_type == PageType.IMAGE_SCAN:
            flags.append("NO_VECTOR_TEXT_SCAN_ONLY")
            return VectorPageDecision(
                page_number=page_num,
                page_type=page_type.value,
                vector_status=VectorQualityStatus.VECTOR_BAD.value,
                extraction_method=ExtractionMethod.QWEN_NORMAL.value,
                vector_quality_score=0.0,
                valid_word_ratio=0.0,
                numeric_integrity=0.0,
                reading_order_risk="HIGH",
                flags=flags
            )

        # 3. Check Mojibake & Corrupted Encoding
        has_mojibake = False
        for ptn in MOJIBAKE_PATTERNS:
            if ptn.search(norm_text):
                has_mojibake = True
                flags.append("UNICODE_CORRUPTED_MOJIBAKE")
                break

        for ptn in LEGACY_FONT_MOJIBAKE:
            if ptn.search(norm_text):
                has_mojibake = True
                flags.append("LEGACY_FONT_MOJIBAKE")
                break

        # 4. Printable, Replacement & Control Char Ratios
        total_chars = len(norm_text)
        if total_chars == 0:
            flags.append("EMPTY_TEXT")
            return VectorPageDecision(
                page_number=page_num,
                page_type=page_type.value,
                vector_status=VectorQualityStatus.VECTOR_BAD.value,
                extraction_method=ExtractionMethod.QWEN_NORMAL.value,
                vector_quality_score=0.0,
                valid_word_ratio=0.0,
                numeric_integrity=0.0,
                reading_order_risk="HIGH",
                flags=flags
            )

        printable_chars = sum(1 for c in norm_text if c.isprintable() or c in "\n\t")
        printable_ratio = printable_chars / total_chars
        if printable_ratio < 0.995:
            flags.append(f"LOW_PRINTABLE_RATIO_{printable_ratio:.4f}")

        replacement_chars = norm_text.count("\ufffd")
        replacement_char_ratio = replacement_chars / total_chars
        if replacement_char_ratio > 0.001:
            flags.append(f"HIGH_REPLACEMENT_CHAR_RATIO_{replacement_char_ratio:.4f}")

        control_chars = sum(1 for c in norm_text if unicodedata.category(c) in ["Cc", "Cf"] and c not in "\n\t")
        control_char_ratio = control_chars / total_chars
        if control_char_ratio > 0.001:
            flags.append(f"HIGH_CONTROL_CHAR_RATIO_{control_char_ratio:.4f}")

        # 5. Vietnamese Lexicon Validity
        valid_word_ratio, long_token_ratio, _ = self.lexicon.evaluate_text_tokens(norm_text)
        if valid_word_ratio < 0.97 and page_type != PageType.COVER:
            flags.append(f"LOW_VALID_WORD_RATIO_{valid_word_ratio:.3f}")

        # 6. Broken Line / Broken Syllables Ratio
        lines = [ln.strip() for ln in norm_text.splitlines() if ln.strip()]
        total_lines = len(lines)
        broken_lines = 0
        for ln in lines:
            if ln.endswith("-") or re.search(r"\b[a-zA-Zà-ỹÀ-Ỹ]\b$", ln):
                broken_lines += 1
        broken_line_ratio = (broken_lines / total_lines) if total_lines > 0 else 0.0
        if broken_line_ratio > 0.05 and page_type != PageType.COVER:
            flags.append(f"HIGH_BROKEN_LINE_RATIO_{broken_line_ratio:.3f}")

        # 7. Coordinate-Aware Reading Order & Column Layout
        reading_order_risk, reconstructed_text = self._reconstruct_reading_order(
            page_rect=page.rect,
            text_blocks=text_blocks
        )
        if reading_order_risk != "LOW":
            flags.append(f"READING_ORDER_RISK_{reading_order_risk}")

        # 8. Numeric Integrity (Critical for financial tables)
        numeric_integrity = self._evaluate_numeric_integrity(norm_text, page_type)
        if page_type == PageType.TABLE and numeric_integrity < 0.98:
            flags.append(f"TABLE_NUMERIC_INTEGRITY_FAIL_{numeric_integrity:.3f}")

        # 9. Infographic Incomplete Check
        if page_type == PageType.INFOGRAPHIC:
            # If infographic has very few text characters despite complex visuals, force Qwen
            if total_chars < 150:
                flags.append("INFOGRAPHIC_INCOMPLETE_VECTOR")

        # 10. Final Vector Quality Score and Decision
        # Weights: valid_word_ratio (0.35) + printable_ratio (0.25) + numeric_integrity (0.25) + reading_order (0.15)
        ro_score = 1.0 if reading_order_risk == "LOW" else (0.5 if reading_order_risk == "MEDIUM" else 0.0)
        vector_quality_score = (
            0.35 * valid_word_ratio +
            0.25 * printable_ratio +
            0.25 * numeric_integrity +
            0.15 * ro_score
        )

        is_good = (
            len(flags) == 0 and
            not has_mojibake and
            reading_order_risk == "LOW" and
            printable_ratio >= 0.995 and
            (valid_word_ratio >= 0.97 or page_type == PageType.COVER) and
            (numeric_integrity >= 0.98 or page_type != PageType.TABLE)
        )

        if is_good:
            vector_status = VectorQualityStatus.VECTOR_GOOD.value
            extraction_method = ExtractionMethod.VECTOR.value
        elif any("MOJIBAKE" in f or "SCAN_ONLY" in f or "CORRUPTED" in f for f in flags):
            vector_status = VectorQualityStatus.VECTOR_BAD.value
            extraction_method = ExtractionMethod.QWEN_NORMAL.value
        else:
            vector_status = VectorQualityStatus.VECTOR_SUSPECT.value
            extraction_method = ExtractionMethod.QWEN_NORMAL.value

        final_clean_text = reconstructed_text if is_good else ""

        return VectorPageDecision(
            page_number=page_num,
            page_type=page_type.value,
            vector_status=vector_status,
            extraction_method=extraction_method,
            vector_quality_score=round(vector_quality_score, 4),
            valid_word_ratio=round(valid_word_ratio, 4),
            numeric_integrity=round(numeric_integrity, 4),
            reading_order_risk=reading_order_risk,
            flags=flags,
            clean_text=final_clean_text,
            reconstructed_text=reconstructed_text
        )

    def _classify_page_type(
        self,
        page_num: int,
        norm_text: str,
        text_blocks_count: int,
        images_count: int,
        drawings_count: int
    ) -> PageType:
        """Classifies page type based on textual density, graphics, and layout structure."""
        chars_count = len(norm_text.strip())

        if chars_count < 20 and images_count >= 1:
            return PageType.IMAGE_SCAN

        if page_num <= 2 and chars_count < 300:
            return PageType.COVER

        # Detect table: count markdown pipes or numeric token density
        numbers = NUMERIC_PATTERN.findall(norm_text)
        has_table_pipe = "|" in norm_text and norm_text.count("|") > 6
        if has_table_pipe or (len(numbers) >= 15 and chars_count > 100):
            return PageType.TABLE

        # Detect infographic
        if drawings_count >= 12 and images_count >= 2 and chars_count < 800:
            return PageType.INFOGRAPHIC

        if drawings_count >= 8 or images_count >= 2:
            return PageType.MIXED

        return PageType.TEXT

    def _reconstruct_reading_order(
        self,
        page_rect: pymupdf.Rect,
        text_blocks: List[Tuple]
    ) -> Tuple[str, str]:
        """
        Analyzes block coordinates to detect multi-column layout and sorts blocks
        into proper top-down, column-by-column reading order.
        Returns (reading_order_risk, reconstructed_text).
        """
        if not text_blocks:
            return "LOW", ""

        page_width = page_rect.width
        mid_x = page_width / 2.0

        # Check multi-column layout
        left_blocks = []
        right_blocks = []
        span_blocks = []

        for b in text_blocks:
            x0, y0, x1, y1, text, _, _ = b
            block_width = x1 - x0
            if block_width > 0.65 * page_width:
                span_blocks.append(b)
            elif x1 <= mid_x + 20:
                left_blocks.append(b)
            elif x0 >= mid_x - 20:
                right_blocks.append(b)
            else:
                span_blocks.append(b)

        is_multi_column = len(left_blocks) >= 2 and len(right_blocks) >= 2

        if not is_multi_column:
            # Single-column: sort by top y coordinate
            sorted_blocks = sorted(text_blocks, key=lambda b: (round(b[1] / 10) * 10, b[0]))
            reconstructed = "\n\n".join(b[4].strip() for b in sorted_blocks if b[4].strip())
            return "LOW", reconstructed

        # Multi-column reading order reconstruction:
        # Check if left and right columns overlap vertically (parallel columns)
        left_y_min = min(b[1] for b in left_blocks)
        left_y_max = max(b[3] for b in left_blocks)
        right_y_min = min(b[1] for b in right_blocks)
        right_y_max = max(b[3] for b in right_blocks)

        vertical_overlap = max(0, min(left_y_max, right_y_max) - max(left_y_min, right_y_min))
        if vertical_overlap > 100:
            # Parallel vertical columns: order is Left column top-to-bottom, then Right column
            # Header spanning blocks come first if above columns
            top_headers = [b for b in span_blocks if b[3] <= min(left_y_min, right_y_min) + 15]
            bottom_footers = [b for b in span_blocks if b[1] >= max(left_y_max, right_y_max) - 15]
            middle_span = [b for b in span_blocks if b not in top_headers and b not in bottom_footers]

            if len(middle_span) > 2:
                # Ambiguous layout with many horizontal blocks cutting through parallel columns
                return "HIGH", ""

            sorted_left = sorted(left_blocks, key=lambda b: b[1])
            sorted_right = sorted(right_blocks, key=lambda b: b[1])
            ordered = sorted(top_headers, key=lambda b: b[1]) + sorted_left + sorted_right + sorted(bottom_footers, key=lambda b: b[1])
            reconstructed = "\n\n".join(b[4].strip() for b in ordered if b[4].strip())
            return "LOW", reconstructed

        # Sequential flow
        sorted_blocks = sorted(text_blocks, key=lambda b: (round(b[1] / 10) * 10, b[0]))
        reconstructed = "\n\n".join(b[4].strip() for b in sorted_blocks if b[4].strip())
        return "LOW", reconstructed

    def _evaluate_numeric_integrity(self, text: str, page_type: PageType) -> float:
        """
        Evaluates presence and well-formedness of numbers in tables or text.
        Returns a score in [0.0, 1.0].
        """
        numbers = NUMERIC_PATTERN.findall(text)
        if not numbers:
            return 1.0 if page_type != PageType.TABLE else 0.5

        # Check for malformed numbers e.g. "12, 345" or orphaned decimals
        malformed = re.findall(r"\b\d+[,.]\s+\d+\b", text)
        malformed_ratio = len(malformed) / max(1, len(numbers))
        
        # Check accounting parens balance
        open_parens = text.count("(")
        close_parens = text.count(")")
        parens_penalty = 0.05 if abs(open_parens - close_parens) > 4 else 0.0

        integrity = max(0.0, 1.0 - malformed_ratio - parens_penalty)
        return min(1.0, integrity)
