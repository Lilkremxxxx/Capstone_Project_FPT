# News daily: cập nhật tin mới lên DB

Lấy tin mới của 48 mã từ 3 nguồn đã chốt (CafeF, Vietstock, Tin nhanh chứng khoán), xử lý **theo luật V2.3** (embedding bge-m3, gom cụm 0,787 không luật nhóm loại tin, NLI tiếng Việt bằng bge-m3), lịch sử là News V2.4, rồi ghi vào các bảng `news.*_live` trên `fin_cap`. Dữ liệu train (`news.*_v2_4`, `news.news_articles` V2.2 ...) **không bao giờ bị ghi**. Thiết kế chi tiết: `DESIGN.md`.

> **Từ 21/10/2026 (`pipeline_version = daily-b/2.0 (V2.3 rules)`):** 1.227 bài xử lý trước đó (24/09–21/10, luật V2.2) đã gộp vào News V2.4 (`News/v2/README_V2_4.md`). `state/daily_*.parquet` và `news.*_daily` giữ làm bản lưu trữ, không ghi thêm.

## Chạy

```bash
cd ~/Workspace/CapstoneProject/News/daily
~/miniconda3/envs/capstone/bin/python run_daily.py            # crawl → LLM → xử lý → đẩy DB
~/miniconda3/envs/capstone/bin/python run_daily.py --no-db    # không đẩy DB (lần sau có DB sẽ tự đẩy bù)
```

- **Tự chạy:** từ 02/11/2026 trên minipc + PC1 (mục "Chạy trên minipc + PC1"). Timer laptop `finstar-news-daily.timer` đã tắt, không bật lại. Ghi chú cũ: timer này chạy 10 phút sau khi đăng nhập, và 08:30, 14:00, 20:00 nếu máy đang bật. Xem: `systemctl --user list-timers finstar-news-daily.timer`; log: `journalctl --user -u finstar-news-daily -n 50`.
- **Chạy tay khi cần** (ví dụ vừa bật máy sau nhiều ngày): lệnh trên, hoặc `systemctl --user start finstar-news-daily.service`.
- Mỗi lượt giới hạn 400 lần gọi LLM; bài còn lại để lượt sau. Bù nhiều ngày: chạy lặp `bash state/fill_loop.sh` (tối đa 8 vòng, dừng khi hết bài chờ).
- Chỉ một lượt chạy một lúc (khoá `state/run_daily.lock`); lượt thứ hai tự thoát.
- Thời gian: lượt hằng ngày khoảng 5–7 phút; bù 26 ngày lần đầu (19/10/2026) khoảng 1,5 giờ.

## Một lượt làm gì

| Bước | Ở đâu | Ghi chú |
|---|---|---|
| Crawl link 3 nguồn | `stage_a.py` (hàm crawl V1 nguyên bản) | Số trang tự tăng theo số giờ từ lần crawl trước (1 → 15 trang) |
| Tải và làm sạch nội dung | `clean_sources.py` (cleaner V1 theo nguồn + `clean_article_content`) | Nghỉ 1 giây giữa các bài để không bị chặn |
| Lọc Phase 1 | `is_pure_stub` của V2 | Bỏ thông báo kèm PDF, bài < 600 ký tự, trùng tiêu đề, ngoài khoảng năm |
| LLM trích xuất + kiểm số liệu | `agy_client.py`, prompt V2 nguyên văn, model `gemini-3.8-flash-low` | 6 tài khoản `agy-as acc1..acc6`, 3 lần gọi song song mỗi tài khoản; tài khoản hết quota tuần tự bị loại |
| Xử lý sau LLM (embedding bge-m3, NLI, lịch phiên, gom cụm, media, F2–F4, F6, gắn lại nhãn, kiểm số liệu) | `stage_b.py`, `v2_steps.py` (hàm V2/V2.3 nguyên bản) | GPU nếu còn ≥ 2 GB trống, không thì CPU. Model bge-m3 ở `~/models/bge-m3` (không có thì tải theo revision) |
| Đẩy DB | `stage_b.push_to_db` | Upsert theo khoá, chạy lại không tạo trùng |
| Tính bù `label_cluster_*` | `stage_b.py backfill-labels` | Cho bài đã quá 72 giờ (dùng tương lai, chỉ để đánh giá) |

## Bảng trên DB (schema `news`)

| Bảng | Khoá | Nội dung |
|---|---|---|
| `news_articles_live` | `article_id` | 102 cột như `news_articles_v2_4` + `pipeline_version`, `crawled_at`, `processed_at` |
| `news_embeddings_live` | `article_id` | `vector(1024)` (bge-m3) |
| `news_media_attention_live` | `(ticker, trade_date, decision_regime)` | như `news_media_attention_v2_4` |
| `news_*_daily` | như trên | Lưu trữ: bài 24/09–21/10 theo luật V2.2, `vector(768)`; đã nằm trong V2.4 |

Lần đẩy đầu tiên tự tạo ba bảng `*_live` (`CREATE TABLE IF NOT EXISTS ... LIKE news.*_v2_4`; xem `python stage_b.py print-ddl`).

- Bài dùng được cho model: `is_useful and is_company_subject and is_quality_approved and not is_suspected_intraday_lookahead`.
- `article_id` của tin mới = 60 bit đầu của `sha1(url|ticker)`, không trùng id V2.2.
- Kiểm nhanh: `select count(*), max(publish_time) from news.news_articles_live;`
- Toàn bộ tin dùng được = `news.news_articles_input_v2_4` cộng `news.news_articles_live`.

## Chạy trên minipc + PC1

| Máy | Lúc | Việc |
|---|---|---|
| minipc, cron | 19:00 T2–T6 | `chay_stage_a.sh`: crawl + LLM bằng các tài khoản agy đã đăng nhập ở đó. Giữ bản gốc `state/stage.parquet` |
| PC1, task `FinSTAR_NewsDaily` | 20:00 T2–T6 | `chay_news.ps1`: tải `stage.parquet`, embed, gom cụm, media, đẩy DB, rồi `mark_processed.py` báo minipc |

PC1 không cần cài agy. Dùng môi trường riêng `.venv`, không đụng env `finstar`. `live_*`, `history_cache_*`, `ohlcv_cache` do PC1 giữ. Báo minipc mà lỗi thì không mất gì: bài giữ `llm_done`, lượt sau xử lý lại, DB upsert theo `article_id`.

Gói nằm ở minipc `~/FPT_Capstone/news_daily_pc1`; minipc chạy luôn tại thư mục này. Từ 02/11/2026 laptop không còn chạy tự động. Gói không chứa mật khẩu DB.

Cài trên PC1, làm theo thứ tự:

1. **Tải về:** `scp -r minipc:FPT_Capstone/news_daily_pc1 "D:\Learning\FPT\Semester 9\AI Capstone\"`
2. **Cài và kiểm tra:** trong thư mục vừa tải, chạy `pwsh -File cai_dat.ps1`. Lần đầu tải vài GB (torch, bge-m3, DeBERTa). Phải thấy `KẾT QUẢ: tất cả đạt`.
3. **Chạy thử một lượt:** `pwsh -File chay_news.ps1`, xem `chay_news.log` có dòng `xong`.
4. **Đặt lịch:** `pwsh -File cai_dat.ps1 -DatLich`.

Log: minipc `chay_stage_a.log`, PC1 `chay_news.log`, `News\daily\state\logs\`. PC1 phải bật trước khoảng 20:45 để head 1 lúc 21:00 thấy tin của phiên.

## Trạng thái và file (`state/`, không vào git)

| File | Nội dung |
|---|---|
| `stage.parquet` | Mọi cặp (url, mã) đã crawl và trạng thái: `pending_fetch` → `fetched` / `filtered_out` → `llm_done` / `llm_failed` → `processed` |
| `live_*.parquet` | Bản cục bộ của 3 bảng `*_live` |
| `daily_*.parquet` | Lưu trữ (luật V2.2, đã gộp vào V2.4), không ghi thêm |
| `history_cache_v2_4*`, `ohlcv_cache.parquet`, `known_v2_2.parquet` | Cache lịch sử V2.4 (gom cụm, media), OHLCV (F4), danh sách bài đã có trong V2.2 |
| `pg.env` | Thông tin đăng nhập DB (chmod 600) |
| `logs/`, `fill_loop.log` | Log từng lượt |

Đếm trạng thái: `python -c "import pandas as pd; print(pd.read_parquet('state/stage.parquet').stage_status.value_counts())"`.

## Xử lý sự cố

- **Hết quota:** tài khoản hết quota 5 giờ thì nghỉ; hết quota tuần thì bị loại trong lượt đó. Bài còn lại chờ lượt sau.
- **Dừng giữa chừng:** dừng theo PID chính xác (`ps -eo pid,args | awk '$3=="run_daily.py"'`), rồi dọn các tiến trình `agy` còn treo (kill theo process group) và file hội thoại `.db*` mới của chúng trong `~/.agy_profiles/accN/.gemini/antigravity-cli/conversations/`. Không dùng `pgrep -f` với chuỗi chung chung vì sẽ khớp cả shell đang chạy.
- **Mất kết nối khi tải bài:** bài giữ `pending_fetch`, lượt sau tải lại (tối đa 4 lần).
- **Lịch nghỉ 2027:** Tết và Giỗ Tổ 2027 trong `v2_steps.py` là dự kiến; cập nhật khi sàn công bố lịch chính thức.

## Kiểm chất lượng đã làm

- Làm sạch nội dung: tải lại 32 bài V2.2, 31 khớp nội dung đã lưu (bỏ qua khoảng trắng).
- Xử lý sau LLM, luật V2.2 (19/10): chạy lại 200 bài V2.2 qua `stage_b`, 101/101 cột khớp tuyệt đối (`parity_check.py`, nay chỉ để tham khảo).
- Xử lý sau LLM, luật V2.3 (21/10, `parity_check_v2_3.py`): 200 bài hằng ngày đã có trong V2.4, lịch sử = V2.4 trừ 200 bài đó.
  - Cụm, velocity, `label_cluster_*`, media (274 mốc) và 97/101 cột khớp tuyệt đối.
  - 4 cột điểm NLI tiếng Việt lệch ≤ 0,0003 do embedding fp16 tính theo lô khác (cosine ≥ 0,99999). `is_quality_approved` khớp 100%.
- Test: `python -m pytest -q tests/` (56 passed, 2 skipped).
- Luật gắn lại nhãn số 4 của V2.2 chỉ khớp chữ không dấu (kiểu chuỗi pyarrow); stage B giữ nguyên hành vi này để tin mới nhất quán với dữ liệu train. Sửa ở phiên bản V2.3.
