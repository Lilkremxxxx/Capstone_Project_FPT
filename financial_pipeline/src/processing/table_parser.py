# -*- coding: utf-8 -*-
"""Automated financial statement line-item parser for VAS accounting codes."""

import re
from typing import Dict, Any, List, Optional, Tuple


class TableValueParser:
    """Parses standard VAS financial statement line items and codes from extracted markdown text."""

    @staticmethod
    def parse_number(val_str: str) -> Optional[float]:
        """Cleans and converts Vietnamese accounting currency string to float."""
        if not val_str:
            return None
        s = val_str.strip()
        is_negative = False
        if s.startswith("(") and s.endswith(")"):
            is_negative = True
            s = s[1:-1].strip()
        elif s.startswith("-"):
            is_negative = True
            s = s[1:].strip()

        # Remove thousand separators (. or ,)
        # Vietnamese standard: 30.852.359.591.717
        s = s.replace(".", "").replace(",", "").replace("VND", "").replace("vnd", "").strip()

        try:
            val = float(s)
            return -val if is_negative else val
        except ValueError:
            return None

    @classmethod
    def parse_statement_codes(cls, markdown_text: str) -> Dict[str, float]:
        """
        Extracts mapping of {code: float_amount} from markdown table text.
        Supports both | code | label | amount | and | label | code | amount | formats.
        """
        code_map: Dict[str, float] = {}

        lines = markdown_text.splitlines()
        for line in lines:
            line_str = line.strip()
            if not line_str.startswith("|") or not line_str.endswith("|"):
                continue

            # Split cells by |
            cells = [c.strip() for c in line_str.split("|")[1:-1]]
            if len(cells) < 3:
                continue

            # Find cell that is a 2 or 3 digit VAS code (e.g. '100', '270', '01', '10', '20')
            code_found = None
            code_idx = -1
            for idx, c in enumerate(cells[:3]):
                clean_c = c.replace("*", "").strip()
                if re.match(r"^(?:0[1-9]|[1-9]\d|[1-4]\d{2})$", clean_c):
                    code_found = clean_c
                    code_idx = idx
                    break

            if not code_found:
                continue

            # Find numeric amount in remaining cells
            amount_found = None
            for cell in cells[code_idx + 1:]:
                # skip footnote/thuyết minh references like 'V.1', 'VI.2'
                if re.match(r"^[IVXLCDM]+\.?\d*$", cell.strip(), re.IGNORECASE):
                    continue
                num = cls.parse_number(cell)
                if num is not None and abs(num) > 1000:  # Valid currency amount
                    amount_found = num
                    break

            if code_found and amount_found is not None:
                # Keep first occurrence (current period is typically the first amount column)
                if code_found not in code_map:
                    code_map[code_found] = amount_found

        return code_map
