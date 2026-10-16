"""Thread-safe Discrepancy Ledger manager for accumulating, filtering,
validating, and exporting audit findings in compliance with Draft-7 JSON schema.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import jsonschema

from src.audit.models import (
    AuditDiscrepancyRecord,
    AuditMatrix,
    AuditMetadata,
    AuditSummary,
    DiscrepancyType,
    FeatureGroup,
)

# Official Draft-7 JSON Schema defined in survey_schema_audit.md
AUDIT_MATRIX_JSON_SCHEMA: Dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "AuditDiscrepancyMatrix",
    "description": "Structured discrepancy and verification ledger for Vietnamese Annual Report extractions",
    "type": "object",
    "required": [
        "metadata",
        "summary_statistics",
        "discrepancies"
    ],
    "properties": {
        "metadata": {
            "type": "object",
            "required": [
                "audit_version",
                "created_at",
                "audited_reports_count",
                "total_discrepancies_count"
            ],
            "properties": {
                "audit_version": { "type": "string", "enum": ["2.0", "2.1"] },
                "created_at": { "type": "string" },
                "audited_reports_count": { "type": "integer", "minimum": 0 },
                "total_discrepancies_count": { "type": "integer", "minimum": 0 },
                "execution_mode": { "type": "string", "enum": ["STRATIFIED_SAMPLE", "FULL_UNIVERSE"] }
            }
        },
        "summary_statistics": {
            "type": "object",
            "required": [
                "by_category",
                "by_sector",
                "by_feature_group"
            ],
            "properties": {
                "by_category": {
                    "type": "object",
                    "properties": {
                        "CONFIRMED_GROUNDED": { "type": "integer" },
                        "NUMERICAL_DISCREPANCY": { "type": "integer" },
                        "EVIDENCE_MISMATCH": { "type": "integer" },
                        "UNGROUNDED_SUMMARY": { "type": "integer" },
                        "FALSE_NULL_RECOVERED": { "type": "integer" }
                    }
                },
                "by_sector": {
                    "type": "object",
                    "additionalProperties": { "type": "integer" }
                },
                "by_feature_group": {
                    "type": "object",
                    "properties": {
                        "ESG_CLIMATE": { "type": "integer" },
                        "GOVERNANCE": { "type": "integer" },
                        "HUMAN_CAPITAL": { "type": "integer" },
                        "RISK_STRATEGY": { "type": "integer" },
                        "QUALITATIVE": { "type": "integer" }
                    }
                }
            }
        },
        "discrepancies": {
            "type": "array",
            "items": {
                "$ref": "#/definitions/DiscrepancyItem"
            }
        }
    },
    "definitions": {
        "DiscrepancyItem": {
            "type": "object",
            "required": [
                "discrepancy_id",
                "ticker",
                "year",
                "sector",
                "feature_name",
                "feature_group",
                "classification",
                "extracted_value",
                "extracted_page",
                "extracted_evidence",
                "ground_truth_value",
                "ground_truth_page",
                "ground_truth_excerpt",
                "entity_scope_extracted",
                "entity_scope_ground_truth",
                "delta_description",
                "severity",
                "remediation_action"
            ],
            "properties": {
                "discrepancy_id": {
                    "type": "string",
                    "pattern": r"^DISC-[A-Z0-9]+-[0-9]{4}-[A-Za-z0-9_\-]+$"
                },
                "ticker": { "type": "string" },
                "year": { "type": "integer", "minimum": 2020, "maximum": 2026 },
                "sector": { "type": "string" },
                "feature_name": { "type": "string" },
                "feature_group": {
                    "type": "string",
                    "enum": ["ESG_CLIMATE", "GOVERNANCE", "HUMAN_CAPITAL", "RISK_STRATEGY", "QUALITATIVE"]
                },
                "classification": {
                    "type": "string",
                    "enum": [
                        "CONFIRMED_GROUNDED",
                        "NUMERICAL_DISCREPANCY",
                        "EVIDENCE_MISMATCH",
                        "UNGROUNDED_SUMMARY",
                        "FALSE_NULL_RECOVERED"
                    ]
                },
                "extracted_value": {},
                "extracted_page": { "type": ["integer", "null"] },
                "extracted_evidence": { "type": ["string", "null"] },
                "ground_truth_value": {},
                "ground_truth_page": { "type": ["integer", "null"] },
                "ground_truth_excerpt": { "type": "string" },
                "entity_scope_extracted": {
                    "type": ["string", "null"],
                    "enum": ["CONSOLIDATED", "PARENT_ONLY", "SUBSIDIARY", "MIXED", "UNCLEAR", "NOT_SPECIFIED", None]
                },
                "entity_scope_ground_truth": {
                    "type": ["string", "null"],
                    "enum": ["CONSOLIDATED", "PARENT_ONLY", "SUBSIDIARY", "MIXED", "UNCLEAR", "NOT_SPECIFIED", None]
                },
                "delta_description": { "type": "string" },
                "severity": {
                    "type": "string",
                    "enum": ["CRITICAL", "HIGH", "MEDIUM", "LOW", "NONE"]
                },
                "remediation_action": {
                    "type": "string",
                    "enum": [
                        "NO_ACTION",
                        "OVERWRITE_VALUE",
                        "UPDATE_PAGE_EVIDENCE",
                        "REVERT_TO_NULL",
                        "REWRITE_RATIONALE",
                        "RECOVER_FEATURE"
                    ]
                },
                "audited_by": { "type": "string" },
                "verified_at": { "type": "string" }
            }
        }
    }
}


class DiscrepancyLedger:
    """Thread-safe manager for audit discrepancy records."""

    def __init__(self, output_path: Optional[Union[str, Path]] = None) -> None:
        self.output_path = Path(output_path) if output_path else Path("data/audit/audit_discrepancy_matrix.json")
        self._records: List[AuditDiscrepancyRecord] = []
        self._lock = threading.RLock()
        self._audited_reports: set[tuple[str, int]] = set()

    def record_audited_report(self, ticker: str, year: int) -> None:
        """Track that a specific report has been audited."""
        with self._lock:
            self._audited_reports.add((ticker.upper(), int(year)))

    def get_audited_reports_count(self) -> int:
        """Return distinct count of audited reports."""
        with self._lock:
            if self._audited_reports:
                return len(self._audited_reports)
            # Infer from unique (ticker, year) pairs in recorded findings
            inferred = {(r.ticker, r.year) for r in self._records}
            return len(inferred)

    def add_record(self, record: Union[AuditDiscrepancyRecord, Dict[str, Any]]) -> None:
        """Add a discrepancy record in a thread-safe manner."""
        if isinstance(record, dict):
            rec = AuditDiscrepancyRecord(**record)
        else:
            rec = record
        with self._lock:
            self._records.append(rec)
            self._audited_reports.add((rec.ticker, rec.year))

    def add_records(self, records: List[Union[AuditDiscrepancyRecord, Dict[str, Any]]]) -> None:
        """Add multiple discrepancy records in a thread-safe manner."""
        with self._lock:
            for r in records:
                self.add_record(r)

    def get_records(
        self,
        ticker: Optional[str] = None,
        discrepancy_type: Optional[DiscrepancyType] = None,
        classification: Optional[DiscrepancyType] = None,
        feature_name: Optional[str] = None,
        sector: Optional[str] = None,
    ) -> List[AuditDiscrepancyRecord]:
        """Query stored records with multi-attribute filtering."""
        target_type = classification or discrepancy_type
        with self._lock:
            results = list(self._records)
            if ticker is not None:
                results = [r for r in results if r.ticker.upper() == ticker.upper()]
            if target_type is not None:
                results = [r for r in results if r.classification == target_type]
            if feature_name is not None:
                results = [r for r in results if r.feature_name == feature_name]
            if sector is not None:
                results = [r for r in results if r.sector.lower() == sector.lower()]
            return results

    def filter_records(
        self,
        ticker: Optional[str] = None,
        year: Optional[int] = None,
        discrepancy_type: Optional[DiscrepancyType] = None,
        classification: Optional[DiscrepancyType] = None,
        feature_group: Optional[FeatureGroup] = None,
        feature_name: Optional[str] = None,
        sector: Optional[str] = None,
    ) -> List[AuditDiscrepancyRecord]:
        """Flexible filter query returning matching records."""
        target_type = classification or discrepancy_type
        with self._lock:
            results = list(self._records)
            if ticker is not None:
                results = [r for r in results if r.ticker.upper() == ticker.upper()]
            if year is not None:
                results = [r for r in results if r.year == year]
            if target_type is not None:
                results = [r for r in results if r.classification == target_type]
            if feature_group is not None:
                results = [r for r in results if r.feature_group == feature_group]
            if feature_name is not None:
                results = [r for r in results if r.feature_name == feature_name]
            if sector is not None:
                results = [r for r in results if r.sector.lower() == sector.lower()]
            return results

    def clear(self) -> None:
        """Clear all stored records."""
        with self._lock:
            self._records.clear()
            self._audited_reports.clear()

    def compile_matrix(
        self,
        execution_mode: str = "STRATIFIED_SAMPLE",
        audited_reports_count: Optional[int] = None,
    ) -> AuditMatrix:
        """Compile stored records into a validated AuditMatrix model."""
        with self._lock:
            by_category: Dict[str, int] = {
                DiscrepancyType.CONFIRMED_GROUNDED.value: 0,
                DiscrepancyType.NUMERICAL_DISCREPANCY.value: 0,
                DiscrepancyType.EVIDENCE_MISMATCH.value: 0,
                DiscrepancyType.UNGROUNDED_SUMMARY.value: 0,
                DiscrepancyType.FALSE_NULL_RECOVERED.value: 0,
            }
            by_sector: Dict[str, int] = {}
            by_feature_group: Dict[str, int] = {
                FeatureGroup.ESG_CLIMATE.value: 0,
                FeatureGroup.GOVERNANCE.value: 0,
                FeatureGroup.HUMAN_CAPITAL.value: 0,
                FeatureGroup.RISK_STRATEGY.value: 0,
                FeatureGroup.QUALITATIVE.value: 0,
            }

            for rec in self._records:
                cat_key = rec.classification.value if isinstance(rec.classification, DiscrepancyType) else str(rec.classification)
                by_category[cat_key] = by_category.get(cat_key, 0) + 1

                sec_key = rec.sector or "unknown"
                by_sector[sec_key] = by_sector.get(sec_key, 0) + 1

                fg_key = rec.feature_group.value if isinstance(rec.feature_group, FeatureGroup) else str(rec.feature_group)
                by_feature_group[fg_key] = by_feature_group.get(fg_key, 0) + 1

            reports_cnt = audited_reports_count if audited_reports_count is not None else self.get_audited_reports_count()

            metadata = AuditMetadata(
                audit_version="2.0",
                created_at=datetime.now(timezone.utc).isoformat(),
                audited_reports_count=reports_cnt,
                total_discrepancies_count=len(self._records),
                execution_mode=execution_mode,
            )

            summary = AuditSummary(
                by_category=by_category,
                by_sector=by_sector,
                by_feature_group=by_feature_group,
            )

            return AuditMatrix(
                metadata=metadata,
                summary_statistics=summary,
                discrepancies=list(self._records),
            )

    def export_json(
        self,
        path: Optional[Union[str, Path]] = None,
        pretty: bool = True,
        execution_mode: str = "STRATIFIED_SAMPLE",
        audited_reports_count: Optional[int] = None,
        validate: bool = True,
    ) -> Path:
        """Serialize matrix to JSON conforming to Draft-7 schema."""
        target_path = Path(path) if path else self.output_path
        target_path.parent.mkdir(parents=True, exist_ok=True)

        matrix = self.compile_matrix(
            execution_mode=execution_mode,
            audited_reports_count=audited_reports_count,
        )
        matrix_dict = matrix.model_dump(mode="json")

        if validate:
            self.validate_schema(matrix_dict)

        indent = 2 if pretty else None
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(matrix_dict, f, ensure_ascii=False, indent=indent)

        return target_path

    def import_json(self, path: Union[str, Path]) -> None:
        """Load and parse records from an existing JSON matrix file."""
        src_path = Path(path)
        with open(src_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.validate_schema(data)
        matrix = AuditMatrix(**data)
        with self._lock:
            self._records = matrix.discrepancies
            self._audited_reports = {(r.ticker, r.year) for r in matrix.discrepancies}

    @staticmethod
    def validate_schema(data_or_path: Optional[Union[Dict[str, Any], str, Path]] = None) -> bool:
        """Validate JSON against the Draft-7 JSON schema using jsonschema validator."""
        if data_or_path is None:
            raise ValueError("No data or path provided for validation.")
        if isinstance(data_or_path, (str, Path)):
            with open(data_or_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = data_or_path

        jsonschema.validate(instance=data, schema=AUDIT_MATRIX_JSON_SCHEMA)
        return True
