# -*- coding: utf-8 -*-
"""Enumeration types for financial pipeline."""

from enum import Enum, unique

@unique
class DocumentType(str, Enum):
    """Categorization of financial reports and corporate filings."""
    CONSOLIDATED = "financial_statement_consolidated"
    PARENT = "financial_statement_parent"
    UNKNOWN_STATEMENT = "financial_statement_unknown"
    EXPLANATION = "explanation_profit_change"
    NOTES = "financial_statement_notes"
    REVIEWED = "reviewed_financial_statement"
    AUDITED = "audited_financial_statement"
    OTHER = "other"

@unique
class SourcePriority(int, Enum):
    """Hierarchy of document trustworthiness."""
    OFFICIAL_EXCHANGE = 1
    COMPANY_IR = 2
    CAFEF = 3
    VIETSTOCK = 4
    EXTERNAL_FALLBACK = 5

@unique
class PdfType(str, Enum):
    """Classification of internal PDF structure."""
    NATIVE_TEXT = "native_text_pdf"
    OCR_PDF = "ocr_pdf"
    IMAGE_SCAN = "image_scan_pdf"
    HYBRID = "hybrid_pdf"
    CORRUPTED = "corrupted_pdf"

@unique
class PipelineStatus(str, Enum):
    """Lifecycle status of document processing."""
    DISCOVERED = "DISCOVERED"
    DOWNLOAD_SUCCESS = "DOWNLOAD_SUCCESS"
    DOWNLOAD_FAILED = "DOWNLOAD_FAILED"
    PDF_INVALID = "PDF_INVALID"
    EXTRACTION_SUCCESS = "EXTRACTION_SUCCESS"
    EXTRACTION_FAILED = "EXTRACTION_FAILED"
    OCR_SUCCESS = "OCR_SUCCESS"
    OCR_FAILED = "OCR_FAILED"
    DUPLICATE = "DUPLICATE"
    NOT_FOUND = "NOT_FOUND"
    CACHED = "CACHED"

@unique
class PeriodValidationStatus(str, Enum):
    """Outcome of verifying whether document matches target quarter."""
    VERIFIED = "verified"
    METADATA_ONLY = "metadata_only"
    UNCERTAIN = "uncertain"
    MISMATCH = "mismatch"
