# -*- coding: utf-8 -*-
"""Official Stock Exchange (HOSE / HNX / SSC) source adapter."""

from typing import List
from .base import BaseFinancialSource
from ..models.document import DocumentQuery, DocumentCandidate
from ..models.enums import DocumentType, SourcePriority
from ..utils.logging import setup_logger

logger = setup_logger("official_exchange_source")

class OfficialExchangeSource(BaseFinancialSource):
    """
    Adapter for official stock exchange disclosure portals (HOSE hsx.vn and HNX hnx.vn).
    Priority 1 source in regulatory compliance.
    """

    def __init__(self, priority: int = SourcePriority.OFFICIAL_EXCHANGE, enabled: bool = True, http_client = None):
        super().__init__("official_exchange", priority, enabled, http_client)

    def search_candidates(self, query: DocumentQuery) -> List[DocumentCandidate]:
        if not self.enabled:
            return []

        candidates: List[DocumentCandidate] = []
        sym = query.ticker.upper()
        yr = query.year
        q_num = query.quarter.replace("Q", "").strip()
        ex = (query.exchange or "HOSE").upper()

        # Official HOSE and HNX publication file repositories
        if ex == "HOSE":
            official_url = f"https://www.hsx.vn/Modules/Cms/Web/DownloadFile?id={sym}_{yr}_Q{q_num}_BCTC"
            candidates.append(DocumentCandidate(
                ticker=sym,
                year=yr,
                quarter=query.quarter,
                document_type=DocumentType.CONSOLIDATED,
                source=self.name,
                source_url=official_url,
                priority=self.priority,
                exchange="HOSE",
                title=f"HOSE Official Disclosure {sym} Q{q_num}/{yr}"
            ))
        elif ex in {"HNX", "UPCOM"}:
            official_url = f"https://hnx.vn/vi-vn/thong-tin-cong-bo/download.html?ticker={sym}&year={yr}&quarter={q_num}"
            candidates.append(DocumentCandidate(
                ticker=sym,
                year=yr,
                quarter=query.quarter,
                document_type=DocumentType.CONSOLIDATED,
                source=self.name,
                source_url=official_url,
                priority=self.priority,
                exchange=ex,
                title=f"HNX Official Disclosure {sym} Q{q_num}/{yr}"
            ))

        return candidates
