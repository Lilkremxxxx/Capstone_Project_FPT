# FinSTAR

Mỗi phiên, với từng mã trong rổ HOSE, FinSTAR dự báo mã đó sẽ mạnh hơn hay yếu hơn thị trường trong 5 phiên tới (head 1; hai lớp), rồi viết lời giải thích tiếng Việt có dẫn chứng (head 2). Chỉ dùng dữ liệu có trước 14:45 của phiên đó.

## Chạy thử trên máy của bạn

Cần Python 3.11 trở lên. Không cần database, minipc hay GPU.

```bash
pip install -r requirements.txt
python main.py
```

Lệnh này kiểm tra môi trường, dùng model thật tính lại 47 mã của phiên 30/10/2026, đối chiếu với file đã niêm phong, in lời giải thích của FPT và bảng điểm.

| Lệnh | Việc làm |
|---|---|
| `python main.py predict --session 2026-10-29` | Head 1 tính lại một phiên (22/10 đến 30/10) và đối chiếu file niêm phong |
| `python main.py explain --ticker HPG` | Đọc lời giải thích đã niêm phong của một mã |
| `python main.py explain --generate` | Head 2 sinh lại lời giải thích. Cần GPU và `pip install -r requirements-head2.txt` |
| `python main.py score` | Điểm benchmark FinSTAR, Agent và hai mốc đơn giản |
| `python main.py test` | Chạy bộ test. Test cần bảng train sẽ tự bỏ qua |
| `python main.py data` | Liệt kê các bước xử lý dữ liệu |

Kết quả được ghi vào `outputs/`. `--generate` tải model gốc Qwen2.5-1.5B từ Hugging Face ở lần chạy đầu.

## Đọc theo thứ tự

Bắt đầu từ [`04_report/FINSTAR_BAN_CUOI.md`](04_report/FINSTAR_BAN_CUOI.md), bản tổng hợp cuối cùng. Sau đó, tuỳ phần cần xem:

| Phần | Tài liệu |
|---|---|
| Đề tài, tổng quan tài liệu | `04_report/Phase_Reports/_src/phase1.md`, `01_literature_review/` |
| Dữ liệu | `04_report/Phase_Reports/_src/phase2.md`, `02_data/Data.md`, `02_data/README.md` |
| Giá và vĩ mô | `02_data/ohlcv_macro/00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md` |
| BCTC | `02_data/bctc/BCTC_Process/README.md`, `02_data/bctc/BCTC_Process/EXPERIMENTATION_LOG_AND_EVOLUTION.md` |
| Tin tức | `02_data/news/BAO_CAO_PIPELINE_XU_LY_DU_LIEU_NEWS.md` |
| BCTN và ESG | `02_data/bctn_esg/Phase_Process/` |
| Mô hình | `04_report/Phase_Reports/_src/phase3.md`, `04_report/BAO_CAO_CHINH.md` |
| Kết quả | `04_report/CHUONG_KET_QUA.md` |
| Live benchmark | `03_model/live_benchmark/PROTOCOL.md`, `03_model/live_benchmark/scores/SUMMARY.md` |
| Website | `05_web/docs/PLAN.md`, `05_web/docs/deploy.md` |
| Nhật ký làm việc | `process_phases/README.md`, `process_phases/task_board.md` |
| Hướng đã thử | `process_phases/thu_muc_da_don.md`, `process_phases/training/` |

## Bản đồ thư mục

| Thư mục | Nội dung |
|---|---|
| `01_literature_review/` | Bảng tổng quan tài liệu, bản thảo paper |
| `02_data/` | Thu thập và xử lý OHLCV, vĩ mô, BCTC, BCTN và ESG, tin tức, ground truth, đóng gói bảng train. Thứ tự chạy: `02_data/README.md` |
| `03_model/` | Code train head 1 và head 2, thí nghiệm, trọng số model, chuỗi chạy hằng ngày, live benchmark |
| `04_report/` | Báo cáo chính, chương kết quả, đề cương, slide, báo cáo từng giai đoạn |
| `05_web/` | Website FinSTAR (https://finstar.pp.ua) |
| `06_demo/` | Mở cho hội đồng: `demo.py` chạy thử trên dữ liệu mẫu (train/val), bảng nối mục luận văn với code |
| `process_phases/` | Nhật ký công việc, bảng nhiệm vụ, danh sách thư mục đã dọn và phần đóng góp của chúng |

Nhánh `source` (27/11/2026) = `main` + phần code chạy thật mà `main` còn thiếu: test và audit ground truth, chuỗi tin tức hằng ngày (`02_data/news/news_daily/`), chấm test một lần của T1, live benchmark bản minipc (19 phiên), mã nguồn LaTeX luận văn (`04_report/Thesis/`). Từng file lấy từ máy nào: `SOURCE_PROVENANCE.md`.

## Những gì không có trong repo

- Bảng train và dữ liệu thô (parquet, PDF): quá lớn, nằm trên minipc. Vì vậy train lại từ đầu cần lấy `ready_to_train_v4_4.parquet` và đặt `FINSTAR_PARQUET`.
- PDF gốc của BCTC nằm trên nhánh `crawl_bctc` qua Git LFS.
- File `.env`: mẫu ở `.env.example`.
- Tập test không được dùng cho bất kỳ lệnh nào ở trên.

## Chuỗi chạy thật mỗi ngày

`03_model/live/` là bản để đọc và để `main.py` dùng. Đường dẫn của `predict_live.py` và `gen_live_h2.py` đã trỏ về repo; các file `.ps1` vẫn ghi đường dẫn máy PC1 của nhóm. Lịch thật: 21:00 PC1 chạy head 1 rồi head 2, 07:30 minipc chạy Agent và niêm phong, 08:00 chấm điểm và đẩy lên web.
