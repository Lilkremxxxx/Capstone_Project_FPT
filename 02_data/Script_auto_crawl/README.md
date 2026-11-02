# Script_auto_crawl

Crawl tự động OHLCV, BCTC, BCTN, tin tức cho 48 mã (Data_Folder/Data_News/stocks_universe.json), chạy bằng systemd --user trên minipc.
Các script chỉ là lớp bọc mỏng: gọi lại crawler đã có trong `finstar/` và `Data_Folder/`, không copy code.

| Job | Lịch (giờ VN) | Gọi gì | Kết quả |
|---|---|---|---|
| ohlcv | T2–T6 18:00, 20:00 | `finstar/deploy/run_daily.sh` (Vietcap+SSI, macro, xuất, Postgres `finstar.*`) | `Data_Folder/Data_OHLC/`, `finstar/logs/` |
| news | 06, 09, 12, 15, 18, 21h | CafeF, Vietstock, TNCK (`Data_News/v1/.../crawl_*.py`) + tải nội dung | `data/news/news_articles.parquet` |
| bctc | 21:30 hằng ngày | Vietcap IQ (BS/IS/CF/Note), CafeF công bố, PDF Vietstock/CafeF | `data/bctc/*.parquet`, `data/bctc/pdf/` |
| bctn | CN 02:00 | `BCTNupdate/src/crawler.py` + kho PDF tĩnh Vietstock | `data/bctn/<mã>/<năm>/raw.pdf`, `data/bctn/status.parquet` |

## Cài / gỡ

```bash
./install.sh            # cài pip thiếu, chép unit vào ~/.config/systemd/user, bật 4 timer, tắt timer cũ capstone-crawler
./install.sh --remove
```
Sau khi timer ohlcv chạy ổn, xóa dòng FinSTAR trong `crontab -e` (nếu để thì chạy trùng; lần sau bị flock bỏ qua).

## Chạy tay / theo dõi

```bash
./run.sh news --tickers FPT --skip-content
./run.sh bctc --tickers FPT --skip-pdf
./run.sh bctn --years 2020:2025          # tải bù BCTN một lần
systemctl --user list-timers 'auto-crawl-*'
journalctl --user -u auto-crawl@news -n 50
tail logs/run_status.log                 # mỗi lần chạy: job, mã thoát, file log
../.venv/bin/python -m pytest -q tests
```

## Dữ liệu ra (mỗi module một file riêng, cột khớp schema tương ứng trong fin_cap)

| File | Khóa | Khớp bảng fin_cap |
|---|---|---|
| `data/news/news_articles.parquet` | url, ticker | `news.news_articles`: article_id bigint (url đã có trong DB giữ id của DB, `in_db=True`), publish_time timestamptz, source, url, title, content |
| `data/bctc/vietcap_statements_quarterly.parquet` | ticker, year, quarter | `bctc`: `filing_id` = `bctc_filing_id` (vd ACB_Q2_2026) |
| `data/bctc/cafef_filings.parquet` | ticker, url | `bctc`: `filing_id` |
| `data/bctc/pdf/<năm>/<Qn>/<mã>/<sha256>.pdf` | | `bctc_pdf_sha256` |
| `data/bctn/status.parquet` | stock_id, fiscal_year | `esg.esg_report_registry_v32`: report_id, stock_id, fiscal_year, report_type, source_url, pdf_sha256 |

Không gộp: khóa và schema đích mỗi module khác nhau. Chỉ ghi parquet, không ghi DB (trừ ohlcv: FinSTAR ghi `finstar.*`).
DB đọc/ghi luôn dùng `.env` gốc của dự án (`/home/nhatbang/FPT_Capstone/.env`); `run.sh ohlcv` export biến này trước khi gọi FinSTAR.

## Giới hạn đã biết

- Không chạy bước GPU/LLM (trích ESG từ BCTN, OCR BCTC, gán nhãn/phân cụm tin).
- BCTN FY2025: có 32/48 mã. Với PDF Vietstock `*_Baocaothuongnien_*` bỏ các luật loại "quản trị"/"nghị quyết" của validator gốc (mục lục BCTN thường có). 16 mã còn lại (ACB, BVH, CII, DPM, HAG, HDB, HPG, ITA, KBC, NVL, SAB, SBT, SHB, SSI, VCB, VJC) chỉ công bố link tới web công ty / cổng SSC; HOSE API không trả link. Lý do từng mã: cột `message` trong `status.parquet`.
- PDF BCTC: đoán URL, quý chưa công bố sẽ ghi NOT_FOUND và thử lại hôm sau.
- Nội dung tin: mỗi lần tối đa 600 url; thử ngay 3 lần, sau đó 3 ngày thử lại một lần, tối đa 8 lần.
- Bài đã có không tải lại: `in_db` = url trong `news.news_articles`/`news_articles_input`/`news_context`; `in_v2` = thêm cả bộ canonical `Data_News/v2/data_v2_2/full_canonical_news_v2_2.parquet` (39.397 bài, cùng article_id với DB, đã có content). Bài mới thật = `in_v2 == False`. Bỏ tin đăng trước 2020.

## Đã chuyển sang systemd (19/10/2026)

`install.sh` đã chạy: 4 timer bật, `capstone-crawler.timer` cũ tắt, dòng FinSTAR trong crontab đã gỡ (giữ `CRON_TZ` và job backup).
