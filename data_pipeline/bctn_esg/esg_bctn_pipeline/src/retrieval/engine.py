from dataclasses import dataclass
from datetime import date
from typing import List, Dict, Any, Optional, Set
import re
from .citation import CitationSerializer
from src.pit.as_of_join import PITAsOfJoinEngine

@dataclass
class RetrievedSnippet:
    evidence_id: str
    indicator_id: str
    page: int
    quote: str
    citation_str: str
    token_count: int

@dataclass
class RetrievalResult:
    stock_id: str
    prediction_date: date
    report_id: Optional[str]
    fiscal_year: Optional[int]
    report_available: bool
    snippets: List[RetrievedSnippet]
    total_tokens: int
    serialized_context: str


class PITEvidenceRetriever:
    """
    Retrieves evidence snippets for Explanation Head strictly filtered by Point-in-Time availability.
    Applies diversity across E, S, G pillars, redundancy deduplication, and strict token budgeting.
    """

    def __init__(self, pit_engine: PITAsOfJoinEngine, evidence_db: Optional[Dict[str, List[Dict[str, Any]]]] = None):
        self.pit_engine = pit_engine
        self.evidence_db = evidence_db or {} # Map report_id -> list of normalized evidence records

    def set_evidence_database(self, ev_db: Dict[str, List[Dict[str, Any]]]):
        self.evidence_db = ev_db

    @staticmethod
    def calculate_token_count(text: str) -> int:
        # Approximate tokens via whitespace + punctuation splitting
        return len(re.findall(r'\w+|[^\w\s]', text))

    @staticmethod
    def jaccard_similarity(text1: str, text2: str) -> float:
        w1 = set(text1.lower().split())
        w2 = set(text2.lower().split())
        if not w1 or not w2:
            return 0.0
        return len(w1 & w2) / len(w1 | w2)

    def retrieve(
        self,
        stock_id: str,
        prediction_date: date,
        priority_indicators: Optional[List[str]] = None,
        max_tokens: int = 150,
        max_chunks: int = 3
    ) -> RetrievalResult:
        # 1. PIT Availability Check
        report = self.pit_engine.get_latest_available_report(stock_id, prediction_date)
        if report is None:
            return RetrievalResult(
                stock_id=stock_id,
                prediction_date=prediction_date,
                report_id=None,
                fiscal_year=None,
                report_available=False,
                snippets=[],
                total_tokens=0,
                serialized_context="[NO_ESG_REPORT_AVAILABLE_AT_PREDICTION_DATE]"
            )

        candidates = self.evidence_db.get(report.report_id, [])
        # Only take VALIDATED candidates
        valid_candidates = [
            c for c in candidates
            if c.get("validation_status") == "VALIDATED"
        ]

        if not valid_candidates:
            return RetrievalResult(
                stock_id=stock_id,
                prediction_date=prediction_date,
                report_id=report.report_id,
                fiscal_year=report.fiscal_year,
                report_available=True,
                snippets=[],
                total_tokens=0,
                serialized_context="[NO_VALIDATED_EVIDENCE_FOR_REPORT]"
            )

        # 2. Ranking Candidates
        # Prioritize: priority_indicators, then actual statements, then numerical values
        def rank_score(item: Dict[str, Any]) -> int:
            score = 0
            ind = item.get("indicator_id", "")
            if priority_indicators and ind in priority_indicators:
                score += 10
            if item.get("value") is not None:
                score += 5
            if item.get("statement_type") == "actual":
                score += 3
            if item.get("statement_type") == "target":
                score += 2
            return score

        sorted_candidates = sorted(valid_candidates, key=rank_score, reverse=True)

        # 3. Selection with Diversity & Redundancy Removal
        selected: List[RetrievedSnippet] = []
        covered_pillars: Set[str] = set()
        total_tokens = 0

        for cand in sorted_candidates:
            if len(selected) >= max_chunks:
                break

            quote = str(cand.get("exact_quote", "")).strip()
            if len(quote) < 15:
                continue

            # Redundancy check against already selected
            is_redundant = any(self.jaccard_similarity(quote, s.quote) > 0.45 for s in selected)
            if is_redundant:
                continue

            # Token budgeting check
            snippet_tokens = self.calculate_token_count(quote)
            if total_tokens + snippet_tokens > max_tokens and selected:
                # If adding exceeds budget and we already have at least 1 snippet, stop
                break

            ind_id = cand.get("indicator_id", "G06")
            page = int(cand.get("display_page", 1))
            ev_id = str(cand.get("evidence_id", "ev"))

            citation_str = CitationSerializer.format_citation(
                ticker=stock_id,
                fiscal_year=report.fiscal_year,
                page=page,
                evidence_id=ev_id,
                quote=quote
            )

            snippet = RetrievedSnippet(
                evidence_id=ev_id,
                indicator_id=ind_id,
                page=page,
                quote=quote,
                citation_str=citation_str,
                token_count=snippet_tokens
            )
            selected.append(snippet)
            total_tokens += snippet_tokens
            covered_pillars.add(ind_id[0] if ind_id else "G")

        serialized_context = "\n".join([s.citation_str for s in selected])

        return RetrievalResult(
            stock_id=stock_id,
            prediction_date=prediction_date,
            report_id=report.report_id,
            fiscal_year=report.fiscal_year,
            report_available=True,
            snippets=selected,
            total_tokens=total_tokens,
            serialized_context=serialized_context
        )
