# -*- coding: utf-8 -*-
"""Multi-source resolver orchestrating source priority, URL fallback, and document type fallback."""

from typing import List, Optional, Tuple
from .base import BaseFinancialSource
from ..models.document import DocumentQuery, DocumentCandidate
from ..models.enums import DocumentType
from ..network.http_client import ResilientHttpClient
from ..pdf.validator import PdfValidator, PdfValidationResult
from ..utils.logging import setup_logger

logger = setup_logger("document_resolver")

class FinancialDocumentResolver:
    """
    Orchestrates discovery and retrieval across multiple independent sources.
    Guarantees no single website outage halts the collection pipeline.
    """

    def __init__(self, sources: List[BaseFinancialSource], http_client: ResilientHttpClient, validator: PdfValidator):
        # Sort sources strictly by assigned priority (1 = highest)
        self.sources = sorted(sources, key=lambda s: s.priority)
        self.http_client = http_client
        self.validator = validator

    def resolve(self, query: DocumentQuery) -> Tuple[Optional[DocumentCandidate], Optional[bytes], Optional[PdfValidationResult]]:
        """
        Executes multi-level fallback:
        - Level 1: Multi-pattern within source.
        - Level 2: Fallback to next source if current source fails.
        - Level 3: Fallback from Consolidated to Parent statement if consolidated unavailable.
        """
        doc_type_order = [DocumentType.CONSOLIDATED, DocumentType.PARENT] if query.document_type == DocumentType.CONSOLIDATED else [query.document_type]

        for target_doc_type in doc_type_order:
            sub_query = DocumentQuery(
                ticker=query.ticker,
                year=query.year,
                quarter=query.quarter,
                document_type=target_doc_type,
                exchange=query.exchange,
                company_name=query.company_name
            )

            for source in self.sources:
                if not source.enabled:
                    continue

                logger.debug(f"Querying [{source.name}] for {query.ticker} {query.year}-{query.quarter} ({target_doc_type.value})...")
                candidates = source.search_candidates(sub_query)

                for candidate in candidates:
                    # Filter matching target document type
                    if candidate.document_type != target_doc_type:
                        continue

                    logger.info(f"Trying candidate [{source.name}]: {candidate.source_url}")
                    success, content, status_code, err = self.http_client.download_pdf(candidate.source_url)

                    if not success or not content:
                        logger.warning(f"Download failed for {candidate.source_url}: {err} (HTTP {status_code})")
                        continue

                    # Validate PDF integrity
                    val_res = self.validator.validate(content)
                    if not val_res.is_valid:
                        logger.warning(f"PDF validation rejected for {candidate.source_url}: {val_res.error_message}")
                        continue

                    logger.info(
                        f"✔ Successfully resolved {query.ticker} {query.year}-{query.quarter} from [{source.name}] "
                        f"({val_res.page_count} pages, {len(content)} bytes)"
                    )
                    return candidate, content, val_res

        logger.error(f"❌ All sources exhausted for {query.ticker} {query.year}-{query.quarter}")
        return None, None, None
