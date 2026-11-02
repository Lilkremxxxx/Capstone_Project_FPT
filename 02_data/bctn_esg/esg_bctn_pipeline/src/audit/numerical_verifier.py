"""Numerical verifier for parsing, converting, and fact-checking numeric disclosures,
accounting units, and percentage metrics in Vietnamese corporate reports.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple, Union


# Financial keywords that falsely trigger ESG percentage extraction
FINANCIAL_NOISE_KEYWORDS: List[str] = [
    "tín dụng", "dư nợ", "tổng tài sản", "lợi nhuận", "doanh thu",
    "tiền gửi", "vốn chủ sở hữu", "nợ xấu", "huy động vốn",
    "tăng trưởng tín dụng", "lãi thuần", "chi phí vốn",
]

# True renewable energy semantic markers
RENEWABLE_ENERGY_KEYWORDS: List[str] = [
    "năng lượng tái tạo", "điện mặt trời", "điện gió", "sinh khối",
    "năng lượng sạch", "tấm pin", "rooftop solar", "tổng công suất",
    "tỷ lệ sử dụng năng lượng tái tạo", "năng lượng xanh",
]

# Emissions markers
GHG_EMISSION_KEYWORDS: List[str] = [
    "phát thải", "scope 1", "scope 2", "scope 3", "khí nhà kính",
    "tco2e", "tco2", "tấn co2", "hệ số phát thải", "kiểm kê khí nhà kính",
]


class NumericalVerifier:
    """Robust parser and verifier for Vietnamese and Western numerical expressions."""

    @staticmethod
    def parse_vietnamese_number(raw_val: Any) -> Optional[float]:
        """Parse raw string or number into float supporting Vietnamese and Western styles.
        
        Handles:
        - "1.234,56" -> 1234.56 (Vietnamese format: dot thousands, comma decimal)
        - "1,234.56" -> 1234.56 (Western format: comma thousands, dot decimal)
        - "37,4%" -> 37.4
        - "1.000.000.000" -> 1000000000.0
        - "2 tCO2e" -> 2.0
        """
        if raw_val is None:
            return None
        if isinstance(raw_val, (int, float)):
            return float(raw_val)

        s = str(raw_val).strip()
        if not s:
            return None

        # Clean off currency, units, percent symbols while keeping digits, commas, dots, minus
        # Remove trailing words/units e.g. "tấn", "tCO2e", "đồng", "giờ", "%"
        s = s.replace("%", "").strip()
        # Strip chemical/unit tokens containing digits so "CO2" or "tCO2e" is not mistaken for a number
        s = re.sub(r"(?:tco2e|tco2|co2|vnd|kwh|mwh|gj)\b", "", s, flags=re.IGNORECASE).strip()

        # Extract primary number candidate from string
        match = re.search(r"[-+]?\d[\d\.,]*", s)
        if not match:
            return None

        num_str = match.group(0).strip()
        # Remove trailing commas or dots
        num_str = num_str.rstrip(".,")

        if not num_str:
            return None

        # Determine decimal separator convention
        has_comma = "," in num_str
        has_dot = "." in num_str

        if has_comma and has_dot:
            last_comma = num_str.rfind(",")
            last_dot = num_str.rfind(".")
            if last_comma > last_dot:
                # Vietnamese style: 1.234,56
                cleaned = num_str.replace(".", "").replace(",", ".")
            else:
                # Western style: 1,234.56
                cleaned = num_str.replace(",", "")
        elif has_comma and not has_dot:
            # Could be comma decimal (37,4) or comma thousands (1,000,000)
            parts = num_str.split(",")
            if len(parts) == 2 and len(parts[1]) in (1, 2):
                # High probability of decimal comma: 37,4 or 12,55
                cleaned = num_str.replace(",", ".")
            elif len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and (parts[0].lstrip("+-").isdigit() and abs(int(parts[0])) > 0)):
                # Likely thousands separator: 1,000 or 1,234,567
                cleaned = num_str.replace(",", "")
            else:
                cleaned = num_str.replace(",", ".")
        elif has_dot and not has_comma:
            parts = num_str.split(".")
            if len(parts) == 2 and len(parts[1]) in (1, 2):
                # Standard decimal: 37.4
                cleaned = num_str
            elif len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3):
                # Vietnamese thousands separator: 1.000 or 1.000.000
                cleaned = num_str.replace(".", "")
            else:
                cleaned = num_str
        else:
            cleaned = num_str

        try:
            return float(cleaned)
        except ValueError:
            return None

    @classmethod
    def detect_decimal_comma_error(cls, extracted_val: Any, reported_str: Optional[str]) -> Tuple[bool, Optional[float]]:
        """Detect if a decimal percentage was multiplied by 10 (e.g. 37,4% -> 374%).
        
        Returns:
            Tuple of (is_error, corrected_value)
        """
        if extracted_val is None or reported_str is None:
            return False, None

        rep = str(reported_str).strip()
        try:
            ext_float = float(extracted_val)
        except (ValueError, TypeError):
            return False, None

        # Look for pattern like "37,4%" or "69,3%" in reported string
        match = re.search(r"(\d+),(\d+)\s*%", rep)
        if match:
            try:
                integer_part = match.group(1)
                decimal_part = match.group(2)
                true_val = float(f"{integer_part}.{decimal_part}")
                err_val = float(f"{integer_part}{decimal_part}")
                if abs(ext_float - err_val) < 0.01:
                    return True, true_val
            except (ValueError, TypeError):
                return False, None

        return False, None

    @classmethod
    def is_scope_emission_fallacy(cls, value: Any, year: int, evidence_context: Optional[str] = None) -> Tuple[bool, str]:
        """Detect "The 2 Fallacy" or reporting year conflation in Scope 1/2 emissions.
        
        Returns:
            Tuple of (is_fallacy, explanation)
        """
        num = cls.parse_vietnamese_number(value)
        if num is None:
            return True, "Value is not a valid numeric emission"

        # Check tiny digits 1, 2, 3 or corrupted artifact 10 extracted as tons of emissions
        if num in (1.0, 2.0, 3.0, 10.0):
            if evidence_context:
                ctx_lower = evidence_context.lower()
                if "phạm vi 2" in ctx_lower or "scope 2" in ctx_lower or "2." in ctx_lower:
                    return True, f"Digit {int(num)} matches section index or Scope 2 numbering rather than genuine emissions"
            return True, f"Erudite emissions metric {int(num)} tCO2e is an unanchored regex artifact ('The 2 Fallacy')"

        # Check calendar year captured as emission tonnage (e.g. 2022, 2023, 2025, 2030)
        if 2018 <= num <= 2035 and int(num) == num:
            return True, f"Value {int(num)} represents a calendar or target year rather than emissions"

        return False, ""

    @classmethod
    def filter_financial_vs_esg_metrics(
        cls,
        context_text: str,
        metric_type: str = "renewable_energy",
        candidate_value: Optional[Any] = None,
    ) -> Tuple[bool, str]:
        """Determine whether context text describes financial assets/growth vs true ESG metrics.
        
        Evaluates semantic context in a local window (e.g. +-200 characters around the number candidate)
        rather than whole-page text.
        
        Returns:
            Tuple of (is_valid_esg, reason)
        """
        if not context_text:
            return False, "Empty context"

        ctx_lower = context_text.lower()

        if metric_type in ("renewable_energy", "renewable_energy_share", "renewable_energy_amount"):
            # Check for financial noise markers
            financial_hits = [w for w in FINANCIAL_NOISE_KEYWORDS if w in ctx_lower]
            esg_hits = [w for w in RENEWABLE_ENERGY_KEYWORDS if w in ctx_lower]

            if financial_hits and not esg_hits:
                return False, f"Text refers to financial banking metrics ({', '.join(financial_hits)}), not renewable energy"
            if not esg_hits and "năng lượng" not in ctx_lower and "điện" not in ctx_lower:
                return False, "Context lacks renewable energy or clean power terminology"

            # If both financial and ESG markers are present, evaluate local windows (+-200 chars)
            if financial_hits and esg_hits:
                # 1. If candidate_value is provided, check window around candidate_value
                if candidate_value is not None:
                    c_str = str(candidate_value).replace("%", "").strip()
                    c_patterns = [re.escape(c_str)]
                    if "." in c_str:
                        c_patterns.append(re.escape(c_str.replace(".", ",")))
                    elif "," in c_str:
                        c_patterns.append(re.escape(c_str.replace(",", ".")))
                    pattern = rf"(?:{'|'.join(c_patterns)})\s*%?"
                    m = re.search(pattern, context_text)
                    if m:
                        start = max(0, m.start() - 200)
                        end = min(len(context_text), m.end() + 200)
                        win_lower = context_text[start:end].lower()
                        win_fin = [w for w in FINANCIAL_NOISE_KEYWORDS if w in win_lower]
                        win_esg = [w for w in RENEWABLE_ENERGY_KEYWORDS if w in win_lower]
                        if win_fin and not win_esg:
                            return False, f"Local context around {candidate_value} refers to financial banking metrics ({', '.join(win_fin)}), not renewable energy"
                        if win_esg and not win_fin:
                            return True, "Valid semantic context"

                # 2. General scan: check local windows around relevant metric candidates
                if metric_type in ("renewable_energy_share", "renewable_energy"):
                    num_matches = list(re.finditer(r"\b\d+[\.,]?\d*\s*%", context_text))
                else:
                    num_matches = list(re.finditer(r"\b\d+[\.,]?\d*\s*(?:kwh|mwh|gwh|mw|kw|gj|tấn)?", context_text))

                valid_candidate_found = False
                for m in num_matches:
                    val_str = m.group(0).strip().rstrip("%").strip()
                    n = cls.parse_vietnamese_number(val_str)
                    if n is not None and 2018 <= n <= 2035 and int(n) == n and "%" not in m.group(0):
                        continue  # Skip calendar years
                    start = max(0, m.start() - 200)
                    end = min(len(context_text), m.end() + 200)
                    win_lower = context_text[start:end].lower()
                    win_fin = [w for w in FINANCIAL_NOISE_KEYWORDS if w in win_lower]
                    win_esg = [w for w in RENEWABLE_ENERGY_KEYWORDS if w in win_lower]
                    if win_esg and not win_fin:
                        valid_candidate_found = True
                        break

                if not valid_candidate_found:
                    return False, f"Text refers to financial banking metrics ({', '.join(financial_hits)}); local candidate windows lack unpolluted renewable energy context"

        elif metric_type in ("scope1", "scope2", "has_ghg_inventory"):
            esg_hits = [w for w in GHG_EMISSION_KEYWORDS if w in ctx_lower]
            if not esg_hits:
                return False, "Context lacks greenhouse gas emissions terminology"

        return True, "Valid semantic context"

    @classmethod
    def is_numerical_match(
        cls,
        extracted: Any,
        ground_truth: Any,
        tolerance_pct: float = 0.5,
    ) -> bool:
        """Compare two values with optional percentage tolerance for rounding."""
        if extracted is None and ground_truth is None:
            return True
        if extracted is None or ground_truth is None:
            return False

        # Boolean comparison
        if isinstance(extracted, bool) or isinstance(ground_truth, bool):
            return bool(extracted) == bool(ground_truth)

        # Numeric comparison
        n_ext = cls.parse_vietnamese_number(extracted)
        n_gt = cls.parse_vietnamese_number(ground_truth)

        if n_ext is None or n_gt is None:
            # Fallback to string comparison
            return str(extracted).strip().lower() == str(ground_truth).strip().lower()

        if n_gt == 0.0:
            return abs(n_ext) < 1e-4

        # Check relative difference
        rel_diff = abs(n_ext - n_gt) / abs(n_gt) * 100.0
        if rel_diff <= tolerance_pct:
            return True

        # Check if one is ratio 0..1 and other is percentage 0..100
        if n_ext != 0.0 and n_gt != 0.0:
            if abs(n_ext * 100.0 - n_gt) < 0.1 or abs(n_ext - n_gt * 100.0) < 0.1:
                return True

        return False
