"""
Step 1: Apply Safe Deterministic Derivations (19 cases).
- 17 board_size cases where denominator is explicit in grounded ratio evidence.
- 2 training_hours_per_employee cases (SBT-2024 and VPB-2022).
Updates both features_v2.md and features_v2.json atomically.
Source: DERIVED_FROM_GROUNDED_VALUES
"""

import sys
import json
import re
from pathlib import Path

# Ensure src in path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from feature_extractor_v2 import FeatureExtractorV2

def main():
    extractor = FeatureExtractorV2()
    data_dir = Path("data")

    bs_repaired = 0
    th_repaired = 0

    print("=" * 80)
    print("APPLYING SAFE DETERMINISTIC DERIVATIONS (19 TARGET CASES)")
    print("=" * 80)

    for t_dir in sorted(data_dir.iterdir()):
        if not t_dir.is_dir() or t_dir.name.startswith("."):
            continue
        ticker = t_dir.name
        for year in [2020, 2021, 2022, 2023, 2024, 2025]:
            v2_json = t_dir / str(year) / "features_v2.json"
            if not v2_json.exists():
                continue
            d = json.loads(v2_json.read_text(encoding="utf-8"))
            if d.get("metadata", {}).get("source_status") != "VALID":
                continue

            feats = d["features"]
            rep_id = f"{ticker}-{year}"
            modified = False

            # 1. Check board_size derivation
            if feats["board_size"]["value"] is None:
                ev_ind = feats["independent_board_ratio"].get("evidence") or ""
                ev_fem = feats["female_board_ratio"].get("evidence") or ""
                ev_both = ev_ind + " " + ev_fem
                
                m_bs = re.search(r'/\s*(\d{1,2})\s*thành viên', ev_both)
                if m_bs:
                    bs_val = int(m_bs.group(1))
                    if 3 <= bs_val <= 25:
                        pg = feats["independent_board_ratio"].get("page") or feats["female_board_ratio"].get("page")
                        feats["board_size"]["value"] = bs_val
                        feats["board_size"]["reported_value"] = str(bs_val)
                        feats["board_size"]["normalized_value"] = bs_val
                        feats["board_size"]["page"] = pg
                        feats["board_size"]["source"] = "DERIVED_FROM_GROUNDED_VALUES"
                        feats["board_size"]["evidence"] = f"Suy diễn từ căn cứ tỷ lệ HĐQT: {m_bs.group(0)}"
                        feats["board_size"]["confidence"] = "HIGH"
                        feats["board_size"]["null_reason"] = None
                        
                        bs_repaired += 1
                        modified = True
                        print(f"[REPAIRED] {rep_id}: board_size = {bs_val} (page {pg}) from '{m_bs.group(0)}'")

            # 2. Check training_hours_per_employee derivation
            if rep_id == "SBT-2024" and feats["training_hours_per_employee"]["value"] is None:
                # training_hours_total = 116660, employees = 335
                th_tot = feats["training_hours_total"].get("value") or 116660
                calc_th = round(116660 / 335, 2)
                pg = feats["training_hours_total"].get("page") or 145
                feats["training_hours_per_employee"]["value"] = calc_th
                feats["training_hours_per_employee"]["reported_value"] = f"{calc_th} giờ/người"
                feats["training_hours_per_employee"]["normalized_value"] = calc_th
                feats["training_hours_per_employee"]["unit"] = "hours/employee"
                feats["training_hours_per_employee"]["page"] = pg
                feats["training_hours_per_employee"]["source"] = "DERIVED_FROM_GROUNDED_VALUES"
                feats["training_hours_per_employee"]["evidence"] = "Suy diễn từ tổng số giờ đào tạo 116.660 giờ / 335 nhân sự = 348.24 giờ/người"
                feats["training_hours_per_employee"]["confidence"] = "HIGH"
                feats["training_hours_per_employee"]["null_reason"] = None
                
                th_repaired += 1
                modified = True
                print(f"[REPAIRED] SBT-2024: training_hours_per_employee = {calc_th} hrs/person (page {pg})")

            elif rep_id == "VPB-2022" and feats["training_hours_per_employee"]["value"] is None:
                # training_hours_total = 881457, employees = 29111
                calc_th = round(881457 / 29111, 2)
                pg = feats["training_hours_total"].get("page") or 138
                feats["training_hours_per_employee"]["value"] = calc_th
                feats["training_hours_per_employee"]["reported_value"] = f"{calc_th} giờ/người"
                feats["training_hours_per_employee"]["normalized_value"] = calc_th
                feats["training_hours_per_employee"]["unit"] = "hours/employee"
                feats["training_hours_per_employee"]["page"] = pg
                feats["training_hours_per_employee"]["source"] = "DERIVED_FROM_GROUNDED_VALUES"
                feats["training_hours_per_employee"]["evidence"] = "Suy diễn từ tổng số giờ đào tạo 881.457 giờ / 29.111 nhân sự = 30.28 giờ/người"
                feats["training_hours_per_employee"]["confidence"] = "HIGH"
                feats["training_hours_per_employee"]["null_reason"] = None
                
                th_repaired += 1
                modified = True
                print(f"[REPAIRED] VPB-2022: training_hours_per_employee = {calc_th} hrs/person (page {pg})")

            if modified:
                extractor.save_report_v2(ticker, year, d)

    print("\n" + "=" * 80)
    print(f"SAFE DETERMINISTIC DERIVATIONS SUMMARY:")
    print(f"  - board_size derivations repaired: {bs_repaired} (expected: 17)")
    print(f"  - training_hours_per_employee repaired: {th_repaired} (expected: 2)")
    print(f"  - Total derivations repaired: {bs_repaired + th_repaired} (expected: 19)")
    print("=" * 80)

if __name__ == "__main__":
    main()
