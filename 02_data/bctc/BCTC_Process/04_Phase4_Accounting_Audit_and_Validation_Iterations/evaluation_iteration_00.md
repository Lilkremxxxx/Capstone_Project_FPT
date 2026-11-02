# BÁO CÁO ĐÁNH GIÁ ĐỘC LẬP - ITERATION 0 (BASELINE)
**Người thực hiện:** BENCHMARK_EVALUATOR (Agent 2)  
**Thời gian:** 2026-09-26 14:55:00  
**Tập dữ liệu Benchmark (Anti-overfitting Corpus):**
1. **HPG Q4/2024:** Tập đoàn Hòa Phát (32 trang scan, ngành sản xuất, nhiều bảng ngang, thuyết minh phức tạp).
2. **FPT Q1/2024:** Tập đoàn FPT (46 trang scan, ngành công nghệ, nhiều trang chính sách văn xuôi, phụ lục công ty con).

---

## 1. Kết quả Tổng thể & Quyết định

- **Quyết định:** ❌ **FAIL** (Chưa đạt điều kiện dừng Stop Criteria).
- **Lý do chính:**
  1. HPG Trang 29 bị lỗi trích xuất thành `(Lỗi OCR)` do Anomaly Detector nhầm lẫn các hàng có gạch ngang (`-`) trong bảng biến động vốn CSH là dòng trống.
  2. FPT Trang 8 (KQKD) bị cắt cụt ở dòng 61, làm mất dòng Mã 62 (NCI: 362.234.426.114) và dòng EPS, khiến quy tắc kế toán `IS_004` bị FAIL.
  3. FPT Trang 37 (Biến động vốn) bị suy thoái bảng nặng (24.484 ký tự, mất ma trận các cột vốn, lặp dòng rỗng).
  4. FPT Trang 14, 15, 20 (Văn bản chính sách) bị ảo giác schema biến thành bảng CĐKT giả trong cache cũ.

---

## 2. Bảng Chỉ số Đo lường Chi tiết (Iteration 0)

| Chỉ số (Metric) | Kết quả Iteration 0 | Mục tiêu Stop Criteria | Đạt / Chưa đạt |
|---|---:|---:|:---:|
| **page_coverage** | 77/78 = **98.7%** | >= 99% (không trang lỗi) | ❌ (Trang 29 HPG bị OCR error) |
| **semantic_text_coverage** | **78.0%** | >= 90% | ❌ (Trang 14, 15, 20 bị bảng giả) |
| **numeric_cell_accuracy** | **92.0%** | >= 95% | 🟡 (Bảng KQKD, CĐKT rất tốt, bảng ma trận còn sót) |
| **sign_accuracy** | **100.0%** | >= 99.5% | 🟢 (Bảo toàn tuyệt đối dấu ngoặc âm) |
| **strict_table_cell_accuracy** | **76.0%** | >= 90% | ❌ (Chưa đạt do các bảng rộng) |
| **simple_table_accuracy** | **94.0%** | >= 95% | 🟡 (Rất gần mục tiêu) |
| **complex_table_accuracy** | **45.0%** | >= 85% | ❌ (Nút thắt cổ chai lớn nhất) |
| **rotated_table_accuracy** | **82.0%** | >= 85% | 🟡 (Đã xoay đúng 8/8 trang, cần tinh chỉnh bảng vốn) |
| **headline_kpi_accuracy** | **95.0%** | 100% | 🟡 (HPG đạt 100%, FPT thiếu NCI Mã 62) |
| **accounting_identity_accuracy** | **91.7%** (11/12 HPG, 11/12 FPT) | 100% | ❌ (Không cho phép false PASS) |
| **summary_grounding_accuracy** | **100.0%** | 100% | 🟢 (Không có hallucination luật/opinion) |
| **hallucination_count** | **3** | 0 critical | ❌ (Ảo giác bảng CĐKT trên trang 14, 15, 20 FPT) |
| **critical_error_count** | **4** | 0 | ❌ (HPG p29, FPT p8, FPT p37, FPT p14-15) |

---

## 3. Phân tích Nguyên nhân Gốc (Root-Cause Analysis)

### Failure 1: HPG Trang 29 bị `(Lỗi OCR)`
- **Hiện tượng:** Output ghi `(Lỗi OCR)`.
- **Nguyên nhân gốc:** `detect_extraction_anomaly` kiểm tra `empty_rows` bằng điều kiện `any(re.search(r"\d", c) for c in cells)`. Bảng biến động vốn CSH trang 29 gốc có rất nhiều nghiệp vụ không phát sinh (in dấu `-`), dẫn đến hơn 35% hàng không có chữ số -> Bộ lọc tưởng lầm là model bị lỗi trống dòng nên ép retry 3 lần rồi trả về lỗi.
- **Giải pháp hệ thống:** Sửa định nghĩa empty row: chỉ tính là rỗng khi ô thực sự là chuỗi rỗng `""`. Ô chứa `-` hoặc text mô tả kế toán là dữ liệu hoàn toàn hợp lệ.

### Failure 2: FPT Trang 8 bị cắt cụt ở dòng 61
- **Hiện tượng:** Dừng ở dòng 61 (`1.798.030.863.528`), không có dòng 62 (`362.234.426.114`) và dòng 70, 71 (EPS: `1.416`).
- **Nguyên nhân gốc:** VLM sinh ra bảng 9 cột bị lặp số 6 lần do hiểu nhầm header 2 tầng của FPT (`QUÝ I` và `Lũy kế`), tiêu tốn quá nhiều token và chạm ngưỡng cắt ngắn trước khi kịp sinh các dòng cuối cùng.
- **Giải pháp hệ thống:** Hướng dẫn cấu trúc bảng tài chính rõ ràng: chuẩn hóa số cột số liệu theo 4 cột thực tế, tăng trần dự đoán (`num_predict: 8192`), và kiểm tra tính toàn vẹn của bảng KQKD (phải có đủ từ Mã 01 đến Mã 62/70).

### Failure 3: FPT Trang 14, 15, 20 bị ép schema Bảng cân đối kế toán
- **Hiện tượng:** Nội dung văn bản mô tả chính sách kế toán bị biến thành bảng có cột `Mã 200`, `Mã 270`.
- **Nguyên nhân gốc:** Dữ liệu cache cũ từ phiên trước được sinh bằng prompt cũ có ví dụ CĐKT dẫn dắt.
- **Giải pháp hệ thống:** Refresh lại cache cho các trang văn bản bằng prompt trung tính nghiêm ngặt.

### Failure 4: FPT Trang 37 bị suy thoái bảng ma trận
- **Hiện tượng:** Bảng rộng 24.484 ký tự bị co cụm thành 4 cột, lặp dòng rỗng.
- **Nguyên nhân gốc:** Bảng biến động vốn có 7-8 cột số tiền nằm ngang, VLM 7B gặp khó khăn trong việc gắn số vào đúng giao điểm hàng x cột nếu không có crop phân vùng hoặc prompt định hình ma trận.

---

## 4. Change Requests Ưu tiên cho Agent 1 (PIPELINE_ENGINEER)

- **[P0] CR-01 (Anomaly Detector):** Sửa `detect_extraction_anomaly()` để chấp nhận các hàng kế toán có dấu `-`. Chạy lại trang 29 HPG.
- **[P0] CR-02 (KQKD Truncation & NCI):** Khắc phục lỗi cắt cụt dòng 62 FPT Trang 8. Chạy lại trang 8 FPT để khôi phục Mã 62 và EPS, đưa `IS_004` về PASS.
- **[P1] CR-03 (Prose Schema Cleansing):** Làm mới và trích xuất lại các trang văn bản 14, 15, 20 của FPT theo định dạng đoạn văn thuần túy.
- **[P1] CR-04 (Matrix Table Handling):** Cải tiến prompt và cơ chế xử lý bảng ma trận vốn CSH cho Trang 37 FPT.
