"""
FinSTAR ESG v3 Feature Engineering and Preprocessing Package.
Provides 3-state boolean encoding, ratio scaling, log1p transformation,
GHG emission intensity, YoY deltas, and fold-safe train/test preprocessing.
"""

from .engineer import ESGFeatureEngineer
from .preprocessor import FoldSafeESGPreprocessor

__all__ = ["ESGFeatureEngineer", "FoldSafeESGPreprocessor"]
