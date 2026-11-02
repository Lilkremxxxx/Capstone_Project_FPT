import re
from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class ParsedCitation:
    ticker: str
    fiscal_year: int
    page: int
    evidence_id: str
    quote_text: str

class CitationSerializer:
    """
    Serializes and parses FinSTAR ESG standardized citations:
    Format: [ESG|<TICKER>|FY<YEAR>|P.<PAGE>|<EVIDENCE_ID>] <EXACT_QUOTE>
    """

    CITATION_PATTERN = re.compile(
        r'\[ESG\|([A-Z0-9]+)\|FY(\d{4})\|P\.(\d+)\|([^\]]+)\]\s*(.*)',
        re.IGNORECASE
    )

    @classmethod
    def format_citation(
        cls,
        ticker: str,
        fiscal_year: int,
        page: int,
        evidence_id: str,
        quote: str
    ) -> str:
        clean_quote = " ".join(quote.split())
        return f"[ESG|{ticker.upper()}|FY{fiscal_year}|P.{page}|{evidence_id}] {clean_quote}"

    @classmethod
    def parse_citation(cls, text: str) -> Optional[ParsedCitation]:
        m = cls.CITATION_PATTERN.search(text)
        if not m:
            return None
        return ParsedCitation(
            ticker=m.group(1).upper(),
            fiscal_year=int(m.group(2)),
            page=int(m.group(3)),
            evidence_id=m.group(4),
            quote_text=m.group(5).strip()
        )
