"""
Text normalization module for Vietnamese annual reports.
Ensures Unicode NFC, cleans control characters, repairs broken hyphenated lines,
and preserves all financial numbers, currencies, and Markdown structures.
"""

import unicodedata
import re
from typing import Tuple


# Regex for invisible/unwanted control characters, preserving \n and \t
CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\ufeff]")

# Regex to detect common mojibake patterns in Vietnamese text
MOJIBAKE_PATTERNS = [
    re.compile(r"\u00c3[\u00a1-\u00bf]"),
    re.compile(r"\u00c4[\u0100-\u017f]"),
    re.compile(r"\u00e1\u00ba[\u00a1-\u00bf]"),
    re.compile(r"\u00e1\u00bb[\u00a1-\u00bf]"),
    re.compile(r"\u00e2[\u0150-\u0153\u2018-\u2022]"),
    re.compile(r"\ufffd"),  # Replacement character
]

# Regex for hyphenated line breaks in Vietnamese: e.g. "kinh-\ndoanh" -> "kinh doanh"
HYPHEN_BREAK_RE = re.compile(r"(\b\w+)-[ \t]*\r?\n[ \t]*(\w+\b)", re.UNICODE)


def _repair_hyphen_match(match: re.Match) -> str:
    w1, w2 = match.group(1), match.group(2)
    vn_diacritics = "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
    if any(c in vn_diacritics for c in (w1 + w2).lower()):
        return f"{w1} {w2}"
    return f"{w1}{w2}"


def normalize_text(text: str) -> str:
    """
    Primary normalization function.
    1. Canonical Unicode NFC decomposition/composition.
    2. Normalize line endings (\\r\\n -> \\n).
    3. Remove invalid control characters and zero-width spaces.
    4. Repair hyphenated line wraps.
    5. Clean trailing whitespace per line without destroying markdown table bars.
    """
    if not text:
        return ""

    # 1. Unicode NFC
    text = unicodedata.normalize("NFC", text)

    # 2. Line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 3. Control characters
    text = CONTROL_CHAR_RE.sub("", text)

    # 4. Repair broken hyphenated line wraps
    text = HYPHEN_BREAK_RE.sub(_repair_hyphen_match, text)

    # 5. Clean excessive horizontal spaces (preserve single newline and indentation)
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        # Strip trailing whitespace on each line
        stripped_line = line.rstrip()
        # Compress multiple spaces inside prose, but preserve markdown table structures
        if "|" not in stripped_line:
            stripped_line = re.sub(r"[ \t]{2,}", " ", stripped_line)
        cleaned_lines.append(stripped_line)

    # Clean excessive blank lines (more than 2 consecutive newlines -> 2)
    result = "\n".join(cleaned_lines)
    result = re.sub(r"\n{3,}", "\n\n", result).strip()

    return result


def detect_mojibake(text: str) -> Tuple[bool, float]:
    """
    Detects presence of mojibake / corrupted encoding sequences.
    Returns (is_mojibake_present, mojibake_ratio).
    """
    if not text:
        return False, 0.0

    total_chars = len(text)
    if total_chars == 0:
        return False, 0.0

    mojibake_chars = 0
    for pat in MOJIBAKE_PATTERNS:
        matches = pat.findall(text)
        for m in matches:
            mojibake_chars += len(m)

    ratio = mojibake_chars / total_chars
    return ratio > 0.005, ratio


def extract_numbers(text: str) -> list:
    """
    Extracts numerical expressions including:
    - Percentages: 12.5%, -5.2%
    - Formatted numbers: 1,234,567 or 1.234.567 or 1,234.56
    - Parenthesized negative numbers: (1,234) or (1.234)
    - Year strings: 2020, 2021, 2022, 2023, 2024, 2025, 2026
    """
    # Regex to capture currency/numeric expressions
    pattern = re.compile(r"\(?-?\d+(?:[.,]\d+)*%?\)?")
    candidates = pattern.findall(text)
    
    # Filter out standalone non-number puncts
    clean_nums = []
    for c in candidates:
        stripped = c.strip("()")
        if any(char.isdigit() for char in stripped):
            clean_nums.append(c)
    return clean_nums
