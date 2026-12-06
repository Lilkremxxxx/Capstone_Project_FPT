"""
Data schemas and type definitions for Vietnam Annual Report (BCTN) Pipeline.
Enforces Pydantic models for metadata, validation, and evaluation tracking.
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    ANNUAL_REPORT = "ANNUAL_REPORT"
    FINANCIAL_STATEMENT = "FINANCIAL_STATEMENT"
    GOVERNANCE_REPORT = "GOVERNANCE_REPORT"
    AGM_DOCUMENT = "AGM_DOCUMENT"
    PROSPECTUS = "PROSPECTUS"
    INVALID = "INVALID"


class SourceTier(int, Enum):
    LOCAL_ARCHIVE = 0     # Local Master Archive (raw/)
    OFFICIAL_IR = 1       # Official company IR / website
    REGULATOR = 2         # HOSE / HNX / SSC
    VIETSTOCK = 3         # Vietstock finance portal
    CAFEF = 4             # CafeF finance portal
    ALTERNATIVE_MIRROR = 5 # Reliable public mirrors (e.g. tinnhanhchungkhoan, fpts, ssi)


class PipelineStatus(str, Enum):
    PENDING = "PENDING"
    SEARCHING = "SEARCHING"
    AVAILABLE = "AVAILABLE"
    NOT_FOUND = "NOT_FOUND"
    NOT_FOUND_PENDING_RETRY = "NOT_FOUND_PENDING_RETRY"
    FINAL_NOT_FOUND = "FINAL_NOT_FOUND"
    NOT_YET_AVAILABLE = "NOT_YET_AVAILABLE"
    DOWNLOAD_FAILED = "DOWNLOAD_FAILED"
    INVALID_SOURCE = "INVALID_SOURCE"
    DOWNLOADED = "DOWNLOADED"
    PROCESSING = "PROCESSING"
    EVALUATING = "EVALUATING"
    RETRYING = "RETRYING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class QwenMode(str, Enum):
    NORMAL = "NORMAL"
    HIGH_RES = "HIGH_RES"
    TILE = "TILE"
    TARGETED = "TARGETED"


class SourceMetadata(BaseModel):
    ticker: str
    year: int
    document_type: str = "ANNUAL_REPORT"
    company_name: str
    source_url: str
    source_domain: str
    source_tier: int
    downloaded_at: str
    sha256: str
    file_size_bytes: int
    page_count: int
    validation_status: str = "VALID"
    note: Optional[str] = None


class PageMetadata(BaseModel):
    page: int
    model: str = "Qwen2.5-VL-7B"
    quantization: str = "4bit"
    mode: str = "NORMAL"
    dpi: int = 250
    attempt: int = 0
    processing_seconds: float = 0.0
    status: str = "COMPLETED"
    tokens_generated: Optional[int] = None
    error: Optional[str] = None
    page_type: Optional[str] = "TEXT"
    extraction_method: Optional[str] = "QWEN_NORMAL"
    vector_quality_score: Optional[float] = None
    valid_word_ratio: Optional[float] = None
    numeric_integrity: Optional[float] = None
    reading_order_risk: Optional[str] = None
    quality_gate: Optional[str] = "PASSED"


class PageEvaluationMetric(BaseModel):
    page: int
    valid_ratio: float
    long_token_ratio: float
    mojibake_ratio: float
    numeric_mismatch_count: int = 0
    status: str = "PASSED"
    flags: List[str] = Field(default_factory=list)


class EvaluationReport(BaseModel):
    ticker: str
    year: int
    model: str = "Qwen2.5-VL-7B"
    status: str  # PASSED, FAILED, MANUAL_REVIEW
    total_pages: int
    document_valid_ratio: float
    document_long_token_ratio: float
    mojibake_ratio: float
    failed_pages: List[int] = Field(default_factory=list)
    manual_review_pages: List[int] = Field(default_factory=list)
    normal_pages: int = 0
    high_res_pages: int = 0
    tile_pages: int = 0
    page_metrics: Dict[str, Dict[str, Any]] = Field(default_factory=dict)


class ProcessingMeta(BaseModel):
    ticker: str
    year: int
    model: str = "Qwen2.5-VL-7B"
    quantization: str = "4bit"
    gpu: str = "NVIDIA GeForce RTX 5060 Ti"
    cuda: str = "12.8"
    started_at: str
    completed_at: Optional[str] = None
    pages: Dict[str, Dict[str, Any]] = Field(default_factory=dict)


class PipelineSummaryRow(BaseModel):
    ticker: str
    year: int
    availability: str
    source_url: str = ""
    source_tier: Optional[int] = None
    page_count: int = 0
    document_valid_ratio: float = 0.0
    long_token_ratio: float = 0.0
    normal_pages: int = 0
    high_res_pages: int = 0
    tile_pages: int = 0
    manual_review_pages: int = 0
    failed_pages: int = 0
    attempts: int = 0
    status: str = "PENDING"
