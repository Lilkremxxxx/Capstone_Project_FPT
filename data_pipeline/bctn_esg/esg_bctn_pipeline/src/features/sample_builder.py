"""
v3.2 official ESG sample builder.

(stock_id, prediction_date) -> latest report with effective_session <= prediction_date (STRICT = verified
publication only; ESTIMATED_SENSITIVITY only with allow_estimated=True) -> raw E/S/G/META features + masks.
No available report -> explicit missing-report state (report_available=0, masks=1, Boolean states=-1).
"""
from typing import Dict, List

import numpy as np
import pandas as pd

from src.features.preprocessor import FoldSafeESGPreprocessor
from src.features.v3_2_features import CONTINUOUS, OPTIONAL, TOKENS
from src.pit.as_of_join import PITAsOfJoinEngine
from src.pit.report_registry import ESGReportRegistry

FEATURE_COLS = [c for t in TOKENS.values() for c in t if c not in ("report_available", "report_age_years")] \
    + [c for t in OPTIONAL.values() for c in t]


def missing_report_values() -> Dict[str, float]:
    values = {}
    for c in FEATURE_COLS:
        if c.startswith("mask_"):
            values[c] = 1
        elif c.startswith("state_"):
            values[c] = -1
        else:
            values[c] = np.nan
    return values


def build_daily(samples: pd.DataFrame, features: pd.DataFrame, registry_path, allow_estimated: bool = False) -> pd.DataFrame:
    """samples: sample_id, stock_id, date, label_end_date. Returns one row per sample, unscaled."""
    reg = ESGReportRegistry()
    reg.load_from_parquet(registry_path, allow_estimated=allow_estimated)
    engine = PITAsOfJoinEngine(reg)
    feats = features.set_index("report_id")[FEATURE_COLS].to_dict(orient="index")
    missing = missing_report_values()
    rows = []
    for s in samples.itertuples(index=False):
        rep = engine.get_latest_available_report(s.stock_id, s.date)
        base = {"sample_id": s.sample_id, "stock_id": s.stock_id, "prediction_date": s.date,
                "label_end_date": s.label_end_date}
        if rep is None:
            rows.append({**base, "report_id": None, "fiscal_year": None, "effective_session": None,
                         "report_available": 0, "report_age_days": np.nan, "pit_mode_used": None, **missing})
        else:
            rows.append({**base, "report_id": rep.report_id, "fiscal_year": rep.fiscal_year,
                         "effective_session": rep.effective_session, "report_available": 1,
                         "report_age_days": (s.date - rep.effective_session).days,
                         "pit_mode_used": "ESTIMATED" if rep.publication_status == "ESTIMATED_LEGAL_DEADLINE" else "VERIFIED",
                         **feats[rep.report_id]})
    out = pd.DataFrame(rows)
    out["report_age_years"] = out["report_age_days"] / 365.25
    return out


def fit_fold_preprocessor(daily_train: pd.DataFrame, features: pd.DataFrame) -> FoldSafeESGPreprocessor:
    """Fit on UNIQUE report-level rows available to training samples (not on duplicated daily rows)."""
    train_reports = daily_train.loc[daily_train["report_available"] == 1, "report_id"].unique()
    return FoldSafeESGPreprocessor(list(CONTINUOUS), min_n_winsor=30).fit(
        features[features["report_id"].isin(train_reports)])


def transform_model_ready(daily: pd.DataFrame, prep: FoldSafeESGPreprocessor) -> pd.DataFrame:
    """Scaled token inputs. Missing continuous -> 0 with mask 1; features unfitted in this fold -> 0, mask 1."""
    out = daily[["sample_id", "stock_id", "prediction_date", "report_id", "report_available"]].copy()
    out["report_age_years"] = daily["report_age_years"].fillna(0.0)
    scaled = prep.transform(daily[list(CONTINUOUS)])
    for col, mask in CONTINUOUS.items():
        if col in prep.stats:
            out[col] = scaled[f"scaled_{col}"].where(daily[mask] == 0, 0.0)
            out[mask] = daily[mask]
        else:
            out[col], out[mask] = 0.0, 1
    for col in FEATURE_COLS:
        if col not in out.columns:
            out[col] = daily[col]
    order = ["sample_id", "stock_id", "prediction_date", "report_id"] + \
        [c for t in TOKENS.values() for c in t] + [c for t in OPTIONAL.values() for c in t]
    out = out[order]
    num = order[4:]
    out[num] = out[num].astype("float32")
    return out


def esg_token_vectors(model_ready: pd.DataFrame, tokens: Dict[str, List[str]] = TOKENS) -> Dict[str, np.ndarray]:
    """Rows -> {'esg_e': [N, dimE], 'esg_s', 'esg_g', 'esg_meta'} in exact token-map order."""
    keys = {"ESG_E": "esg_e", "ESG_S": "esg_s", "ESG_G": "esg_g", "ESG_META": "esg_meta"}
    return {keys[t]: model_ready[cols].to_numpy(dtype=np.float32) for t, cols in tokens.items()}
