from typing import Dict, Any, List, Optional
from .models import (
    NormalizedEvidenceRecord,
    StatementType,
    EvidenceStatus,
    ValidationStatus
)
from .semantic_classifier import SemanticClassifier
from .numeric_consistency import NumericConsistencyChecker

class EvidenceNormalizer:
    def __init__(self):
        self.classifier = SemanticClassifier()
        self.checker = NumericConsistencyChecker()

    def normalize_unit(self, raw_record: Dict[str, Any], sector: str = "") -> NormalizedEvidenceRecord:
        stock_id = raw_record.get("stock_id") or raw_record.get("ticker")
        fiscal_year = raw_record.get("year") or raw_record.get("fiscal_year")
        report_id = raw_record.get("report_id") or f"REP_{stock_id}_{fiscal_year}_v1"
        raw_id = raw_record.get("evidence_id") or raw_record.get("source_id") or f"{stock_id}_{fiscal_year}_ev"
        
        statement = str(raw_record.get("statement", "")).strip()
        topic = str(raw_record.get("topic", "")).strip()
        section = str(raw_record.get("section", "")).strip()
        display_page = int(raw_record.get("page", 1))
        page_index = max(0, display_page - 1)

        # 1. Map Indicator
        indicator_id = self.classifier.map_indicator(topic, section)

        # 2. Semantic Classification
        is_target = bool(raw_record.get("management_target", False))
        stmt_type = self.classifier.classify_statement_type(statement, is_target_flag=is_target)
        ev_status = self.classifier.classify_evidence_status(statement)

        # 3. Numeric Parsing & Checks
        raw_val = raw_record.get("quantitative_value")
        num_val = None
        unit = None
        if raw_val is not None and str(raw_val).strip() != "":
            num_val, unit = self.checker.parse_vietnamese_quantity(str(raw_val))
            if unit == "percent":
                unit = "%"

        # 4. Quality Gate Determination
        val_status = ValidationStatus.VALIDATED.value
        confidence = 1.0

        if not statement or len(statement) < 15:
            val_status = ValidationStatus.REJECTED.value
            confidence = 0.0
        elif num_val is not None:
            # Check ratio indicators
            if indicator_id in ["S02", "G01", "G03", "G04"]:
                valid, norm_val, reason = self.checker.validate_ratio(num_val)
                if not valid:
                    val_status = ValidationStatus.REJECTED.value
                    confidence = 0.2
                else:
                    num_val = norm_val
            # Check emission scope indicators
            elif indicator_id in ["E01"]:
                valid, norm_val, reason = self.checker.validate_emission_scope(num_val, sector=sector)
                if not valid:
                    val_status = ValidationStatus.NEEDS_REVIEW.value
                    confidence = 0.5
            # Check training hours
            elif indicator_id in ["S03"]:
                valid, norm_val, reason = self.checker.validate_training_hours(num_val)
                if not valid:
                    val_status = ValidationStatus.REJECTED.value
                    confidence = 0.1

        return NormalizedEvidenceRecord(
            report_id=report_id,
            evidence_id=str(raw_id),
            indicator_id=indicator_id,
            exact_quote=statement,
            page_index=page_index,
            display_page=display_page,
            value=num_val,
            unit=unit,
            value_year=int(fiscal_year) if fiscal_year else None,
            statement_type=stmt_type,
            evidence_status=ev_status,
            extraction_confidence=confidence,
            validation_status=val_status,
            validator_version="v3.0"
        )
