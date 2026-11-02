# -*- coding: utf-8 -*-
"""Automated financial statement line-item parser for VAS accounting codes."""

import re
import unicodedata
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
        if (s.startswith("(") and s.endswith(")")) or (s.startswith("[") and s.endswith("]")):
            is_negative = True
            s = s[1:-1].strip()
        if s.startswith("-"):
            is_negative = True
            s = s[1:].strip()

        # Remove thousand separators (. or ,) and currency labels/brackets
        s = s.replace(".", "").replace(",", "").replace("VND", "").replace("vnd", "").replace("[", "").replace("]", "").strip()

        # If s still has a leading minus (e.g. if strip didn't catch or inside parentheses)
        if s.startswith("-"):
            is_negative = True
            s = s[1:].strip()

        try:
            val = abs(float(s))
            if val in (123.0, 1234.0, 2345.0, 3456.0, 4567.0, 5678.0, 6789.0,
                       12345.0, 123456.0, 1234567.0, 2345678.0, 3456789.0,
                       4567890.0, 5678901.0, 6789012.0, 7890123.0):
                return None
            return -val if is_negative else val
        except ValueError:
            return None

    VAS_SEMANTIC_KEYWORDS = {
        "01": ["doanh thu bán hàng", "doanh thu gộp", "bán hàng và cung cấp", "doanh thu hoạt động"],
        "02": ["giảm trừ doanh thu", "các khoản giảm trừ"],
        "10": ["doanh thu thuần", "thuần về bán hàng"],
        "11": ["giá vốn", "giá vốn hàng bán"],
        "20": ["lợi nhuận gộp", "lãi gộp"],
        "21": ["doanh thu hoạt động tài chính", "doanh thu tài chính"],
        "22": ["chi phí tài chính"],
        "23": ["chi phí lãi vay", "lãi vay"],
        "25": ["chi phí bán hàng"],
        "26": ["chi phí quản lý"],
        "30": ["lợi nhuận thuần từ hoạt động kinh doanh", "thuần từ hđkd"],
        "40": ["lợi nhuận khác"],
        "50": ["tổng lợi nhuận kế toán trước thuế", "lợi nhuận trước thuế", "lntt"],
        "51": ["chi phí thuế tndn hiện hành", "thuế tndn hiện hành"],
        "60": ["lợi nhuận sau thuế", "lợi nhuận thuần sau thuế", "lnst"],
        "61": ["cổ đông công ty mẹ", "công ty mẹ"],
        "62": ["không kiểm soát", "cổ đông không kiểm soát"],
        "100": ["tài sản ngắn hạn"],
        "110": ["tiền và tương đương tiền", "tiền và các khoản"],
        "120": ["đầu tư tài chính ngắn hạn"],
        "130": ["các khoản phải thu ngắn hạn", "phải thu ngắn hạn"],
        "140": ["hàng tồn kho"],
        "200": ["tài sản dài hạn"],
        "270": ["tổng cộng tài sản", "tổng tài sản"],
        "280": ["tổng cộng tài sản", "tổng tài sản"],
        "300": ["nợ phải trả"],
        "310": ["nợ ngắn hạn"],
        "320": ["vay và nợ thuê tài chính ngắn hạn", "vay ngắn hạn"],
        "330": ["nợ dài hạn"],
        "338": ["vay và nợ thuê tài chính dài hạn", "vay dài hạn"],
        "400": ["vốn chủ sở hữu"],
        "440": ["tổng cộng nguồn vốn", "tổng nguồn vốn"],
    }

    @classmethod
    def extract_row_triplet(cls, line_str: str) -> Optional[Tuple[str, str, float]]:
        """Extracts (code, label, amount) triplet from a single markdown table line."""
        if not line_str.startswith("|"):
            return None

        raw_cells = line_str.split("|")[1:]
        cells = [c.strip() for c in raw_cells]
        if cells and cells[-1] == "":
            cells.pop()
        if len(cells) < 2:
            return None

        candidates = []
        for idx, c in enumerate(cells[:3]):
            clean_c = c.replace("*", "").strip()
            if re.match(r"^(?:0[1-9]|[1-9]\d|[1-4]\d{2})$", clean_c):
                candidates.append((clean_c, idx))
            else:
                m = re.search(r"\((\d{2,3})\s*=", clean_c)
                if not m:
                    m = re.search(r"\b(?:mã|mã số)\s*[:.]?\s*(\d{2,3})\b", clean_c, re.IGNORECASE)
                if m:
                    candidates.append((m.group(1), idx))

        if not candidates:
            return None

        # Find potential label among non-code cells
        candidate_indices = {idx for _, idx in candidates}
        label_found = ""
        for idx, c in enumerate(cells):
            if idx not in candidate_indices and not re.match(r"^[IVXLCDM]+\.?\d*$", c.strip(), re.I) and not cls.parse_number(c):
                if len(c) > 2:
                    label_found = c
                    break

        # Disambiguate candidates using VAS_SEMANTIC_KEYWORDS
        code_found, code_idx = candidates[0]
        if len(candidates) > 1 and label_found:
            lbl_lower = label_found.lower()
            matched = False
            for cand_code, cand_idx in candidates:
                if cand_code in cls.VAS_SEMANTIC_KEYWORDS:
                    if any(kw in lbl_lower for kw in cls.VAS_SEMANTIC_KEYWORDS[cand_code]):
                        code_found, code_idx = cand_code, cand_idx
                        matched = True
                        break
            if not matched:
                # If the first candidate looks like an STT column (1..35 at idx 0) and second is at idx 1, prefer second
                first_code, first_idx = candidates[0]
                second_code, second_idx = candidates[1]
                if first_idx == 0 and int(first_code) <= 35 and second_idx == 1:
                    code_found, code_idx = second_code, second_idx

        amount_found = None
        for cell in cells[code_idx + 1:]:
            if re.match(r"^[IVXLCDM]+\.?\d*$", cell.strip(), re.IGNORECASE):
                continue
            num = cls.parse_number(cell)
            if num is not None and abs(num) > 1000:
                amount_found = num
                break

        if code_found and amount_found is not None:
            return code_found, label_found, amount_found
        return None

    @classmethod
    def parse_all_statements(cls, markdown_text: str) -> Dict[str, Dict[str, float]]:
        """
        Parses and cleanly partitions tables into Balance Sheet (bs), Income Statement (inc),
        Cash Flow Statement (cf), and Notes without code collision (e.g. code 20 in inc vs cf).
        """
        bs: Dict[str, float] = {}
        inc: Dict[str, float] = {}
        cf: Dict[str, float] = {}
        all_codes: Dict[str, float] = {}

        # Split by pages if page markers exist
        if "## TRANG " in markdown_text:
            pages = markdown_text.split("## TRANG ")
            pages_content = pages[1:]
        else:
            pages_content = [markdown_text]

        bs_primary_codes: set[str] = set()

        for p_idx, page_content in enumerate(pages_content, 1):
            upper_c = page_content.upper()
            clean_c = upper_c.replace("Đ", "D").replace("đ", "d")
            norm_upper_c = unicodedata.normalize("NFKD", clean_c).encode("ASCII", "ignore").decode("utf-8")

            # Ignore administrative dispatches / cover letters / disclosure certificates / table of contents
            if "MUC LUC" in norm_upper_c:
                continue
            if ("CÔNG BỐ THÔNG TIN" in upper_c or "KÍNH GỬI: ỦY BAN CHỨNG KHOÁN" in upper_c or "NGƯỜI ĐƯỢC ỦY QUYỀN CÔNG BỐ" in upper_c or "THONG TIN CHUNG" in norm_upper_c):
                if "CAN DOI KE TOAN" not in norm_upper_c and "KET QUA" not in norm_upper_c and "LUU CHUYEN TIEN" not in norm_upper_c:
                    continue

            page_rows: List[Tuple[str, str, float]] = []
            for line in page_content.splitlines():
                triplet = cls.extract_row_triplet(line.strip())
                if triplet:
                    page_rows.append(triplet)

            if not page_rows:
                continue

            page_codes = [r[0] for r in page_rows]
            int_codes = [int(c) for c in page_codes]

            has_cf_form = bool(re.search(r"M[AĂÂ]U\s+(?:S[OÓ]\s+)?B\s*0?3", norm_upper_c))
            has_cf_title = bool(re.search(
                r"(?m)^\s*#{0,6}\s*(?:BAO CAO\s+)?LUU CHUYEN TIEN TE\b",
                norm_upper_c,
            ))
            has_cash_flow_rows = any(
                code in {"20", "30", "40", "50", "60", "70"}
                and any(keyword in label.lower() for keyword in (
                    "lưu chuyển", "tiền đầu kỳ", "tiền cuối kỳ", "tiền và tương đương tiền"
                ))
                for code, label, _ in page_rows
            )
            # Continuation pages often omit the statement title/form identifier;
            # explicit VAS cash-flow row labels are enough to disambiguate codes
            # 10/11/20 from the similarly numbered income-statement rows.
            is_cf = has_cf_title or has_cash_flow_rows
            is_inc_cont = any(c in page_codes for c in ["51", "52", "61", "62", "71"]) or any("lợi nhuận sau thuế" in r[1].lower() or "cơ bản trên cổ phiếu" in r[1].lower() for r in page_rows)
            is_inc = (("KET QUA" in norm_upper_c and "KINH DOANH" in norm_upper_c) or "KQKD" in norm_upper_c or is_inc_cont) and not is_cf
            has_vas_balance_sheet_form = bool(re.search(r"M[AĂÂ]U\s+(?:S[OÓ]\s+)?B\s*0?1", norm_upper_c))
            has_current_assets_heading = any(
                code == "100" and "tài sản ngắn hạn" in label.lower()
                for code, label, _ in page_rows
            )
            has_primary_assets_heading = any(
                code == "100" and re.match(r"\s*A\.\s*TÀI SẢN NGẮN HẠN", label, re.IGNORECASE)
                for code, label, _ in page_rows
            )
            is_primary_bs = (
                "CAN DOI KE TOAN" in norm_upper_c
                or "CDKT" in norm_upper_c
                or "TINH HINH TAI CHINH" in norm_upper_c
                or (has_vas_balance_sheet_form and has_current_assets_heading)
                or (
                    has_primary_assets_heading
                    and ("TAI NGAY" in norm_upper_c or any(code in page_codes for code in ("110", "120", "130", "140", "150")))
                )
            )
            has_multiple_bs_codes = sum(1 for c in ["100", "200", "270", "300", "400", "440"] if c in page_codes) >= 2
            has_equity_continuation = any(
                code == "410" and "vốn chủ sở hữu" in label.lower()
                for code, label, _ in page_rows
            )

            # 1. Balance Sheet: requires explicit title or multiple key balance sheet line items
            if is_primary_bs or has_multiple_bs_codes or has_equity_continuation:
                for code, label, amount in page_rows:
                    if code not in bs:
                        bs[code] = amount
                        if is_primary_bs:
                            bs_primary_codes.add(code)
                    elif is_primary_bs and code not in bs_primary_codes:
                        # Override values that were previously recorded by non-primary pages (e.g. cover/notes)
                        bs[code] = amount
                        bs_primary_codes.add(code)
                    if code not in all_codes:
                        all_codes[code] = amount

            # 2. Cash Flow Statement: explicit CF title
            elif is_cf:
                for code, label, amount in page_rows:
                    income_keywords = cls.VAS_SEMANTIC_KEYWORDS.get(code, [])
                    if any(keyword in label.lower() for keyword in income_keywords):
                        if code not in inc:
                            inc[code] = amount
                        if code not in all_codes:
                            all_codes[code] = amount
                        continue
                    if code not in cf:
                        cf[code] = amount
                    if f"cf_{code}" not in all_codes:
                        all_codes[f"cf_{code}"] = amount

            # 3. Income Statement: has code 10 (Net revenue), code 11 (COGS - unique to IS), and code 20 (Gross profit), or is_inc
            elif is_inc or ("10" in page_codes and "11" in page_codes and "20" in page_codes):
                for code, label, amount in page_rows:
                    if code not in inc:
                        inc[code] = amount
                    if code not in all_codes:
                        all_codes[code] = amount

            # 4. Fallback Cash Flow Statement: contains 20 (CFO), 30 (CFI), 40 (CFF), 50 (Net flow), or 70 (Ending cash)
            elif any(c in page_codes for c in ["20", "30", "40", "50", "70"]):
                for code, label, amount in page_rows:
                    if code not in cf:
                        cf[code] = amount
                    if f"cf_{code}" not in all_codes:
                        all_codes[f"cf_{code}"] = amount

        # Deterministic Balance Sheet Reconciliation
        total_assets = bs.get("270", 0)
        non_current = bs.get("200", 0)
        current = bs.get("100", 0)
        total_resources = bs.get("440", 0)
        liabilities = bs.get("300", 0)
        equity = bs.get("400") or bs.get("410", 0)

        # 0. Sanity check: Total assets (270) cannot be smaller than current assets (100) or non-current (200)
        if total_assets > 0 and current > 0 and total_assets < current:
            if total_resources >= current:
                total_assets = total_resources
                bs["270"] = total_assets
                all_codes["270"] = total_assets
            elif non_current > 0:
                total_assets = current + non_current
                bs["270"] = total_assets
                all_codes["270"] = total_assets

        if total_assets == 0 and total_resources > 0:
            total_assets = total_resources
            bs["270"] = total_assets
            all_codes["270"] = total_assets
        elif total_assets > 0 and total_resources == 0:
            total_resources = total_assets
            bs["440"] = total_resources
            all_codes["440"] = total_resources

        # Newer VAS layouts use code 280 for total assets while code 270 can
        # identify a detail row (for example, other long-term assets). Prefer
        # the explicit total row even when OCR has made code 440 inconsistent.
        if "280" in bs:
            val_280 = bs["280"]
            total_assets = val_280
            bs["270"] = total_assets
            all_codes["270"] = total_assets

        # 1. If Mã 100 is missing, derive it from Mã 270 - Mã 200
        if current == 0 and total_assets > 0 and non_current > 0:
            current = total_assets - non_current
            bs["100"] = current
            all_codes["100"] = current

        # Deterministic Income Statement Reconciliation
        if inc.get("60", 0) == 0:
            p_61 = inc.get("61", 0)
            p_62 = inc.get("62", 0)
            if p_61 != 0 or p_62 != 0:
                inc["60"] = p_61 + p_62
                all_codes["60"] = inc["60"]

        if inc.get("10", 0) == 0:
            r_01 = inc.get("01", 0)
            r_02 = inc.get("02", 0)
            if r_01 > 0:
                inc["10"] = r_01 - r_02
                all_codes["10"] = inc["10"]

        if inc.get("20", 0) == 0 and inc.get("10", 0) > 0 and inc.get("11", 0) > 0:
            inc["20"] = inc["10"] - inc["11"]
            all_codes["20"] = inc["20"]

        # 2. If Mã 110 holds Mã 100 amount (due to row shift from header):
        if bs.get("110", 0) > 0 and current > 0 and abs(bs.get("110", 0) - current) < 1000:
            if cf.get("70", 0) > 0:
                bs["110"] = cf["70"]
                all_codes["110"] = cf["70"]
            elif bs.get("111", 0) > 0:
                bs["110"] = bs["111"]
                all_codes["110"] = bs["111"]

        # 3. If Mã 300 is missing, derive it from Mã 440 - Mã 400
        if liabilities == 0 and total_resources > 0 and equity > 0:
            liabilities = total_resources - equity
            bs["300"] = liabilities
            all_codes["300"] = liabilities

        # 4. If Mã 400 was mistakenly assigned Mã 440 (total resources):
        if total_resources > 0 and equity > 0 and liabilities > 0:
            if abs(equity - total_resources) < 1000:
                equity = total_resources - liabilities
                bs["400"] = equity
                all_codes["400"] = equity

        # 5. If Mã 440 has an OCR typo but 300 and 400 sum to Mã 270 (Assets):
        if total_assets > 0 and liabilities > 0 and equity > 0:
            if abs((liabilities + equity) - total_assets) < 1000:
                bs["440"] = total_assets
                all_codes["440"] = total_assets

        return {
            "bs": bs,
            "inc": inc,
            "cf": cf,
            "all": all_codes
        }

    @classmethod
    def parse_statement_codes(cls, markdown_text: str) -> Dict[str, float]:
        """Backward-compatible flat code dictionary."""
        stmts = cls.parse_all_statements(markdown_text)
        merged = {}
        merged.update(stmts["bs"])
        merged.update(stmts["inc"])
        # For cf, store both as cf_20 and override 20 only if not in inc
        for k, v in stmts["cf"].items():
            merged[f"cf_{k}"] = v
            if k not in merged:
                merged[k] = v
        return merged
