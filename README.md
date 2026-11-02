# FinSTAR

Mỗi phiên, với từng mã trong rổ HOSE, FinSTAR dự báo mã đó sẽ mạnh hơn, yếu hơn hay đi ngang so với thị trường trong 5 phiên tới (head 1), rồi viết lời giải thích tiếng Việt có dẫn chứng (head 2). Chỉ dùng dữ liệu có trước 14:45 của phiên đó.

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

## Bản đồ thư mục

| Thư mục | Nội dung |
|---|---|
| `01_literature_review/` | Bảng tổng quan tài liệu, bản thảo paper |
| `02_data/` | Thu thập và xử lý OHLCV, vĩ mô, BCTC, BCTN và ESG, tin tức, ground truth, đóng gói bảng train. Thứ tự chạy: `02_data/README.md` |
| `03_model/` | Code train head 1 và head 2, thí nghiệm, trọng số model, chuỗi chạy hằng ngày, live benchmark |
| `04_report/` | Báo cáo chính, chương kết quả, đề cương, slide, báo cáo từng giai đoạn |
| `05_web/` | Website FinSTAR (https://finstar.pp.ua) |
| `process_phases/` | Nhật ký công việc, bảng nhiệm vụ, danh sách thư mục đã dọn và phần đóng góp của chúng |

## Những gì không có trong repo

- Bảng train và dữ liệu thô (parquet, PDF): quá lớn, nằm trên minipc. Vì vậy train lại từ đầu cần lấy `ready_to_train_v4_4.parquet` và đặt `FINSTAR_PARQUET`.
- PDF gốc của BCTC nằm trên nhánh `crawl_bctc` qua Git LFS.
- File `.env`: mẫu ở `.env.example`.
- Tập test không được dùng cho bất kỳ lệnh nào ở trên.

## Chuỗi chạy thật mỗi ngày

`03_model/live/` là bản để đọc và để `main.py` dùng. Đường dẫn của `predict_live.py` và `gen_live_h2.py` đã trỏ về repo; các file `.ps1` vẫn ghi đường dẫn máy PC1 của nhóm. Lịch thật: 21:00 PC1 chạy head 1 rồi head 2, 07:30 minipc chạy Agent và niêm phong, 08:00 chấm điểm và đẩy lên web.
