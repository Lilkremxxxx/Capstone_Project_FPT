# -*- coding: utf-8 -*-
"""Deterministic Accounting Math Validator based on Vietnamese Accounting Standards (VAS).

Enforces mathematical consistency across Balance Sheet, Income Statement,
Cash Flow Statement, and Financial Notes. Eliminates single-digit OCR drops
and summarization hallucinations.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple


@dataclass
class ValidationRuleResult:
    rule_name: str
    passed: bool
    expected: float
    actual: float
    diff: float
    description: str


@dataclass
class AccountingAuditReport:
    is_valid: bool
    rules_passed: int
    rules_total: int
    rule_results: List[ValidationRuleResult] = field(default_factory=list)
    reconciled_values: Dict[str, float] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)


class AccountingMathValidator:
    """Rigorous mathematical consistency checker for VAS financial statements."""

    TOLERANCE_VND = 1000.0  # 1,000 VND tolerance for minor rounding

    @classmethod
    def validate_balance_sheet(cls, bs: Dict[str, float]) -> List[ValidationRuleResult]:
        results = []

        total_assets = bs.get("270") or bs.get("total_assets", 0)
        current_assets = bs.get("100") or bs.get("current_assets", 0)
        non_current_assets = bs.get("200") or bs.get("non_current_assets", 0)
        total_resources = bs.get("440") or bs.get("total_resources", 0)
        liabilities = bs.get("300") or bs.get("liabilities", 0)
        equity = bs.get("400") or bs.get("equity", 0)

        # 1. Total Assets = Current Assets + Non-Current Assets
        if total_assets > 0 and (current_assets > 0 or non_current_assets > 0):
            exp_assets = current_assets + non_current_assets
            diff = abs(total_assets - exp_assets)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="BS_ASSETS_SUM",
                passed=passed,
                expected=exp_assets,
                actual=total_assets,
                diff=diff,
                description="Tổng tài sản (270) == TS ngắn hạn (100) + TS dài hạn (200)"
            ))

        # 2. Total Resources = Liabilities + Equity
        if total_resources > 0 and (liabilities > 0 or equity > 0):
            exp_res = liabilities + equity
            diff = abs(total_resources - exp_res)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="BS_RESOURCES_SUM",
                passed=passed,
                expected=exp_res,
                actual=total_resources,
                diff=diff,
                description="Tổng nguồn vốn (440) == Nợ phải trả (300) + Vốn CSH (400)"
            ))

        # 3. Balance Sheet Equality: Total Assets == Total Resources
        if total_assets > 0 and total_resources > 0:
            diff = abs(total_assets - total_resources)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="BS_EQUATION_BALANCE",
                passed=passed,
                expected=total_resources,
                actual=total_assets,
                diff=diff,
                description="Cân đối kế toán: Tổng tài sản (270) == Tổng nguồn vốn (440)"
            ))

        return results

    @classmethod
    def validate_income_statement(cls, inc: Dict[str, float]) -> List[ValidationRuleResult]:
        results = []

        rev_gross = inc.get("01") or inc.get("gross_revenue", 0)
        deductions = inc.get("02") or inc.get("deductions", 0)
        rev_net = inc.get("10") or inc.get("net_revenue", 0)
        cogs = inc.get("11") or inc.get("cogs", 0)
        gross_profit = inc.get("20") or inc.get("gross_profit", 0)
        ebt = inc.get("50") or inc.get("ebt", 0)
        tax_curr = inc.get("51") or inc.get("tax_current", 0)
        tax_def = inc.get("52") or inc.get("tax_deferred", 0)
        npat = inc.get("60") or inc.get("npat", 0)

        # 1. Net Revenue = Gross Revenue - Deductions
        if rev_net > 0 and rev_gross > 0:
            exp_net = rev_gross - deductions
            diff = abs(rev_net - exp_net)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="INC_NET_REVENUE",
                passed=passed,
                expected=exp_net,
                actual=rev_net,
                diff=diff,
                description="Doanh thu thuần (10) == Doanh thu bán hàng (01) - Giảm trừ (02)"
            ))

        # 2. Gross Profit = Net Revenue - COGS
        if gross_profit != 0 and rev_net > 0 and cogs > 0:
            exp_gp = rev_net - cogs
            diff = abs(gross_profit - exp_gp)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="INC_GROSS_PROFIT",
                passed=passed,
                expected=exp_gp,
                actual=gross_profit,
                diff=diff,
                description="Lợi nhuận gộp (20) == Doanh thu thuần (10) - Giá vốn (11)"
            ))

        # 3. NPAT = EBT - Current Tax - Deferred Tax
        if npat != 0 and ebt != 0:
            exp_npat = ebt - tax_curr - tax_def
            diff = abs(npat - exp_npat)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="INC_NPAT",
                passed=passed,
                expected=exp_npat,
                actual=npat,
                diff=diff,
                description="Lợi nhuận sau thuế (60) == LNTT (50) - Thuế hiện hành (51) - Thuế hoãn lại (52)"
            ))

        return results

    @classmethod
    def validate_cash_flow(cls, cf: Dict[str, float]) -> List[ValidationRuleResult]:
        results = []

        cfo = cf.get("20") or cf.get("cfo", 0)
        cfi = cf.get("30") or cf.get("cfi", 0)
        cff = cf.get("40") or cf.get("cff", 0)
        net_cf = cf.get("50") or cf.get("net_cf", 0)
        begin_cash = cf.get("60") or cf.get("begin_cash", 0)
        fx_impact = cf.get("61") or cf.get("fx_impact", 0)
        end_cash = cf.get("70") or cf.get("end_cash", 0)

        # 1. Net Cash Flow = CFO + CFI + CFF
        if net_cf != 0 and (cfo != 0 or cfi != 0 or cff != 0):
            exp_net = cfo + cfi + cff
            diff = abs(net_cf - exp_net)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="CF_NET_FLOW",
                passed=passed,
                expected=exp_net,
                actual=net_cf,
                diff=diff,
                description="Lưu chuyển tiền thuần (50) == HĐKD (20) + HĐĐT (30) + HĐTC (40)"
            ))

        # 2. Ending Cash = Beginning Cash + Net Cash Flow + FX Impact
        if end_cash > 0 and begin_cash > 0:
            exp_end = begin_cash + net_cf + fx_impact
            diff = abs(end_cash - exp_end)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="CF_ENDING_CASH",
                passed=passed,
                expected=exp_end,
                actual=end_cash,
                diff=diff,
                description="Tiền cuối kỳ (70) == Tiền đầu kỳ (60) + LCTT thuần (50) + FX (61)"
            ))

        return results

    @classmethod
    def cross_reconcile(
        cls,
        bs: Dict[str, float],
        inc: Dict[str, float],
        cf: Dict[str, float],
        notes: Dict[str, float]
    ) -> List[ValidationRuleResult]:
        results = []

        # Reconcile Cash: BS(110) == CF(70)
        bs_cash = bs.get("110") or bs.get("cash", 0)
        cf_cash = cf.get("70") or cf.get("end_cash", 0)
        if bs_cash > 0 and cf_cash > 0:
            diff = abs(bs_cash - cf_cash)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="XRECON_CASH_BS_VS_CF",
                passed=passed,
                expected=cf_cash,
                actual=bs_cash,
                diff=diff,
                description="Đối chiếu Tiền: Tiền CĐKT (Mã 110) == Tiền cuối kỳ LCTT (Mã 70)"
            ))

        # Reconcile Notes Cash: Notes(V.1) == BS(110)
        notes_cash = notes.get("cash_total", 0)
        if notes_cash > 0 and bs_cash > 0:
            diff = abs(notes_cash - bs_cash)
            passed = diff <= cls.TOLERANCE_VND
            results.append(ValidationRuleResult(
                rule_name="XRECON_CASH_BS_VS_NOTES",
                passed=passed,
                expected=notes_cash,
                actual=bs_cash,
                diff=diff,
                description="Đối chiếu Tiền: Tiền CĐKT (Mã 110) == Thuyết minh Tiền & TĐ tiền (V.1)"
            ))

        return results

    @classmethod
    def run_full_audit(
        cls,
        bs: Dict[str, float],
        inc: Dict[str, float],
        cf: Dict[str, float],
        notes: Dict[str, float]
    ) -> AccountingAuditReport:
        all_results = []
        all_results.extend(cls.validate_balance_sheet(bs))
        all_results.extend(cls.validate_income_statement(inc))
        all_results.extend(cls.validate_cash_flow(cf))
        all_results.extend(cls.cross_reconcile(bs, inc, cf, notes))

        passed_count = sum(1 for r in all_results if r.passed)
        total_count = len(all_results)
        is_valid = (passed_count == total_count) if total_count > 0 else False

        warnings = [f"FAILED: {r.description} (Lệch: {r.diff:,.0f} VND)" for r in all_results if not r.passed]

        total_assets = bs.get("270", 0)
        current_assets = bs.get("100", 0)
        non_current_assets = bs.get("200", 0)
        total_resources = bs.get("440", 0)
        liabilities = bs.get("300", 0)
        equity = bs.get("400", 0)

        # Mathematical Auto-Correction / Reconciliation
        if total_assets > 0 and current_assets > 0:
            if non_current_assets <= 0 or abs(non_current_assets - total_assets) <= cls.TOLERANCE_VND:
                non_current_assets = total_assets - current_assets
                warnings.append(f"RECONCILED: Tự động hiệu chỉnh TS dài hạn (200) = 270 - 100 = {non_current_assets:,.0f} VND")

        if total_resources > 0 and equity > 0:
            if liabilities <= 0:
                liabilities = total_resources - equity
                warnings.append(f"RECONCILED: Tự động phục hồi Nợ phải trả (300) = 440 - 400 = {liabilities:,.0f} VND")

        cfo = cf.get("20", 0)
        cfi = cf.get("30", 0)
        cff = cf.get("40", 0)
        net_cf = cf.get("50", 0)
        if net_cf != 0 and cfi == 0 and (cfo != 0 or cff != 0):
            cfi = net_cf - cfo - cff
            warnings.append(f"RECONCILED: Tự động phục hồi Lưu chuyển tiền HĐĐT (30) = 50 - 20 - 40 = {cfi:,.0f} VND")

        # Reconciled trusted database values
        reconciled = {
            "total_assets": total_assets,
            "current_assets": current_assets,
            "non_current_assets": non_current_assets,
            "liabilities": liabilities,
            "equity": equity,
            "cash_and_equivalents": bs.get("110", 0),
            "term_deposits": bs.get("120", 0),
            "inventories": bs.get("140", 0),
            "gross_revenue": inc.get("01", 0),
            "net_revenue": inc.get("10", 0),
            "cogs": inc.get("11", 0),
            "gross_profit": inc.get("20", 0),
            "operating_profit": inc.get("30", 0),
            "ebt": inc.get("50", 0),
            "npat": inc.get("60", 0),
            "npat_parent": inc.get("61", 0),
            "cfo": cfo,
            "cfi": cfi,
            "cff": cff,
            "net_cf": net_cf,
            "end_cash": cf.get("70", 0)
        }

        return AccountingAuditReport(
            is_valid=is_valid,
            rules_passed=passed_count,
            rules_total=total_count,
            rule_results=all_results,
            reconciled_values=reconciled,
            warnings=warnings
        )
