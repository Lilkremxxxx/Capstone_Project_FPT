"""PDF Grounding Engine for retrieving, indexing, and verifying source text
and tabular citations across Vietnamese corporate annual reports.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

try:
    import pymupdf as fitz
except ImportError:
    try:
        import fitz
    except ImportError:
        fitz = None

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

from src.audit.text_matcher import TextMatcher

logger = logging.getLogger(__name__)


class PDFGroundingEngine:
    """High-performance multi-tier engine for grounding extracted claims against PDF text."""

    def __init__(self, data_root: Optional[Union[str, Path]] = None) -> None:
        self.data_root = Path(data_root) if data_root else Path("data")
        # In-memory page text cache: (ticker, year, page_num) -> text
        self._page_cache: Dict[Tuple[str, int, int], str] = {}
        # In-memory page count cache: (ticker, year) -> page_count
        self._doc_page_counts: Dict[Tuple[str, int], int] = {}

    def get_report_dir(self, ticker: str, year: int) -> Path:
        """Resolve path to data/<TICKER>/<YEAR>/ directory."""
        return self.data_root / ticker.upper() / str(year)

    def get_raw_pdf_path(self, ticker: str, year: int) -> Optional[Path]:
        """Resolve primary raw.pdf path, checking data/ and raw/ locations."""
        report_dir = self.get_report_dir(ticker, year)
        primary_pdf = report_dir / "raw.pdf"
        if primary_pdf.exists():
            return primary_pdf

        fallback_pdf = Path("raw") / "pdf" / ticker.upper() / f"{ticker.upper()}_{year}.pdf"
        if fallback_pdf.exists():
            return fallback_pdf

        return None

    def get_document_page_count(self, ticker: str, year: int) -> int:
        """Get total page count of the corporate report."""
        key = (ticker.upper(), int(year))
        if key in self._doc_page_counts:
            return self._doc_page_counts[key]

        # 1. Try checking qwen_pages directory
        report_dir = self.get_report_dir(ticker, year)
        qwen_dir = report_dir / "qwen_pages"
        if qwen_dir.exists():
            md_files = list(qwen_dir.glob("page_*.md"))
            if md_files:
                max_page = 0
                for f in md_files:
                    try:
                        num = int(f.stem.replace("page_", ""))
                        if num > max_page:
                            max_page = num
                    except ValueError:
                        pass
                if max_page > 0:
                    self._doc_page_counts[key] = max_page
                    return max_page

        # 2. Try checking raw.pdf with PyMuPDF
        pdf_path = self.get_raw_pdf_path(ticker, year)
        if pdf_path and fitz is not None:
            try:
                with fitz.open(pdf_path) as doc:
                    cnt = len(doc)
                self._doc_page_counts[key] = cnt
                return cnt
            except Exception as e:
                logger.warning(f"Error reading page count with PyMuPDF for {ticker}-{year}: {e}")

        # 3. Default fallback
        return 0

    def get_page_text(self, ticker: str, year: int, page_num: int) -> str:
        """Retrieve text for a specific 1-based page number.
        
        Priority:
        1. Pre-extracted Qwen transcription in qwen_pages/page_{page_num:03d}.md
        2. Native PyMuPDF vector text from raw.pdf
        3. pdfplumber text extraction fallback
        """
        key = (ticker.upper(), int(year), int(page_num))
        if key in self._page_cache:
            return self._page_cache[key]

        report_dir = self.get_report_dir(ticker, year)
        qwen_dir = report_dir / "qwen_pages"

        # Tier 1: Check qwen_pages/
        if qwen_dir.exists():
            # Try 3-digit padded (e.g. page_042.md)
            cand_3 = qwen_dir / f"page_{page_num:03d}.md"
            if cand_3.exists():
                text = cand_3.read_text(encoding="utf-8", errors="replace").strip()
                if text:
                    self._page_cache[key] = text
                    return text

            # Try unpadded or 2-digit padded
            cand_unpadded = qwen_dir / f"page_{page_num}.md"
            if cand_unpadded.exists():
                text = cand_unpadded.read_text(encoding="utf-8", errors="replace").strip()
                if text:
                    self._page_cache[key] = text
                    return text

        # Tier 2: PyMuPDF vector text extraction from raw.pdf
        pdf_path = self.get_raw_pdf_path(ticker, year)
        if pdf_path and fitz is not None:
            try:
                with fitz.open(pdf_path) as doc:
                    if 1 <= page_num <= len(doc):
                        page = doc[page_num - 1]  # 0-indexed in PyMuPDF
                        text = page.get_text("text", sort=True).strip()
                        if text:
                            self._page_cache[key] = text
                            return text
            except Exception as e:
                logger.warning(f"PyMuPDF failed on {ticker}-{year} p.{page_num}: {e}")

        # Tier 3: pdfplumber fallback
        if pdf_path and pdfplumber is not None:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    if 1 <= page_num <= len(pdf.pages):
                        page = pdf.pages[page_num - 1]
                        text = (page.extract_text(layout=False) or "").strip()
                        if text:
                            self._page_cache[key] = text
                            return text
            except Exception as e:
                logger.warning(f"pdfplumber failed on {ticker}-{year} p.{page_num}: {e}")

        # If completely unavailable, cache and return empty string
        self._page_cache[key] = ""
        return ""

    def verify_evidence_quote(
        self,
        ticker: str,
        year: int,
        page_num: Optional[int],
        quote: Optional[str],
        threshold: float = 75.0,
    ) -> Tuple[bool, float, str]:
        """Verify whether an evidence quote exists on the cited page.
        
        Returns:
            Tuple of (is_grounded, similarity_score, matched_excerpt)
        """
        if not quote or not quote.strip():
            return False, 0.0, "Missing evidence quote"

        # Check if the quote itself is a synthetic template injection
        if TextMatcher.is_synthetic_template(quote):
            return False, 0.0, f"Synthetic evidence placeholder detected: {quote}"

        if page_num is None or page_num <= 0:
            return False, 0.0, "Page number is missing or invalid"

        page_text = self.get_page_text(ticker, year, page_num)
        if not page_text:
            return False, 0.0, f"Could not retrieve text from page {page_num}"

        is_matched, score, excerpt = TextMatcher.find_best_match_in_text(
            query=quote,
            document_text=page_text,
            threshold=threshold,
        )

        return is_matched, score, excerpt

    def search_text_across_document(
        self,
        ticker: str,
        year: int,
        query: str,
        top_k: int = 5,
        min_threshold: float = 65.0,
        max_scan_pages: Optional[int] = None,
    ) -> List[Tuple[int, float, str]]:
        """Search for a query across all available pages of a report.
        
        Returns:
            List of (page_num, score, matched_snippet) sorted by score descending.
        """
        if not query or not query.strip():
            return []

        total_pages = self.get_document_page_count(ticker, year)
        if total_pages <= 0:
            return []

        scan_limit = min(total_pages, max_scan_pages) if max_scan_pages else total_pages
        matches: List[Tuple[int, float, str]] = []

        for p in range(1, scan_limit + 1):
            p_text = self.get_page_text(ticker, year, p)
            if not p_text:
                continue

            # Quick keyword check before full fuzzy search
            norm_q = TextMatcher.clean_text_for_comparison(query)
            q_keywords = norm_q.split()
            # If query has keywords, require at least one or two keywords present
            if len(q_keywords) >= 2:
                norm_p = TextMatcher.clean_text_for_comparison(p_text)
                overlap = sum(1 for kw in q_keywords if kw in norm_p)
                if overlap < max(1, len(q_keywords) // 2):
                    continue

            is_matched, score, snippet = TextMatcher.find_best_match_in_text(
                query=query,
                document_text=p_text,
                threshold=min_threshold,
            )

            if is_matched or score >= min_threshold:
                matches.append((p, score, snippet))

        matches.sort(key=lambda x: x[1], reverse=True)
        return matches[:top_k]

    def extract_tables_from_page(
        self,
        ticker: str,
        year: int,
        page_num: int,
    ) -> List[List[List[Optional[str]]]]:
        """Extract tabular structures from a page using pdfplumber."""
        if pdfplumber is None:
            return []

        pdf_path = self.get_raw_pdf_path(ticker, year)
        if not pdf_path or not pdf_path.exists():
            return []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                if 1 <= page_num <= len(pdf.pages):
                    page = pdf.pages[page_num - 1]
                    tables = page.extract_tables()
                    return tables or []
        except Exception as e:
            logger.warning(f"Error extracting tables on {ticker}-{year} p.{page_num}: {e}")

        return []
