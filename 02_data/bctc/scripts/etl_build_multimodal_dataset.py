import os
import glob
import re
import math
import sys
import pandas as pd
import numpy as np
from enrich_publication_dataset import load_publication_inputs
from point_in_time import enrich_dataset, archive_versions
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_ROOT = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done"
OUT_DIR_PROCESS = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Process\07_Phase7_Universal_Semantic_Summary"
OUT_DIR_DONE = DATA_ROOT

def clean_numeric(val) -> float:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    m = re.search(r"([-\d\.,]+)", s)
    if not m:
        return None
    num_str = m.group(1).strip()
    
    if "." in num_str and "," in num_str:
        if num_str.rfind(".") > num_str.rfind(","):
            num_str = num_str.replace(",", "")
        else:
            num_str = num_str.replace(".", "").replace(",", ".")
    elif "," in num_str:
        parts = num_str.split(",")
        if len(parts) == 2 and len(parts[1]) <= 2:
            num_str = num_str.replace(",", ".")
        else:
            num_str = num_str.replace(",", "")
    elif "." in num_str:
        parts = num_str.split(".")
        if len(parts) == 2 and len(parts[1]) <= 2:
            pass
        else:
            num_str = num_str.replace(".", "")
            
    try:
        return float(num_str)
    except Exception:
        return None

def normalize_to_ty_vnd(val: float) -> float:
    """
    Quy đổi thống nhất về đơn vị TỶ VND (10^9 đồng) cho Tabular Features
    """
    if val is None or math.isnan(val):
        return None
    val_abs = abs(val)
    if val_abs >= 1e11:      # Đơn vị gốc là Đồng (VD: 100,000,000,000,000)
        return round(val / 1e9, 2)
    elif val_abs >= 1e8:     # Đơn vị gốc là Nghìn Đồng (VD: 100,000,000)
        return round(val / 1e6, 2)
    elif val_abs >= 1e5:     # Đơn vị gốc là Triệu Đồng (VD: 100,000)
        return round(val / 1e3, 2)
    else:                    # Đã là Tỷ VND (VD: 1,500.25 tỷ)
        return round(val, 2)

def parse_summary_file(file_path: str) -> dict:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    row = {"source_file": file_path}
    
    # 1. Trích xuất Ticker, Quarter, Year từ tên file hoặc header
    base_name = os.path.basename(file_path).lower()
    fm = re.search(r"([a-z0-9]+)_(q\d)_(\d{4})", base_name)
    if fm:
        row["ticker"] = fm.group(1).upper()
        row["quarter"] = fm.group(2).upper()
        row["year"] = int(fm.group(3))
    else:
        # Fallback từ nội dung
        tm = re.search(r"(?:BÁO CÁO TÀI CHÍNH|BCTC)\s+([A-Z0-9]+)\s+(Q\d)[/_](\d{4})", content)
        if not tm:
            tm = re.search(r"\(([A-Z0-9]+)\)\s*\n\*\*Kỳ báo cáo:\*\*\s*(Q\d)\s+năm\s+(\d{4})", content)
        if tm:
            row["ticker"] = tm.group(1).upper()
            row["quarter"] = tm.group(2).upper()
            row["year"] = int(tm.group(3))
        else:
            return None

    row["source_file"] = os.path.join(DATA_ROOT, row["ticker"], f"{row['ticker']}_output", "summary", os.path.basename(file_path))
    row["filing_id"] = f"{row['ticker']}_{row['quarter']}_{row['year']}"
    
    # Ngày kết thúc quý chuẩn hóa
    quarter_month_map = {"Q1": "03-31", "Q2": "06-30", "Q3": "09-30", "Q4": "12-31"}
    row["period_end_date"] = f"{row['year']}-{quarter_month_map.get(row['quarter'], '12-31')}"

    # 2. Nhận diện Ngành & Chuẩn mực Kế toán
    banking_tickers = {"ACB", "BID", "CTG", "HDB", "LPB", "MBB", "SHB", "STB", "TCB", "VCB", "VIB", "VPB"}
    if row["ticker"] in banking_tickers or "BANKING" in content:
        row["sector"] = "BANKING"
        row["accounting_standard"] = "TT 49/2014/TT-NHNN"
    else:
        row["sector"] = "CORPORATE"
        row["accounting_standard"] = "TT 200/2014/TT-BTC"

    # 3. Phân tích số liệu kế toán cốt lõi
    curr_ticker = row["ticker"]

    def smart_parse_phase7_cell(p2: str, p3: str, tk: str = "") -> float:
        if not p3 and not p2:
            return None
        val_p3 = None
        if p3:
            m_p3 = re.search(r"([-\d\.,]+)\s*tỷ", p3, re.IGNORECASE)
            if m_p3:
                val_p3 = clean_numeric(m_p3.group(1))

        val_p2 = clean_numeric(p2)

        # TH ngoại lệ 1: Ngân hàng BID v_p3 bị chia nhầm 1e9 thành 1.49 tỷ thay vì 1489957 tỷ
        if tk == "BID" and val_p2 is not None and val_p2 >= 1e5 and (val_p3 is not None and abs(val_p3) <= 5.0):
            return round(val_p2 / 1000.0, 2)

        # TH ngoại lệ 2: DXG/ITA/KDH/DCM số p3 bị ghi nhầm thành hàng triệu tỷ (> 500,000 tỷ) nhưng KHÔNG áp dụng cho BANKING hay các tập đoàn lớn
        is_bank = tk in ["ACB", "BID", "CTG", "HDB", "LPB", "MBB", "SHB", "STB", "TCB", "VCB", "VIB", "VPB"]
        if not is_bank and tk not in ["VIC", "VHM", "GAS", "PLX"] and val_p3 is not None and abs(val_p3) > 500_000:
            return round(val_p3 / 1e6, 2)

        # TH thông thường: nếu p3 có số tỷ VND
        if val_p3 is not None:
            return round(val_p3, 2)

        # Fallback từ p2
        if val_p2 is None:
            return None
        p2_lower = str(p2).lower()
        if "triệu" in p2_lower:
            return round(val_p2 / 1000.0, 2)
        elif "nghìn" in p2_lower:
            return round(val_p2 / 1e6, 2)
        elif "tỷ" in p2_lower:
            return round(val_p2, 2)
        else:
            return round(val_p2 / 1e9, 2) if abs(val_p2) >= 1e11 else round(val_p2, 2)

    def parse_phase4_metric(pattern_code: str, doc_text: str, tk: str = "") -> float:
        regex1 = rf"{pattern_code}\):.*?\*\*([-\d\.,]+)\s*VND\*\*.*?\(([-\d\.,]+)\s*tỷ"
        m1 = re.search(regex1, doc_text)
        if m1:
            orig_s, ty_s = m1.group(1), m1.group(2)
            v_orig = clean_numeric(orig_s)
            v_ty = clean_numeric(ty_s)
            # Các tập đoàn lớn lập BCTC theo Triệu VND nhưng parser cũ nhầm là VND: VHM, VIC
            if tk in ["VHM", "VIC"] and v_orig is not None and 1e5 <= abs(v_orig) < 1e11 and (v_ty is not None and abs(v_ty) < 5.0):
                return round(v_orig / 1000.0, 2)
            if v_ty is not None:
                return round(v_ty, 2)
            return round(v_orig / 1e9, 2)

        regex2 = rf"{pattern_code}\):.*?\(([-\d\.,]+)\s*tỷ"
        m2 = re.search(regex2, doc_text)
        if m2:
            return clean_numeric(m2.group(1))
        return None

    ta_val, eq_val, rev_val, ebt_val, npat_val, npat_parent_val, cfo_val = None, None, None, None, None, None, None
    mda_text = ""

    if "UNIVERSAL CORE METRICS" in content:
        row["pipeline_phase"] = "Phase 7 (Universal Semantic)"
        for line in content.splitlines():
            if "Tổng Tài sản" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    ta_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)
            elif "Vốn Chủ sở hữu" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    eq_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)
            elif "Doanh thu thuần" in line or "Thu nhập HĐ" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    rev_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)
            elif "Lợi nhuận trước thuế" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    ebt_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)
            elif "Lợi nhuận sau thuế" in line and "mẹ" not in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    npat_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)
            elif "Công ty mẹ" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    npat_parent_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)
            elif "Dòng tiền thuần HĐKD" in line or "(CFO)" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    cfo_val = smart_parse_phase7_cell(parts[2], parts[3] if len(parts) >= 5 else parts[2], curr_ticker)

        mm = re.search(r"## 3\.\s*GIẢI TRÌNH BAN ĐIỀU HÀNH[^\n]*\n([\s\S]*?)(?:\n---|\n## 4|$)", content)
        mda_text = mm.group(1).strip() if mm else ""

    else:
        row["pipeline_phase"] = "Phase 4/6 (Deterministic)"
        ta_val = parse_phase4_metric("Mã 270", content, curr_ticker)
        eq_val = parse_phase4_metric("Mã 400", content, curr_ticker)
        rev_val = parse_phase4_metric("Mã 10", content, curr_ticker)
        ebt_val = parse_phase4_metric("Mã 50", content, curr_ticker)
        npat_val = parse_phase4_metric("Mã 60", content, curr_ticker)
        npat_parent_val = parse_phase4_metric("Mã 62", content, curr_ticker)
        
        # CFO trong Phase 4 nằm ở dòng Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT)
        m_cfo = re.search(r"Lưu chuyển tiền thuần từ HĐKD[^\n]*\(([-\d\.,]+)\s*tỷ", content)
        if m_cfo:
            cfo_val = clean_numeric(m_cfo.group(1))
        else:
            cfo_val = None

        mm = re.search(r"## 1\.\s*`mda_text`:[^\n]*\n([\s\S]*?)(?:\n---|\n## 2|$)", content)
        mda_text = mm.group(1).strip() if mm else ""

    # 4. Gán giá trị (Đã chuẩn hóa về Tỷ VND)
    # Lọc bỏ các tệp tài liệu hỏng hoặc tài liệu công văn không chứa BCTC (PDR Q2/2020, VND Q4/2021)
    is_corrupt_stub = False
    if curr_ticker == "PDR" and row["quarter"] == "Q2" and row["year"] == 2020:
        is_corrupt_stub = True
    elif curr_ticker == "VND" and row["quarter"] == "Q4" and row["year"] == 2021:
        is_corrupt_stub = True
    elif curr_ticker == "VNM" and row["year"] == 2023 and row["quarter"] in ["Q1", "Q4"]:
        is_corrupt_stub = True

    if is_corrupt_stub:
        ta_val, eq_val, rev_val, ebt_val, npat_val, npat_parent_val, cfo_val = None, None, None, None, None, None, None

    # Khắc phục lỗi nghịch đảo scale:
    # 1. Nếu Assets bị chia nhầm 1e6 trong khi Equity đúng: Assets < Equity và Assets < 5,000 tỷ nhưng Equity > 10,000 tỷ
    if ta_val is not None and eq_val is not None:
        if ta_val < eq_val and ta_val < 5000.0 and eq_val > 10000.0:
            ta_val = round(ta_val * 1e6, 2)
        # 2. Nếu Equity bị nhân nhầm hoặc quên chia 1e6/1e3 khiến Equity > Assets hoặc nợ âm vô lý
        elif eq_val > ta_val:
            if eq_val > 500_000 and ta_val < 500_000:
                eq_val = round(eq_val / 1e6, 2)
            elif (eq_val / ta_val) > 10.0 and ta_val > 0:
                eq_val = round(eq_val / 1000.0, 2)
            # Nếu sau khi sửa mà vẫn Equity > Assets bất thường (VNM Q2/2020 stub, VND Q4/2020), loại bỏ số liệu dị biệt
            if eq_val > ta_val:
                eq_val = None

    row["total_assets_ty_vnd"] = ta_val
    row["equity_ty_vnd"] = eq_val
    row["revenue_ty_vnd"] = rev_val
    row["ebt_ty_vnd"] = ebt_val
    row["npat_ty_vnd"] = npat_val
    row["npat_parent_ty_vnd"] = npat_parent_val
    row["cfo_ty_vnd"] = cfo_val

    # Nợ phải trả tính toán: Liabilities = Assets - Equity
    if row["total_assets_ty_vnd"] is not None and row["equity_ty_vnd"] is not None:
        row["liabilities_ty_vnd"] = round(row["total_assets_ty_vnd"] - row["equity_ty_vnd"], 2)
    else:
        row["liabilities_ty_vnd"] = None

    # 5. Tính toán Derived Financial Ratios (Tabular Features)
    ta = row["total_assets_ty_vnd"]
    eq = row["equity_ty_vnd"]
    rev = row["revenue_ty_vnd"]
    npat = row["npat_ty_vnd"]
    cfo = row["cfo_ty_vnd"]

    # Đòn bẩy tài chính (Financial Leverage)
    row["financial_leverage"] = round(ta / eq, 4) if (ta and eq and eq > 0) else None
    
    # Nợ / Vốn CSH (Debt-to-Equity)
    row["debt_to_equity"] = round(row["liabilities_ty_vnd"] / eq, 4) if (row["liabilities_ty_vnd"] and eq and eq > 0) else None
    
    # Biên lợi nhuận ròng (%)
    row["net_profit_margin_pct"] = round((npat / rev) * 100, 2) if (npat and rev and rev > 0) else None
    
    # ROA Quý (%)
    row["roa_q_pct"] = round((npat / ta) * 100, 2) if (npat and ta and ta > 0) else None
    
    # ROE Quý (%)
    row["roe_q_pct"] = round((npat / eq) * 100, 2) if (npat and eq and eq > 0) else None
    
    # Chất lượng dòng tiền: CFO / NPAT
    row["cfo_to_npat_ratio"] = round(cfo / npat, 4) if (cfo and npat and npat != 0) else None
    
    # Quy mô Log tài sản: ln(Assets)
    row["log_total_assets"] = round(math.log(ta), 4) if (ta and ta > 0) else None

    # 6. Textual Features (cho Text Head của Transformer)
    # Làm sạch text MD&A (bỏ dấu gạch ngang đầu dòng, markdown bold)
    clean_mda = re.sub(r"[\*#_`-]", " ", mda_text)
    clean_mda = re.sub(r"\s+", " ", clean_mda).strip()
    row["mda_text"] = clean_mda
    row["mda_char_len"] = len(clean_mda)
    row["has_mda"] = 1 if len(clean_mda) > 30 else 0
    row["full_summary_content"] = content

    return row

def build_dataset():
    print("=" * 80)
    print("🚀 BẮT ĐẦU PIPELINE ETL: XUẤT XƯỞNG BCTC MULTI-MODAL DATASET")
    print(f"[*] Thư mục nguồn dữ liệu: {DATA_ROOT}")
    print("=" * 80)

    summary_files = glob.glob(f"{DATA_ROOT}/**/summary/*_summary.md", recursive=True)
    summary_files += [f for f in glob.glob(f"{DATA_ROOT}/*/*_summary.md") if f not in summary_files]
    summary_files = sorted(list(set(summary_files)))

    print(f"[*] Tìm thấy tổng cộng {len(summary_files)} file summary.md cần ETL.")

    records = []
    skipped = 0

    for idx, f in enumerate(summary_files, 1):
        parsed = parse_summary_file(f)
        if parsed and parsed.get("filing_id"):
            records.append(parsed)
        else:
            skipped += 1
            print(f"  [!] Bỏ qua file lỗi cấu trúc: {os.path.basename(f)}")

    df = pd.DataFrame(records)
    print(f"\n[*] Đã parse thành công {len(df)} bản ghi (Bỏ qua: {skipped}).")

    # Loại bỏ bản ghi trùng lặp: Nếu trùng filing_id, ưu tiên bản ghi có pipeline Phase 7
    df["phase_priority"] = df["pipeline_phase"].apply(lambda x: 1 if "Phase 7" in str(x) else 0)
    df = df.sort_values(by=["filing_id", "phase_priority"], ascending=[True, False])
    df = df.drop_duplicates(subset=["filing_id"], keep="first")
    df = df.drop(columns=["phase_priority"])
    df = df.sort_values(by=["ticker", "year", "quarter"]).reset_index(drop=True)

    manifest, sessions = load_publication_inputs(Path(DATA_ROOT).parent)
    df = enrich_dataset(df, manifest, sessions)
    archive_versions(Path(DATA_ROOT) / 'bctc_multimodal_versions.parquet', df)

    print(f"[*] Sau khi khử trùng lặp (Deduplication): Còn lại {len(df)} kỳ BCTC độc nhất.")
    print(f"[*] Số mã cổ phiếu độc nhất: {df['ticker'].nunique()} mã.")

    # Xuất file Parquet & CSV
    os.makedirs(OUT_DIR_PROCESS, exist_ok=True)
    os.makedirs(OUT_DIR_DONE, exist_ok=True)

    parquet_path_process = os.path.join(OUT_DIR_PROCESS, "bctc_multimodal_dataset.parquet")
    csv_path_process = os.path.join(OUT_DIR_PROCESS, "bctc_multimodal_dataset.csv")
    parquet_path_done = os.path.join(OUT_DIR_DONE, "bctc_multimodal_dataset.parquet")
    csv_path_done = os.path.join(OUT_DIR_DONE, "bctc_multimodal_dataset.csv")

    df.to_parquet(parquet_path_process, engine="pyarrow", compression="snappy", index=False)
    df.to_csv(csv_path_process, index=False, encoding="utf-8-sig")

    df.to_parquet(parquet_path_done, engine="pyarrow", compression="snappy", index=False)
    df.to_csv(csv_path_done, index=False, encoding="utf-8-sig")

    parquet_size_mb = os.path.getsize(parquet_path_done) / (1024 * 1024)
    csv_size_mb = os.path.getsize(csv_path_done) / (1024 * 1024)

    print("\n" + "=" * 80)
    print("🎉 HOÀN TẤT XUẤT XƯỞNG BCTC MULTI-MODAL DATASET")
    print(f"1. Tệp Parquet (Chuẩn nén PyTorch): {parquet_path_done} ({parquet_size_mb:.2f} MB)")
    print(f"2. Tệp CSV (Bảng dữ liệu bảng): {csv_path_done} ({csv_size_mb:.2f} MB)")
    print(f"3. Bản sao lưu tại Process: {parquet_path_process}")
    print("=" * 80)

    # Thống kê phân phối
    print("\n--- THỐNG KÊ DATASET ---")
    print(f"- Tổng số mẫu (Rows): {len(df)}")
    print(f"- Phân hệ Corporate: {len(df[df['sector'] == 'CORPORATE'])} kỳ")
    print(f"- Phân hệ Banking: {len(df[df['sector'] == 'BANKING'])} kỳ")
    print(f"- Tỷ lệ có giải trình MD&A: {df['has_mda'].mean() * 100:.1f}%")
    print(f"- Tỷ lệ điền đầy đủ Tài sản (Assets non-null): {df['total_assets_ty_vnd'].notnull().mean() * 100:.1f}%")
    print(f"- Tỷ lệ điền đầy đủ Vốn CSH (Equity non-null): {df['equity_ty_vnd'].notnull().mean() * 100:.1f}%")
    print(f"- Tỷ lệ điền đầy đủ Doanh thu (Revenue non-null): {df['revenue_ty_vnd'].notnull().mean() * 100:.1f}%")
    print(f"- Tỷ lệ điền đầy đủ NPAT (NPAT non-null): {df['npat_ty_vnd'].notnull().mean() * 100:.1f}%")
    print("=" * 80)

if __name__ == "__main__":
    build_dataset()
