# -*- coding: utf-8 -*-
"""Dataset writer exporting Parquet canonical tables, metadata CSV, and audit manifests."""

import os
import json
import pandas as pd
from typing import List, Dict, Any
from dataclasses import asdict
from ..models.document import ProcessedDocument, RunManifest, MissingDocumentRecord
from ..utils.logging import setup_logger

logger = setup_logger("dataset_writer")

class DatasetWriter:
    """Exports multi-format canonical datasets, metadata indices, and audit summaries."""

    def __init__(self, base_data_dir: str = "data"):
        self.processed_dir = os.path.join(base_data_dir, "processed")
        self.reports_dir = os.path.join(base_data_dir, "reports")
        os.makedirs(self.processed_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)

    def write_canonical_dataset(self, documents: List[ProcessedDocument]) -> Dict[str, str]:
        """Saves canonical Parquet and lightweight metadata CSV."""
        if not documents:
            logger.warning("No documents to write.")
            return {}

        records = [asdict(d) for d in documents]
        df = pd.DataFrame(records)

        # 1. Parquet Canonical Dataset (incremental merge)
        parquet_path = os.path.join(self.processed_dir, "quarterly_documents.parquet")
        if os.path.exists(parquet_path):
            try:
                old_df = pd.read_parquet(parquet_path)
                combined_df = pd.concat([old_df, df], ignore_index=True)
                df = combined_df.drop_duplicates(subset=["ticker", "year", "quarter", "document_type", "sha256"], keep="last")
            except Exception as e:
                raise ValueError("Cannot read version archive; refusing to overwrite existing publications.") from e
        df['is_latest_version'] = ~df.duplicated(subset=["ticker", "year", "quarter", "document_type"], keep="last")
        df.to_parquet(parquet_path, index=False)
        logger.info(f"✔ Canonical Parquet exported: {parquet_path} ({len(df)} records)")

        # 2. Metadata CSV (omitting massive text fields for clean inspection)
        meta_cols = [
            "ticker", "company_name", "exchange", "year", "quarter", "document_type",
            "is_consolidated", "industry_type", "core_coverage_score", "financial_coverage_score",
            "ocr_garbage_ratio", "quality_gate_passed", "quality_score", "status",
            "primary_source", "source_url", "source_priority",
            "sha256", "file_size_bytes", "page_count", "pdf_type", "is_ocr_used",
            "error_code", "error_message", "downloaded_at", "published_at", "published_precision",
            "publication_status", "publication_evidence"
        ]
        available_meta = [c for c in meta_cols if c in df.columns]
        meta_csv_path = os.path.join(self.processed_dir, "quarterly_documents_metadata.csv")
        df[available_meta].to_csv(meta_csv_path, index=False)
        logger.info(f"✔ Metadata CSV exported: {meta_csv_path}")

        # 3. Backward Compatibility CSV (all_stocks_quarterly_texts.csv)
        compat_rows = []
        for _, d in df.iterrows():
            text_snippet = getattr(d, "notes_text", "") or getattr(d, "full_text", "")[:4000]
            words = len(str(text_snippet).split())
            compat_rows.append({
                "ticker": d.ticker,
                "year": d.year,
                "quarter": d.quarter,
                "text": text_snippet,
                "words_count": words,
                "status": "extracted" if d.status == "EXTRACTION_SUCCESS" else "failed",
                "pdf_url": d.source_url
            })
        compat_df = pd.DataFrame(compat_rows)
        compat_csv_path = os.path.join(self.processed_dir, "all_stocks_quarterly_texts.csv")
        compat_df.to_csv(compat_csv_path, index=False)
        logger.info(f"✔ Compatibility CSV exported: {compat_csv_path}")

        return {
            "parquet": parquet_path,
            "metadata_csv": meta_csv_path,
            "compat_csv": compat_csv_path
        }

    def write_manifest(self, manifest: RunManifest) -> str:
        """Writes execution session manifest to JSON."""
        manifest_path = os.path.join(self.reports_dir, "run_manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(asdict(manifest), f, ensure_ascii=False, indent=2)
        logger.info(f"Audit Manifest saved: {manifest_path}")
        return manifest_path

    def write_missing_report(self, missing_records: List[MissingDocumentRecord]) -> str:
        """Writes list of unlocatable documents to CSV."""
        missing_path = os.path.join(self.reports_dir, "missing_documents.csv")
        df = pd.DataFrame([asdict(m) for m in missing_records])
        df.to_csv(missing_path, index=False)
        logger.info(f"Missing Documents Report saved: {missing_path} ({len(df)} missing)")
        return missing_path

    def write_coverage_report(self, documents: List[ProcessedDocument], total_tickers: int) -> str:
        """Generates statistical coverage breakdown by year and quarter."""
        cov_path = os.path.join(self.reports_dir, "coverage_report.csv")
        if not documents:
            pd.DataFrame().to_csv(cov_path, index=False)
            return cov_path

        df = pd.DataFrame([asdict(d) for d in documents])
        summary_rows = []

        for (yr, qtr), group in df.groupby(["year", "quarter"]):
            total_found = len(group)
            consolidated = sum(1 for _, r in group.iterrows() if r.get("is_consolidated"))
            ocr_used = sum(1 for _, r in group.iterrows() if r.get("is_ocr_used"))
            explanations = sum(1 for _, r in group.iterrows() if r.get("explanation_text"))

            summary_rows.append({
                "year": yr,
                "quarter": qtr,
                "ticker_universe": total_tickers,
                "documents_found": total_found,
                "consolidated_found": consolidated,
                "parent_only": total_found - consolidated,
                "explanations_found": explanations,
                "ocr_documents": ocr_used
            })

        cov_df = pd.DataFrame(summary_rows)
        cov_df.to_csv(cov_path, index=False)
        logger.info(f"Coverage Report saved: {cov_path}")
        return cov_path
