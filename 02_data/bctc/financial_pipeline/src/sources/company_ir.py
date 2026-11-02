# -*- coding: utf-8 -*-
"""Corporate Investor Relations (IR) website source adapter."""

from typing import List
from .base import BaseFinancialSource
from ..models.document import DocumentQuery, DocumentCandidate
from ..models.enums import DocumentType, SourcePriority
from ..utils.logging import setup_logger

logger = setup_logger("company_ir_source")

class CompanyIRSource(BaseFinancialSource):
    """
    Adapter for corporate Investor Relations domains (e.g., fpt.com, vinamilk.com.vn, hoaphat.com.vn).
    Priority 2 source in corporate provenance.
    """

    IR_CATALOG = {
        "FPT": {
            (2026, "Q1"): "https://fpt.com/api/download?url=%2Fapi%2Fmedia%2F20260424_fpt_bctc_hop_nhat_quy_1_nam_2026_d03fbbebf9.pdf",
            (2026, "Q2"): "https://fpt.com/api/download?url=%2Fapi%2Fmedia%2F20260727_FPT_BCTC_hop_nhat_Quy_2_2026_8d6b7fdefb.pdf",
        }
    }

    def __init__(self, priority: int = SourcePriority.COMPANY_IR, enabled: bool = True, http_client = None):
        super().__init__("company_ir", priority, enabled, http_client)

    def search_candidates(self, query: DocumentQuery) -> List[DocumentCandidate]:
        if not self.enabled:
            return []

        candidates: List[DocumentCandidate] = []
        sym = query.ticker.upper()
        yr = query.year
        q = query.quarter

        key = (yr, q)
        if sym in self.IR_CATALOG and key in self.IR_CATALOG[sym]:
            url = self.IR_CATALOG[sym][key]
            candidates.append(DocumentCandidate(
                ticker=sym,
                year=yr,
                quarter=q,
                document_type=DocumentType.CONSOLIDATED,
                source=self.name,
                source_url=url,
                priority=self.priority,
                title=f"{sym} Official IR Filing {q}/{yr}"
            ))

        return candidates
