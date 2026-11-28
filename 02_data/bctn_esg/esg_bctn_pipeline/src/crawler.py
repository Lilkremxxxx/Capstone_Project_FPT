"""
SUB-AGENT 1 (Part A): Multi-tier Crawler for Vietnam Annual Reports (BCTN).
Discovers, downloads, and validates annual reports across:
  TIER 1: Official company IR / website
  TIER 2: HOSE / HNX / Regulator public feeds
  TIER 3: Vietstock finance documents
  TIER 4: CafeF finance documents
  TIER 5: Reliable public mirrors

Implements safe chunked download to raw.pdf.part before atomic commit to raw.pdf.
"""

from pathlib import Path
import json
import re
import time
import logging
import urllib.parse
from typing import Optional, Tuple, List, Dict, Any
import requests
from bs4 import BeautifulSoup

from src.schemas import SourceTier, PipelineStatus, SourceMetadata
from src.source_validator import SourceValidator
from src.config import load_company_aliases, load_pipeline_config

logger = logging.getLogger("bctn.crawler")


class BCTNCrawler:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        cfg = config or load_pipeline_config()
        self.user_agent = cfg.get("crawler", {}).get(
            "user_agent",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
        )
        self.timeout = cfg.get("crawler", {}).get("timeout_seconds", 30)
        self.chunk_size = cfg.get("crawler", {}).get("download_chunk_size", 65536)
        self.aliases = load_company_aliases()
        self.validator = SourceValidator(self.aliases)
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf,*/*;q=0.8",
            "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
        })

    def search_candidates(self, ticker: str, year: int) -> List[Dict[str, Any]]:
        """
        Generates candidate URLs for ticker and year across prioritized tiers.
        """
        ticker_up = ticker.upper()
        alias_info = self.aliases.get(ticker_up, {})
        domain = alias_info.get("domain", "")
        company_name = alias_info.get("name", "")
        short_name = alias_info.get("short_name", "")

        candidates = []

        # TIER 1: Known direct patterns for official IR sites
        if ticker_up == "FPT":
            fpt_direct = {
                2025: "https://fpt.com/api/media/BCTN_2025_ad403f779b.pdf",
                2024: "https://fpt.com/api/media/bao_cao_thuong_nien_fpt_2024_883024f1dd.pdf",
                2023: "https://fpt.com/api/media/bctn_fpt_2023_vn_aea384ead8.pdf",
                2022: "https://fpt.com/api/media/bctnfpt_2022_bd76320560.pdf",
                2021: "https://fpt.com/api/media/ar_fpt_2021_vn_13c179f5b4.pdf",
                2020: "https://fpt.com/api/media/bao_cao_thuong_nien_2020_512664a8e2.pdf",
            }
            if year in fpt_direct:
                candidates.append({
                    "url": fpt_direct[year],
                    "tier": SourceTier.OFFICIAL_IR.value,
                    "domain": "fpt.com"
                })

        # TIER 4: CafeF search / document repository
        # CafeF hosts millions of corporate documents including BCTN
        cafef_candidates = self._discover_from_cafef(ticker_up, year)
        candidates.extend(cafef_candidates)

        # TIER 3: Vietstock document links
        vietstock_candidates = self._discover_from_vietstock(ticker_up, year)
        candidates.extend(vietstock_candidates)

        # TIER 5 / Web Search fallback (DuckDuckGo HTML)
        search_candidates = self._search_duckduckgo_pdf(ticker_up, company_name, domain, year)
        candidates.extend(search_candidates)

        return candidates

    def _discover_from_cafef(self, ticker: str, year: int) -> List[Dict[str, Any]]:
        """Queries CafeF document endpoints for Annual Reports."""
        candidates = []
        try:
            # Query CafeF financial document listing
            url = f"https://s.cafef.vn/Ajax/BaoCaoTaiChinh.aspx?sym={ticker}&type=1&year={year}"
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200 and "application/json" in resp.headers.get("Content-Type", ""):
                data = resp.json()
                # Parse entries for BCTN / Bao cao thuong nien
                if isinstance(data, list):
                    for item in data:
                        title = item.get("Title", "").lower()
                        link = item.get("Url", "")
                        if ("thường niên" in title or "annual" in title or "bctn" in title) and str(year) in title:
                            candidates.append({
                                "url": link if link.startswith("http") else f"https://s.cafef.vn{link}",
                                "tier": SourceTier.CAFEF.value,
                                "domain": "cafef.vn"
                            })
        except Exception as e:
            logger.debug(f"CafeF discovery error for {ticker}-{year}: {e}")

        return candidates

    def _discover_from_vietstock(self, ticker: str, year: int) -> List[Dict[str, Any]]:
        """Queries Vietstock corporate documents API/pages."""
        candidates = []
        try:
            # Vietstock document URL query
            url = f"https://finance.vietstock.vn/{ticker}/tai-lieu-cong-bo.htm"
            # In headless environments, Vietstock HTML contains links
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                for a in soup.find_all("a", href=True):
                    href = a["href"]
                    text = a.get_text().lower()
                    if href.lower().endswith(".pdf") and ("thường niên" in text or "bctn" in text or "annual" in text):
                        if str(year) in text or str(year) in href:
                            full_url = href if href.startswith("http") else urllib.parse.urljoin(url, href)
                            candidates.append({
                                "url": full_url,
                                "tier": SourceTier.VIETSTOCK.value,
                                "domain": "vietstock.vn"
                            })
        except Exception as e:
            logger.debug(f"Vietstock discovery error for {ticker}-{year}: {e}")

        return candidates

    def _search_duckduckgo_pdf(self, ticker: str, company: str, domain: str, year: int) -> List[Dict[str, Any]]:
        """Searches DuckDuckGo HTML for direct PDF links to Annual Reports."""
        if year == 2026:
            return []

        candidates = []
        queries = [
            f'"{ticker}" "báo cáo thường niên {year}" filetype:pdf',
            f'"{ticker}" "annual report {year}" filetype:pdf'
        ]
        if domain:
            queries.insert(0, f'site:{domain} "báo cáo thường niên" {year} filetype:pdf')

        search_timeout = min(8, self.timeout)
        for q in queries:
            try:
                search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(q)}"
                resp = self.session.get(search_url, timeout=search_timeout)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    links = soup.find_all("a", class_="result__url") or soup.find_all("a", class_="result__snippet")
                    for a in soup.find_all("a", href=True):
                        href = a["href"]
                        # DuckDuckGo redirect format: /l/?kh=-1&uddg=ENCODED_URL
                        if "uddg=" in href:
                            parsed_url = urllib.parse.parse_qs(urllib.parse.urlparse(href).query).get("uddg", [None])[0]
                            if parsed_url and parsed_url.lower().endswith(".pdf"):
                                p_domain = urllib.parse.urlparse(parsed_url).netloc
                                tier = SourceTier.OFFICIAL_IR.value if domain and domain in p_domain else SourceTier.ALTERNATIVE_MIRROR.value
                                candidates.append({
                                    "url": parsed_url,
                                    "tier": tier,
                                    "domain": p_domain
                                })
                if candidates:
                    break
                time.sleep(1)  # Polite pause
            except Exception as e:
                logger.debug(f"Search error for query '{q}': {e}")

        return candidates

    def download_and_validate(
        self,
        candidate_url: str,
        ticker: str,
        year: int,
        target_dir: Path,
        source_domain: str = "",
        source_tier: int = SourceTier.OFFICIAL_IR.value
    ) -> Tuple[bool, Optional[SourceMetadata], str]:
        """
        Safely downloads PDF to raw.pdf.part, validates it against document criteria,
        and atomically renames it to raw.pdf if valid.
        """
        target_dir = Path(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        part_path = target_dir / "raw.pdf.part"
        final_path = target_dir / "raw.pdf"

        # Safe streaming download
        try:
            with self.session.get(candidate_url, stream=True, timeout=self.timeout) as resp:
                if resp.status_code != 200:
                    return False, None, f"HTTP status {resp.status_code}"

                with open(part_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=self.chunk_size):
                        if chunk:
                            f.write(chunk)
        except Exception as e:
            if part_path.exists():
                part_path.unlink()
            return False, None, f"Download failed: {str(e)}"

        # Validate with SourceValidator
        is_valid, metadata, reason = self.validator.validate_document(
            pdf_path=part_path,
            ticker=ticker,
            year=year,
            source_url=candidate_url,
            source_domain=source_domain or urllib.parse.urlparse(candidate_url).netloc,
            source_tier=source_tier
        )

        if is_valid and metadata is not None:
            # Atomic rename from raw.pdf.part to raw.pdf
            part_path.replace(final_path)
            self.validator.save_source_metadata(metadata, target_dir)
            logger.info(f"[{ticker}][{year}] Valid PDF downloaded and verified from {candidate_url}")
            return True, metadata, "VALID"
        else:
            # Clean up invalid part file
            if part_path.exists():
                part_path.unlink()
            logger.warning(f"[{ticker}][{year}] Candidate rejected ({reason}): {candidate_url}")
            return False, None, reason

    def crawl_report(self, ticker: str, year: int, output_dir: Path) -> Tuple[PipelineStatus, Optional[SourceMetadata], str]:
        """
        High-level crawler method for a given ticker and reporting year.
        If year == 2026, handles NOT_YET_AVAILABLE gracefully.
        """
        output_dir = Path(output_dir)
        final_pdf = output_dir / "raw.pdf"
        meta_file = output_dir / "source_meta.json"

        # Check existing valid PDF
        if final_pdf.exists() and meta_file.exists():
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                meta = SourceMetadata(**data)
                return PipelineStatus.AVAILABLE, meta, "Already downloaded and valid"
            except Exception:
                pass

        # TIER 0: Check Local Master Archive (C:\Users\MSI\Desktop\BCTN\raw)
        tier0_status, tier0_meta, tier0_msg = self._check_local_archive(ticker, year, output_dir)
        if tier0_status == PipelineStatus.AVAILABLE:
            return tier0_status, tier0_meta, tier0_msg

        candidates = self.search_candidates(ticker, year)
        if not candidates:
            if year == 2026:
                return PipelineStatus.NOT_YET_AVAILABLE, None, "2026 Annual Report not yet published"
            return PipelineStatus.NOT_FOUND, None, f"No source found for {ticker} {year}"

        for cand in candidates:
            url = cand["url"]
            tier = cand.get("tier", SourceTier.ALTERNATIVE_MIRROR.value)
            domain = cand.get("domain", "")
            success, meta, reason = self.download_and_validate(url, ticker, year, output_dir, domain, tier)
            if success:
                return PipelineStatus.AVAILABLE, meta, "Success"

        if year == 2026:
            return PipelineStatus.NOT_YET_AVAILABLE, None, "2026 Annual Report not yet published"

        return PipelineStatus.NOT_FOUND, None, f"All candidates failed validation for {ticker} {year}"

    def _check_local_archive(self, ticker: str, year: int, output_dir: Path) -> Tuple[PipelineStatus, Optional[SourceMetadata], str]:
        r"""
        TIER 0: Checks C:\Users\MSI\Desktop\BCTN\raw recursively for <TICKER>_<YEAR>.pdf.
        If found and valid, safely copies to output_dir / raw.pdf without modifying master archive.
        """
        import shutil
        from src.config import get_base_dir
        base_dir = get_base_dir()
        raw_root = base_dir / "raw"
        if not raw_root.exists():
            return PipelineStatus.NOT_FOUND, None, "Local raw root not found"

        output_dir = Path(output_dir)
        final_pdf = output_dir / "raw.pdf"
        ticker_up = ticker.upper()

        # Check local_raw_index first if present
        index_file = base_dir / "data" / "local_raw_index.json"
        candidates = []
        if index_file.exists():
            try:
                with open(index_file, "r", encoding="utf-8") as f:
                    idx = json.load(f)
                key = f"{ticker_up}_{year}"
                if key in idx:
                    candidates.append(Path(idx[key]["path"]))
            except Exception:
                pass

        if not candidates:
            # Recursive scan
            candidates = list(raw_root.rglob(f"*{ticker_up}*{year}*.pdf"))
            if not candidates:
                candidates = list(raw_root.rglob(f"*{ticker_up}*/*{year}*.pdf"))

        for cand in candidates:
            if not cand.exists():
                continue
            is_valid, metadata, reason = self.validator.validate_document(
                pdf_path=cand,
                ticker=ticker_up,
                year=year,
                source_url=str(cand),
                source_domain="local_raw_archive",
                source_tier=SourceTier.LOCAL_ARCHIVE.value
            )
            if is_valid and metadata is not None:
                output_dir.mkdir(parents=True, exist_ok=True)
                temp_pdf = output_dir / "raw.pdf.tmp"
                shutil.copy2(cand, temp_pdf)
                temp_pdf.replace(final_pdf)
                self.validator.save_source_metadata(metadata, output_dir)
                logger.info(f"[{ticker_up}][{year}] Successfully loaded from Tier 0 Local Master Archive: {cand}")
                return PipelineStatus.AVAILABLE, metadata, "Loaded from Tier 0 Local Master Archive"

        return PipelineStatus.NOT_FOUND, None, "Not found in local raw archive"
