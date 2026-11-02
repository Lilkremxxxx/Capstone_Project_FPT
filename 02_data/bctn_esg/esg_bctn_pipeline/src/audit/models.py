"""Pydantic data models for audit discrepancies, classification taxonomy,
metadata, and discrepancy matrix ledger conforming strictly to the Draft-7 JSON schema.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_serializer, model_validator


class DiscrepancyType(str, Enum):
    """The 5-category discrepancy classification taxonomy."""
    CONFIRMED_GROUNDED = "CONFIRMED_GROUNDED"
    NUMERICAL_DISCREPANCY = "NUMERICAL_DISCREPANCY"
    EVIDENCE_MISMATCH = "EVIDENCE_MISMATCH"
    UNGROUNDED_SUMMARY = "UNGROUNDED_SUMMARY"
    FALSE_NULL_RECOVERED = "FALSE_NULL_RECOVERED"


class EntityScope(str, Enum):
    """Reporting boundary scope for extracted and ground truth figures."""
    CONSOLIDATED = "CONSOLIDATED"
    PARENT_ONLY = "PARENT_ONLY"
    SUBSIDIARY = "SUBSIDIARY"
    MIXED = "MIXED"
    UNCLEAR = "UNCLEAR"
    NOT_SPECIFIED = "NOT_SPECIFIED"


class FeatureGroup(str, Enum):
    """Functional cluster for corporate disclosure features."""
    ESG_CLIMATE = "ESG_CLIMATE"
    GOVERNANCE = "GOVERNANCE"
    HUMAN_CAPITAL = "HUMAN_CAPITAL"
    RISK_STRATEGY = "RISK_STRATEGY"
    QUALITATIVE = "QUALITATIVE"


class Severity(str, Enum):
    """Discrepancy impact severity rating."""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    NONE = "NONE"


class RemediationAction(str, Enum):
    """Prescribed remediation action for the discrepancy."""
    NO_ACTION = "NO_ACTION"
    OVERWRITE_VALUE = "OVERWRITE_VALUE"
    UPDATE_PAGE_EVIDENCE = "UPDATE_PAGE_EVIDENCE"
    REVERT_TO_NULL = "REVERT_TO_NULL"
    REWRITE_RATIONALE = "REWRITE_RATIONALE"
    RECOVER_FEATURE = "RECOVER_FEATURE"


FEATURE_TO_GROUP: Dict[str, FeatureGroup] = {
    # ESG / Climate
    "scope1": FeatureGroup.ESG_CLIMATE,
    "scope2": FeatureGroup.ESG_CLIMATE,
    "has_ghg_inventory": FeatureGroup.ESG_CLIMATE,
    "ghg_standard": FeatureGroup.ESG_CLIMATE,
    "has_gri_standards": FeatureGroup.ESG_CLIMATE,
    "sdg_count": FeatureGroup.ESG_CLIMATE,
    "renewable_energy_amount": FeatureGroup.ESG_CLIMATE,
    "renewable_energy_share": FeatureGroup.ESG_CLIMATE,
    # Governance
    "board_size": FeatureGroup.GOVERNANCE,
    "independent_board_ratio": FeatureGroup.GOVERNANCE,
    "female_board_ratio": FeatureGroup.GOVERNANCE,
    "board_meetings": FeatureGroup.GOVERNANCE,
    "board_attendance_rate": FeatureGroup.GOVERNANCE,
    "ceo_chair_duality": FeatureGroup.GOVERNANCE,
    "management_change": FeatureGroup.GOVERNANCE,
    "auditor_change": FeatureGroup.GOVERNANCE,
    # Human Capital
    "female_workforce_ratio": FeatureGroup.HUMAN_CAPITAL,
    "female_employee_count": FeatureGroup.HUMAN_CAPITAL,
    "training_hours_total": FeatureGroup.HUMAN_CAPITAL,
    "training_hours_per_employee": FeatureGroup.HUMAN_CAPITAL,
    "training_hours_per_emp": FeatureGroup.HUMAN_CAPITAL,
    "employee_turnover_rate": FeatureGroup.HUMAN_CAPITAL,
    "employee_growth_rate": FeatureGroup.HUMAN_CAPITAL,
    "female_management_ratio": FeatureGroup.HUMAN_CAPITAL,
    # Risk & Strategy
    "climate_risk_disclosed": FeatureGroup.RISK_STRATEGY,
    "cybersecurity_risk": FeatureGroup.RISK_STRATEGY,
    "cybersecurity_risk_disclosed": FeatureGroup.RISK_STRATEGY,
    "regulatory_risk": FeatureGroup.RISK_STRATEGY,
    "regulatory_risk_disclosed": FeatureGroup.RISK_STRATEGY,
    "digital_transformation": FeatureGroup.RISK_STRATEGY,
    "innovation_rd_focus": FeatureGroup.RISK_STRATEGY,
    "expansion_plan": FeatureGroup.RISK_STRATEGY,
    # Qualitative / Disclosure
    "esg_disclosure_count": FeatureGroup.QUALITATIVE,
    "esg_disclosure_feature_count": FeatureGroup.QUALITATIVE,
    "summary_rationale": FeatureGroup.QUALITATIVE,
    "key_risks_gaps": FeatureGroup.QUALITATIVE,
}

TICKER_TO_SECTOR: Dict[str, str] = {
    # Banking
    "VCB": "banking", "BID": "banking", "CTG": "banking", "TCB": "banking",
    "MBB": "banking", "ACB": "banking", "VPB": "banking", "HDB": "banking",
    "STB": "banking", "VIB": "banking", "SHB": "banking", "LPB": "banking",
    # Real Estate
    "VHM": "real_estate", "VIC": "real_estate", "VRE": "real_estate",
    "KDH": "real_estate", "PDR": "real_estate", "DXG": "real_estate", "KBC": "real_estate",
    # Materials / Steel
    "HPG": "materials_steel", "HSG": "materials_steel", "NKG": "materials_steel",
    # Technology / Retail
    "FPT": "technology_retail", "MWG": "technology_retail",
    "FRT": "technology_retail", "PNJ": "technology_retail",
    # Consumer Goods
    "VNM": "consumer_goods", "MSN": "consumer_goods", "SAB": "consumer_goods",
    # Energy / Oil & Gas
    "GAS": "energy_oil_gas", "PLX": "energy_oil_gas", "POW": "energy_oil_gas", "PVD": "energy_oil_gas",
    # Chemicals / Fertilizers
    "DGC": "chemicals_fertilizers", "DCM": "chemicals_fertilizers", "DPM": "chemicals_fertilizers",
    # Logistics / Transport
    "GMD": "logistics_transport", "HAH": "logistics_transport", "VJC": "logistics_transport",
    # Securities
    "SSI": "securities", "VND": "securities", "VCI": "securities",
    # Survivorship / Distressed
    "NVL": "survivorship_distressed", "HAG": "survivorship_distressed",
    "BVH": "survivorship_distressed", "SBT": "survivorship_distressed",
    "CII": "survivorship_distressed", "ITA": "survivorship_distressed",
}


class AuditDiscrepancyRecord(BaseModel):
    """Detailed discrepancy record conforming to DiscrepancyItem schema.
    
    Supports both Draft-7 JSON schema fields and PROJECT.md contract accessors.
    """
    discrepancy_id: str = Field(description="Unique identifier matching pattern ^DISC-[A-Z0-9]+-[0-9]{4}-[A-Z0-9_]+$")
    ticker: str
    year: int = Field(ge=2020, le=2026)
    sector: str
    feature_name: str
    feature_group: FeatureGroup
    classification: DiscrepancyType
    extracted_value: Any = None
    extracted_page: Optional[int] = None
    extracted_evidence: Optional[str] = None
    ground_truth_value: Any = None
    ground_truth_page: Optional[int] = None
    ground_truth_excerpt: str = ""
    entity_scope_extracted: Optional[EntityScope] = None
    entity_scope_ground_truth: Optional[EntityScope] = None
    delta_description: str = ""
    severity: Severity = Severity.NONE
    remediation_action: RemediationAction = RemediationAction.NO_ACTION
    audited_by: Optional[str] = "audit_engine"
    verified_at: Optional[str] = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @model_validator(mode="before")
    @classmethod
    def _normalize_inputs(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        d = dict(data)

        # Handle PROJECT.md field aliases
        if "discrepancy_type" in d and "classification" not in d:
            d["classification"] = d["discrepancy_type"]
        if "source_page" in d and "extracted_page" not in d:
            d["extracted_page"] = d["source_page"]
        if "excerpted_proof" in d and "ground_truth_excerpt" not in d:
            d["ground_truth_excerpt"] = d["excerpted_proof"]
        if "explanation" in d and "delta_description" not in d:
            d["delta_description"] = d["explanation"]

        ticker = str(d.get("ticker", "")).strip().upper()
        year = d.get("year", 2023)
        feature_name = str(d.get("feature_name", "")).strip()

        # Inferred sector
        if "sector" not in d or not d["sector"]:
            d["sector"] = TICKER_TO_SECTOR.get(ticker, "general")

        # Inferred feature group
        if "feature_group" not in d or not d["feature_group"]:
            d["feature_group"] = FEATURE_TO_GROUP.get(feature_name, FeatureGroup.QUALITATIVE)

        # Auto-generate discrepancy ID if not provided
        if "discrepancy_id" not in d or not d["discrepancy_id"]:
            clean_feat = re.sub(r"[^A-Z0-9_]", "_", feature_name.upper())
            d["discrepancy_id"] = f"DISC-{ticker}-{year}-{clean_feat}"

        # Default remediation based on classification
        classification = d.get("classification")
        if "remediation_action" not in d or not d["remediation_action"]:
            if classification == DiscrepancyType.CONFIRMED_GROUNDED:
                d["remediation_action"] = RemediationAction.NO_ACTION
            elif classification == DiscrepancyType.NUMERICAL_DISCREPANCY:
                d["remediation_action"] = RemediationAction.OVERWRITE_VALUE
            elif classification == DiscrepancyType.EVIDENCE_MISMATCH:
                d["remediation_action"] = RemediationAction.UPDATE_PAGE_EVIDENCE
            elif classification == DiscrepancyType.UNGROUNDED_SUMMARY:
                d["remediation_action"] = RemediationAction.REWRITE_RATIONALE
            elif classification == DiscrepancyType.FALSE_NULL_RECOVERED:
                d["remediation_action"] = RemediationAction.RECOVER_FEATURE
            else:
                d["remediation_action"] = RemediationAction.NO_ACTION

        # Default severity if not set
        if "severity" not in d or not d["severity"]:
            if classification == DiscrepancyType.CONFIRMED_GROUNDED:
                d["severity"] = Severity.NONE
            elif classification == DiscrepancyType.NUMERICAL_DISCREPANCY:
                d["severity"] = Severity.HIGH
            elif classification == DiscrepancyType.EVIDENCE_MISMATCH:
                d["severity"] = Severity.CRITICAL
            elif classification == DiscrepancyType.UNGROUNDED_SUMMARY:
                d["severity"] = Severity.HIGH
            elif classification == DiscrepancyType.FALSE_NULL_RECOVERED:
                d["severity"] = Severity.HIGH
            else:
                d["severity"] = Severity.MEDIUM

        # Default verified_at timestamp
        if "verified_at" not in d or not d["verified_at"]:
            d["verified_at"] = datetime.now(timezone.utc).isoformat()

        return d

    @field_serializer("entity_scope_extracted", "entity_scope_ground_truth", mode="plain")
    def _serialize_entity_scope(self, v: Optional[EntityScope]) -> Optional[str]:
        if v is None or v == EntityScope.NOT_SPECIFIED or v == "NOT_SPECIFIED":
            return None
        return v.value if isinstance(v, EntityScope) else str(v)

    # Compatibility properties for PROJECT.md
    @property
    def discrepancy_type(self) -> DiscrepancyType:
        return self.classification

    @property
    def source_page(self) -> Optional[int]:
        return self.extracted_page

    @property
    def excerpted_proof(self) -> str:
        return self.ground_truth_excerpt

    @property
    def explanation(self) -> str:
        return self.delta_description


class AuditMetadata(BaseModel):
    """Metadata block for the audit discrepancy matrix."""
    audit_version: str = Field(default="2.0", pattern=r"^2\.[01]$")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    audited_reports_count: int = Field(default=0, ge=0)
    total_discrepancies_count: int = Field(default=0, ge=0)
    execution_mode: str = Field(default="STRATIFIED_SAMPLE", pattern=r"^(STRATIFIED_SAMPLE|FULL_UNIVERSE)$")


class AuditSummary(BaseModel):
    """Summary statistics partitioned by category, sector, and feature group."""
    by_category: Dict[str, int] = Field(default_factory=lambda: {
        DiscrepancyType.CONFIRMED_GROUNDED.value: 0,
        DiscrepancyType.NUMERICAL_DISCREPANCY.value: 0,
        DiscrepancyType.EVIDENCE_MISMATCH.value: 0,
        DiscrepancyType.UNGROUNDED_SUMMARY.value: 0,
        DiscrepancyType.FALSE_NULL_RECOVERED.value: 0,
    })
    by_sector: Dict[str, int] = Field(default_factory=dict)
    by_feature_group: Dict[str, int] = Field(default_factory=lambda: {
        FeatureGroup.ESG_CLIMATE.value: 0,
        FeatureGroup.GOVERNANCE.value: 0,
        FeatureGroup.HUMAN_CAPITAL.value: 0,
        FeatureGroup.RISK_STRATEGY.value: 0,
        FeatureGroup.QUALITATIVE.value: 0,
    })


class AuditMatrix(BaseModel):
    """Root model for data/audit/audit_discrepancy_matrix.json conforming to Draft-7 schema."""
    metadata: AuditMetadata
    summary_statistics: AuditSummary
    discrepancies: List[AuditDiscrepancyRecord] = Field(default_factory=list)

    @property
    def records(self) -> List[AuditDiscrepancyRecord]:
        """PROJECT.md contract alias."""
        return self.discrepancies

    @property
    def summary(self) -> Dict[str, Any]:
        """PROJECT.md contract alias."""
        return self.summary_statistics.model_dump()
