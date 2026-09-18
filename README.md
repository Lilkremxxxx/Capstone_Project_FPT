# Capstone Project FPT - Vietnam Equities Data Crawler

Hệ thống thu thập và cào dữ liệu tự động phục vụ đề tài nghiên cứu **Multi-Task Decoder-Only Transformer for Hybrid Data (Time-Series, Financial-Text, ESG)**.

Repository này đã được tinh gọn, chuyên biệt hóa 100% cho việc cào, chuẩn hóa và lưu trữ dữ liệu 3 phương thức (3 Modalities) của thị trường chứng khoán Việt Nam.

---

## 1. Cấu Trúc Thư Mục

```text
.
|-- run_daily_crawl.sh                # Script Bash chạy crawler hàng ngày
|-- CAPSTONE_MASTER_STUDY_GUIDE.md    # Cẩm nang nghiên cứu & bảo vệ đề tài Capstone
|-- crawler_Data/                     # Thư mục dữ liệu & engine cào
|   |-- crawler.py                    # Engine cào dữ liệu đa nguồn (vnstock + fallback)
|   |-- crawl_data.sh                 # Script proxy thực thi
|   |-- sync_to_postgres.py           # Tự động đồng bộ vào PostgreSQL (fin_cap)
|   |-- fix_database_nulls.py         # Kiểm tra và xử lý dữ liệu NULL
|   |-- stock_list.txt                # Danh mục mã cổ phiếu theo dõi
|   |-- categories.txt                # Phân loại cổ phiếu theo từng nhóm ngành
|   |-- requirements.txt              # Thư viện phụ thuộc (vnstock, pandas, sqlalchemy...)
|   |-- crawl_daily.log               # Nhật ký ghi nhận các lần chạy cào dữ liệu
|   |-- capstone_crawler_dataset.sqlite # Cơ sở dữ liệu SQLite offline (5 bảng)
|   |-- stock_ohlc.csv                # Modality 1: Dữ liệu nến giá OHLCV & biên độ trần/sàn
|   |-- vnindex_ohlc.csv              # Modality 1: Dữ liệu chỉ số thị trường VNINDEX
|   |-- financial_reports_quarterly.csv # Modality 2: BCTC quý & đoạn văn MD&A giải trình
|   |-- esg_metrics_yearly.csv        # Modality 3: Điểm số ESG, khí thải CO2, VNSI rổ 20
|   `-- stocks_universe.csv           # Danh mục thông tin doanh nghiệp & ngành
`-- .github/workflows/
    `-- daily-pipeline.yml            # Tự động chạy cào dữ liệu trên GitHub Actions
```

---

## 2. Hướng Dẫn Sử Dụng Bash Script Hàng Ngày

Chạy trực tiếp từ thư mục gốc của repository:

### Cào dữ liệu định kỳ hôm nay (Mặc định)
```bash
./run_daily_crawl.sh
```

### Cào toàn bộ lịch sử (Full Backfill)
```bash
./run_daily_crawl.sh --full
```

### Cào dữ liệu theo một ngày giao dịch cụ thể
```bash
./run_daily_crawl.sh --date 2026-09-18
```

### Kiểm tra trạng thái và lịch sử cào gần nhất
```bash
./run_daily_crawl.sh --status
```

### Cài đặt lịch tự động chạy hàng ngày (15:15 Thứ 2 – Thứ 6)
```bash
./run_daily_crawl.sh --install-cron
```
*(Để gỡ bỏ lịch tự động, gõ `./run_daily_crawl.sh --uninstall-cron`)*

---

## 3. Ba Phương Thức Dữ Liệu Được Cào (3 Modalities)

1. **Modality 1: Time-Series (Chuỗi thời gian giá):**
   - Nến OHLCV hàng ngày của rổ VN30 và chỉ số VNINDEX.
   - Các trường tính toán biên độ thị trường Việt Nam: Giá tham chiếu (`ref_price`), giá trần (`ceiling_price`), giá sàn (`floor_price`), giá trị khớp lệnh (`matched_value`), giao dịch khối ngoại.
2. **Modality 2: Financial Reports & Fundamentals (Văn bản tài chính & Chỉ số cơ bản):**
   - Báo cáo tài chính quý: Doanh thu, LNST, P/E, P/B, ROE, ROA, Nợ/Vốn.
   - Phần chữ định tính: Báo cáo thảo luận của ban điều hành (MD&A), thuyết minh BCTC và biên bản họp ĐHĐCĐ.
3. **Modality 3: ESG Metrics (Chỉ số Môi trường - Xã hội - Quản trị):**
   - Điểm số trụ cột E, S, G và tổng điểm ESG.
   - Phát thải CO2 Scope 1 & 2, tỷ lệ năng lượng sạch, tỷ lệ lao động nữ, tính độc lập HĐQT, kiểm toán Big 4, thuộc rổ VNSI 20.
