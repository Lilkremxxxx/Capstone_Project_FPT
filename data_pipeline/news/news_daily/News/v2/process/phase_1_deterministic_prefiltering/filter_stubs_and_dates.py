#!/usr/bin/env python3
"""
v2/phase_1_deterministic_prefiltering/filter_stubs_and_dates.py
--------------------------------------------------------------------------------
PHASE 1 (V2): LỌC TIỀN XỬ LÝ TẤT ĐỊNH BẰNG CODE THUẦN (ZERO REGEX)
1. Lọc mốc thời gian ngoài phạm vi 2020-2026 hoặc không xác định.
2. Lọc bài cụt kỹ thuật (thân bài rỗng hoặc chỉ lặp lại 100% tiêu đề).
3. Xuất file dữ liệu sạch mới: v2/data/news_filtered_v2.parquet (Sẵn sàng cho LLM).
4. Xuất file kiểm toán đối soát: v2/data/audit_purged_prefilter.csv.
--------------------------------------------------------------------------------
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
V2_DATA_DIR = PROJECT_ROOT / "v2" / "data"

MASTER_BASE_PATH = V2_DATA_DIR / "news_base_v2.parquet"
FILTERED_OUTPUT_PATH = V2_DATA_DIR / "news_filtered_v2.parquet"
AUDIT_CSV_PATH = V2_DATA_DIR / "audit_purged_prefilter.csv"

def is_pure_stub(title: str, content: str) -> tuple[bool, str]:
    """Kiểm tra bài cụt bằng code thuần so sánh chuỗi, không dùng Regex."""
    c = str(content or "").strip()
    t = str(title or "").strip()
    
    if not c:
        return True, "Thân bài rỗng hoàn toàn (0 ký tự)"
    if c == t:
        return True, "Thân bài trùng khớp 100% với tiêu đề (Vỏ đính kèm PDF / Scan)"
    residual = c.replace(t, "").strip()
    if len(residual) == 0:
        return True, "Thân bài chỉ gồm các lần lặp lại nguyên bản của tiêu đề"
    # Ngưỡng sàn đã được Human Evaluation kiểm chứng: bài < 600 ký tự chủ yếu là vỏ PDF đính kèm (95.4%) hoặc trích xuất cụt
    if len(c) < 600:
        return True, f"Thân bài ngắn cụt / vỏ PDF đính kèm (< 600 ký tự, thực tế: {len(c)} ký tự) không đủ ngữ nghĩa"
        
    return False, "valid"


def main():
    print(f"📖 [PHASE 1 - V2] Đang đọc dữ liệu từ: {MASTER_BASE_PATH} ...")
    if not MASTER_BASE_PATH.exists():
        print(f"❌ Không tìm thấy file: {MASTER_BASE_PATH}")
        sys.exit(1)
        
    df = pd.read_parquet(MASTER_BASE_PATH)
    total_records = len(df)
    print(f"   Tổng số bản ghi ban đầu: {total_records:,}")

    # 1. Kiểm toán thời gian (dùng format='mixed' để parse chính xác cả định dạng ISO có ký tự 'T')
    dt = pd.to_datetime(df["publish_time"], format="mixed", errors="coerce")
    mask_time_null = dt.isna()
    mask_time_pre2020 = dt.dt.year < 2020
    mask_time_post2026 = dt.dt.year > 2026
    mask_temporal = mask_time_null | mask_time_pre2020 | mask_time_post2026

    # 2. Kiểm toán bài cụt code thuần
    stub_checks = [is_pure_stub(r["title"], r["content"]) for _, r in df.iterrows()]
    mask_stub = [sc[0] for sc in stub_checks]
    stub_details = [sc[1] for sc in stub_checks]

    mask_purged = mask_temporal | pd.Series(mask_stub, index=df.index)
    
    # 3. Tổng hợp lý do bị thanh lọc
    purge_reasons = []
    audit_rows = []
    
    for idx, r in df.iterrows():
        is_p = mask_purged[idx]
        if not is_p:
            purge_reasons.append(None)
            continue
            
        reasons = []
        parsed_d = dt[idx]
        if mask_time_null[idx]:
            reasons.append("Thời gian xuất bản không xác định / Lỗi định dạng")
        elif mask_time_pre2020[idx]:
            reasons.append(f"Mốc thời gian trước năm 2020 (Năm {parsed_d.year})")
        elif mask_time_post2026[idx]:
            reasons.append(f"Mốc thời gian ngoài năm 2026 (Năm {parsed_d.year})")
            
        if mask_stub[idx]:
            reasons.append(stub_details[idx])
            
        combined_reason = " | ".join(reasons)
        purge_reasons.append(combined_reason)
        
        audit_rows.append({
            "article_id": r["article_id"],
            "ticker": r["ticker"],
            "publish_time": r["publish_time"],
            "source": r["source"],
            "title": r["title"],
            "content_len": len(str(r["content"] or "").strip()),
            "content_snippet": str(r["content"] or "").replace("\n", " ").strip()[:150],
            "purge_reason": combined_reason,
            "url": r["url"]
        })

    # Cập nhật nhãn thanh lọc vào Master DataFrame
    df["status"] = np.where(mask_purged, "purged_prefilter", df["status"])
    df["is_useful"] = np.where(mask_purged, False, df["is_useful"])
    df["relevance_scope"] = np.where(mask_purged, "irrelevant", df["relevance_scope"])
    df["catalyst_type"] = np.where(mask_purged, "administrative", df["catalyst_type"])
    df["rejection_reason"] = purge_reasons

    # Lưu cập nhật lại Master Template
    df.to_parquet(MASTER_BASE_PATH, engine="pyarrow", compression="snappy", index=False)
    print(f"✅ Đã cập nhật trạng thái purged vào Master: {MASTER_BASE_PATH}")

    # Tạo tập dữ liệu mới chỉ chứa các bài sạch (Clean Candidate Dataset)
    df_clean = df[~mask_purged].copy().reset_index(drop=True)
    df_clean.to_parquet(FILTERED_OUTPUT_PATH, engine="pyarrow", compression="snappy", index=False)
    filtered_size_mb = FILTERED_OUTPUT_PATH.stat().st_size / (1024 * 1024)
    print(f"✅ Đã lưu tập dữ liệu sạch mới: {FILTERED_OUTPUT_PATH} ({filtered_size_mb:.2f} MB)")

    # Lưu audit CSV
    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(AUDIT_CSV_PATH, index=False, encoding="utf-8-sig")
    print(f"📄 Đã lưu bảng đối soát kiểm toán: {AUDIT_CSV_PATH} ({len(audit_df):,} bản ghi)")

    # Báo cáo thống kê
    print("\n" + "="*70)
    print("📊 BÁO CÁO THỐNG KÊ KẾT QUẢ PHASE 1 (DETERMINISTIC PRE-FILTERING):")
    print("="*70)
    print(f"1. Tổng số bản ghi ban đầu:            {total_records:,} (100.0%)")
    print(f"2. Loại do thời gian ngoài 2020-2026:   {mask_temporal.sum():,} ({mask_temporal.sum()/total_records*100:.2f}%)")
    print(f"   - Lỗi thời gian / Null:             {mask_time_null.sum():,}")
    print(f"   - Trước năm 2020:                  {mask_time_pre2020.sum():,}")
    print(f"   - Sau năm 2026:                    {mask_time_post2026.sum():,}")
    print(f"3. Loại do bài cụt (Code thuần):        {pd.Series(mask_stub).sum():,} ({pd.Series(mask_stub).sum()/total_records*100:.2f}%)")
    print(f"4. Giao thoa giữa 2 điều kiện:         {(mask_temporal & pd.Series(mask_stub, index=df.index)).sum():,}")
    print(f"5. TỔNG SỐ BÀI ĐÃ THANH LỌC AN TOÀN:   {mask_purged.sum():,} ({mask_purged.sum()/total_records*100:.2f}%)")
    print(f"6. TỔNG SỐ BÀI SẠCH GIỮ LẠI CHO LLM:   {len(df_clean):,} ({len(df_clean)/total_records*100:.2f}%)")
    print("="*70)

if __name__ == "__main__":
    main()
