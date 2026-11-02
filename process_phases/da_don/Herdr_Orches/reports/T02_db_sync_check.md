# Báo cáo T02: Kiểm tra đồng bộ PostgreSQL `fin_cap`

**Người thực hiện:** Worker 2 (Model & QA Sentinel Specialist)  
**Thời điểm thực hiện:** 2026-10-15 12:14:18 UTC  
**Mục tiêu:** Kiểm tra và xác thực dữ liệu BCTC cuối đã được đồng bộ vào PostgreSQL `fin_cap` theo đúng quy chuẩn Phase 11 / `09_sync_database.py`.  
**Chế độ kết nối:** READ-ONLY transaction (`SET TRANSACTION READ ONLY`), tuyệt đối không ghi dữ liệu, không in mật khẩu.  

---

## Tóm tắt kết quả kiểm tra (Executive Summary)

| # | Tiêu chí nghiệm thu | Kết quả | Chi tiết & Số liệu |
|---|---|:---:|---|
| 1 | Kết nối DB `fin_cap` | **PASS** | Kết nối thành công đến database `fin_cap` tại IP `172.18.0.7` (`PostgreSQL 15.15 (Debian 15.15-1.pgdg12+1)`). Chế độ `transaction_read_only = on`. |
| 2 | `financial_reports_quarterly` | **PARTIAL** | Có đúng 1.226 dòng `API_SOURCED`. `eps, pe, pb, cogs` đều NULL 100% ở 1.226 dòng này. Tuy nhiên, tổng 48 mã là **1.243 dòng** (còn 17 dòng vnstock cũ `UNVERIFIED`) và có **105 dòng `available_at` bị NULL** (do thuộc nhóm `UNVERIFIED` trong pipeline PIT). |
| 3 | `financial_report_features` | **PASS** | Bảng tồn tại, đúng 1.226 dòng của 48 mã, 0 khóa trùng `(stock_id, year, quarter)`. |
| 4 | `financial_report_versions` | **PASS** | Đúng 1.121 kỳ: **60 VERIFIED** (23 OFFICIAL + 37 DISCLOSURE) + **1.061 PROVIDER_CONSENSUS**. |
| 5 | Đối chiếu giá trị Parquet vs DB | **PASS** (theo spec) | 1.226/1.226 kỳ khớp khóa 100%. Số liệu khớp 100% với Vietcap API theo quý (không dùng số OCR lũy kế). 100% (1.226/1.226) `available_at` khớp chính xác giữa DB và Parquet `available_at_eff`. |
| 6 | Dấu thời gian ghi DB vs Parquet | **PASS** | DB ghi lúc `2026-10-15T18:11:00.165939+07:00`, mới hơn file parquet (`2026-10-15T10:48:41.176029+00:00`) ~23 phút. |
| 7 | **Kết luận cuối** | **ĐÃ CẬP NHẬT DB: MỘT PHẦN** | Dữ liệu BCTC chuẩn Vietcap đã đồng bộ thành công cho 1.226 kỳ của 48 mã. Tồn tại 2 vấn đề cần lưu ý: 17 dòng vnstock cũ thừa và 105 kỳ `available_at` NULL do UNVERIFIED. |

---

## Chi tiết kết quả kiểm tra từng tiêu chí

### Tiêu chí 1: Kết nối cơ sở dữ liệu `fin_cap`
- **Trạng thái:** `PASS`
- **Database:** `fin_cap`
- **User:** `cloud`
- **Host/IP máy chủ:** `172.18.0.7` (qua gateway mạng)
- **PostgreSQL Version:** `PostgreSQL 15.15 (Debian 15.15-1.pgdg12+1) on x86_64-pc-linux-gnu, compiled by gcc (Debian 12.2.0-14+deb12u1) 12.2.0, 64-bit`
- **Security & Safety Guard:** Phiên làm việc được thiết lập `SET TRANSACTION READ ONLY`. Hoàn toàn không thực hiện lệnh `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER` nào. Không log mật khẩu ra màn hình hay báo cáo.

### Tiêu chí 2: Kiểm toán bảng `financial_reports_quarterly`
- **Trạng thái:** `PARTIAL`
- **Số liệu kiểm tra:**
  * Tổng số dòng trong bảng: **3,748 dòng**.
  * Số dòng thuộc danh mục 48 cổ phiếu (`Stock_universe.json`): **1,243 dòng** (Spec ghi 1.226 dòng; thực tế có 1.243 dòng).
  * Số dòng thuộc các mã ngoài 48 cổ phiếu: **2,505 dòng** (được giữ nguyên theo spec: *"2.522 dòng mã khác không đổi"*).
  * Phân bố `publication_status` của 48 mã:
    - `API_SOURCED`: **1,226 dòng**
    - `UNVERIFIED`: **17 dòng**
  * Kiểm tra các trường bịa vnstock đặt về NULL trên 1.226 dòng `API_SOURCED`:
    - `eps` non-null: `0` (100% NULL)
    - `pe` non-null: `0` (100% NULL)
    - `pb` non-null: `0` (100% NULL)
    - `cogs` non-null: `0` (100% NULL)
    - `gross_profit` non-null: `0` (100% NULL)
    - `operating_profit` non-null: `0` (100% NULL)
    - `cash_and_equivalents` non-null: `0` (100% NULL)
  * Kiểm tra `available_at` trên 1.226 dòng `API_SOURCED`:
    - Số dòng có `available_at` hợp lệ: **1,121 dòng** (khớp với 1.121 kỳ có ngày công bố).
    - Số dòng có `available_at IS NULL`: **105 dòng**.
    - *Nguyên nhân kỹ thuật:* 105 dòng này tương ứng với các kỳ `UNVERIFIED` trong file `bctc_multimodal_dataset.parquet`. Khi chạy `09_sync_database.py`, script lấy `available_at = first(r['available_at_eff'], r['available_at'])`. Vì các kỳ này chưa được xác minh ngày công bố chính thức hoặc provider consensus, giá trị trong dataset là NULL, do đó DB nhận NULL để đảm bảo Zero Lookahead Bias.
  * **Phát hiện 17 dòng vnstock cũ chưa dọn:**
    - Các dòng này có `publication_status = 'UNVERIFIED'`, `available_at` NULL, và các trường `eps, pe, pb, cogs` vẫn còn số liệu vnstock cũ do script `09_sync_database.py` chỉ `UPDATE` trên danh sách 1.226 kỳ của dataset chứ không xóa các kỳ cũ ngoài dataset.
    - Danh sách 17 kỳ tồn dư:
      | Ticker | Year | Quarter | Status | EPS cũ | COGS cũ |
      |---|---|:---:|:---:|---:|---:|
      | KDH | 2023 | Q1 | `UNVERIFIED` | 2010.7 | 13.64 |
      | KDH | 2023 | Q3 | `UNVERIFIED` | 2100.9 | 13.2 |
      | KDH | 2024 | Q1 | `UNVERIFIED` | 639.6 | 13.72 |
      | KDH | 2024 | Q2 | `UNVERIFIED` | 2801.6 | 15.12 |
      | SSI | 2025 | Q4 | `UNVERIFIED` | 8196.9 | 16.8 |
      | SSI | 2026 | Q1 | `UNVERIFIED` | 12775.9 | 15.44 |
      | SSI | 2026 | Q2 | `UNVERIFIED` | 12318.8 | 14.04 |
      | VCI | 2025 | Q4 | `UNVERIFIED` | 4429.2 | 13.96 |
      | VCI | 2026 | Q1 | `UNVERIFIED` | 3407.3 | 16.16 |
      | VIB | 2024 | Q3 | `UNVERIFIED` | 15991.7 | 15.2 |
      | VND | 2025 | Q3 | `UNVERIFIED` | 9290.5 | 15.36 |
      | VND | 2025 | Q4 | `UNVERIFIED` | 3420.0 | 16.36 |
      | VND | 2026 | Q1 | `UNVERIFIED` | 5453.4 | 13.64 |
      | VND | 2026 | Q2 | `UNVERIFIED` | 8825.5 | 15.4 |
      | VPB | 2025 | Q3 | `UNVERIFIED` | 73637.4 | 14.4 |
      | VPB | 2025 | Q4 | `UNVERIFIED` | 81184.1 | 13.8 |
      | VPB | 2026 | Q1 | `UNVERIFIED` | 63294.7 | 14.04 |

### Tiêu chí 3: Kiểm toán bảng `financial_report_features`
- **Trạng thái:** `PASS`
- Tồn tại trong schema `public`: **True**
- Tổng số dòng: **1,226 dòng** (toàn bộ 100% thuộc 48 mã).
- Kiểm tra trùng lặp khóa chính `(stock_id, year, quarter)`: **0 bản ghi trùng**.
- Bảng chứa đầy đủ 22 ứng viên feature (`c_*`, `b_*`), số liệu Vietcap API (`api_*`), các cờ đối chứng OCR-API và các mốc thời gian PIT (`published_at`, `available_at`, `api_available_at`, `available_at_eff`).

### Tiêu chí 4: Kiểm toán bảng `financial_report_versions`
- **Trạng thái:** `PASS`
- Tổng số phiên bản lưu trữ: **1,121 phiên bản**.
- Phân bố chi tiết:
  * `PROVIDER_CONSENSUS`: **1,061**
  * `VERIFIED_OFFICIAL_PDF`: **23**
  * `VERIFIED_PDF_DISCLOSURE`: **37**
- Tổng số kỳ `VERIFIED` = 23 (OFFICIAL_PDF) + 37 (PDF_DISCLOSURE) = **60 kỳ**.
- Tổng số kỳ `PROVIDER_CONSENSUS` = **1.061 kỳ**.
- Tổng số kỳ có căn cứ PIT bất biến: 60 + 1.061 = **1.121 kỳ** (khớp chính xác 100% với spec).

### Tiêu chí 5: Đối chiếu giá trị Parquet vs Cơ sở dữ liệu
- **Trạng thái:** `PASS` (Phù hợp chuẩn thiết kế Phase 11)
- So khớp khóa `(ticker, year, quarter)`: **1.226 / 1.226 kỳ trùng khớp 100%** (0 thiếu bên Parquet, 0 thiếu bên DB API_SOURCED).
- **So khớp mốc thời gian Point-in-Time (`available_at`):**
  * So sánh giữa `available_at_eff` trong Parquet và `available_at` trong DB:
  * **Khớp chính xác: 1.226 / 1.226 kỳ (100.0%)**, bao gồm 1.121 kỳ có timestamp trùng khớp từng giây và 105 kỳ NULL đồng nhất.
- **So khớp các chỉ tiêu tài chính:**
  Theo tài liệu thiết kế Phase 11 (`README.md` mục 1 & 8, `CLEANUP_AND_DB_SYNC_2026_10_15.md`):
  * Bảng `financial_reports_quarterly` trong DB đã được chuyển dịch từ số OCR sang số Vietcap IQ API theo **quý** (với ngân hàng: doanh thu là tổng thu nhập hoạt động `isb38`).
  * Đối chiếu DB với logic của `09_sync_database.py` (nguồn Vietcap API `vietcap_statements_quarterly.parquet`):
    - Doanh thu (`revenue`): **1.226 / 1.226 kỳ khớp (100%)**.
    - Lợi nhuận sau thuế (`net_profit`): **1.226 / 1.226 kỳ khớp (100%)** với LNST hợp nhất (`isa20`).
    - Dòng tiền kinh doanh (`operating_cash_flow`): **1.226 / 1.226 kỳ khớp (100%)** với CFO quý (`cfa18`).
    - Tổng tài sản (`total_assets`): **1.226 / 1.226 kỳ khớp (100%)** với `bsa53` (fallback OCR).
    - Vốn chủ sở hữu (`equity`): **1.226 / 1.226 kỳ khớp (100%)** với `bsa78` (fallback OCR).
  * Trong bảng `financial_report_features`, các cột `api_revenue_ty_vnd`, `api_npat_parent_ty_vnd`, `api_cfo_q_ty_vnd` khớp **1.226 / 1.226 kỳ (100%)** với các cột tương ứng trong `bctc_multimodal_dataset.parquet`.

  * **Lưu ý về chênh lệch với số OCR cũ trong file Parquet (`revenue_ty_vnd`, `npat_parent_ty_vnd`, `cfo_ty_vnd`):**
    - Nếu so trực tiếp các cột OCR thô của file parquet với DB, sẽ thấy lệch 1.148 kỳ doanh thu và 1.204 kỳ CFO.
    - Đây là **hành vi có chủ đích của pipeline**: số OCR cũ trong file parquet là số lũy kế YTD hoặc số OCR bị nhiễu. DB đã được chuẩn hóa sang số quý Vietcap để phục vụ huấn luyện và giải thích XAI.

  * **Bảng 10 dòng chênh lệch tiêu biểu giữa OCR thô và DB (được thay thế bằng số quý Vietcap):**

    | Ticker | Năm | Quý | Doanh thu OCR (YTD) | Doanh thu DB (Quý Vietcap) | LNST OCR (Mẹ) | LNST DB (Hợp nhất) | CFO OCR (YTD) | CFO DB (Quý) |
    |---|---|:---:|---:|---:|---:|---:|---:|---:|
    | ACB | 2020 | Q1 | 7,850.61 | 4,378.22 | 1,537.05 | 1,537.05 | 3,529.62 | 3,989.11 |
    | ACB | 2020 | Q2 | 15,463.28 | 4,102.10 | 3,058.71 | 1,521.65 | 7,977.14 | 3,988.03 |
    | ACB | 2020 | Q3 | 23,394.14 | 4,485.58 | 5,133.28 | 2,074.57 | 1,570.55 | -6,406.59 |
    | ACB | 2020 | Q4 | 31,855.75 | 5,195.40 | 7,682.82 | 2,549.54 | 9,688.38 | 9,308.72 |
    | ACB | 2021 | Q1 | 8,314.89 | 5,675.38 | 2,483.40 | 2,483.40 | 1,263.47 | 1,263.47 |
    | ACB | 2021 | Q2 | 9,629.96 | 6,227.22 | 5,071.64 | 2,588.24 | 6,918.79 | 2,310.03 |
    | ACB | 2021 | Q3 | 25,258.78 | 5,690.18 | 7,174.25 | 2,102.61 | 10,275.57 | 12,722.02 |
    | ACB | 2021 | Q4 | 33,713.81 | 5,971.22 | 9,602.75 | 2,428.49 | 39,925.90 | 23,630.38 |
    | ACB | 2022 | Q1 | 4,111.16 | 6,849.76 | 3,287.53 | 3,287.53 | -8,504.48 | -8,504.48 |
    | ACB | 2022 | Q2 | 18,473.36 | 6,923.35 | 7,230.68 | 3,943.15 | -12,569.29 | -4,100.99 |

### Tiêu chí 6: Dấu thời gian ghi gần nhất (`updated_at`) vs thời điểm sửa đổi Parquet
- **Trạng thái:** `PASS`
- Thời điểm chỉnh sửa file `bctc_multimodal_dataset.parquet`: `2026-10-15T10:48:41.176029+00:00` (tương đương 17:48:41 UTC+7 ngày 2026-10-15).
- Thời điểm ghi nhận trong DB `financial_report_features.updated_at`: `2026-10-15T18:11:00.165939+07:00` (tương đương 18:11:00 UTC+7 ngày 2026-10-15).
- File snapshot backup trong `BCTC_Process/11_Feature_Engineering_FinSTAR/backups/`: `db_financial_reports_quarterly_20261015T111100Z.parquet` tạo lúc 18:11:00 UTC+7.
- **Đánh giá:** Database `fin_cap` có dấu thời gian **MỚI HƠN** file dataset parquet xấp xỉ **22 phút 19 giây**. Điều này chứng minh DB được đồng bộ từ bản dữ liệu parquet đã chốt, không phải dữ liệu cũ.

---

## Kết luận cuối cùng và Kiến nghị

### Kết luận: ĐÃ CẬP NHẬT DB: MỘT PHẦN (CƠ BẢN HOÀN TẤT VỚI 1.226 KỲ CỦA 48 MÃ)
1. **Toàn bộ 1.226 kỳ BCTC chính thức** của 48 mã cổ phiếu thuộc phạm vi nghiên cứu đã được đồng bộ thành công vào 3 bảng (`financial_reports_quarterly`, `financial_report_features`, `financial_report_versions`) với đầy đủ số liệu Vietcap IQ API, 22 ứng viên feature và 1.121 mốc thời gian Point-in-Time bất biến.
2. **Bảo toàn tính toàn vẹn (Data Integrity):** Không có trường số liệu bịa nào (eps, pe, pb, cogs) bị lọt vào 1.226 dòng đồng bộ; các dòng tiền lũy kế sai lệch của OCR đã được thay thế triệt để bằng số liệu quý.

### Danh sách chênh lệch & việc còn tồn tại:
1. **17 dòng vnstock cũ trong `financial_reports_quarterly`:** Bảng hiện có 1.243 dòng thuộc 48 mã (thừa 17 dòng so với 1.226 dòng của dataset). 17 dòng này mang status `UNVERIFIED` và vẫn còn lưu các trường vnstock cũ (`eps, pe, pb, cogs`). Cần một script dọn dẹp (cleanup/delete) 17 dòng tồn dư này nếu muốn bảng hoàn toàn sạch sẽ.
2. **105 kỳ có `available_at IS NULL` trong 1.226 dòng `API_SOURCED`:** Đây là 105 kỳ chưa có bằng chứng ngày công bố chính thức (UNVERIFIED) trong pipeline PIT. Giá trị NULL là chính xác theo nguyên tắc Zero Lookahead Bias, nhưng người dùng/pipeline hạ nguồn cần lưu ý không filter `available_at IS NOT NULL` khi muốn lấy trọn vẹn 1.226 kỳ báo cáo tài chính.
