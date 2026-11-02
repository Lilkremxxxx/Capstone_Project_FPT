# Báo cáo Kiểm tra Dọn dẹp & Dữ liệu Cuối BCTC_Crawler (Task T01)

> **Người thực hiện:** Worker 1 (Chuyên viên Dữ liệu & Pipeline / Data Engineering Specialist)  
> **Thời điểm kiểm tra:** 2026-10-15  
> **Phạm vi kiểm tra:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler` (viết tắt `BC`)  
> **Tài liệu đối chiếu:**  
> - `BC\BCTC_Process\11_Feature_Engineering_FinSTAR\README.md` (Mục 8: "Dữ liệu cuối cùng")  
> - `BC\BCTC_Process\11_Feature_Engineering_FinSTAR\CLEANUP_AND_DB_SYNC_2026_10_15.md`  
> - `D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json`  
> - `D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\TASK_BOARD.md`

---

## TỔNG HỢP KẾT QUẢ NGHIỆM THU

| Tiêu chí | Trạng thái | Bằng chứng cốt lõi |
|---|---|---|
| **1. Danh mục file** | **PASS** | `BCTC_Done/` khớp 100% spec (0 thừa, 0 thiếu); `finstar/` đủ 12 artifact; `scripts/` đủ 14 script lõi + `finstar/` (14 script) |
| **2. Rác & file dư thừa** | **FAIL** (còn tồn đọng) | Còn 1 file log lớn `data/reports/pipeline.log` (39.8 MB), 1 file log nhỏ (3.3 KB), 1 thư mục `scripts/__pycache__` (47 KB) |
| **3. Rổ cổ phiếu Stock_universe** | **PASS** | Đủ 48/48 mã khớp `Stock_universe.json`; 0 file checkpoint / milestone / bctc_import trung gian (323 file cũ đã di chuyển sang backup) |
| **4. Tính toàn vẹn dữ liệu cuối** | **PASS** | `bctc_multimodal_dataset.parquet` = 1.226 × 79 cột (0 trùng); `versions` = 1.121 kỳ (60 VERIFIED + 1.061 PROVIDER_CONSENSUS); `train_v2` = 79.676 dòng |
| **5. Tính tồn tại đường dẫn PDF** | **PASS** | 100% file PDF tham chiếu trong dataset (1.208 file), versions (1.121 file), manifest (1.226 file), lineage (1.208 file) tồn tại trên đĩa (0 file thiếu) |
| **6. Đối soát mâu thuẫn tài liệu** | **PASS** (đã phát hiện & định vị) | Phát hiện 4 điểm mâu thuẫn giữa tài liệu markdown và thực tế (đường dẫn scaler, tiền tố thư mục script, vết đường dẫn cũ `Ground_truth/`, số lượng script) |
| **7. Kết luận tổng thể** | **XÁC NHẬN** | **Đã dọn sạch:** **CHƯA HOÀN TOÀN** (cần xóa 1 log 39.8 MB & pycache) <br> **Dữ liệu cuối hoàn chỉnh:** **CÓ (HOÀN TOÀN ĐẠT CHUẨN)** |

---

## 1. DANH MỤC FILE & SO SÁNH SPEC README MỤC 8

### 1.1. Nội dung cấp 1 của thư mục gốc `BC` (`BCTC_Crawler`)
- **Thư mục (8):**
  - `.git/`: Kho lưu trữ phiên bản Git cục bộ.
  - `BCTC_Done/`: Thư mục lưu trữ artifact dữ liệu cuối và rổ cổ phiếu 48 mã.
  - `BCTC_Process/`: Toàn bộ 11 phase tài liệu, báo cáo, thực nghiệm forensic và prompt.
  - `data/`: Dữ liệu tài liệu trung gian của crawler (`processed/`, `reports/`).
  - `docs/`: Kế hoạch và phân bổ máy crawler phân tán (`superpowers/`).
  - `financial_pipeline/`: Module mã nguồn kiến trúc hướng đối tượng cho pipeline cào và thẩm định kế toán.
  - `migrations/`: Script SQL migration cơ sở dữ liệu (`001_publication_versions.sql`, `002_provider_consensus_status.sql`).
  - `scripts/`: Toàn bộ script Python thực thi pipeline và đóng gói dataset.
- **File gốc (7):**
  - `.env`: File biến môi trường chứa cấu hình kết nối DB (đã bảo mật).
  - `.gitattributes`, `.gitignore`: Cấu hình Git và Git LFS.
  - `BCTC_pipline.md`: Tài liệu kiến trúc cấp cao pipeline BCTC & MD&A.
  - `DEPLOYMENT_GUIDE.md`: Hướng dẫn triển khai hệ thống.
  - `financial_data_pipeline.drawio`: Sơ đồ kiến trúc xử lý dữ liệu.
  - `process_bctc.py`: Entrypoint xử lý OCR / bóc tách BCTC.
  - `requirements.txt`: Khai báo thư viện phụ thuộc Python.

---

### 1.2. Nội dung cấp 1 của `BC\BCTC_Done`
Hiện có 10 thực thể (7 file dữ liệu + 3 thư mục):
1. `bctc_multimodal_dataset.csv` (7.571.878 bytes)
2. `bctc_multimodal_dataset.parquet` (1.986.151 bytes)
3. `bctc_multimodal_versions.parquet` (1.685.960 bytes)
4. `vietcap_statements_quarterly.parquet` (4.222.037 bytes)
5. `publication_manifest.jsonl` (1.329.231 bytes)
6. `publication_lineage.jsonl` (305.624 bytes)
7. `provider_publication_dates.jsonl` (1.147.997 bytes)
8. `publication_pdf_versions/` (Thư mục chứa 60 PDF verified theo SHA-256)
9. `Stock_universe/` (Thư mục chứa rổ 48 mã cổ phiếu)
10. `finstar/` (Thư mục chứa dataset train và artifact model FinSTAR)

**So sánh với Spec README Mục 8:**
- **File thừa:** **0 file** (`[]`).
- **File thiếu:** **0 file** (`[]`).
- **Đánh giá:** `BCTC_Done` đạt chuẩn 100% theo đặc tả.

---

### 1.3. Nội dung cấp 1 của `BC\BCTC_Done\finstar`
Thư mục chứa 12 artifact của pipeline FinSTAR:
1. `01_labels_skeleton.parquet` (4.227.672 bytes) — Skeleton 79.676 dòng × nhãn 5 phiên.
2. `02_multimodal_features.parquet` (14.307.091 bytes) — Ghép đặc trưng đa phương thức giá/vĩ mô/tin tức.
3. `03_groundtruth_explanations.parquet` (27.996.041 bytes) — Lời giải thích CFA ground truth.
4. `05_bctc_features_obs.parquet` (912.462 bytes) — BCTC point-in-time join quan sát.
5. `05a_bctc_numeric_filing.parquet` (188.056 bytes) — Số liệu OCR filing.
6. `05b_bctc_text_filing.parquet` (358.579 bytes) — MD&A text sạch phục vụ prompt.
7. `05d_bctc_api_facts.parquet` (82.584 bytes) — Fact sheet rút gọn từ API Vietcap.
8. `05d_bctc_api_filing.parquet` (133.094 bytes) — 22 feature tài chính API Vietcap.
9. `bctc_feature_registry.csv` (9.673 bytes) — Bảng đăng ký kiểm định FDR 22 feature.
10. `finstar_train_ready_v1.parquet` (96.829.145 bytes) — Dataset baseline v1.
11. `finstar_train_ready_v2.parquet` (99.990.485 bytes) — Dataset huấn luyện cuối cùng v2.
12. `finstar_v2_tabular_scaler.json` (1.217 bytes) — Tham số chuẩn hóa z-score fit trên train.

---

### 1.4. Nội dung cấp 1 của `BC\scripts`
Bao gồm:
- 1 thư mục rác: `__pycache__/`
- 1 thư mục con: `finstar/`
- 14 script Python vận hành crawler & ETL:
  1. `apply_provider_consensus.py`
  2. `collect_provider_publication_dates.py`
  3. `download_universe_bctc.py`
  4. `enrich_publication_dataset.py`
  5. `etl_build_multimodal_dataset.py`
  6. `evaluate_ticker.py`
  7. `fetch_vietcap_statements.py`
  8. `llm_semantic_summary.py`
  9. `point_in_time.py`
  10. `process_ticker.py`
  11. `recover_publication_metadata.py`
  12. `run_semantic_summary_batch.py`
  13. `run_ticker_batch.py`
  14. `sync_parquet_to_database.py` (script cũ, đã bị khóa an toàn `--legacy-overwrite-ocr`)

---

### 1.5. Nội dung cấp 1 của `BC\scripts\finstar`
Bao gồm:
- 1 thư mục con: `config/` (chứa `bctc_tone_lexicon.yaml`)
- 14 script chuyên biệt cho quy trình FinSTAR:
  1. `01_build_skeleton_and_labels.py`
  2. `02_multimodal_pit_join.py`
  3. `03_synthesize_xai_explanations.py`
  4. `04_package_and_audit.py`
  5. `05a_bctc_numeric_features.py`
  6. `05b_bctc_text_features.py`
  7. `05c_join_bctc_features.py`
  8. `05d_bctc_api_features.py`
  9. `06_bctc_feature_selection.py`
  10. `07_package_v2.py`
  11. `08_merge_api_into_dataset.py`
  12. `09_sync_database.py` (script đồng bộ chuẩn vào DB `fin_cap`)
  13. `dataset_loader.py`
  14. `publication_pit_join.py`

---

## 2. KIỂM KÊ RÁC, FILE DƯ THỪA & DUNG LƯỢNG

Toàn bộ cây thư mục `BC` đã được quét toàn diện theo các tiêu chí rác kỹ thuật:

| Loại tệp tin / Thư mục | Số lượng | Dung lượng | Vị trí phát hiện | Đánh giá |
|---|---|---|---|---|
| `__pycache__` | 1 thư mục | 47.00 KB | `BC\scripts\__pycache__` | Rác biên dịch Python |
| `.pytest_cache` | 0 thư mục | 0 B | Không có | **Đã dọn sạch** |
| `*.log` | 2 file | **39.80 MB** (41.735.287 B) | - `data\reports\pipeline.log` (41.731.901 B) <br>- `BCTC_Process\09_Provider_Consensus_Dates\collect_run.log` (3.386 B) | **Cần dọn**: file log `pipeline.log` quá lớn (~39.8 MB) |
| `*.tmp` | 0 file | 0 B | Không có | **Đã dọn sạch** |
| Checkpoint files | 0 file | 0 B | Không có | **Đã dọn sạch** |
| File `*_backup*` / `*.bak` | 0 file | 0 B | (ngoài thư mục `backups/` hợp lệ) | **Đã dọn sạch** |
| File 0-byte | 13 file | 0 B | Nằm trong `.git\lfs\tmp\` (6) và `.git\logs\` (7) | Thuộc quản lý của Git nội bộ, không thuộc mã nguồn/data |
| Thư mục `backups/` có chủ đích của các phase | 4 thư mục | 321.42 MB | Chứa snapshot DB và parquet trước migration | Hợp lệ (backup phòng vệ) |

**Tổng rác phát hiện ngoài quy định:** **41.783.417 bytes (~40.80 MB)**, trong đó 99.88% là do file `data\reports\pipeline.log`.

---

## 3. KIỂM TRA RỔ CỔ PHIẾU STOCK_UNIVERSE

Đối chiếu trực tiếp với `D:\Learning\FPT\Semester 9\AI Capstone\Stock_universe.json`:
- **Số mã chuẩn theo đặc tả:** 48 mã.
- **Số thư mục mã trong `BC\BCTC_Done\Stock_universe`:** 48 thư mục.
- **Danh sách mã thiếu:** `Không có` (0 mã).
- **Danh sách thư mục thừa:** `Không có` (0 mã).
- **File thừa ở gốc thư mục `Stock_universe/`:** `Không có`.
- **Cấu trúc thư mục con trong từng mã:**
  - Mỗi mã cổ phiếu đều có đúng 2 thư mục con chuẩn: `<MÃ>_raw` (chứa PDF gốc) và `<MÃ>_output` (chứa bản bóc tách văn bản, tóm tắt và audit).
  - Tổng số thư mục con: 48 × 2 = **96 thư mục con**.
- **Kiểm tra file trung gian:**
  - Số lượng file checkpoint, milestone, `bctc_import`, `Log/` bên trong 48 mã: **Đúng 0 file**.
  - Toàn bộ 323 file trung gian trước đây đã được di chuyển thành công sang kho lưu trữ cách ly `AI Capstone\_backup\BCTC_Done_cleanup_20261015\` như đã báo cáo.

---

## 4. TÍNH TOÀN VẸN CỦA DỮ LIỆU CUỐI CÙNG

| Tập dữ liệu | Đường dẫn | Số dòng thực tế | Số cột thực tế | Tiêu chí kỳ vọng | Kết quả đối soát |
|---|---|---|---|---|---|
| **Bảng BCTC chính (Parquet)** | `BCTC_Done\bctc_multimodal_dataset.parquet` | **1.226** | **79** | 1.226 dòng × 79 cột, 48 mã, 0 trùng lặp `(ticker, year, quarter)` | **PASS 100%** (1.226 dòng, 79 cột, 48 tickers, 0 duplicate) |
| **Bảng BCTC chính (CSV)** | `BCTC_Done\bctc_multimodal_dataset.csv` | **1.226** | **79** | Khớp hoàn toàn số dòng và số cột với bản Parquet | **PASS 100%** (1.226 dòng, 79 cột) |
| **Bảng phiên bản (Versions)** | `BCTC_Done\bctc_multimodal_versions.parquet` | **1.121** | **42** | 1.121 kỳ: 60 VERIFIED + 1.061 PROVIDER_CONSENSUS | **PASS 100%**:<br>• `PROVIDER_CONSENSUS`: 1.061<br>• `VERIFIED_PDF_DISCLOSURE`: 37<br>• `VERIFIED_OFFICIAL_PDF`: 23<br>*(Tổng VERIFIED = 60)* |
| **Dataset huấn luyện v2** | `BCTC_Done\finstar\finstar_train_ready_v2.parquet` | **79.676** | **29** | 79.676 dòng, đủ 5 split, không rò rỉ | **PASS 100%**:<br>• `train`: 59.889<br>• `test`: 13.959<br>• `val`: 5.358<br>• `embargo_1`: 235<br>• `embargo_2`: 235 |
| **Scaler vector tabular** | `BCTC_Done\finstar\finstar_v2_tabular_scaler.json` | — | — | Tồn tại, chứa mean/std fit trên train cho 8 features | **PASS** (Tồn tại, 1.217 bytes) |
| **Đăng ký đặc trưng** | `BCTC_Done\finstar\bctc_feature_registry.csv` | **22** | **15** | Tồn tại, ghi nhận 0/22 đặc trưng qua cổng FDR | **PASS** (Tồn tại, 9.673 bytes) |
| **Dataset thô Vietcap API** | `BCTC_Done\vietcap_statements_quarterly.parquet` | **1.633** | **2.102** | Dữ liệu thô Vietcap IQ cho 48 mã | **PASS** (1.633 dòng, 2.102 cột, 48 mã) |

**Chi tiết phân bổ chuẩn kế toán & lĩnh vực trong `bctc_multimodal_dataset`:**
- Doanh nghiệp thường (CORPORATE - TT 200/2014/TT-BTC): 920 kỳ (36 mã).
- Ngân hàng (BANKING - TT 49/2014/TT-NHNN): 306 kỳ (12 mã).
- Tổng cộng: 920 + 306 = 1.226 kỳ.
- Trạng thái công bố: 60 VERIFIED + 1.061 PROVIDER_CONSENSUS + 105 UNVERIFIED = 1.226 kỳ. Bảng versions loại bỏ đúng 105 kỳ UNVERIFIED này để giữ lại 1.121 kỳ hợp lệ cho PIT join.

---

## 5. KIỂM TRA ĐƯỜNG DẪN PUBLICATION_PDF_PATH TRÊN ĐĨA

Đã quét kiểm tra thực tế từng đường dẫn file PDF trên hệ thống tệp tin:

| Tập tin chứa đường dẫn | Cột đường dẫn kiểm tra | Tổng số bản ghi có path | Số file tồn tại trên đĩa | Số file thiếu | Tỷ lệ tồn tại |
|---|---|---|---|---|---|
| `bctc_multimodal_dataset.parquet` | `publication_pdf_path` | 1.208 *(18 kỳ thuần API)* | 1.208 | **0** | **100.0%** |
| `bctc_multimodal_versions.parquet` | `publication_pdf_path` | 1.121 | 1.121 | **0** | **100.0%** |
| `publication_manifest.jsonl` | `publication_pdf_path` | 1.226 | 1.226 | **0** | **100.0%** |
| `publication_lineage.jsonl` | `publication_pdf_path` | 1.208 | 1.208 | **0** | **100.0%** |

*Ghi chú:*
- Toàn bộ đường dẫn PDF đều trỏ chính xác vào `BCTC_Done\Stock_universe\<MÃ>\<MÃ>_raw\...` hoặc `BCTC_Done\publication_pdf_versions\<hash>.pdf`.
- **0 file PDF nào bị mất hay gãy liên kết** sau quá trình dọn dẹp thư mục ngày 15/10/2026.

---

## 6. MÂU THUẪN VÀ SAI LỆCH GIỮA TÀI LIỆU VÀ THỰC TẾ

Qua rà soát chéo giữa các văn bản tài liệu và hiện trạng file thực tế, phát hiện 4 điểm mâu thuẫn:

1. **Vị trí file Scaler JSON:**
   - *Tài liệu ghi:* Trong `BC\BCTC_Process\11_Feature_Engineering_FinSTAR\reports\phase7_package_v2_report.md` (dòng 9) ghi: `"Scaler fit trên train, lưu data/finstar_v2_tabular_scaler.json"`.
   - *Thực tế:* Thư mục `data/` không hề có file này. File thực tế nằm tại `BCTC_Done\finstar\finstar_v2_tabular_scaler.json`.
2. **Tiền tố đường dẫn script thực thi:**
   - *Tài liệu ghi:* Các báo cáo trong phase 11 (`phase7_package_v2_report.md`, `bctc_feature_selection.md`, `bctc_feature_selection_verified_only.md`, `bctc_ocr_vs_api_reconciliation.md`) ghi các lệnh chạy như `scripts/07_package_v2.py`, `scripts/05d_bctc_api_features.py`, v.v.
   - *Thực tế:* Các script này đã được gom nhóm vào thư mục con `scripts/finstar/0*.py`.
3. **Tham chiếu thư mục cũ `Ground_truth/`:**
   - *Tài liệu ghi:* Các báo cáo lịch sử `phase1_labels_audit_report.md` và `phase3_explanations_audit_report.md` vẫn còn trích dẫn đường dẫn `Ground_truth/`.
   - *Thực tế:* Thư mục `Ground_truth/` đã bị xóa hoàn toàn; dữ liệu và script đã được di chuyển tương ứng về `BCTC_Done/finstar/` và `scripts/finstar/`.
4. **Số lượng script lõi trong tài liệu tổng kết:**
   - *Tài liệu ghi:* `CLEANUP_AND_DB_SYNC_2026_10_15.md` ghi: `"scripts/: Còn 15 script lõi + finstar/"`.
   - *Thực tế:* Trong thư mục `scripts/` hiện có đúng 14 script Python trực tiếp ngoài root (cộng với thư mục `finstar/` có 14 script con).

---

## 7. KẾT LUẬN & KIẾN NGHỊ CUỐI CÙNG

### 7.1. Kết luận nghiệm thu
1. **Đã dọn sạch: CHƯA HOÀN TOÀN**
   - Khu vực dữ liệu (`BCTC_Done`, `Stock_universe`, `finstar`) đã được dọn sạch tuyệt đối, không còn file rác hay checkpoint trung gian nào.
   - Tuy nhiên, hệ thống vẫn còn sót lại **~40.80 MB** tệp tin log và bytecode cache cần giải phóng:
     - `BC\data\reports\pipeline.log` (39.8 MB).
     - `BC\BCTC_Process\09_Provider_Consensus_Dates\collect_run.log` (3.3 KB).
     - `BC\scripts\__pycache__` (47 KB).

2. **Dữ liệu cuối hoàn chỉnh: CÓ (HOÀN TOÀN ĐẠT CHUẨN & SẴN SÀNG CHO MÔ HÌNH)**
   - Cả 4 bộ dữ liệu cốt lõi (`bctc_multimodal_dataset.parquet`, `.csv`, `bctc_multimodal_versions.parquet`, `finstar_train_ready_v2.parquet`) đều đạt 100% tiêu chí kích thước, số chiều, số quan sát, định dạng và tính toàn vẹn khóa chính.
   - Không có bất kỳ liên kết PDF nào bị hỏng hay thất lạc trên đĩa.

### 7.2. Danh sách việc cần xử lý tiếp theo
1. **Xóa/xoay vòng log:** Xóa file `BC\data\reports\pipeline.log` và `collect_run.log` khi không còn nhu cầu tra cứu log crawl cũ.
2. **Xóa bytecode cache:** Xóa thư mục `BC\scripts\__pycache__`.
3. **Hiệu chỉnh tài liệu:** Cập nhật lại đường dẫn trong `phase7_package_v2_report.md` trỏ đúng vào `BCTC_Done/finstar/finstar_v2_tabular_scaler.json` và chuẩn hóa tiền tố `scripts/finstar/`.
