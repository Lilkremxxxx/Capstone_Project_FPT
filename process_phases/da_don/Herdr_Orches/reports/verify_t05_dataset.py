import os
import sys
import json
import pandas as pd
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\scripts")
from point_in_time import payload_hash, revalidate_archived_versions, ALL_PIT_STATUSES, VERIFIED_STATUSES
from enrich_publication_dataset import load_publication_inputs

DONE = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done"
BACKUP_DIR = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Process\11_Feature_Engineering_FinSTAR\backups\t05_pre_backup"

pq_path = os.path.join(DONE, "bctc_multimodal_dataset.parquet")
csv_path = os.path.join(DONE, "bctc_multimodal_dataset.csv")
ver_path = os.path.join(DONE, "bctc_multimodal_versions.parquet")
old_pq_path = os.path.join(BACKUP_DIR, "bctc_multimodal_dataset.parquet")

df = pd.read_parquet(pq_path)
df_csv = pd.read_csv(csv_path)
df_old = pd.read_parquet(old_pq_path)
df_ver = pd.read_parquet(ver_path)

print("=" * 80)
print("KIỂM THỬ NGHIỆM THU T05 - MULTIMODAL DATASET")
print("=" * 80)

# 1. Kích thước & Trùng khóa
print(f"1. Kích thước Parquet: {df.shape} (Kỳ vọng: 1230 x 79)")
assert df.shape == (1230, 79), f"Sai shape: {df.shape}"
print(f"   Kích thước CSV:     {df_csv.shape} (Kỳ vọng: 1230 dòng)")
assert len(df_csv) == 1230, f"CSV sai số dòng: {len(df_csv)}"

dup_keys = df.duplicated(subset=["ticker", "year", "quarter"]).sum()
print(f"   Trùng khóa (ticker, year, quarter): {dup_keys} (Kỳ vọng: 0)")
assert dup_keys == 0, "Trùng khóa!"

# 2. Kiểm tra payload_sha256 khớp 100% trên toàn bộ 1.230 dòng
mismatched_hashes = 0
for idx, r in df.iterrows():
    h = payload_hash(r)
    if h != r["payload_sha256"]:
        mismatched_hashes += 1
print(f"2. payload_sha256 khớp toàn bộ: {len(df) - mismatched_hashes} / {len(df)} (Lệch: {mismatched_hashes})")
assert mismatched_hashes == 0, f"Có {mismatched_hashes} dòng không khớp payload_sha256!"

# 3. So sánh 1.226 kỳ cũ với bản backup trước khi chạy T05
print("\n3. So sánh 1.226 kỳ cũ với bản backup trước T05:")
old_filing_ids = set(df_old["filing_id"])
new_filing_ids = set(df["filing_id"])
added_filings = new_filing_ids - old_filing_ids
print(f"   Số kỳ thêm mới: {len(added_filings)} -> {sorted(added_filings)}")
assert added_filings == {"KDH_Q1_2023", "KDH_Q3_2023", "KDH_Q1_2024", "KDH_Q2_2024"}, f"Sai kỳ thêm mới: {added_filings}"

df_old_subset = df_old.sort_values("filing_id").reset_index(drop=True)
df_new_subset = df[df["filing_id"].isin(old_filing_ids)].sort_values("filing_id").reset_index(drop=True)

assert len(df_old_subset) == len(df_new_subset) == 1226

# Compare column by column
col_diffs = []
for c in df_old.columns:
    s_old = df_old_subset[c]
    s_new = df_new_subset[c]
    # Check if equal including NaNs
    diff_mask = ~(s_old.isna() & s_new.isna()) & (s_old != s_new)
    if diff_mask.any():
        col_diffs.append((c, diff_mask.sum()))

print(f"   Cột có thay đổi giá trị trong 1.226 kỳ cũ: {len(col_diffs)}")
if col_diffs:
    for c, cnt in col_diffs:
        print(f"     [!] Cột {c}: {cnt} dòng khác")
else:
    print("   ✅ 100% (1.226/1.226 kỳ cũ) BẢO TOÀN NGUYÊN VẸN TẤT CẢ GIÁ TRỊ CỦA MỌI CỘT!")
assert len(col_diffs) == 0, "Có cột bị thay đổi giá trị!"

# 4. Replay revalidate_archived_versions
print("\n4. Replay revalidate_archived_versions (1.121 kỳ có provenance):")
manifest, sessions = load_publication_inputs()
try:
    checked = revalidate_archived_versions(df_ver, manifest, sessions, ALL_PIT_STATUSES)
    print(f"   ✅ REPLAY THÀNH CÔNG: {len(checked)} / {len(df_ver)} kỳ (0 ngày bị thay đổi)!")
except Exception as e:
    print(f"   ❌ LỖI REPLAY: {e}")
    raise

# 5. Kiểm tra 4 kỳ KDH mới thêm
print("\n5. Thông tin chi tiết 4 kỳ KDH mới thêm:")
kdh_new = df[df["filing_id"].isin(added_filings)].sort_values(["year", "quarter"])
cols_to_print = ["filing_id", "revenue_ty_vnd", "npat_ty_vnd", "total_assets_ty_vnd", "api_revenue_ty_vnd", "api_npat_parent_ty_vnd", "publication_status", "available_at", "available_at_eff"]
for idx, r in kdh_new.iterrows():
    print(f"   --- {r['filing_id']} ---")
    for col in cols_to_print:
        print(f"     {col}: {r[col]}")

print("\n" + "=" * 80)
print("🎉 TẤT CẢ CÁC BƯỚC KIỂM THỬ DATASET ĐÃ ĐẠT 100% PASS!")
print("=" * 80)
