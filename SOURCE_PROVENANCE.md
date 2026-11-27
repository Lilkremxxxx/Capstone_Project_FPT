# Nguồn gốc code trên nhánh `source`

Nhánh `source` tạo ngày 27/11/2026 từ `main` (commit e066062). Nó thêm phần code đang chạy thật mà `main` chưa có.

Mỗi file thêm hoặc cập nhật có một dòng trong `SOURCE_PROVENANCE.tsv`, gồm đường dẫn trong nhánh, máy và đường dẫn gốc, và md5 của bản gốc.
- **PC1**: các thư mục chạy thật trên PC1 (`Training_model/`, `New_method_training/`, `ground_truth_verify/`, `news_daily_pc1/`) và các thay đổi chưa commit trong `Final_Capstone/`.
- **minipc**: các thư mục cron đang chạy (`~/lb_runner/live_benchmark`, `~/FPT_Capstone/finstar`, `~/FPT_Capstone/news_daily_pc1`), chép chỉ đọc bằng ssh.

## Thêm hoặc cập nhật

| Phần | Vào đâu | Từ đâu |
|---|---|---|
| Test, audit, tài liệu, prompt và script shell của ground truth v7 | `02_data/ground_truth/ground_truth_verify/` | PC1 `ground_truth_verify/` |
| Chấm T1 trên test một lần, chuỗi chạy seed | `03_model/t1/` | PC1 `Training_model/t1/` |
| Schema PostgreSQL của OHLCV/vĩ mô (không kèm dữ liệu) | `02_data/ohlcv_macro/Data_OHLC/` | PC1 `Training_model/sources/Data_OHLC/` |
| Script chẩn đoán head 1 | `03_model/experiments/laptop_head1_xs/diag/` | PC1 `New_method_training/Seperate_task/laptop_head1_xs/diag/` |
| Task chạy hằng ngày trên PC1 (bản Task Scheduler đang chạy) | `03_model/live/run_daily.ps1`, `run_h2_cron.ps1`, `run_h2_day.ps1` | PC1 `New_method_training/Seperate_task/b2/` |
| Job OHLCV hằng ngày (`incremental.py`, `reconcile.py`, test, tài liệu) | `02_data/finstar/ohlcv/` | minipc `~/FPT_Capstone/finstar/` |
| Live benchmark: code, ledger, dự báo đã niêm phong, điểm 19 phiên | `03_model/live_benchmark/` | minipc `~/lb_runner/live_benchmark/` |
| Chuỗi tin tức hằng ngày (stage A/B) và tin tức v2 | `02_data/news/news_daily/` | minipc `~/FPT_Capstone/news_daily_pc1/` |
| Thay đổi chưa commit, và `06_demo/` | đúng chỗ cũ | PC1 `Final_Capstone/` |
| Mã nguồn LaTeX luận văn, kèm các hình mà luận văn dùng | `04_report/Thesis/` | PC1 `Final_Capstone/04_report/Thesis/` |

## Cố ý không đưa vào

- **Mọi file `.env` và thư mục `state/`.** Code đọc mật khẩu DB từ biến môi trường. Mẫu ở `.env.example`.
- **Phần Gemini/agy.** `03_model/live_benchmark/` giữ `predict_gemini.py` và `prompts/` như `main`. Không có `backfill_gemini_noweb.py`, `News/daily/agy_client.py`, `News/v2/.../run_shard_agy.py`, `lb_runner/bin/agy`. Vì thiếu `agy_client.py`, stage A của chuỗi tin tức không chạy được từ repo.
- **Dữ liệu.** Bảng train nằm trên nhánh `dataset`. CSV/SQLite của `Data_OHLC` và `out_macro/raw` không đưa vào.
- **Thư mục tạm và trọng số chưa có trong repo.** `runs/`, log, `.venv`, `unsloth_compiled_cache`, trọng số Transformer đa nhiệm (T1).
- **Skill của công cụ AI** (`BCTC_Crawler/.agents`, `.claude`) và bản sao lưu `*pre_t03`.

## Cần biết

- **`03_model/live_benchmark/score.py` được chép nguyên trạng từ minipc**, kể cả các dòng EXCLUDED cho 10–13/11 mà người khác đã thêm.
  - Lần chấm ngày 27/11 lỗi ở dòng 51, vì `predictions/2026-11-18/gemini.json` rỗng mà chưa nằm trong EXCLUDED.
  - Vì vậy `scores/` dừng ở bản 26/11 (19 phiên, 22/10–17/11). Phiên 24/11 chưa có trong ledger.
- **Đã kiểm trên nhánh này ngày 27/11:**
  - `python main.py test`: 20 đạt, 9 bỏ qua.
  - `06_demo/demo.py`: chạy hết.
  - `main.py score`: ra 19 phiên.
  - 125 file dự báo niêm phong khớp sha256 trong `ledger.jsonl`.
  - Luận văn compile ra 51 trang.
  - `02_data/finstar/ohlcv/tests/test_datafetch.py`: 12 đạt.
  - Test ground truth (`Data_GroundTruth_v7_bang/tests`): 1 đạt, 7 bỏ qua, 57 lỗi. Các test này cần `data/work/*.parquet` (dữ liệu trung gian dựng trên minipc), nên chạy ở thư mục gốc trên PC1 cũng ra đúng như vậy.
- **Các file `.ps1` vẫn ghi đường dẫn máy PC1, các file `.sh` vẫn ghi đường dẫn minipc.**
- **Có ba bản trên PC1 khác với `main` mà nhánh giữ theo `main`**, vì `main` đã sửa đường dẫn cho đúng bố cục repo: `eval_head2.py`, `tests/test_data.py`, `package_v4.py`.
