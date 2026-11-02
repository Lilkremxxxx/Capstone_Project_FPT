import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set
from .citation import CitationSerializer, ParsedCitation
from .engine import RetrievalResult

@dataclass
class VerificationReport:
    is_valid: bool
    grounding_rate: float
    total_citations: int
    valid_citations: int
    hallucinated_citations: List[str] = field(default_factory=list)
    numeric_discrepancies: List[str] = field(default_factory=list)
    polarity_violations: List[str] = field(default_factory=list)
    abstained_correctly: bool = True
    issues: List[str] = field(default_factory=list)

class ExplanationVerifier:
    """
    Post-generation verification for FinSTAR ESG explanation texts.
    Verifies:
      1. Citation provenance: All citations must map to valid retrieved evidence IDs.
      2. Point-in-Time Abstention: If no report was available, explanation must abstain rather than hallucinate facts.
      3. Number grounding: Numerical claims (percentages, counts, tCO2e) must be grounded in cited evidence.
      4. Polarity consistency: Ensures 'explicitly_not_implemented' evidence is not cited as an achievement.
    """

    # Numbers and percentages pattern
    NUM_PATTERN = re.compile(r'\b(?:\d{1,3}(?:[.,]\d{3})*|\d+)(?:[.,]\d+)?%?(?:\s*(?:tCO2e|tCO2|người|giờ|tỷ|triệu))?\b')

    # Abstention phrases in Vietnamese and English
    ABSTENTION_INDICATORS = [
        "không có thông tin", "chưa có báo cáo", "chưa công bố", "không khả dụng",
        "no esg report", "not available", "chưa ghi nhận", "không có dữ liệu"
    ]

    # Polarity negative cues
    NEGATIVE_CUES = [
        "chưa", "không", "chưa thực hiện", "chưa kiểm kê", "chưa áp dụng",
        "chưa thành lập", "không có", "chưa ban hành", "not implemented"
    ]

    # Positive claim cues
    POSITIVE_CLAIM_CUES = [
        "đã hoàn thành", "đã kiểm kê", "đã đạt", "đã áp dụng", "đạt chuẩn",
        "thành lập", "đầy đủ", "hoàn thành", "sở hữu"
    ]

    def __init__(self, strict_numeric: bool = True):
        self.strict_numeric = strict_numeric

    @staticmethod
    def _extract_numbers(text: str) -> List[str]:
        # Extract numerical tokens ignoring standalone year numbers (e.g. 2021, 2022) unless attached to units
        matches = re.findall(r'\b(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?|\b(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?%?', text)
        cleaned = []
        for m in matches:
            val_clean = m.replace(',', '').replace('.', '').replace('%', '')
            if len(val_clean) == 4 and (val_clean.startswith('19') or val_clean.startswith('20')):
                continue # Likely a year like 2021
            if val_clean:
                cleaned.append(m.strip())
        return cleaned

    def verify(
        self,
        explanation_text: str,
        retrieval_result: RetrievalResult
    ) -> VerificationReport:
        issues: List[str] = []
        hallucinated_citations: List[str] = []
        numeric_discrepancies: List[str] = []
        polarity_violations: List[str] = []

        # 1. Abstention check if no report was available
        abstained_correctly = True
        if not retrieval_result.report_available or not retrieval_result.snippets:
            has_abstention = any(cue in explanation_text.lower() for cue in self.ABSTENTION_INDICATORS)
            # If text makes specific positive/factual claims without abstaining
            if not has_abstention and len(explanation_text.strip()) > 20:
                abstained_correctly = False
                issues.append("Explanation failed to abstain when no valid ESG report was available at prediction date.")

        # 2. Citation verification
        # Extract all citation tags in explanation: [ESG|...]
        citation_matches = list(re.finditer(r'\[ESG\|([^\]]+)\]', explanation_text))
        total_citations = len(citation_matches)
        valid_citations = 0

        # Build allowed evidence map from retrieved snippets
        allowed_snippets_by_id = {s.evidence_id: s for s in retrieval_result.snippets}
        allowed_quotes_corpus = " ".join([s.quote for s in retrieval_result.snippets]).lower()

        for match in citation_matches:
            full_tag = match.group(0)
            tag_content = match.group(1)
            parts = tag_content.split('|')
            if len(parts) >= 4:
                ev_id = parts[-1].strip()
                if ev_id in allowed_snippets_by_id:
                    valid_citations += 1
                else:
                    hallucinated_citations.append(full_tag)
                    issues.append(f"Citation references unretrieved evidence ID '{ev_id}': {full_tag}")
            else:
                hallucinated_citations.append(full_tag)
                issues.append(f"Malformed citation format: {full_tag}")

        # 3. Numeric Grounding Verification
        if self.strict_numeric and retrieval_result.snippets:
            # Strip citation tags from text before extracting narrative numbers
            clean_explanation = re.sub(r'\[ESG\|[^\]]+\]', '', explanation_text)
            expl_numbers = self._extract_numbers(clean_explanation)
            context_numbers = set(self._extract_numbers(allowed_quotes_corpus))
            # Also allow normalized numerical equivalents (e.g. 24.5 vs 24,5)
            def normalize_num(n_str: str) -> str:
                return n_str.replace(',', '.').rstrip('%')

            norm_context = {normalize_num(n) for n in context_numbers}

            for num in expl_numbers:
                norm_n = normalize_num(num)
                # Check direct or normalized presence
                if num not in context_numbers and norm_n not in norm_context:
                    numeric_discrepancies.append(num)
                    issues.append(f"Numerical claim '{num}' not grounded in cited evidence context.")

        # 4. Polarity Consistency
        # If any cited snippet in context is explicitly negative, check for positive contradiction
        for snippet in retrieval_result.snippets:
            quote_lower = snippet.quote.lower()
            is_negative_evidence = any(neg in quote_lower for neg in self.NEGATIVE_CUES)
            if is_negative_evidence:
                # Check if explanation around citation claims positive achievement
                expl_lower = explanation_text.lower()
                for pos_cue in self.POSITIVE_CLAIM_CUES:
                    if pos_cue in expl_lower and snippet.evidence_id in expl_lower:
                        polarity_violations.append(
                            f"Contradiction: Evidence {snippet.evidence_id} is negative but explanation claims '{pos_cue}'"
                        )
                        issues.append(f"Polarity contradiction on {snippet.evidence_id}: claimed positive for negative evidence.")

        # Compute Grounding Rate
        if total_citations > 0:
            grounding_rate = round(valid_citations / total_citations, 4)
        elif not retrieval_result.report_available and abstained_correctly:
            grounding_rate = 1.0
        else:
            grounding_rate = 0.0

        is_valid = (
            len(hallucinated_citations) == 0 and
            len(numeric_discrepancies) == 0 and
            len(polarity_violations) == 0 and
            abstained_correctly
        )

        return VerificationReport(
            is_valid=is_valid,
            grounding_rate=grounding_rate,
            total_citations=total_citations,
            valid_citations=valid_citations,
            hallucinated_citations=hallucinated_citations,
            numeric_discrepancies=numeric_discrepancies,
            polarity_violations=polarity_violations,
            abstained_correctly=abstained_correctly,
            issues=issues
        )
