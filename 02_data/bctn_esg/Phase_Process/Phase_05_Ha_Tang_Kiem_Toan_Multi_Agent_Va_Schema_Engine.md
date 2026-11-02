# GIAI ĐOẠN 5: HẠ TẦNG KIỂM TOÁN ĐA AGENT & CƠ CHẾ SỔ CÁI DRAFT-7 JSON SCHEMA

**Mã giai đoạn:** `PHASE-05-AUDIT-INFRASTRUCTURE-SCHEMA-ENGINE`  
**Khung thời gian:** Ngày 10 tháng 10 năm 2026 (Sáng)  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `src/audit/models.py`, `src/audit/discrepancy_ledger.py`, `src/audit/pdf_grounding.py`, `src/audit/text_matcher.py`, `src/audit/numerical_verifier.py`, `tests/unit_audit/`  
**Bộ kiểm thử đơn vị:** 38 unit tests hoàn tất trong `tests/unit_audit/`  

---

## 1. MỤC TIÊU VÀ SỨ MỆNH CỦA ĐỘI NGŨ MULTI-AGENT AUDIT

Sau khi trích xuất dữ liệu thô ở V2, hệ thống cần một cơ chế độc lập đóng vai trò "Kiểm toán viên AI" (Auditor Agent) để phản biện và thanh tra lại toàn bộ các tuyên bố dữ liệu.
- Không thể tin tưởng mù quáng vào kết quả bóc tách của mô hình ngôn ngữ hoặc biểu thức chính quy.
- Cần xây dựng hạ tầng kỹ thuật chuẩn hóa tại gói `src/audit/` để đối soát chéo từng số liệu với văn bản nguyên bản của file PDF gốc.
- Kết quả kiểm toán phải được cấu trúc thành một **Sổ cái Sai lệch (Discrepancy Ledger)** tuân thủ nghiêm ngặt chuẩn quốc tế Draft-7 JSON Schema.

---

## 2. KIẾN TRÚC GÓI THƯ VIỆN KIỂM TOÁN CỐT LÕI (`src/audit/`)

```text
src/audit/
├── __init__.py               # Định nghĩa giao diện công khai của module
├── models.py                 # Pydantic data contracts, Enums phân loại 5 bậc
├── discrepancy_ledger.py     # Bộ tích lũy sổ cái, xuất file và thẩm định Draft-7 JSON Schema
├── pdf_grounding.py          # Engine truy xuất văn bản PDF tầng C (PyMuPDF & pdfplumber)
├── text_matcher.py           # So khớp chuỗi mờ (Fuzzy) & Nguyên văn (RapidFuzz, Token-sort)
├── numerical_verifier.py     # Parser số thập phân tiếng Việt, phân tách dấu phẩy & tỷ lệ
├── bidirectional_esg.py      # Bộ kiểm toán 2 chiều: Forward verifier & Reverse inspector
├── hallucination_checker.py  # Bộ phát hiện mâu thuẫn nội tại và chấm điểm ảo giác Narrative
├── report_generator.py       # Bộ tổng hợp báo cáo Markdown theo 10 phân nhóm ngành
└── run_audit.py              # Điểm khởi chạy CLI kiểm toán toàn bộ vũ trụ
```

---

## 3. CÁC HỢP ĐỒNG GIAO TIẾP DỮ LIỆU CHÍNH (`src/audit/models.py`)

### 3.1 Hệ thống Phân loại 5 Bậc (`DiscrepancyType`)
- `CONFIRMED_GROUNDED`: Dữ liệu trích xuất hoàn toàn trùng khớp với trang gốc PDF về số liệu, phạm vi báo cáo và có trích dẫn nguyên văn chứng minh.
- `NUMERICAL_DISCREPANCY`: Số liệu trích xuất bị sai lệch toán học (do dời dấu phẩy, nhầm đơn vị, hoặc tính toán sai).
- `EVIDENCE_MISMATCH`: Trang được dẫn chiếu hoặc đoạn trích dẫn không chứa thông tin chứng minh cho số liệu đã công bố; phát hiện mẫu chuỗi nhân tạo.
- `UNGROUNDED_SUMMARY`: Câu văn định tính trong bản tóm tắt tự sự đưa ra các khẳng định không có căn cứ hoặc mâu thuẫn với số liệu thực tế.
- `FALSE_NULL_RECOVERED`: Chỉ số bị đánh dấu rỗng hoặc `NOT_DISCLOSED_CONFIRMED` nhưng thực tế có xuất hiện rõ ràng trong PDF.

### 3.2 Phân định Phạm vi Thực thể Báo cáo (`EntityScope`)
- `CONSOLIDATED`: Số liệu báo cáo hợp nhất toàn tập đoàn.
- `PARENT_ONLY`: Số liệu báo cáo riêng của công ty mẹ.
- `NOT_SPECIFIED`: Tài liệu không phân định rõ ràng.

### 3.3 Bản ghi Giám định Chuẩn hóa (`AuditDiscrepancyRecord`)
Mỗi phát hiện kiểm toán bắt buộc phải chứa đầy đủ 10 trường thông tin:
```python
class AuditDiscrepancyRecord(BaseModel):
  ticker: str
  year: int
  feature_name: str
  discrepancy_type: DiscrepancyType
  extracted_value: Any
  ground_truth_value: Any
  source_page: Optional[int]
  excerpted_proof: str
  explanation: str
  severity: str  # CRITICAL, HIGH, MEDIUM, LOW
```

---

## 4. CÁC THỰC NGHIỆM ĐỘT PHÁ CỦA TỪNG MODULE

### 4.1 `numerical_verifier.py`: Khắc chế Lỗi Phân tích Số Kế toán Việt Nam
- Trong tiếng Việt, dấu phẩy `,` thường được dùng làm dấu ngăn cách phần thập phân (ví dụ: `37,4%`), còn dấu chấm `.` dùng ngăn cách hàng nghìn (ví dụ: `1.234.567 VNĐ`).
- Parser thông thường của Python coi dấu phẩy là phân cách hàng nghìn và bỏ qua, biến `37,4` thành `374`.
- Module thiết lập thuật toán nhận diện ngữ cảnh số học, tự động chuẩn hóa dấu phẩy thành dấu chấm trước khi chuyển đổi sang `float`, bảo đảm độ sai lệch tuyệt đối $< 10^{-4}$.

### 4.2 `text_matcher.py`: Thuật toán So Khớp Ngữ Nghĩa RapidFuzz
- Sử dụng độ đo tỷ lệ sắp xếp từ vựng (Token Sort Ratio) kết hợp trích xuất chuỗi con dài nhất.
- Chuẩn hóa văn bản về Unicode NFC, loại bỏ dấu câu thừa nhưng bảo toàn toàn bộ nguyên âm có dấu tiếng Việt.
- Thiết lập ngưỡng chấp nhận khắt khe: Độ tương đồng $\ge 85.0\%$ cho so khớp mờ và tìm kiếm đoạn trích nguyên văn tối thiểu 30 ký tự liên tục.

### 4.3 `discrepancy_ledger.py`: Thẩm định Draft-7 JSON Schema Tự động
- Tích hợp thư viện `jsonschema` xác thực cấu trúc đầu ra của `data/audit/audit_discrepancy_matrix.json`.
- Bất kỳ vi phạm nào về kiểu dữ liệu (ví dụ: `source_page` không phải integer, thiếu `excerpted_proof`) đều kích hoạt ngoại lệ `ValidationError` và hủy bỏ commit.

---

## 5. KẾT QUẢ NGHIỆM THU MILESTONE 1

- Hoàn thành toàn diện bộ khung thư viện `src/audit/`.
- Thực thi thành công **38/38 unit tests** trong thư mục `tests/unit_audit/`:
  - `test_models.py`: Đạt 100%.
  - `test_discrepancy_ledger.py`: Đạt 100%.
  - `test_numerical_verifier.py`: Đạt 100%.
  - `test_text_matcher.py`: Đạt 100%.
  - `test_pdf_grounding.py`: Đạt 100%.
- Toàn bộ hạ tầng sẵn sàng cho việc viết bộ test suite đối kháng E2E tại Giai đoạn 6.
