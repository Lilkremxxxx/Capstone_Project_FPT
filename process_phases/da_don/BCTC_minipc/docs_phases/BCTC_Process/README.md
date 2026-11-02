# TÀI LIỆU KỸ THUẬT: HỆ THỐNG KHAI PHÁ BÁO CÁO TÀI CHÍNH FINSTAR (BCTC DATA PIPELINE)
> **Kiến trúc dữ liệu, lịch sử thực nghiệm tiến hóa và sơ đồ Pipeline sản xuất chính thức**

---

## 🏗️ 1. TỔNG QUAN KIẾN TRÚC PIPELINE SẢN XUẤT (END-TO-END PIPELINE)

Hệ thống xử lý tự động toàn bộ vòng đời của dữ liệu BCTC từ file scan photocopy phức tạp đến kho dữ liệu đa phương thức (*Multimodal Parquet* và *PostgreSQL Warehouse*). 

Sơ đồ kiến trúc chuẩn Draw.io lưu tại: [`financial_data_pipeline.drawio`](financial_data_pipeline.drawio) (gồm 2 tab vẽ trực quan, ít chữ, chuẩn hóa kỹ thuật).

### 5 Chặng sản xuất khép kín:

```mermaid
graph LR
    A["1. CRAWL & TIỀN XỬ LÝ\n(Vietstock/Vietcap + Auto-Rotate cv2)"] --> B["2. VLM OCR ENGINE\n(Qwen2.5-VL:7B + Strict Schema)"]
    B --> C["3. KIỂM TOÁN VAS TẤT ĐỊNH\n(Assets = Liab + Equity)"]
    C --> D["4. PHÂN TÁN & TÓM TẮT\n(3 Node Cluster + Zero-Corruption)"]
    D --> E["5. OUTPUT SẢN XUẤT\n(Parquet 1.38MB + Postgres DB)"]
```

---

### Chi tiết 5 Chặng kỹ thuật:

#### 🔹 Chặng 1: Thu Thập Dữ Liệu & Tiền Xử Lý Ảnh (Data Ingestion & Preprocessing)
* **Nguồn dữ liệu:** Crawl tự động từ Vietstock API, Vietcap, HOSE, HNX.
* **Quy mô:** 48 mã cổ phiếu niêm yết (VN30 + Top ngành tài chính, thép, BĐS), giai đoạn 2020–2026 (**1.226 kỳ BCTC quý**, **1.191 file PDF gốc** với hơn **60.000 trang quét scan**).
* **Rasterization:** PyMuPDF render trang PDF sang hình ảnh RGB độ phân giải 200–300 DPI.
* **Auto-Orientation Engine:** Thuật toán phân tích hình thái dòng chữ (`cv2.morphologyEx`) tự động nhận diện và xoay 0°, 90°, 270° về chuẩn đọc.
* **Gate 1:** *100% hình ảnh đưa vào OCR đúng chiều đọc.*

#### 🔹 Chặng 2: Động Cơ Trích Xuất Thị Giác AI (VLM OCR Engine — Cơ Chế Dual-Agent)
* **Mô hình kiến trúc 2 Agent lặp khép kín (Closed-Loop Dual-Agent):**
  * **Agent 1 (Pipeline Runner):** Thực thi code trích xuất, kết hợp **PyMuPDF** (render DPI 200–300) và gọi mô hình **Qwen2.5-VL:7B** (chạy Local qua Ollama daemon, 14.2s/trang) trích xuất ra bảng biểu Markdown.
  * **Agent 2 (Evaluator & Fixer):** Đánh giá độc lập chất lượng bóc tách bảng biểu, phát hiện các trường hợp lệch cột / mất số âm; tự động **gắn flag** các file có vấn đề và **can thiệp sửa trực tiếp code / regex / prompt** cho Agent 1 chạy lại.
* **Gate 2:** *Bảo toàn trọn vẹn cấu trúc bảng 4 cột và phần mục thuyết minh.*

#### 🔹 Chặng 3: Kiểm Toán Kế Toán & Ràng Buộc Tất Định (Deterministic VAS Audit)
* **Quy chuẩn kế toán:** Phân loại theo Thông tư 200/2014/TT-BTC (Doanh nghiệp) và Thông tư 49/2014/TT-NHNN (Ngân hàng & Tổ chức tín dụng).
* **Đẳng thức kiểm toán tất định:**
  $$\text{Tổng Tài Sản} = \text{Nợ Phải Trả} + \text{Vốn Chủ Sở Hữu}$$
  $$\text{Lợi Nhuận Gộp} = \text{Doanh Thu Thuần} - \text{Giá Vốn Hàng Bán}$$
* **Thuật toán Auto-Fix:** 
  * Tự động phục hồi số âm ngoặc đơn: `(45.000)` $\rightarrow `-45000`$.
  * Chuẩn hóa thang đo đơn vị: Triệu VNĐ / Tỷ VNĐ / Nghìn VNĐ.
  * Tự động phát hiện lỗi in ấn vật lý của chính doanh nghiệp (như HPG Q3/2024 in nhầm 49.95B).
* **Gate 3:** *100% kỳ BCTC cân đối tài sản - nguồn vốn, 0% nợ phải trả âm vô lý.* Lưu ý: Gate 3 **không bắt được lỗi lẫn đơn vị** khi cả ba vế cùng sai một đơn vị (101/101 dòng sai đơn vị vẫn cân). Kiểm tra bổ sung đối chiếu Vietcap: cột `ocr_api_unit_error_n/_fields` trong `bctc_multimodal_dataset` (173/1.226 kỳ).

#### 🔹 Chặng 4: Cụm Phân Tán & Tóm Tắt Ngữ Nghĩa Toàn Diện (Distributed Cluster & Summary)
* **Cụm 3 Node phân tán:** `PC_Bang` (Primary OCR) + `PC_Tuan` (Semantic Extraction) + `Lap_Nam` (Validation) tăng tốc độ xử lý lên **3.2 lần**.
* **Mô hình tóm tắt:** **Qwen2.5:14B** bóc tách thảo luận ban giám đốc (MD&A), rủi ro tỷ giá, biến động ngành.
* **Zero-Corruption Gate:** Cơ chế tự động đối chiếu mọi con số trong bản tóm tắt ngược về ma trận số học gốc đã kiểm toán, loại bỏ hoàn toàn hiện tượng sinh số 0 ảo hoặc ảo giác (hallucination).
* **Gate 4:** *Zero Hallucination — Dữ liệu tóm tắt khớp 100% với số liệu kiểm toán.* Kiểm tra 2026-10-16 cho thấy gate này chưa đạt: MD&A của 69/1.226 kỳ mâu thuẫn Vietcap (50 kỳ mất đơn vị, 22 kỳ ghi số 0 giả). `finstar_train_ready_v5` đã loại MD&A của các kỳ này khỏi prompt/giải thích; `bctc_multimodal_dataset.mda_text` vẫn giữ nguyên.

#### 🔹 Chặng 5: Đóng Gói Đa Phương Thức & CSDL Sản Xuất (Production Output)
* **bctc_multimodal_dataset.parquet (1.38 MB):** Định dạng nén Snappy tối ưu hóa dung lượng bộ nhớ, chứa đầy đủ bảng Markdown, ma trận chỉ số số học và tóm tắt văn bản.
* **bctc_multimodal_dataset.csv (5.71 MB):** Dành cho kiểm tra nhanh tabular.
* **PostgreSQL Warehouse:** từ 2026-10-16 chỉ còn `finstar.train_ready_v5` (+ `finstar.train_ready_meta`) = dataset train v5; các bảng BCTC cũ (`financial_reports_quarterly`, `financial_report_features`, `financial_report_versions`) đã xóa, backup ở `11_Feature_Engineering_FinSTAR/backups/`.
* **Gate 5:** *Sẵn sàng cung cấp dữ liệu tức thì cho Multi-Agent Trading Debate và FinStar RAG Engine.*

#### 🔹 Chặng 6: Feature Engineering & Dataset FinSTAR
* Báo cáo tổng thể: [`11_Feature_Engineering_FinSTAR/README.md`](11_Feature_Engineering_FinSTAR/README.md).
* Số liệu chính lấy từ Vietcap IQ API (OCR chỉ đối chứng); 22 feature ngân hàng/phi ngân hàng, **0 qua cổng FDR** → BCTC vào model qua prompt giải thích (fact sheet + MD&A).
* Output: `BCTC_Done/finstar/finstar_train_ready_v5.parquet` (**dataset train chính thức cho 2 head**, phạm vi 2020–2026; v1–v4 giữ để so sánh). v5 sửa các lỗi audit 2026-10-16: [`reports/phase7_package_v5_report.md`](11_Feature_Engineering_FinSTAR/reports/phase7_package_v5_report.md).
* Dọn thư mục, sửa lỗi PIT và đồng bộ PostgreSQL `fin_cap`: [`CLEANUP_AND_DB_SYNC_2026_10_15.md`](11_Feature_Engineering_FinSTAR/CLEANUP_AND_DB_SYNC_2026_10_15.md).
* Giai đoạn 2 (T07–T11: rò rỉ nhãn trong giải thích, v4, thử feature sự kiện, gỡ 4 kỳ KDH gõ tay): [`GIAI_DOAN_2_DATA_FOR_2_HEADS_2026_10_15.md`](11_Feature_Engineering_FinSTAR/GIAI_DOAN_2_DATA_FOR_2_HEADS_2026_10_15.md).

---

## 🔬 2. TỔNG HỢP THỰC NGHIỆM CÁC HƯỚNG TIẾP CẬN ĐÃ THỬ

Bảng tóm tắt kết quả kiểm thử thực tế qua các giai đoạn:

| Phương pháp | Công nghệ sử dụng | Kết quả thực tế | Lý do loại bỏ / chấp thuận |
| :--- | :--- | :--- | :--- |
| **Cách 1: OCR truyền thống** | Tesseract, PaddleOCR | **Thất bại (< 15% khớp)** | Vỡ bảng 4 cột, lẫn lộn dòng, mất số âm trong ngoặc. |
| **Cách 2: PDF Stream** | pdfplumber, Camelot | **Thất bại (< 20% đọc được)** | 85% BCTC là scan photocopy giấy lấy dấu đỏ, không có text stream. |
| **Cách 3: Cloud LLM API** | GPT-4o, Claude 3.5 Sonnet | **Rào cản chi phí** | Đọc tốt nhưng chi phí > $900 (> 22 triệu VNĐ), nghẽn Rate Limit 429. |
| **Cách 4: Hybrid Local VLM (Chọn)** | **Qwen2.5-VL:7B + VAS Audit** | **Thành công 100% VAS** | **Chi phí 0 VNĐ**, tự chủ hoàn toàn trên GPU cá nhân, cân đối 100%. |

---

## 📊 3. HƯỚNG DẪN MỞ & XUẤT SƠ ĐỒ DRAW.IO

Tệp gốc: [`financial_data_pipeline.drawio`](financial_data_pipeline.drawio)
* **Tab 1 (`1. Tien Hoa Phuong Phap`):** Sơ đồ luồng so sánh trực quan các phương pháp đã thử từ thất bại đến giải pháp chọn.
* **Tab 2 (`2. Pipeline San Xuat`):** Sơ đồ 5 chặng sản xuất khép kín với các container phân cấp và Quality Gates.
* **Chất lượng kiểm định:** Đạt điểm chuẩn `validate.py --score: 0` (0 lỗi, 0 cảnh báo, 0 giao cắt).

**Cách xuất ảnh chất lượng cao:**
1. Mở [app.diagrams.net](https://app.diagrams.net/) ➔ Mở file `financial_data_pipeline.drawio`.
2. Chọn tab mong muốn ở thanh tab phía dưới.
3. Vào **File ➔ Export as ➔ PNG / SVG** (chọn Zoom 200% hoặc 300% để xuất ảnh sắc nét).
