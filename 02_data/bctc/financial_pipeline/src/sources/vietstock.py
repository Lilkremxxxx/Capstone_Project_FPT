# -*- coding: utf-8 -*-
"""Vietstock source adapter with multi-exchange and diverse filename pattern resolution."""

from typing import List
from .base import BaseFinancialSource
from ..models.document import DocumentQuery, DocumentCandidate
from ..models.enums import DocumentType, SourcePriority
from ..utils.logging import setup_logger

logger = setup_logger("vietstock_source")

class VietstockSource(BaseFinancialSource):
    """Generates candidate URLs for Vietstock CDN based on exchanges and naming conventions."""

    def __init__(self, priority: int = SourcePriority.VIETSTOCK, enabled: bool = True, http_client = None):
        super().__init__("vietstock", priority, enabled, http_client)

    def search_candidates(self, query: DocumentQuery) -> List[DocumentCandidate]:
        if not self.enabled:
            return []

        candidates: List[DocumentCandidate] = []
        sym = query.ticker.upper()
        yr = query.year
        q_num = query.quarter.replace("Q", "").strip()

        # Prioritize ticker's actual exchange, followed by fallback exchanges
        exchanges = [query.exchange.upper()] if query.exchange else []
        for ex in ["HOSE", "HNX", "UPCOM"]:
            if ex not in exchanges:
                exchanges.append(ex)

        for ex in exchanges:
            # 1. Consolidated Financial Statement Patterns
            consolidated_urls = [
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_Baocaotaichinh_Q{q_num}_{yr}_Hopnhat.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_BCTC_Q{q_num}_{yr}_HN.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_BCTC_Q{q_num}_{yr}_Hopnhat.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_Baocaotaichinh_Q{q_num}_{yr}_HN.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_Baocaotaichinh_Q{q_num}_{yr}.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_BCTC_Q{q_num}_{yr}.pdf",
            ]
            for u in consolidated_urls:
                candidates.append(DocumentCandidate(
                    ticker=sym,
                    year=yr,
                    quarter=query.quarter,
                    document_type=DocumentType.CONSOLIDATED,
                    source=self.name,
                    source_url=u,
                    priority=self.priority,
                    exchange=ex,
                    title=f"{sym} BCTC Hợp nhất Q{q_num}/{yr}"
                ))

            # 2. Parent Company Financial Statement Patterns
            parent_urls = [
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_Baocaotaichinh_Q{q_num}_{yr}_Rieng.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_BCTC_Q{q_num}_{yr}_Congtyme.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_BCTC_Q{q_num}_{yr}_Rieng.pdf",
            ]
            for u in parent_urls:
                candidates.append(DocumentCandidate(
                    ticker=sym,
                    year=yr,
                    quarter=query.quarter,
                    document_type=DocumentType.PARENT,
                    source=self.name,
                    source_url=u,
                    priority=self.priority,
                    exchange=ex,
                    title=f"{sym} BCTC Riêng Q{q_num}/{yr}"
                ))

            # 3. Profit Explanation Filing Patterns
            explanation_urls = [
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_Giaitrinh_Q{q_num}_{yr}.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_GiaiTrinh_Q{q_num}_{yr}.pdf",
                f"https://static2.vietstock.vn/data/{ex}/{yr}/BCTC/VN/QUY%20{q_num}/{sym}_CV_Giaitrinh_Q{q_num}_{yr}.pdf",
            ]
            for u in explanation_urls:
                candidates.append(DocumentCandidate(
                    ticker=sym,
                    year=yr,
                    quarter=query.quarter,
                    document_type=DocumentType.EXPLANATION,
                    source=self.name,
                    source_url=u,
                    priority=self.priority,
                    exchange=ex,
                    title=f"{sym} Công văn Giải trình Q{q_num}/{yr}"
                ))

        return candidates
