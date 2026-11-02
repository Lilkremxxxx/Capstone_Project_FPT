# -*- coding: utf-8 -*-
"""Data models for financial reports, download states, and canonical documents."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Dict, Optional, Any
from .enums import DocumentType, SourcePriority, PdfType, PipelineStatus, PeriodValidationStatus

@dataclass
class DocumentQuery:
    """Requested search target."""
    ticker: str
    year: int
    quarter: str
    document_type: DocumentType = DocumentType.CONSOLIDATED
    exchange: Optional[str] = None
    company_name: Optional[str] = None

@dataclass
class DocumentCandidate:
    """Discovered download option from an external source."""
    ticker: str
    year: int
    quarter: str
    document_type: DocumentType
    source: str
    source_url: str
    priority: SourcePriority
    exchange: Optional[str] = None
    title: Optional[str] = None
    published_at: Optional[datetime] = None
    published_precision: Optional[str] = None
    publication_status: str = "UNVERIFIED"
    publication_evidence: Optional[str] = None

@dataclass
class DownloadResult:
    """Outcome of attempting to download a document candidate."""
    success: bool
    content: Optional[bytes] = None
    source_url: str = ""
    status_code: Optional[int] = None
    content_type: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None

@dataclass
class ProcessedDocument:
    """Canonical model for extracted financial report with complete provenance."""
    ticker: str
    year: int
    quarter: str
    document_type: DocumentType
    is_consolidated: bool
    
    primary_source: str
    source_url: str
    source_priority: int
    source_records: List[Dict[str, Any]] = field(default_factory=list)
    downloaded_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    published_at: Optional[str] = None
    published_precision: Optional[str] = None
    publication_status: str = "UNVERIFIED"
    publication_evidence: Optional[str] = None

    sha256: str = ""
    file_path: str = ""
    file_size_bytes: int = 0
    page_count: int = 0

    pdf_type: PdfType = PdfType.NATIVE_TEXT
    is_ocr_used: bool = False
    ocr_engine: Optional[str] = None
    ocr_pages: List[int] = field(default_factory=list)
    quality_score: float = 1.0

    full_text: str = ""
    balance_sheet_text: Optional[str] = None
    income_statement_text: Optional[str] = None
    cash_flow_text: Optional[str] = None
    notes_text: Optional[str] = None
    explanation_text: Optional[str] = None

    period_validation_status: PeriodValidationStatus = PeriodValidationStatus.METADATA_ONLY
    status: PipelineStatus = PipelineStatus.EXTRACTION_SUCCESS
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    
    industry_type: str = "CORPORATE"
    financial_coverage_score: float = 0.0
    core_coverage_score: float = 0.0
    ocr_garbage_ratio: float = 0.0
    quality_gate_passed: bool = False
    coverage_details_json: str = "{}"

    pipeline_version: str = "2.1.0"
    extractor_version: str = "2.1.0"

    company_name: Optional[str] = None
    exchange: Optional[str] = None
    document_version: str = "1.0"
    is_latest_version: bool = True

@dataclass
class MissingDocumentRecord:
    """Tracking of failed or unlocatable financial reports."""
    ticker: str
    year: int
    quarter: str
    document_type: str
    attempted_sources: str
    last_error: str
    last_attempt_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class RunManifest:
    """Execution audit trail for a batch crawling session."""
    run_id: str
    started_at: str
    finished_at: str
    target_years: List[int]
    target_quarters: List[str]
    ticker_count: int
    documents_found: int = 0
    documents_missing: int = 0
    download_errors: int = 0
    ocr_documents: int = 0
    native_documents: int = 0
    cached_documents: int = 0
