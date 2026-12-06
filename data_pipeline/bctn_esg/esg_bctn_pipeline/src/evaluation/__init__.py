"""
FinSTAR ESG v3 Comprehensive Evaluation Package.
Provides Walk-Forward time-series splits, A0-A6 ablation study matrix,
sector-constrained Placebo Permutation engine, Rubric sensitivity analysis,
and prediction & explanation metrics.
"""

from .metrics import compute_classification_metrics, compute_explanation_metrics
from .walk_forward import WalkForwardSplitter, TimeSeriesSplit
from .placebo import PlaceboPermutationEngine
from .sensitivity import RubricSensitivityAnalyzer
from .ablation import AblationSuite, AblationConfig

__all__ = [
    "compute_classification_metrics",
    "compute_explanation_metrics",
    "WalkForwardSplitter",
    "TimeSeriesSplit",
    "PlaceboPermutationEngine",
    "RubricSensitivityAnalyzer",
    "AblationSuite",
    "AblationConfig"
]
