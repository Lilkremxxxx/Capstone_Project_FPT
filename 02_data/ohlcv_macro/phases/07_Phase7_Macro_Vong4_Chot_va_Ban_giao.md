# Phase 7: Macro vòng 4, chốt sơ đồ ngành, tách hiệu ứng lịch, gói bàn giao macro-1.0.0

**Thời gian (mốc file):** 08/10/2026 02:50-02:54 (`round4.py`, `handover.py`, `test_macro.py`, `round4_calendar_check.json`, `handover_macro/MANIFEST.json`).
**Thư mục:** `macro/pipeline_macro/round4.py`, `macro/pipeline_macro/handover.py`, `macro/handover_macro/`

## 1. Mục tiêu
Chốt phần macro: xác nhận sơ đồ ngành, kiểm tra xem mức tăng AUC đẹp ở (c) có phải hiệu ứng lịch không, tạo ngữ cảnh mô tả cho nhánh giải trình, đóng gói bàn giao.

## 2. Thực nghiệm
- **Sơ đồ ngành:** người dùng xác nhận "giữ nguyên" (8 nhóm; FPT, BVH, CII ở "Khác"); `verified = 1` cho cả 48 mã.
- **Tách hiệu ứng lịch:** (c0) = 21 OHLCV + 12 macro sạch; (c1) = 21 + 16 macro (trùng (c) vòng 3); (c2) = c0 + tuổi/mặt nạ. Placebo hoán vị **ngày** (không theo khối) riêng trong train và trong test của fold, 50 lần, seed gốc + năm test.
- **`macro_context_text.parquet`:** 1.684 câu mô tả bối cảnh mỗi phiên từ 12 đặc trưng ready ở đơn vị gốc (%), kèm tuổi dữ liệu Mỹ khi > 1 ngày; không nhắc fx và xăng; không có từ nhân quả hay dự báo (kiểm bằng regex).
- **Gói bàn giao `macro-1.0.0`** (17 file): `DATA_DICTIONARY`, `PIT_CONVENTION`, `USAGE_RULES`, `KNOWN_LIMITS`, `REPRODUCE`, `README_macro`, `SECURITY_SCAN`, `MANIFEST.json` (ghi ngày sửa file nguồn, không ghi giờ chạy để SHA-256 tái lập), `macro_X.npy`, `macro_impact_X.npy`, `macro_names.json`, `macro_use_in_model.json`, `feature_status.json`, `macro_context_text.parquet`, `macro_evidence_cards.jsonl`, `macro_sector_report.md`, `sector_map.csv`.

## 3. Số liệu thu được
Xem bảng bốn fold ở mục 7 của báo cáo tổng hợp. Điểm chính: mức tăng +0,0751 (c1, 2023) còn +0,0052 khi bỏ tỷ giá và xăng (c0, phân vị 44 của placebo); 2024 (+0,0550) và 2026 (+0,0456) vượt p95 placebo nhưng khoảng tin cậy chứa 0.

## 4. Quyết định
- Không chạy lại `pipeline_macro.run` ở vòng 4 vì không có thay đổi đầu vào hay mã ảnh hưởng đầu ra của nó; tái lập đã kiểm ở vòng 3.
- Kiểm tái lập riêng cho đầu ra mới (`round4` + `handover` chạy hai lần).
- Ghi nhận trong `KNOWN_LIMITS.md`: không có tín hiệu macro dự báo bền; kiểm tra mặt nạ không đạt ở fold 2023; mô hình HGB chỉ là phép đo.

## 5. Kết luận chốt
**Phần macro ĐÃ ĐÓNG.** 12/16 đặc trưng dùng được; 0 thẻ bằng chứng strong; chưa có thẻ nào đủ điều kiện dùng làm bằng chứng cho explanation head.
