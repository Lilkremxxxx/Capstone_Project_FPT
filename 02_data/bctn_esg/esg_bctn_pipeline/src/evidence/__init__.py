"""
FinSTAR ESG v3 Evidence Normalization & Semantic Validation Module.
Converts raw evidence statements into 15-attribute normalized records,
classifies statement types, validates numeric consistency, and gates quality.
"""

from .models import (
    NormalizedEvidenceRecord,
    StatementType,
    EvidenceStatus,
    ValidationStatus
)
from .semantic_classifier import SemanticClassifier
from .numeric_consistency import NumericConsistencyChecker
from .normalizer import EvidenceNormalizer

__all__ = [
    "NormalizedEvidenceRecord",
    "StatementType",
    "EvidenceStatus",
    "ValidationStatus",
    "SemanticClassifier",
    "NumericConsistencyChecker",
    "EvidenceNormalizer"
]
