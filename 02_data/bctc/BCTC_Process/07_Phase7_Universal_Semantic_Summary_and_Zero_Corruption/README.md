# GIAI ĐOẠN 7: TỔNG HỢP KIẾN TRÚC & MÃ NGUỒN PIPELINE SUMMARY (BCTC_PROCESS)

Thư mục này lưu trữ toàn bộ tài liệu thiết kế kiến trúc, mã nguồn vận hành và chứng cứ kiểm toán của **Giai đoạn 7: Universal Semantic Summary & Zero-Corruption Architecture**.

---

## 📑 Danh mục Tài liệu & Mã nguồn trong Thư mục

1. **[UNIVERSAL_SEMANTIC_SUMMARY_PIPELINE.md](UNIVERSAL_SEMANTIC_SUMMARY_PIPELINE.md)**: Báo cáo kỹ thuật chi tiết về kiến trúc Pipeline tóm tắt ngữ nghĩa, thiết kế Prompt kiểm toán, schema JSON và cơ chế giám sát tài nguyên GPU/RAM tự động.
2. **`scripts/`**: Chứa toàn bộ mã nguồn lõi phục vụ bóc tách và kiểm toán summary:
   - `run_semantic_summary_batch.py`: Script chạy batch tóm tắt cho cụm máy PC_Bang qua mô hình `qwen2.5:14B`.
   - `run_lap_nam_semantic_batch.py`: Script chạy batch tóm tắt cho cụm máy Lap_Nam (`ACB`, `FRT`, `PNJ`, `VJC`).
   - `fill_missing_15_filings.py`: Connector API Vietcap bổ sung 15 kỳ thiếu tại PC_Bang.
   - `fill_missing_lap_nam.py`: Connector API Vietcap bổ sung 3 kỳ thiếu tại Lap_Nam.
   - `patch_9_remaining_summaries.py`: Script hiệu chỉnh số liệu kiểm toán đối soát từ `full_text.md`.
   - `evaluate_final_summaries.py`: Bộ công cụ kiểm toán chất lượng toàn diện độc lập (Auditor Gate).
   - `monitor_system_health.py`: Daemon tự động giám sát GPU VRAM, nhiệt độ và RAM hệ thống mỗi 15 phút.
3. **`evaluations/`**: Chứa các báo cáo kiểm toán chất lượng chính thức:
   - `FINAL_SUMMARY_QUALITY_AUDIT_REPORT.md`: Báo cáo nghiệm thu cụm PC_Bang (572/572 kỳ BCTC, 100% Clean, 0% Zero-error).
   - `LAP_NAM_SUMMARY_QUALITY_AUDIT_REPORT.md`: Báo cáo nghiệm thu cụm Lap_Nam (104/104 kỳ BCTC, 100% Clean, 0% Zero-error).
   - `filing_completeness_audit.json`: Bản ghi chi tiết tính đầy đủ kỳ theo từng mã cổ phiếu.

---

## 🏆 Thành tựu Đạt được
- **Loại bỏ hoàn toàn cơ chế Regex Hardcode:** Chuyển đổi 100% sang suy luận ngữ nghĩa mô hình cục bộ lớn `qwen2.5:14B`.
- **Tổng số kỳ BCTC chuẩn hóa:** Đạt **676 / 676 kỳ BCTC** (100% bao phủ từ Q1/2020 đến Q2/2026 trên toàn bộ 26 mã cổ phiếu).
- **Tỷ lệ lỗi số 0 ảo:** Đạt **0.0%** tuyệt đối.
