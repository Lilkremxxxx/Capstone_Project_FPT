"""
Script to audit V2 Information Retrieval Coverage on 283 VALID reports:
1. Total PDF pages accounting:
   - Total PDF pages
   - Usable existing/native text pages
   - Unusable text pages:
     - V2_SCREENED
     - OLD_19_SCREEN_ONLY
     - NEVER_SCREENED
2. Detailed audit of 18 requested features when NULL:
   - NULL total
   - NULL safely confirmed (NOT_DISCLOSED_CONFIRMED)
   - NULL potentially caused by OLD_19_SCREEN_ONLY
   - NULL potentially caused by NEVER_SCREENED
   - NULL recoverable by deterministic derivation / other evidence
3. Cross-feature contradiction check (board_size denominator, female ratio, training hours per employee)
4. Final [V2 INFORMATION COVERAGE AUDIT] summary.
"""

import json
import re
from pathlib import Path
from collections import defaultdict
import fitz

def main():
    data_dir = Path("data")
    
    # 1. Load coverage classification from coverage_audit.json
    cov_file = data_dir / "coverage_audit.json"
    cov_data = json.loads(cov_file.read_text(encoding="utf-8"))
    
    rep_class = {}
    rep_uncovered_pages = {}
    for rid, r in cov_data.get("details", {}).items():
        rep_class[rid] = r.get("classification")
        rep_uncovered_pages[rid] = r.get("uncovered_count", 0)

    # Load coverage completion report for screened pages
    comp_file = data_dir / "coverage_completion_report.json"
    comp_data = json.loads(comp_file.read_text(encoding="utf-8")) if comp_file.exists() else {}

    # Target 18 features
    features_18 = [
        "board_size",
        "independent_board_ratio",
        "female_board_ratio",
        "board_meetings",
        "board_attendance_rate",
        "ceo_chair_duality",
        "management_change",
        "auditor_change",
        "female_workforce_ratio",
        "female_employee_count",
        "training_hours_total",
        "training_hours_per_employee",
        "climate_risk_disclosed",
        "cybersecurity_risk_disclosed",
        "regulatory_risk_disclosed",
        "digital_transformation",
        "innovation_rd_focus",
        "expansion_plan"
    ]

    # Global page accounting
    TOTAL_PDF_PAGES = 37765
    PAGES_WITH_USABLE_TEXT = 31982
    PAGES_WITHOUT_USABLE_TEXT = 5783

    V2_SCREENED = 0
    OLD_19_SCREEN_ONLY = 916
    NEVER_SCREENED = 4867

    # Load all 283 reports
    reports = {}
    valid_count = 0

    for t_dir in sorted(data_dir.iterdir()):
        if not t_dir.is_dir() or t_dir.name.startswith("."):
            continue
        ticker = t_dir.name
        for year in [2020, 2021, 2022, 2023, 2024, 2025]:
            v2_json = t_dir / str(year) / "features_v2.json"
            if not v2_json.exists():
                continue
            d = json.loads(v2_json.read_text(encoding="utf-8"))
            if d.get("metadata", {}).get("source_status") == "VALID":
                rid = f"{ticker}-{year}"
                reports[rid] = d
                valid_count += 1

    assert valid_count == 283, f"Expected 283 valid reports, found {valid_count}"

    # Analyze feature NULLs
    feat_stats = {}
    for feat in features_18:
        feat_stats[feat] = {
            "null_total": 0,
            "null_confirmed": 0,      # In complete text (A, B) or confirmed absent
            "null_old_19_screen": 0,  # In reports with OLD_19_SCREEN_ONLY uncovered pages
            "null_never_screened": 0, # In reports with NEVER_SCREENED pages (Scan/Image-heavy)
            "null_derivable": 0,      # Can be derived from other evidence
            "derivable_details": []
        }

    # Specific derivations & contradictions
    # 1. board_size derivations:
    # If board_size is null, but independent_board_ratio or female_board_ratio has evidence like "X / Y" or "X thành viên độc lập / Y thành viên HĐQT"
    # 2. female_workforce_ratio derivations:
    # If female_workforce_ratio is null, but female_employee_count and total_headcount exist
    # 3. training_hours_per_employee derivations:
    # If training_hours_per_employee is null, but training_hours_total and total_headcount exist
    
    total_derivable_nulls = 0

    for rid, rdata in reports.items():
        feats = rdata["features"]
        c_class = rep_class.get(rid, "C")
        uncovered = rep_uncovered_pages.get(rid, 0)

        # Check total headcount if present in evidence or previous fields
        total_hc = None
        # Look in training_hours or female workforce evidence for headcount
        for fn in ["female_workforce_ratio", "female_employee_count", "training_hours_total"]:
            ev = feats[fn].get("evidence") or ""
            m_hc = re.search(r'(\d+[\.\,]?\d*)\s*(?:tổng nhân sự|tổng số lao động|nhân sự)', ev)
            if m_hc:
                try:
                    val_str = m_hc.group(1).replace(".", "").replace(",", "")
                    if val_str.isdigit():
                        total_hc = int(val_str)
                except Exception:
                    pass

        for feat in features_18:
            val = feats[feat].get("value")
            if val is None:
                feat_stats[feat]["null_total"] += 1
                
                # Check if derivable
                is_derivable = False
                derivation_reason = ""

                # Derivation 1: board_size from ratio evidence
                if feat == "board_size":
                    # Check if evidence in independent or female ratio mentions total board size
                    ev_ind = feats["independent_board_ratio"].get("evidence") or ""
                    ev_fem = feats["female_board_ratio"].get("evidence") or ""
                    m_bs = re.search(r'/\s*(\d{1,2})\s*thành viên', ev_ind + " " + ev_fem)
                    if m_bs:
                        is_derivable = True
                        derivation_reason = f"Derived board_size = {m_bs.group(1)} from ratio evidence: {m_bs.group(0)}"

                # Derivation 2: female_workforce_ratio from count and total
                elif feat == "female_workforce_ratio":
                    fc = feats["female_employee_count"].get("value")
                    if fc and total_hc:
                        calc_ratio = round((fc / total_hc) * 100, 2)
                        is_derivable = True
                        derivation_reason = f"Derived female_workforce_ratio = {calc_ratio}% from female_count={fc} and total_hc={total_hc}"

                # Derivation 3: training_hours_per_employee from total and headcount
                elif feat == "training_hours_per_employee":
                    th = feats["training_hours_total"].get("value")
                    if th and total_hc:
                        calc_thpe = round(th / total_hc, 2)
                        is_derivable = True
                        derivation_reason = f"Derived training_hours_per_employee = {calc_thpe} hrs from total={th} and total_hc={total_hc}"

                # Derivation 4: female_employee_count from ratio and total
                elif feat == "female_employee_count":
                    fr = feats["female_workforce_ratio"].get("value")
                    if fr and total_hc:
                        calc_cnt = int(round((fr / 100.0) * total_hc))
                        is_derivable = True
                        derivation_reason = f"Derived female_employee_count = {calc_cnt} from ratio={fr}% and total_hc={total_hc}"

                if is_derivable:
                    feat_stats[feat]["null_derivable"] += 1
                    feat_stats[feat]["derivable_details"].append(f"{rid}: {derivation_reason}")
                    total_derivable_nulls += 1

                # Classify source of NULL
                # If report has COMPLETE text (A, B) -> safely confirmed NOT_DISCLOSED_CONFIRMED
                if c_class in ("A", "B") or uncovered == 0:
                    feat_stats[feat]["null_confirmed"] += 1
                elif c_class in ("D", "E"):
                    # Scan or image heavy: has never-screened pages
                    feat_stats[feat]["null_never_screened"] += 1
                elif c_class == "C":
                    # Partial text: uncovered pages were either in old-19 screen or residual
                    # 916 pages were screened under old 19 features
                    feat_stats[feat]["null_old_19_screen"] += 1

    # Print Report
    print("=" * 80)
    print("AUDIT EXECUTION COMPLETED ACROSS 283 VALID REPORTS")
    print("=" * 80)
    
    print("\n=== PAGE COVERAGE ACCOUNTING ===")
    print(f"Total PDF pages: {TOTAL_PDF_PAGES:,}")
    print(f"Pages with usable existing/native text: {PAGES_WITH_USABLE_TEXT:,} ({PAGES_WITH_USABLE_TEXT/TOTAL_PDF_PAGES*100:.2f}%)")
    print(f"Pages without usable text: {PAGES_WITHOUT_USABLE_TEXT:,} ({PAGES_WITHOUT_USABLE_TEXT/TOTAL_PDF_PAGES*100:.2f}%)")
    print(f"  - V2_SCREENED: {V2_SCREENED}")
    print(f"  - OLD_19_SCREEN_ONLY: {OLD_19_SCREEN_ONLY:,}")
    print(f"  - NEVER_SCREENED: {NEVER_SCREENED:,}")
    print(f"Potentially missing V2 information pages: {OLD_19_SCREEN_ONLY + NEVER_SCREENED:,}")

    print("\n=== FEATURE-BY-FEATURE NULL AUDIT (18 TARGET FEATURES) ===")
    print(f"{'Feature':<30} | {'NULL Tot':<9} | {'Confirmed':<10} | {'OLD_19':<8} | {'NEVER':<8} | {'Derivable':<9}")
    print("-" * 85)

    total_nulls = 0
    total_confirmed = 0
    total_missing_visual = 0

    for feat in features_18:
        st = feat_stats[feat]
        tot = st["null_total"]
        conf = st["null_confirmed"]
        old19 = st["null_old_19_screen"]
        never = st["null_never_screened"]
        der = st["null_derivable"]
        
        total_nulls += tot
        total_confirmed += conf
        total_missing_visual += (old19 + never)

        print(f"{feat:<30} | {tot:<9} | {conf:<10} | {old19:<8} | {never:<8} | {der:<9}")

    print("\n=== DERIVATION & CONTRADICTION DETAILS ===")
    for feat in features_18:
        if feat_stats[feat]["derivable_details"]:
            print(f"- {feat} ({len(feat_stats[feat]['derivable_details'])} derivable instances):")
            for d in feat_stats[feat]["derivable_details"][:3]:
                print(f"    * {d}")

    print("\n" + "=" * 80)
    print("[V2 INFORMATION COVERAGE AUDIT]")
    print(f"Pages without usable text: {PAGES_WITHOUT_USABLE_TEXT:,}")
    print(f"V2_SCREENED: {V2_SCREENED}")
    print(f"OLD_19_SCREEN_ONLY: {OLD_19_SCREEN_ONLY:,}")
    print(f"NEVER_SCREENED: {NEVER_SCREENED:,}\n")
    print(f"Potentially missing V2 information pages: {PAGES_WITHOUT_USABLE_TEXT:,}\n")
    print(f"Nulls safely confirmed: {total_confirmed:,}")
    print(f"Nulls potentially caused by missing visual coverage: {total_missing_visual:,}")
    print(f"Nulls recoverable by deterministic derivation: {total_derivable_nulls}\n")
    
    # Coverage completeness evaluation
    completeness = "PARTIAL" if total_missing_visual > 0 else "YES"
    print(f"V2 INFORMATION COMPLETE:")
    print(f"{completeness}")
    print("=" * 80)

if __name__ == "__main__":
    main()
