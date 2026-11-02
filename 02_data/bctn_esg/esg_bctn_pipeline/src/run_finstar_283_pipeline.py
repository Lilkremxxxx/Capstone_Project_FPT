"""
FinSTAR Master Pipeline Runner for all 283 Valid Annual Reports.
Executes 3-Tier extraction:
1. annual_report_evidence_features.parquet
2. esg_addon_features.csv
3. evidence_units.jsonl & esg_explain_ground_truth.jsonl
Followed immediately by Agent 2 Independent Grounding & Anti-Greenwashing Audit.
"""

import sys
import json
import time
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from finstar_extractor import FinSTARExtractor
from finstar_evaluator import FinSTAREvaluator

def main():
    print("=" * 80)
    print("STARTING FINSTAR 3-TIER EXTRACTION ACROSS ALL 283 VALID REPORTS")
    print("=" * 80)

    data_dir = Path("data")
    state_file = data_dir / "feature_state_v2.json"
    state = json.loads(state_file.read_text(encoding="utf-8"))

    valid_keys = [k for k, v in state.get("reports", {}).items() if v.get("status") == "VALID"]
    total_valid = len(valid_keys)
    print(f"Total valid reports to process: {total_valid}")

    extractor = FinSTARExtractor(data_dir)

    tabular_rows = []
    csv_rows = []
    all_evidence_units = []
    all_explain_records = []

    t0 = time.time()

    for idx, rkey in enumerate(valid_keys, start=1):
        parts = rkey.split("-")
        ticker = parts[0]
        year = int(parts[1])

        t_r0 = time.time()
        res = extractor.extract_report(ticker, year)
        if res:
            tabular_rows.append(res["tabular_row"])
            csv_rows.append(res["csv_row"])
            all_evidence_units.extend(res["evidence_units"])
            all_explain_records.append(res["explain_record"])

        if idx % 20 == 0 or idx == total_valid:
            elapsed = time.time() - t0
            rate = idx / elapsed
            rem = (total_valid - idx) / rate if rate > 0 else 0
            print(f"[{idx:03d}/{total_valid}] {rkey:<10} | Extracted: {len(tabular_rows)} rows | Evidences: {len(all_evidence_units)} | Speed: {rate:.2f} rep/s | ETA: {rem/60:.1f} min", flush=True)

    print("\n" + "=" * 80)
    print("SAVING FINSTAR OUTPUT ARTIFACTS...")
    print("=" * 80)

    # 1. Parquet
    df_tabular = pd.DataFrame(tabular_rows)
    parquet_path = data_dir / "annual_report_evidence_features.parquet"
    df_tabular.to_parquet(parquet_path, index=False)
    print(f"1. Saved {len(df_tabular)} rows to {parquet_path}")

    # 2. CSV
    df_csv = pd.DataFrame(csv_rows)
    csv_path = data_dir / "esg_addon_features.csv"
    df_csv.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"2. Saved {len(df_csv)} rows to {csv_path}")

    # 3. Evidence Units JSONL
    evidence_path = data_dir / "evidence_units.jsonl"
    with open(evidence_path, "w", encoding="utf-8") as f:
        for u in all_evidence_units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    print(f"3. Saved {len(all_evidence_units)} fact units to {evidence_path}")

    # 4. Explain Ground Truth JSONL
    explain_path = data_dir / "esg_explain_ground_truth.jsonl"
    with open(explain_path, "w", encoding="utf-8") as f:
        for r in all_explain_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"4. Saved {len(all_explain_records)} explain records to {explain_path}")

    # -------------------------------------------------------------
    # AGENT 2: INDEPENDENT EVALUATOR AUDIT
    # -------------------------------------------------------------
    evaluator = FinSTAREvaluator(data_dir)
    audit_results = evaluator.run_full_evaluation(evidence_path, csv_path)

    # Save audit summary
    audit_summary_path = data_dir / "finstar_audit_summary.json"
    audit_summary_path.write_text(json.dumps(audit_results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Audit summary saved to {audit_summary_path}")

    # Calculate and print fill rates
    print("\n" + "=" * 80)
    print("FINSTAR NARRATIVE & FEATURE FILL RATES")
    print("=" * 80)
    for col in [
        "strategy_text", "esg_environment_text", "esg_social_text", "esg_governance_text",
        "mda_management_text", "business_plan_text", "risk_factors_text", "capex_projects_text"
    ]:
        filled = (df_tabular[col].str.len() > 30).sum()
        pct = filled / len(df_tabular) * 100.0
        print(f"  {col:<24}: {filled}/{len(df_tabular)} ({pct:.1f}%)")

    print("\nNumerical Feature Fill Rates & Stats:")
    for col in [
        "e_score", "s_score", "g_esg_score", "overall_esg_score",
        "has_gri_standards", "has_independent_assurance", "has_ghg_inventory",
        "board_size", "female_workforce_ratio", "training_hours_per_emp", "total_employee_count"
    ]:
        valid_cnt = df_csv[col].notna().sum()
        pct = valid_cnt / len(df_csv) * 100.0
        mean_val = f"mean={df_csv[col].mean():.2f}" if pd.api.types.is_numeric_dtype(df_csv[col]) else ""
        print(f"  {col:<26}: {valid_cnt}/{len(df_csv)} ({pct:.1f}%) {mean_val}")

    print("=" * 80)
    print("FINSTAR PIPELINE & AGENT AUDIT COMPLETE!")
    print("=" * 80)

if __name__ == "__main__":
    main()
