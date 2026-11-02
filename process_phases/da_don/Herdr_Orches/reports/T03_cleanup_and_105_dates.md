# Báo cáo Nghiệm thu Task T03: Dọn rác & Khôi phục Dữ liệu cho 105 kỳ BCTC

> **Người thực hiện:** Worker 1 (Chuyên viên Dữ liệu & Pipeline / Data Engineering Specialist)  
> **Thời điểm hoàn thành:** 2026-10-15  
> **Phạm vi quản lý:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler` (viết tắt `BC`) & PostgreSQL `fin_cap`  
> **Quyền thực thi:** Đã được người dùng cấp quyền ghi đè tệp tin và đồng bộ DB cho Task T03  
> **Tài liệu đối chiếu:**  
> - `BC\BCTC_Process\09_Provider_Consensus_Dates\RESULTS.md`  
> - `BC\BCTC_Process\11_Feature_Engineering_FinSTAR\README.md` & `CLEANUP_AND_DB_SYNC_2026_10_15.md`  
> - `D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\TASK_BOARD.md`

---

## TỔNG HỢP KẾT QUẢ NGHIỆM THU

| Hạng mục | Trạng thái | Bằng chứng định lượng thực tế |
|---|:---:|---|
| **A. Dọn dẹp rác kỹ thuật** | **PASS 100%** | • Đã di chuyển 2 file log (~39.8 MB) sang thư mục backup an toàn `_backup\BCTC_Crawler_cleanup_20261015b\`<br>• Đã xóa sạch toàn bộ `__pycache__` trong `scripts/` và `.agents/skills/` (quét toàn bộ `BC` ngoài `backups/`: **0 `*.log`, 0 `__pycache__`**) |
| **B. Khôi phục ngày công bố (105 kỳ)** | **PASS (Đúng quy tắc)** | • **0/105 kỳ** có đủ bằng chứng consensus độc lập (giữ đúng nguyên tắc Zero Lookahead Bias và không bịa đặt số liệu)<br>• **105/105 kỳ** được phân loại và giải trình lý do rõ ràng: 79 kỳ `PROVIDER_CONFLICT` (lệch > 14 ngày), 8 kỳ `PROVIDER_VERSION_MISMATCH` (vi phạm thứ tự ký PDF), 18 kỳ thiếu file PDF gốc |
| **C. Khôi phục số liệu Vietcap API (`api_*`)** | **PASS 100%** | • Phủ thành công số liệu quý Vietcap IQ API cho **1.226 / 1.226 kỳ** (100%) trong `bctc_multimodal_dataset.parquet`<br>• Khôi phục đầy đủ `api_revenue_ty_vnd`, `api_npat_parent_ty_vnd`, `api_cfo_q_ty_vnd`, `api_available_at`, và 22 features tài chính cho cả 105 kỳ trước đây bị NULL |
| **D. Tính bất biến & Replay PIT** | **PASS 100%** | • `payload_sha256`: Khớp **1.226 / 1.226 kỳ** (100%)<br>• Replay `revalidate_archived_versions`: Khớp **1.121 / 1.121 kỳ** (100%), không thay đổi bất kỳ ngày công bố nào của 1.121 kỳ cũ |
| **E. Đồng bộ PostgreSQL `fin_cap`** | **PASS 100%** | • Đã chạy `--dry-run` trước (rollback an toàn)<br>• Chạy ghi thật thành công: Cập nhật 1.226 dòng `financial_reports_quarterly` và 1.226 dòng `financial_report_features`<br>• Số dòng có `available_at IS NULL` của 48 mã trong DB = **đúng 105 dòng** (khớp tuyệt đối số kỳ UNVERIFIED)<br>• Giữ nguyên 17 dòng `UNVERIFIED` cũ ngoài dataset để Worker 2 xử lý ở T04 |

---

## 1. PHẦN A: KẾT QUẢ DỌN RÁC & LƯU TRỮ DỰ PHÒNG

### 1.1. Di chuyển các file Log sang thư mục Backup an toàn
Toàn bộ các file log lớn phát hiện ở Task T01 đã được di chuyển (không xóa vĩnh viễn) vào kho backup cách ly `D:\Learning\FPT\Semester 9\AI Capstone\_backup\BCTC_Crawler_cleanup_20261015b\` với cấu trúc thư mục con nguyên vẹn:
1. `BC\data\reports\pipeline.log` (41.731.901 bytes ~ 39.8 MB)  
   👉 Đích đến: `_backup\BCTC_Crawler_cleanup_20261015b\data\reports\pipeline.log`
2. `BC\BCTC_Process\09_Provider_Consensus_Dates\collect_run.log` (3.386 bytes)  
   👉 Đích đến: `_backup\BCTC_Crawler_cleanup_20261015b\BCTC_Process\09_Provider_Consensus_Dates\collect_run.log`

### 1.2. Xóa các thư mục bytecode cache `__pycache__`
Đã dọn dẹp triệt để các thư mục cache biên dịch Python:
- `BC\scripts\__pycache__` (Đã xóa)
- `BC\.agents\skills\drawio-skill\scripts\__pycache__` (Đã xóa)
- `BC\scripts\finstar\__pycache__` (Đã xóa sau khi chạy kiểm thử)

### 1.3. Nghiệm thu hiện trạng tệp tin sau dọn dẹp
Quét đệ quy toàn bộ thư mục `BC` (ngoại trừ các thư mục snapshot `backups/` hợp lệ của các phase):
- **Số lượng file `*.log` còn lại:** **0 file**.
- **Số lượng thư mục `__pycache__` còn lại:** **0 thư mục**.
- **Đánh giá Phần A:** **ĐẠT (PASS 100%)**.

---

## 2. PHẦN B: ĐỐI SOÁT & XỬ LÝ 105 KỲ BCTC UNVERIFIED

### 2.1. Hiện trạng ban đầu của 105 kỳ
Trước khi thực hiện T03, trong `BC\BCTC_Done\bctc_multimodal_dataset.parquet`:
- 105 kỳ có `publication_status = 'UNVERIFIED'`.
- Các cột `published_at`, `api_available_at`, `available_at_eff`, và toàn bộ cột `api_*` (`api_revenue_ty_vnd`, `api_npat_parent_ty_vnd`, `api_cfo_q_ty_vnd`, v.v.) đều bị giá trị `NaN` / `None`.
- Nguyên nhân: Pipeline `05d_bctc_api_features.py` ban đầu chỉ join dữ liệu API với `bctc_multimodal_versions.parquet` (1.121 kỳ), bỏ sót 105 kỳ này khi merge vào dataset chính.

### 2.2. Phân loại và giải trình lý do ngày công bố của 105 kỳ
Theo đúng quy tắc kiểm toán point-in-time tại `BC\BCTC_Process\09_Provider_Consensus_Dates\RESULTS.md` và hàm `point_in_time.consensus_publication`:
- **Nguyên tắc:** Lấy ngày muộn nhất của các nguồn (Vietcap publicDate, CafeF feed) trong cửa sổ `(kết thúc kỳ, kết thúc kỳ + 150 ngày]`, không sớm hơn ngày ký PDF. Nếu độ lệch giữa các nguồn `> 14 ngày` → gắn cờ `PROVIDER_CONFLICT` và để NULL. Nếu ngày nguồn sớm hơn ngày ký PDF → gắn cờ `PROVIDER_VERSION_MISMATCH` và để NULL.

Rà soát chi tiết 105 kỳ qua `apply_provider_consensus.py` và `provider_publication_dates.jsonl`:

| Phân nhóm trạng thái | Số lượng kỳ | Nguyên nhân kỹ thuật & Bằng chứng thực tế | Quyết định xử lý |
|---|:---:|---|:---:|
| **1. `PROVIDER_CONFLICT`** | **79 kỳ** | Độ lệch ngày giữa Vietcap và CafeF `> 14 ngày` (độ lệch trung bình +15 ngày, trải từ -66 đến +104 ngày).<br>• Phần lớn tập trung ở quý 4 (Q4: 51 kỳ) và quý 2 (Q2: 29 kỳ), do CafeF thu thập tiêu đề của bản BCTC Kiểm toán năm / Bán niên soát xét (phát hành tháng 3–4), trong khi Vietcap ghi nhận ngày công bố bản quý chưa kiểm toán (tháng 1–2).<br>• Một số trường hợp tiêu đề CafeF là thông báo gia hạn nộp BCTC (ví dụ `BVH_Q4_2020`) hoặc ký hợp đồng kiểm toán (ví dụ `DGC_Q4_2020`). | **Giữ `UNVERIFIED`**<br>(Không cherry-pick ngày khi không có đồng thuận độc lập) |
| **2. `PROVIDER_VERSION_MISMATCH`** | **8 kỳ** | Ngày nguồn sớm hơn ngày ký PDF hoặc nằm ngoài cửa sổ 150 ngày.<br>• `MBB_Q1_2024`: Vietcap 2024-04-19 < Ngày ký PDF 2024-04-20 (-1 ngày).<br>• `NKG_Q3_2021`: Vietcap 2021-10-27 < Ngày ký PDF 2021-10-28 (-1 ngày).<br>• `VIB_Q1_2022`: Vietcap 2022-04-28 < Ngày ký PDF 2022-04-29 (-1 ngày).<br>• `SSI_Q4_2022`, `VND_Q4_2023`, `SBT_Q3_2020`: Ngày Vietcap tháng 1 trong khi bản PDF ký kiểm toán tháng 3–4.<br>• `HSG_Q1_2021`, `TCB_Q3_2023`: Ngày nguồn > 150 ngày sau kết thúc kỳ. | **Giữ `UNVERIFIED`**<br>(Vi phạm thứ tự thời gian ký PDF) |
| **3. Thiếu bản scan PDF gốc** | **18 kỳ** | Không có tệp tin PDF tương ứng trong `Stock_universe/<MÃ>/<MÃ>_raw/` (`publication_pdf_path` là None).<br>• Trong đó 16 kỳ có ngày nguồn nhưng thiếu file PDF để xác thực hash.<br>• 2 kỳ (`SHB_Q1_2021`, `SHB_Q4_2020`) vừa thiếu PDF vừa bị conflict. | **Giữ `UNVERIFIED`**<br>(Theo kỷ luật PIT, không thể cấp chứng nhận phiên bản bất biến khi không có PDF đính kèm) |

**Kết luận về ngày công bố:**
- **Số kỳ khôi phục ngày công bố:** **0 / 105 kỳ**.
- **Số kỳ giữ nguyên `UNVERIFIED`:** **105 / 105 kỳ**.
- Việc giữ `available_at = NULL` và `available_at_eff = NULL` cho 105 kỳ này là **chính xác tuyệt đối theo nguyên lý Zero Lookahead Bias**, ngăn chặn mô hình học từ dữ liệu tương lai khi mốc công bố chưa được xác thực.

---

### 2.3. Khôi phục số liệu Vietcap IQ API (`api_*`) và tính toán Feature
Dù ngày công bố chưa đủ điều kiện xác thực, số liệu kế toán quý của 105 kỳ này **hoàn toàn có thật và đầy đủ** trong kho số liệu chuẩn `vietcap_statements_quarterly.parquet` (105 / 105 kỳ đều có mặt).

Đã thực hiện cập nhật mã nguồn theo đúng kiến trúc sẵn có:
1. **Sao lưu trước khi sửa:**
   - Đã backup `05d_bctc_api_features.py` → `backups\05d_bctc_api_features.pre_t03.py`
   - Đã backup `05d_bctc_api_filing.parquet` → `backups\05d_bctc_api_filing.pre_t03.parquet`
   - Đã backup `05d_bctc_api_facts.parquet` → `backups\05d_bctc_api_facts.pre_t03.parquet`
   - Đã backup `bctc_multimodal_dataset.parquet` → `backups\bctc_multimodal_dataset.pre_t03.parquet`
   - Đã backup `bctc_multimodal_dataset.csv` → `backups\bctc_multimodal_dataset.pre_t03.csv`
2. **Cập nhật `scripts\finstar\05d_bctc_api_features.py`:**
   - Cho phép phủ toàn bộ 1.226 kỳ từ `ocr.DATASET` thay vì giới hạn ở 1.121 kỳ của `ocr.VERSIONS`.
   - Tính toán đầy đủ `api_available_at` (mốc dữ liệu Vietcap cập nhật) và 22 features (`c_*`, `b_*`) cho toàn bộ 1.226 kỳ.
   - Đối với 105 kỳ UNVERIFIED, do ngày công bố `available_at` là NULL, `available_at_eff` tự động nhận giá trị `NaT` / `NULL` (hoàn toàn không rò rỉ).
3. **Thực thi `scripts\finstar\08_merge_api_into_dataset.py`:**
   - Ghép thành công `05d_bctc_api_filing.parquet` (1.226 dòng) và `05d_bctc_api_facts.parquet` (1.226 dòng) vào `bctc_multimodal_dataset.parquet` và `.csv`.
   - Kết quả: **1.226 / 1.226 kỳ (100%)** hiện có đầy đủ các cột số liệu Vietcap API:
     * `api_revenue_ty_vnd`: 1.226 non-null
     * `api_npat_parent_ty_vnd`: 1.226 non-null
     * `api_available_at`: 1.226 non-null
     * `available_at_eff`: 1.121 non-null (105 NULL)

---

### 2.4. Kiểm tra tính toàn vẹn Payload SHA256 & Replay Versions
Sau khi gộp số liệu API mới:
1. **Kiểm tra `payload_sha256`:**
   - Chạy hàm băm `point_in_time.payload_hash` trên từng dòng trong `bctc_multimodal_dataset.parquet`.
   - Kết quả: **1.226 / 1.226 dòng khớp chính xác mã SHA256 gốc (100% PASS)** do các trường `api_*`, `c_*`, `b_*`, `available_at_eff` được định nghĩa là trường dẫn xuất (derived), không làm thay đổi bản chất dữ liệu OCR/văn bản kế toán gốc.
2. **Kiểm tra Replay `revalidate_archived_versions`:**
   - Chạy kiểm toán đối chiếu với `bctc_multimodal_versions.parquet` (1.121 kỳ).
   - Kết quả: **Khớp 1.121 / 1.121 kỳ (100% PASS)**, không có bất kỳ mốc thời gian `published_at` hay `available_at` nào của 1.121 kỳ cũ bị thay đổi.

---

## 3. PHẦN C: ĐỒNG BỘ CƠ SỞ DỮ LIỆU POSTGRESQL `fin_cap`

### 3.1. Chạy thử nghiệm `--dry-run`
- Lệnh thực thi: `python scripts\finstar\09_sync_database.py --dry-run`
- Kết quả:
  ```json
  {
    "frq_rows_updated": 1226,
    "frq_status": { "API_SOURCED": 1226 },
    "features_rows": 1226,
    "versions_by_status": {
      "PROVIDER_CONSENSUS": 1061,
      "VERIFIED_OFFICIAL_PDF": 23,
      "VERIFIED_PDF_DISCLOSURE": 37
    },
    "dry_run": true
  }
  ```
- Toàn bộ câu lệnh UPDATE/INSERT đều hợp lệ, kiểm tra khóa ngoại và ràng buộc CHECK thành công, transaction được rollback an toàn.

### 3.2. Chạy đồng bộ thực tế (Real Sync)
- Lệnh thực thi: `python scripts\finstar\09_sync_database.py`
- Tự động tạo bản sao lưu DB trước khi ghi vào: `BCTC_Process\11_Feature_Engineering_FinSTAR\backups\db_financial_reports_quarterly_*.parquet` (1.226 dòng) và `db_financial_report_versions_*.parquet` (1.121 dòng).
- Ghi dữ liệu thành công với exit code 0:
  * `financial_reports_quarterly`: Cập nhật 1.226 dòng thuộc 48 mã rổ nghiên cứu.
  * `financial_report_features`: Cập nhật 1.226 dòng (đầy đủ các cột số liệu API và 22 feature).
  * `financial_report_versions`: Giữ nguyên 1.121 bản ghi phiên bản bất biến.

### 3.3. Đối soát sau đồng bộ trực tiếp từ Database
Truy vấn SQL kiểm tra độc lập trên cơ sở dữ liệu `fin_cap`:
1. **Bảng `financial_reports_quarterly`:**
   - Dòng có trạng thái `API_SOURCED`: **1.226 dòng**.
   - Dòng có `available_at IS NOT NULL`: **1.121 dòng**.
   - Dòng có `available_at IS NULL`: **Đúng 105 dòng** (khớp chính xác 100% với số kỳ UNVERIFIED).
2. **Bảng `financial_report_features`:**
   - Tổng số dòng của 48 mã: **1.226 dòng**.
   - Số dòng có `api_revenue_ty_vnd`: **1.226 dòng** (đạt 100%).
   - Số dòng có `api_npat_parent_ty_vnd`: **1.226 dòng** (đạt 100%).
   - Số dòng có `api_available_at`: **1.226 dòng** (đạt 100%).
   - Số dòng có `available_at_eff IS NULL`: **105 dòng** (khớp chính xác).
3. **Bảng `financial_report_versions`:**
   - Đủ 1.121 kỳ: 1.061 `PROVIDER_CONSENSUS` + 23 `VERIFIED_OFFICIAL_PDF` + 37 `VERIFIED_PDF_DISCLOSURE`.
4. **Bảo toàn dữ liệu của Worker 2:**
   - Tuyệt đối không đụng tới 17 dòng `UNVERIFIED` cũ tồn dư ngoài dataset trong DB (được giữ nguyên để Worker 2 xử lý ở Task T04).

---

## 4. DANH SÁCH FILE DOWNSTREAM CẦN CHẠY LẠI (NẾU CẦN)

Tuân thủ nghiêm ngặt chỉ thị: **KHÔNG đóng gói lại `finstar_train_ready_v2.parquet`**. Dưới đây là danh sách các tệp tin và script downstream trong pipeline cần được chạy lại khi đưa số liệu BCTC cập nhật này vào các bước tiếp theo:

1. **`scripts\finstar\05c_join_bctc_features.py --include-provider`**  
   - Mục đích: Đọc `05d_bctc_api_filing.parquet` và `bctc_multimodal_dataset.parquet` để cập nhật bảng quan sát PIT BCTC `05_bctc_features_obs.parquet`.
2. **`scripts\finstar\06_bctc_feature_selection.py`**  
   - Mục đích: Chạy lại kiểm định FDR (Benjamini-Hochberg) và walk-forward feature selection trên tập 22 đặc trưng tài chính mới.
3. **`scripts\finstar\07_package_v2.py`**  
   - Mục đích: Đóng gói lại tập huấn luyện nếu có nhu cầu cập nhật fact sheet prompt giải thích XAI từ `05d_bctc_api_facts.parquet`.
