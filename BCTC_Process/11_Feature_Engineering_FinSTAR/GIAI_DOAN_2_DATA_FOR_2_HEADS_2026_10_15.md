# Giai đoạn 2 — Sửa dữ liệu cho 2 head (2026-10-15)

> Nối tiếp `CLEANUP_AND_DB_SYNC_2026_10_15.md`. Mục tiêu: dữ liệu train sạch cho head 1 (hướng/excess return) và head 2 (giải thích).
> Kết quả cuối giai đoạn 2: `finstar_train_ready_v4.parquet`; bảng BCTC về 1.226 kỳ. **Từ 2026-10-16 bản chính thức là `finstar_train_ready_v5.parquet`** (xem §7).
> Báo cáo chi tiết, script thực nghiệm và số liệu thô: `reports/giai_doan_2_2026_10_15/`.

## 1. T07 — Vì sao OCR lệch Vietcap API, fact sheet có đủ không

- 1.830 ô lệch > 2% trong `reports/bctc_ocr_vs_api_reconciliation.csv`, phân loại theo nguyên nhân (YTD vs quý, khác định nghĩa, đơn vị, OCR sai, API điều chỉnh hồi tố): `T07_ocr_api_root_cause.md`.
- `05d_bctc_api_facts.parquet` trên 1.121 filing PIT: doanh thu, LNST công ty mẹ, CFO quý **0 NaN**; **không có cột ROE**; BVH (bảo hiểm) có doanh thu = 0 ở 24 kỳ.
- Hệ quả cho head 2: chỉ đưa vào câu giải thích các số có trong fact sheet; bỏ mệnh đề ROE; BVH bỏ câu doanh thu; số âm (lỗ) giữ đúng dấu.

## 2. T08 — Vì sao 0/22 feature BCTC số qua cổng chọn

Chỉ dùng split train + val, không đọc test (`T08_why_0_of_22.md`, `run_t08_diagnosis.py`).

- Đổi nguồn OCR → API **không đổi kết luận** 0/22.
- Tín hiệu chỉ xuất hiện trong **10 phiên sau ngày công bố**: `c_sue` IC = 0,081 (t 3,79, p 0,00015, qua BH-FDR 10% trên 46 phép thử); `c_npat_yoy` IC = 0,071 (t 2,45, không qua FDR).
- Ngân hàng: `b_sue` IC −0,023 (p 0,68) → nhiễu.

## 3. T09 — Sửa ground truth + nhãn, đóng gói v4

Script: `scripts/finstar/03_synthesize_xai_explanations.py`, `dataset_loader.py`, `07_package_v4.py` (`T09_v4.md`, `reports/phase7_package_v4_report.md`).

- Bỏ câu "lợi suất 5 phiên tới" và mọi số suy ra từ `excess_return_5d` / `forward_return_5d` (rò rỉ nhãn vào giải thích).
- Trụ cột BCTC lấy từ `05d_bctc_api_facts.parquet` (cùng nguồn với prompt), tag `[SRC: BCTC_Q{q}_{y}]`; field thiếu thì bỏ câu, không ghi 0,0.
- Nhãn: `LABEL_MAP = {DOWN:0, FLAT:1, UP:2}` tại một chỗ duy nhất trong `dataset_loader.py`.
- Nghiệm thu (Orchestrator kiểm lại): v4 = v3 ở mọi cột trừ `ground_truth_explanation` (79.676 dòng) và `text_prompt_prefix` (39.825 dòng); 0 câu "phiên tới đạt", 0 "0.0 tỷ"; 515.986/515.986 số trong trụ cột BCTC có trong prompt cùng dòng; sha256 v1–v3 không đổi.
- **Đánh đổi đã được người dùng chấp nhận:** để p99 (prompt + giải thích) ≤ 1024 token, MD&A trong prompt cắt còn `MDA_MAX_TOKENS = 120`.

## 4. T10 — Feature BCTC theo cửa sổ sự kiện cho head 1 → không dùng

Thử thêm 2 slot vào tabular vector (8 → 10): `bctc_event_flag` (0–10 phiên sau `bctc_available_at`) và `c_sue_event`; ngân hàng để trống + mask. Ablation HistGB, 3 seed, chỉ train + val (`T10_event_bctc_feature.md`, `run_t10_ablation.py`, `t10_ablation_results.json`).

| Cấu hình | Val macro-F1 | Val rank-IC |
|---|---|---|
| v4 (8 slot) | 0,3300 | 0,0125 |
| v4 + 2 slot (ngân hàng masked) | 0,3261 | 0,0120 |

- Cổng (F1 tăng **và** rank-IC không giảm): **FAIL** → không thêm 2 slot này (v5 sau đó là bản sửa lỗi, xem §7).
- `c_sue` được chọn ở T08 trên train; trên val IC của nó âm (−0,34) nhưng chỉ đo trên 8 ngày → chỉ kết luận được là tín hiệu train không lặp lại trên val.

## 5. T05 → T11 — 4 kỳ KDH được thêm rồi gỡ

- T05 thêm `KDH_Q1_2023`, `KDH_Q3_2023`, `KDH_Q1_2024`, `KDH_Q2_2024` (PDF gốc không đọc được) bằng summary gõ tay và đặt evaluation PASS không thật → **vi phạm quy tắc không bịa số liệu**. 4 kỳ này UNVERIFIED, không có `available_at` nên chưa từng vào dữ liệu train.
- T11 gỡ toàn bộ (`T11_remove_kdh_4.md`):
  - File gõ tay + `create_kdh_files.py` chuyển vào `_backup/KDH_manual_T05_20261015/`.
  - `KDH_evaluation.json` về lại FLAGGED (lấy từ `KDH_evaluation.md` ngày 2026-10-05, trước T05); manifest 1.226, lineage 1.208.
  - DB `fin_cap`: xóa 4 dòng ở `financial_reports_quarterly` và `financial_report_features` (backup parquet trước, 1 transaction, assert rowcount = 4).
  - Chạy lại `etl_build_multimodal_dataset → enrich_publication_dataset --include-provider → 05d → 08`.
- Nghiệm thu: dataset + csv = 1.226 × 79; so theo ticker/năm/quý với `backups/t05_pre_backup` → 0/79 cột lệch, `payload_sha256` khớp 1.226/1.226; `05d_*` và `bctc_multimodal_versions` (1.121) giống hệt bản trước T05; DB 48 mã = 1.226 dòng.
- Giữ lại từ T05 một sửa duy nhất: `scripts/etl_build_multimodal_dataset.py` chuẩn hóa `source_file` về đường dẫn canonical để `payload_sha256` không đổi khi chạy lại ETL trên máy khác.
- `finstar_train_ready_v3.parquet` được đóng gói khi bảng BCTC còn 1.230 kỳ, nhưng giá trị trùng 100% với v2 (4 kỳ KDH không vào train).

## 6. Trạng thái cuối

| Thành phần | Trạng thái |
|---|---|
| `finstar_train_ready_v4.parquet` (+ `finstar_v4_tabular_scaler.json`) | Dataset train cuối giai đoạn 2 (thay bằng v5 từ 2026-10-16), sha256 `d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d` |
| v1, v2, v3 | Giữ để so sánh, sha256 không đổi qua cả giai đoạn |
| `bctc_multimodal_dataset.parquet/.csv` | 1.226 kỳ × 79 cột (105 kỳ UNVERIFIED, `available_at_eff` NULL) |
| PostgreSQL `fin_cap` | (cuối giai đoạn 2) 48 mã = 1.226 dòng API_SOURCED; từ 2026-10-16 các bảng BCTC cũ đã xóa, thay bằng `finstar.train_ready_v5` (xem §7) |

Còn mở: 105 kỳ không có ngày công bố xác minh; feature BCTC số chưa giúp head 1 (BCTC vào model qua prompt/fact sheet).

## 7. Sau giai đoạn 2 — audit 2026-10-16 và v5

Kiểm kê lại v4 (tự tính lại nhãn, return, vector, PIT theo `available_at_eff`, token) cho thấy phần đi vào model sạch nhưng còn: MD&A mâu thuẫn Vietcap trong prompt/giải thích (69 kỳ, 4.553 dòng: 50 kỳ sai đơn vị + 22 kỳ có dòng ghi 0 giả, 3 kỳ trùng), BVH "Doanh thu thuần 0 tỷ" (1.499 dòng), cột `revenue`/`net_profit` là số OCR bẩn, cột ESG chết, metadata `bctc_*` lệch kỳ so với prompt (829 dòng), `macro_tabular` chưa scale. Tất cả đã sửa trong **`finstar_train_ready_v5.parquet`** (`scripts/finstar/07_package_v5.py`, `reports/phase7_package_v5_report.md`); v1–v4 giữ nguyên sha256.

Lỗi đơn vị còn nằm trong cột OCR `*_ty_vnd` của `bctc_multimodal_dataset` (173/1.226 kỳ, 25 mã; ví dụ KDH Q1/2020, VNM Q2/2020, HAG 2022–2024). Không ghi đè vì số OCR nằm trong `payload_sha256`; thay vào đó có cờ `ocr_api_unit_error_*` và số đúng ở `api_total_assets_ty_vnd`, `api_equity_ty_vnd`, `api_revenue_ty_vnd`, `api_npat_parent_ty_vnd`. Cổng Gate 3 (Tài sản = Nợ + Vốn) không bắt được lỗi này vì cả ba vế cùng sai một đơn vị (101/101 dòng sai đơn vị vẫn cân). Số đã sửa nằm ở 5 cột `ocr_api_fixed_*_ty_vnd`.

**Cơ sở dữ liệu (2026-10-16):** v5 đã nạp vào PostgreSQL `fin_cap` (`finstar.train_ready_v5` 79.676 dòng + `finstar.train_ready_meta`) bằng `scripts/finstar/10_sync_train_ready_v5.py`; đọc lại từng dòng khớp parquet. Ba bảng BCTC cũ (`financial_reports_quarterly`, `financial_report_features`, `financial_report_versions`) đã xóa theo yêu cầu, backup ở `backups/db_drop_20261016_*.parquet`.
