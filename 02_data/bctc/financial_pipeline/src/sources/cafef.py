# -*- coding: utf-8 -*-
"""CafeF financial disclosures source adapter."""

from typing import List
from .base import BaseFinancialSource
from ..models.document import DocumentQuery, DocumentCandidate
from ..models.enums import DocumentType, SourcePriority
from ..utils.logging import setup_logger

logger = setup_logger("cafef_source")

class CafeFSource(BaseFinancialSource):
    """Discovers filing candidates hosted on CafeF / MediaCDN servers."""

    def __init__(self, priority: int = SourcePriority.CAFEF, enabled: bool = True, http_client = None):
        super().__init__("cafef", priority, enabled, http_client)

    def search_candidates(self, query: DocumentQuery) -> List[DocumentCandidate]:
        if not self.enabled:
            return []

        candidates: List[DocumentCandidate] = []
        sym = query.ticker.upper()
        yr = query.year
        q_num = query.quarter.replace("Q", "").strip()

        # CafeF CDN convention patterns
        cafef_patterns = [
            (
                f"https://cafef1.mediacdn.vn/download/{yr}/{q_num}/{sym}_BCTC_Q{q_num}_{yr}.pdf",
                DocumentType.CONSOLIDATED
            ),
            (
                f"https://cafef1.mediacdn.vn/download/{yr}/{q_num}/{sym}_BCTC_Q{q_num}_{yr}_HopNhat.pdf",
                DocumentType.CONSOLIDATED
            ),
            (
                f"https://cafef1.mediacdn.vn/download/{yr}/{q_num}/{sym}_GiaiTrinh_Q{q_num}_{yr}.pdf",
                DocumentType.EXPLANATION
            ),
            (
                f"https://cafef1.mediacdn.vn/download/{yr}/{q_num}/{sym}_BCTC_Q{q_num}_{yr}_Rieng.pdf",
                DocumentType.PARENT
            )
        ]

        for url, doc_type in cafef_patterns:
            candidates.append(DocumentCandidate(
                ticker=sym,
                year=yr,
                quarter=query.quarter,
                document_type=doc_type,
                source=self.name,
                source_url=url,
                priority=self.priority,
                title=f"CafeF {sym} {doc_type.value} Q{q_num}/{yr}"
            ))

        return candidates
