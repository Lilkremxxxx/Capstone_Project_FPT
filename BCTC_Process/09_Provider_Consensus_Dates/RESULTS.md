# Ngày công bố BCTC từ nhiều nguồn (PROVIDER_CONSENSUS) — kết quả

Ngày chạy: 2026-10-14. Phạm vi: 48 mã, 1.226 kỳ BCTC, 2020–2026.

## 1. Độ phủ trước và sau

| Chỉ số | Trước | Sau |
|---|---|---|
| Kỳ có ngày công bố đã xác minh (VERIFIED_*) | 60 | 60 (không đổi) |
| Kỳ có ngày PROVIDER_CONSENSUS | 0 | 1.061 |
| Kỳ đủ điều kiện PIT (`pit_eligible`) | 60 | 1.121 |
| Kỳ chưa có ngày (UNVERIFIED / CONFLICT / VERSION_MISMATCH) | 1.166 | 105 (18 + 79 + 8) |
| Quan sát Ground_truth có BCTC | 13.258 (16,64%) | 75.448 (94,69%) |
| — trong đó VERIFIED_OFFICIAL_PDF | | 1.351 |
| — trong đó VERIFIED_PDF_DISCLOSURE | | 2.435 |
| — trong đó PROVIDER_CONSENSUS | | 71.662 |

**Phần lớn độ phủ mới (95%) đến từ tầng PROVIDER_CONSENSUS, không phải từ bằng chứng PDF.** Xem mục rủi ro.

## 2. Quy tắc áp dụng

Hàm `point_in_time.consensus_publication`:
- Với mỗi nguồn (Vietcap `publicDate`, CafeF tiêu đề "TICKER: … BCTC …" có timestamp đăng), lấy ngày **muộn nhất** nằm trong cửa sổ (kết thúc kỳ, kết thúc kỳ + 150 ngày] và không sớm hơn ngày ký PDF.
- Nếu các nguồn lệch nhau > 14 ngày: `PROVIDER_CONFLICT`, để null.
- Nếu tất cả ngày nguồn đều trước ngày ký PDF: `PROVIDER_VERSION_MISMATCH`, để null.
- `updateDate` của Vietcap không bao giờ được dùng.
- `available_at` = phiên giao dịch kế tiếp sau ngày công bố (chỉ có ngày), chốt 14:45.

Mặc định các script và pipeline chỉ nhận VERIFIED. Tầng PROVIDER chỉ bật khi chạy với `--include-provider`.

## 3. Backtest trên 60 kỳ đã xác minh

Áp dụng đúng quy tắc trên 60 kỳ có ngày đã xác minh (bỏ qua ngày thật khi tính consensus):

- Có ngày consensus: 53 / 60
- `PROVIDER_CONFLICT`: 5
- `PROVIDER_VERSION_MISMATCH`: 2
- **Kỳ có ngày consensus sớm hơn ngày thật: 0** (tiêu chí bắt buộc của plan)
- Độ lệch trung vị: +1 ngày; lớn nhất: +64 ngày

Các kỳ lệch lớn (> 30 ngày):

| Kỳ | Ngày thật | Ngày consensus | Lệch (ngày) |
|---|---|---|---|
| BID_Q4_2024 | 2025-01-24 | 2025-03-29 | 64 |
| HPG_Q4_2025 | 2026-01-30 | 2026-03-30 | 59 |
| GAS_Q2_2022 | 2022-07-27 | 2022-09-09 | 44 |
| DCM_Q4_2024 | 2025-01-24 | 2025-03-03 | 38 |
| DCM_Q4_2025 | 2026-01-30 | 2026-03-02 | 31 |

Các lệch này đều là **trễ** (không gây leakage), nhưng làm `available_at` muộn hơn thực tế nên có thể mất tín hiệu sớm.

Chi tiết từng kỳ: `backtest_vs_verified.csv`. Tổng hợp: `consensus_summary.json`, `consensus_by_filing.csv`.

## 4. Kiểm tra leakage và tests

- `Ground_truth/scripts/02_multimodal_pit_join.py --include-provider`: 0 vi phạm `bctc_available_at > prediction_at` (assert trong code).
- `04_package_and_audit.py`: truncation test ở 2022/2023/2024 đều **0 leak** (BCTC và ESG).
- `BCTC_Crawler/tests`: **100 passed** (gồm 41 test PIT cũ và 22 test mới trong `tests/test_provider_publication_dates.py`).
- `Ground_truth/tests`: 308 passed, **11 failed**. Các test lỗi kiểm tra một chuỗi "Dữ liệu ESG năm trước đang được cập nhật" không tồn tại trong `03_*.py`, và các test báo cáo tìm mục như "8GB VRAM", "Truncation Leakage Test" trong `acceptance_audit_report.md` — file này do `04_*.py` ghi ra và đã ngắn trước khi chạy lại. **Đây là lỗi có sẵn, không do thay đổi PIT.** Chưa sửa.

## 5. Các nguồn đã thử và loại bỏ

- **vnstock**: gọi cùng API Vietcap, không phải nguồn độc lập.
- **CafeF trang tải BCTC**: cột "Thời gian" là nhãn kỳ (Qx/yyyy), không phải ngày công bố. Bị loại.
- **CafeF feed sự kiện** (`/du-lieu/Ajax/Events_RelatedNews_New.aspx`): dùng được, có timestamp đăng và tiêu đề. Chỉ dùng tiêu đề bắt đầu bằng "TICKER:" và có "BCTC"/"báo cáo tài chính". Ánh xạ kỳ từ tiêu đề có thể bỏ sót hoặc gán sai năm.
- **HOSE/HNX/SSC**: chưa tìm kiếm.

## 6. Rủi ro còn lại

1. **Tầng PROVIDER chưa được xác minh độc lập.** Chỉ có 60 kỳ đối chiếu được, trong đó 53 kỳ có consensus và 0 kỳ sớm. Với 1.061 kỳ còn lại, leakage không thể loại trừ hoàn toàn, nhất là khi chỉ có một nguồn (Vietcap). Đây là lý do tầng này được tách status và mặc định bị loại.
2. **Kết quả model phụ thuộc mạnh vào tầng PROVIDER.** Nên chạy hai cấu hình: (a) chỉ VERIFIED (chỉ 60 kỳ, độ phủ thấp) và (b) VERIFIED + PROVIDER, rồi so sánh. Không nên báo cáo kết quả (b) như thể đã xác minh.
3. **CafeF chỉ dựa trên tiêu đề.** Chưa kiểm tra PDF gốc của các kỳ PROVIDER.
4. **Ngày CafeF và Vietcap có thể cùng là ngày của bản chưa kiểm toán.** Bảo vệ bằng ràng buộc ngày ký PDF, nhưng không loại được hoàn toàn.

## 7. Chưa làm

- Migration `002_provider_consensus_status.sql` đã **áp dụng** lên PostgreSQL `fin_cap` (2026-10-14): CHECK `publication_status` nay chấp nhận `PROVIDER_CONSENSUS`. Bảng `financial_report_versions` vẫn chỉ có 60 dòng VERIFIED; 1.061 dòng PROVIDER chưa được ghi vào DB (`sync_parquet_to_database.py` hiện chỉ đẩy VERIFIED).
- Folder `BCTC_minipc` trên minipc (`/home/nhatbang/FPT_Capstone/Data_Folder/BCTC_minipc`) **chưa cập nhật** theo kết quả này.
- Chưa chạy các ESG pipeline (ESG vẫn 0 quan sát có dữ liệu xác minh).

## 8. File đã thay đổi

- `BCTC_Crawler/scripts/point_in_time.py`: thêm `PROVIDER_STATUSES`, `ALL_PIT_STATUSES`, `consensus_publication`, và tham số `allowed_statuses`.
- `BCTC_Crawler/scripts/collect_provider_publication_dates.py` (mới): thu thập Vietcap và CafeF, có cache theo URL.
- `BCTC_Crawler/scripts/apply_provider_consensus.py` (mới): áp dụng vào manifest, backtest, báo cáo.
- `BCTC_Crawler/scripts/enrich_publication_dataset.py`, `recover_publication_metadata.py`: thêm `--include-provider`, không xoá entry PROVIDER khi quét lại.
- `BCTC_Crawler/migrations/002_provider_consensus_status.sql` (mới).
- `BCTC_Crawler/tests/test_provider_publication_dates.py` (mới).
- `Ground_truth/scripts/publication_pit_join.py`: thêm `--include-provider`, cột `bctc_publication_status` tách hai tầng.
- `Ground_truth/tests/test_tier1_feature_coverage.py`: chấp nhận status PROVIDER.
- Dữ liệu được ghi lại: `BCTC_Done/publication_manifest.jsonl`, `bctc_multimodal_dataset.{parquet,csv}`, `bctc_multimodal_versions.parquet`, `Ground_truth/data/02_*.parquet`, `03_*.parquet`, `finstar_train_ready_v1.parquet`. Bản gốc đã backup ở `_backup/BCTC_Crawler_20261014/`.
