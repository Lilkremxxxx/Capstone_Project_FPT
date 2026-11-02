# HƯỚNG DẪN CHẠY FINANCIAL PIPELINE TRÊN MÁY MẠNH (HIGH-SPEC MACHINE / GPU SERVER)

Tài liệu này hướng dẫn cách triển khai và chạy pipeline thu thập, bóc tách Báo cáo tài chính (BCTC) quý trên máy chủ có cấu hình mạnh (Nhiều CPU Cores, RAM lớn, hoặc có Card đồ họa rời NVIDIA GPU).

---

## 1. Yêu cầu Hệ thống Khuyến nghị (Recommended Specs)

| Thành phần | Mức tối thiểu (Local) | Khuyến nghị cho Máy mạnh / Server |
| :--- | :--- | :--- |
| **CPU** | 4 Cores | **8 - 32 Cores** (Để chạy đa luồng 16-32 workers cùng lúc) |
| **RAM** | 8 GB | **16 - 64 GB** |
| **GPU** | Không bắt buộc | **NVIDIA GPU (CUDA >= 11.8)** nếu muốn chạy PaddleOCR Offline tốc độ cao |
| **Ổ cứng** | 20 GB trống | **100+ GB SSD/NVMe** (Để lưu trữ PDF cache và parquet) |
| **Hệ điều hành** | Linux (Ubuntu 22.04/24.04), macOS, Windows WSL2 |

---

## 2. Các Bước Triển Khai Nhanh (Quickstart)

### Bước 1: Clone Repository & Chuyển sang Branch `Bang`
```bash
git clone https://github.com/Lilkremxxxx/Capstone_Project_FPT.git
cd Capstone_Project_FPT
git checkout Bang
```

### Bước 2: Tạo Môi trường Python (Khuyến nghị Python 3.11 hoặc 3.12)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

### Bước 3: Cài đặt Dependencies
```bash
pip install -r requirements.txt
```

---

## 3. Cấu hình Biến Môi trường (.env)

Sao chép file mẫu:
```bash
cp .env.example .env
```

Mở file `.env` và cấu hình các thông số:
```env
# 1. API Key cho Gemini Multimodal Vision OCR (Dành cho trang Scan ảnh)
GEMINI_API_KEY="AIzaSy..."

# Nếu có nhiều key để xoay vòng tránh 429 quota:
GEMINI_API_KEYS="key1,key2,key3"

# Model Gemini Vision (gemini-2.0-flash là nhanh và chính xác nhất cho bảng biểu BCTC)
GEMINI_OCR_MODEL="gemini-2.0-flash"

# Số lượng luồng worker mặc định
PIPELINE_MAX_WORKERS=16
```

---

## 4. Tùy chọn Tăng tốc Phần cứng (Hardware Acceleration)

### Lựa chọn A: Dùng Cloud Gemini Vision (Khuyến nghị - Nhanh nhất & Nhẹ máy nhất)
- **Ưu điểm:** Tốc độ ~1s/trang, 0% CPU máy chủ, định dạng bảng Markdown cực kỳ sạch sẽ, không cần cài thư viện deep learning nặng.
- **Cách bật:** Chỉ cần điền `GEMINI_API_KEY` vào file `.env`. Pipeline sẽ tự động ưu tiên Gemini khi gặp trang scan.

### Lựa chọn B: Dùng Local PaddleOCR với GPU NVIDIA (Chạy Offline 100%)
Nếu máy mới của bạn có GPU NVIDIA (RTX 3090, 4090, A100, T4, L4...), bạn có thể cài PaddlePaddle GPU:
```bash
# Cài đặt CUDA toolkit tương ứng (ví dụ CUDA 11.8 hoặc 12.0)
pip install paddlepaddle-gpu paddleocr
```
Sau đó trong file `financial_pipeline/config/pipeline.yaml`, đảm bảo `paddleocr` nằm đầu danh sách fallback.

---

## 5. Lệnh Chạy Pipeline (CLI Usage)

Pipeline hỗ trợ chạy trực tiếp từ thư mục gốc thông qua script `run_pipeline.py` hoặc `scripts/run_pipeline.sh`:

### 1. Kiểm tra nhanh (Test 1 hoặc vài mã cổ phiếu):
```bash
python run_pipeline.py --tickers FPT VCB HPG --year 2025 2026 --quarters Q1 Q2 --workers 8
```

### 2. Chạy toàn bộ vũ trụ cổ phiếu (stocks_universe.json) với 16 - 32 workers:
```bash
python run_pipeline.py --year 2025 2026 --quarters Q1 Q2 Q3 Q4 --workers 16
```

### 3. Chạy theo khoảng năm (Range query):
```bash
python run_pipeline.py --from-year 2021 --to-year 2026 --quarters Q1 Q2 Q3 Q4 --workers 16
```

### 4. Chế độ Dry-Run (Chỉ kiểm tra đường link & resolve nguồn, không download PDF nặng):
```bash
python run_pipeline.py --tickers FPT --year 2026 --quarters Q1 --dry-run
```

### 5. Dùng tiện ích tự động phát hiện số Core CPU trên Linux:
```bash
bash scripts/run_pipeline.sh --tickers FPT VCB --year 2026 --quarters Q1
```

---

## 6. Chạy qua Docker Container

Nếu bạn muốn chạy trên máy chủ đám mây hoặc cluster Kubernetes/Docker:

```bash
# Build image
docker build -t financial-pipeline:latest .

# Run container
docker run --rm -v $(pwd)/data:/app/data --env-file .env financial-pipeline:latest \
    --tickers FPT VCB MWG --year 2025 2026 --quarters Q1 Q2 --workers 8
```

---

## 7. Cấu trúc Output Dữ liệu Sinh ra

Sau khi chạy xong, dữ liệu sẽ được lưu tại thư mục `data/`:

```
data/
├── pdf_cache/                         # Cache file PDF gốc theo mã băm SHA-256
├── processed/
│   ├── quarterly_documents.parquet    # Dữ liệu chuẩn hóa (Arrow/Parquet) cho ML/LLM Training
│   ├── quarterly_documents_metadata.csv # Bảng tổng hợp metadata (ticker, source, quality, v.v.)
│   └── all_stocks_quarterly_texts.csv  # File CSV tương thích ngược
└── reports/
    ├── missing_documents.csv          # Báo cáo các quý chưa có BCTC
    ├── coverage_report.csv            # Tỷ lệ bao phủ theo sàn (HOSE, HNX, UPCOM)
    └── run_manifest.json              # Nhật ký audit chi tiết từng đợt chạy
```

---

## 8. Chạy Bộ Kiểm thử (Unit Tests)

Trước khi chạy dữ liệu lớn, hãy chạy test suite để đảm bảo toàn bộ hệ thống hoạt động chính xác:
```bash
PYTHONPATH=financial_pipeline pytest financial_pipeline/tests -v
```
Toàn bộ 13 unit tests sẽ chạy trong chưa đầy 1 giây.
