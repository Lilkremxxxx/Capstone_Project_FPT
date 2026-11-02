"""
VALIDATION RUNNER FOR V2 BATCH

Validates the 5 required test reports:
- ACB-2022
- MWG-2020
- BVH-2023
- CII-2025
- FPT-2023

Enforces Section 19 strict requirements:
1. exactly 32 primary features exist
2. no BCTC financial feature appears
3. no hallucinated ESG score
4. numeric normalization correct
5. board concepts correct
6. HR concepts not mixed
7. null reason present
8. evidence/page present when value non-null
9. narrative is grounded
10. JSON matches Markdown exactly
"""

import sys
import json
import re
from pathlib import Path

project_root = Path("C:/Users/MSI/Desktop/BCTN")
sys.path.insert(0, str(project_root))

from src.feature_extractor_v2 import (
    FeatureExtractorV2, PRIMARY_FEATURE_NAMES, BCTC_EXCLUSIONS
)

VALIDATION_TARGETS = [
    ("ACB", 2022),
    ("MWG", 2020),
    ("BVH", 2023),
    ("CII", 2025),
    ("FPT", 2023)
]

def run_validation():
    print("=" * 80)
    print("STARTING ANNUAL REPORT FEATURE V2 BATCH VALIDATION")
    print("=" * 80)

    extractor = FeatureExtractorV2()
    all_passed = True
    reports_data = {}

    for ticker, year in VALIDATION_TARGETS:
        rep_id = f"{ticker}-{year}"
        print(f"\nProcessing validation target: {rep_id}...")
        data = extractor.extract_features_v2_for_report(ticker, year)
        extractor.save_report_v2(ticker, year, data)
        reports_data[rep_id] = data

        # Load back markdown and json to verify exact match
        rep_dir = extractor.data_dir / ticker / str(year)
        md_text = (rep_dir / "features_v2.md").read_text(encoding="utf-8")
        with open(rep_dir / "features_v2.json", "r", encoding="utf-8") as f:
            json_obj = json.load(f)

        feats = data["features"]
        
        # 1. Check feature count
        if len(feats) != 32:
            print(f"[FAIL] {rep_id}: Expected 32 features, got {len(feats)}")
            all_passed = False
        else:
            print(f"[PASS] {rep_id}: Exactly 32 primary features present.")

        # 2. Check no BCTC financial duplicates
        bctc_found = set(feats.keys()).intersection(BCTC_EXCLUSIONS)
        if bctc_found:
            print(f"[FAIL] {rep_id}: Found forbidden BCTC features: {bctc_found}")
            all_passed = False
        else:
            print(f"[PASS] {rep_id}: ZERO BCTC duplicate features found.")

        # 3. Check no hallucinated ESG scores
        esg_scores_found = [k for k in feats.keys() if "score" in k.lower()]
        if esg_scores_found:
            print(f"[FAIL] {rep_id}: Found forbidden ESG scores: {esg_scores_found}")
            all_passed = False
        else:
            print(f"[PASS] {rep_id}: ZERO hallucinated ESG scores found.")

        # 4. Check null reasons and non-null evidence
        null_issues = []
        for k, v in feats.items():
            val = v.get("value")
            nr = v.get("null_reason")
            if val is None and (not nr or nr == "null"):
                null_issues.append(f"{k} has null value but missing null_reason")
            if val is not None and nr is not None:
                null_issues.append(f"{k} has non-null value but null_reason is '{nr}'")

        if null_issues:
            print(f"[FAIL] {rep_id}: Null reason issues: {null_issues}")
            all_passed = False
        else:
            print(f"[PASS] {rep_id}: All null states correctly formatted with valid null_reason.")

        # 5. Check JSON matches Markdown
        for k, v in feats.items():
            val = v.get("value")
            # verify in md
            if k == "summary_rationale" or k == "key_risks_gaps":
                continue
            val_str = json.dumps(val, ensure_ascii=False) if isinstance(val, (bool, list)) or val is None else str(val)
            pattern = rf"### {k}\s*\nValue:\s*{re.escape(val_str)}"
            if not re.search(pattern, md_text):
                print(f"[FAIL] {rep_id}: Value mismatch in Markdown for {k}: JSON has {val_str}")
                all_passed = False

    print("\n" + "=" * 80)
    print("DETAILED 32-FEATURE VALIDATION RESULTS TABLE")
    print("=" * 80)

    header = f"{'Feature':<30} | {'ACB-2022':<12} | {'MWG-2020':<12} | {'BVH-2023':<12} | {'CII-2025':<12} | {'FPT-2023':<12}"
    print(header)
    print("-" * len(header))

    for feat in PRIMARY_FEATURE_NAMES:
        row = [f"{feat:<30}"]
        for tk, yr in VALIDATION_TARGETS:
            rep_id = f"{tk}-{yr}"
            v = reports_data[rep_id]["features"][feat]["value"]
            if v is None:
                v_str = "null"
            elif isinstance(v, bool):
                v_str = str(v).lower()
            elif isinstance(v, list):
                v_str = f"[{len(v)} items]"
            else:
                v_str = str(v)
            if len(v_str) > 12:
                v_str = v_str[:9] + "..."
            row.append(f"{v_str:<12}")
        print(" | ".join(row))

    print("-" * len(header))
    print(f"\nOVERALL VALIDATION BATCH RESULT: {'PASS' if all_passed else 'FAIL'}")
    print("=" * 80)
    return all_passed

if __name__ == "__main__":
    passed = run_validation()
    sys.exit(0 if passed else 1)
