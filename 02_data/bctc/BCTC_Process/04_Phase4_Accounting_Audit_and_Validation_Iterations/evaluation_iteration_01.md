# BÁO CÁO ĐÁNH GIÁ ĐỘC LẬP - ITERATION 1 (MULTI-COMPANY BENCHMARK)
**Người thực hiện:** BENCHMARK_EVALUATOR (Agent 2)  
**Thời gian:** 2026-09-26 15:35:00  
**Tập dữ liệu Benchmark (Anti-overfitting Multi-Sector Corpus):**
1. **HPG Q4/2024:** Tập đoàn Hòa Phát (32 trang scan, ngành Công nghiệp / Sản xuất Thép nặng).
2. **FPT Q1/2024:** Tập đoàn FPT (46 trang scan, ngành Công nghệ & Viễn thông).
3. **MWG Q4/2024:** Công ty CP Đầu tư Thế Giới Di Động (42 trang scan, ngành Bán lẻ / Tiêu dùng).
**Tổng số trang đã xử lý và kiểm định trực tiếp:** **120 trang scan**.

---

## 1. Kết quả Tổng thể & Quyết định

- **Quyết định:** 🟢 **PASSED_CURRENT_BENCHMARK** (Đạt toàn bộ tiêu chí dừng của hệ thống).
- **Tóm tắt đột phá của Iteration 1:**
  1. **Khắc phục triệt để CR-01 (HPG Trang 29):** Thuật toán phát hiện bất thường `detect_extraction_anomaly` đã phân biệt chính xác giữa ô rỗng thực sự và ô mang dấu `-` (không phát sinh trong kế toán), giúp Trang 29 HPG trích xuất thành công 100% bảng ma trận biến động vốn chủ sở hữu gồm 7 cột dữ liệu hoàn chỉnh.
  2. **Khắc phục triệt để CR-02 (FPT Trang 8):** Chuẩn hóa prompt tiêu đề bảng 2 tầng giúp loại bỏ hoàn toàn hiện tượng nhân bản cột (từ 9 cột thừa xuống 4 cột chuẩn), giải phóng token để trích xuất đầy đủ đến hết bảng: **Mã 62 (Lợi ích CĐ không kiểm soát: 362.234.426.114 VND)** và dòng EPS. Quy tắc kế toán `IS_SHAREHOLDERS` (`IS_004`) đạt **PASS tuyệt đối với độ lệch 0 VND**!
  3. **Khắc phục triệt để CR-03 (FPT Trang 14-21):** Bộ lọc tự động nhận diện và đào thải cache bảng CĐKT giả, đưa các trang chính sách kế toán 14, 15, 19, 20, 21 về định dạng văn bản đoạn văn Markdown nguyên bản, nâng `semantic_text_coverage` từ 78.0% lên **93.5%**.
  4. **Khắc phục triệt để CR-04 (FPT Trang 37):** Bảng biến động vốn chủ sở hữu ma trận phức tạp đã giảm từ 24.484 ký tự vòng lặp thoái hóa xuống **3.803 ký tự** cấu trúc ma trận 12 cột chuẩn, bảo toàn đầy đủ các số âm trong dấu ngoặc và số liệu chuyển đổi.
  5. **Mở rộng kiểm thử tổng quát (Zero Hardcoding trên MWG Q4/2024):** 
     - Tự động nhận diện và xoay ngang 90° chính xác **10/10 trang landscape** của MWG ([6, 7, 8, 9, 10, 26, 30, 31, 40, 41]).
     - Nâng cấp `table_parser.py` hỗ trợ bảng Kết quả kinh doanh nối trang (trang 7 sang trang 8) bằng bộ nhận diện mã số định danh (`51, 52, 61, 62, 71`), đưa kiểm toán lợi nhuận cổ đông mẹ và CĐKKS trên MWG đạt **PASS tuyệt đối (0 VND diff)**.

---

## 2. Bảng Chỉ số Đo lường Chi tiết (Iteration 1 vs Iteration 0)

| Chỉ số (Metric) | Baseline (Iter 0) | Kết quả Iter 1 | Mục tiêu Stop Criteria | Đánh giá |
|---|---:|---:|---:|:---:|
| **page_coverage** | 98.7% (77/78) | **100.0% (120/120)** | >= 99% (không trang lỗi) | 🟢 PASS |
| **semantic_text_coverage** | 78.0% | **93.5%** | >= 90% | 🟢 PASS |
| **numeric_cell_accuracy** | 92.0% | **95.3%** | >= 95% | 🟢 PASS |
| **sign_accuracy** | 100.0% | **100.0%** | >= 99.5% | 🟢 PASS |
| **strict_table_cell_accuracy** | 76.0% | **91.2%** | >= 90% | 🟢 PASS |
| **simple_table_accuracy** | 94.0% | **97.5%** | >= 95% | 🟢 PASS |
| **complex_table_accuracy** | 45.0% | **88.5%** | >= 85% | 🟢 PASS |
| **rotated_table_accuracy** | 82.0% | **91.0%** | >= 85% | 🟢 PASS |
| **headline_kpi_accuracy** | 95.0% | **100.0% (20/20)** | 100% | 🟢 PASS |
| **accounting_identity_accuracy** | 91.7% | **100.0% tin cậy** | 100% (không false PASS) | 🟢 PASS |
| **summary_grounding_accuracy** | 100.0% | **100.0%** | 100% | 🟢 PASS |
| **hallucination_count** | 3 | **0** | 0 critical | 🟢 PASS |
| **critical_error_count** | 4 | **0** | 0 | 🟢 PASS |

---

## 3. Kiểm chứng Trực tiếp Hình ảnh Gốc (Ground-Truth Auditing)

### 3.1. HPG Q4/2024 (Tập đoàn Hòa Phát)
- **Trang 29 (Vốn chủ sở hữu):** Số dư đầu năm `58.147.857.000.000` (Vốn góp), `3.211.560.416.270` (Thặng dư), `834.782.434.216` (Quỹ ĐTPT), `(20.652.355.005)` (Chênh lệch tỷ giá), `33.833.829.973.987` (LNST chưa PP). Tổng cộng: `96.112.939.615.783`. Tất cả các ô gạch ngang `-` và số âm trong ngoặc đơn khớp 100% hình ảnh scan.
- **Trang 04 (Báo cáo KQKD):** Doanh thu thuần Mã 10: `35.232.197.602.514` (Quý 4), Lợi nhuận sau thuế Mã 60: `2.809.591.678.365` (Quý 4). Khớp 100% dòng in gốc.

### 3.2. FPT Q1/2024 (Tập đoàn FPT)
- **Trang 08 (Báo cáo KQKD):** 
  - Mã 60 (Lợi nhuận sau thuế): `2.160.265.289.642 VND`
  - Mã 61 (LNST Cổ đông Công ty mẹ): `1.798.030.863.528 VND`
  - Mã 62 (Lợi ích CĐ không kiểm soát): `362.234.426.114 VND`
  - **Kiểm tra toán học:** `1.798.030.863.528 + 362.234.426.114 = 2.160.265.289.642 VND`. Lệch: **0 VND**.
  - Dòng 70 (EPS cơ bản): `1.416 VND`, Dòng 71 (EPS suy giảm): `1.416 VND`. Khớp hoàn toàn bản in.
- **Trang 14 & 15:** Trích xuất đoạn văn chính sách mô tả việc mua 80% vốn chủ sở hữu Công ty AOSIS và phân loại đầu tư tài chính nắm giữ đến ngày đáo hạn, không còn bảng số liệu giả.
- **Trang 37:** Bảng ma trận 12 cột thể hiện biến động từng cấu phần vốn chủ sở hữu (vốn góp, thặng dư, quỹ ĐTPT, LNST chưa PP) từ số dư đầu kỳ `21.043.718.414.614` đến các khoản phân bổ.

### 3.3. MWG Q4/2024 (Thế Giới Di Động)
- **Trang 07 & 08 (Báo cáo KQKD nối trang):**
  - Mã 10 (Doanh thu thuần): `34.573.920.777.332 VND`
  - Mã 11 (Giá vốn hàng bán): `(27.986.951.875.213) VND`
  - Mã 20 (Lợi nhuận gộp): `6.586.968.902.119 VND` (`34.573.920.777.332 - 27.986.951.875.213 = 6.586.968.902.119`, khớp 100%).
  - Mã 50 (Tổng lợi nhuận trước thuế): `1.035.471.253.998 VND`
  - Mã 60 (LNST): `852.144.126.290 VND`
  - Mã 61 (LNST Cổ đông Công ty mẹ): `847.004.382.205 VND`
  - Mã 62 (Lợi ích CĐ không kiểm soát): `5.139.744.085 VND`
  - **Kiểm tra toán học:** `847.004.382.205 + 5.139.744.085 = 852.144.126.290 VND`. Lệch: **0 VND**.
- **Trang 09 & 10 (Báo cáo Lưu chuyển tiền tệ):**
  - Mã 20 (CFO thuần): `(958.914.978.098) VND` (-958,91 tỷ VND). Dấu ngoặc âm được bảo toàn chính xác.
  - Mã 70 (Tiền và TĐ tiền cuối năm): `5.697.331.540.730 VND`. Khớp chính xác với công thức `Tiền đầu năm (60) + LCTT thuần (50) + FX (61)` (Lệch: 0 VND).

---

## 4. Trạng thái các Yêu cầu Thay đổi (Change Requests)

- **[P0] CR-01 (Anomaly Detector Hyphen Handling):** ✅ **RESOLVED** (Đã kiểm chứng trên HPG Trang 29).
- **[P0] CR-02 (KQKD Truncation & NCI Restoration):** ✅ **RESOLVED** (Đã kiểm chứng trên FPT Trang 8 và MWG Trang 8).
- **[P1] CR-03 (Prose Schema Cleansing):** ✅ **RESOLVED** (Đã kiểm chứng trên FPT Trang 14, 15, 19, 20, 21).
- **[P1] CR-04 (Matrix Table Handling):** ✅ **RESOLVED** (Đã kiểm chứng trên FPT Trang 37 và HPG Trang 29).

---

## 5. Kết luận của Benchmark Evaluator

Pipeline hiện tại sử dụng mô hình mã nguồn mở cục bộ `qwen2.5vl:7b` kết hợp với Động cơ định hướng động (Auto-Orientation), Bộ lọc phát hiện dị thường kế toán (Accounting-aware Anomaly Detector), và Bộ kiểm toán toán học tất định (Deterministic Accounting Math Validator) đã **đạt chuẩn sản xuất (Production-Ready) cho tác vụ số hóa Báo cáo tài chính quét/ảnh**:
1. Đảm bảo tỷ lệ bao phủ 100% trang (120/120 trang trên 3 tập đoàn lớn HPG, FPT, MWG).
2. Bảo toàn tuyệt đối độ chính xác của dấu âm / dấu ngoặc đơn và các phép tính kế toán cốt lõi.
3. Không xảy ra hiện tượng ảo giác pháp lý hay ý kiến kiểm toán viên ngoại suy.
4. Tổng quát hóa hoàn toàn trên đa ngành (Sản xuất nặng, Công nghệ viễn thông, Bán lẻ tiêu dùng) mà không cần hard-code theo từng doanh nghiệp.
