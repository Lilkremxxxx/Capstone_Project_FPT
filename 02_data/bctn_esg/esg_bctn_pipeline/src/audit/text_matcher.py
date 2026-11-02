"""Text matching and normalization utility powered by RapidFuzz and Vietnamese NLP rules.

Provides exact and fuzzy string matching, Vietnamese text normalization,
sliding window quote localization, and synthetic template injection detection.
"""

from __future__ import annotations

import re
import unicodedata
from typing import List, Optional, Tuple
from rapidfuzz import fuzz


# Synthetic boilerplate regex patterns identified in survey_schema_audit.md
SYNTHETIC_TEMPLATE_PATTERNS: List[re.Pattern] = [
    re.compile(r"trang\s+\d+:\s*phát\s+thải\s+scope\s+\d+\s+được\s+ghi\s+nhận\s+là", re.IGNORECASE),
    re.compile(r"trang\s+\d+:\s*danh\s+sách\s+thành\s+viên\s+hđqt\s+gồm\s+\d+\s+thành\s+viên", re.IGNORECASE),
    re.compile(r"chức\s+danh\s+chủ\s+tịch\s+hđqt\s+và\s+tổng\s+giám\s+đốc\s+được\s+tách\s+biệt", re.IGNORECASE),
    re.compile(r"trang\s+\d+:\s*có\s+trích\s+dẫn/thuật\s+ngữ\s+gri\s+nhưng\s+chưa\s+có\s+tuyên\s+bố", re.IGNORECASE),
    re.compile(r"trang\s+\d+:\s*\d+\s+thành\s+viên\s+độc\s+lập\s*/\s*\d+\s+thành\s+viên\s+hđqt", re.IGNORECASE),
    re.compile(r"trang\s+\d+:\s*tỷ\s+lệ\s+thành\s+viên\s+hđqt\s+độc\s+lập", re.IGNORECASE),
    re.compile(r"trang\s+\d+:\s*[^\.\n]+được\s+ghi\s+nhận\s+là\s+[\d\.\,]+", re.IGNORECASE),
]


class TextMatcher:
    """High-performance text matcher for verbatim citation verification."""

    @staticmethod
    def normalize_vietnamese(text: Optional[str], remove_accents: bool = False) -> str:
        """Normalize Vietnamese text: Unicode NFC, whitespace trimming, optional accent removal."""
        if not text:
            return ""
        # Unicode NFC normalization
        normalized = unicodedata.normalize("NFC", text.strip())
        if remove_accents:
            # Decompose and strip diacritical marks
            decomposed = unicodedata.normalize("NFD", normalized)
            stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
            # Replace đ/Đ manually
            stripped = stripped.replace("đ", "d").replace("Đ", "D")
            normalized = unicodedata.normalize("NFC", stripped)
        # Collapse multiple spaces and linebreaks
        normalized = re.sub(r"\s+", " ", normalized).strip()
        return normalized

    @staticmethod
    def clean_text_for_comparison(text: Optional[str]) -> str:
        """Strip punctuation, lowercase, and collapse whitespace for fuzzy comparison."""
        if not text:
            return ""
        norm = TextMatcher.normalize_vietnamese(text)
        # Remove common punctuation while keeping alphanumerics and basic math/percent
        cleaned = re.sub(r"[^\w\s\%\.\,]", " ", norm.lower())
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    @staticmethod
    def exact_match(query: str, text: str, case_sensitive: bool = False) -> bool:
        """Check if query is an exact substring of text."""
        if not query or not text:
            return False
        q = TextMatcher.normalize_vietnamese(query)
        t = TextMatcher.normalize_vietnamese(text)
        if not case_sensitive:
            q = q.lower()
            t = t.lower()
        return q in t

    @staticmethod
    def fuzzy_ratio(s1: str, s2: str) -> float:
        """Compute standard Levenshtein similarity ratio (0.0 to 100.0)."""
        c1 = TextMatcher.clean_text_for_comparison(s1)
        c2 = TextMatcher.clean_text_for_comparison(s2)
        if not c1 or not c2:
            return 0.0
        return float(fuzz.ratio(c1, c2))

    @staticmethod
    def token_sort_ratio(s1: str, s2: str) -> float:
        """Compute token-sort ratio (0.0 to 100.0), robust to word reordering."""
        c1 = TextMatcher.clean_text_for_comparison(s1)
        c2 = TextMatcher.clean_text_for_comparison(s2)
        if not c1 or not c2:
            return 0.0
        return float(fuzz.token_sort_ratio(c1, c2))

    @staticmethod
    def token_set_ratio(s1: str, s2: str) -> float:
        """Compute token-set ratio (0.0 to 100.0), robust to subset inclusion."""
        c1 = TextMatcher.clean_text_for_comparison(s1)
        c2 = TextMatcher.clean_text_for_comparison(s2)
        if not c1 or not c2:
            return 0.0
        return float(fuzz.token_set_ratio(c1, c2))

    @staticmethod
    def partial_ratio(query: str, text: str) -> float:
        """Compute partial ratio (0.0 to 100.0) measuring best substring match."""
        c1 = TextMatcher.clean_text_for_comparison(query)
        c2 = TextMatcher.clean_text_for_comparison(text)
        if not c1 or not c2:
            return 0.0
        return float(fuzz.partial_ratio(c1, c2))

    @staticmethod
    def is_synthetic_template(evidence: Optional[str]) -> bool:
        """Detect whether an evidence string is a synthetic template injection.
        
        Examples:
        - "Trang 26: Phát thải Scope 1 được ghi nhận là 10."
        - "Trang 61: Danh sách thành viên HĐQT gồm 7 thành viên"
        - "Chức danh Chủ tịch HĐQT và Tổng Giám đốc được tách biệt..."
        """
        if not evidence:
            return False
        ev = evidence.strip()
        for pattern in SYNTHETIC_TEMPLATE_PATTERNS:
            if pattern.search(ev):
                return True
        return False

    @classmethod
    def find_best_match_in_text(
        cls,
        query: str,
        document_text: str,
        threshold: float = 75.0,
        window_size_multiplier: float = 1.5,
    ) -> Tuple[bool, float, str]:
        """Locate best matching snippet in document_text using sliding window fuzzy search.
        
        Returns:
            Tuple of (is_matched, similarity_score, matched_snippet)
        """
        if not query or not document_text:
            return False, 0.0, ""

        clean_query = cls.clean_text_for_comparison(query)
        if not clean_query:
            return False, 0.0, ""

        # Check exact substring first
        if clean_query in cls.clean_text_for_comparison(document_text):
            # Locate exact context snippet
            norm_doc = cls.normalize_vietnamese(document_text)
            idx = norm_doc.lower().find(cls.normalize_vietnamese(query).lower())
            if idx != -1:
                start = max(0, idx - 40)
                end = min(len(norm_doc), idx + len(query) + 40)
                return True, 100.0, norm_doc[start:end]
            return True, 100.0, query

        # Token count of query
        q_tokens = clean_query.split()
        if not q_tokens:
            return False, 0.0, ""

        # Sentence-based search first for efficiency
        sentences = re.split(r"[\n\.\;\?\!]+", document_text)
        best_sent_score = 0.0
        best_sentence = ""

        for s in sentences:
            s_clean = cls.clean_text_for_comparison(s)
            if not s_clean:
                continue
            score = fuzz.token_set_ratio(clean_query, s_clean)
            if score > best_sent_score:
                best_sent_score = float(score)
                best_sentence = s.strip()
                if score >= 95.0:
                    break

        if best_sent_score >= threshold:
            return True, best_sent_score, best_sentence

        # Fallback to sliding window token search if query is long
        doc_words = document_text.split()
        if len(doc_words) <= len(q_tokens):
            score = float(fuzz.token_set_ratio(clean_query, cls.clean_text_for_comparison(document_text)))
            return score >= threshold, score, document_text.strip()

        win_len = max(len(q_tokens) + 4, int(len(q_tokens) * window_size_multiplier))
        best_win_score = 0.0
        best_snippet = ""
        step = max(1, len(q_tokens) // 3)

        for i in range(0, len(doc_words) - len(q_tokens) + 1, step):
            window = " ".join(doc_words[i : i + win_len])
            win_score = float(fuzz.token_set_ratio(clean_query, cls.clean_text_for_comparison(window)))
            if win_score > best_win_score:
                best_win_score = win_score
                best_snippet = window
                if best_win_score >= 95.0:
                    break

        final_score = max(best_sent_score, best_win_score)
        chosen_snippet = best_sentence if best_sent_score >= best_win_score else best_snippet
        return final_score >= threshold, final_score, chosen_snippet.strip()
