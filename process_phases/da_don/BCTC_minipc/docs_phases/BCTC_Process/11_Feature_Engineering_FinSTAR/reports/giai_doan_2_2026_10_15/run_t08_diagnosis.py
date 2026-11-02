"""
Comprehensive Diagnostic Script for Task T08 (Worker 2)
Investigates why 0 of 22 numeric BCTC features passed the selection gates.
Reuses functions from BC/scripts/finstar/06_bctc_feature_selection.py.
STRICT RULE: NEVER READ TEST SPLIT (only train and val).
"""

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr

sys.stdout.reconfigure(encoding="utf-8")

# Paths
REPORTS_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\reports")
BC_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler")
FINSTAR_DIR = BC_DIR / "BCTC_Done" / "finstar"
SCRIPTS_DIR = BC_DIR / "scripts" / "finstar"

# Import 06_bctc_feature_selection
spec = importlib.util.spec_from_file_location("select_mod", str(SCRIPTS_DIR / "06_bctc_feature_selection.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

print("=" * 80)
print("TASK T08: DIAGNOSIS OF BCTC NUMERIC FEATURE SELECTION (0 / 22 SELECTED)")
print("=" * 80)

# Load data using 06_bctc_feature_selection.load()
print("\n[1] Loading dataset via 06_bctc_feature_selection.load()...")
df_full = mod.load()

# STRICT ENFORCEMENT: FILTER OUT TEST SPLIT IMMEDIATELY
print("Original splits in loaded df:", df_full["split"].value_counts().to_dict())
assert "test" in df_full["split"].values
df = df_full[df_full["split"] != "test"].copy()
print("Filtered df (TEST REMOVED):", df["split"].value_counts().to_dict())
assert "test" not in df["split"].values, "CRITICAL ERROR: test split present!"

train = df[df["split"] == "train"].copy().reset_index(drop=True)
val = df[df["split"] == "val"].copy().reset_index(drop=True)
banks = set(df.loc[df.b_npl_ratio.notna(), "ticker"])
cands = mod.candidates(df)
print(f"Train samples: {len(train):,}, Val samples: {len(val):,}")
print(f"Number of candidates: {len(cands)}")
print(f"Banks in universe ({len(banks)}): {sorted(banks)}")

# Also load OCR features from 05a for OCR vs API comparison
f05a_path = FINSTAR_DIR / "05a_bctc_numeric_filing.parquet"
f05a = pd.read_parquet(f05a_path)
print(f"Loaded 05a (OCR): {f05a.shape}")

# Merge OCR features into train and val using bctc_filing_id
ocr_cols = ['sue', 'rev_yoy', 'npat_yoy', 'accruals', 'asset_yoy', 'debt_to_equity', 'd_roe_yoy', 'fscore_partial', 'roa_q', 'roe_q']
f05a_sub = f05a[['filing_id'] + [c for c in ocr_cols if c in f05a.columns]].rename(
    columns={c: f"ocr_{c}" for c in ocr_cols if c in f05a.columns}
)
train = train.merge(f05a_sub, left_on="bctc_filing_id", right_on="filing_id", how="left").drop(columns=["filing_id"])
val = val.merge(f05a_sub, left_on="bctc_filing_id", right_on="filing_id", how="left").drop(columns=["filing_id"])

# -----------------------------------------------------------------------------
# EXPERIMENT 1: OCR vs API COMPARISON
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("EXPERIMENT 1: OCR VS API COMPARISON")
print("=" * 80)

# Compare matching pairs
pairs = [
    ("sue", "ocr_sue", "c_sue", "non-bank"),
    ("sue_bank", "ocr_sue", "b_sue", "bank"),
    ("rev_yoy", "ocr_rev_yoy", "c_rev_yoy", "non-bank"),
    ("npat_yoy", "ocr_npat_yoy", "c_npat_yoy", "non-bank"),
    ("npat_yoy_bank", "ocr_npat_yoy", "b_npat_yoy", "bank"),
    ("accruals", "ocr_accruals", "c_accruals", "non-bank"),
    ("asset_yoy", "ocr_asset_yoy", "c_asset_yoy", "non-bank"),
    ("debt_to_equity", "ocr_debt_to_equity", "c_net_debt_to_equity", "non-bank"),
    ("d_roe_yoy", "ocr_d_roe_yoy", "c_d_roe_yoy", "non-bank"),
    ("d_roe_yoy_bank", "ocr_d_roe_yoy", "b_d_roe_yoy", "bank"),
    ("fscore", "ocr_fscore_partial", "c_fscore", "non-bank"),
]

tr_dates = np.sort(train.date.unique())[::5]
tr_sampled = train[train.date.isin(tr_dates)]

ocr_vs_api_results = []
for label, ocr_c, api_c, grp_kind in pairs:
    min_n = mod.MIN_NAMES_BANK if grp_kind == "bank" else mod.MIN_NAMES
    
    # Subsets for group
    if grp_kind == "bank":
        tr_sub = tr_sampled[tr_sampled.ticker.isin(banks)]
    else:
        tr_sub = tr_sampled[~tr_sampled.ticker.isin(banks)]
        
    # IC for OCR
    ic_ocr = mod.daily_rank_ic(tr_sub, ocr_c, target="excess_return_20d", min_names=min_n)
    t_ocr = mod.newey_west_t(ic_ocr.to_numpy()) if len(ic_ocr) >= 10 else np.nan
    p_ocr = 2 * norm.sf(abs(t_ocr)) if pd.notna(t_ocr) else np.nan
    
    # IC for API
    ic_api = mod.daily_rank_ic(tr_sub, api_c, target="excess_return_20d", min_names=min_n)
    t_api = mod.newey_west_t(ic_api.to_numpy()) if len(ic_api) >= 10 else np.nan
    p_api = 2 * norm.sf(abs(t_api)) if pd.notna(t_api) else np.nan
    
    # Correlation between OCR and API
    valid_pair = tr_sub[[ocr_c, api_c]].dropna()
    corr_pair = spearmanr(valid_pair[ocr_c], valid_pair[api_c])[0] if len(valid_pair) > 20 else np.nan
    
    ocr_vs_api_results.append({
        "feature": label,
        "group": grp_kind,
        "spearman_ocr_api": corr_pair,
        "ocr_ic_mean": ic_ocr.mean(),
        "ocr_ic_tstat": t_ocr,
        "ocr_pvalue": p_ocr,
        "api_ic_mean": ic_api.mean(),
        "api_ic_tstat": t_api,
        "api_pvalue": p_api,
        "conclusion": "Same (Both Fail)" if (p_ocr > 0.05 and p_api > 0.05) else (
            "API better" if abs(t_api or 0) > abs(t_ocr or 0) else "OCR better"
        )
    })

df_ocr_api = pd.DataFrame(ocr_vs_api_results)
print(df_ocr_api.round(3).to_string(index=False))

# -----------------------------------------------------------------------------
# EXPERIMENT 2: HORIZON ANALYSIS (20d vs 5d vs Event Window 10d)
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("EXPERIMENT 2: HORIZON ANALYSIS (20d vs 5d vs Event Window 10d)")
print("=" * 80)

horizon_results = []
for c in cands:
    grp_kind = mod.kind(c)
    min_n = mod.MIN_NAMES_BANK if grp_kind == "bank" else mod.MIN_NAMES
    if grp_kind == "bank":
        tr_sub = tr_sampled[tr_sampled.ticker.isin(banks)]
    elif grp_kind == "non-bank":
        tr_sub = tr_sampled[~tr_sampled.ticker.isin(banks)]
    else:
        tr_sub = tr_sampled

    # Target 1: excess_return_20d (full)
    ic_20d = mod.daily_rank_ic(tr_sub, c, target="excess_return_20d", min_names=min_n)
    t_20d = mod.newey_west_t(ic_20d.to_numpy())
    p_20d = 2 * norm.sf(abs(t_20d)) if pd.notna(t_20d) else np.nan

    # Target 2: excess_return_5d (full)
    ic_5d = mod.daily_rank_ic(tr_sub, c, target="excess_return_5d", min_names=min_n)
    t_5d = mod.newey_west_t(ic_5d.to_numpy())
    p_5d = 2 * norm.sf(abs(t_5d)) if pd.notna(t_5d) else np.nan

    # Target 3: Event window (days_since_disclosure <= 10) with 5d target
    ev_sub = tr_sub[tr_sub.days_since_disclosure <= 10]
    ic_ev5 = mod.daily_rank_ic(ev_sub, c, target="excess_return_5d", min_names=max(5, min_n // 2))
    t_ev5 = mod.newey_west_t(ic_ev5.to_numpy()) if len(ic_ev5) >= 10 else np.nan
    p_ev5 = 2 * norm.sf(abs(t_ev5)) if pd.notna(t_ev5) else np.nan

    # Target 4: Event window (days_since_disclosure <= 10) with 20d target
    ic_ev20 = mod.daily_rank_ic(ev_sub, c, target="excess_return_20d", min_names=max(5, min_n // 2))
    t_ev20 = mod.newey_west_t(ic_ev20.to_numpy()) if len(ic_ev20) >= 10 else np.nan
    p_ev20 = 2 * norm.sf(abs(t_ev20)) if pd.notna(t_ev20) else np.nan

    horizon_results.append({
        "name": c,
        "kind": grp_kind,
        "ic_20d": ic_20d.mean(),
        "t_20d": t_20d,
        "p_20d": p_20d,
        "ic_5d": ic_5d.mean(),
        "t_5d": t_5d,
        "p_5d": p_5d,
        "ic_event_5d": ic_ev5.mean(),
        "t_event_5d": t_ev5,
        "p_event_5d": p_ev5,
        "ic_event_20d": ic_ev20.mean(),
        "t_event_20d": t_ev20,
        "p_event_20d": p_ev20,
    })

df_horizon = pd.DataFrame(horizon_results)
print(df_horizon.round(3).to_string(index=False))

# -----------------------------------------------------------------------------
# EXPERIMENT 3: STATISTICAL POWER & SAMPLE SIZE ANALYSIS
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("EXPERIMENT 3: STATISTICAL POWER & SAMPLE SIZE ANALYSIS")
print("=" * 80)

power_results = []
for c in cands:
    grp_kind = mod.kind(c)
    min_n = mod.MIN_NAMES_BANK if grp_kind == "bank" else mod.MIN_NAMES
    if grp_kind == "bank":
        tr_sub = tr_sampled[tr_sampled.ticker.isin(banks)]
        n_tickers_universe = len(banks)
    elif grp_kind == "non-bank":
        tr_sub = tr_sampled[~tr_sampled.ticker.isin(banks)]
        n_tickers_universe = 48 - len(banks)
    else:
        tr_sub = tr_sampled
        n_tickers_universe = 48

    sub = tr_sub[["date", c, "excess_return_20d"]].dropna()
    daily_counts = sub.groupby("date").size()
    daily_counts = daily_counts[daily_counts >= min_n]
    
    ic_series = mod.daily_rank_ic(tr_sub, c, target="excess_return_20d", min_names=min_n)
    T = len(ic_series)
    std_ic = ic_series.std()
    
    # Newey-West standard error
    t_nw = mod.newey_west_t(ic_series.to_numpy())
    se_nw = abs(ic_series.mean() / t_nw) if (pd.notna(t_nw) and t_nw != 0) else (std_ic / np.sqrt(T) if T > 0 else np.nan)
    
    # I.I.D. standard error without autocorrelation adjustment
    se_iid = std_ic / np.sqrt(T) if T > 0 else np.nan
    vif = (se_nw / se_iid) ** 2 if (pd.notna(se_nw) and pd.notna(se_iid) and se_iid > 0) else np.nan
    t_eff = T / vif if pd.notna(vif) and vif > 0 else np.nan
    
    # Minimum detectable IC at |t| = 2.0
    min_detectable_ic_nw = 2.0 * se_nw if pd.notna(se_nw) else np.nan
    min_detectable_ic_iid = 2.0 * se_iid if pd.notna(se_iid) else np.nan

    power_results.append({
        "name": c,
        "kind": grp_kind,
        "T_dates": T,
        "avg_N_per_date": daily_counts.mean(),
        "min_N": daily_counts.min(),
        "max_N": daily_counts.max(),
        "std_ic": std_ic,
        "se_iid": se_iid,
        "se_nw": se_nw,
        "vif_autocorr": vif,
        "T_effective": t_eff,
        "min_detectable_IC_nw": min_detectable_ic_nw,
        "min_detectable_IC_iid": min_detectable_ic_iid,
        "actual_abs_ic": abs(ic_series.mean()),
        "is_detectable": abs(ic_series.mean()) >= min_detectable_ic_nw
    })

df_power = pd.DataFrame(power_results)
print(df_power[['name', 'kind', 'T_dates', 'avg_N_per_date', 'std_ic', 'vif_autocorr', 'T_effective', 'min_detectable_IC_nw', 'actual_abs_ic', 'is_detectable']].round(3).to_string(index=False))

# -----------------------------------------------------------------------------
# EXPERIMENT 4: GATE-BY-GATE BREAKDOWN & BOTTLENECK ANALYSIS
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("EXPERIMENT 4: GATE-BY-GATE BREAKDOWN & BOTTLENECK ANALYSIS")
print("=" * 80)

# Run full univariate as in 06
reg = mod.univariate(train, val, cands, banks)
reg, rho = mod.deduplicate(train, reg)

# Gate breakdown
gate_analysis = []
for idx, r in reg.iterrows():
    c = r["name"]
    # Gate 1: Coverage >= 30% and n_unique > 1
    g1 = (r["coverage_train"] >= 0.30) and (r["n_unique"] > 1)
    
    # Gate 2a: Uncorrected p < 0.05
    g2a = (r["ic_pvalue"] < 0.05)
    
    # Gate 2b: BH-FDR q <= 0.10
    g2b = bool(r["fdr_reject"])
    
    # Gate 2c: Sign consistency >= 3 of 4 folds
    g2c = (r["folds_sign_consistent"] >= 3)
    
    # Gate 2d: Within-ticker IC (same sign + |t| >= 1.0)
    g2d = bool(r["gate_within"])
    
    # Failure bottlenecks
    failures = []
    if not g1: failures.append("G1_Coverage")
    if not g2a: failures.append("G2a_Uncorrected_p>=0.05")
    if not g2b: failures.append("G2b_FDR_q>0.10")
    if not g2c: failures.append("G2c_Sign_Inconsistent")
    if not g2d: failures.append("G2d_Within_IC")
    
    gate_analysis.append({
        "name": c,
        "kind": r["kind"],
        "coverage": r["coverage_train"],
        "ic_mean": r["ic_mean"],
        "ic_tstat": r["ic_tstat"],
        "ic_pvalue": r["ic_pvalue"],
        "G1_coverage": g1,
        "G2a_p_lt_05": g2a,
        "G2b_fdr_reject": g2b,
        "G2c_sign_folds": g2c,
        "within_t": r["within_ic_tstat"],
        "G2d_within": g2d,
        "passed_all_gates": bool(r["selected"]),
        "failed_bottlenecks": ", ".join(failures) if failures else "PASSED"
    })

df_gates = pd.DataFrame(gate_analysis)
print(df_gates[['name', 'kind', 'ic_tstat', 'ic_pvalue', 'G1_coverage', 'G2a_p_lt_05', 'G2b_fdr_reject', 'G2c_sign_folds', 'G2d_within', 'failed_bottlenecks']].to_string(index=False))

# Count passes per gate
print("\n--- Gate Pass Counts (out of 22 candidates) ---")
print(f"G1 Coverage >= 30%: {df_gates['G1_coverage'].sum()} / 22")
print(f"G2a Uncorrected p < 0.05: {df_gates['G2a_p_lt_05'].sum()} / 22 (Which ones: {df_gates[df_gates.G2a_p_lt_05].name.tolist()})")
print(f"G2b BH-FDR q <= 0.10: {df_gates['G2b_fdr_reject'].sum()} / 22")
print(f"G2c Sign consistency >= 3/4 years: {df_gates['G2c_sign_folds'].sum()} / 22")
print(f"G2d Within-ticker IC: {df_gates['G2d_within'].sum()} / 22")
print(f"Passed All Gated Selection: {df_gates['passed_all_gates'].sum()} / 22")

# -----------------------------------------------------------------------------
# EXPERIMENT 5: MACHINE LEARNING ABLATION (HISTGRADIENTBOOSTING)
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("EXPERIMENT 5: MACHINE LEARNING ABLATION (HISTGRADIENTBOOSTING)")
print("=" * 80)

base_cols = ["ret1", "ret5", "ret20", "vol20", "volu_ratio", "range"] + mod.MACRO_NAMES
v1_raw_cols = [f"v1_{n}" for n in mod.V1_BCTC_SLOTS.values()]
top2_cols = ["c_accruals", "b_cost_to_income"]

ablation_configs = {
    "A. Baseline (Price + Macro)": base_cols,
    "B. Baseline + Raw BCTC v1": base_cols + v1_raw_cols,
    "C. Baseline + Top 2 BCTC (c_accruals, b_cost_to_income)": base_cols + top2_cols,
    "D. Baseline + All 22 BCTC candidates": base_cols + cands,
}

ablation_results = []
for name, cols in ablation_configs.items():
    metrics, _ = mod.walk_forward(train, val, cols)
    ablation_results.append({
        "Model Config": name,
        "Num Features": len(cols),
        "WF Macro-F1": metrics["wf_macro_f1"],
        "WF Rank-IC": metrics["wf_rank_ic"],
        "Val Macro-F1": metrics["val_macro_f1"],
        "Val MCC": metrics["val_mcc"],
        "Val AUC UP": metrics["val_auc_up"],
        "Val AUC DOWN": metrics["val_auc_down"],
        "Val Rank-IC": metrics["val_rank_ic"],
        "Val Rank-IC t": metrics["val_rank_ic_t"],
    })

df_ablation = pd.DataFrame(ablation_results)
print(df_ablation.round(4).to_string(index=False))

# -----------------------------------------------------------------------------
# SAVE ALL EXPERIMENTAL DATA FOR REPORT COMPILATION
# -----------------------------------------------------------------------------
out_data = {
    "df_ocr_api": df_ocr_api.to_dict(orient="records"),
    "df_horizon": df_horizon.to_dict(orient="records"),
    "df_power": df_power.to_dict(orient="records"),
    "df_gates": df_gates.to_dict(orient="records"),
    "df_ablation": df_ablation.to_dict(orient="records"),
}
with open(REPORTS_DIR / "t08_diagnostic_raw_data.json", "w", encoding="utf-8") as fh:
    json.dump(out_data, fh, ensure_ascii=False, indent=2, default=str)

print(f"\nRaw diagnostic data saved to {REPORTS_DIR / 't08_diagnostic_raw_data.json'}")
print("=" * 80)
print("DIAGNOSTIC RUN COMPLETE!")
print("=" * 80)
