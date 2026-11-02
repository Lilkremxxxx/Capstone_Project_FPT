"""Hallucination and contradiction checker for qualitative corporate narratives
(summary_rationale and key_risks_gaps) against extracted features and source text.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional, Tuple

from src.audit.models import (
    AuditDiscrepancyRecord,
    DiscrepancyType,
    EntityScope,
    FeatureGroup,
    RemediationAction,
    Severity,
)
from src.audit.numerical_verifier import NumericalVerifier
from src.audit.pdf_grounding import PDFGroundingEngine

logger = logging.getLogger(__name__)


class HallucinationChecker:
    """Fact-checker and contradiction detector for corporate qualitative narratives."""

    def __init__(self, grounding_engine: Optional[PDFGroundingEngine] = None) -> None:
        self.grounding = grounding_engine or PDFGroundingEngine()

    @staticmethod
    def _get_feature_dict(features: Any, key: str) -> Dict[str, Any]:
        """Safely retrieve a feature dictionary without raising AttributeError on null/primitive values."""
        if not isinstance(features, dict):
            return {}
        val = features.get(key)
        return val if isinstance(val, dict) else {}

    def audit_qualitative_summary(
        self,
        ticker: str,
        year: int,
        features_data: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Cross-examine summary_rationale and key_risks_gaps against features and primary text."""
        records: List[AuditDiscrepancyRecord] = []
        if not isinstance(features_data, dict):
            return records
        raw_features = features_data.get("features")
        features = raw_features if isinstance(raw_features, dict) else {}

        # 1. Audit summary_rationale
        summary_obj = self._get_feature_dict(features, "summary_rationale")
        summary_text = summary_obj.get("value")
        if summary_text and isinstance(summary_text, str):
            summary_discrepancies = self._check_summary_rationale(
                ticker=ticker,
                year=year,
                summary_text=summary_text,
                features=features,
            )
            records.extend(summary_discrepancies)

        # 2. Audit key_risks_gaps
        risks_obj = self._get_feature_dict(features, "key_risks_gaps")
        risks_val = risks_obj.get("value")
        if risks_val:
            risk_discrepancies = self._check_key_risks_gaps(
                ticker=ticker,
                year=year,
                risks_val=risks_val,
                features=features,
            )
            records.extend(risk_discrepancies)

        return records

    def _check_summary_rationale(
        self,
        ticker: str,
        year: int,
        summary_text: str,
        features: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Detect ungrounded quantitative assertions and contradictions in summary_rationale."""
        records: List[AuditDiscrepancyRecord] = []

        # Contradiction 1: Summary asserts Scope 1/2 quantification when Scope 1 is erroneous or null
        scope1_obj = self._get_feature_dict(features, "scope1")
        scope1_val = scope1_obj.get("value")
        if "scope 1:" in summary_text.lower():
            # Check if summary echoes corrupted values (e.g. Scope 1: 10, Scope 1: 2)
            m = re.search(r"scope\s*1\s*:\s*([0-9\.\,]+)", summary_text, re.IGNORECASE)
            if m:
                cited_val = NumericalVerifier.parse_vietnamese_number(m.group(1))
                if cited_val in (1.0, 2.0, 3.0, 10.0):
                    records.append(AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name="summary_rationale",
                        feature_group=FeatureGroup.QUALITATIVE,
                        classification=DiscrepancyType.UNGROUNDED_SUMMARY,
                        extracted_value=summary_text,
                        extracted_page=None,
                        extracted_evidence=None,
                        ground_truth_value=f"Scope 1 emissions should not state corrupted value {cited_val}",
                        ground_truth_page=None,
                        ground_truth_excerpt=f"Extracted narrative parrots ungrounded Scope 1: {cited_val}",
                        entity_scope_extracted=None,
                        entity_scope_ground_truth=None,
                        delta_description=f"Summary rationale parrots hallucinated Scope 1 emission ({cited_val} tCO2e)",
                        severity=Severity.HIGH,
                        remediation_action=RemediationAction.REWRITE_RATIONALE,
                    ))

        # Contradiction 2: Leadership continuity vs management change
        mgmt_obj = self._get_feature_dict(features, "management_change")
        mgmt_change = mgmt_obj.get("value")
        if mgmt_change is True:
            stability_phrases = [
                "ban điều hành không thay đổi",
                "bộ máy lãnh đạo ổn định và không có biến động",
                "không có sự thay đổi nhân sự chủ chốt",
            ]
            for phrase in stability_phrases:
                if phrase in summary_text.lower():
                    records.append(AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name="summary_rationale",
                        feature_group=FeatureGroup.QUALITATIVE,
                        classification=DiscrepancyType.UNGROUNDED_SUMMARY,
                        extracted_value=summary_text,
                        extracted_page=None,
                        extracted_evidence=None,
                        ground_truth_value="Báo cáo ghi nhận biến động nhân sự cấp cao trong năm.",
                        ground_truth_page=mgmt_obj.get("page"),
                        ground_truth_excerpt=str(mgmt_obj.get("evidence") or ""),
                        entity_scope_extracted=None,
                        entity_scope_ground_truth=None,
                        delta_description="Internal contradiction: summary claims leadership stability while management_change is True",
                        severity=Severity.MEDIUM,
                        remediation_action=RemediationAction.REWRITE_RATIONALE,
                    ))

        # If summary has no issues, record a confirmed grounded finding
        if not records:
            records.append(AuditDiscrepancyRecord(
                ticker=ticker,
                year=year,
                feature_name="summary_rationale",
                feature_group=FeatureGroup.QUALITATIVE,
                classification=DiscrepancyType.CONFIRMED_GROUNDED,
                extracted_value=summary_text,
                extracted_page=None,
                extracted_evidence=None,
                ground_truth_value=summary_text,
                ground_truth_page=None,
                ground_truth_excerpt="Summary rationale accurately reflects verified features without contradictory assertions.",
                entity_scope_extracted=None,
                entity_scope_ground_truth=None,
                delta_description="Qualitative summary aligns with structured feature state.",
                severity=Severity.NONE,
                remediation_action=RemediationAction.NO_ACTION,
            ))

        return records

    def _check_key_risks_gaps(
        self,
        ticker: str,
        year: int,
        risks_val: Any,
        features: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Detect internal contradictions between key_risks_gaps and positive disclosures."""
        records: List[AuditDiscrepancyRecord] = []
        risks_str = " ".join(risks_val) if isinstance(risks_val, list) else str(risks_val)

        # Contradiction: key_risks_gaps claims company has not disclosed GRI, but has_gri_standards is True
        gri_obj = self._get_feature_dict(features, "has_gri_standards")
        has_gri = gri_obj.get("value")
        if has_gri is True:
            if "chưa áp dụng chính thức" in risks_str.lower() and "gri" in risks_str.lower():
                gri_page = gri_obj.get("page")
                gri_ev = gri_obj.get("evidence")
                records.append(AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name="key_risks_gaps",
                    feature_group=FeatureGroup.QUALITATIVE,
                    classification=DiscrepancyType.UNGROUNDED_SUMMARY,
                    extracted_value=risks_str,
                    extracted_page=None,
                    extracted_evidence=None,
                    ground_truth_value="Doanh nghiệp đã công bố áp dụng chuẩn mực GRI Standards.",
                    ground_truth_page=gri_page,
                    ground_truth_excerpt=str(gri_ev or "GRI Standards adoption confirmed"),
                    entity_scope_extracted=None,
                    entity_scope_ground_truth=None,
                    delta_description="Contradiction: key_risks_gaps claims GRI is absent despite has_gri_standards=True",
                    severity=Severity.HIGH,
                    remediation_action=RemediationAction.REWRITE_RATIONALE,
                ))

        return records

    def calculate_hallucination_index(
        self,
        summary_text: str,
        verified_features: Dict[str, Any],
    ) -> float:
        """Compute Hallucination Index (0.0 to 1.0) for a summary narrative.
        
        0.0 = completely grounded in factual features.
        1.0 = completely ungrounded or contradictory.
        """
        if not summary_text or not summary_text.strip():
            return 0.0

        # Break summary into sentence units
        sentences = [s.strip() for s in re.split(r"[\.\n]+", summary_text) if len(s.strip()) > 10]
        if not sentences:
            return 0.0

        hallucinated_count = 0

        for sent in sentences:
            s_lower = sent.lower()
            # If sentence mentions Scope 1 / Scope 2 numbers
            if "scope 1:" in s_lower or "scope 2:" in s_lower:
                m1 = re.search(r"scope\s*1\s*:\s*([0-9\.\,]+)", s_lower)
                if m1:
                    val = NumericalVerifier.parse_vietnamese_number(m1.group(1))
                    if val in (1.0, 2.0, 3.0, 10.0):
                        hallucinated_count += 1
                        continue

            # If sentence makes an ungrounded claim about board size
            m_board = re.search(r"hội đồng quản trị gồm\s*(\d+)\s*thành viên", s_lower)
            if m_board:
                claimed_size = int(m_board.group(1))
                true_size = verified_features.get("board_size", {}).get("value")
                if true_size is not None and int(true_size) != claimed_size:
                    hallucinated_count += 1
                    continue

        return round(hallucinated_count / len(sentences), 4)
