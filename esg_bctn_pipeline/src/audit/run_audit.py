"""CLI and programmatic entry point for executing multi-agent audit runs
across stratified samples or the entire corporate annual report universe.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Union

from src.audit.bidirectional_esg import BidirectionalESGAuditor
from src.audit.discrepancy_ledger import DiscrepancyLedger
from src.audit.hallucination_checker import HallucinationChecker
from src.audit.models import (
    AuditDiscrepancyRecord,
    AuditMatrix,
    DiscrepancyType,
    EntityScope,
    FeatureGroup,
    RemediationAction,
    Severity,
    TICKER_TO_SECTOR,
)
from src.audit.numerical_verifier import NumericalVerifier
from src.audit.pdf_grounding import PDFGroundingEngine
from src.audit.report_generator import ReportGenerator
from src.audit.text_matcher import TextMatcher

logger = logging.getLogger(__name__)

# Canonical 40 Stratified Sample Reports across VN30 and 5 core industry sectors
STRATIFIED_SAMPLE_REPORTS: List[tuple[str, int]] = [
    # Banking (12)
    ("VCB", 2023), ("VCB", 2022),
    ("BID", 2023), ("BID", 2022),
    ("TCB", 2023), ("TCB", 2022),
    ("MBB", 2023), ("MBB", 2022),
    ("VIB", 2023), ("VIB", 2022),
    ("VPB", 2023), ("VPB", 2022),
    # Materials / Steel (4) - captures HPG 2021 board size
    ("HPG", 2022), ("HPG", 2021),
    ("NKG", 2023), ("NKG", 2022),
    # Chemicals / Fertilizers (2)
    ("DGC", 2023), ("DGC", 2022),
    # Energy / Oil & Gas (6)
    ("GAS", 2023), ("GAS", 2022),
    ("POW", 2023), ("POW", 2022),
    ("PVD", 2023), ("PVD", 2022),
    # Technology / Retail (7) - captures FPT 2021 SDGs
    ("FPT", 2023), ("FPT", 2022), ("FPT", 2021),
    ("MWG", 2023), ("MWG", 2022),
    ("FRT", 2023), ("FRT", 2022),
    # Real Estate (7) - captures VHM 2022 Scope 1 fallacy
    ("VHM", 2023), ("VHM", 2022), ("VHM", 2021),
    ("VIC", 2023), ("VIC", 2022),
    ("KDH", 2023), ("KDH", 2022),
    # Survivorship / Distressed (2)
    ("ITA", 2023), ("ITA", 2022),
]


class AuditRunner:
    """Master orchestrator for running verification workflows across reports."""

    def __init__(
        self,
        data_root: Optional[Union[str, Path]] = None,
        output_matrix_path: Optional[Union[str, Path]] = None,
        output_report_path: Optional[Union[str, Path]] = None,
    ) -> None:
        self.data_root = Path(data_root) if data_root else Path("data")
        self.output_matrix_path = (
            Path(output_matrix_path)
            if output_matrix_path
            else Path("data/audit/audit_discrepancy_matrix.json")
        )
        self.output_report_path = (
            Path(output_report_path)
            if output_report_path
            else Path("data/audit/AUDIT_REPORT.md")
        )
        self.grounding = PDFGroundingEngine(data_root=self.data_root)
        self.esg_auditor = BidirectionalESGAuditor(grounding_engine=self.grounding)
        self.hallucination_checker = HallucinationChecker(grounding_engine=self.grounding)
        self.ledger = DiscrepancyLedger(output_path=self.output_matrix_path)

    def load_universe_symbols(self) -> List[str]:
        """Load list of 48 universe symbols from Universe.json."""
        univ_path = Path("Universe.json")
        if univ_path.exists():
            with open(univ_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("symbols_list", list(TICKER_TO_SECTOR.keys()))
        return list(TICKER_TO_SECTOR.keys())

    def audit_single_report(
        self,
        ticker: str,
        year: int,
    ) -> List[AuditDiscrepancyRecord]:
        """Audit a single corporate annual report across all domains."""
        records: List[AuditDiscrepancyRecord] = []
        features_file = self.data_root / ticker.upper() / str(year) / "features_v2.json"

        if not features_file.exists():
            return records

        try:
            with open(features_file, "r", encoding="utf-8") as f:
                features_data = json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load {features_file}: {e}")
            return records

        meta = features_data.get("metadata", {})
        if meta.get("source_status") != "VALID":
            return records

        features = features_data.get("features", {})
        self.ledger.record_audited_report(ticker, year)

        # 1. ESG Bidirectional Audit
        esg_records = self.esg_auditor.audit_report_esg(
            ticker=ticker,
            year=year,
            features_data=features_data,
        )
        records.extend(esg_records)

        # 2. Governance Audit
        gov_records = self._audit_governance(ticker, year, features)
        records.extend(gov_records)

        # 3. Human Capital Audit
        hc_records = self._audit_human_capital(ticker, year, features)
        records.extend(hc_records)

        # 4. Risk & Strategy Audit
        risk_records = self._audit_risk_strategy(ticker, year, features)
        records.extend(risk_records)

        # 5. Strategy & Qualitative Hallucination Audit
        qual_records = self.hallucination_checker.audit_qualitative_summary(
            ticker=ticker,
            year=year,
            features_data=features_data,
        )
        records.extend(qual_records)

        # Add to ledger
        self.ledger.add_records(records)
        return records

    @staticmethod
    def _get_feature_dict(features: Any, key: str) -> Dict[str, Any]:
        """Safely retrieve a feature dictionary without raising AttributeError on null/primitive values."""
        if not isinstance(features, dict):
            return {}
        val = features.get(key)
        return val if isinstance(val, dict) else {}

    def _reverse_inspect_board_size(self, ticker: str, year: int) -> Optional[AuditDiscrepancyRecord]:
        """Scan governance roster chapters (pages 20-90) to recover false-null board_size omissions."""
        total_pages = self.grounding.get_document_page_count(ticker, year)
        if total_pages <= 0:
            return None

        scan_end = min(total_pages, 90)
        member_role_pat = re.compile(
            r"^\s*(?:Chủ tịch HĐQT|Phó Chủ tịch HĐQT|Thành viên HĐQT|Chủ tịch Hội đồng Quản trị|Phó Chủ tịch Hội đồng Quản trị|Thành viên Hội đồng Quản trị)(?:,\s*Tổng [Gg]iám đốc)?\s*$",
            re.IGNORECASE,
        )

        for p in range(20, scan_end + 1):
            p_text = self.grounding.get_page_text(ticker, year, p)
            if not p_text:
                continue
            norm = p_text.upper()

            # 1. Check explicit count statement
            m = re.search(r"(?:HỘI ĐỒNG QUẢN TRỊ|HĐQT)\s*(?:NHIỆM KỲ [^\n]+)?\s*GỒM\s*(\d+)\s*THÀNH VIÊN", norm)
            if m:
                count = int(m.group(1))
                if 3 <= count <= 25:
                    return AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name="board_size",
                        feature_group=FeatureGroup.GOVERNANCE,
                        classification=DiscrepancyType.FALSE_NULL_RECOVERED,
                        extracted_value=None,
                        extracted_page=None,
                        extracted_evidence=None,
                        ground_truth_value=count,
                        ground_truth_page=p,
                        ground_truth_excerpt=p_text[max(0, m.start() - 20) : min(len(p_text), m.end() + 100)].strip(),
                        entity_scope_extracted=EntityScope.PARENT_ONLY,
                        entity_scope_ground_truth=EntityScope.PARENT_ONLY,
                        delta_description=f"Recovered board_size = {count} from governance section on page {p}",
                        severity=Severity.HIGH,
                        remediation_action=RemediationAction.OVERWRITE_VALUE,
                    )

            # 2. Check roster title: "DANH SÁCH THÀNH VIÊN HĐQT"
            if "DANH SÁCH THÀNH VIÊN HĐQT" in norm or "DANH SÁCH THÀNH VIÊN HỘI ĐỒNG QUẢN TRỊ" in norm:
                members_on_p = [l.strip() for l in p_text.split("\n") if member_role_pat.match(l)]
                if not members_on_p:
                    # Table of contents or section divider; skip to page with actual member profiles
                    continue

                members_found = list(members_on_p)
                for next_p in range(p + 1, min(p + 4, scan_end + 1)):
                    next_text = self.grounding.get_page_text(ticker, year, next_p)
                    next_matches = [l.strip() for l in next_text.split("\n") if member_role_pat.match(l)]
                    if next_matches:
                        members_found.extend(next_matches)
                    else:
                        break

                if 3 <= len(members_found) <= 25:
                    count = len(members_found)
                    return AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name="board_size",
                        feature_group=FeatureGroup.GOVERNANCE,
                        classification=DiscrepancyType.FALSE_NULL_RECOVERED,
                        extracted_value=None,
                        extracted_page=None,
                        extracted_evidence=None,
                        ground_truth_value=count,
                        ground_truth_page=p,
                        ground_truth_excerpt=p_text[:200].strip(),
                        entity_scope_extracted=EntityScope.PARENT_ONLY,
                        entity_scope_ground_truth=EntityScope.PARENT_ONLY,
                        delta_description=f"Recovered board_size = {count} from governance roster on page {p}",
                        severity=Severity.HIGH,
                        remediation_action=RemediationAction.OVERWRITE_VALUE,
                    )

        return None

    def _audit_governance(
        self,
        ticker: str,
        year: int,
        features: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Audit corporate governance metrics (board size, duality, committee)."""
        records: List[AuditDiscrepancyRecord] = []

        # Audit board_size
        bs_obj = self._get_feature_dict(features, "board_size")
        bs_val = bs_obj.get("value")
        bs_page = bs_obj.get("page")
        bs_ev = bs_obj.get("evidence")

        if bs_val is None:
            # Reverse inspection scanning governance roster pages (pp. 20-90)
            recovered_bs = self._reverse_inspect_board_size(ticker, year)
            if recovered_bs:
                records.append(recovered_bs)
        elif bs_val is not None:
            if TextMatcher.is_synthetic_template(bs_ev):
                records.append(AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name="board_size",
                    feature_group=FeatureGroup.GOVERNANCE,
                    classification=DiscrepancyType.EVIDENCE_MISMATCH,
                    extracted_value=bs_val,
                    extracted_page=bs_page,
                    extracted_evidence=bs_ev,
                    ground_truth_value=bs_val,
                    ground_truth_page=bs_page,
                    ground_truth_excerpt="",
                    entity_scope_extracted=EntityScope.PARENT_ONLY,
                    entity_scope_ground_truth=EntityScope.PARENT_ONLY,
                    delta_description=f"Synthetic template injected for board_size: '{bs_ev}'",
                    severity=Severity.HIGH,
                    remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
                ))
            elif bs_page and bs_ev:
                is_grounded, score, excerpt = self.grounding.verify_evidence_quote(
                    ticker=ticker,
                    year=year,
                    page_num=bs_page,
                    quote=bs_ev,
                    threshold=70.0,
                )
                if is_grounded:
                    records.append(AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name="board_size",
                        feature_group=FeatureGroup.GOVERNANCE,
                        classification=DiscrepancyType.CONFIRMED_GROUNDED,
                        extracted_value=bs_val,
                        extracted_page=bs_page,
                        extracted_evidence=bs_ev,
                        ground_truth_value=bs_val,
                        ground_truth_page=bs_page,
                        ground_truth_excerpt=excerpt,
                        entity_scope_extracted=EntityScope.PARENT_ONLY,
                        entity_scope_ground_truth=EntityScope.PARENT_ONLY,
                        delta_description="Verified board size against primary PDF roster.",
                        severity=Severity.NONE,
                        remediation_action=RemediationAction.NO_ACTION,
                    ))

        # Audit ceo_chair_duality (100% missing page defect)
        duality_obj = self._get_feature_dict(features, "ceo_chair_duality")
        duality_val = duality_obj.get("value")
        duality_page = duality_obj.get("page")
        duality_ev = duality_obj.get("evidence")

        if duality_val is not None and duality_page is None:
            records.append(AuditDiscrepancyRecord(
                ticker=ticker,
                year=year,
                feature_name="ceo_chair_duality",
                feature_group=FeatureGroup.GOVERNANCE,
                classification=DiscrepancyType.EVIDENCE_MISMATCH,
                extracted_value=duality_val,
                extracted_page=None,
                extracted_evidence=duality_ev,
                ground_truth_value=duality_val,
                ground_truth_page=None,
                ground_truth_excerpt="",
                entity_scope_extracted=None,
                entity_scope_ground_truth=None,
                delta_description="CEO-Chair duality was defaulted with page=null without report verification",
                severity=Severity.MEDIUM,
                remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
            ))

        return records

    def _audit_human_capital(
        self,
        ticker: str,
        year: int,
        features: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Audit workforce metrics (female ratio, training hours, turnover)."""
        records: List[AuditDiscrepancyRecord] = []

        # Audit female_workforce_ratio
        fw_obj = self._get_feature_dict(features, "female_workforce_ratio")
        fw_val = fw_obj.get("value")
        fw_rep = fw_obj.get("reported_value")
        fw_page = fw_obj.get("page")
        fw_ev = fw_obj.get("evidence")

        if fw_val is not None:
            # Check decimal comma parsing error (e.g. 37,4% -> 374%)
            is_err, true_val = NumericalVerifier.detect_decimal_comma_error(fw_val, fw_rep or fw_ev)
            if is_err and true_val is not None:
                records.append(AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name="female_workforce_ratio",
                    feature_group=FeatureGroup.HUMAN_CAPITAL,
                    classification=DiscrepancyType.NUMERICAL_DISCREPANCY,
                    extracted_value=fw_val,
                    extracted_page=fw_page,
                    extracted_evidence=fw_ev,
                    ground_truth_value=true_val,
                    ground_truth_page=fw_page,
                    ground_truth_excerpt=str(fw_ev or fw_rep),
                    entity_scope_extracted=EntityScope.CONSOLIDATED,
                    entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                    delta_description=f"Vietnamese decimal comma '{fw_rep}' parsed as integer {fw_val}%; true value is {true_val}%",
                    severity=Severity.HIGH,
                    remediation_action=RemediationAction.OVERWRITE_VALUE,
                ))
            elif fw_page and fw_ev:
                is_grounded, score, excerpt = self.grounding.verify_evidence_quote(
                    ticker=ticker,
                    year=year,
                    page_num=fw_page,
                    quote=fw_ev,
                )
                if is_grounded:
                    records.append(AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name="female_workforce_ratio",
                        feature_group=FeatureGroup.HUMAN_CAPITAL,
                        classification=DiscrepancyType.CONFIRMED_GROUNDED,
                        extracted_value=fw_val,
                        extracted_page=fw_page,
                        extracted_evidence=fw_ev,
                        ground_truth_value=fw_val,
                        ground_truth_page=fw_page,
                        ground_truth_excerpt=excerpt,
                        entity_scope_extracted=EntityScope.CONSOLIDATED,
                        entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                        delta_description="Verified female workforce ratio against primary PDF text.",
                        severity=Severity.NONE,
                        remediation_action=RemediationAction.NO_ACTION,
                    ))

        # Audit training_hours_total
        tr_obj = self._get_feature_dict(features, "training_hours_total")
        tr_val = tr_obj.get("value")
        tr_page = tr_obj.get("page")
        tr_ev = tr_obj.get("evidence")

        if tr_val is not None:
            # Check 1 billion hours VND confusion (PDR 2020)
            if tr_val >= 100_000_000:
                records.append(AuditDiscrepancyRecord(
                    ticker=ticker,
                    year=year,
                    feature_name="training_hours_total",
                    feature_group=FeatureGroup.HUMAN_CAPITAL,
                    classification=DiscrepancyType.NUMERICAL_DISCREPANCY,
                    extracted_value=tr_val,
                    extracted_page=tr_page,
                    extracted_evidence=tr_ev,
                    ground_truth_value=None,
                    ground_truth_page=tr_page,
                    ground_truth_excerpt=str(tr_ev or ""),
                    entity_scope_extracted=EntityScope.CONSOLIDATED,
                    entity_scope_ground_truth=None,
                    delta_description=f"Training budget in VND ({tr_val:,.0f} VND) was misclassified as training hours",
                    severity=Severity.HIGH,
                    remediation_action=RemediationAction.REVERT_TO_NULL,
                ))

        return records

    def _audit_risk_strategy(
        self,
        ticker: str,
        year: int,
        features: Dict[str, Any],
    ) -> List[AuditDiscrepancyRecord]:
        """Audit risk and strategic disclosure features."""
        records: List[AuditDiscrepancyRecord] = []
        risk_keys = [
            "climate_risk_disclosed",
            "cybersecurity_risk_disclosed",
            "regulatory_risk_disclosed",
            "digital_transformation",
            "expansion_plan",
        ]
        for key in risk_keys:
            feat_obj = self._get_feature_dict(features, key)
            val = feat_obj.get("value")
            page = feat_obj.get("page")
            ev = feat_obj.get("evidence")

            if val is not None and page is not None and ev:
                if TextMatcher.is_synthetic_template(ev):
                    records.append(AuditDiscrepancyRecord(
                        ticker=ticker,
                        year=year,
                        feature_name=key,
                        feature_group=FeatureGroup.RISK_STRATEGY,
                        classification=DiscrepancyType.EVIDENCE_MISMATCH,
                        extracted_value=val,
                        extracted_page=page,
                        extracted_evidence=ev,
                        ground_truth_value=val,
                        ground_truth_page=page,
                        ground_truth_excerpt="",
                        entity_scope_extracted=EntityScope.CONSOLIDATED,
                        entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                        delta_description=f"Synthetic evidence template injected for {key}: '{ev}'",
                        severity=Severity.HIGH,
                        remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
                    ))
                else:
                    is_grounded, score, excerpt = self.grounding.verify_evidence_quote(
                        ticker=ticker,
                        year=year,
                        page_num=page,
                        quote=ev,
                        threshold=70.0,
                    )
                    if is_grounded:
                        records.append(AuditDiscrepancyRecord(
                            ticker=ticker,
                            year=year,
                            feature_name=key,
                            feature_group=FeatureGroup.RISK_STRATEGY,
                            classification=DiscrepancyType.CONFIRMED_GROUNDED,
                            extracted_value=val,
                            extracted_page=page,
                            extracted_evidence=ev,
                            ground_truth_value=val,
                            ground_truth_page=page,
                            ground_truth_excerpt=excerpt,
                            entity_scope_extracted=EntityScope.CONSOLIDATED,
                            entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                            delta_description=f"Verified {key} against primary PDF text.",
                            severity=Severity.NONE,
                            remediation_action=RemediationAction.NO_ACTION,
                        ))
                    else:
                        records.append(AuditDiscrepancyRecord(
                            ticker=ticker,
                            year=year,
                            feature_name=key,
                            feature_group=FeatureGroup.RISK_STRATEGY,
                            classification=DiscrepancyType.EVIDENCE_MISMATCH,
                            extracted_value=val,
                            extracted_page=page,
                            extracted_evidence=ev,
                            ground_truth_value=val,
                            ground_truth_page=page,
                            ground_truth_excerpt=excerpt or f"Page {page} text does not match evidence quote",
                            entity_scope_extracted=EntityScope.CONSOLIDATED,
                            entity_scope_ground_truth=EntityScope.CONSOLIDATED,
                            delta_description=f"Evidence quote for {key} not grounded on page {page} (score {score:.1f})",
                            severity=Severity.MEDIUM,
                            remediation_action=RemediationAction.UPDATE_PAGE_EVIDENCE,
                        ))
        return records

    def run(
        self,
        tickers: Optional[List[str]] = None,
        years: Optional[List[int]] = None,
        max_reports: Optional[int] = None,
        execution_mode: str = "STRATIFIED_SAMPLE",
    ) -> AuditMatrix:
        """Execute audit workflow across specified or discovered reports."""
        self.ledger.clear()
        reports_audited = 0

        if tickers is not None:
            target_tickers = tickers
            target_years = years or [2022, 2023, 2021, 2024, 2020]
            for y in target_years:
                for t in target_tickers:
                    if max_reports and reports_audited >= max_reports:
                        break
                    report_pdf = self.grounding.get_raw_pdf_path(t, y)
                    features_file = self.data_root / t.upper() / str(y) / "features_v2.json"
                    if not report_pdf or not features_file.exists():
                        continue
                    self.audit_single_report(ticker=t, year=y)
                    reports_audited += 1
                if max_reports and reports_audited >= max_reports:
                    break

        elif execution_mode == "STRATIFIED_SAMPLE":
            limit = max_reports or len(STRATIFIED_SAMPLE_REPORTS)
            for t, y in STRATIFIED_SAMPLE_REPORTS[:limit]:
                report_pdf = self.grounding.get_raw_pdf_path(t, y)
                features_file = self.data_root / t.upper() / str(y) / "features_v2.json"
                if not report_pdf or not features_file.exists():
                    continue
                self.audit_single_report(ticker=t, year=y)
                reports_audited += 1

        else:
            target_tickers = self.load_universe_symbols()
            target_years = years or [2020, 2021, 2022, 2023, 2024, 2025]
            for y in target_years:
                for t in target_tickers:
                    if max_reports and reports_audited >= max_reports:
                        break
                    report_pdf = self.grounding.get_raw_pdf_path(t, y)
                    features_file = self.data_root / t.upper() / str(y) / "features_v2.json"
                    if not report_pdf or not features_file.exists():
                        continue
                    try:
                        with open(features_file, "r", encoding="utf-8") as f:
                            meta = json.load(f).get("metadata", {})
                        if meta.get("source_status") != "VALID":
                            continue
                    except Exception:
                        continue
                    self.audit_single_report(ticker=t, year=y)
                    reports_audited += 1
                if max_reports and reports_audited >= max_reports:
                    break

        # Compile and export
        matrix = self.ledger.compile_matrix(
            execution_mode=execution_mode,
            audited_reports_count=reports_audited,
        )
        self.ledger.export_json(
            path=self.output_matrix_path,
            execution_mode=execution_mode,
            audited_reports_count=reports_audited,
        )
        ReportGenerator.generate_markdown_report(matrix=matrix, output_path=self.output_report_path)

        return matrix


def main() -> None:
    """CLI entry point for running audit."""
    parser = argparse.ArgumentParser(description="Multi-Agent Audit and Bidirectional ESG Verification CLI")
    parser.add_argument("--mode", choices=["sample", "universe", "ticker"], default="sample")
    parser.add_argument("--tickers", type=str, help="Comma-separated list of tickers")
    parser.add_argument("--years", type=str, help="Comma-separated list of years")
    parser.add_argument("--sample-size", type=int, default=40)
    parser.add_argument("--output-matrix", type=str, default="data/audit/audit_discrepancy_matrix.json")
    parser.add_argument("--output-report", type=str, default="data/audit/AUDIT_REPORT.md")

    args = parser.parse_args()

    runner = AuditRunner(
        output_matrix_path=args.output_matrix,
        output_report_path=args.output_report,
    )

    tickers_list = [t.strip().upper() for t in args.tickers.split(",")] if args.tickers else None
    years_list = [int(y.strip()) for y in args.years.split(",")] if args.years else None

    if args.mode == "sample":
        matrix = runner.run(
            tickers=tickers_list,
            years=years_list,
            max_reports=args.sample_size,
            execution_mode="STRATIFIED_SAMPLE",
        )
    else:
        matrix = runner.run(
            tickers=tickers_list,
            years=years_list,
            execution_mode="FULL_UNIVERSE",
        )

    print(f"Audit completed: {len(matrix.discrepancies)} findings across {matrix.metadata.audited_reports_count} reports.")
    print(f"Exported matrix: {args.output_matrix}")
    print(f"Exported report: {args.output_report}")


if __name__ == "__main__":
    main()
