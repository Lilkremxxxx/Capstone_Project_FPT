"""Bidirectional ESG Auditor for forward verification and reverse False-Null recovery
of environmental and climate disclosures across Vietnamese corporate reports.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional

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
from src.audit.text_matcher import TextMatcher

logger = logging.getLogger(__name__)


class BidirectionalESGAuditor:
    """Rigorous bidirectional inspection for environmental and climate indicators."""

    def __init__(self, grounding_engine: Optional[PDFGroundingEngine] = None) -> None:
        self.grounding = grounding_engine or PDFGroundingEngine()

    def audit_report_esg(
        self,
        ticker: str,
        year: int,
        features_data: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Perform forward verification of extracted ESG features and reverse False-Null recovery."""
        records: List[AuditDiscrepancyRecord] = []
        if not isinstance(features_data, dict):
            return records
        raw_features = features_data.get("features")
        features = raw_features if isinstance(raw_features, dict) else {}

        # Forward verification for each ESG feature
        esg_keys = [
            "scope1", "scope2", "has_ghg_inventory", "ghg_standard",
            "has_gri_standards", "sdg_count",
            "renewable_energy_share", "renewable_energy_amount"
        ]

        for feat_name in esg_keys:
            feat_obj = features.get(feat_name)
            if not isinstance(feat_obj, dict):
                feat_obj = {}
            val = feat_obj.get("value")
            page = feat_obj.get("page")
            evidence = feat_obj.get("evidence")
            reported = feat_obj.get("reported_value")
            scope_str = feat_obj.get("entity_scope")
            entity_scope = EntityScope(scope_str) if scope_str in EntityScope.__members__ else None

            if val is not None:
                record = self._verify_forward_feature(
                    ticker=ticker,
                    year=year,
                    feature_name=feat_name,
                    extracted_val=val,
                    reported_val=reported,
                    page=page,
                    evidence=evidence,
                    entity_scope=entity_scope,
                )
                if record:
                    records.append(record)

        # Reverse inspection for False-Null recovery
        recovered_records = self.reverse_inspect_sustainability_chapters(
            ticker=ticker,
            year=year,
            features=features,
        )
        records.extend(recovered_records)

        return records

    def _verify_forward_feature(
        self,
        ticker: str,
        year: int,
        feature_name: str,
        extracted_val: Any,
        reported_val: Optional[str],
        page: Optional[int],
        evidence: Optional[str],
        entity_scope: Optional[EntityScope],
    ) -> Optional[AuditDiscrepancyRecord]:
        """Verify an individual non-null extracted feature against PDF text."""
        # Check synthetic evidence template injection first
        if TextMatcher.is_synthetic_template(evidence):
            return AuditDiscrepancyRecord(
                ticker=ticker,
                year=year,
                feature_name=feature_name,
                feature_group=FeatureGroup.ESG_CLIMATE,
                classification=DiscrepancyType.EVIDENCE_MISMATCH,
                extracted_value=extracted_val,
                extracted_page=page,
                extracted_evidence=evidence,
                ground_truth_value=None,
                ground_truth_page=page,
                ground_truth_excerpt="",
                entity_scope_extracted=entity_scope,
                entity_scope_ground_truth=None,
                delta_description=f"Synthetic evidence template injected for {feature_name}: '{evidence}'",
                severity=Severity.CRITICAL,
                remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
            )

        # Specific audit logic for Scope 1 and Scope 2
        if feature_name in ("scope1", "scope2"):
            page_text = self.grounding.get_page_text(ticker, year, page) if page else ""
            is_fallacy, fallacy_expl = NumericalVerifier.is_scope_emission_fallacy(
                value=extracted_val,
                year=year,
                evidence_context=evidence or page_text,
            )
            if is_fallacy:
                return AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name=feature_name,
                    feature_group=FeatureGroup.ESG_CLIMATE,
                    classification=DiscrepancyType.NUMERICAL_DISCREPANCY,
                    extracted_value=extracted_val,
                    extracted_page=page,
                    extracted_evidence=evidence,
                    ground_truth_value=None,
                    ground_truth_page=page,
                    ground_truth_excerpt=page_text[:200] if page_text else "",
                    entity_scope_extracted=entity_scope,
                    entity_scope_ground_truth=None,
                    delta_description=f"Regex collision: {fallacy_expl}",
                    severity=Severity.CRITICAL,
                    remediation_action=RemediationAction.OVERWRITE_VALUE,
                )

        # Specific audit logic for Renewable Energy
        if feature_name in ("renewable_energy_share", "renewable_energy_amount"):
            if page:
                page_text = self.grounding.get_page_text(ticker, year, page)
                is_esg, reason = NumericalVerifier.filter_financial_vs_esg_metrics(
                    context_text=evidence or page_text,
                    metric_type=feature_name,
                    candidate_value=extracted_val,
                )
                if not is_esg:
                    return AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name=feature_name,
                        feature_group=FeatureGroup.ESG_CLIMATE,
                        classification=DiscrepancyType.EVIDENCE_MISMATCH,
                        extracted_value=extracted_val,
                        extracted_page=page,
                        extracted_evidence=evidence,
                        ground_truth_value=None,
                        ground_truth_page=page,
                        ground_truth_excerpt=page_text[:200] if page_text else "",
                        entity_scope_extracted=entity_scope,
                        entity_scope_ground_truth=None,
                        delta_description=f"Semantic context mismatch: {reason}",
                        severity=Severity.HIGH,
                        remediation_action=RemediationAction.REVERT_TO_NULL,
                    )

        # General evidence quote grounding verification
        if page and evidence:
            is_grounded, score, excerpt = self.grounding.verify_evidence_quote(
                ticker=ticker,
                year=year,
                page_num=page,
                quote=evidence,
                threshold=70.0,
            )
            if not is_grounded:
                return AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name=feature_name,
                    feature_group=FeatureGroup.ESG_CLIMATE,
                    classification=DiscrepancyType.EVIDENCE_MISMATCH,
                    extracted_value=extracted_val,
                    extracted_page=page,
                    extracted_evidence=evidence,
                    ground_truth_value=extracted_val,
                    ground_truth_page=page,
                    ground_truth_excerpt=excerpt or f"Page {page} text does not contain evidence quote",
                    entity_scope_extracted=entity_scope,
                    entity_scope_ground_truth=entity_scope,
                    delta_description=f"Evidence quote not grounded on page {page} (match score: {score:.1f})",
                    severity=Severity.HIGH,
                    remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
                )
            else:
                return AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name=feature_name,
                    feature_group=FeatureGroup.ESG_CLIMATE,
                    classification=DiscrepancyType.CONFIRMED_GROUNDED,
                    extracted_value=extracted_val,
                    extracted_page=page,
                    extracted_evidence=evidence,
                    ground_truth_value=extracted_val,
                    ground_truth_page=page,
                    ground_truth_excerpt=excerpt,
                    entity_scope_extracted=entity_scope,
                    entity_scope_ground_truth=entity_scope,
                    delta_description="Verified accurate against primary PDF text.",
                    severity=Severity.NONE,
                    remediation_action=RemediationAction.NO_ACTION,
                )

        # Missing verbatim evidence quote when page citation is provided
        if extracted_val is not None and page is not None and evidence is None:
            page_text = self.grounding.get_page_text(ticker, year, page)
            return AuditDiscrepancyRecord(
                ticker=ticker,
                year=year,
                feature_name=feature_name,
                feature_group=FeatureGroup.ESG_CLIMATE,
                classification=DiscrepancyType.EVIDENCE_MISMATCH,
                extracted_value=extracted_val,
                extracted_page=page,
                extracted_evidence=None,
                ground_truth_value=extracted_val,
                ground_truth_page=page,
                ground_truth_excerpt=page_text[:200] if page_text else "",
                entity_scope_extracted=entity_scope,
                entity_scope_ground_truth=entity_scope,
                delta_description="Missing verbatim evidence quote for extracted non-null feature",
                severity=Severity.HIGH,
                remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
            )

        # Missing page citation
        if page is None and extracted_val is not None:
            return AuditDiscrepancyRecord(
                ticker=ticker,
                year=year,
                feature_name=feature_name,
                feature_group=FeatureGroup.ESG_CLIMATE,
                classification=DiscrepancyType.EVIDENCE_MISMATCH,
                extracted_value=extracted_val,
                extracted_page=None,
                extracted_evidence=evidence,
                ground_truth_value=extracted_val,
                ground_truth_page=None,
                ground_truth_excerpt="",
                entity_scope_extracted=entity_scope,
                entity_scope_ground_truth=entity_scope,
                delta_description="Missing page citation for extracted non-null feature",
                severity=Severity.HIGH,
                remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
            )

        return None

    def reverse_inspect_sustainability_chapters(
        self,
        ticker: str,
        year: int,
        features: Optional[Dict[str, Any]] = None,
        max_scan_pages: int = 150,
    ) -> List[AuditDiscrepancyRecord]:
        """Screen sustainability sections and GRI indexes in PDF to recover False-Null misses."""
        recovered: List[AuditDiscrepancyRecord] = []
        if not isinstance(features, dict):
            features = {}

        def _get_feat_val(k: str) -> Any:
            fo = features.get(k)
            return fo.get("value") if isinstance(fo, dict) else None

        total_pages = self.grounding.get_document_page_count(ticker, year)
        if total_pages <= 0:
            return recovered

        limit = min(total_pages, max_scan_pages)

        # Flags for null targets to recover
        need_sdg = _get_feat_val("sdg_count") is None
        need_gri = _get_feat_val("has_gri_standards") is None
        need_scope1 = _get_feat_val("scope1") is None
        need_scope2 = _get_feat_val("scope2") is None

        for p in range(1, limit + 1):
            p_text = self.grounding.get_page_text(ticker, year, p)
            if not p_text:
                continue
            norm_text = p_text.lower()

            # 1. Reverse inspection for SDG count
            if need_sdg:
                sdg_patterns = [
                    r"(?:17|mười bảy)\s+mục\s+tiêu\s+phát\s+triển\s+bền\s+vững",
                    r"tham\s+chiếu\s+với\s+17\s+mục\s+tiêu",
                    r"17\s+sdgs?",
                    r"17\s+un\s+sdgs?",
                ]
                for pat in sdg_patterns:
                    m = re.search(pat, norm_text)
                    if m:
                        start = max(0, m.start() - 30)
                        end = min(len(p_text), m.end() + 70)
                        excerpt = p_text[start:end].strip()
                        recovered.append(AuditDiscrepancyRecord(
                            ticker=ticker,
                            year=year,
                            feature_name="sdg_count",
                            feature_group=FeatureGroup.ESG_CLIMATE,
                            classification=DiscrepancyType.FALSE_NULL_RECOVERED,
                            extracted_value=None,
                            extracted_page=None,
                            extracted_evidence=None,
                            ground_truth_value=17,
                            ground_truth_page=p,
                            ground_truth_excerpt=excerpt,
                            entity_scope_extracted=None,
                            entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                            delta_description=f"SDG commitment explicitly disclosed on page {p} ('{m.group(0)}') but marked NOT_DISCLOSED",
                            severity=Severity.HIGH,
                            remediation_action=RemediationAction.RECOVER_FEATURE,
                        ))
                        need_sdg = False
                        break

            # 2. Reverse inspection for GRI Standards adoption
            if need_gri:
                gri_index_patterns = [
                    r"bảng\s+chỉ\s+số\s+gri",
                    r"gri\s+content\s+index",
                    r"bộ\s+tiêu\s+chuẩn\s+gri\s+standards",
                    r"theo\s+tiêu\s+chuẩn\s+gri\s+standards",
                ]
                for pat in gri_index_patterns:
                    m = re.search(pat, norm_text)
                    if m:
                        start = max(0, m.start() - 30)
                        end = min(len(p_text), m.end() + 70)
                        excerpt = p_text[start:end].strip()
                        recovered.append(AuditDiscrepancyRecord(
                            ticker=ticker,
                            year=year,
                            feature_name="has_gri_standards",
                            feature_group=FeatureGroup.ESG_CLIMATE,
                            classification=DiscrepancyType.FALSE_NULL_RECOVERED,
                            extracted_value=None,
                            extracted_page=None,
                            extracted_evidence=None,
                            ground_truth_value=True,
                            ground_truth_page=p,
                            ground_truth_excerpt=excerpt,
                            entity_scope_extracted=None,
                            entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                            delta_description=f"Formal GRI Standards index or adoption found on page {p} but marked NOT_DISCLOSED",
                            severity=Severity.HIGH,
                            remediation_action=RemediationAction.RECOVER_FEATURE,
                        ))
                        need_gri = False
                        break

            # 3. Reverse inspection for Scope 1 / Scope 2 explicit table disclosures
            if need_scope1 or need_scope2:
                # Look for quantitative emission expressions with actual numbers > 10
                emission_pat = re.search(
                    r"(?:scope\s*1|phạm\s*vi\s*1)[^\d\n\:\;]*[:\|]?\s*([0-9\.\,]+)\s*(tấn|tco2e|tco2)",
                    norm_text
                )
                if emission_pat and need_scope1:
                    raw_num = emission_pat.group(1)
                    parsed_num = NumericalVerifier.parse_vietnamese_number(raw_num)
                    if parsed_num and parsed_num > 10 and not (2018 <= parsed_num <= 2035):
                        start = max(0, emission_pat.start() - 30)
                        end = min(len(p_text), emission_pat.end() + 50)
                        recovered.append(AuditDiscrepancyRecord(
                            ticker=ticker,
                            year=year,
                            feature_name="scope1",
                            feature_group=FeatureGroup.ESG_CLIMATE,
                            classification=DiscrepancyType.FALSE_NULL_RECOVERED,
                            extracted_value=None,
                            extracted_page=None,
                            extracted_evidence=None,
                            ground_truth_value=parsed_num,
                            ground_truth_page=p,
                            ground_truth_excerpt=p_text[start:end].strip(),
                            entity_scope_extracted=None,
                            entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                            delta_description=f"Explicit Scope 1 emission ({parsed_num} tCO2e) found on page {p} in sustainability table",
                            severity=Severity.HIGH,
                            remediation_action=RemediationAction.RECOVER_FEATURE,
                        ))
                        need_scope1 = False

            if not need_sdg and not need_gri and not need_scope1 and not need_scope2:
                break

        return recovered
