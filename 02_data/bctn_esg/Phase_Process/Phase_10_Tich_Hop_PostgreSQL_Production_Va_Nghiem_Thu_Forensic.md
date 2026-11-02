# GIAI ĐOẠN 10: TÍCH HỢP POSTGRESQL PRODUCTION, ĐÁNH GIÁ ĐA AGENT & NGHIỆM THU FORENSIC ĐỘC LẬP

**Mã giai đoạn:** `PHASE-10-POSTGRESQL-INTEGRATION-FORENSIC-AUDIT`  
**Khung thời gian:** Ngày 11 – 12 tháng 10 năm 2026  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `src/import_to_database.py`, `src/merge_esg_addon_parquet.py`, `src/finstar_evaluator.py`, `.agents/teamwork/victory_auditor_1/`, `.agents/teamwork/sentinel/`  
**Cơ sở dữ liệu Production:** `100.82.138.69:5432/fin_cap` (User: `cloud`)  
**Tài liệu bàn giao:** `FINSTAR_FINAL_PIPELINE_TECHNICAL_REPORT.md` (79.914 bytes), `ANNUAL_REPORT_V2_PIPELINE_TECHNICAL_REPORT.md` (75.087 bytes)  

---

## 1. MỤC TIÊU VÀ SỨ MỆNH GIAI ĐOẠN HOÀN TẤT

Giai đoạn 10 là chặng kiểm định tối cao (Final Production Gate) nhằm:
1. Đồng bộ toàn bộ các bảng dữ liệu Parquet, CSV và JSON căn cứ vào hệ quản trị cơ sở dữ liệu quan hệ PostgreSQL phục vụ các ứng dụng Web/Dashboard và mô hình định lượng FinSTAR.
2. Giải quyết triệt để các rào cản tương thích cơ sở dữ liệu: Loại trừ ký tự NUL (`\x00`) từ OCR và xử lý vi phạm tính duy nhất (Cardinality Violation) trên các lô nạp lớn (Bulk Upsert).
3. Thực thi đánh giá độc lập bởi **Agent 2 (Grounding Evaluator)** để đo lường độ trùng khớp từ vựng và tính căn cứ thực tế của 1.916 đơn vị dữ liệu.
4. Kích hoạt quy trình thanh tra độc lập **Post-Victory Forensic Audit** và **Sentinel Handoff** để bảo đảm tính trung thực của mã nguồn, loại trừ mã giả và xác nhận sẵn sàng bàn giao sản xuất.

---

## 2. TÍCH HỢP HỆ QUẢN TRỊ CƠ SỞ DỮ LIỆU POSTGRESQL PRODUCTION (`src/import_to_database.py`)

Toàn bộ dữ liệu sau khi thẩm định được nạp trực tiếp vào cơ sở dữ liệu quan hệ tại máy chủ `100.82.138.69:5432/fin_cap` trên 4 bảng và 1 view nghiệp vụ chuyên biệt:

```text
POSTGRESQL DATABASE (100.82.138.69:5432/fin_cap)
├── public.esg_metrics_yearly        (293 rows - Mở rộng từ 87 rows ban đầu, phủ đủ 2020-2025, thang điểm 0-100)
├── public.esg_addon                 (283 rows x 41 columns - Bảng dữ liệu ESG hợp nhất tối cao, có JSONB)
├── finstar.esg_addon                (VIEW đồng bộ sang schema finstar phục vụ truy vấn phân tích trực tiếp)
├── public.esg_evidence_units        (1.916 rows - Chi tiết từng Fact Unit kèm số trang, trích dẫn, PK: evidence_id)
└── public.esg_audit_discrepancies   (1.518 rows - Sổ cái đối soát giám định 6 hành động, PK: discrepancy_id)
```

### 2.1 Chi Tiết Các Bảng và View Đã Nghiệm Thu
1. **`public.esg_metrics_yearly` (293 hàng):**
   - Kế thừa và mở rộng bảng gốc có sẵn của đồ án (trước đây chỉ có 87 hàng cho 2023–2025).
   - Upsert toàn bộ 283 báo cáo giai đoạn 2020–2025 cho 48 mã cổ phiếu trong `public.stocks`, đồng thời bảo tồn nguyên vẹn 10 bản ghi cũ của các mã/năm khác.
   - Điểm số được scale chuẩn hóa theo thang $0 – 100$ (`total_esg_score`, `e_score`, `s_score`, `g_score`).
   - Cột `sustainability_highlights` được tự động đồng bộ từ `summary_rationale`.
2. **`public.esg_addon` (283 hàng $\times$ 41 cột):**
   - Khóa chính kép: `PRIMARY KEY (stock_id, year)`.
   - Chứa trọn vẹn 8 cột văn bản Narrative định tính, 25 chỉ số số/ESG và các trường JSONB: `key_strengths`, `key_risks_or_gaps`, `verified_standards`, `evidence_json`.
3. **`finstar.esg_addon` (VIEW):**
   - Khởi tạo bằng lệnh `CREATE OR REPLACE VIEW finstar.esg_addon AS SELECT * FROM public.esg_addon;`.
   - Cho phép các pipeline và mô hình trong schema `finstar` truy vấn dữ liệu trực tiếp mà không cần prefix schema `public`.
4. **`public.esg_evidence_units` (1.916 hàng):**
   - Khóa chính duy nhất: `evidence_id VARCHAR(120) PRIMARY KEY` (ví dụ: `ACB_AR_2022_p105_1`).
   - Lưu trữ toàn bộ 1.916 căn cứ thực tế: `topic`, `statement`, `quantitative_value`, `entity_scope`, `direction`, `time_horizon`, `management_target`, `page`, `section`, `source_id`.
5. **`public.esg_audit_discrepancies` (1.518 hàng):**
   - Khóa chính duy nhất: `discrepancy_id VARCHAR(100) PRIMARY KEY` (ví dụ: `DISC-ACB-2020-CEO_CHAIR_DUALITY`).
   - Lưu trữ 1.518 phát hiện từ ma trận kiểm toán hai chiều: `sector`, `feature_name`, `feature_group`, `classification`, `extracted_value`, `ground_truth_value`, `ground_truth_page`, `ground_truth_excerpt`, `delta_description`, `severity`, `remediation_action`.

### 2.2 Các Giải Pháp Kỹ Thuật Đột Phá Khi Nạp Database
- **Khắc phục lỗi ký tự NUL (`\x00`):** Bản scan và text trích xuất từ PDF gốc đôi khi chứa byte rác `\x00` hoặc `\u0000`, bị PostgreSQL chặn với lỗi `ValueError: A string literal cannot contain NUL (0x00) characters`. Script tích hợp hàm khử khuẩn đệ quy `sanitize_str()` và `sanitize_json()` làm sạch $100\%$ chuỗi ký tự trước khi đẩy vào câu lệnh SQL.
- **Xử lý CardinalityViolation trên Batch Upsert:** Do một trang PDF (`source_id`) có thể chứa nhiều căn cứ khác nhau, việc gán khóa chính trên `source_id` gây lỗi vi phạm chèn trùng trong một lệnh `INSERT`. Script giải quyết triệt để bằng cách tạo bộ đếm xác định `evidence_id = f"{src_id}_{counter}"`, bảo đảm tính duy nhất tuyệt đối.

---

## 3. ĐÁNH GIÁ ĐỘC LẬP TỪ AGENT 2: GROUNDING EVALUATOR

Agent 2 (`src/finstar_evaluator.py`) tiến hành đối soát độc lập toàn bộ 1.916 đơn vị dữ liệu căn cứ (Fact Units) bằng thuật toán so khớp chuỗi trên văn bản số và OCR markdown:

| Chỉ Số Đánh Giá | Giá Trị Thực Tế Đạt Được | Ghi Chú Kỹ Thuật |
| :--- | :---: | :--- |
| **Tổng số Fact Units đánh giá** | **1.916 đơn vị** | Số dòng trong `data/evidence_units.jsonl` |
| **Số Fact Units vượt qua kiểm định (Pass)** | **1.905 đơn vị** | Chuỗi trích dẫn trùng khớp $\ge 85\%$ với text PDF gốc |
| **Số Fact Units cần rà soát (Warning)** | 11 đơn vị | Do bảng biểu infographic bị chia cắt dòng |
| **Tỷ lệ vượt qua kiểm tra căn cứ (Overlap Pass Rate)** | **99.43%** | Đạt mức xuất sắc trên quy mô công nghiệp |
| **Báo cáo tóm tắt chất lượng** | Đã xuất | `data/finstar_audit_summary.json` |

---

## 4. THANH TRA FORENSIC POST-VICTORY VÀ XÁC THỰC SENTINEL

Nhằm loại bỏ hoàn toàn nguy cơ gian lận mô phỏng hoặc làm giả kết quả kiểm thử, hệ thống triển khai hai tác nhân giám sát độc lập không chia sẻ bộ nhớ:

### 4.1 Thanh Tra Của Victory Auditor (`victory_auditor_1`)
1. **Phân tích dòng thời gian (Timeline Analysis):** Xác nhận **806 mốc thời gian (timestamps) duy nhất** trải đều liên tục trong 7.8 phút, chứng minh quá trình bóc tách và đối soát diễn ra tuần tự thực tế trên 283 file PDF, không phải tạo dữ liệu nhân tạo một lần.
2. **Thanh tra cây cú pháp chống gian lận (Anti-facade AST Inspection):** Duyệt cây cú pháp của toàn bộ file Python trong `src/` và `tests/`. Xác nhận **0 hàm rỗng (`pass`)**, **0 hàm giả mạo kết quả**.
3. **Thực thi bộ test độc lập:** Chạy lại toàn bộ 152 bài test, đạt kết quả **152 / 152 PASS** trong 4.38 giây.
4. **Phán quyết:** **VICTORY CONFIRMED**.

### 4.2 Bàn Giao Cấp Cao Sentinel (`sentinel/handoff.md`)
- Sentinel ghi nhận và phê duyệt báo cáo bàn giao của Orchestrator.
- Xác nhận toàn bộ 5 tiêu chí nghiệm thu (AC1 đến AC5) đã được đáp ứng đầy đủ với bằng chứng số liệu minh bạch.
- Đóng toàn bộ các daemon ngầm và tiến trình con theo đúng giao thức an toàn.

---

## 5. TỔNG KẾT BÀN GIAO SẢN XUẤT (V5.0 FINAL DELIVERY)

- **Vũ trụ nghiên cứu:** 48 mã cổ phiếu niêm yết (VN30 + Top Midcap).
- **Tổng số báo cáo hợp lệ:** **283 Báo cáo Thường niên (2020 – 2026)**.
- **Tổng số trang PDF đã quét:** **37.765 trang** (31.982 trang vector text + 5.783 trang non-text đã bóc tách thị giác).
- **Bộ Artifacts hoàn chỉnh tại `data/`:**
  - `data/esg_addon.parquet` (1.696.505 bytes, ~1.62 MB, 283 $\times$ 41).
  - `data/esg_addon_features.parquet` (Tập tin alias đồng bộ song song, 283 $\times$ 41).
  - `data/annual_report_evidence_features.parquet` (1.56 MB, 283 $\times$ 12).
  - `data/esg_addon_features.csv` (26 KB, 283 $\times$ 27).
  - `data/evidence_units.jsonl` (1.47 MB, 1.916 fact units).
  - `data/esg_explain_ground_truth.jsonl` (217 KB, 283 XAI profiles).
  - `data/audit/audit_discrepancy_matrix.json` (1.67 MB, 1.518 findings, Draft-7 valid).
  - `data/audit/AUDIT_REPORT.md` (11.4 KB, Báo cáo kiểm toán hai chiều).
- **Báo cáo kỹ thuật chi tiết:**
  - `FINSTAR_FINAL_PIPELINE_TECHNICAL_REPORT.md` (79.914 bytes)
  - `ANNUAL_REPORT_V2_PIPELINE_TECHNICAL_REPORT.md` (75.087 bytes)
- **Tình trạng hoàn thành:** **HOÀN TẤT 100% — PRODUCTION READY**.
