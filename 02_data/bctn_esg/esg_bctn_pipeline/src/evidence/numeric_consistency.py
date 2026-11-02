import re
from typing import Optional, Tuple, Any

class NumericConsistencyChecker:
    """
    Performs rigorous numeric verification and units consistency checks:
    - Vietnamese comma decimal vs thousand separator
    - Ratio bounds [0, 1] or [0, 100]
    - The '2 Fallacy' in GHG emissions
    - Monetary amounts mistakenly parsed as training hours
    - Board member count consistency
    """

    PARSER_VERSION = "vn_number_v2"

    # Digits that are labels, not values: "Scope 1", "Phạm vi 2", "CO2", "năm 2023".
    _LABEL_DIGITS = re.compile(r'(?:scope|phạm\s*vi)\s*\d+|co[2₂]|\bnăm\s+(?:19|20)\d{2}\b', re.IGNORECASE)
    _NUMBER_TOKEN = re.compile(r'\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?')

    @staticmethod
    def _token_to_float(tok: str) -> float:
        if ',' in tok and '.' in tok:
            # Last separator is the decimal mark: 1.234.567,89 (VN) or 1,234,567.89
            dec = tok[max(tok.rfind(','), tok.rfind('.'))]
            return float(tok.replace('.' if dec == ',' else ',', '').replace(dec, '.'))
        sep = ',' if ',' in tok else '.' if '.' in tok else None
        if sep is None:
            return float(tok)
        parts = tok.split(sep)
        # Repeated separator, or exactly 3 trailing digits (11.405, 4.568, 12,500) -> thousands
        if len(parts) > 2 or len(parts[1]) == 3:
            return float(tok.replace(sep, ''))
        return float(f"{parts[0]}.{parts[1]}")

    @classmethod
    def parse_vietnamese_number(cls, text: str) -> Optional[float]:
        """First numeric value in text (percent value preferred), Vietnamese separators, label digits ignored.
        Percentages are returned on the 0-100 scale; use validate_ratio for [0, 1]."""
        if not text:
            return None
        t = cls._LABEL_DIGITS.sub(' ', str(text))
        matches = list(cls._NUMBER_TOKEN.finditer(t))
        if not matches:
            return None
        pct = [m for m in matches if t[m.end():].lstrip().startswith('%')]
        return cls._token_to_float((pct or matches)[0].group(0))

    @classmethod
    def parse_vietnamese_quantity(cls, text: str) -> Tuple[Optional[float], Optional[str]]:
        """Returns (value, unit). Money is normalized to billion VND."""
        val = cls.parse_vietnamese_number(text)
        if val is None:
            return None, None
        t = str(text).lower()
        if '%' in t:
            return val, "percent"
        if re.search(r'nghìn\s*tỷ|ngàn\s*tỷ', t):
            return val * 1000.0, "billion_vnd"
        if re.search(r'tỷ|tỉ', t):
            return val, "billion_vnd"
        if 'triệu' in t:
            return val / 1000.0, "billion_vnd"
        if re.search(r'tco2|tco₂|tấn\s*co2', t):
            return val, "tCO2e"
        if 'giờ' in t:
            return val, "hours"
        if re.search(r'người|cbnv|lao động', t):
            return val, "persons"
        return val, None

    @staticmethod
    def validate_ratio(val: Optional[float], is_percent_scale: bool = True) -> Tuple[bool, Optional[float], str]:
        if val is None:
            return True, None, "NULL_RATIO"
        if is_percent_scale:
            if 0.0 <= val <= 1.0:
                # Already in [0, 1] scale
                return True, round(val, 4), "VALID_DECIMAL_SCALE"
            elif 1.0 < val <= 100.0:
                # In percent scale [0, 100] -> convert to [0, 1]
                return True, round(val / 100.0, 4), "VALID_CONVERTED_TO_UNIT_INTERVAL"
            else:
                return False, None, f"OUT_OF_BOUNDS_PERCENT_{val}"
        else:
            if 0.0 <= val <= 1.0:
                return True, val, "VALID"
            else:
                return False, None, f"OUT_OF_BOUNDS_{val}"

    @staticmethod
    def validate_emission_scope(val: Optional[float], sector: str = "") -> Tuple[bool, Optional[float], str]:
        if val is None:
            return True, None, "NOT_REPORTED"
        if val < 0:
            return False, None, "NEGATIVE_EMISSION"
        # Check 'The 2 Fallacy'
        # An industrial firm (Steel, Energy, Materials) emitting exactly 1, 2, or 3 tCO2e is almost certainly a parsing artifact
        if sector.lower() in ["thép & vật liệu", "năng lượng & dầu khí", "hóa chất & phân bón", "materials", "energy"]:
            if val < 10.0:
                return False, None, "SUSPECTED_THE_2_FALLACY"
        return True, val, "VALID_EMISSION"

    @staticmethod
    def validate_training_hours(val: Optional[float]) -> Tuple[bool, Optional[float], str]:
        if val is None:
            return True, None, "NOT_REPORTED"
        if val < 0:
            return False, None, "NEGATIVE_HOURS"
        # Over 500 hours per employee per year is typically currency or total budget misattributed
        if val > 500.0:
            return False, None, "SUSPECTED_CURRENCY_OR_BUDGET_CONFUSION"
        return True, val, "VALID_TRAINING_HOURS"

    @staticmethod
    def validate_board_counts(board_size: Optional[int], ind_count: Optional[int], fem_count: Optional[int]) -> bool:
        if board_size is not None and board_size <= 0:
            return False
        if board_size is not None:
            if ind_count is not None and ind_count > board_size:
                return False
            if fem_count is not None and fem_count > board_size:
                return False
        return True
