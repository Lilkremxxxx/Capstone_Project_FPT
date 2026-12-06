# News daily: tin mới mỗi ngày, cùng chuẩn V2.3

> 19/10/2026, cập nhật 21/10/2026. Mục tiêu: tin mới của 48 mã ra các dòng **cùng schema và cùng cách xử lý** như `news.news_articles_v2_4` (luật V2.3: embedding bge-m3, gom cụm 0,787 không luật nhóm loại tin, NLI tiếng Việt bằng bge-m3), để dùng khi suy luận. V2.4 (dữ liệu train) giữ nguyên, không ghi vào.
>
> **Từ 21/10/2026 (`daily-b/2.0`):** lịch sử là V2.4 (`News/v2/data_v2_4/`), trong đó đã có 1.227 bài hằng ngày xử lý trước đó theo luật V2.2. Bài xử lý từ nay ghi vào `state/live_*.parquet` và bảng `news.*_live`. `state/daily_*.parquet` và `news.*_daily` (luật V2.2, `daily-b/1.0`) là bản lưu trữ, không ghi thêm.

## 1. Chạy ở đâu

**Toàn bộ chạy trên laptop của người phụ trách News** (cập nhật 19/10: không chạy trên minipc). Mỗi lần bật máy, `run_daily.py` chạy:
tầng A (crawl → làm sạch theo nguồn → lọc Phase 1 → LLM qua `agy-as accN`) → tầng B (embedding, NLI, các bước V2.1/V2.2/V2.3, gom cụm, media) → đẩy lên DB.
Máy tắt nhiều ngày thì lượt sau crawl sâu hơn để bù. Trạng thái trung gian (bảng chờ, cache lịch sử) nằm trong `News/daily/state/`.

## 2. Bảng (schema `news`, chủ: module News)

| Bảng | Khoá | Nội dung |
|---|---|---|
| (file) `state/stage.parquet` | `(url, ticker)` | Đầu ra tầng A: cột crawl + `llm_raw_json` + cột LLM đã chuẩn hoá + `stage_status` (`fetched` / `filtered_out` / `llm_done` / `llm_failed` / `processed`) + `crawled_at`, `llm_model`, `llm_at` |
| `news_articles_live` | `article_id` | Cùng 102 cột của `news_articles_v2_4` + `pipeline_version`, `crawled_at`, `processed_at` |
| `news_embeddings_live` | `article_id` | `emb vector(1024)` (bge-m3) như `news_embeddings_v2_4` |
| `news_media_attention_live` | `(ticker, trade_date, decision_regime)` | Cùng cột `news_media_attention_v2_4`. Mốc ở giáp ranh V2.4 tính lại có cả bài mới và chỉ ghi vào bảng này |
| `news_*_daily` (lưu trữ) | như trên | Bài 24/09–21/10 theo luật V2.2 (`vector(768)`); đã gộp vào V2.4 |

Ba bảng `*_live` do `stage_b.push_to_db` tạo ở lần đẩy đầu (`CREATE TABLE IF NOT EXISTS ... LIKE news.*_v2_4`; xem `stage_b.py print-ddl`).

`article_id` của tin mới: 60 bit đầu của `sha1(url + "|" + ticker)`, nên **duy nhất theo (url, ticker)**. Bài đã có trong V2.2 với cùng (url, ticker) thì bỏ qua; bài đã có trong `state/stage.parquet` cũng bỏ qua.

## 3. Các bước (bám pipeline V2, dùng lại hàm gốc khi có thể)

**Tầng A**
1. Crawl link: hàm V1 như `crawl_news.py` hiện tại (CafeF search, Vietstock API, TNCK API), vài trang đầu.
2. Tải nội dung và **làm sạch theo nguồn** như V1/V2 đã làm (không dùng một bộ trích xuất chung). Giờ CafeF lấy từ trang bài, không từ URL.
3. Lọc Phase 1 (`filter_stubs_and_dates.py`): bỏ không có giờ, ngoài khoảng năm, nội dung rỗng / trùng tiêu đề / < 600 ký tự; bỏ trang lỗi hoặc trang chặn bot.
4. LLM: `process/phase_2.../prompt_spec.format_batch_prompt` nguyên văn, lô 1–5 bài ≤ 12.000 ký tự, model `gemini-3.8-flash-low`; gọi agy kiểu `GroundTruth/scripts/13_l2_run_fast.py` (stream-json, dừng ở event `result`, kill cả process group, xoá `.db*` của cuộc gọi, cwd rỗng, chờ khi hết quota). Chuẩn hoá bằng `worker_runner.normalize_llm_record` (bản trong `process/phase_2`).
5. LLM kiểm số liệu (thay cho đối chiếu V1–V2 vì tin mới không có bản V1): bài có ít nhất một trong 4 số liệu tài chính khác 0 hoặc loại `earnings_release` → prompt `adjudicate_financials_v2_2.build_adjudication_prompt` với giá trị V1 để trống.

**Tầng B**
6. Phase 5 (`export_multimodal_dataset.py`): mask, `text_summary_*`, `is_entity_aligned`.
7. NLI (`nli_consistency_evaluator.py`): margin tiếng Việt bằng bge-m3 (cùng câu neo, làm tròn, ngưỡng; như `build_v2_3_recluster.nli_vi_bgem3`) + DeBERTa-v3-small margin → `nli_*`, `is_quality_approved`, `data_quality_flag`.
8. Lịch phiên (`vn_trading_calendar.py`, **bổ sung ngày nghỉ 2027**), cờ chủ thể / đối tác / ngành-vĩ mô / ngữ cảnh, cờ nghi rò trong phiên.
9. Embedding bge-m3 (`build_embeddings_v2_3.encode`, revision `5617a9f6`, model giữ trong bộ nhớ giữa các lần gọi). Tính trước bước 7 vì NLI dùng luôn vector này.
10. Gom cụm nhân quả theo mã, ngưỡng 0,787, không luật nhóm loại tin (`COSINE_THRESHOLD_V2_3`, `USE_FAMILY_RULE_V2_3`), nạp lại trạng thái 36 giờ gần nhất từ V2.4 + live; media attention cho các (mã, ngày) bị ảnh hưởng.
11. Hardening F2–F4, F6 (bảng `catalyst_group` cố định từ `v2_2_hardening_report.json`; giá trị lạ → `other_event`), F8.
12. Luật gắn lại nhãn (`apply_label_fixes_v2_2.apply_rules`) và áp kết quả kiểm số liệu (`merge_adjudication` + F4) → `*_fixed`, `feat_*_adj`.
13. `label_cluster_*`: tính bù sau 72 giờ (dùng tương lai, chỉ để đánh giá, không vào model).

## 4. Kiểm chất lượng

- **Thay thế V2.2** (`parity_check.py`, luật V2.2, 19/10): 200 bài V2.2, 101/101 cột khớp. Script này giờ chỉ còn để tham khảo, vì tầng B đã đổi luật.
- **Khớp V2.4** (`parity_check_v2_3.py`, 21/10): chạy tầng B trên 200 bài hằng ngày đã có trong V2.4 (lịch sử = V2.4 trừ 200 bài đó), so từng cột với V2.4:
  - cột cụm, velocity, `label_cluster_*`, bảng media (274 mốc) và 97/101 cột bài khớp tuyệt đối;
  - 4 cột điểm NLI tiếng Việt lệch tối đa 0,0003, do embedding fp16 tính theo lô khác (cosine ≥ 0,99999); `is_quality_approved` và `data_quality_flag` vẫn khớp 100%.
- **Làm sạch nội dung:** tải lại khoảng 50 URL của V2.2 bằng tầng A, so với `content` đã lưu.
- Mỗi lô ngày: kiểm kiểu `test_v2_2_dataset.py` (khoá duy nhất, không rò thời gian, enum hợp lệ).

## 5. Vận hành

- Tin chỉ được cập nhật khi máy bật. Để dùng khi suy luận lúc 14:15, máy phải chạy một lượt sau khoảng 14:00 trong ngày đó.
- Không ai ngoài module News ghi vào các bảng trên (`DB_CATALOG.md`).
