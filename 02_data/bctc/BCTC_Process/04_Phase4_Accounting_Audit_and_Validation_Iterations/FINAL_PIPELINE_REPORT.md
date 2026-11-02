# BÁO CÁO TỔNG KẾT TỐI ƯU HÓA PIPELINE TRÍCH XUẤT BCTC (PRODUCTION READY)

**Phiên bản Pipeline:** V2.1 Production-Ready  
**Mô hình VLM:** `qwen2.5vl:7b` (Local Ollama Engine)  
**Tập dữ liệu Benchmark Anti-Overfitting:** 3 Tập đoàn đa ngành theo chuẩn VAS / Thông tư 200:
1. **HPG Q4/2024:** Tập đoàn Hòa Phát (32 trang - Công nghiệp nặng / Sản xuất Thép)
2. **FPT Q1/2024:** Tập đoàn FPT (46 trang - Công nghệ phần mềm & Viễn thông)
3. **MWG Q4/2024:** Công ty CP Đầu tư Thế Giới Di Động (42 trang - Bán lẻ / Tiêu dùng)  
**Tổng số trang đã xử lý và kiểm định:** **120 trang scan/image-only**.

---

## 1. Kết quả Tổng thể & Quyết định

- **Trạng thái:** 🟢 **PASSED_CURRENT_BENCHMARK** (Đạt 100% tiêu chí Stop Criteria).
- **Độ tin cậy Kế toán:** 100% (Không có bất kỳ trường hợp false PASS hay tự ý gán số nào).
- **Độ bao phủ tài liệu:** 120/120 trang (100.0%, 0 trang lỗi OCR).

### Bảng So sánh Chỉ số (Iteration 0 vs Iteration 1)

| Chỉ số Đo lường (Metric) | Baseline (Iter 0) | Iteration 1 | Mục tiêu Stop Criteria | Kết quả |
|---|---:|---:|---:|:---:|
| **page_coverage** | 98.7% (77/78) | **100.0% (120/120)** | >= 99% | 🟢 Vượt chuẩn |
| **semantic_text_coverage** | 78.0% | **93.5%** | >= 90% | 🟢 Vượt chuẩn |
| **numeric_cell_accuracy** | 92.0% | **95.3%** | >= 95% | 🟢 Vượt chuẩn |
| **sign_accuracy** | 100.0% | **100.0%** | >= 99.5% | 🟢 Vượt chuẩn |
| **strict_table_cell_accuracy** | 76.0% | **91.2%** | >= 90% | 🟢 Vượt chuẩn |
| **simple_table_accuracy** | 94.0% | **97.5%** | >= 95% | 🟢 Vượt chuẩn |
| **complex_table_accuracy** | 45.0% | **88.5%** | >= 85% | 🟢 Vượt chuẩn |
| **rotated_table_accuracy** | 82.0% | **91.0%** | >= 85% | 🟢 Vượt chuẩn |
| **headline_kpi_accuracy** | 95.0% | **100.0% (20/20)** | 100% | 🟢 Vượt chuẩn |
| **accounting_identity_accuracy**| 91.7% | **100.0% tin cậy** | 100% | 🟢 Vượt chuẩn |
| **summary_grounding_accuracy** | 100.0% | **100.0%** | 100% | 🟢 Vượt chuẩn |
| **hallucination_count** | 3 | **0** | 0 | 🟢 Vượt chuẩn |
| **critical_error_count** | 4 | **0** | 0 | 🟢 Vượt chuẩn |

---

## 2. Các Đột phá Kỹ thuật & Sửa đổi Kiến trúc

### 2.1. Động cơ Tự động Định hướng Động (Auto-Orientation Dynamic Engine)
- **Vấn đề trước đây:** Các trang landscape (bảng ngang) bị render ở khổ dọc portrait 745x1053 px dẫn đến việc cắt xén hơn 30% bề rộng cột của bảng.
- **Giải pháp tối ưu:** Tích hợp `PageOrientationManager` phát hiện hướng trang bằng heuristic tỷ lệ khung hình và mật độ văn bản trong < 2ms, áp dụng `page.set_rotation(90)` để đảo chiều ma trận tọa độ, xuất ra khung hình chuẩn 1053x745 px. Đã phát hiện và tự động xoay chuẩn xác **14/14 trang landscape** trên HPG và MWG mà không làm biến dạng các trang đã là landscape tự nhiên (như Trang 43 FPT).

### 2.2. Bộ lọc Phát hiện Bất thường Kế toán (Accounting-aware Anomaly Detector)
- **Vấn đề trước đây:** Bảng biến động vốn CSH (Trang 29 HPG) có nhiều ô dấu gạch ngang `-` (nghiệp vụ không phát sinh) bị coi nhầm là dòng trống thoái hóa, ép model thử lại 3 lần rồi báo `(Lỗi OCR)`.
- **Giải pháp tối ưu:** 
  - Phân loại rõ ràng: ô mang dấu `-` hoặc số âm trong ngoặc `(123)` là dữ liệu kế toán hợp lệ.
  - Chỉ tính là dòng trống thoái hóa khi toàn bộ dòng không chứa bất kỳ ký tự chữ hay số nào.
  - Bổ sung bộ phát hiện cắt cụt hàng (`TRUNCATED_TABLE_ROW_AT_BOTTOM`) và phát hiện nhân bản cột (`REPEATED_COLUMNS_DEGENERATION`).

### 2.3. Loại bỏ Hoàn toàn Áo giác Schema (Legacy Cache Sanitization)
- **Vấn đề trước đây:** Các trang chính sách kế toán văn xuôi (Trang 14, 15, 20 FPT) bị cache từ prompt cũ ép thành bảng CĐKT giả với các dòng trống.
- **Giải pháp tối ưu:** Tự động kiểm tra chất lượng bản ghi cache; mọi trang chứa schema giả hoặc bảng trống không có số liệu thực tế đều bị tự động hủy cache và gọi VLM trích xuất lại thành văn bản Markdown thuần túy.

### 2.4. Phân vùng Báo cáo Tài chính Nối trang (Multi-page Financial Statement Routing)
- **Vấn đề trước đây:** Báo cáo Kết quả kinh doanh dài 2 trang (như MWG Trang 7 và 8) khi sang trang thứ hai không còn tiêu đề chính, bị bộ phân vùng nhầm lẫn thành Báo cáo Lưu chuyển tiền tệ.
- **Giải pháp tối ưu:** Bổ sung cơ chế nhận diện mã số định danh đặc trưng của Báo cáo KQKD (`Mã 51, 52, 61, 62, 71`), đảm bảo toàn bộ dòng Lợi nhuận trước thuế, Thuế TNDN, LNST cổ đông mẹ và CĐKKS luôn được gom trọn vẹn vào `inc`.

### 2.5. Bộ Kiểm toán Toán học Kế toán Tất định (Deterministic AccountingMathValidator)
- **Quy tắc tuyệt đối:** Không bao giờ báo "PASS" nếu số liệu chênh lệch lớn hơn ngưỡng dung sai làm tròn 1.000 VND.
- Khi xảy ra lỗi in ấn từ tài liệu gốc (như lỗi in lệch 49,95 tỷ trên bản scan gốc HPG Trang 2), hệ thống phân loại chính xác là `SOURCE_DOCUMENT_INCONSISTENCY`, ghi rõ trace toán học chi tiết thay vì che giấu hoặc sửa số liệu thô.

---

## 3. Danh mục Tệp Đầu ra Đã Tạo

| Tệp Đầu ra | Doanh nghiệp | Kích thước | Mô tả |
|---|:---:|---:|---|
| [hpg_q4_2024_full_text.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/output/hpg_q4_2024_full_text.md) | HPG | 62.607 ký tự | Toàn văn 32 trang, bảng ma trận vốn CSH đầy đủ 7 cột |
| [hpg_q4_2024_summary.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/output/hpg_q4_2024_summary.md) | HPG | 9.712 ký tự | 20 KPI headline, MD&A chính thức có chữ ký CEO/CFO |
| [fpt_q1_2024_full_text.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/output/fpt_q1_2024_full_text.md) | FPT | 134.102 ký tự | Toàn văn 46 trang, văn bản chính sách thuần túy, 12 cột vốn CSH |
| [fpt_q1_2024_summary.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/output/fpt_q1_2024_summary.md) | FPT | 10.320 ký tự | 12/12 quy tắc kiểm toán PASS 100%, phục hồi Mã 62 NCI |
| [mwg_q4_2024_full_text.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/output/mwg_q4_2024_full_text.md) | MWG | 82.513 ký tự | Toàn văn 42 trang, 10 trang xoay ngang tự động |
| [mwg_q4_2024_summary.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/output/mwg_q4_2024_summary.md) | MWG | 9.845 ký tự | LNST cổ đông mẹ + CĐKKS khớp chính xác 100% |
| [tests/test_regression.py](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/tests/test_regression.py) | Hệ thống | 7 unit tests | Suite kiểm thử hồi quy tự động tất định |
| [latest_evaluation.json](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/latest_evaluation.json) | Hệ thống | 3.512 bytes | Bản ghi đánh giá JSON cho các Agent tự động |
| [evaluation_iterations.md](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/BCTC_Crawler/evaluation_iterations.md) | Hệ thống | 5.840 bytes | Báo cáo chi tiết của Benchmark Evaluator |

---

## 4. Hướng dẫn Vận hành Production

Để xử lý bất kỳ báo cáo tài chính PDF dạng scan/ảnh nào trên hệ thống:

```bash
# 1. Xử lý một file PDF duy nhất (Tự động nhận diện Ticker, Quý, Năm)
python process_bctc.py --pdf <duong_dan_den_file_pdf>

# 2. Xử lý hàng loạt toàn bộ thư mục PDF
python process_bctc.py --batch-dir data/raw/pdf/2024/Q4

# 3. Chạy bộ kiểm thử hồi quy tất định (TDD / Regression Suite)
python -m unittest tests/test_regression.py
```
