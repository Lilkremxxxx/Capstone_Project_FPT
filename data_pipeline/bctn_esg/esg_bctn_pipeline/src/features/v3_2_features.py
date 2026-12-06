"""
v3.2 default structured ESG features (report level) and the E/S/G/META token map.

Compact by design: 12 structured signals (4 E, 2 S, 5 G, report age) + availability, masks and states. Transforms here are deterministic and need no
fitting (log1p, YoY delta, state encoding); scaling is fold-safe and happens later on training reports only.
(src/features/engineer.ESGFeatureEngineer is the older v3.0 engineer: scope/ghg/8 deltas, no token map.)
"""
from typing import Dict, List

import numpy as np
import pandas as pd

STATE_CODE = {"TRUE": 1, "FALSE": 0, "UNKNOWN": -1}
BOOL_E = ["has_ghg_inventory", "has_renewable_energy", "has_gri_standards", "has_sdgs_alignment"]

TOKENS: Dict[str, List[str]] = {
    "ESG_E": [c for b in BOOL_E for c in (f"state_{b}", f"mask_{b}")],
    "ESG_S": ["norm_female_workforce_ratio", "mask_female_workforce_ratio",
              "log_total_employee_count", "mask_total_employee_count"],
    "ESG_G": ["norm_independent_board_ratio", "mask_independent_board_ratio",
              "log_board_size", "mask_board_size",
              "norm_board_attendance_rate", "mask_board_attendance_rate",
              "log_board_meetings", "mask_board_meetings",
              "delta_independent_board_ratio", "mask_delta_independent_board_ratio"],
    "ESG_META": ["report_available", "report_age_years", "mask_pillar_E", "mask_pillar_S", "mask_pillar_G"],
}
# Optional / ablation only: VERY_LOW coverage. Assurance is grounded for 3 reports, all one ticker (STB),
# so as a default feature it would act as a ticker identifier.
OPTIONAL: Dict[str, List[str]] = {"ESG_G": ["norm_female_board_ratio", "mask_female_board_ratio"],
                                  "ESG_META": ["state_has_independent_assurance", "mask_has_independent_assurance"]}
# value column -> its mask column; these are standardized fold-safe (train reports only)
CONTINUOUS = {
    "norm_female_workforce_ratio": "mask_female_workforce_ratio",
    "log_total_employee_count": "mask_total_employee_count",
    "norm_independent_board_ratio": "mask_independent_board_ratio",
    "log_board_size": "mask_board_size",
    "norm_board_attendance_rate": "mask_board_attendance_rate",
    "log_board_meetings": "mask_board_meetings",
    "delta_independent_board_ratio": "mask_delta_independent_board_ratio",
    "norm_female_board_ratio": "mask_female_board_ratio",
}
# plausible ranges checked before log1p (outside -> missing, never clipped)
VALID_RANGE = {"total_employee_count": (10, 500_000), "board_size": (3, 30), "board_meetings": (1, 366)}
PILLAR_MASKS = {
    "mask_pillar_E": [f"mask_{b}" for b in BOOL_E],
    "mask_pillar_S": ["mask_female_workforce_ratio", "mask_total_employee_count"],
    "mask_pillar_G": ["mask_independent_board_ratio", "mask_board_size", "mask_board_attendance_rate",
                      "mask_board_meetings"],
}
EXCLUDED = {
    "training_hours_per_emp": "VERY_LOW coverage (7.8%)",
    "employee_turnover_rate": "VERY_LOW coverage (6.0%)",
    "scope1_tco2e / scope2_tco2e (+ log, delta, ghg_intensity)": "no grounded/validated value; corrupted legacy extraction",
    "ceo_chair_duality / management_change / auditor_change": "unrecoverable (constant False / all NULL)",
    "legacy scores (overall_esg_score, e/s/g_score, g_esg_score, total_esg_score, is_big4_audited, csi100_inclusion, vnsi_inclusion)": "heuristic legacy, isolated",
    "v3 disclosure scores (composite/E/S/G, coverage)": "EXPERIMENT_ONLY (rubric coverage bug, narrative-section evidence)",
    "delta_board_size": "board size changes are mostly re-elections; semantics not validated",
    "summary_rationale / key_strengths / key_risks_or_gaps / total_evidences / extraction confidence / updated_at": "LLM summary or audit-only",
}


def report_features(canonical: pd.DataFrame) -> pd.DataFrame:
    """One row per report: raw-derived default + optional features with masks. No scaling."""
    c = canonical.sort_values(["stock_id", "fiscal_year"]).reset_index(drop=True)
    f = c[["report_id", "stock_id", "fiscal_year"]].copy()
    for b in BOOL_E + ["has_independent_assurance"]:
        f[f"state_{b}"] = c[b].map(STATE_CODE).astype("int8")
        f[f"mask_{b}"] = (c[b] == "UNKNOWN").astype("int8")
    for src, out in [("female_workforce_ratio", "norm_female_workforce_ratio"),
                     ("independent_board_ratio", "norm_independent_board_ratio"),
                     ("board_attendance_rate", "norm_board_attendance_rate"),
                     ("female_board_ratio", "norm_female_board_ratio")]:
        f[out] = c[src].astype("float64")
        f[f"mask_{src}"] = f[out].isna().astype("int8")
    for src in ["total_employee_count", "board_size", "board_meetings"]:
        lo, hi = VALID_RANGE[src]
        v = c[src].astype("float64")
        f[f"log_{src}"] = np.log1p(v.where(v.between(lo, hi)))
        f[f"mask_{src}"] = f[f"log_{src}"].isna().astype("int8")
    # YoY delta: same ticker, consecutive fiscal year, both values observed (canonical status OBSERVED)
    prev = c.groupby("stock_id")[["fiscal_year", "independent_board_ratio", "independent_board_ratio_status"]].shift(1)
    ok = ((c["fiscal_year"] - prev["fiscal_year"] == 1) & c["independent_board_ratio_status"].eq("OBSERVED")
          & prev["independent_board_ratio_status"].eq("OBSERVED"))
    f["delta_independent_board_ratio"] = (c["independent_board_ratio"].astype("float64")
                                          - prev["independent_board_ratio"].astype("float64")).where(ok)
    f["mask_delta_independent_board_ratio"] = f["delta_independent_board_ratio"].isna().astype("int8")
    for name, masks in PILLAR_MASKS.items():
        f[name] = f[masks].min(axis=1).astype("int8")  # 1 only when every feature of the pillar is missing
    return f


def token_map_json(dataset_version: str) -> Dict:
    return {
        "dataset_version": dataset_version,
        "tokens": TOKENS,
        "dims": {t: len(v) for t, v in TOKENS.items()},
        "optional_ablation": OPTIONAL,
        "boolean_state_encoding": STATE_CODE,
        "continuous_scaled_fold_safe": list(CONTINUOUS),
        "fixed_transforms": {"report_age_years": "report_age_days / 365.25 (no fitting)"},
        "missing_report": "report_available=0, all masks=1, Boolean states=-1, continuous=0",
    }
