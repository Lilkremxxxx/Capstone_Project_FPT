# Phase 11 — Feature Engineering BCTC & đóng gói dataset FinSTAR

> Nối tiếp Phase 08 (Point-in-Time audit), 09 (ngày công bố provider consensus), 10 (Vietcap IQ statements).
> Phase này biến dữ liệu BCTC đã làm sạch thành input cho model FinSTAR, chọn feature có bằng chứng,
> và đóng gói dataset train. **Bản chính thức: `finstar_train_ready_v5.parquet`** (phạm vi 2020–2026; xem §6.4, §6.2 và `GIAI_DOAN_2_DATA_FOR_2_HEADS_2026_10_15.md`).

## 1. Bài toán và quyết định thiết kế

Model FinSTAR có 2 loại đầu: **dự đoán** (hướng giá / excess return, đọc vector tabular) và **giải thích**
(Qwen sinh lời giải thích có trích nguồn `[SRC: ...]`, đọc prompt text). BCTC phục vụ cả hai, nhưng ưu tiên
là **giải thích/grounding** — kể cả khi feature số không qua được cổng chọn.

| # | Quyết định | Lý do |
|---|---|---|
| 1 | Số BCTC → vector tabular; text (MD&A) → chỉ prompt giải thích | Text embedding (mda_pc6/pc2) làm ablation xấu đi (macro-F1 0.361 vs 0.383) |
| 2 | Nguồn số chính: **Vietcap IQ API**; OCR chỉ để đối chứng | OCR khớp API (≤2%) chỉ 40–90% tùy chỉ tiêu (mục 3) |
| 3 | Bỏ hẳn bảng `financial_reports_quarterly` (vnstock) | Phát hiện trường bịa: CFO = NPAT×1.05 ở 100% dòng, P/E/P/B từ hash, `mda_text` là template |
| 4 | Train dùng ngày công bố VERIFIED + PROVIDER_CONSENSUS | Chỉ VERIFIED → coverage train 14%; thêm provider → 93% |
| 5 | Feature **ngân hàng (`b_*`) và phi ngân hàng (`c_*`) tách rời** | NIM/NPL/CASA không có tương đương ở doanh nghiệp thường |
| 6 | Danh sách ứng viên ngắn có cơ sở kinh tế + cổng FDR + walk-forward | Tránh data-mining trên ~25 kỳ × 48 mã |
| 7 | Thuyết minh/MD&A kế thừa `available_at` của filing; không khớp → bỏ | Kỷ luật point-in-time |

## 2. Pipeline (code: `scripts/finstar/`)

```
fetch_vietcap_statements.py ─► BCTC_Done/vietcap_statements_quarterly.parquet  (48 mã, CĐKT+KQKD+LCTT+thuyết minh, publicDate)
01_build_skeleton_and_labels ─► 01_labels_skeleton.parquet        (nhãn hướng 5 phiên ±1%, excess return vs median 48 mã, split)
02_multimodal_pit_join       ─► 02_multimodal_features.parquet    (giá/macro/news + BCTC theo PIT)
03_synthesize_xai_explanations ─► 03_groundtruth_explanations.parquet
04_package_and_audit         ─► finstar_train_ready_v1.parquet
05a/05b (OCR số + text MD&A) ─► 05a_*, 05b_bctc_text_filing.parquet (MD&A sạch cho prompt)
05d_bctc_api_features        ─► 05d_bctc_api_filing.parquet, 05d_bctc_api_facts.parquet, reports/bctc_ocr_vs_api_reconciliation.*
05c_join_bctc_features --include-provider ─► 05_bctc_features_obs.parquet (PIT join)
06_bctc_feature_selection    ─► bctc_feature_registry.csv, reports/bctc_feature_selection.md
07_package_v2                ─► finstar_train_ready_v2.parquet, finstar_v2_tabular_scaler.json
07_package_v3                ─► finstar_train_ready_v3.parquet, finstar_v3_tabular_scaler.json (giá trị = v2)
07_package_v4                ─► finstar_train_ready_v4.parquet, finstar_v4_tabular_scaler.json (XAI zero-leakage, prompt-grounded)
07_package_v5                ─► finstar_train_ready_v5.parquet, finstar_v5_tabular_scaler.json (sửa lỗi audit 2026-10-16, macro đã scale)
dataset_loader.py            — đọc v1-v5 thành tensor + token batch, remap nhãn {DOWN: 0, FLAT: 1, UP: 2}
```

Mọi output data nằm ở `BCTC_Done/finstar/`; báo cáo ở `reports/` của phase này.
Khi có thêm kỳ VERIFIED: chạy lại `05c → 06 → 07`.

## 3. Đối chứng OCR vs Vietcap API (`reports/bctc_ocr_vs_api_reconciliation.md`)

| Chỉ tiêu | Tỷ lệ khớp (≤2%) | Ghi chú |
|---|---:|---|
| Tổng tài sản | 90% | |
| Vốn chủ sở hữu | 83% | |
| Doanh thu (phi NH) | 64% | |
| CFO (so lũy kế YTD) | 62% | OCR báo CFO lũy kế, API theo quý |
| LNST | 56% | |
| LNST công ty mẹ | **40%** | OCR thường lấy nhầm LNST hợp nhất (median lệch 32.6%) |

→ Lệch >2% chỉ **gắn cờ** (dùng cho QA/giải thích), không đưa vào đầu dự đoán; giá trị API được ưu tiên.

## 4. Ứng viên feature (`05d_bctc_api_features.py`)

**Phi ngân hàng `c_*` (10):** `c_sue`, `c_npat_yoy`, `c_rev_yoy`, `c_d_gross_margin_yoy`, `c_d_roe_yoy`,
`c_accruals`, `c_asset_yoy`, `c_net_debt_to_equity`, `c_inv_minus_sales_growth`, `c_fscore`.

**Ngân hàng `b_*` (12):** `b_sue`, `b_npat_yoy`, `b_ppop_yoy`, `b_credit_growth_yoy`, `b_d_nim_yoy`,
`b_npl_ratio` (nhóm 3–5 / tổng dư nợ), `b_d_npl_yoy`, `b_credit_cost_ttm`, `b_llr_coverage`, `b_casa`,
`b_cost_to_income`, `b_d_roe_yoy`.

Point-in-time: `available_at_eff = max(ngày công bố filing, cuối ngày giờ VN của publicDate muộn nhất trên API)`.
Join vào 79.676 quan sát: **0 vi phạm** (future-leak, status-leak, truncation 2022/2023/2024 đều 0);
coverage BCTC 92.9% train, 100% val/test.

## 5. Chọn feature (`reports/bctc_feature_selection.md`)

Cổng: coverage ≥30% trong nhóm → Rank-IC 20 phiên trong nhóm, p Newey-West, **Benjamini-Hochberg FDR q=0.10**,
cùng dấu ≥3/4 năm 2021–2024 → IC trừ trung bình theo mã → tương quan |ρ|>0.8 → ablation HistGradientBoosting
walk-forward (2022/2023/2024) + train→val.

**Kết quả: 0/22 feature qua cổng FDR.** Tốt nhất: `b_cost_to_income` (t=2.31) và `c_accruals` (t=−2.26) —
không trụ được hiệu chỉnh đa kiểm định.

| Block ablation | WF macro-F1 | Val macro-F1 | Val Rank-IC |
|---|---:|---:|---:|
| A. Giá + macro (baseline) | 0.293 | **0.379** | 0.024 |
| B. A + BCTC thô v1 | 0.316 | 0.355 | −0.047 |
| E. A + toàn bộ 22 ứng viên | 0.316 | 0.360 | −0.041 |

Đây là lần thứ hai cho kết quả rỗng (lần 1: OCR + nhãn 5 phiên; lần 2: API + nhãn 20 phiên + FDR) →
không phải do dữ liệu bẩn. Nút thắt nhiều khả năng là cỡ mẫu (~25 kỳ quý × 48 mã).

## 6. Đóng gói v2 (`reports/phase7_package_v2_report.md`)

- **Vector tabular 8 chiều** (scale fit trên train): `close, daily_return, volume, news_max_deal_value,
  news_max_shares_volume, news_yoy_growth_pct, news_dividend_pct, news_7d_count`. Không có slot BCTC số.
- **Prompt:** mỗi kỳ BCTC thành 1 dòng `BCTC Qn/YYYY [SRC: BCTC_Qn_YYYY]: Số liệu: ... + MD&A`.
  Ví dụ ACB Q1/2020: *Tổng thu nhập hoạt động 4.378 tỷ (+25,4% YoY); LNST công ty mẹ 1.537 tỷ (+12,5% YoY);
  Tăng trưởng tín dụng YoY +15,8%; Tỷ lệ nợ xấu 0,7%; CASA 15,9%* + đoạn MD&A.
- 75.435/79.676 dòng có dòng BCTC; p99 prompt train = 758 token Qwen (≤1024).

## 6.1. Đóng gói v3 (`reports/phase7_package_v3_report.md`)
- Đóng gói khi bảng BCTC tạm có 1.230 kỳ (T05 thêm 4 kỳ KDH gõ tay; **T11 đã gỡ, bảng về 1.226 kỳ** — xem `GIAI_DOAN_2_DATA_FOR_2_HEADS_2026_10_15.md` §5). Giá trị v3 trùng 100% v2.
- Cơ chế Point-in-Time cô lập hoàn toàn 4 kỳ KDH UNVERIFIED (`available_at = NULL`), đảm bảo 0 dòng trong v3 tham chiếu.
- Bảo toàn 100% SHA-256 của v1 và v2.

## 6.2. Đóng gói v4 (`reports/phase7_package_v4_report.md`) & Chuẩn hóa nhãn PyTorch (Task T09)
- **Triệt tiêu 100% rò rỉ tương lai trong Ground Truth:**
  - Loại bỏ hoàn toàn dòng 61 `excess_return_5d` / `forward_return_5d` khỏi `03_synthesize_xai_explanations.py`.
  - Bổ sung bằng chứng động lượng phiên giao dịch (khối lượng, biên độ dao động phiên, giá mở cửa) từ tín hiệu OHLCV lịch sử.
- **Khớp số liệu BCTC giữa Prompt Prefix và Giải trình (Grounding Match Rate 100%):**
  - Trụ cột BCTC lấy đồng bộ từ Fact Sheet Vietcap API (`05d_bctc_api_facts.parquet`).
  - Loại bỏ hoàn toàn số 0 ảo (`Doanh thu đạt 0.0 tỷ`, `LNST đạt 0.0 tỷ`, `ROE: 0.00%`).
  - Mã bảo hiểm BVH (doanh thu = 0 theo chuẩn kế toán bảo hiểm TT 334) tự động loại bỏ mệnh đề doanh thu.
  - Ghi nhận chính xác giá trị âm cho các kỳ lỗ kinh doanh hợp lệ.
- **Kiểm soát Ngân sách Token (Qwen2.5-1.5B):**
  - Ngưỡng MD&A prompt: `MDA_MAX_TOKENS = 120` tokens.
  - p99 kết hợp `(prompt + giải thích)` trên tập train: **990 tokens** (chuẩn $\le 1024$ tokens).
  - p99 riêng prompt trên tập train: **371 tokens**.
- **Ánh xạ nhãn PyTorch phân lớp (`dataset_loader.py`):**
  - Skeleton gốc mã hóa: `DOWN = 0`, `FLAT = -1`, `UP = 1`. Giá trị âm `-1` gây lỗi tính mất mát trong `torch.nn.CrossEntropyLoss`.
  - Bộ tải `dataset_loader.py` chuẩn hóa nhãn sang chỉ số lớp liền kề $\{0, 1, 2\}$ tại một vị trí duy nhất:
    ```python
    LABEL_MAP = {
        0: 0,   # DOWN  -> Class 0 (tỷ trọng train: ~36.2%)
        -1: 1,  # FLAT  -> Class 1 (tỷ trọng train: ~26.5%)
        1: 2    # UP    -> Class 2 (tỷ trọng train: ~37.3%)
    }
    ```
  - Trả về tensor kiểu `torch.long` nhận giá trị $\in \{0, 1, 2\}$, bảo toàn 100% phân phối dữ liệu gốc.

## 6.3. Feature BCTC theo cửa sổ sự kiện (T10) — không dùng
- Thêm `bctc_event_flag` + `c_sue_event` (8 → 10 slot) làm val macro-F1 giảm 0,3300 → 0,3261 và rank-IC 0,0125 → 0,0120 → bỏ hướng này (v5 hiện tại là bản sửa lỗi, xem §6.4, không có 2 slot đó). Chi tiết: `GIAI_DOAN_2_DATA_FOR_2_HEADS_2026_10_15.md` §4.

## 6.4. Đóng gói v5 (`reports/phase7_package_v5_report.md`) — sửa lỗi audit 2026-10-16
Sinh bởi `scripts/finstar/07_package_v5.py` từ v4 (v1–v4 giữ nguyên sha256). Chỉ đổi đúng các dòng/cột dưới đây (assert trong script), nhãn/split/OHLCV/tabular giữ nguyên:
- **MD&A mâu thuẫn Vietcap** (69 kỳ → 4.553 dòng): 50 kỳ sai đơn vị (VIC, VHM, HAG, NVL; số "VND" thực ra là triệu đồng) và 22 kỳ có dòng Mã 01/10/11/20/60/61/270/400/CFO ghi `0 VND` trong khi Vietcap ≥ 1 tỷ (số 0 giả do OCR thiếu: PDR Q2/2020, VND Q4/2021, DCM, CII…); 3 kỳ trùng cả hai. Bỏ MD&A khỏi cả prompt lẫn giải thích, giữ fact sheet. Phát hiện bằng cách đối chiếu từng dòng có mã với Vietcap (regex cũ `0.0x tỷ VND` vừa gắn cờ nhầm số nhỏ khác 0, vừa bỏ sót số 0 giả).
- **BVH "Doanh thu thuần 0 tỷ"** (1.499 dòng prompt): doanh thu đúng bằng 0 coi như thiếu.
- **`bctc_*` theo kỳ trong prompt** (`available_at_eff`), 829 dòng đổi `bctc_filing_id`; thêm `bctc_age_days`.
- **Bỏ cột bẩn/chết:** `revenue`, `net_profit` (số OCR cũ), `total_esg_score`, `esg_available_at`, `esg_publication_status`.
- **`macro_tabular` đã scale** (fit train, clip ±5; spec ở khóa `macro` của `finstar_v5_tabular_scaler.json`).
- Bảng BCTC nhận thêm 9 cột từ `08_merge_api_into_dataset.py` (`api_total_assets_ty_vnd`, `api_equity_ty_vnd`, `ocr_api_unit_error_n/_fields`, 5 cột `ocr_api_fixed_*_ty_vnd`): đánh dấu 173 kỳ có cột OCR `*_ty_vnd` lệch ≥~1.000 lần so với Vietcap và cho số đã sửa (= Vietcap ở ô bị lỗi, = OCR ở ô còn lại). Cột OCR gốc không bị ghi đè vì nằm trong `payload_sha256`; hãy dùng `ocr_api_fixed_*`.
- Giới hạn còn lại: 1.143 dòng dùng BCTC cũ > 200 ngày (105 kỳ chưa có ngày công bố); 4.228 dòng đầu 2020 chưa có BCTC.

## 7. Hạn chế

- 1.061 ngày PROVIDER_CONSENSUS chưa kiểm PDF độc lập (backtest 60 kỳ verified: 0 kỳ sớm hơn ngày thật).
- Giá trị API là bản mới nhất của nhà cung cấp, có thể đã điều chỉnh hồi tố.
- Test set chưa được đọc trong bất kỳ bước chọn nào.

## 8. Dữ liệu cuối cùng

**`BCTC_Done/`**

| File | Vai trò |
|---|---|
| `bctc_multimodal_dataset.parquet` (+ `.csv` để xem nhanh) | **Bảng BCTC chính**: 1.226 kỳ × 88 cột — số OCR (một số lẫn đơn vị, xem `ocr_api_unit_error_*`), MD&A, metadata công bố, số Vietcap API (`api_*`), 22 feature (`c_*`/`b_*`), cờ lệch OCR/API, `available_at_eff` |
| `bctc_multimodal_versions.parquet` | Phiên bản bất biến (1.121 kỳ VERIFIED + PROVIDER_CONSENSUS) cho PIT join |
| `vietcap_statements_quarterly.parquet` | Số liệu thô Vietcap IQ (CĐKT/KQKD/LCTT/thuyết minh) |
| `publication_manifest.jsonl`, `publication_lineage.jsonl`, `provider_publication_dates.jsonl` | Bằng chứng ngày công bố (đầu vào enrich/PIT) |
| `publication_pdf_versions/` | PDF bất biến (theo SHA-256) của 60 kỳ VERIFIED |
| `Stock_universe/<MÃ>/` | PDF gốc (`_raw`), `full_text`, `summary`, `evaluation` cuối của 48 mã |
| `finstar/finstar_train_ready_v5.parquet` | **Dataset train chính thức** (v4 + sửa lỗi audit 2026-10-16, macro đã scale, 2020–2026) |
| `finstar/finstar_v5_tabular_scaler.json` | Scaler v5: tabular 8 feature + khóa `macro` 12 chiều (fit trên train) |
| `finstar/finstar_train_ready_v4.parquet`, `finstar_v4_tabular_scaler.json` | Dataset train v4 (zero-leakage, prompt-grounded; giữ để so sánh) |
| `finstar/finstar_train_ready_v3.parquet` | Dataset train v3 (giá trị = v2, chỉ khác kiểu chuỗi Arrow) |
| `finstar/finstar_train_ready_v2.parquet` | Dataset train v2 (v1 giữ để so sánh) |
| `finstar/bctc_feature_registry.csv` | Kết quả chọn feature (0/22 được chọn, lý do từng feature) |
| `finstar/01…05*.parquet` | Trung gian của pipeline 01–07 |

**PostgreSQL `fin_cap` (`scripts/finstar/10_sync_train_ready_v5.py`, từ 2026-10-16)**

| Bảng | Nội dung |
|---|---|
| `finstar.train_ready_v5` | 79.676 dòng × 25 cột = `finstar_train_ready_v5.parquet`, khóa `sample_id`; vector giữ dạng mảng (`real[]`/`double precision[]`, `ohlcv_window` 60×5); `label_direction` là nhãn thô (−1 FLAT, 0 DOWN, 1 UP). Index theo `split` và `(ticker, date)` |
| `finstar.train_ready_meta` | `version`, `parquet_sha256`, `n_rows`, `scaler` (JSON scaler v5 gồm khóa `macro`), `loaded_at` |

Script nạp mọi thứ trong **một transaction** và đọc lại từng dòng so với parquet trước khi commit (`--dry-run` rollback, `--drop-old` backup rồi xóa bảng BCTC cũ). Ba bảng BCTC cũ `public.financial_reports_quarterly`, `financial_report_features`, `financial_report_versions` đã **xóa** (không object nào phụ thuộc); bản sao lưu: `backups/db_drop_20261016_*.parquet`. Dữ liệu BCTC có cấu trúc (88 cột) nay chỉ còn ở `BCTC_Done/bctc_multimodal_dataset.parquet`.

`09_sync_database.py` và `sync_parquet_to_database.py` **không được chạy lại**: chúng tạo lại/ghi đè các bảng đã xóa.

Thứ tự chạy lại khi dữ liệu thay đổi: `fetch_vietcap_statements → 05d → 05c → 06 → 07 (v4) → 07_package_v5 → 08 → 10_sync_train_ready_v5`.

| Loại | Đường dẫn |
|---|---|
| Code | `scripts/finstar/`, `scripts/fetch_vietcap_statements.py` |
| Báo cáo | `11_Feature_Engineering_FinSTAR/reports/` |
| Tài liệu phase ground truth cũ (1–4) | `11_Feature_Engineering_FinSTAR/phases_ground_truth/` |
