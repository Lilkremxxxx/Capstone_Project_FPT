# -*- coding: utf-8 -*-
"""Deterministic regression test suite for financial statement processing engine."""

import unittest
from financial_pipeline.src.processing.table_parser import TableValueParser
from financial_pipeline.src.pipeline.accounting_math_validator import AccountingMathValidator
from process_bctc import detect_extraction_anomaly


class TestFinancialRegressionSuite(unittest.TestCase):

    def test_negative_parentheses(self):
        """Test that negative numbers in accounting parentheses are normalized to negative floats."""
        raw_val = "(657.601.355.178)"
        parsed = TableValueParser.parse_number(raw_val)
        self.assertEqual(parsed, -657601355178.0)

        raw_dash = "-30.143.469.005.604"
        parsed_dash = TableValueParser.parse_number(raw_dash)
        self.assertEqual(parsed_dash, -30143469005604.0)

    def test_parent_pat_plus_nci_strict_identity(self):
        """Test that IS_004 strictly fails if NCI is missing when parent != total."""
        validator = AccountingMathValidator()

        # Case 1: Unbalanced (NCI is 0, parent != total) -> Must FAIL
        inc_unbalanced = {
            "60": 2160265289642.0,
            "61": 1798030863528.0,
            "62": 0.0
        }
        res_fail = validator.validate_income_statement(inc_unbalanced)
        rule_004 = next(r for r in res_fail if r.rule_name == "IS_SHAREHOLDERS")
        self.assertFalse(rule_004.passed, "IS_004 must strictly fail when NCI is missing")
        self.assertEqual(rule_004.diff, 362234426114.0)

        # Case 2: Balanced -> Must PASS
        inc_balanced = {
            "60": 2809591678365.0,
            "61": 2806801098966.0,
            "62": 2790579399.0
        }
        res_pass = validator.validate_income_statement(inc_balanced)
        rule_pass = next(r for r in res_pass if r.rule_name == "IS_SHAREHOLDERS")
        self.assertTrue(rule_pass.passed, "IS_004 must pass when parent + nci == total")
        self.assertEqual(rule_pass.diff, 0.0)

    def test_hyphen_not_empty_row_in_anomaly_detector(self):
        """Test that accounting rows containing hyphens (-) are NOT falsely rejected as empty rows."""
        sample_equity_table = """
| Khoản mục | Vốn góp | Thặng dư | Quỹ ĐTPT | LNST CPP | NCI | Tổng cộng |
|---|---|---|---|---|---|---|
| Số dư đầu năm | 58.147.857.000.000 | 3.211.560.416.270 | 834.782.434.216 | 33.833.829.973.987 | 105.562.146.315 | 96.112.939.615.783 |
| Góp vốn | - | - | - | - | 700.000.000 | 700.000.000 |
| Trả lại vốn góp | - | - | - | - | (2.473.080.000) | (2.473.080.000) |
| Lợi nhuận trong kỳ | - | - | - | 6.835.064.334.356 | (34.676.019.275) | 6.800.388.315.081 |
| Trả cổ tức bằng cổ phiếu | - | - | - | - | - | - |
| Trả cổ tức bằng tiền | - | - | - | - | (3.354.678.858) | (3.354.678.858) |
| Thanh lý công ty con | - | - | - | (16.747.035.416) | (111.546.096) | (108.988.327) |
| Trích quỹ khen thưởng | - | - | - | (63.643.584.405) | (6.415.595) | (63.650.000.000) |
| Phân bổ quỹ đầu tư | - | - | - | - | - | - |
| Số dư cuối kỳ | 58.147.857.000.000 | 3.211.560.416.270 | 818.200.313.964 | 40.593.031.662.656 | 65.769.846.489 | 102.836.419.239.379 |
"""
        is_anomaly, reason = detect_extraction_anomaly(sample_equity_table)
        self.assertFalse(is_anomaly, f"Table with valid hyphens should not be flagged as anomaly, got: {reason}")

    def test_cash_flow_mathematical_consistency(self):
        """Test Cash Flow ending cash identity and cross-reconciliation."""
        bs = {"110": 6887646139852.0}
        cf = {
            "20": 7026535898903.0,
            "30": -30143469005604.0,
            "40": 17752090354625.0,
            "50": -5364842752076.0,
            "60": 12252001160884.0,
            "61": 487731044.0,
            "70": 6887646139852.0
        }
        report = AccountingMathValidator.run_full_audit(bs, {}, cf, {"cash_total": 6887646139852.0})

        cf_net = next(r for r in report.rule_results if r.rule_name == "CF_NET_FLOW")
        cf_end = next(r for r in report.rule_results if r.rule_name == "CF_ENDING_CASH")
        xrecon = next(r for r in report.rule_results if r.rule_name == "XRECON_CASH_BS_VS_CF")

        self.assertTrue(cf_net.passed, "CF_NET_FLOW must pass")
        self.assertTrue(cf_end.passed, "CF_ENDING_CASH must pass")
        self.assertTrue(xrecon.passed, "XRECON_CASH_BS_VS_CF must pass")

    def test_detect_legacy_fake_schema(self):
        """Test that fake balance sheet schema forced onto narrative pages is flagged as anomaly."""
        fake_prose_page = """
| Khoản mục / Chỉ tiêu | Mã số | Thuyết minh | Số cuối kỳ (hoặc Kỳ này) | Số đầu kỳ (hoặc Kỳ trước) |
|---|---|---|---|---|
| Tài sản ngắn hạn | | | | |
| Tiền và tương đương tiền | | | | |
Nguyên tắc ghi nhận các khoản phải thu: Khách hàng mua chịu...
"""
        is_anomaly, reason = detect_extraction_anomaly(fake_prose_page)
        self.assertTrue(is_anomaly, "Fake balance sheet schema on narrative page must be flagged as anomaly")
        self.assertIn("FAKE", reason.upper())

    def test_detect_truncated_income_statement(self):
        """Test that an Income Statement truncated before Mã 60/61 is flagged as anomaly."""
        truncated_is = """
### BÁO CÁO KẾT QUẢ HOẠT ĐỘNG KINH DOANH
| Chỉ tiêu | Mã số | TM | Quý 1 Năm nay | Quý 1 Năm trước |
|---|---|---|---|---|
| Doanh thu bán hàng | 01 | 25 | 14.093.297.397.476 | 11.683.021.258.544 |
| Doanh thu thuần | 10 | 25 | 14.092.928.413.699 | 11.681.378.883.303 |
| Lợi nhuận gộp | 20 | - | 5.510.465.680.087 | 4.567.879.000.694 |
| Lợi nhuận trước thuế | 50 | - | 2.533.582.054.552 | 2.120.643.647.098 |
| Chi phí thuế hiện hành | 51 | - | 389.755.423.988 | 308.330.144.701 |
| Chi phí thuế hoãn lại | 52 | - | (16.438.659.078) | 2.514.048.503 |
"""
        is_anomaly, reason = detect_extraction_anomaly(truncated_is)
        self.assertTrue(is_anomaly, "Truncated income statement missing Mã 60/61 must be flagged")
        self.assertIn("TRUNCATED", reason.upper())

    def test_detect_unclosed_table_row(self):
        """Test that a table ending mid-number without closing pipe is flagged."""
        unclosed_table = """
| Chỉ tiêu | Mã số | TM | Năm nay | Năm trước |
|---|---|---|---|---|
| Doanh thu bán hàng | 01 | 25 | 14.093.297.397.476 | 11.683.021.258.544 |
| Doanh thu thuần | 10 | 25 | 14.092.928.413.699 | 11.681.378.883.303 |
| Lợi nhuận sau thuế | 60 | - | 2.160.265.289.642 | 1.809.799.453.894 |
| - Cổ đông mẹ | 61 | - | 1.798.030.863.528 | 1.493.562.580.890 | 1.798.
"""
        is_anomaly, reason = detect_extraction_anomaly(unclosed_table)
        self.assertTrue(is_anomaly, "Unclosed table row cut off mid-number must be flagged")
        self.assertIn("TRUNCATED", reason.upper())

    def test_income_statement_signed_deductions_and_tax(self):
        """Test that signed negative deductions, COGS, and tax benefits/expenses are validated correctly."""
        inc = {
            "01": 34793923302149.0,
            "02": -220002524817.0,  # Negative float from (220.002.524.817)
            "10": 34573920777332.0,
            "11": -27986951875213.0, # Negative float from (27.986.951.875.213)
            "20": 6586968902119.0,
            "50": 1035471253998.0,
            "51": -200117379723.0,
            "52": 16790252015.0,
            "60": 852144126290.0,
            "61": 847004382205.0,
            "62": 5139744085.0
        }
        validator = AccountingMathValidator()
        res = validator.validate_income_statement(inc)
        r_rev = next(r for r in res if r.rule_name == "INC_NET_REVENUE")
        r_gp = next(r for r in res if r.rule_name == "INC_GROSS_PROFIT")
        r_npat = next(r for r in res if r.rule_name == "INC_NPAT")
        r_sh = next(r for r in res if r.rule_name == "IS_SHAREHOLDERS")

        self.assertTrue(r_rev.passed, "Net revenue should pass with signed deductions")
        self.assertTrue(r_gp.passed, "Gross profit should pass with signed COGS")
        self.assertTrue(r_npat.passed, "NPAT should pass with signed tax")
        self.assertTrue(r_sh.passed, "Shareholders allocation should pass")

    def test_balance_sheet_deterministic_reconciliation(self):
        """Test that TableValueParser deterministic balance sheet reconciliation resolves missing/shifted codes."""
        markdown_text = """
## TRANG 01
| Mã số | TÀI SẢN | Thuyết minh | Số cuối năm |
|---|---|---|---|
| 200 | B. TÀI SẢN DÀI HẠN | | 4.444.515.969.194 |
| 270 | TỔNG CỘNG TÀI SẢN | | 70.218.709.730.062 |

## TRANG 02
| Mã số | NGUỒN VỐN | Thuyết minh | Số cuối năm |
|---|---|---|---|
| 400 | D. VỐN CHỦ SỞ HỮU | | 28.121.576.823.855 |
| 440 | TỔNG CỘNG NGUỒN VỐN | | 70.218.709.730.062 |
"""
        stmts = TableValueParser.parse_all_statements(markdown_text)
        bs = stmts["bs"]
        # Mã 100 should be derived as 270 - 200 = 65.774.193.760.868
        self.assertEqual(bs.get("100"), 65774193760868.0)
        # Mã 300 should be derived as 440 - 400 = 42.097.132.906.207
        self.assertEqual(bs.get("300"), 42097132906207.0)


if __name__ == "__main__":
    unittest.main()

