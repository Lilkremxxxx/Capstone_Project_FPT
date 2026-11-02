# Xử lý dữ liệu

Các bước dưới đây đọc nguồn thật, nên cần file `.env` và PostgreSQL. Bước đánh dấu `main.py` chạy được bằng `python main.py data --run <tên>`. Muốn chạy thử model mà không có database, dùng `python main.py` ở thư mục gốc.

| # | Bước | Thư mục | Lệnh | Kết quả |
|---|---|---|---|---|
| 1 | OHLCV và vĩ mô (`main.py`: `ohlcv`) | `finstar/` | `python daily.py` | Giá, đặc trưng, nhãn, vĩ mô trong DB. Chạy lại một bước: `--only ohlcv_pipeline` |
| 2 | Crawl tin tức, BCTC, BCTN (`main.py`: `news`, `bctc`, `bctn`) | `Script_auto_crawl/` | `./run.sh news` | Tài liệu mới. Lịch systemd ở `Script_auto_crawl/systemd/` |
| 3 | Đọc BCTC | `bctc/` | `python financial_pipeline/main.py`, rồi `python scripts/run_ticker_batch.py` | Bảng và tóm tắt theo mã |
| 4 | Ngày công bố, chống rò rỉ thời gian | `bctc/scripts/` | `recover_publication_metadata.py`, `collect_provider_publication_dates.py`, `apply_provider_consensus.py` | Ngày công bố cho từng báo cáo |
| 5 | Đặc trưng và gói BCTC | `bctc/scripts/finstar/` | `01_` đến `10_`, theo số trong tên file | Bảng đặc trưng |
| 6 | Tin tức | `news/News_process/` | Theo từng `phase_N`, xem `news/News_process/README.md` | Tin đã lọc, phân cụm, gắn nhãn |
| 7 | BCTN và ESG | `bctn_esg/esg_bctn_pipeline/` | Xem `scripts/` và `src/` | Đặc trưng ESG |
| 8 | Ground truth và fact sheet (`main.py`: `facts`) | `ground_truth/h2_facts/` | `./build_day.sh YYYY-MM-DD` | Fact sheet đầu vào của head 2 |
| 9 | Đóng gói bảng train | `package_v4/` | `code_v4/build_labels_v4.py`, `code_v4/package_v4.py` | `ready_to_train_v4*.parquet` |
| 10 | Đặc trưng phiên live | `../03_model/live/` | `python build_live_features.py --start D --end D --out f.parquet` | Đầu vào head 1 |

`Data.md` mô tả toàn bộ dữ liệu. Báo cáo từng nguồn: `bctc/BCTC_Process/`, `news/`, `ohlcv_macro/`, `bctn_esg/`.

Các lệnh trên chép từ code và tài liệu của từng phần, chưa được chạy lại từ đầu trên máy mới. Đường dẫn trong một số script cũ vẫn theo cây thư mục lúc viết.
