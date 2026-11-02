# -*- coding: utf-8 -*-
"""Quarterly financial document collection pipeline orchestrator."""

import os
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any, Optional, Tuple

from ..models.document import DocumentQuery, DocumentCandidate, ProcessedDocument, RunManifest, MissingDocumentRecord
from ..models.enums import DocumentType, PipelineStatus, SourcePriority, PeriodValidationStatus
from ..network.http_client import ResilientHttpClient
from ..pdf.validator import PdfValidator
from ..pdf.classifier import PdfClassifier
from ..pdf.extractor import HybridPdfExtractor
from ..pdf.ocr import OcrEngineFactory
from .financial_validator import FinancialCoverageValidator
from ..processing.text_normalizer import TextNormalizer
from ..processing.section_detector import SectionDetector
from ..processing.deduplicator import ContentDeduplicator
from ..storage.cache import StorageCache
from ..storage.dataset_writer import DatasetWriter
from ..sources.vietstock import VietstockSource
from ..sources.cafef import CafeFSource
from ..sources.official_exchange import OfficialExchangeSource
from ..sources.company_ir import CompanyIRSource
from ..sources.resolver import FinancialDocumentResolver
from ..utils.helpers import normalize_quarter
from ..utils.logging import setup_logger

logger = setup_logger("quarterly_pipeline")

class QuarterlyFinancialPipeline:
    """Production-grade pipeline orchestrator executing multi-source financial extraction."""

    def __init__(self, config_path: str = "config/pipeline.yaml", universe_path: str = "stocks_universe.json"):
        self.config_path = config_path
        self.universe_path = universe_path
        self.http_client = ResilientHttpClient()
        self.validator = PdfValidator()
        self.cache = StorageCache(base_data_dir="data")
        self.writer = DatasetWriter(base_data_dir="data")
        self.classifier = PdfClassifier()
        
        # Initialize OCR engine (respects OCR_ENGINE env var: defaults strictly to "gpu")
        ocr_engine_name = os.environ.get("OCR_ENGINE", "gpu")
        ocr_engine = OcrEngineFactory.create(ocr_engine_name)
        self.extractor = HybridPdfExtractor(ocr_engine=ocr_engine)
        self.section_detector = SectionDetector()

        # Initialize sources by priority
        sources = [
            OfficialExchangeSource(priority=SourcePriority.OFFICIAL_EXCHANGE, http_client=self.http_client),
            CompanyIRSource(priority=SourcePriority.COMPANY_IR, http_client=self.http_client),
            CafeFSource(priority=SourcePriority.CAFEF, http_client=self.http_client),
            VietstockSource(priority=SourcePriority.VIETSTOCK, http_client=self.http_client)
        ]
        self.resolver = FinancialDocumentResolver(sources, self.http_client, self.validator)
        self.completed_targets = self._load_completed_targets()

    def _load_completed_targets(self) -> set:
        """Loads already successfully extracted (ticker, year, quarter) tuples that passed the quality gate."""
        parquet_path = os.path.join(self.writer.processed_dir, "quarterly_documents.parquet")
        if os.path.exists(parquet_path):
            try:
                import pandas as pd
                df = pd.read_parquet(parquet_path)
                cond = (df["status"] == "EXTRACTION_SUCCESS")
                if "quality_gate_passed" in df.columns:
                    cond = cond & (df["quality_gate_passed"] == True)
                elif "balance_sheet_text" in df.columns and "income_statement_text" in df.columns and "cash_flow_text" in df.columns:
                    cond = cond & df["balance_sheet_text"].notna() & df["income_statement_text"].notna() & df["cash_flow_text"].notna()
                
                success_df = df[cond]
                return set(zip(success_df["ticker"].str.upper(), success_df["year"], success_df["quarter"]))
            except Exception:
                pass
        return set()

    def load_universe(self) -> List[Dict[str, Any]]:
        """Loads ticker universe metadata with exchange mappings."""
        if not os.path.exists(self.universe_path):
            logger.warning(f"Universe file not found at {self.universe_path}. Using fallback list.")
            return [{"ticker": "FPT", "exchange": "HOSE", "company_name": "CTCP FPT"}]

        with open(self.universe_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        symbols = []
        if "categories" in data:
            for cat in data["categories"].values():
                for s in cat.get("symbols", []):
                    symbols.append({"ticker": s, "exchange": "HOSE", "company_name": s})
        elif isinstance(data, list):
            symbols = data
        return symbols

    def process_target(self, query: DocumentQuery, force_download: bool = False, force_extract: bool = False) -> Tuple[Optional[ProcessedDocument], Optional[MissingDocumentRecord]]:
        """Executes full lifecycle for a single (ticker, year, quarter) target."""
        # Fast Skip: Check if already extracted in canonical dataset
        target_key = (query.ticker.upper(), query.year, query.quarter)
        if not force_extract and target_key in self.completed_targets:
            logger.info(f"⏭ [ALREADY EXTRACTED] Skipping {query.ticker} {query.year}-{query.quarter} (found in canonical dataset)")
            return None, None

        # Step 0: Check Local Disk Cache
        target_dir = os.path.join(self.cache.raw_pdf_dir, str(query.year), str(query.quarter), query.ticker.upper())
        pdf_bytes = None
        candidate = None
        val_res = None

        if not force_download and os.path.exists(target_dir):
            existing_files = [f for f in os.listdir(target_dir) if f.endswith(".pdf")]
            if existing_files:
                cached_file = os.path.join(target_dir, existing_files[0])
                logger.info(f"⚡ [CACHE HIT] Found existing raw PDF for {query.ticker} {query.year}-{query.quarter}: {cached_file}")
                pdf_bytes = self.cache.read_pdf(cached_file)
                if pdf_bytes:
                    val_res = self.validator.validate(pdf_bytes)
                    if val_res.is_valid:
                        candidate = DocumentCandidate(
                            ticker=query.ticker,
                            year=query.year,
                            quarter=query.quarter,
                            document_type=query.document_type,
                            source="cached_local_pdf",
                            source_url=f"file://{cached_file}",
                            priority=SourcePriority.OFFICIAL_EXCHANGE,
                            title=f"Cached {query.ticker} {query.quarter}/{query.year}"
                        )

        # Step 1: Document Resolution if not in cache
        if not pdf_bytes or not candidate or not val_res:
            candidate, pdf_bytes, val_res = self.resolver.resolve(query)

        if not candidate or not pdf_bytes:
            missing = MissingDocumentRecord(
                ticker=query.ticker,
                year=query.year,
                quarter=query.quarter,
                document_type=query.document_type.value,
                attempted_sources="official_exchange|company_ir|cafef|vietstock",
                last_error="All candidate endpoints returned 404 or invalid PDF"
            )
            return None, missing

        # Step 2: Content Hashing & Caching
        sha256 = ContentDeduplicator.compute_sha256(pdf_bytes)
        cached_pdf_path = self.cache.save_pdf(query.ticker, query.year, query.quarter, sha256, pdf_bytes)

        # Step 3: Classification
        classification = self.classifier.classify(pdf_bytes)

        # Step 4: Extraction
        ext_res = self.extractor.extract(pdf_bytes, classification)

        # Step 5: Normalization & Section Detection
        norm_full_text = TextNormalizer.clean_text(ext_res.full_text, filter_digit_walls=False)
        sections = self.section_detector.detect_sections(ext_res.pages)

        # Step 5.5: Domain-Specific Financial Information Coverage Validation
        coverage_res = FinancialCoverageValidator.validate(
            ticker=query.ticker,
            full_text=norm_full_text,
            sections=sections
        )
        logger.info(
            f"📊 [QUALITY GATE] {query.ticker} {query.year}-{query.quarter} | "
            f"Industry: {coverage_res.industry_type} | "
            f"Core Coverage: {coverage_res.core_coverage_score*100:.0f}% | "
            f"Total Coverage: {coverage_res.total_coverage_score*100:.1f}% | "
            f"Garbage Ratio: {coverage_res.ocr_garbage_ratio*100:.1f}% | "
            f"Gate: {'PASSED' if coverage_res.quality_gate_passed else 'REJECTED'}"
        )
        if not coverage_res.quality_gate_passed:
            logger.warning(f"Quality gate warnings for {query.ticker}: {'; '.join(coverage_res.failure_reasons)}")

        # Step 6: Canonical Document Assembly
        is_consolidated = (candidate.document_type == DocumentType.CONSOLIDATED)
        proc_status = PipelineStatus.EXTRACTION_SUCCESS if coverage_res.quality_gate_passed else PipelineStatus.EXTRACTION_FAILED
        err_code = None if coverage_res.quality_gate_passed else "QUALITY_GATE_FAILED"
        err_msg = None if coverage_res.quality_gate_passed else "; ".join(coverage_res.failure_reasons)

        proc_doc = ProcessedDocument(
            ticker=query.ticker,
            year=query.year,
            quarter=query.quarter,
            document_type=candidate.document_type,
            is_consolidated=is_consolidated,
            primary_source=candidate.source,
            source_url=candidate.source_url,
            source_priority=int(candidate.priority),
            source_records=[{"source": candidate.source, "url": candidate.source_url}],
            published_at=candidate.published_at.isoformat() if candidate.published_at else None,
            published_precision=candidate.published_precision,
            publication_status=candidate.publication_status,
            publication_evidence=candidate.publication_evidence,
            sha256=sha256,
            file_path=cached_pdf_path,
            file_size_bytes=len(pdf_bytes),
            page_count=val_res.page_count,
            pdf_type=classification.pdf_type,
            is_ocr_used=ext_res.is_ocr_used,
            ocr_engine="paddleocr" if ext_res.is_ocr_used else None,
            ocr_pages=ext_res.ocr_pages,
            quality_score=ext_res.metrics.quality_score,
            full_text=norm_full_text,
            balance_sheet_text=sections.get("balance_sheet"),
            income_statement_text=sections.get("income_statement"),
            cash_flow_text=sections.get("cash_flow"),
            notes_text=sections.get("notes"),
            explanation_text=sections.get("explanation"),
            period_validation_status=PeriodValidationStatus.VERIFIED if f"{query.year}" in norm_full_text else PeriodValidationStatus.METADATA_ONLY,
            status=proc_status,
            error_code=err_code,
            error_message=err_msg,
            industry_type=coverage_res.industry_type,
            financial_coverage_score=coverage_res.total_coverage_score,
            core_coverage_score=coverage_res.core_coverage_score,
            ocr_garbage_ratio=coverage_res.ocr_garbage_ratio,
            quality_gate_passed=coverage_res.quality_gate_passed,
            coverage_details_json=json.dumps(coverage_res.coverage_details, ensure_ascii=False),
            company_name=query.company_name or query.ticker,
            exchange=query.exchange or "HOSE"
        )
        if coverage_res.quality_gate_passed:
            self.completed_targets.add(target_key)
        return proc_doc, None

    def run(
        self,
        years: List[int],
        quarters: List[str],
        tickers: Optional[List[str]] = None,
        max_workers: int = 4,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """Runs batch financial statement extraction with multi-threading and audit manifests."""
        run_id = f"run_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        started_at = datetime.utcnow().isoformat()
        logger.info(f"=== Starting Pipeline Session: {run_id} ===")
        logger.info(f"Targets: Years={years}, Quarters={quarters}, Workers={max_workers}, DryRun={dry_run}")

        universe = self.load_universe()
        if tickers:
            selected_tickers = [t.upper() for t in tickers]
            universe = [u for u in universe if u["ticker"].upper() in selected_tickers]

        # Prepare task queries
        queries: List[DocumentQuery] = []
        for item in universe:
            sym = item["ticker"]
            ex = item.get("exchange", "HOSE")
            name = item.get("company_name", sym)
            for y in years:
                for q in quarters:
                    norm_q = normalize_quarter(q)
                    queries.append(DocumentQuery(sym, y, norm_q, DocumentType.CONSOLIDATED, ex, name))

        logger.info(f"Prepared total {len(queries)} query targets.")

        if dry_run:
            logger.info("[DRY RUN MODE] Simulating candidate discovery without downloading full content...")
            for q in queries[:10]:
                for s in self.resolver.sources:
                    cands = s.search_candidates(q)
                    if cands:
                        logger.info(f"  [DryRun] {q.ticker} {q.year}-{q.quarter} -> {cands[0].source}: {cands[0].source_url}")
            return {"run_id": run_id, "dry_run": True, "query_count": len(queries)}

        processed_docs: List[ProcessedDocument] = []
        missing_records: List[MissingDocumentRecord] = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_query = {executor.submit(self.process_target, q): q for q in queries}
            for future in as_completed(future_to_query):
                doc, missing = future.result()
                if doc:
                    processed_docs.append(doc)
                    # Immediate incremental persistence to avoid losing progress on unexpected interruptions
                    try:
                        self.writer.write_canonical_dataset([doc])
                    except Exception as e:
                        logger.warning(f"Incremental flush warning: {e}")
                if missing:
                    missing_records.append(missing)

        # Write datasets and audit reports
        finished_at = datetime.utcnow().isoformat()
        outputs = self.writer.write_canonical_dataset(processed_docs)
        missing_path = self.writer.write_missing_report(missing_records)
        cov_path = self.writer.write_coverage_report(processed_docs, len(universe))

        manifest = RunManifest(
            run_id=run_id,
            started_at=started_at,
            finished_at=finished_at,
            target_years=years,
            target_quarters=quarters,
            ticker_count=len(universe),
            documents_found=len(processed_docs),
            documents_missing=len(missing_records),
            ocr_documents=sum(1 for d in processed_docs if d.is_ocr_used),
            native_documents=sum(1 for d in processed_docs if not d.is_ocr_used)
        )
        manifest_path = self.writer.write_manifest(manifest)

        # Print console summary table
        print("\n" + "=" * 65)
        print(f"PIPELINE RUN SUMMARY [{run_id}]")
        print("=" * 65)
        print(f"Total Tickers Target   : {len(universe)}")
        print(f"Documents Resolved     : {len(processed_docs)}")
        print(f"Documents Missing      : {len(missing_records)}")
        print(f"Native Text Documents  : {manifest.native_documents}")
        print(f"OCR Documents Used     : {manifest.ocr_documents}")
        print(f"Canonical Dataset      : {outputs.get('parquet')}")
        print(f"Metadata Summary       : {outputs.get('metadata_csv')}")
        print(f"Coverage Report        : {cov_path}")
        print("=" * 65 + "\n")

        return {
            "run_id": run_id,
            "manifest": manifest,
            "outputs": outputs,
            "missing_report": missing_path,
            "coverage_report": cov_path
        }
