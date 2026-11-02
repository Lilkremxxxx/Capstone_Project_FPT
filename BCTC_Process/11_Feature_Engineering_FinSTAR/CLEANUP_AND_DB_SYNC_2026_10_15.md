# Dọn BCTC_Done, sửa lỗi PIT và đồng bộ PostgreSQL (2026-10-15)

Nối tiếp README phase 11. Ghi lại những gì đã thay đổi sau khi chốt feature engineering.

## 1. Dọn dẹp thư mục

| Việc | Chi tiết |
|---|---|
| Xóa thư mục cũ `Ground_truth` | Data → `BCTC_Done/finstar/`, code → `scripts/finstar/`, báo cáo → phase 11. Test đã xóa theo yêu cầu |
| `BCTC_Done/` | Chỉ giữ file đang dùng (xem README phase 11, mục 8). `Prompt/` → `BCTC_Process/Prompt/`, `publication_candidates.jsonl` → phase 08 |
| `Stock_universe/<MÃ>/` | 48 mã do người dùng chuyển vào. 323 file trung gian (checkpoint/milestone evaluation, `bctc_import`) và `Log/` đã chuyển sang `AI Capstone/_backup/BCTC_Done_cleanup_20261015/` (chưa xóa vĩnh viễn) |
| `scripts/` | Còn 14 script lõi + `finstar/`. 37 script một lần, `tests/`, log, cache đã xóa. `consolidate_to_bctc_done.py` (lỗi thời) đã chuyển vào backup |
| Đường dẫn | `run_ticker_batch`, `evaluate_ticker`, `run_semantic_summary_batch` trỏ `BCTC_Done/Stock_universe`. `publication_pdf_path` của manifest, dataset, versions (1.148 đường dẫn) trỏ lại `Stock_universe` |

## 2. Gộp API vào `bctc_multimodal_dataset`

`scripts/finstar/08_merge_api_into_dataset.py`: 1.226 × 42 → 1.226 × 79 cột (số Vietcap `api_*`, 22 feature, cờ lệch OCR/API, `available_at_eff`).
Chạy lại sau mỗi lần `etl_build_multimodal_dataset.py` / `enrich_publication_dataset.py` (hai script này không giữ các cột mới).

## 3. Lỗi tìm thấy và đã sửa (`scripts/point_in_time.py`)

1. **`payload_hash` bị sai do cột mới** (lỗi do bước 08 gây ra): 37 cột API/feature được tính vào hash → 0/1.226 kỳ còn khớp `payload_sha256`; chạy lại enrich sẽ hạ cả bộ về UNVERIFIED. Đã bỏ các cột `api_*`, `c_*`, `b_*`, `ocr_api_*`, `available_at_eff` khỏi hash → khớp lại 1.226/1.226.
2. **`revalidate_archived_versions` lỗi với pandas 3** (có từ trước, bản backup cũng lỗi): `pd.to_datetime` cho ra độ phân giải µs trong khi archive lưu ns nên `equals` luôn sai dù giá trị giống hệt. Đã so sánh ở cùng đơn vị ns. Replay 1.121 kỳ → khớp, không đổi `published_at`/`available_at` nào.
3. Đường dẫn PDF sau khi chuyển `Stock_universe` (mục 1): 0 PDF thiếu, 0 sai SHA-256.

## 4. Đồng bộ PostgreSQL `fin_cap` (`scripts/finstar/09_sync_database.py`)

> **Đã lỗi thời (2026-10-16):** ba bảng dưới đây đã bị xóa và thay bằng `finstar.train_ready_v5` (`10_sync_train_ready_v5.py`). Đừng chạy lại `09_sync_database.py`. Mục này giữ lại để ghi lịch sử.

Khảo sát toàn bộ bảng trước: chỉ 3 bảng liên quan BCTC (`financial_reports_quarterly`, `financial_report_versions`, và bảng mới); `esg_*`, `news_*`, `stock_*`, `finstar.*` không đụng.

| Bảng | Thay đổi |
|---|---|
| `financial_reports_quarterly` | 1.226 kỳ của 48 mã: doanh thu / LNST / CFO là số **quý** từ Vietcap (ngân hàng: doanh thu = tổng thu nhập hoạt động), tài sản/vốn Vietcap, OCR chỉ bù chỗ trống; ROA/ROE tính lại; eps, pe, pb, cogs, gross/operating profit, cash, auditor_opinion, financial_notes_summary, earnings_call_summary = NULL (trường vnstock bịa); `publication_status = API_SOURCED`; `available_at = available_at_eff`. 2.522 dòng mã khác không đổi |
| `financial_report_features` (mới) | 1.226 dòng, khóa (stock_id, year, quarter): số API, 22 feature, cờ lệch OCR/API, cột PIT |
| `financial_report_versions` | 60 VERIFIED + 1.061 PROVIDER_CONSENSUS (ON CONFLICT DO NOTHING, không sửa 60 bản cũ; migration 002 cho phép trạng thái PROVIDER_CONSENSUS) |

Chạy `--dry-run` (rollback) trước rồi mới ghi thật. Backup bảng cũ: `backups/db_financial_reports_quarterly_*.parquet`, `db_financial_report_versions_*.parquet`.

**Không chạy lại `scripts/sync_parquet_to_database.py`**: bản cũ ghi đè số OCR (CFO lũy kế) vào `financial_reports_quarterly` và đặt lại trạng thái UNVERIFIED.

## 5. Phát hiện kèm theo

- `VJC_Q4_2024`: OCR đọc LNST công ty mẹ 23.370 tỷ, API −1,2 tỷ (khớp ba quý trước) → OCR sai.
- Số OCR cũ trong DB là lũy kế YTD (ví dụ ACB 2020 Q2 revenue 15.463 vs 4.102 theo quý).
- `source_file` trong dataset vẫn ghi đường dẫn cũ (nằm trong hash, chỉ để tra nguồn).
- Chưa kiểm tra lại bước 01–04 và 06 sau khi chuyển thư mục (01 cần Postgres cục bộ, 06 chạy lâu).

## 6. Thứ tự chạy lại

`fetch_vietcap_statements → 05d → 05c --include-provider → 06 → 07 → 08 → 09`

## 7. Xử lý các lưu ý sau khi đẩy minipc

- **Mật khẩu DB ghi cứng**: `scripts/finstar/01_build_skeleton_and_labels.py` và mặc định trong `scripts/sync_parquet_to_database.py` không còn chứa mật khẩu/host/user; cả hai đọc `PG_*` từ `BCTC_Crawler/.env` (thiếu thì lỗi, không có giá trị mặc định). Không còn `cloud_pass` trong bất kỳ `.py`/`.md` nào.
- **`sync_parquet_to_database.py`** nay từ chối chạy nếu không có `--legacy-overwrite-ocr` (script cũ ghi đè số OCR lên các dòng đã cập nhật từ Vietcap). Dùng `scripts/finstar/09_sync_database.py`.
- **SSH minipc**: đã tạo key `~/.ssh/id_ed25519_minipc` (không passphrase) và cài vào `authorized_keys` của minipc; đăng nhập bằng key chạy được. Máy chủ **vẫn cho đăng nhập mật khẩu** (tắt cần sudo, chưa làm) và mật khẩu cũ đã lộ trong chat nên **cần đổi** (`passwd` trên minipc).
- **Bản sao thừa**: bản chuyển ra khỏi gói minipc (`_backup/minipc_package_excluded_20261015`, 297 MB) đã so khớp từng file với bản gốc trong phase 08/09 rồi xóa; bản sao dư trên minipc (`Data_BCTC.prev_20261015`) đã xóa sau khi `Data_BCTC` mới được kiểm SHA-256.
