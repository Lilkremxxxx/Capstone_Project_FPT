"""
FinSTAR ESG Disclosure Rubric v1 Package.
Provides academically grounded ESG Disclosure Index scoring (0-3 scale across 18 criteria),
sector applicability matrix, coverage ratio thresholding, and provenance tracking.
References: CSI 2025 (VBCSD/VCCI), GRI Standards 2021, Heliyon 2024 (DOI: 10.1016/j.heliyon.2024.e38757).
"""

from .definitions import RUBRIC_INDICATORS, IndicatorDefinition
from .applicability import SectorApplicabilityMatrix
from .engine import ESGDisclosureScoringEngine, ScoreResult

__all__ = [
    "RUBRIC_INDICATORS",
    "IndicatorDefinition",
    "SectorApplicabilityMatrix",
    "ESGDisclosureScoringEngine",
    "ScoreResult"
]
