"""
Audit and Verification Script for Task T06 Phase 2 (Worker 2)
Audits finstar_train_ready_v3.parquet and compares v2 vs v3 across all dimensions.
"""

import hashlib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

BC_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler")
FINSTAR_DIR = BC_DIR / "BCTC_Done" / "finstar"
REPORTS_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\reports")

V1_PATH = FINSTAR_DIR / "finstar_train_ready_v1.parquet"
V2_PATH = FINSTAR_DIR / "finstar_train_ready_v2.parquet"
V3_PATH = FINSTAR_DIR / "finstar_train_ready_v3.parquet"
SCALER_V2_PATH = FINSTAR_DIR / "finstar_v2_tabular_scaler.json"
SCALER_V3_PATH = FINSTAR_DIR / "finstar_v3_tabular_scaler.json"
OBS_PATH = FINSTAR_DIR / "05_bctc_features_obs.parquet"

print("=" * 80)
print("AUDIT FINSTAR TRAIN READY V3 — T06 PHASE 2")
print("=" * 80)

# 1. Baseline preservation checks for v1 and v2
V1_EXPECTED_SHA = "18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66"
V2_EXPECTED_SHA = "dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2"
SCALER_V2_EXPECTED_SHA = "72e972790490c7ccd929f9ce6f777a50804fdd013de1453154b96ae7b9958de1"

v1_sha = hashlib.sha256(V1_PATH.read_bytes()).hexdigest()
v2_sha = hashlib.sha256(V2_PATH.read_bytes()).hexdigest()
scaler_v2_sha = hashlib.sha256(SCALER_V2_PATH.read_bytes()).hexdigest()

print("\n--- 1. BẢO TOÀN NGUYÊN VẸN V1 & V2 ---")
print(f"v1 sha256: {v1_sha} (Khớp: {v1_sha == V1_EXPECTED_SHA})")
print(f"v2 sha256: {v2_sha} (Khớp: {v2_sha == V2_EXPECTED_SHA})")
print(f"scaler v2 sha256: {scaler_v2_sha} (Khớp: {scaler_v2_sha == SCALER_V2_EXPECTED_SHA})")
assert v1_sha == V1_EXPECTED_SHA, "V1 file has been modified!"
assert v2_sha == V2_EXPECTED_SHA, "V2 file has been modified!"
assert scaler_v2_sha == SCALER_V2_EXPECTED_SHA, "V2 scaler has been modified!"

# 2. V3 file existence and shape
print("\n--- 2. TỒN TẠI VÀ QUY MÔ V3 ---")
assert V3_PATH.exists(), f"Missing {V3_PATH}!"
assert SCALER_V3_PATH.exists(), f"Missing {SCALER_V3_PATH}!"

v3_size = V3_PATH.stat().st_size
scaler_v3_size = SCALER_V3_PATH.stat().st_size
v3_sha = hashlib.sha256(V3_PATH.read_bytes()).hexdigest()
scaler_v3_sha = hashlib.sha256(SCALER_V3_PATH.read_bytes()).hexdigest()
print(f"v3 path: {V3_PATH}")
print(f"v3 size: {v3_size:,} bytes ({v3_size / 1024 / 1024:.2f} MB), sha256={v3_sha}")
print(f"scaler v3 size: {scaler_v3_size:,} bytes, sha256={scaler_v3_sha}")

df_v2 = pd.read_parquet(V2_PATH)
df_v3 = pd.read_parquet(V3_PATH)

print(f"df_v2 shape: {df_v2.shape}")
print(f"df_v3 shape: {df_v3.shape}")
assert df_v3.shape == (79676, 29), f"Expected (79676, 29), got {df_v3.shape}"
assert list(df_v2.columns) == list(df_v3.columns), "Columns mismatch between v2 and v3!"

# 3. Splits & Embargoes distribution
print("\n--- 3. PHÂN BỔ SPLIT & EMBARGO ---")
split_v2 = df_v2["split"].value_counts().to_dict()
split_v3 = df_v3["split"].value_counts().to_dict()
print(f"v2 splits: {split_v2}")
print(f"v3 splits: {split_v3}")
assert split_v2 == split_v3, "Splits distribution mismatch!"
assert (df_v2["sample_id"] == df_v3["sample_id"]).all(), "Sample ID order changed!"

# 4. Tabular Scaler Verification
print("\n--- 4. KIỂM ĐỊNH SCALER V3 ---")
with open(SCALER_V3_PATH, encoding="utf-8") as fh:
    scaler_v3_meta = json.load(fh)
print("Scaler v3 metadata:")
print(f"  fit_split: {scaler_v3_meta.get('fit_split')}")
print(f"  clip: {scaler_v3_meta.get('clip')}")
print(f"  columns ({len(scaler_v3_meta.get('columns', []))} cols): {scaler_v3_meta.get('columns')}")
assert scaler_v3_meta.get("fit_split") == "train", "Scaler v3 was NOT fit on train!"
assert scaler_v3_meta.get("columns") == [
    'close', 'daily_return', 'volume', 'news_max_deal_value', 'news_max_shares_volume',
    'news_yoy_growth_pct', 'news_dividend_pct', 'news_7d_count'
]

# Check tabular values equality
tab_v2 = np.vstack(df_v2.tabular_feature_vector.to_numpy())
tab_v3 = np.vstack(df_v3.tabular_feature_vector.to_numpy())
tab_diff = np.max(np.abs(tab_v2 - tab_v3))
print(f"Max absolute diff in tabular feature vector between v2 and v3: {tab_diff}")

# 5. Token length and p99
print("\n--- 5. KIỂM ĐỊNH ĐỘ DÀI TOKEN V3 (QWEN2.5) ---")
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B")
lens_v3 = pd.Series([len(x) for x in tok(df_v3.text_prompt_prefix.tolist())["input_ids"]], index=df_v3.index)
p99_train_v3 = float(lens_v3[df_v3.split == "train"].quantile(0.99))
print(f"p99 token on train: {p99_train_v3} tokens (Limit <= 1024)")
assert p99_train_v3 <= 1024, f"p99 train {p99_train_v3} exceeds 1024 limit!"

# 6. Strict Zero Lookahead Bias & Truncation Leakage Audit
print("\n--- 6. KIỂM TOÁN ZERO LOOKAHEAD BIAS & TRUNCATION LEAKAGE ---")
# Check 05_bctc_features_obs.parquet
obs = pd.read_parquet(OBS_PATH)
obs["prediction_at"] = pd.to_datetime(obs["prediction_at"], utc=True)
obs["bctc_available_at"] = pd.to_datetime(obs["bctc_available_at"], utc=True)
has_bctc = obs["bctc_available_at"].notna()
future_leaks = (obs.loc[has_bctc, "bctc_available_at"] > obs.loc[has_bctc, "prediction_at"]).sum()
print(f"Observations with bctc_available_at > prediction_at: {future_leaks} (Expected: 0)")
assert future_leaks == 0, f"Found {future_leaks} future leakage observations!"

# Truncation leakage tests across cut-offs 2022-12-31, 2023-12-31, 2024-12-31
obs_date = pd.to_datetime(obs["date"])
disclosure_date = obs["bctc_available_at"].dt.tz_convert("Asia/Ho_Chi_Minh").dt.tz_localize(None).dt.normalize()
cutoffs = [pd.to_datetime("2022-12-31"), pd.to_datetime("2023-12-31"), pd.to_datetime("2024-12-31")]

trunc_violations = {}
for cut in cutoffs:
    sub = (obs_date <= cut) & (disclosure_date > cut)
    cnt = int(sub.sum())
    trunc_violations[str(cut.date())] = cnt
    print(f"Truncation leakage at {cut.date()}: {cnt} violations (Expected: 0)")
    assert cnt == 0, f"Truncation leakage at {cut.date()}!"

# 7. EXPLICIT AUDIT OF THE 4 KDH QUARTERS
print("\n--- 7. KIỂM TOÁN ĐẶC BIỆT 4 KỲ KDH UNVERIFIED ---")
kdh_unverified_filings = {"KDH_Q1_2023", "KDH_Q3_2023", "KDH_Q1_2024", "KDH_Q2_2024"}
obs_kdh_leaks = obs["bctc_filing_id"].isin(kdh_unverified_filings).sum()
print(f"4 KDH unverified filings in 05_bctc_features_obs bctc_filing_id: {obs_kdh_leaks} (Expected: 0)")
assert obs_kdh_leaks == 0, f"4 KDH unverified filings found in obs: {obs_kdh_leaks}!"

is_kdh = df_v3["ticker"] == "KDH"
kdh_prompts = df_v3.loc[is_kdh, "text_prompt_prefix"]
kdh_has_unverified_tag = kdh_prompts.str.contains(r"SRC:\s*BCTC_Q(1_2023|3_2023|1_2024|2_2024)").sum()
print(f"KDH prompts referencing 4 unverified periods: {kdh_has_unverified_tag} (Expected: 0)")
assert kdh_has_unverified_tag == 0, f"KDH prompts reference unverified periods: {kdh_has_unverified_tag}!"

# 8. Detailed Diff v2 -> v3
print("\n--- 8. SO SÁNH KHÁC BIỆT CHI TIẾT (DIFF V2 -> V3) ---")
# Prompt diff
prompt_diff = int((df_v2["text_prompt_prefix"] != df_v3["text_prompt_prefix"]).sum())
print(f"Total prompt prefix diffs: {prompt_diff} / {len(df_v3)}")

# BCTC prompt lines count
v2_has_bctc_line = int(df_v2["text_prompt_prefix"].str.contains(r"^BCTC Q\d/\d{4} \[SRC: ", regex=True, flags=re.M).sum())
v3_has_bctc_line = int(df_v3["text_prompt_prefix"].str.contains(r"^BCTC Q\d/\d{4} \[SRC: ", regex=True, flags=re.M).sum())
print(f"Prompts with BCTC line: v2={v2_has_bctc_line:,}, v3={v3_has_bctc_line:,} (Diff: {v3_has_bctc_line - v2_has_bctc_line})")

# Check KDH specifically
kdh_v2_has_bctc = int(df_v2[is_kdh]["text_prompt_prefix"].str.contains(r"^BCTC Q\d/\d{4} \[SRC: ", regex=True, flags=re.M).sum())
kdh_v3_has_bctc = int(df_v3[is_kdh]["text_prompt_prefix"].str.contains(r"^BCTC Q\d/\d{4} \[SRC: ", regex=True, flags=re.M).sum())
print(f"KDH sessions with BCTC line: v2={kdh_v2_has_bctc:,} / {is_kdh.sum():,}, v3={kdh_v3_has_bctc:,} / {is_kdh.sum():,}")

cols_diff = {}
for col in df_v2.columns:
    cols_diff[col] = df_v2[col].equals(df_v3[col])

print("\nEquality across all 29 columns (v2 vs v3):")
all_identical = all(cols_diff.values())
for col, eq in cols_diff.items():
    print(f"  {col}: {'MATCH (100% IDENTICAL)' if eq else 'MISMATCH'}")
print(f"\nAll 29 columns 100% identical: {all_identical}")

print("\n" + "=" * 80)
print("AUDIT SUCCESSFUL: 100% PASS ALL GATES AND ZERO LOOKAHEAD BIAS TESTS!")
print("=" * 80)
