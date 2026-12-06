from enum import Enum
from dataclasses import dataclass, asdict
from typing import Optional, Any, Dict
import hashlib

class StatementType(str, Enum):
    ACTUAL = "actual"
    PLANNED = "planned"
    TARGET = "target"
    HISTORICAL = "historical"
    POLICY = "policy"
    UNKNOWN = "unknown"

class EvidenceStatus(str, Enum):
    REPORTED = "reported"
    EXPLICITLY_NOT_IMPLEMENTED = "explicitly_not_implemented"
    NOT_DISCLOSED = "not_disclosed"
    UNKNOWN = "unknown"
    AMBIGUOUS = "ambiguous"
    NOT_APPLICABLE = "not_applicable"

class ValidationStatus(str, Enum):
    VALIDATED = "VALIDATED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    REJECTED = "REJECTED"
    MISSING_SOURCE = "MISSING_SOURCE"

@dataclass
class NormalizedEvidenceRecord:
    report_id: str
    evidence_id: str
    indicator_id: str
    exact_quote: str
    page_index: int              # 0-based
    display_page: int            # 1-based PDF display page
    value: Optional[float] = None
    unit: Optional[str] = None
    value_year: Optional[int] = None
    statement_type: str = StatementType.UNKNOWN.value
    evidence_status: str = EvidenceStatus.UNKNOWN.value
    extraction_confidence: float = 1.0
    validation_status: str = ValidationStatus.NEEDS_REVIEW.value
    validator_version: str = "v3.0"
    source_hash: Optional[str] = None

    def __post_init__(self):
        if not self.source_hash:
            h = hashlib.sha256(f"{self.report_id}_{self.evidence_id}_{self.page_index}_{self.exact_quote}".encode('utf-8'))
            self.source_hash = h.hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
