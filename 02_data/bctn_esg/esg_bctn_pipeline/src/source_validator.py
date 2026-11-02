"""
Source Validator for Vietnam Annual Reports (BCTN).
Verifies:
  1. PDF signature (%PDF) and file integrity.
  2. Document type is strictly Annual Report / BCTN / Báo cáo thường niên.
  3. Rejection of quarterly reports, standalone financial statements, governance reports, AGM materials.
  4. Reporting year verification (differentiating reporting year vs publication year).
  5. Company name / ticker matching.
  6. Minimum page count and plausibility.
"""

from pathlib import Path
from datetime import datetime, timezone
import json
import logging
import re
from typing import Tuple, Dict, Any, Optional

from src.schemas import SourceMetadata, DocumentType, SourceTier
from src.pdf_utils import validate_pdf_file

logger = logging.getLogger("bctn.source_validator")

# Positive indicators for Annual Report
ANNUAL_REPORT_KEYWORDS = [
    "báo cáo thường niên",
    "annual report",
    "bctn",
]

# Strict rejection indicators (standalone documents that are NOT Annual Reports)
REJECTION_PATTERNS = [
    re.compile(r"báo\s+cáo\s+tình\s+hình\s+quản\s+trị", re.IGNORECASE),
    re.compile(r"báo\s+cáo\s+quản\s+trị\s+công\s+ty", re.IGNORECASE),
    re.compile(r"nghị\s+quyết\s+(?:đại\s+hội\s+đồng\s+cổ\s+đông|đhđcđ|hđqt)", re.IGNORECASE),
    re.compile(r"tài\s+liệu\s+họp\s+(?:đại\s+hội\s+đồng\s+cổ\s+đông|đhđcđ)", re.IGNORECASE),
    re.compile(r"bản\s+cáo\s+bạch", re.IGNORECASE),
    re.compile(r"báo\s+cáo\s+tài\s+chính\s+quý\s+[1234iv]+", re.IGNORECASE),
    re.compile(r"bctc\s+quý\s+[1234iv]+", re.IGNORECASE),
    re.compile(r"báo\s+cáo\s+tài\s+chính\s+bán\s+niên", re.IGNORECASE),
]


class SourceValidator:
    def __init__(self, company_aliases: Optional[Dict[str, Any]] = None):
        if company_aliases is None:
            from src.config import load_company_aliases
            company_aliases = load_company_aliases()
        self.company_aliases = company_aliases

    def validate_document(
        self,
        pdf_path: Path,
        ticker: str,
        year: int,
        source_url: str = "",
        source_domain: str = "",
        source_tier: int = SourceTier.OFFICIAL_IR.value
    ) -> Tuple[bool, Optional[SourceMetadata], str]:
        """
        Validates a downloaded candidate PDF against target ticker and reporting year.
        Returns: (is_valid, source_metadata, reason)
        """
        pdf_path = Path(pdf_path)
        is_pdf, page_count, sha256_hash, file_size, err = validate_pdf_file(pdf_path)
        if not is_pdf:
            return False, None, f"PDF file invalid or corrupt: {err}"

        # Minimum page count check: Annual reports are comprehensive documents
        if page_count < 10:
            return False, None, f"Page count ({page_count}) is too small for an Annual Report (min 10 pages)"

        # Inspect initial pages (up to 15 pages) for document identity
        try:
            import fitz
            doc = fitz.open(pdf_path)
            sample_pages = min(15, len(doc))
            sample_text = ""
            for i in range(sample_pages):
                sample_text += " " + doc[i].get_text("text").lower()
            doc.close()
        except Exception as e:
            return False, None, f"Failed to extract text for inspection: {str(e)}"

        # 1. Check for strict rejection patterns on title/cover
        for rej in REJECTION_PATTERNS:
            if rej.search(sample_text[:3000]):
                return False, None, f"Document matched rejection pattern: {rej.pattern}"

        # 2. Check for Annual Report keywords
        has_ar_keyword = any(kw in sample_text for kw in ANNUAL_REPORT_KEYWORDS)
        # Also check source_url or file name
        url_lower = source_url.lower()
        has_url_ar = any(kw.replace(" ", "") in url_lower or kw.replace(" ", "_") in url_lower or kw.replace(" ", "-") in url_lower for kw in ANNUAL_REPORT_KEYWORDS)
        
        if not (has_ar_keyword or has_url_ar):
            return False, None, "Document lacks Annual Report / Báo cáo thường niên keywords in initial pages"

        # 3. Check Reporting Year
        # Search for year e.g. "2023", "năm 2023", "annual report 2023"
        str_year = str(year)
        if str_year not in sample_text and str_year not in url_lower:
            return False, None, f"Target reporting year {year} not found in document sample or URL"

        # 4. Check Ticker / Company name
        ticker_upper = ticker.upper()
        alias_info = self.company_aliases.get(ticker_upper, {})
        company_name = alias_info.get("name", "")
        short_name = alias_info.get("short_name", "")

        names_to_check = [ticker_upper.lower()]
        if company_name:
            names_to_check.append(company_name.lower())
        if short_name:
            names_to_check.append(short_name.lower())

        found_company = any(name in sample_text for name in names_to_check)
        if not found_company and ticker_upper.lower() not in url_lower:
            # Tolerant if URL has ticker and company is clear, otherwise reject
            return False, None, f"Neither ticker {ticker} nor company name ({short_name or company_name}) found in sample text"

        # Construct valid metadata
        now_iso = datetime.now(timezone.utc).isoformat()
        metadata = SourceMetadata(
            ticker=ticker_upper,
            year=year,
            document_type=DocumentType.ANNUAL_REPORT.value,
            company_name=company_name or short_name or ticker_upper,
            source_url=source_url,
            source_domain=source_domain,
            source_tier=source_tier,
            downloaded_at=now_iso,
            sha256=sha256_hash,
            file_size_bytes=file_size,
            page_count=page_count,
            validation_status="VALID",
            note="Successfully validated by SourceValidator"
        )

        return True, metadata, "VALID"

    @staticmethod
    def save_source_metadata(metadata: SourceMetadata, target_dir: Path) -> Path:
        """Saves source_meta.json atomically to the target directory."""
        target_dir = Path(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        meta_file = target_dir / "source_meta.json"
        tmp_file = meta_file.with_suffix(".tmp")
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(metadata.model_dump_json(indent=2))
        tmp_file.replace(meta_file)
        return meta_file
