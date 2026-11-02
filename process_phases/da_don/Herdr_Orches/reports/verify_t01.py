import os
import sys
import json
import glob
from pathlib import Path
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

BC_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler")
STOCK_UNIVERSE_PATH = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json")

def print_header(title):
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)

def criterion_1_file_inventory():
    print_header("CRITERION 1: DANH MỤC FILE & SO SÁNH SPEC README MỤC 8")
    
    # 1. Level-1 of BC
    print("\n[1.1] Level-1 of BC (BCTC_Crawler):")
    bc_l1 = sorted([p.name + ("/" if p.is_dir() else "") for p in BC_DIR.iterdir()])
    for item in bc_l1:
        print(f"  - {item}")
        
    # 2. Level-1 of BC/BCTC_Done
    print("\n[1.2] Level-1 of BC/BCTC_Done:")
    bctc_done_dir = BC_DIR / "BCTC_Done"
    done_l1 = sorted([p.name + ("/" if p.is_dir() else "") for p in bctc_done_dir.iterdir()])
    for item in done_l1:
        print(f"  - {item}")
        
    # 3. Level-1 of BC/BCTC_Done/finstar
    print("\n[1.3] Level-1 of BC/BCTC_Done/finstar:")
    finstar_dir = bctc_done_dir / "finstar"
    if finstar_dir.exists():
        finstar_l1 = sorted([p.name + ("/" if p.is_dir() else "") for p in finstar_dir.iterdir()])
        for item in finstar_l1:
            print(f"  - {item}")
    else:
        print("  [ERROR] finstar dir does not exist!")

    # 4. Level-1 of BC/scripts
    print("\n[1.4] Level-1 of BC/scripts:")
    scripts_dir = BC_DIR / "scripts"
    scripts_l1 = sorted([p.name + ("/" if p.is_dir() else "") for p in scripts_dir.iterdir()])
    for item in scripts_l1:
        print(f"  - {item}")

    # 5. Level-1 of BC/scripts/finstar
    print("\n[1.5] Level-1 of BC/scripts/finstar:")
    scripts_finstar_dir = scripts_dir / "finstar"
    if scripts_finstar_dir.exists():
        scripts_finstar_l1 = sorted([p.name + ("/" if p.is_dir() else "") for p in scripts_finstar_dir.iterdir()])
        for item in scripts_finstar_l1:
            print(f"  - {item}")
    else:
        print("  [ERROR] scripts/finstar dir does not exist!")

    # Comparison with README Phase 11 Section 8 spec for BCTC_Done/
    print("\n[1.6] So sánh BCTC_Done với Spec README mục 8:")
    spec_bctc_done = {
        "bctc_multimodal_dataset.parquet",
        "bctc_multimodal_dataset.csv",
        "bctc_multimodal_versions.parquet",
        "vietcap_statements_quarterly.parquet",
        "publication_manifest.jsonl",
        "publication_lineage.jsonl",
        "provider_publication_dates.jsonl",
        "publication_pdf_versions",
        "Stock_universe",
        "finstar"
    }
    actual_bctc_done = {p.name for p in bctc_done_dir.iterdir()}
    extra_done = actual_bctc_done - spec_bctc_done
    missing_done = spec_bctc_done - actual_bctc_done
    print(f"  * BCTC_Done Thừa ({len(extra_done)}): {sorted(list(extra_done))}")
    print(f"  * BCTC_Done Thiếu ({len(missing_done)}): {sorted(list(missing_done))}")

    # Comparison for finstar/
    print("\n[1.7] So sánh finstar/ với Spec README mục 8:")
    # README lists: finstar_train_ready_v2.parquet (+ scaler JSON), finstar_train_ready_v1.parquet, bctc_feature_registry.csv, 01...05*.parquet
    actual_finstar = {p.name for p in finstar_dir.iterdir()} if finstar_dir.exists() else set()
    print(f"  * Files in finstar/ ({len(actual_finstar)}):")
    for f in sorted(list(actual_finstar)):
        print(f"    - {f}")

def criterion_2_junk_and_waste():
    print_header("CRITERION 2: RÁC, CACHE, CHECKPOINTS, VÀ FILE 0 BYTE TRONG TOÀN BC")
    
    pycache_dirs = []
    pytest_cache_dirs = []
    log_files = []
    tmp_files = []
    checkpoint_files = []
    backup_files = []
    phase_backups_dirs = []
    zero_byte_files = []
    
    total_junk_size = 0
    total_phase_backup_size = 0
    
    for root, dirs, files in os.walk(BC_DIR):
        r_path = Path(root)
        
        # Check dirs
        for d in dirs:
            dir_path = r_path / d
            if d == "__pycache__":
                pycache_dirs.append(dir_path)
            elif d == ".pytest_cache":
                pytest_cache_dirs.append(dir_path)
            elif "backup" in d.lower() and "phase" in str(r_path).lower():
                phase_backups_dirs.append(dir_path)
                
        # Check files
        for f in files:
            f_path = r_path / f
            try:
                size = f_path.stat().st_size
            except Exception:
                size = 0
                
            # 0-byte file
            if size == 0:
                zero_byte_files.append((f_path, size))
                
            # Log file
            if f.endswith(".log"):
                log_files.append((f_path, size))
                total_junk_size += size
                
            # Tmp file
            if f.endswith(".tmp") or ".tmp." in f:
                tmp_files.append((f_path, size))
                total_junk_size += size
                
            # Checkpoint file
            if "checkpoint" in f.lower() or "checkpoint" in root.lower():
                checkpoint_files.append((f_path, size))
                total_junk_size += size
                
            # Backup file
            if ("_backup" in f.lower() or f.endswith(".bak")) and "backups" not in [p.lower() for p in r_path.parts]:
                backup_files.append((f_path, size))
                total_junk_size += size

    # Calculate pycache size
    pycache_size = 0
    for p in pycache_dirs:
        for f in p.rglob("*"):
            if f.is_file():
                pycache_size += f.stat().st_size
    total_junk_size += pycache_size

    # Calculate pytest_cache size
    pytest_size = 0
    for p in pytest_cache_dirs:
        for f in p.rglob("*"):
            if f.is_file():
                pytest_size += f.stat().st_size
    total_junk_size += pytest_size

    # Calculate phase intentional backups size
    for root, dirs, files in os.walk(BC_DIR):
        r_parts = [p.lower() for p in Path(root).parts]
        if "backups" in r_parts:
            for f in files:
                try:
                    total_phase_backup_size += (Path(root) / f).stat().st_size
                except Exception:
                    pass

    print(f"1. __pycache__ folders: {len(pycache_dirs)} (Dung lượng: {pycache_size / 1024:.2f} KB)")
    for p in pycache_dirs:
        print(f"   - {p.relative_to(BC_DIR)}")
        
    print(f"\n2. .pytest_cache folders: {len(pytest_cache_dirs)} (Dung lượng: {pytest_size / 1024:.2f} KB)")
    for p in pytest_cache_dirs:
        print(f"   - {p.relative_to(BC_DIR)}")

    print(f"\n3. *.log files: {len(log_files)}")
    for f, sz in log_files:
        print(f"   - {f.relative_to(BC_DIR)} ({sz} bytes)")

    print(f"\n4. *.tmp files: {len(tmp_files)}")
    for f, sz in tmp_files:
        print(f"   - {f.relative_to(BC_DIR)} ({sz} bytes)")

    print(f"\n5. Checkpoint files: {len(checkpoint_files)}")
    for f, sz in checkpoint_files:
        print(f"   - {f.relative_to(BC_DIR)} ({sz} bytes)")

    print(f"\n6. File *_backup* / *.bak ngoài intentional backups/: {len(backup_files)}")
    for f, sz in backup_files:
        print(f"   - {f.relative_to(BC_DIR)} ({sz} bytes)")

    print(f"\n7. File 0 byte: {len(zero_byte_files)}")
    for f, sz in zero_byte_files:
        print(f"   - {f.relative_to(BC_DIR)}")

    print(f"\n8. Thư mục backups/ của các phase (Intentional): Dung lượng = {total_phase_backup_size / (1024*1024):.2f} MB")
    
    print(f"\n=> TỔNG RÁC PHÁT HIỆN: {total_junk_size / 1024:.2f} KB ({total_junk_size} bytes)")

def criterion_3_stock_universe():
    print_header("CRITERION 3: STOCK_UNIVERSE KIỂM TRA 48 MÃ VÀ FILE TRUNG GIAN")
    
    with open(STOCK_UNIVERSE_PATH, "r", encoding="utf-8") as f:
        universe_data = json.load(f)
    expected_symbols = set(universe_data.get("symbols_list", []))
    print(f"Số mã chuẩn trong Stock_universe.json: {len(expected_symbols)}")
    
    stock_universe_dir = BC_DIR / "BCTC_Done" / "Stock_universe"
    if not stock_universe_dir.exists():
        print(f"[FAIL] Directory not found: {stock_universe_dir}")
        return
        
    actual_dirs = {p.name for p in stock_universe_dir.iterdir() if p.is_dir()}
    actual_files = [p.name for p in stock_universe_dir.iterdir() if p.is_file()]
    
    missing_symbols = expected_symbols - actual_dirs
    extra_dirs = actual_dirs - expected_symbols
    
    print(f"Số thư mục mã hiện tại: {len(actual_dirs)}")
    print(f"Mã thiếu: {missing_symbols}")
    print(f"Thư mục thừa: {extra_dirs}")
    print(f"File thừa ở gốc Stock_universe/: {actual_files}")
    
    # Check intermediate files inside each symbol folder
    # Looking for checkpoint/milestone/bctc_import
    intermediate_files = []
    symbol_files_summary = {}
    for sym_dir in sorted(list(actual_dirs)):
        p_sym = stock_universe_dir / sym_dir
        files = list(p_sym.iterdir())
        symbol_files_summary[sym_dir] = len(files)
        for f in files:
            fname = f.name.lower()
            if any(k in fname for k in ["checkpoint", "milestone", "bctc_import", "log"]):
                intermediate_files.append((f.relative_to(stock_universe_dir), f.stat().st_size))
                
    print(f"\nSố file trung gian (checkpoint/milestone/bctc_import/log) tìm thấy trong 48 mã: {len(intermediate_files)}")
    for f, sz in intermediate_files:
        print(f"  - {f} ({sz} bytes)")
        
    # Check subdirectories inside symbol folders
    subdirs_in_symbols = []
    for sym_dir in sorted(list(actual_dirs)):
        p_sym = stock_universe_dir / sym_dir
        for item in p_sym.iterdir():
            if item.is_dir():
                subdirs_in_symbols.append(item.relative_to(stock_universe_dir))
    print(f"\nThư mục con trong các mã cổ phiếu ({len(subdirs_in_symbols)}):")
    for d in subdirs_in_symbols:
        print(f"  - {d}")

def criterion_4_final_data():
    print_header("CRITERION 4: KIỂM TRA DỮ LIỆU CUỐI")
    
    # 4.1 bctc_multimodal_dataset.parquet
    parquet_path = BC_DIR / "BCTC_Done" / "bctc_multimodal_dataset.parquet"
    print(f"\n[4.1] Checking {parquet_path.name}:")
    if parquet_path.exists():
        df_mm = pd.read_parquet(parquet_path)
        rows, cols = df_mm.shape
        tickers = df_mm["ticker"].unique()
        n_tickers = len(tickers)
        dups = df_mm.duplicated(subset=["ticker", "year", "quarter"]).sum()
        print(f"  - Rows: {rows} (Expected: 1226)")
        print(f"  - Cols: {cols} (Expected: 79)")
        print(f"  - Unique tickers: {n_tickers} (Expected: 48)")
        print(f"  - Duplicate (ticker, year, quarter): {dups} (Expected: 0)")
        print(f"  - Columns: {list(df_mm.columns)}")
    else:
        print("  [FAIL] File not found!")

    # 4.2 bctc_multimodal_dataset.csv
    csv_path = BC_DIR / "BCTC_Done" / "bctc_multimodal_dataset.csv"
    print(f"\n[4.2] Checking {csv_path.name}:")
    if csv_path.exists():
        # Count lines directly or read with pandas
        df_csv = pd.read_csv(csv_path)
        print(f"  - Rows: {len(df_csv)} (Expected: 1226, match parquet)")
        print(f"  - Cols: {df_csv.shape[1]}")
    else:
        print("  [FAIL] File not found!")

    # 4.3 bctc_multimodal_versions.parquet
    versions_path = BC_DIR / "BCTC_Done" / "bctc_multimodal_versions.parquet"
    print(f"\n[4.3] Checking {versions_path.name}:")
    if versions_path.exists():
        df_ver = pd.read_parquet(versions_path)
        print(f"  - Rows: {len(df_ver)} (Expected: 1121)")
        print(f"  - Cols: {df_ver.shape[1]}")
        status_counts = df_ver["publication_status"].value_counts().to_dict()
        print(f"  - Breakdown by publication_status: {status_counts}")
        print(f"    (Expected: 60 VERIFIED + 1061 PROVIDER_CONSENSUS)")
    else:
        print("  [FAIL] File not found!")

    # 4.4 finstar_train_ready_v2.parquet
    train_v2_path = BC_DIR / "BCTC_Done" / "finstar" / "finstar_train_ready_v2.parquet"
    print(f"\n[4.4] Checking {train_v2_path.name}:")
    if train_v2_path.exists():
        df_v2 = pd.read_parquet(train_v2_path)
        print(f"  - Rows: {len(df_v2)} (Expected: 79676)")
        print(f"  - Cols: {df_v2.shape[1]}")
        print(f"  - Date range: {df_v2['prediction_at'].min()} to {df_v2['prediction_at'].max()}")
    else:
        print("  [FAIL] File not found!")

    # 4.5 Additional final files
    scaler_path = BC_DIR / "BCTC_Done" / "finstar" / "finstar_v2_tabular_scaler.json"
    registry_path = BC_DIR / "BCTC_Done" / "finstar" / "bctc_feature_registry.csv"
    train_v1_path = BC_DIR / "BCTC_Done" / "finstar" / "finstar_train_ready_v1.parquet"
    print(f"\n[4.5] Checking additional final files:")
    print(f"  - finstar_v2_tabular_scaler.json: {'EXISTS' if scaler_path.exists() else 'MISSING'}")
    print(f"  - bctc_feature_registry.csv: {'EXISTS' if registry_path.exists() else 'MISSING'}")
    print(f"  - finstar_train_ready_v1.parquet: {'EXISTS' if train_v1_path.exists() else 'MISSING'}")

def criterion_5_paths():
    print_header("CRITERION 5: ĐƯỜNG DẪN PUBLICATION_PDF_PATH TỒN TẠI TRÊN ĐĨA")
    
    # 5.1 In bctc_multimodal_dataset.parquet
    parquet_path = BC_DIR / "BCTC_Done" / "bctc_multimodal_dataset.parquet"
    if parquet_path.exists():
        df_mm = pd.read_parquet(parquet_path)
        pdf_cols = [c for c in df_mm.columns if "pdf" in c.lower() or "path" in c.lower()]
        print(f"Columns related to path in bctc_multimodal_dataset.parquet: {pdf_cols}")
        for col in pdf_cols:
            non_null = df_mm[col].dropna()
            sample = non_null.iloc[0] if len(non_null) > 0 else "None"
            print(f"  - Column '{col}': {len(non_null)} non-null entries. Sample: {sample}")
            missing_count = 0
            for p_str in non_null:
                p = Path(p_str)
                if not p.is_absolute():
                    p = BC_DIR / p
                if not p.exists():
                    missing_count += 1
            print(f"    Missing files on disk: {missing_count} / {len(non_null)}")

    # 5.2 In bctc_multimodal_versions.parquet
    versions_path = BC_DIR / "BCTC_Done" / "bctc_multimodal_versions.parquet"
    if versions_path.exists():
        df_ver = pd.read_parquet(versions_path)
        pdf_cols = [c for c in df_ver.columns if "pdf" in c.lower() or "path" in c.lower()]
        print(f"\nColumns related to path in bctc_multimodal_versions.parquet: {pdf_cols}")
        for col in pdf_cols:
            non_null = df_ver[col].dropna()
            sample = non_null.iloc[0] if len(non_null) > 0 else "None"
            print(f"  - Column '{col}': {len(non_null)} non-null entries. Sample: {sample}")
            missing_count = 0
            for p_str in non_null:
                p = Path(p_str)
                if not p.is_absolute():
                    p = BC_DIR / p
                if not p.exists():
                    missing_count += 1
            print(f"    Missing files on disk: {missing_count} / {len(non_null)}")

    # 5.3 In publication_manifest.jsonl
    manifest_path = BC_DIR / "BCTC_Done" / "publication_manifest.jsonl"
    print(f"\nChecking {manifest_path.name}:")
    if manifest_path.exists():
        missing_count = 0
        total_count = 0
        samples = []
        with open(manifest_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                total_count += 1
                data = json.loads(line)
                p_str = data.get("publication_pdf_path") or data.get("pdf_path")
                if p_str:
                    p = Path(p_str)
                    if not p.is_absolute():
                        p = BC_DIR / p
                    if not p.exists():
                        missing_count += 1
                        if len(samples) < 5:
                            samples.append(p_str)
        print(f"  - Total entries: {total_count}")
        print(f"  - Missing files on disk: {missing_count} / {total_count}")
        if samples:
            print(f"  - Samples of missing: {samples}")

    # 5.4 In publication_lineage.jsonl
    lineage_path = BC_DIR / "BCTC_Done" / "publication_lineage.jsonl"
    print(f"\nChecking {lineage_path.name}:")
    if lineage_path.exists():
        missing_count = 0
        total_count = 0
        samples = []
        with open(lineage_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                total_count += 1
                data = json.loads(line)
                p_str = data.get("publication_pdf_path") or data.get("pdf_path")
                if p_str:
                    p = Path(p_str)
                    if not p.is_absolute():
                        p = BC_DIR / p
                    if not p.exists():
                        missing_count += 1
                        if len(samples) < 5:
                            samples.append(p_str)
        print(f"  - Total entries: {total_count}")
        print(f"  - Missing files on disk: {missing_count} / {total_count}")
        if samples:
            print(f"  - Samples of missing: {samples}")

def main():
    criterion_1_file_inventory()
    criterion_2_junk_and_waste()
    criterion_3_stock_universe()
    criterion_4_final_data()
    criterion_5_paths()

if __name__ == "__main__":
    main()
