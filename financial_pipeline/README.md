# Production-Grade Multi-Source Financial Document Pipeline (Vietnam Equities)

Hệ thống thu thập, xác thực, phân loại và trích xuất Báo cáo Tài chính (BCTC) và Công văn Giải trình biến động lợi nhuận cho thị trường chứng khoán Việt Nam.

Được thiết kế theo tiêu chuẩn công nghiệp với kiến trúc phân tầng đa nguồn (Multi-Source Fallback), chống sập khi bất kỳ domain nào ngừng hoạt động, tích hợp xác thực nhị phân, bóc tách không trùng lặp và truy vết nguồn gốc (Data Provenance).

---

## 📌 1. Kiến trúc Tổng thể (Architecture)

```
Target (Ticker + Year + Quarter)
           │
           ▼
FinancialDocumentResolver (Multi-Source Orchestrator)
           │
 ┌─────────┴───────────────┬────────────────────────┬──────────────────────┐
 │ [Priority 1]            │ [Priority 2]           │ [Priority 3]         │ [Priority 4]
 ▼                         ▼                        ▼                      ▼
OfficialExchangeSource    CompanyIRSource          CafeFSource            VietstockSource
(hsx.vn, hnx.vn)          (fpt.com, vinamilk...)   (MediaCDN, Ajax)       (Multi-pattern CDN)
           │
           ▼
ResilientHttpClient (Exponential Backoff, Retries 429/5xx, Polite Domain Delay)
           │
           ▼
PDFValidator (Magic Bytes %PDF check, PyMuPDF Loadability, Content-Length)
           │
           ▼
ContentDeduplicator (SHA-256 Digest + Multi-Source Record Linking)
           │
           ▼
StorageCache (Idempotent Path: data/raw/pdf/{year}/{quarter}/{ticker}/<sha256>.pdf)
           │
           ▼
PDFClassifier (Phân loại: Native Text, Scan Ảnh, Hybrid, OCR-Layered)
           │
 ┌─────────┴────────────────────────┐
 ▼                                  ▼
NativePdfExtractor (PyMuPDF)       HybridOcrExtractor (PaddleOCR / Gemini Vision)
           │
           ▼
TextNormalizer (Unicode NFC, Ligatures, Digit-Wall Matrix Filter)
           │
           ▼
SectionDetector (BẢNG CĐKT, KQKD, LƯU CHUYỂN TIỀN TỆ, THUYẾT MINH, GIẢI TRÌNH)
           │
           ▼
DatasetWriter
 ├── Canonical Parquet: data/processed/quarterly_documents.parquet
 ├── Metadata Index CSV: data/processed/quarterly_documents_metadata.csv
 ├── Compatibility CSV : data/processed/all_stocks_quarterly_texts.csv
 ├── Missing Report    : data/reports/missing_documents.csv
 ├── Coverage Report   : data/reports/coverage_report.csv
 └── Audit Manifest    : data/reports/run_manifest.json
```

---

## 🚀 2. Hướng dẫn Cài đặt & Khởi chạy

### Cài đặt thư viện:
```bash
pip install pymupdf pyyaml requests pandas pyarrow pytest Pillow
# Tùy chọn OCR offline (chạy trên máy, không tốn API key):
pip install paddlepaddle paddleocr
```

### Các lệnh chạy mẫu:

#### 1. Dry Run (Mô phỏng kiểm tra nguồn mà không tải file nặng):
```bash
python financial_pipeline/main.py --year 2026 --quarters Q1 Q2 --tickers FPT VCB HPG --dry-run
```

#### 2. Thu thập Quý cụ thể cho một nhóm mã:
```bash
python financial_pipeline/main.py --year 2026 --quarters Q1 Q2 --tickers FPT VCB MWG HPG --workers 4
```

#### 3. Chạy dải nhiều năm (Backfill 2021 -> 2026):
```bash
python financial_pipeline/main.py --from-year 2021 --to-year 2026 --quarters Q1 Q2 Q3 Q4 --workers 4
```

---

## 🛡️ 3. Quy tắc Fallback Đa tầng (Multi-Level Fallback)

1. **Level 1 (Nội bộ Source):** Tự động thử nhiều quy ước đặt tên file và sàn niêm yết (HOSE, HNX, UPCOM):
   * `.../{symbol}_Baocaotaichinh_Q{q}_{year}_Hopnhat.pdf`
   * `.../{symbol}_BCTC_Q{q}_{year}_HN.pdf`
   * `.../{symbol}_BCTC_Q{q}_{year}_Rieng.pdf`
2. **Level 2 (Đa Nguồn):** Nếu `OfficialExchange` trả lỗi (404/403) $\rightarrow$ chuyển sang `CompanyIR` $\rightarrow$ chuyển sang `CafeF` $\rightarrow$ chuyển sang `Vietstock`. Chỉ cần 1 nguồn tồn tại, pipeline sẽ hoàn tất thành công.
3. **Level 3 (Loại Báo cáo):** Ưu tiên tuyệt đối **BCTC Hợp nhất (Consolidated)**. Chỉ khi không tìm thấy bản hợp nhất mới lấy bản BCTC Riêng công ty mẹ (Parent).

---

## 📊 4. Schema Dữ liệu Chuẩn hóa (`quarterly_documents.parquet`)

| Trường dữ liệu | Kiểu | Ý nghĩa & Mục đích |
| :--- | :--- | :--- |
| `ticker` | `str` | Mã cổ phiếu (FPT, VNM, HPG...) |
| `year`, `quarter` | `int`, `str` | Năm và Quý chuẩn hóa (`Q1` .. `Q4`) |
| `document_type` | `str` | `financial_statement_consolidated` / `parent` / `explanation` |
| `is_consolidated` | `bool` | True nếu là báo cáo hợp nhất |
| `primary_source` | `str` | Nguồn tải chính (`company_ir`, `vietstock`, `cafef`...) |
| `source_url` | `str` | URL gốc chính xác để tải file |
| `source_records` | `list[dict]` | Danh sách tất cả các nguồn cùng lưu trữ bản PDF này (Deduplication) |
| `sha256` | `str` | Mã hash SHA-256 của file PDF (Truy vết nguồn gốc tuyệt đối) |
| `file_path` | `str` | Đường dẫn file PDF gốc trên ổ đĩa cục bộ |
| `page_count` | `int` | Tổng số trang tài liệu |
| `pdf_type` | `str` | `native_text_pdf`, `image_scan_pdf`, `hybrid_pdf` |
| `is_ocr_used` | `bool` | True nếu có trang sử dụng OCR |
| `quality_score` | `float` | Điểm chất lượng văn bản từ 0.0 đến 1.0 |
| `full_text` | `str` | Toàn văn báo cáo sau khi khử nhiễu layout |
| `balance_sheet_text` | `str` | Phần Bảng Cân đối kế toán / Báo cáo tình hình tài chính |
| `income_statement_text`| `str` | Phần Báo cáo Kết quả hoạt động kinh doanh |
| `cash_flow_text` | `str` | Phần Báo cáo Lưu chuyển tiền tệ |
| `notes_text` | `str` | Phần Bản Thuyết minh BCTC |
| `explanation_text` | `str` | Phần Công văn Giải trình biến động LNST |

---

## 🧪 5. Kiểm thử Tự động (Unit Tests)

Chạy bộ kiểm thử toàn diện:
```bash
PYTHONPATH=financial_pipeline pytest financial_pipeline/tests -v
```
Bao gồm:
* `test_pdf_validator.py`: Kiểm tra magic bytes `%PDF`, chặn trang HTML 404 giả danh PDF.
* `test_deduplicator.py`: Kiểm tra tính mã SHA-256 và liên kết đa nguồn cho cùng 1 file vật lý.
* `test_text_normalizer.py`: Kiểm tra Unicode NFC tiếng Việt, khử digit-walls.
* `test_section_detector.py`: Kiểm tra bóc tách 5 phần tài chính đảm bảo **100% không trùng lặp (Zero Duplication)**.
* `test_source_fallback.py`: Mô phỏng kịch bản Source A hỏng $\rightarrow$ Source B trả HTML rác $\rightarrow$ Source C tải thành công.
