# -*- coding: utf-8 -*-
"""Independent Benchmark Evaluator for all processed reports of a stock ticker."""

import os
import sys
import re
import json
import glob
import fitz
import argparse
from pathlib import Path
from typing import Dict, Any, List

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


DEFAULT_DATA_ROOT = Path(__file__).resolve().parents[1] / "BCTC_Done" / "Stock_universe"


def evaluate_ticker(ticker: str, start_year: int = 2020, end_year: int = 2026,
                    output_dir: str = None, data_root: str = None,
                    only_completed: bool = False) -> Dict[str, Any]:
    ticker = ticker.upper()
    data_root = Path(data_root) if data_root else DEFAULT_DATA_ROOT
    ticker_root = data_root / ticker
    output_root = Path(output_dir) if output_dir else ticker_root / f"{ticker}_output"
    pdf_files = glob.glob(str(ticker_root / f"{ticker}_raw" / "*.pdf"))

    target_filings = []
    for p in pdf_files:
        match = re.fullmatch(rf"{re.escape(ticker)}_(Q[1-4])_(20\d{{2}})", Path(p).stem.upper())
        if match:
            quarter, year = match.groups()
            year = int(year)
            if start_year <= year <= end_year:
                target_filings.append((p, year, quarter))

    q_order = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}
    target_filings.sort(key=lambda x: (x[1], q_order.get(x[2], 0)))

    if periods:
        requested_periods = {period.upper() for period in periods}
        invalid_periods = sorted(
            period for period in requested_periods
            if not re.fullmatch(r"Q[1-4]_20\d{2}", period)
        )
        if invalid_periods:
            raise ValueError(f"Invalid period key(s): {', '.join(invalid_periods)}")
        available_periods = {f"{quarter}_{year}" for _, year, quarter in target_filings}
        missing_periods = sorted(requested_periods - available_periods)
        if missing_periods:
            raise ValueError(f"Requested period(s) not found in source PDFs: {', '.join(missing_periods)}")
        target_filings = [
            filing for filing in target_filings
            if f"{filing[2]}_{filing[1]}" in requested_periods
        ]

    print(f"[*] BENCHMARK EVALUATION FOR TICKER: {ticker}")
    print(f"[*] Total target filings: {len(target_filings)}")

    filing_evaluations = []
    total_pages_pdf = 0
    total_pages_extracted = 0
    total_rules_passed = 0
    total_rules_evaluated = 0

    for pdf_path, year, quarter in target_filings:
        period_key = f"{quarter}_{year}"
        prefix = f"{ticker.lower()}_{quarter.lower()}_{year}"
        full_text_path = output_root / "full_text" / f"{prefix}_full_text.md"
        summary_path = output_root / "summary" / f"{prefix}_summary.md"

        has_full_text = full_text_path.is_file() and full_text_path.stat().st_size > 0
        has_summary = summary_path.is_file() and summary_path.stat().st_size > 0

        if only_completed and (not has_full_text or not has_summary):
            continue

        try:
            with fitz.open(pdf_path) as doc:
                pdf_page_count = len(doc)
        except Exception as exc:
            filing_evaluations.append({"period": period_key, "pdf_path": pdf_path,
                "pdf_pages": 0, "status": "FLAGGED", "extracted_pages": 0,
                "rules_passed": 0, "rules_total": 0,
                "issues": [f"Invalid/unreadable source PDF: {exc}"]})
            continue
        total_pages_pdf += pdf_page_count

        if not has_full_text or not has_summary:
            filing_evaluations.append({
                "period": period_key,
                "pdf_path": pdf_path,
                "pdf_pages": pdf_page_count,
                "status": "MISSING_OUTPUT",
                "extracted_pages": 0,
                "rules_passed": 0,
                "rules_total": 0,
                "issues": ["Output files not found"]
            })
            continue

        with open(full_text_path, "r", encoding="utf-8") as f:
            full_text = f.read()

        # Count extracted pages
        extracted_pages = len(re.findall(r"^##\s+Trang\s+\d+", full_text, re.IGNORECASE | re.MULTILINE))
        total_pages_extracted += extracted_pages

        with open(summary_path, "r", encoding="utf-8") as f:
            summary_text = f.read()

        # Extract accounting math trace
        rule_details = []
        rules_p = 0
        rules_t = 0

        # Try parsing structured summary line: "- **Tổng số quy tắc kiểm định đạt:** **11/12** quy tắc."
        summary_score_match = re.search(r"Tổng số quy tắc kiểm định đạt:\*\*\s*\*\*(\d+)/(\d+)\*\*", summary_text)
        
        # Parse individual rules: "RULE <NAME> (<DESC>): ... -> PASS/FAIL"
        rule_blocks = re.findall(r"RULE\s+([A-Z0-9_]+)\s*\((.*?)\):(.*?)(->\s*(?:PASS|FAIL))", summary_text, re.DOTALL)
        for r_name, r_desc, r_body, r_status in rule_blocks:
            passed = "PASS" in r_status.upper()
            rules_t += 1
            if passed:
                rules_p += 1
            rule_details.append({
                "rule": r_name,
                "passed": passed,
                "desc": r_desc.strip(),
                "body": r_body.strip()
            })

        if rules_t == 0 and summary_score_match:
            rules_p = int(summary_score_match.group(1))
            rules_t = int(summary_score_match.group(2))

        total_rules_passed += rules_p
        total_rules_evaluated += rules_t

        # Check headline KPIs
        kpi_matches = {
            "net_revenue": bool(re.search(r"Doanh thu thuần", summary_text, re.IGNORECASE)),
            "gross_profit": bool(re.search(r"Lợi nhuận gộp", summary_text, re.IGNORECASE)),
            "pat": bool(re.search(r"Lợi nhuận sau thuế", summary_text, re.IGNORECASE)),
            "total_assets": bool(re.search(r"Tổng tài sản", summary_text, re.IGNORECASE)),
            "net_debt": bool(re.search(r"Nợ vay ròng", summary_text, re.IGNORECASE)),
            "cfo": bool(re.search(r"Lưu chuyển tiền (thuần )?từ HĐKD|CFO", summary_text, re.IGNORECASE)),
        }

        issues = []
        if pdf_page_count > 0:
            if extracted_pages < pdf_page_count:
                issues.append(f"Incomplete page coverage: {extracted_pages}/{pdf_page_count}")
            if rules_t == 0:
                issues.append("CRITICAL: No accounting rules evaluated (0/0 rules found - possible table parsing failure)")
            elif rules_p < rules_t:
                failed_rules = [r["rule"] for r in rule_details if not r["passed"]]
                issues.append(f"Failed accounting rules: {failed_rules}")

            # False-pass prevention: zeroed-out KPIs
            if re.search(r"Tổng tài sản[^\n]*?[*:]+\s*\**0(?:\.00)?\s*VND\b", summary_text, re.IGNORECASE):
                issues.append("CRITICAL: Total assets is 0 VND (zeroed-out KPI)")
            if re.search(r"Doanh thu thuần[^\n]*?[*:]+\s*\**0(?:\.00)?\s*VND\b", summary_text, re.IGNORECASE) and re.search(r"Lợi nhuận sau thuế TNDN[^\n]*?[*:]+\s*(?:Đạt\s+)?\**0(?:\.00)?\s*VND\b", summary_text, re.IGNORECASE):
                issues.append("CRITICAL: Revenue and Net Profit are both 0 VND (zeroed-out KPI)")
        else:
            issues.append("Source PDF has 0 pages (empty scan in raw dataset)")

        placeholders = re.findall(r"(?<![,\d])(?:1,234,567|2,345,678|-?1,234)(?![,\d])", summary_text)
        if placeholders:
            issues.append(f"CRITICAL: Placeholder dummy values detected: {list(set(placeholders))}")

        if not all(kpi_matches.values()):
            missing_kpis = [k for k, v in kpi_matches.items() if not v]
            issues.append(f"Missing headline KPIs: {missing_kpis}")

        filing_evaluations.append({
            "period": period_key,
            "pdf_path": pdf_path,
            "pdf_pages": pdf_page_count,
            "extracted_pages": extracted_pages,
            "page_coverage": extracted_pages / pdf_page_count if pdf_page_count > 0 else 0,
            "rules_passed": rules_p,
            "rules_total": rules_t,
            "rule_details": rule_details,
            "kpis_found": kpi_matches,
            "status": "PASS" if not issues else "FLAGGED",
            "issues": issues
        })

    # Aggregated metrics
    page_cov = total_pages_extracted / total_pages_pdf if total_pages_pdf > 0 else 0
    rule_pass_rate = total_rules_passed / total_rules_evaluated if total_rules_evaluated > 0 else 0
    has_critical_failure = any(any("CRITICAL:" in iss for iss in f.get("issues", [])) for f in filing_evaluations)
    passed_production = (page_cov >= 0.98 and rule_pass_rate >= 0.90 and total_pages_extracted > 0 and not has_critical_failure)
    if only_completed:
        decision = "PASS (Milestone Healthy)" if passed_production else "FAIL (Milestone Issues Detected)"
    else:
        decision = "PASS (Production Ready)" if passed_production else "FAIL (Needs Improvement)"
    verdict_emoji = "🟢" if passed_production else "🔴"

    eval_result = {
        "ticker": ticker,
        "evaluator": "BENCHMARK_EVALUATOR (Agent 2)",
        "decision": decision,
        "verdict": f"{verdict_emoji} {decision}",
        "total_filings": len(filing_evaluations),
        "total_pdf_pages": total_pages_pdf,
        "total_extracted_pages": total_pages_extracted,
        "page_coverage": page_cov,
        "rules_passed": total_rules_passed,
        "rules_total": total_rules_evaluated,
        "rule_pass_rate": rule_pass_rate,
        "filings": filing_evaluations
    }

    # Generate Markdown Report
    verdict_icon = "🟢" if "PASS" in eval_result["decision"] else "🔴"
    report_title = "Milestone Benchmark Audit (In-Progress)" if only_completed else "Independent Benchmark Evaluation"
    md_report = f"""# {report_title}: {ticker} (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `{ticker}`
- **Filing Count Audited:** {len(filing_evaluations)}
- **Overall Verdict:** **{verdict_icon} {eval_result['decision']}**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **{page_cov * 100:.1f}%** ({total_pages_extracted}/{total_pages_pdf} pages) | {'🟢' if page_cov >= 0.99 else '🔴'} |
| Accounting Identities Pass Rate | 100% | **{rule_pass_rate * 100:.1f}%** ({total_rules_passed}/{total_rules_evaluated} rules) | {'🟢' if rule_pass_rate >= 0.90 else '🟡'} |
| Total Filings Processed | {len(target_filings)} | **{sum(1 for f in filing_evaluations if f['status'] != 'MISSING_OUTPUT')}/{len(target_filings)}** | {'🟢' if sum(1 for f in filing_evaluations if f['status'] != 'MISSING_OUTPUT') == len(target_filings) else '🔴'} |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
"""
    for fe in filing_evaluations:
        period = fe["period"]
        p_pages = fe["pdf_pages"]
        e_pages = fe.get("extracted_pages", 0)
        rp = fe.get("rules_passed", 0)
        rt = fe.get("rules_total", 0)
        st = "🟢 PASS" if fe["status"] == "PASS" else ("🟡 FLAGGED" if fe["status"] == "FLAGGED" else "🔴 MISSING")
        issues_str = "; ".join(fe.get("issues", [])) if fe.get("issues") else "None (100% Balanced)"
        md_report += f"| {period} | {p_pages} | {e_pages} | {rp}/{rt} | {st} | {issues_str} |\n"

    md_report += f"""
---

## 3. Detailed Audit Notes & Anomaly Analysis
"""
    for fe in filing_evaluations:
        if fe.get("issues"):
            md_report += f"\n### Anomaly in {fe['period']}:\n"
            for iss in fe["issues"]:
                md_report += f"- {iss}\n"
            if fe.get("rule_details"):
                md_report += "#### Failed Rule Math Traces:\n"
                for rd in fe["rule_details"]:
                    if not rd["passed"]:
                        md_report += f"- `{rd['rule']}`: {rd['desc']}\n"

    # Save reports
    evaluation_dir = output_root / "evaluation"
    evaluation_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_milestone_evaluation" if only_completed else "_evaluation"
    report_md_path = str(evaluation_dir / f"{ticker}{suffix}.md")
    report_json_path = str(evaluation_dir / f"{ticker}{suffix}.json")

    with open(report_md_path, "w", encoding="utf-8") as f:
        f.write(md_report)

    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(eval_result, f, ensure_ascii=False, indent=2)

    # Keep the legacy unsuffixed paths as the latest evaluation for existing consumers.
    if checkpoint is not None:
        (evaluation_dir / f"{ticker}_evaluation.md").write_text(md_report, encoding="utf-8")
        with open(evaluation_dir / f"{ticker}_evaluation.json", "w", encoding="utf-8") as f:
            json.dump(eval_result, f, ensure_ascii=False, indent=2)

    print(f"\n[+] Audit Report saved to: {report_md_path}")
    print(f"[+] Audit JSON saved to: {report_json_path}")
    return eval_result


def main():
    parser = argparse.ArgumentParser(description="Evaluate filings for a ticker")
    parser.add_argument("--ticker", type=str, required=True, help="Stock ticker (e.g., HPG)")
    parser.add_argument("--start-year", type=int, default=2020)
    parser.add_argument("--end-year", type=int, default=2026)
    parser.add_argument("--output-dir", type=str, default=None, help="Ticker output root (defaults to canonical data tree)")
    parser.add_argument("--data-root", type=str, default=str(DEFAULT_DATA_ROOT))
    parser.add_argument("--only-completed", action="store_true",
                        help="Only evaluate filings that have finished extraction (for milestone QA)")

    args = parser.parse_args()
    evaluate_ticker(args.ticker, args.start_year, args.end_year, args.output_dir, args.data_root, args.only_completed)


if __name__ == "__main__":
    main()
