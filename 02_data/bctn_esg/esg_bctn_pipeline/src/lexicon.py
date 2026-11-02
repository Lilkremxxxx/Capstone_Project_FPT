"""
Lexicon and token validation module for Vietnamese Annual Reports.
Evaluates Vietnamese syllable validity, domain terminology presence,
and flags anomalous or glued tokens.
"""

import re
from typing import Set, List, Tuple
from pathlib import Path

# Vietnamese vowels with diacritics
VIETNAMESE_VOWELS = set(
    "aàáảãạăằắẳẵặâầấẩẫậeèéẻẽẹêềếểễệiìíỉĩịoòóỏõọôồốổỗộơờớởỡợuùúủũụưừứửữựyỳýỷỹỵ"
    "AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬEÈÉẺẼẸÊỀẾỂỄỆIÌÍỈĨỊOÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢUÙÚỦŨỤƯỪỨỬỮỰYỲÝỶỸỴ"
)

# Vietnamese initial consonants
VALID_INITIALS = {
    "", "b", "c", "ch", "d", "đ", "g", "gh", "gi", "h", "k", "kh",
    "l", "m", "n", "ng", "ngh", "nh", "p", "ph", "qu", "r", "s", "t", "th", "tr", "v", "x"
}

# Standard punctuation for token splitting
WORD_SPLIT_RE = re.compile(r"[\s\.,;:!?\(\)\[\]\{\}\"\'/\\=\+\*<>«»“”‘’|\-]+")


class LexiconValidator:
    def __init__(self, domain_words: List[str] = None):
        self.domain_words: Set[str] = set()
        if domain_words:
            for w in domain_words:
                self.domain_words.add(w.lower().strip())

    @classmethod
    def from_file(cls, lexicon_path: Path):
        words = []
        if lexicon_path.exists():
            with open(lexicon_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        words.append(line)
        return cls(words)

    def is_valid_token(self, token: str) -> bool:
        """
        Determines whether a token is a valid word:
        - Numbers, currency, percentages are valid.
        - Known financial/corporate domain terms or abbreviations (e.g. ROE, EPS, VND, AGM, TP.HCM) are valid.
        - Vietnamese syllables with proper accents are valid.
        - Standard English financial/corporate loanwords (e.g. governance, report, audit) are valid.
        """
        if not token:
            return False

        # Numeric / financial tokens
        if any(c.isdigit() for c in token):
            return True

        lower = token.lower()
        if lower in self.domain_words:
            return True

        # Pure English/alphanumeric abbreviations (2-6 letters uppercase e.g. CEO, CFO, BOD, HĐQT)
        if token.isupper() and 2 <= len(token) <= 8:
            return True

        # Check if contains Vietnamese vowels
        has_vn_vowel = any(c in VIETNAMESE_VOWELS for c in token)
        if has_vn_vowel:
            # Vietnamese syllable length is almost always between 1 and 8 characters
            if 1 <= len(token) <= 8:
                return True

        # Standard English/Latin word (length <= 15)
        if token.isalpha() and len(token) <= 15:
            return True

        return False

    def evaluate_text_tokens(self, text: str) -> Tuple[float, float, List[str]]:
        """
        Analyzes tokens in text.
        Returns:
          - valid_ratio: (valid_tokens / total_tokens)
          - long_token_ratio: (tokens_len > 25 / total_tokens)
          - long_tokens: list of detected overly long tokens
        """
        raw_tokens = [t for t in WORD_SPLIT_RE.split(text) if t]
        if not raw_tokens:
            return 1.0, 0.0, []

        total = len(raw_tokens)
        valid_count = 0
        long_tokens = []

        for t in raw_tokens:
            if len(t) > 25:
                # Glued words / OCR hallucination indicator
                long_tokens.append(t)
            if self.is_valid_token(t):
                valid_count += 1

        valid_ratio = valid_count / total
        long_token_ratio = len(long_tokens) / total

        return valid_ratio, long_token_ratio, long_tokens
