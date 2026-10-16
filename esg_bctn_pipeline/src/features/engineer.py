import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import date

class ESGFeatureEngineer:
    """
    Computes normalized ratios, log1p scales, 3-state booleans, emission intensity,
    and year-over-year deltas for FinSTAR ESG v3.
    """

    RATIO_COLS = [
        "independent_board_ratio",
        "female_board_ratio",
        "board_attendance_rate",
        "female_workforce_ratio",
        "employee_turnover_rate"
    ]

    SCALE_COLS = [
        ("scope1_tco2e", "log_scope1"),
        ("scope2_tco2e", "log_scope2"),
        ("total_employee_count", "log_total_employees"),
        ("board_size", "log_board_size"),
        ("board_meetings", "log_board_meetings"),
        ("training_hours_per_emp", "log_training_hours")
    ]

    BOOL_COLS = [
        "has_ghg_inventory",
        "has_gri_standards",
        "has_sdgs_alignment",
        "has_renewable_energy",
        "has_independent_assurance",
        "ceo_chair_duality",
        "management_change",
        "auditor_change"
    ]

    @staticmethod
    def normalize_ratio(val: Any) -> Optional[float]:
        if val is None or pd.isna(val):
            return None
        try:
            f = float(val)
            if 0.0 <= f <= 1.0:
                return round(f, 4)
            elif 1.0 < f <= 100.0:
                return round(f / 100.0, 4)
            return None # Out of bounds
        except (ValueError, TypeError):
            return None

    @staticmethod
    def encode_3state_boolean(val: Any) -> Tuple[int, int]:
        """
        Returns (state_val, missing_mask):
          state_val: 1 for True, 0 for False, -1 for Unknown
          missing_mask: 0 for known (True/False), 1 for Unknown
        """
        if val is None or pd.isna(val):
            return -1, 1
        if isinstance(val, (bool, np.bool_)):
            return (1, 0) if val else (0, 0)
        try:
            b = bool(val)
            return (1, 0) if b else (0, 0)
        except Exception:
            return -1, 1

    @classmethod
    def process_raw_dataframe(
        cls,
        df_raw: pd.DataFrame,
        revenue_map: Optional[Dict[Tuple[str, int], float]] = None
    ) -> pd.DataFrame:
        """
        Transforms raw ESG dataframe into structured v3 numeric features.
        revenue_map: optional dict mapping (stock_id, year) -> revenue_billion_vnd.
        """
        df = df_raw.copy()
        ticker_col = "stock_id" if "stock_id" in df.columns else "ticker"
        year_col = "fiscal_year" if "fiscal_year" in df.columns else "year"

        # 1. Normalize Ratios into [0, 1]
        for col in cls.RATIO_COLS:
            if col in df.columns:
                df[f"norm_{col}"] = df[col].apply(cls.normalize_ratio)
                df[f"mask_{col}"] = df[f"norm_{col}"].isna().astype(int)

        # 2. Scale Features with log1p
        for src_col, out_col in cls.SCALE_COLS:
            if src_col in df.columns:
                vals = pd.to_numeric(df[src_col], errors='coerce')
                # Replace negative values with NaN
                vals_clean = vals.where(vals >= 0, np.nan)
                df[out_col] = np.log1p(vals_clean)
                df[f"mask_{src_col}"] = df[out_col].isna().astype(int)

        # 3. 3-State Boolean Encoding
        for col in cls.BOOL_COLS:
            if col in df.columns:
                encoded = df[col].apply(cls.encode_3state_boolean)
                df[f"state_{col}"] = [e[0] for e in encoded]
                df[f"mask_{col}"] = [e[1] for e in encoded]

        # 4. Emission Intensity
        df["ghg_intensity"] = np.nan
        df["mask_ghg_intensity"] = 1
        if "scope1_tco2e" in df.columns and "scope2_tco2e" in df.columns:
            s1 = pd.to_numeric(df["scope1_tco2e"], errors='coerce')
            s2 = pd.to_numeric(df["scope2_tco2e"], errors='coerce')
            for idx, row in df.iterrows():
                stk = row[ticker_col]
                yr = int(row[year_col])
                v1 = s1.iloc[idx]
                v2 = s2.iloc[idx]
                rev = revenue_map.get((stk, yr)) if revenue_map else None
                if pd.notna(v1) and pd.notna(v2) and rev and rev > 0:
                    intensity = (v1 + v2) / rev
                    df.at[idx, "ghg_intensity"] = round(intensity, 4)
                    df.at[idx, "mask_ghg_intensity"] = 0

        # 5. YoY Deltas
        # Sort by stock and year first
        df = df.sort_values(by=[ticker_col, year_col]).reset_index(drop=True)
        delta_targets = [
            ("scope1_tco2e", "delta_scope1"),
            ("scope2_tco2e", "delta_scope2"),
            ("ghg_intensity", "delta_ghg_intensity"),
            ("norm_independent_board_ratio", "delta_independent_board_ratio"),
            ("norm_female_board_ratio", "delta_female_board_ratio"),
            ("norm_female_workforce_ratio", "delta_female_workforce_ratio"),
            ("training_hours_per_emp", "delta_training_hours_per_emp"),
            ("norm_employee_turnover_rate", "delta_employee_turnover_rate")
        ]

        for src_c, delta_c in delta_targets:
            df[delta_c] = np.nan
            df[f"mask_{delta_c}"] = 1
            if src_c in df.columns:
                # Groupby stock and compute diff only when years are strictly consecutive (yr == prev_yr + 1)
                for stk, grp in df.groupby(ticker_col):
                    prev_yr = None
                    prev_val = None
                    for g_idx, g_row in grp.iterrows():
                        curr_yr = int(g_row[year_col])
                        curr_val = g_row[src_c]
                        if prev_yr is not None and curr_yr == prev_yr + 1:
                            if pd.notna(curr_val) and pd.notna(prev_val):
                                diff = float(curr_val) - float(prev_val)
                                df.at[g_idx, delta_c] = round(diff, 4)
                                df.at[g_idx, f"mask_{delta_c}"] = 0
                        prev_yr = curr_yr
                        prev_val = curr_val

        return df
