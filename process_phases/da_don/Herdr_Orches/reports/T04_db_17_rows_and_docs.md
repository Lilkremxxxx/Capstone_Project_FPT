# Báo cáo T04: Xử lý 17 dòng UNVERIFIED trong DB `fin_cap` & Sửa mâu thuẫn tài liệu

> **Người thực hiện:** Worker 2 (Model & QA Sentinel Specialist)  
> **Thời điểm hoàn thành:** 2026-10-15  
> **Quyền hạn được cấp:** Người dùng đã phê duyệt quyền ghi và xóa trong cơ sở dữ liệu `fin_cap` cho task T04.  
> **Tài liệu tham chiếu:**  
> - `D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\TASK_BOARD.md` (Mục T04)  
> - `D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\reports\T01_cleanup_and_final_data.md`  
> - `D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\reports\T02_db_sync_check.md`

---

## TỔNG HỢP KẾT QUẢ NGHIỆM THU

| Tiêu chí | Trạng thái | Bằng chứng cốt lõi |
|---|:---:|---|
| **1. Kiểm tra Foreign Keys (FK)** | **PASS** | `FK referencing financial_reports_quarterly: []`. 0 bảng tham chiếu ngoài `stocks`. 0 bản ghi liên quan trong `financial_report_features` và `financial_report_versions`. |
| **2. Sao lưu an toàn 17 dòng** | **PASS** | Đã xuất toàn bộ 17 dòng (34 cột) ra file Parquet bất biến: `BCTC_Process/11_Feature_Engineering_FinSTAR/backups/db_unverified_17_20261015T122432Z.parquet` (xác thực đủ 17 dòng trên đĩa). |
| **3. Phân tích nguồn gốc 17 dòng** | **PASS** | 4 dòng KDH (2023–2024) có PDF gốc + API nhưng ngoài tập 1.226 dòng; 13 dòng (SSI, VCI, VIB, VND, VPB 2025–2026) là tàn dư vnstock cũ, không có PDF trong `Stock_universe`. |
| **4. Thực thi DELETE an toàn** | **PASS** | Thực thi trong 1 transaction duy nhất, điều kiện `WHERE (stock_id, year, quarter) IN (...) AND publication_status = 'UNVERIFIED'`. `assert rowcount == 17` thành công; commit an toàn. |
| **5. Bảo toàn 1.226 dòng API_SOURCED** | **PASS** | 100% (1.226 dòng) `API_SOURCED` của 48 mã được giữ nguyên vẹn. Tổng số dòng 48 mã trong DB hiện tại: đúng **1.226 dòng**, **0 dòng UNVERIFIED**. |
| **6. Sửa 4 mâu thuẫn tài liệu** | **PASS** | Sửa triệt để 4 điểm mâu thuẫn: scaler JSON path, prefix `scripts/finstar/`, số lượng script lõi (14), các tham chiếu `Ground_truth/`. |
| **7. Quét grep chuỗi cũ Phase 11** | **PASS** | `Grep chuỗi cũ trong phase 11: MATCHES = 0` (sạch tuyệt đối). |

---

## PHẦN A: XỬ LÝ 17 DÒNG UNVERIFIED TRONG CƠ SỞ DỮ LIỆU

### 1. Kiểm tra khóa ngoại (Foreign Keys)
Trước khi xóa dữ liệu, Worker 2 đã truy vấn danh mục ràng buộc hệ thống của PostgreSQL (`information_schema.table_constraints` và `constraint_column_usage`):
- **Khóa ngoại trỏ đến bảng `financial_reports_quarterly`:** `[]` (Không có bất kỳ bảng nào trong cơ sở dữ liệu thiết lập FK ràng buộc tới bảng này).
- **Ràng buộc khóa chính:** `financial_reports_quarterly_pkey` trên cột `id`.
- **Ràng buộc khóa ngoại đi ra:** `financial_reports_quarterly_stock_id_fkey` tham chiếu tới `stocks(stock_id)`.
- **Kiểm tra phụ thuộc dữ liệu chéo:**
  - `financial_report_features`: 0 bản ghi thuộc 17 cặp `(stock_id, year, quarter)`.
  - `financial_report_versions`: 0 bản ghi thuộc 17 cặp `(stock_id, year, quarter)`.
- **Kết luận:** Thao tác xóa 17 dòng hoàn toàn độc lập, an toàn và không gây lỗi cascade hay vi phạm toàn vẹn dữ liệu quan hệ.

---

### 2. Sao lưu phòng vệ (Backup to Parquet)
Toàn bộ 34 cột dữ liệu của 17 dòng đã được kết xuất và lưu trữ bất biến:
- **Tập tin backup:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Process\11_Feature_Engineering_FinSTAR\backups\db_unverified_17_20261015T122432Z.parquet`
- **Số dòng backup:** Đúng 17 dòng.
- **Số cột backup:** 34 cột (bao gồm `id`, `stock_id`, `year`, `quarter`, `revenue`, `cogs`, `net_profit`, `total_assets`, `eps`, `pe`, `pb`, `publication_status`, v.v.).
- **Xác thực:** Đọc lại file từ đĩa bằng `pd.read_parquet` kiểm tra độ khớp cấu trúc trước khi phát lệnh xóa.

---

### 3. Bảng phân tích chi tiết nguồn gốc của 17 dòng

| # | Mã CP | Năm | Quý | ID DB | Doanh thu cũ | LNST cũ | Có trong Vietcap API? | Có PDF trong `Stock_universe`? | Tên file PDF gốc (nếu có) | Đánh giá bản chất |
|:---:|:---:|:---:|:---:|---:|---:|---:|:---:|:---:|:---|:---|
| 1 | **KDH** | 2023 | Q1 | 3349 | 425.31 | 201.07 | Có (`True`) | **Có** (`True`) | `KDH_Q1_2023.pdf` | Khoảng trống ngoài dataset 1.226 kỳ |
| 2 | **KDH** | 2023 | Q3 | 3351 | 616.40 | 210.09 | Có (`True`) | **Có** (`True`) | `KDH_Q3_2023.pdf` | Khoảng trống ngoài dataset 1.226 kỳ |
| 3 | **KDH** | 2024 | Q1 | 3353 | 333.96 | 63.96 | Có (`True`) | **Có** (`True`) | `KDH_Q1_2024.pdf` | Khoảng trống ngoài dataset 1.226 kỳ |
| 4 | **KDH** | 2024 | Q2 | 3354 | 644.54 | 280.16 | Có (`True`) | **Có** (`True`) | `KDH_Q2_2024.pdf` | Khoảng trống ngoài dataset 1.226 kỳ |
| 5 | **SSI** | 2025 | Q4 | 3204 | 3,601.76 | 819.69 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 6 | **SSI** | 2026 | Q1 | 10606 | 3,178.14 | 1,277.59 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 7 | **SSI** | 2026 | Q2 | 10607 | 3,318.62 | 1,231.88 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 8 | **VCI** | 2025 | Q4 | 7284 | 1,526.31 | 442.92 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 9 | **VCI** | 2026 | Q1 | 10660 | 1,406.48 | 340.73 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 10 | **VIB** | 2024 | Q3 | 7423 | 4,935.98 | 1,599.17 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock |
| 11 | **VND** | 2025 | Q3 | 7463 | 2,214.25 | 929.05 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 12 | **VND** | 2025 | Q4 | 7464 | 1,427.51 | 342.00 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 13 | **VND** | 2026 | Q1 | 10696 | 1,807.01 | 545.34 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 14 | **VND** | 2026 | Q2 | 10697 | 1,869.17 | 882.55 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 15 | **VPB** | 2025 | Q3 | 3287 | 20,137.56 | 7,363.74 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 16 | **VPB** | 2025 | Q4 | 3288 | 22,415.54 | 8,118.41 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |
| 17 | **VPB** | 2026 | Q1 | 10704 | 19,908.21 | 6,329.47 | Có (`True`) | Không (`False`) | *Không có* | Rác tàn dư vnstock (kỳ tương lai/ước tính) |

**Nhận định chuyên môn:**
1. Cả 17 dòng này đều **hoàn toàn không có trong dataset chuẩn `bctc_multimodal_dataset.parquet`** (1.226 kỳ).
2. Nhóm 4 kỳ của KDH là khoảng trống dữ liệu trong pipeline trích xuất PDF trước đây (có file PDF trong kho raw nhưng không đưa vào dataset multimodal).
3. Nhóm 13 kỳ còn lại là các bản ghi crawl vnstock cũ (nhiều kỳ 2025–2026 dự phóng) không có căn cứ PDF gốc, mang status `UNVERIFIED` và chứa các số liệu vnstock bịa (`eps, pe, pb, cogs`).
4. Việc xóa bỏ 17 dòng này là chuẩn tắc nhằm đưa bảng `financial_reports_quarterly` khớp chính xác 1:1 với dataset chuẩn 1.226 kỳ của rổ 48 cổ phiếu.

---

### 4. Thực thi câu lệnh DELETE trong Transaction
- **Script thực thi:** [delete_17_unverified_rows.py](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/Herdr_Orches/reports/delete_17_unverified_rows.py)
- **Câu lệnh SQL:**
  ```sql
  DELETE FROM public.financial_reports_quarterly
  WHERE (stock_id, year, quarter) IN (
      ('KDH', 2023, 1), ('KDH', 2023, 3), ('KDH', 2024, 1), ('KDH', 2024, 2),
      ('SSI', 2025, 4), ('SSI', 2026, 1), ('SSI', 2026, 2),
      ('VCI', 2025, 4), ('VCI', 2026, 1),
      ('VIB', 2024, 3),
      ('VND', 2025, 3), ('VND', 2025, 4), ('VND', 2026, 1), ('VND', 2026, 2),
      ('VPB', 2025, 3), ('VPB', 2025, 4), ('VPB', 2026, 1)
  )
  AND publication_status = 'UNVERIFIED';
  ```
- **Kiểm soát an toàn:** `assert cur.rowcount == 17`.
- **Kết quả trả về từ DB:** `cur.rowcount = 17` -> Transaction được `COMMIT`.

---

### 5. Xác thực sau khi xóa (Post-Delete Verification)
Truy vấn trực tiếp trên cơ sở dữ liệu `fin_cap`:
```sql
SELECT publication_status, count(*) 
FROM public.financial_reports_quarterly
WHERE stock_id = ANY(ARRAY['ACB', 'BID', ... 48 mã ...])
GROUP BY publication_status;
```
- **Kết quả:**
  * `API_SOURCED`: **1,226 dòng**
  * `UNVERIFIED`: **0 dòng**
  * Tổng số dòng của 48 mã: **1,226 dòng** (Khớp 100% với đặc tả pipeline).
  * 2.505 dòng của các mã ngoài 48 cổ phiếu: **Giữ nguyên không đổi**.

---

## PHẦN B: HIỆU CHỈNH 4 MÂU THUẪN TÀI LIỆU (PHASE 11)

Toàn bộ 4 điểm mâu thuẫn tài liệu do Worker 1 báo cáo trong `T01_cleanup_and_final_data.md` đã được hiệu chỉnh chính xác theo đúng cú pháp chuẩn:

### 1. Đường dẫn Scaler JSON
- **Tập tin:** `BCTC_Process/11_Feature_Engineering_FinSTAR/reports/phase7_package_v2_report.md`
- **Trước khi sửa (dòng 9):**  
  `Scaler fit trên train, lưu data/finstar_v2_tabular_scaler.json;`
- **Sau khi sửa:**  
  `Scaler fit trên train, lưu BCTC_Done/finstar/finstar_v2_tabular_scaler.json;`

### 2. Tiền tố đường dẫn script (`scripts/0*.py` -> `scripts/finstar/0*.py`)
Đã chuẩn hóa tiền tố thư mục cho các script nằm trong thư mục con `finstar/`:
1. `reports/bctc_feature_selection.md` (dòng 3):  
   `scripts/06_bctc_feature_selection.py` -> `scripts/finstar/06_bctc_feature_selection.py`
2. `reports/bctc_feature_selection_verified_only.md` (dòng 3):  
   `scripts/06_bctc_feature_selection.py` -> `scripts/finstar/06_bctc_feature_selection.py`
3. `reports/bctc_ocr_vs_api_reconciliation.md` (dòng 3):  
   `scripts/05d_bctc_api_features.py` -> `scripts/finstar/05d_bctc_api_features.py`
4. `reports/phase7_package_v2_report.md` (dòng 3):  
   `scripts/07_package_v2.py` -> `scripts/finstar/07_package_v2.py`

### 3. Số lượng script lõi trong tài liệu tổng kết
- **Tập tin:** `BCTC_Process/11_Feature_Engineering_FinSTAR/CLEANUP_AND_DB_SYNC_2026_10_15.md`
- **Trước khi sửa (dòng 12):**  
  `| scripts/ | Còn 15 script lõi + finstar/.`
- **Sau khi sửa:**  
  `| scripts/ | Còn 14 script lõi + finstar/.` (Khớp đúng 14 file script Python trực tiếp ngoài thư mục `scripts/`).

### 4. Chuẩn hóa các tham chiếu thư mục cũ `Ground_truth/`
Đã cập nhật toàn bộ các tham chiếu đường dẫn cũ về đúng vị trí cấu trúc mới:
1. `reports/phase1_labels_audit_report.md` (dòng 3):  
   Trỏ về `BCTC_Crawler\BCTC_Done\finstar\01_labels_skeleton.parquet`
2. `reports/phase3_explanations_audit_report.md` (dòng 3):  
   Trỏ về `BCTC_Crawler\BCTC_Done\finstar\03_groundtruth_explanations.parquet`
3. `phases_ground_truth/Phase_1_Skeleton_and_Labeling.md` (dòng 54):  
   Trỏ về `BCTC_Done/finstar/01_labels_skeleton.parquet`
4. `phases_ground_truth/Phase_2_Multimodal_PIT_Alignment.md` (dòng 59):  
   Trỏ về `BCTC_Done/finstar/02_multimodal_features.parquet`
5. `phases_ground_truth/Phase_3_XAI_Evidence_Explanation_Synthesis.md` (dòng 80):  
   Trỏ về `BCTC_Done/finstar/03_groundtruth_explanations.parquet`
6. `phases_ground_truth/Phase_4_Packaging_Validation_and_Quality_Audit.md` (dòng 55-57):  
   Trỏ về `BCTC_Done/finstar/finstar_train_ready_v1.parquet`, `BCTC_Process/11_Feature_Engineering_FinSTAR/reports/acceptance_audit_report.md` và `scripts/finstar/dataset_loader.py`
7. `phases_ground_truth/README_ground_truth.md` (dòng 4, 15):  
   Cập nhật thư mục làm việc và cấu trúc thư mục thành `finstar/ (trước đây là thư mục Ground_truth)`.
8. `CLEANUP_AND_DB_SYNC_2026_10_15.md` (dòng 9):  
   Cập nhật thành `Xóa thư mục cũ Ground_truth`.

---

## KẾT QUẢ KIỂM CHỨNG GREP CHUỖI CŨ TRONG PHASE 11

Đã chạy kiểm tra hồi quy bằng script quét đệ quy toàn bộ thư mục `BC\BCTC_Process\11_Feature_Engineering_FinSTAR`:
```python
targets = ['data/finstar_v2_tabular_scaler.json', 'scripts/0', 'Ground_truth/', '15 script lõi']
```
- **Kết quả trả về:**
  ```text
  SUCCESS: Grep chieu cu trong phase 11: 0 (MATCHES: 0)
  ```
- **Kết luận:** Toàn bộ chuỗi cũ lỗi thời đã được loại bỏ 100%, không còn vết mâu thuẫn tài liệu nào.

---

## TỔNG KẾT & TRẠNG THÁI TASK T04
- [x] Đã kiểm tra FK trước khi xóa (PASS).
- [x] Đã backup 17 dòng ra `db_unverified_17_20261015T122432Z.parquet` (PASS).
- [x] Đã phân tích bản chất từng dòng (PASS).
- [x] Đã DELETE 17 dòng an toàn trong transaction, assert rowcount = 17 (PASS).
- [x] Bảng `financial_reports_quarterly` của 48 mã đạt đúng 1.226 dòng, 0 UNVERIFIED (PASS).
- [x] Đã sửa 4 mâu thuẫn tài liệu và xác nhận grep = 0 (PASS).
- **Trạng thái đề xuất:** Chuyển T04 sang **`REVIEW`**.
