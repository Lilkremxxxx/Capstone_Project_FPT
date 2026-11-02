import os
import sys
import pandas as pd

def merge_parquet_and_metadata(base_dir=".", machine2_dir="machine2_data"):
    main_parquet = os.path.join(base_dir, "data", "processed", "quarterly_documents.parquet")
    main_csv = os.path.join(base_dir, "data", "processed", "quarterly_documents_metadata.csv")
    
    m2_parquet = os.path.join(machine2_dir, "quarterly_documents.parquet")
    m2_csv = os.path.join(machine2_dir, "quarterly_documents_metadata.csv")

    if not os.path.exists(m2_parquet):
        print(f"[-] Khong tim thay file {m2_parquet} tu may 2!")
        print(f"    Vui long copy file quarterly_documents.parquet tu may 2 vao thu muc: {machine2_dir}")
        return

    print(f"[*] Dang doc dataset goc: {main_parquet}")
    df1 = pd.read_parquet(main_parquet)
    print(f"    May 1 records: {len(df1)}")

    print(f"[*] Dang doc dataset may 2: {m2_parquet}")
    df2 = pd.read_parquet(m2_parquet)
    print(f"    May 2 records: {len(df2)}")

    # Gộp và deduplicate theo ticker, year, quarter, document_type
    combined_df = pd.concat([df1, df2], ignore_index=True)
    dedup_cols = ["ticker", "year", "quarter", "document_type"]
    initial_len = len(combined_df)
    combined_df = combined_df.drop_duplicates(subset=dedup_cols, keep="last")
    print(f"[+] Da gop tong cong {len(combined_df)} records (loai bo {initial_len - len(combined_df)} ban ghi trung lap)")

    # Ghi lại file parquet
    combined_df.to_parquet(main_parquet, index=False)
    print(f"[OK] Da cap nhat {main_parquet}")

    # Gộp metadata csv nếu có
    if os.path.exists(main_csv) and os.path.exists(m2_csv):
        c1 = pd.read_csv(main_csv)
        c2 = pd.read_csv(m2_csv)
        combined_csv = pd.concat([c1, c2], ignore_index=True).drop_duplicates(subset=dedup_cols, keep="last")
        combined_csv.to_csv(main_csv, index=False)
        print(f"[OK] Da cap nhat {main_csv}")

    pass_count = combined_df["quality_gate_passed"].sum() if "quality_gate_passed" in combined_df.columns else "N/A"
    print(f"\n================ SUMMARY ================")
    print(f"Tong so ban ghi: {len(combined_df)}")
    print(f"So ban ghi Pass Quality Gate: {pass_count}")
    print(f"Danh sach ma co trong dataset: {sorted(combined_df['ticker'].unique().tolist())}")

if __name__ == "__main__":
    m2_path = sys.argv[1] if len(sys.argv) > 1 else "machine2_data"
    merge_parquet_and_metadata(".", m2_path)
