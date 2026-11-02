import json
from pathlib import Path
from typing import Dict, List, Optional, Any
import numpy as np
import pandas as pd

class FoldSafeESGPreprocessor:
    """
    Leakage-safe Preprocessor for ESG numeric features.
    Learns imputation medians, winsorization bounds, and z-score standardizers
    strictly from the training fold, and transforms val/test folds safely.
    """

    VERSION = "v3.0"

    def __init__(self, continuous_features: Optional[List[str]] = None, min_n_winsor: int = 30):
        self.continuous_features = continuous_features or []
        self.min_n_winsor = min_n_winsor  # below this many training values, 1%/99% quantiles are unstable
        self.stats: Dict[str, Dict[str, float]] = {}
        self.is_fitted = False

    def fit(self, train_df: pd.DataFrame):
        self.stats = {}
        for col in self.continuous_features:
            if col in train_df.columns:
                s = pd.to_numeric(train_df[col], errors='coerce').dropna()
                if len(s) < 2:
                    continue  # no stats: transform leaves the column unscaled and the caller must mask it
                winsor = len(s) >= self.min_n_winsor
                q01 = float(s.quantile(0.01)) if winsor else float("-inf")
                q99 = float(s.quantile(0.99)) if winsor else float("inf")
                # Winsorize on train to compute robust mean and std
                s_wins = s.clip(lower=q01, upper=q99)
                std = float(s_wins.std())
                self.stats[col] = {
                    "median": float(s.median()),
                    "q01": q01,
                    "q99": q99,
                    "mean": float(s_wins.mean()),
                    "std": std if std > 1e-6 else 1.0,
                    "n": int(len(s))
                }
        self.is_fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self.is_fitted:
            raise ValueError("FoldSafeESGPreprocessor must be fitted on training fold before transform.")

        out_df = df.copy()
        for col in self.continuous_features:
            if col in out_df.columns and col in self.stats:
                st = self.stats[col]
                s = pd.to_numeric(out_df[col], errors='coerce')
                
                # 1. Missingness mask
                out_df[f"mask_{col}"] = s.isna().astype(int)
                
                # 2. Impute with training median
                s_imp = s.fillna(st["median"])
                
                # 3. Winsorize with training bounds
                s_wins = s_imp.clip(lower=st["q01"], upper=st["q99"])
                
                # 4. Standardize with training mean and std
                s_std = (s_wins - st["mean"]) / st["std"]
                out_df[f"scaled_{col}"] = s_std.round(4)

        return out_df

    def fit_transform(self, train_df: pd.DataFrame) -> pd.DataFrame:
        self.fit(train_df)
        return self.transform(train_df)

    def save_state(self, path: Path):
        payload = {
            "version": self.VERSION,
            "continuous_features": self.continuous_features,
            "stats": self.stats
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load_state(self, path: Path):
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.continuous_features = payload.get("continuous_features", [])
        self.stats = payload.get("stats", {})
        self.is_fitted = True
