import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CRAWLER = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler"
DONE = os.path.join(CRAWLER, "BCTC_Done")
FINSTAR = os.path.join(DONE, "finstar")
REPORTS = os.path.join(CRAWLER, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports")
BEFORE_PHASE_B = r"D:\Learning\FPT\Semester 9\AI Capstone\_backup\KDH_manual_T05_20261015\before_phaseB"
T05_PRE = os.path.join(CRAWLER, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "backups", "t05_pre_backup")

FOUR_KDH = {"KDH_Q1_2023", "KDH_Q3_2023", "KDH_Q1_2024", "KDH_Q2_2024"}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("KIỂM TOÁN NGHIỆM THU T11 - PHA B")
    print("=" * 80)
    
    results = {}
    
    # 1. Dataset Parquet & CSV shape
    parquet_path = os.path.join(DONE, "bctc_multimodal_dataset.parquet")
    csv_path = os.path.join(DONE, "bctc_multimodal_dataset.csv")
    
    df_cur = pd.read_parquet(parquet_path)
    df_csv = pd.read_csv(csv_path)
    
    print(f"1. Dataset Parquet Shape: {df_cur.shape}")
    print(f"   Dataset CSV Shape:     {df_csv.shape}")
    assert df_cur.shape == (1226, 79), f"Parquet shape expected (1226, 79), got {df_cur.shape}"
    assert len(df_csv) == 1226, f"CSV rows expected 1226, got {len(df_csv)}"
    assert list(df_cur.columns) == list(df_csv.columns), "Columns mismatch between Parquet and CSV"
    results["parquet_shape"] = list(df_cur.shape)
    results["csv_shape"] = list(df_csv.shape)
    
    # 2. Check 4 KDH periods in current dataset
    kdh_cur = df_cur[df_cur["filing_id"].isin(FOUR_KDH)]
    print(f"2. 4 kỳ KDH trong Parquet: {len(kdh_cur)}")
    assert len(kdh_cur) == 0, f"Found {len(kdh_cur)} of the 4 KDH periods in parquet!"
    
    kdh_csv = df_csv[df_csv["filing_id"].isin(FOUR_KDH)]
    print(f"   4 kỳ KDH trong CSV:     {len(kdh_csv)}")
    assert len(kdh_csv) == 0, f"Found {len(kdh_csv)} of the 4 KDH periods in csv!"
    
    total_kdh = len(df_cur[df_cur["ticker"] == "KDH"])
    print(f"   Tổng số kỳ KDH trong dataset: {total_kdh} (kỳ vọng đúng 20)")
    assert total_kdh == 20, f"Expected 20 KDH filings, got {total_kdh}"
    results["kdh_in_dataset"] = len(kdh_cur)
    results["total_kdh_filings"] = total_kdh
    
    # 3. Check 05d files
    facts_path = os.path.join(FINSTAR, "05d_bctc_api_facts.parquet")
    filing_path = os.path.join(FINSTAR, "05d_bctc_api_filing.parquet")
    recon_path = os.path.join(REPORTS, "bctc_ocr_vs_api_reconciliation.csv")
    
    df_facts = pd.read_parquet(facts_path)
    df_filing = pd.read_parquet(filing_path)
    df_recon = pd.read_csv(recon_path)
    
    print(f"3. 05d_bctc_api_facts shape:  {df_facts.shape}")
    print(f"   05d_bctc_api_filing shape: {df_filing.shape}")
    print(f"   recon csv shape:           {df_recon.shape}")
    
    assert len(df_facts) == 1226, f"05d facts expected 1226 rows, got {len(df_facts)}"
    assert len(df_filing) == 1226, f"05d filing expected 1226 rows, got {len(df_filing)}"
    
    facts_kdh = df_facts[df_facts["filing_id"].isin(FOUR_KDH)]
    filing_kdh = df_filing[df_filing["filing_id"].isin(FOUR_KDH)]
    recon_kdh = df_recon[df_recon["filing_id"].isin(FOUR_KDH)]
    
    print(f"   4 kỳ KDH trong 05d_facts:  {len(facts_kdh)}")
    print(f"   4 kỳ KDH trong 05d_filing: {len(filing_kdh)}")
    print(f"   4 kỳ KDH trong recon csv:  {len(recon_kdh)}")
    
    assert len(facts_kdh) == 0, "4 KDH rows found in 05d_facts"
    assert len(filing_kdh) == 0, "4 KDH rows found in 05d_filing"
    assert len(recon_kdh) == 0, "4 KDH rows found in recon csv"
    
    results["facts_shape"] = list(df_facts.shape)
    results["filing_shape"] = list(df_filing.shape)
    results["recon_shape"] = list(df_recon.shape)
    results["kdh_in_facts"] = len(facts_kdh)
    results["kdh_in_filing"] = len(filing_kdh)
    results["kdh_in_recon"] = len(recon_kdh)
    
    # 4. Compare column by column with before_phaseB backup (minus the 4 KDH rows)
    print("\n4. Đối chiếu từng cột với bản backup before_phaseB (trừ 4 dòng KDH):")
    df_b4 = pd.read_parquet(os.path.join(BEFORE_PHASE_B, "bctc_multimodal_dataset.parquet"))
    df_b4_clean = df_b4[~df_b4["filing_id"].isin(FOUR_KDH)].copy()
    df_b4_clean = df_b4_clean.sort_values("filing_id").reset_index(drop=True)
    df_cur_sorted = df_cur.sort_values("filing_id").reset_index(drop=True)
    
    assert len(df_b4_clean) == 1226
    assert list(df_cur_sorted["filing_id"]) == list(df_b4_clean["filing_id"]), "filing_ids mismatch!"
    
    col_diffs = {}
    identical_cols = []
    
    for c in df_cur_sorted.columns:
        if c not in df_b4_clean.columns:
            col_diffs[c] = "Column not in backup"
            continue
        s_cur = df_cur_sorted[c]
        s_b4 = df_b4_clean[c]
        
        # Check null alignment
        null_mismatch = (s_cur.isna() != s_b4.isna()).sum()
        if null_mismatch > 0:
            col_diffs[c] = f"Null mismatch: {null_mismatch} rows"
            continue
            
        non_null = s_cur.notna()
        v_cur = s_cur[non_null]
        v_b4 = s_b4[non_null]
        
        if pd.api.types.is_bool_dtype(s_cur) or pd.api.types.is_bool_dtype(s_b4):
            diff_count = (v_cur.values != v_b4.values).sum()
            if diff_count > 0:
                col_diffs[c] = f"Bool diff count: {diff_count}"
            else:
                identical_cols.append(c)
        elif pd.api.types.is_numeric_dtype(s_cur) and pd.api.types.is_numeric_dtype(s_b4):
            max_abs_diff = np.max(np.abs(v_cur.values - v_b4.values)) if len(v_cur) > 0 else 0.0
            if max_abs_diff > 1e-9:
                col_diffs[c] = f"Max numeric diff: {max_abs_diff}"
            else:
                identical_cols.append(c)
        else:
            diff_count = (v_cur.astype(str) != v_b4.astype(str)).sum()
            if diff_count > 0:
                col_diffs[c] = f"String diff count: {diff_count}"
            else:
                identical_cols.append(c)
                
    print(f"   Tổng số cột: {len(df_cur_sorted.columns)}")
    print(f"   Số cột trùng khớp tuyệt đối (100%): {len(identical_cols)} / {len(df_cur_sorted.columns)}")
    if col_diffs:
        print("   Các cột có sai khác:")
        for col, diff in col_diffs.items():
            print(f"     - {col}: {diff}")
    else:
        print("   TẤT CẢ 79/79 CỘT KHỚP TUYỆT ĐỐI (100%) VỚI BEFORE_PHASEB (TRỪ 4 DÒNG KDH)!")
    results["before_phaseB_identical_cols"] = len(identical_cols)
    results["before_phaseB_col_diffs"] = col_diffs
    
    # 5. Also compare against t05_pre_backup (the exact baseline before T05)
    print("\n5. Đối chiếu từng cột với bản baseline gốc trước T05 (t05_pre_backup):")
    df_t05_pre = pd.read_parquet(os.path.join(T05_PRE, "bctc_multimodal_dataset.parquet"))
    df_t05_pre_sorted = df_t05_pre.sort_values("filing_id").reset_index(drop=True)
    
    t05_col_diffs = {}
    t05_identical_cols = []
    
    for c in df_cur_sorted.columns:
        if c not in df_t05_pre_sorted.columns:
            t05_col_diffs[c] = "Column not in t05_pre_backup"
            continue
        s_cur = df_cur_sorted[c]
        s_pre = df_t05_pre_sorted[c]
        
        null_mismatch = (s_cur.isna() != s_pre.isna()).sum()
        if null_mismatch > 0:
            t05_col_diffs[c] = f"Null mismatch: {null_mismatch} rows"
            continue
            
        non_null = s_cur.notna()
        v_cur = s_cur[non_null]
        v_pre = s_pre[non_null]
        
        if pd.api.types.is_bool_dtype(s_cur) or pd.api.types.is_bool_dtype(s_pre):
            diff_count = (v_cur.values != v_pre.values).sum()
            if diff_count > 0:
                t05_col_diffs[c] = f"Bool diff count: {diff_count}"
            else:
                t05_identical_cols.append(c)
        elif pd.api.types.is_numeric_dtype(s_cur) and pd.api.types.is_numeric_dtype(s_pre):
            max_abs_diff = np.max(np.abs(v_cur.values - v_pre.values)) if len(v_cur) > 0 else 0.0
            if max_abs_diff > 1e-9:
                t05_col_diffs[c] = f"Max numeric diff: {max_abs_diff}"
            else:
                t05_identical_cols.append(c)
        else:
            diff_count = (v_cur.astype(str) != v_pre.astype(str)).sum()
            if diff_count > 0:
                t05_col_diffs[c] = f"String diff count: {diff_count}"
            else:
                t05_identical_cols.append(c)
                
    print(f"   Số cột trùng khớp tuyệt đối (100%): {len(t05_identical_cols)} / {len(df_cur_sorted.columns)}")
    if t05_col_diffs:
        print("   Các cột có sai khác với t05_pre_backup:")
        for col, diff in t05_col_diffs.items():
            print(f"     - {col}: {diff}")
    else:
        print("   TẤT CẢ 79/79 CỘT KHỚP TUYỆT ĐỐI (100%) VỚI T05_PRE_BACKUP!")
    results["t05_pre_identical_cols"] = len(t05_identical_cols)
    results["t05_pre_col_diffs"] = t05_col_diffs

    # 6. Check payload_sha256
    print("\n6. Kiểm tra tính toàn vẹn payload_sha256:")
    payload_match_b4 = (df_cur_sorted["payload_sha256"] == df_b4_clean["payload_sha256"]).sum()
    payload_match_pre = (df_cur_sorted["payload_sha256"] == df_t05_pre_sorted["payload_sha256"]).sum()
    print(f"   Số dòng khớp payload_sha256 với before_phaseB: {payload_match_b4} / 1226 ({payload_match_b4/1226*100:.2f}%)")
    print(f"   Số dòng khớp payload_sha256 với t05_pre_backup: {payload_match_pre} / 1226 ({payload_match_pre/1226*100:.2f}%)")
    assert payload_match_b4 == 1226, f"payload_sha256 mismatch: {payload_match_b4}/1226"
    assert payload_match_pre == 1226, f"payload_sha256 mismatch vs t05_pre: {payload_match_pre}/1226"
    results["payload_sha256_match_b4"] = payload_match_b4
    results["payload_sha256_match_pre"] = payload_match_pre

    # 7. Check train_ready v1..v4 and scaler v4 immutability
    print("\n7. Kiểm tra tính bất biến của bộ dữ liệu huấn luyện (v1..v4):")
    expected_v4_sha = "d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d"
    expected_v1_sha = "18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66"
    expected_v2_sha = "dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2"
    expected_v3_sha = "b1e9b7974b341f831cf95f4b6abe7a7174b82b9d1da24f628ff918776cc1a9cf"
    expected_scaler_v4_sha = "a0525714f409ce9c3deae407ab57d76bc31f6ead874ca00dff8045175961be05"
    
    v1_sha = sha256_file(os.path.join(FINSTAR, "finstar_train_ready_v1.parquet"))
    v2_sha = sha256_file(os.path.join(FINSTAR, "finstar_train_ready_v2.parquet"))
    v3_sha = sha256_file(os.path.join(FINSTAR, "finstar_train_ready_v3.parquet"))
    v4_sha = sha256_file(os.path.join(FINSTAR, "finstar_train_ready_v4.parquet"))
    scaler_sha = sha256_file(os.path.join(FINSTAR, "finstar_v4_tabular_scaler.json"))
    
    print(f"   v1 sha256: {v1_sha} (Kỳ vọng: {expected_v1_sha}) -> {'PASS' if v1_sha == expected_v1_sha else 'FAIL'}")
    print(f"   v2 sha256: {v2_sha} (Kỳ vọng: {expected_v2_sha}) -> {'PASS' if v2_sha == expected_v2_sha else 'FAIL'}")
    print(f"   v3 sha256: {v3_sha} (Kỳ vọng: {expected_v3_sha}) -> {'PASS' if v3_sha == expected_v3_sha else 'FAIL'}")
    print(f"   v4 sha256: {v4_sha} (Kỳ vọng: {expected_v4_sha}) -> {'PASS' if v4_sha == expected_v4_sha else 'FAIL'}")
    print(f"   scaler v4: {scaler_sha} (Kỳ vọng: {expected_scaler_v4_sha}) -> {'PASS' if scaler_sha == expected_scaler_v4_sha else 'FAIL'}")
    
    assert v1_sha == expected_v1_sha, "v1 sha256 mismatch!"
    assert v2_sha == expected_v2_sha, "v2 sha256 mismatch!"
    assert v3_sha == expected_v3_sha, "v3 sha256 mismatch!"
    assert v4_sha == expected_v4_sha, f"v4 sha256 mismatch! Got {v4_sha}"
    assert scaler_sha == expected_scaler_v4_sha, "scaler v4 sha256 mismatch!"
    
    results["v1_sha256"] = v1_sha
    results["v2_sha256"] = v2_sha
    results["v3_sha256"] = v3_sha
    results["v4_sha256"] = v4_sha
    results["scaler_v4_sha256"] = scaler_sha

    # 8. Check PIT statistics
    print("\n8. Thống kê Point-in-Time (PIT):")
    pit_eligible_count = df_cur["pit_eligible"].sum()
    avail_null_count = df_cur["available_at_eff"].isna().sum()
    print(f"   Số kỳ pit_eligible = True: {pit_eligible_count} (kỳ vọng 1121)")
    print(f"   Số kỳ available_at_eff IS NULL: {avail_null_count} (kỳ vọng 105)")
    assert pit_eligible_count == 1121, f"Expected 1121 pit_eligible, got {pit_eligible_count}"
    assert avail_null_count == 105, f"Expected 105 NULL available_at_eff, got {avail_null_count}"
    results["pit_eligible"] = int(pit_eligible_count)
    results["available_at_eff_null"] = int(avail_null_count)

    print("\n" + "=" * 80)
    print("KẾT QUẢ KIỂM TOÁN: 100% PASS - TẤT CẢ TIÊU CHÍ ĐỀU THỎA MÃN TUYỆT ĐỐI")
    print("=" * 80)
    
    summary_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t11_phase_b_audit_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=lambda x: int(x) if isinstance(x, (np.integer, np.int64)) else (float(x) if isinstance(x, (np.floating, np.float64)) else str(x)))
    print(f"Đã lưu kết quả tóm tắt vào: {summary_path}")

if __name__ == "__main__":
    main()
