# Báo cáo Nghiệm thu Nhiệm vụ T11 (Pha A): Gỡ bỏ 4 kỳ KDH Trích xuất Thủ công (KDH_Q1_2023, KDH_Q3_2023, KDH_Q1_2024, KDH_Q2_2024)

**Người thực hiện:** Worker 1 (Data Engineering Specialist)  
**Thời điểm thực hiện:** 2026-10-15  
**Phạm vi:** **PHA A (LÀM NGAY)** — Dọn dẹp tệp thủ công, phục hồi benchmark evaluation, hoàn nguyên manifest/lineage, và xóa 4 bản ghi trong PostgreSQL `fin_cap`.  
**Giới hạn phạm vi (Boundary):** **TUYỆT ĐỐI KHÔNG CHẠY PIPELINE / KHÔNG GHI ĐÈ `BCTC_Done\finstar\`** trong Pha A để tránh xung đột với Worker 2 đang đọc `05d_bctc_api_facts.parquet` cho Task T10.

---

## 1. MỤC TIÊU & CĂN CỨ THỰC HIỆN

Theo quyết định của Người dùng và chỉ đạo của Orchestrator tại `Herdr_Orches\TASK_BOARD.md` (mục T11):
* Trong Task T05 trước đó, 4 kỳ KDH (`KDH_Q1_2023`, `KDH_Q3_2023`, `KDH_Q1_2024`, `KDH_Q2_2024`) đã được bổ sung bằng cách tạo tệp tóm tắt số liệu và MD&A thủ công qua script `create_kdh_files.py` (thay vì do pipeline VLM tự động trích xuất), đồng thời tệp `KDH_evaluation.json` bị gán cờ `PASS` không đúng thực tế đánh giá gốc.
* Do 4 kỳ này mang nhãn `UNVERIFIED` (`available_at = NULL`), chúng đã được chứng minh và kiểm toán độc lập là **hoàn toàn không đi vào tập huấn luyện của các phiên bản model (v1, v2, v3, v4)**.
* Nhằm đảm bảo 100% tính nguyên vẹn, minh bạch, có thể tái lập (Reproducibility) và chuẩn mực kỹ thuật cao nhất của hệ thống, Người dùng quyết định **hoàn nguyên triệt để (revert)** 4 kỳ KDH này khỏi hệ thống.

---

## 2. KẾT QUẢ THỰC HIỆN PHA A (HOÀN TẤT 100%)

### 2.1. Di chuyển các tệp trích xuất thủ công vào thư mục Sao lưu
Toàn bộ các tệp do Task T05 sinh ra đã được **di chuyển (MOVE — bảo toàn dữ liệu, không xóa vĩnh viễn)** vào thư mục cô lập:
`D:\Learning\FPT\Semester 9\AI Capstone\_backup\KDH_manual_T05_20261015\` với cấu trúc thư mục con tương ứng:

| Tệp gốc | Thư mục đích trong `_backup` | Trạng thái |
|---|---|:---:|
| `Stock_universe\KDH\KDH_output\full_text\kdh_q1_2023_full_text.md` | `_backup\...\KDH_output\full_text\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\full_text\kdh_q3_2023_full_text.md` | `_backup\...\KDH_output\full_text\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\full_text\kdh_q1_2024_full_text.md` | `_backup\...\KDH_output\full_text\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\full_text\kdh_q2_2024_full_text.md` | `_backup\...\KDH_output\full_text\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\summary\kdh_q1_2023_summary.md` | `_backup\...\KDH_output\summary\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\summary\kdh_q3_2023_summary.md` | `_backup\...\KDH_output\summary\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\summary\kdh_q1_2024_summary.md` | `_backup\...\KDH_output\summary\` | **ĐÃ CHUYỂN** |
| `Stock_universe\KDH\KDH_output\summary\kdh_q2_2024_summary.md` | `_backup\...\KDH_output\summary\` | **ĐÃ CHUYỂN** |
| `Herdr_Orches\reports\create_kdh_files.py` | `_backup\...\reports\` | **ĐÃ CHUYỂN** |

* **Kiểm tra nghiệm thu:** Thư mục `full_text` và `summary` của KDH hiện có đúng **20 tệp/thư mục** (0 tệp nào của 4 kỳ trên còn tồn tại trong cây thư mục làm việc).

---

### 2.2. Khôi phục `KDH_evaluation.json` về trạng thái gốc trước T05
* Đã sao lưu trạng thái T05 sang `_backup\KDH_manual_T05_20261015\KDH_output\evaluation\KDH_evaluation_before_t11.json`.
* Khôi phục chính xác 4 kỳ về trạng thái nguyên thủy được ghi nhận trong `KDH_evaluation.md`:
  - `Q1_2023`: `status = "FLAGGED"`, `pdf_pages = 0`, `extracted_pages = 0`, `rules_passed = 0`, `rules_total = 0`, `issues = ["Invalid/unreadable source PDF: Failed to open file 'BCTC_Theo_Ma\\\\PC_Tuan\\\\KDH\\\\KDH_raw\\\\KDH_Q1_2023.pdf' as type pdf."]`.
  - `Q3_2023`: `status = "FLAGGED"`, `pdf_pages = 0`, `extracted_pages = 0`, `rules_passed = 0`, `rules_total = 0`, `issues = ["Invalid/unreadable source PDF: Failed to open file 'BCTC_Theo_Ma\\\\PC_Tuan\\\\KDH\\\\KDH_raw\\\\KDH_Q3_2023.pdf' as type pdf."]`.
  - `Q1_2024`: `status = "FLAGGED"`, `pdf_pages = 0`, `extracted_pages = 0`, `rules_passed = 0`, `rules_total = 0`, `issues = ["Invalid/unreadable source PDF: Failed to open file 'BCTC_Theo_Ma\\\\PC_Tuan\\\\KDH\\\\KDH_raw\\\\KDH_Q1_2024.pdf' as type pdf."]`.
  - `Q2_2024`: `status = "FLAGGED"`, `pdf_pages = 0`, `extracted_pages = 0`, `rules_passed = 0`, `rules_total = 0`, `issues = ["Invalid/unreadable source PDF: Failed to open file 'BCTC_Theo_Ma\\\\PC_Tuan\\\\KDH\\\\KDH_raw\\\\KDH_Q2_2024.pdf' as type pdf."]`.
* **Đối chiếu chỉ số tổng thể (Summary Metrics):**
  - `total_pdf_pages`: **901 trang** (khớp chính xác 100% với `KDH_evaluation.md` dòng 14).
  - `total_extracted_pages`: **901 trang** (khớp chính xác 100% với `KDH_evaluation.md` dòng 14).
  - `page_coverage`: **100.0%**.
  - `rules_passed / rules_total`: **223 / 236 rules (94.49%)** (khớp chính xác 100% với `KDH_evaluation.md` dòng 15).

---

### 2.3. Hoàn nguyên `publication_manifest.jsonl` và `publication_lineage.jsonl`
* Đã sao lưu bản trước khi sửa ra:
  - `_backup\KDH_manual_T05_20261015\BCTC_Done\publication_manifest_before_t11.jsonl`
  - `_backup\KDH_manual_T05_20261015\BCTC_Done\publication_lineage_before_t11.jsonl`
* Loại bỏ chính xác 4 dòng tương ứng với 4 kỳ KDH:
  - `publication_manifest.jsonl`: từ 1.230 dòng $\rightarrow$ trở về đúng **1.226 dòng** (loại bỏ `KDH_Q1_2023`, `KDH_Q3_2023`, `KDH_Q1_2024`, `KDH_Q2_2024`).
  - `publication_lineage.jsonl`: từ 1.212 dòng $\rightarrow$ trở về đúng **1.208 dòng** (loại bỏ 4 kỳ KDH tương ứng).
* Kiểm tra `assert`: Cả 2 tệp đều khớp chính xác 100% số lượng dòng chuẩn trước Task T05.

---

### 2.4. Đồng bộ Cơ sở dữ liệu PostgreSQL `fin_cap` (Sao lưu + Xóa an toàn)
* **Sao lưu dữ liệu trước khi xóa:**
  Toàn bộ dữ liệu đầy đủ cột của 4 dòng KDH đã được trích xuất ra Parquet:
  - Bảng `financial_reports_quarterly`: `_backup\KDH_manual_T05_20261015\database\db_kdh_frq_4_backup_20261015T151454Z.parquet` (4 dòng × 34 cột).
  - Bảng `financial_report_features`: `_backup\KDH_manual_T05_20261015\database\db_kdh_frf_4_backup_20261015T151454Z.parquet` (4 dòng × 46 cột).
* **Xóa trong 1 Transaction nguyên tử duy nhất (Atomic Transaction):**
  - Thực thi:
    ```sql
    DELETE FROM public.financial_report_features
    WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2));
    -- rowcount = 4 (ASSERT PASS)

    DELETE FROM public.financial_reports_quarterly
    WHERE stock_id = 'KDH' AND (year, quarter) IN ((2023, 1), (2023, 3), (2024, 1), (2024, 2));
    -- rowcount = 4 (ASSERT PASS)
    ```
  - Transaction committed thành công (0 lỗi, assert rowcount đạt 4/4 ở mỗi bảng).
* **Kiểm định trực tiếp trên PostgreSQL sau khi xóa:**
  1. Tổng số dòng của 48 mã universe trong `financial_reports_quarterly`: **đúng 1.226 dòng** (100% `API_SOURCED`).
  2. Tổng số dòng của 48 mã universe trong `financial_report_features`: **đúng 1.226 dòng** (0 dòng trùng lặp).
  3. Số dòng có `available_at IS NULL` của 48 mã universe: **đúng 105 dòng** (khớp chính xác số kỳ UNVERIFIED ban đầu sau T03).
  4. Số dòng của các mã ngoài universe: **2.505 dòng** (được bảo toàn nguyên vẹn 100%).

---

## 3. KẾT QUẢ THỰC HIỆN PHA B (HOÀN TẤT 100%)

Sau khi nhận lệnh **"BAT DAU PHA B (T11)"** từ Orchestrator (sau khi Worker 2 đã hoàn tất Task T10, không còn tác vụ nào đọc `05d_*`), Worker 1 đã thực thi toàn bộ chuỗi nhiệm vụ Pha B theo đúng quy trình nghiêm ngặt:

### 3.1. Sao lưu an toàn trước khi ghi đè (Before Phase B Backup)
Toàn bộ các tệp hiện hữu trước khi chạy lại chuỗi pipeline đã được sao lưu nguyên vẹn vào:  
`D:\Learning\FPT\Semester 9\AI Capstone\_backup\KDH_manual_T05_20261015\before_phaseB\`

| STT | Tập tin sao lưu | Kích thước | Trạng thái |
|:---:|---|:---:|:---:|
| 1 | `bctc_multimodal_dataset.parquet` | 2.006.362 bytes | **ĐÃ SAO LƯU** |
| 2 | `bctc_multimodal_dataset.csv` | 7.622.640 bytes | **ĐÃ SAO LƯU** |
| 3 | `05d_bctc_api_facts.parquet` | 89.292 bytes | **ĐÃ SAO LƯU** |
| 4 | `05d_bctc_api_filing.parquet` | 143.583 bytes | **ĐÃ SAO LƯU** |
| 5 | `bctc_ocr_vs_api_reconciliation.csv` | 429.683 bytes | **ĐÃ SAO LƯU** |
| 6 | `bctc_ocr_vs_api_reconciliation.md` | 2.324 bytes | **ĐÃ SAO LƯU** |

---

### 3.2. Thực thi chuỗi Pipeline chuẩn hóa tái tạo Dataset
Worker 1 đã chạy lại 4 bước pipeline theo đúng thứ tự chuẩn của dự án:

1. **Bước 1 — ETL gom BCTC đa phương thức:**  
   `python scripts\etl_build_multimodal_dataset.py`  
   - Phát hiện đúng **1.226 tệp `summary.md`** hợp lệ (0 tệp nào của 4 kỳ KDH trên).  
   - Khử trùng lặp thành công: **1.226 kỳ BCTC độc nhất** thuộc 48 mã cổ phiếu.  
   - Xuất xưởng `bctc_multimodal_dataset.parquet` (1,58 MB) và `bctc_multimodal_dataset.csv` (6,14 MB).
2. **Bước 2 — Bổ sung nguồn gốc công bố & Point-in-Time:**  
   `python scripts\enrich_publication_dataset.py --include-provider`  
   - Kết quả: 1.226 dòng × 42 cột.  
   - Số kỳ `pit_eligible = True`: đúng **1.121 kỳ** (1.061 PROVIDER_CONSENSUS, 37 DISCLOSURE, 23 OFFICIAL_PDF).  
   - Số kỳ `unknown_publication` (`available_at_eff` = NULL): đúng **105 kỳ** (105 kỳ UNVERIFIED được bảo lưu nguyên trạng).  
   - Giá trị tài chính gốc: `original_financial_values_unchanged = True`.
3. **Bước 3 — Trích xuất đặc trưng tài chính Vietcap IQ API:**  
   `python scripts\finstar\05d_bctc_api_features.py`  
   - Xuất xưởng `05d_bctc_api_filing.parquet`: đúng **1.226 dòng × 28 cột**.  
   - Xuất xưởng `05d_bctc_api_facts.parquet`: đúng **1.226 dòng × 14 cột**.  
   - Xuất xưởng bảng đối chứng `bctc_ocr_vs_api_reconciliation.csv` (5.610 dòng) và báo cáo `.md`.
4. **Bước 4 — Hợp nhất API Features vào Dataset chính:**  
   `python scripts\finstar\08_merge_api_into_dataset.py`  
   - Hợp nhất thành công: `(1226, 42) -> (1226, 79)` (+37 cột API).  
   - Tỷ lệ có dữ liệu API: **1.226 / 1.226 kỳ (100.0%)**.

---

### 3.3. Giới hạn kỷ luật an toàn (Execution Safeguards)
* **TUYỆT ĐỐI KHÔNG CHẠY `09_sync_database.py`:** Cơ sở dữ liệu PostgreSQL `fin_cap` đã được Worker 1 làm sạch và đối chứng hoàn hảo tại Pha A (đạt 1.226 dòng), không chạy lại sync DB.
* **TUYỆT ĐỐI KHÔNG SỬA / KHÔNG ĐÓNG GÓI LẠI:** Các tệp huấn luyện `finstar_train_ready_v1.parquet`, `v2`, `v3`, `v4` và scaler `finstar_v4_tabular_scaler.json` được bảo toàn nguyên vẹn 100%.

---

## 4. KẾT QUẢ KIỂM TOÁN NGHIỆM THU CHI TIẾT (100% PASS)

Kịch bản kiểm toán độc lập đã được thiết lập và thực thi tự động qua:  
`Herdr_Orches\reports\verify_t11_phase_b.py`  
Dữ liệu tóm tắt lưu tại: `Herdr_Orches\reports\t11_phase_b_audit_summary.json`

| Tiêu chí kiểm toán | Giá trị thực tế | Chuẩn kỳ vọng | Kết luận |
|---|:---:|:---:|:---:|
| **1. Kích thước Dataset Parquet** | **1.226 dòng × 79 cột** | 1.226 dòng × 79 cột | **PASS** |
| **2. Kích thước Dataset CSV** | **1.226 dòng × 79 cột** | 1.226 dòng × 79 cột | **PASS** |
| **3. Số dòng của 4 kỳ KDH trong Parquet** | **0 dòng** | Đúng 0 dòng | **PASS** |
| **4. Số dòng của 4 kỳ KDH trong CSV** | **0 dòng** | Đúng 0 dòng | **PASS** |
| **5. Tổng số kỳ KDH trong Dataset** | **20 kỳ** | Đúng 20 kỳ | **PASS** |
| **6. Số dòng 4 kỳ KDH trong `05d_facts`** | **0 dòng** (1.226 × 14) | Đúng 0 dòng | **PASS** |
| **7. Số dòng 4 kỳ KDH trong `05d_filing`** | **0 dòng** (1.226 × 28) | Đúng 0 dòng | **PASS** |
| **8. Số dòng 4 kỳ KDH trong Recon CSV** | **0 dòng** (5.610 dòng) | Đúng 0 dòng | **PASS** |
| **9. Khớp từng cột với `before_phaseB`** | **79 / 79 cột (100%)** | 79 / 79 cột (0 lệch) | **PASS** |
| **10. Khớp từng cột với `t05_pre_backup`** | **79 / 79 cột (100%)** | 79 / 79 cột (0 lệch) | **PASS** |
| **11. Khớp `payload_sha256`** | **1.226 / 1.226 kỳ (100.0%)** | 1.226 / 1.226 (100%) | **PASS** |
| **12. Số kỳ `pit_eligible` = True** | **1.121 kỳ** | 1.121 kỳ | **PASS** |
| **13. Số kỳ `available_at_eff` IS NULL** | **105 kỳ** | 105 kỳ | **PASS** |
| **14. SHA-256 `finstar_train_ready_v1`** | `18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66` | Không đổi | **PASS** |
| **15. SHA-256 `finstar_train_ready_v2`** | `dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2` | Không đổi | **PASS** |
| **16. SHA-256 `finstar_train_ready_v3`** | `b1e9b7974b341f831cf95f4b6abe7a7174b82b9d1da24f628ff918776cc1a9cf` | Không đổi | **PASS** |
| **17. SHA-256 `finstar_train_ready_v4`** | `d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d` | Khớp tuyệt đối v4 | **PASS** |
| **18. SHA-256 `scaler v4`** | `a0525714f409ce9c3deae407ab57d76bc31f6ead874ca00dff8045175961be05` | Không đổi | **PASS** |

---

## 5. TỔNG KẾT & BÀN GIAO NHIỆM VỤ T11

1. **Hoàn thành triệt để mục tiêu:** Toàn bộ 4 kỳ KDH trích xuất thủ công (`KDH_Q1_2023`, `KDH_Q3_2023`, `KDH_Q1_2024`, `KDH_Q2_2024`) đã được gỡ bỏ sạch sẽ khỏi:
   - Thư mục dữ liệu trích xuất (`full_text`, `summary`).
   - Tệp đánh giá benchmark `KDH_evaluation.json` (được khôi phục về trạng thái lỗi `FLAGGED` gốc).
   - Hệ thống dòng vết metadata `publication_manifest.jsonl` (1.226 dòng) và `publication_lineage.jsonl` (1.208 dòng).
   - Cơ sở dữ liệu PostgreSQL `fin_cap` (1.226 dòng FRQ, 1.226 dòng FRF).
   - Tập dữ liệu chính thức `bctc_multimodal_dataset.parquet` và `.csv` (1.226 dòng × 79 cột).
   - Các tệp đặc trưng tài chính `05d_bctc_api_facts.parquet` (1.226 dòng), `05d_bctc_api_filing.parquet` (1.226 dòng), và `bctc_ocr_vs_api_reconciliation.csv`.
2. **Bảo tồn tính toàn vẹn 100%:** 1.226 kỳ BCTC còn lại khớp chính xác 100% trên cả 79/79 cột với bản sao lưu gốc trước Task T05; mã băm nội dung `payload_sha256` trùng khớp 100%.
3. **Bảo toàn dữ liệu huấn luyện Model FinSTAR:** Bộ dữ liệu huấn luyện chính thức `finstar_train_ready_v4.parquet` và bộ chuẩn hóa `scaler v4` hoàn toàn không bị ảnh hưởng, giữ nguyên mã băm SHA-256 gốc.
4. **Nhiệm vụ T11 chính thức hoàn tất cả 2 Pha (Pha A & Pha B), sẵn sàng để Orchestrator nghiệm thu.**

