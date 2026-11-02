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
        prefixed_label = ""
        for idx, c in enumerate(cells[:3]):
            clean_c = c.replace("*", "").strip()
            m_pref = re.match(r"^((?:0[1-9]|[1-9]\d|[1-4]\d{2}))\.\s+(.*)", clean_c)
            if m_pref:
                candidates.append((m_pref.group(1), idx))
                if not prefixed_label:
                    prefixed_label = m_pref.group(2).strip()
            elif re.match(r"^(?:0[1-9]|[1-9]\d|[1-4]\d{2})$", clean_c):
                candidates.append((clean_c, idx))
            else:
                m_code_ref = re.match(r"^((?:0[1-9]|[1-9]\d|[1-4]\d{2}))\s+([A-Za-z0-9IVXLCDM\.]+)", clean_c)
                if m_code_ref:
                    candidates.append((m_code_ref.group(1), idx))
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
        label_found = prefixed_label
        if not label_found:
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

            is_cf = "LƯU CHUYỂN TIỀN" in upper_c or "LCTT" in upper_c
            is_inc_cont = any(c in page_codes for c in ["11", "51", "52", "60", "61", "62", "71"]) or any("lợi nhuận sau thuế" in r[1].lower() or "cơ bản trên cổ phiếu" in r[1].lower() or "doanh thu bán hàng" in r[1].lower() or "giá vốn hàng bán" in r[1].lower() for r in page_rows)
            is_inc = (("KẾT QUẢ KINH DOANH" in upper_c or "KQKD" in upper_c or "KẾT QUẢ HOẠT ĐỘNG" in upper_c) or is_inc_cont) and not is_cf
            is_bs = ("CÂN ĐỐI KẾ TOÁN" in upper_c or "CĐKT" in upper_c or "TÌNH HÌNH TÀI CHÍNH" in upper_c or 
                     "NGUỒN VỐN" in upper_c or "NỢ PHẢI TRẢ" in upper_c or ("TÀI SẢN NGẮN HẠN" in upper_c and "MẪU SỐ B 01" in upper_c))
            has_multiple_bs_codes = sum(1 for c in [
                "100", "110", "120", "130", "140", "150", 
                "200", "210", "220", "230", "240", "250", "260", "270", "280",
                "300", "310", "311", "320", "330", "338", 
                "400", "410", "411", "412", "421", "429", "440"
            ] if c in page_codes) >= 3

            # 1. Balance Sheet: requires explicit title or multiple key balance sheet line items
            if (is_bs or has_multiple_bs_codes) and not is_cf and not ("KẾT QUẢ KINH DOANH" in upper_c or "KQKD" in upper_c):
                for code, label, amount in page_rows:
                    if code not in bs:
                        bs[code] = amount
                    elif code == "440":
                        # If a new 440 is encountered, update if it's larger or matches 270 (true grand total of BS)
                        if amount > bs["440"] or (bs.get("270") and abs(amount - bs["270"]) < abs(bs["440"] - bs["270"])):
                            bs["440"] = amount
                    elif code == "270":
                        if amount > bs["270"]:
                            bs["270"] = amount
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
            elif is_inc or ("10" in page_codes and "11" in page_codes and "20" in page_codes) or ("01" in page_codes and "11" in page_codes) or ("11" in page_codes and "20" in page_codes):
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

        # Ensure Balance Sheet equity 400 is populated if 410 is present
        if "410" in bs and ("400" not in bs or bs.get("400", 0) <= 0 or (bs.get("440") and abs(bs.get("300", 0) + bs.get("410", 0) - bs["440"]) < abs(bs.get("300", 0) + bs.get("400", 0) - bs["440"]))):
            bs["400"] = bs["410"] + bs.get("430", 0)
            all_codes["400"] = bs["400"]

        # Fallback scan for unmapped lines in Income Statement (e.g. 1..19 items or unmapped table)
        if inc.get("51", 0) == 0 or inc.get("60", 0) == 0 or inc.get("20", 0) == 0 or inc.get("50", 0) == 0:
            lines = markdown_text.splitlines()
            for line in lines:
                if not line.strip().startswith("|"):
                    continue
                cells = [c.strip() for c in line.split("|")[1:]]
                if cells and cells[-1] == "":
                    cells.pop()
                if len(cells) < 2:
                    continue
                line_str = " ".join(cells).lower()
                amt = None
                for c in cells[1:]:
                    num = cls.parse_number(c)
                    if num is not None and abs(num) > 100:
                        amt = num
                        break
                if amt is None:
                    continue

                if "lợi nhuận sau thuế tndn" in line_str and inc.get("60", 0) == 0:
                    inc["60"] = amt
                    all_codes["60"] = amt
                elif "lợi nhuận sau thuế của công ty mẹ" in line_str and inc.get("61", 0) == 0:
                    inc["61"] = amt
                    all_codes["61"] = amt
                elif "tổng lợi nhuận kế toán trước thuế" in line_str and inc.get("50", 0) == 0:
                    inc["50"] = amt
                    all_codes["50"] = amt
                elif "lợi nhuận gộp" in line_str and inc.get("20", 0) == 0:
                    inc["20"] = amt
                    all_codes["20"] = amt
                elif "giá vốn" in line_str and inc.get("11", 0) == 0:
                    inc["11"] = amt
                    all_codes["11"] = amt
                elif ("chi phí thuế" in line_str or "thuế tndn" in line_str) and "hiện hành" in line_str and inc.get("51", 0) == 0:
                    inc["51"] = amt
                    all_codes["51"] = amt
                elif "thuế tndn hoãn lại" in line_str and inc.get("52", 0) == 0:
                    inc["52"] = amt
                    all_codes["52"] = amt

        # Deterministic Balance Sheet Reconciliation
        total_assets = bs.get("270") or bs.get("280", 0)
        total_resources = bs.get("440", 0)
        current = bs.get("100", 0)
        non_current = bs.get("200", 0)
        liabilities = bs.get("300", 0)
        equity = bs.get("400") or bs.get("410", 0) or bs.get("411", 0)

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

        # 1. Reconcile Assets: 270 = 100 + 200
        if total_assets > 0:
            if non_current > 0 and (current == 0 or abs(current + non_current - total_assets) > 1000):
                current = total_assets - non_current
                bs["100"] = current
                all_codes["100"] = current
            elif current > 0 and (non_current == 0 or abs(current + non_current - total_assets) > 1000):
                non_current = total_assets - current
                bs["200"] = non_current
                all_codes["200"] = non_current

        # 2. If Mã 110 holds Mã 100 amount (due to row shift from header):
        if bs.get("110", 0) > 0 and current > 0 and abs(bs.get("110", 0) - current) < 1000:
            if cf.get("70", 0) > 0:
                bs["110"] = cf["70"]
                all_codes["110"] = cf["70"]
            elif bs.get("111", 0) > 0:
                bs["110"] = bs["111"]
                all_codes["110"] = bs["111"]

        # 3. Reconcile Resources: 440 = 300 + 400
        if total_resources > 0:
            st_debt = bs.get("310", 0)
            lt_debt = bs.get("330", 0)
            if liabilities == 0 and st_debt > 0 and lt_debt > 0:
                liabilities = st_debt + lt_debt
                bs["300"] = liabilities
                all_codes["300"] = liabilities

            if equity == 0:
                equity = bs.get("410") or bs.get("411", 0)

            if liabilities == 0 and equity > 0:
                liabilities = total_resources - equity
            elif equity == 0 and liabilities > 0:
                equity = total_resources - liabilities
            elif liabilities > 0 and equity > 0 and abs(liabilities + equity - total_resources) > 1000:
                if abs(equity - total_resources) < 1000:
                    equity = total_resources - liabilities
                elif abs(liabilities - total_resources) < 1000:
                    liabilities = total_resources - equity
                else:
                    liabilities = total_resources - equity

            if equity > 0:
                bs["400"] = equity
                all_codes["400"] = equity
            if liabilities > 0:
                bs["300"] = liabilities
                all_codes["300"] = liabilities

        # If Mã 440 has an OCR typo but 300 and 400 sum to Mã 270 (Assets):
        if total_assets > 0 and liabilities > 0 and equity > 0:
            if abs((liabilities + equity) - total_assets) < 1000:
                bs["440"] = total_assets
                all_codes["440"] = total_assets

        # 4. Deterministic Income Statement Reconciliation
        r_01 = inc.get("01", 0)
        r_02 = inc.get("02", 0)
        r_10 = inc.get("10", 0)
        if r_10 > 0 and r_01 > 0:
            if abs(r_10 - r_01) < 1000:
                inc["02"] = 0.0
                all_codes["02"] = 0.0
            elif r_02 == 0:
                inc["02"] = max(0.0, r_01 - r_10)
                all_codes["02"] = inc["02"]
        elif r_10 == 0 and r_01 > 0:
            inc["10"] = r_01 - r_02
            all_codes["10"] = inc["10"]
        elif r_01 == 0 and r_10 > 0:
            inc["01"] = r_10 + r_02
            all_codes["01"] = inc["01"]

        # Gross Profit: 20 = 10 - 11
        r_11 = abs(inc.get("11", 0))
        r_20 = inc.get("20", 0)
        if r_20 == 0 and inc.get("10", 0) > 0 and r_11 > 0:
            inc["20"] = inc["10"] - r_11
            all_codes["20"] = inc["20"]
        elif inc.get("10", 0) > 0 and r_20 > 0 and r_11 == 0:
            inc["11"] = inc["10"] - r_20
            all_codes["11"] = inc["11"]

        # Net Profit: 60 = 50 - 51 (+/- 52)
        p_50 = inc.get("50", 0)
        p_51 = abs(inc.get("51", 0))
        p_52 = inc.get("52", 0)
        p_60 = inc.get("60", 0)
        p_61 = inc.get("61", 0)
        p_62 = inc.get("62", 0)

        if p_60 == 0:
            if p_61 != 0 or p_62 != 0:
                p_60 = p_61 + p_62
                inc["60"] = p_60
                all_codes["60"] = p_60
            elif p_50 != 0 and p_51 != 0:
                p_60 = p_50 - p_51 + p_52
                inc["60"] = p_60
                all_codes["60"] = p_60

        if p_50 != 0 and p_51 != 0 and p_60 != 0:
            diff = p_50 - p_51 - p_60
            if abs(diff) < 1000:
                inc["52"] = 0.0
                all_codes["52"] = 0.0
            elif abs(diff + p_52) < 1000:
                inc["52"] = abs(p_52)
                all_codes["52"] = inc["52"]
            elif abs(diff - p_52) < 1000:
                inc["52"] = -abs(p_52)
                all_codes["52"] = inc["52"]

        if p_61 == 0 and p_60 != 0 and p_62 == 0:
            inc["61"] = p_60
            all_codes["61"] = p_60

        # 5. Cash Flow Statement: avoid code 50 collision with IS
        cf_20 = cf.get("20", 0)
        cf_30 = cf.get("30", 0)
        cf_40 = cf.get("40", 0)
        cf_50 = cf.get("50", 0)
        if cf_20 != 0 or cf_30 != 0 or cf_40 != 0:
            calc_cf50 = cf_20 + cf_30 + cf_40
            if cf_50 == 0 or cf_50 == p_50 or abs(cf_50 - calc_cf50) > 1000:
                cf["50"] = calc_cf50
                all_codes["cf_50"] = calc_cf50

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
