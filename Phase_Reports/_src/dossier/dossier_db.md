# Hồ sơ dữ kiện cơ sở dữ liệu FinSTAR (`fin_cap`)

**Ngày chạy:** 2026-10-30, khoảng 22:10–22:20 giờ Việt Nam. Phần bổ sung và kiểm lại chạy lúc 2026-10-31 01:18; các chỉ số chính không đổi giữa hai lần. **Nguồn:** Postgres 15.15 + pgvector 0.8.1 trong docker trên minipc, DB `fin_cap`.

**Cách lấy số:** mọi con số lấy từ truy vấn thật qua `pg_common.connect(readonly=True)`, đã kiểm `transaction_read_only = on` ở từng lượt, `statement_timeout = 120000`. Không ghi vào DB, không đọc `.env`. Tất cả bảng dưới 5 triệu dòng nên số dòng là đếm thật (`count(*)`), không dùng ước lượng `reltuples`.

**Quy ước:** dấu chấm ngăn hàng nghìn, dấu phẩy thập phân, ngày dạng ISO. Nhãn `label_direction`: **-1 = FLAT, 0 = DOWN, 1 = UP**. Với split `test` chỉ có số dòng và khoảng ngày; mọi truy vấn nhãn và cột suy ra từ nhãn đều có `WHERE split IN ('train','val')` ngay trong SQL. Các con số gộp mọi split trong comment của bảng (như số dòng `head2_mask` hay số nhãn đổi toàn bảng) cố ý không chép vào đây.

## 1. Danh sách schema

| Schema | Bảng | View | Dung lượng | % DB | Vai trò |
|---|--:|--:|--:|--:|---|
| `finstar_gt` | 8 | 0 | 7,15 GB | 84,5% | Bảng huấn luyện và ground truth, đóng băng (mẫu đến 2026-09-16) |
| `news` | 14 | 2 | 758,9 MB | 8,8% | Tin tức: bản V2.2, V2.4 và luồng `_daily`, `_live` |
| `bctc` | 2 | 0 | 352,0 MB | 4,1% | Bảng mẫu của nhóm BCTC; không có số liệu BCTC thô |
| `public` | 8 | 0 | 87,0 MB | 1,0% | Bảng cũ, phạm vi mã rộng hơn; không còn ghi mới |
| `finstar` | 9 | 0 | 73,1 MB | 0,8% | Pipeline hằng ngày: OHLCV, đặc trưng, nhãn, vĩ mô (đến 2026-10-30) |
| `esg` | 9 | 0 | 52,2 MB | 0,6% | BCTN/ESG bản v32 |
| `benchmark` | 7 | 1 | 1,1 MB | 0,0% | Live benchmark từ phiên 2026-10-22 |

Tổng: 7 schema người dùng, 57 bảng, 3 view. Toàn bộ DB `fin_cap` là 8.659 MB theo `pg_database_size` (gồm cả phần hệ thống). Extension: `vector` 0.8.1, `pg_trgm`, `btree_gin`.

Theo comment bảng, dữ liệu `esg` được khôi phục ngày 17/10 từ bản chụp sau sự cố xoá schema `finstar`; các bảng `news`, `bctc`, `esg` hiện nạp từ parquet có ghi sha256 trong comment.

## 2. Từng bảng và view

`Khoá` là khoá chính khai báo trong DB. Nếu không có, ghi khoá logic đã kiểm tính duy nhất bằng truy vấn. Khoảng ngày lấy theo cột ngày chính ghi trong ngoặc.

### Schema `finstar`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `annual_summary` | 336 | 13 | 64 kB | `stock_id, year` | 2020-01-02 → 2026-10-30 (first/last_date) | 48 | Tổng hợp theo (mã, năm): lợi suất, biến động, sụt giảm tối đa |
| `dim_stock` | 48 | 6 | 32 kB | `stock_id` | 2020-01-02 → 2026-10-30 (first/last_date) | 48 | Danh mục mã: sàn hiện tại, ngày đầu/cuối, số phiên |
| `features_daily` | 81.744 | 27 | 17,5 MB | `stock_id, date` | 2020-01-02 → 2026-10-30 (date) | 48 | Đặc trưng kỹ thuật cho mô hình và cờ thiếu |
| `features_explain` | 81.744 | 14 | 12,1 MB | `stock_id, date` | 2020-01-02 → 2026-10-30 (date) | 48 | Đặc trưng kỹ thuật dùng cho phần giải thích |
| `labels` | 76.565 | 9 | 9,4 MB | `stock_id, date` | 2020-05-04 → 2026-10-23 (date) | 48 | Nhãn của pipeline hằng ngày (`y_5d`, `y_5d_rel`, `is_flat`), split riêng |
| `macro_daily` | 1.703 | 47 | 1,4 MB | `date` | 2020-01-02 → 2026-10-30 (date) | — | Vĩ mô ghép theo phiên, đã căn theo thời điểm công bố; có `text_vi` |
| `macro_events` | 371 | 9 | 144 kB | `event_date, type, name` | 2014-11-22 → 2026-10-29 (event_date) | — | Sự kiện vĩ mô: điều chỉnh giá xăng dầu, lãi suất điều hành |
| `macro_series` | 22.926 | 11 | 5,2 MB | `series, obs_date` | 2014-11-22 → 2026-10-30 (obs_date) | — | Chuỗi vĩ mô thô dạng dài (series, obs_date), có ngày dùng được `avail_date` |
| `ohlcv_daily` | 81.744 | 45 | 27,2 MB | `stock_id, date` | 2020-01-02 → 2026-10-30 (date) | 48 | Giá, khối lượng, nước ngoài, sổ lệnh, các cờ đối chiếu nguồn theo (mã, ngày) |

### Schema `finstar_gt`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `ground_truth_final` | 79.676 | 120 | 1,16 GB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | v6 + v7 + `fact_sheet_vi` + `head2_mask` |
| `ground_truth_final_v8` | 79.676 | 120 | 1,16 GB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | Cùng cột với `ground_truth_final`, dựng trên v8 (News V2.3) |
| `ground_truth_v6` | 79.676 | 96 | 571,2 MB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | Ground truth v6: nhãn, đầu vào số, đích văn bản cũ |
| `ground_truth_v7` | 79.676 | 33 | 1000,3 MB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | Ground truth v7: giải thích tiếng Việt, audit C1–C7, đoạn lớp 1, bộ chọn sự kiện |
| `ground_truth_v8` | 79.676 | 33 | 1000,9 MB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | Như v7 nhưng dựng trên News V2.3 |
| `sbv_policy_rate_events` | 17 | 11 | 32 kB | `series, decision` | 2019-09-16 → 2023-06-19 (effective_date) | — | Quyết định lãi suất tái cấp vốn, tái chiết khấu 2019–2023 |
| `train_table_v3` | 79.676 | 120 | 1,16 GB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | `ground_truth_final_v8`, thay vector 8 ô bằng `tabular_safe_vector` 6 ô (bỏ ô rò rỉ) |
| `train_table_v4_1` | 79.676 | 127 | 1,16 GB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | v3 + nhãn head 1 v4 + ground truth v9. Bảng huấn luyện mới nhất trong DB |

### Schema `news`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `news_articles` | 20.764 | 102 | 135,3 MB | `article_id` | 2020-01-01 → 2026-09-24 (publish_time) | 48 | Tin công ty V2.2, sẵn sàng huấn luyện (lưu trữ) |
| `news_articles_daily` | 1.227 | 105 | 14,6 MB | `article_id` | 2026-09-24 → 2026-10-21 (publish_time) | 47 | Tin mới sau V2.2, không phải dữ liệu huấn luyện (lưu trữ) |
| `news_articles_input` (view) | 20.764 | 98 | 0 | — | 2020-01-01 → 2026-09-24 (publish_time) | 48 | View V2.2, bỏ 4 cột `label_cluster_*` |
| `news_articles_input_v2_4` (view) | 21.389 | 98 | 0 | — | 2020-01-01 → 2026-10-21 (publish_time) | 48 | View V2.4, bỏ 4 cột `label_cluster_*`. Dùng làm đầu vào |
| `news_articles_live` | 358 | 105 | 3,6 MB | `article_id` | 2026-10-21 → 2026-10-28 (publish_time) | 39 | Tin mới cho live benchmark |
| `news_articles_v2_4` | 21.389 | 102 | 139,4 MB | `article_id` | 2020-01-01 → 2026-10-21 (publish_time) | 48 | Tin công ty V2.4 (bản hiện hành): V2.3 + tin hằng ngày 24/09–21/10 |
| `news_context` | 4.070 | 103 | 28,7 MB | không; logic `article_id` | 2020-01-07 → 2026-09-24 (publish_time) | 48 | Tin đối tác và ngành V2.2 |
| `news_context_v2_4` | 4.358 | 103 | 30,5 MB | không; logic `article_id` | 2020-01-07 → 2026-10-21 (publish_time) | 48 | Tin đối tác và ngành V2.4 |
| `news_embeddings` | 39.397 | 2 | 159,3 MB | `article_id` | — | — | Vector 768 chiều, bkai vietnamese-bi-encoder |
| `news_embeddings_daily` | 1.227 | 2 | 9,4 MB | `article_id` | — | — | Vector 768 chiều cho tin `_daily` |
| `news_embeddings_live` | 358 | 2 | 3,2 MB | `article_id` | — | — | Vector 1024 chiều cho tin `_live` |
| `news_embeddings_v2_4` | 40.624 | 2 | 218,0 MB | `article_id` | — | — | Vector 1024 chiều, bge-m3, phủ toàn bộ tập canonical |
| `news_media_attention` | 32.444 | 21 | 8,2 MB | `ticker, trade_date, decision_regime` | 2020-01-02 → 2026-09-25 (trade_date) | 48 | Độ chú ý truyền thông V2.2 |
| `news_media_attention_daily` | 725 | 21 | 264 kB | `ticker, trade_date, decision_regime` | 2026-09-24 → 2026-10-21 (trade_date) | 47 | Độ chú ý của tin `_daily` |
| `news_media_attention_live` | 212 | 21 | 128 kB | `ticker, trade_date, decision_regime` | 2026-10-21 → 2026-10-29 (trade_date) | 38 | Độ chú ý của tin `_live` |
| `news_media_attention_v2_4` | 33.153 | 21 | 8,3 MB | `ticker, trade_date, decision_regime` | 2020-01-02 → 2026-10-21 (trade_date) | 48 | Độ chú ý truyền thông V2.4 theo (mã, phiên, chế độ) |

### Schema `bctc`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `train_ready_meta` | 1 | 5 | 16 kB | không (1 dòng) | 2026-10-16 → 2026-10-16 (loaded_at) | — | Hash parquet và scaler của `train_ready_v5` |
| `train_ready_v5` | 79.676 | 25 | 351,9 MB | `sample_id` | 2020-01-02 → 2026-09-16 (date) | 48 | Bảng mẫu nhóm BCTC, mỗi mẫu một dòng: nhãn, vector số, cửa sổ OHLCV, định danh và hash kỳ BCTC đang hiệu lực |

### Schema `esg`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `esg_boolean_evidence_v32` | 1.415 | 15 | 328 kB | không; logic (`report_id`, `feature_name`) | — | 48 | Bằng chứng cho 5 chỉ tiêu có/không: trạng thái, trang, trích dẫn |
| `esg_canonical_raw_v32` | 283 | 75 | 200 kB | không; logic `report_id` | 2021-01-14 → 2026-06-26 (published_at) | 48 | Chỉ tiêu ESG gốc theo báo cáo, có cột trạng thái và cờ từng chỉ tiêu |
| `esg_daily_asof_estimated_v32` | 76.001 | 41 | 26,0 MB | không; logic (`stock_id`, `prediction_date`) | 2020-05-04 → 2026-10-07 (prediction_date) | 48 | Như bản strict nhưng cho phép ngày ước tính (chỉ để phân tích độ nhạy) |
| `esg_daily_asof_strict_v32` | 76.001 | 41 | 23,5 MB | không; logic (`stock_id`, `prediction_date`) | 2020-05-04 → 2026-10-07 (prediction_date) | 48 | Đặc trưng ESG theo phiên, chỉ dùng ngày công bố đã xác minh (bản chính) |
| `esg_dataset_manifest_v32` | 1 | 7 | 48 kB | không (1 dòng) | 2026-10-16 → 2026-10-16 (created_at) | — | Manifest của bộ dữ liệu ESG v32 |
| `esg_evidence_contexts_v32` | 283 | 6 | 584 kB | `report_id` | — | — | Ngữ cảnh 0–4 đoạn cho mỗi báo cáo, kèm thẻ trích dẫn |
| `esg_evidence_corpus_v32` | 2.202 | 11 | 1,3 MB | không; logic `evidence_id` | — | 47 | Kho câu bằng chứng theo trụ E/S/G |
| `esg_features_report_level_v32` | 283 | 32 | 88 kB | không; logic `report_id` | — | 48 | Đặc trưng ESG đã chuẩn hoá theo báo cáo |
| `esg_report_registry_v32` | 283 | 27 | 168 kB | không; logic `report_id` | 2021-01-14 → 2026-06-26 (published_at) | 48 | Sổ đăng ký báo cáo thường niên: URL, hash PDF, ngày công bố, trạng thái xác minh |

### Schema `benchmark`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `outcomes` | 47 | 7 | 32 kB | `session, ticker` | 2026-10-22 → 2026-10-22 (session) | 47 | Kết quả thực 5 phiên: lợi suất, vượt trội, sigma, nhãn v4 |
| `predictions` | 1.081 | 10 | 824 kB | `session, ticker, system` | 2026-10-22 → 2026-10-29 (session) | 47 | Dự báo theo (phiên, mã, hệ thống): nhãn, 3 xác suất, giải thích |
| `predictions_void` | 141 | 11 | 112 kB | không; logic (`session`, `ticker`, `system`) | 2026-10-22 → 2026-10-22 (session) | 47 | Dự báo bị huỷ, có `void_tag` |
| `scores_cumulative` | 4 | 11 | 32 kB | `system` | 2026-10-30 → 2026-10-30 (updated_at) | — | Điểm cộng dồn theo hệ thống, có CI |
| `scores_paired` | 7 | 10 | 32 kB | `system, baseline` | 2026-10-30 → 2026-10-30 (updated_at) | — | So cặp hệ thống với mốc so sánh, có CI |
| `scores_session` | 4 | 9 | 32 kB | `session, system` | 2026-10-22 → 2026-10-22 (session) | — | Điểm theo (phiên, hệ thống) |
| `sessions` | 6 | 3 | 32 kB | `session` | 2026-10-22 → 2026-10-29 (session) | — | Mỗi phiên đã niêm phong một dòng: giờ niêm phong, hash file |
| `v_compare` (view) | 282 | 14 | 0 | — | 2026-10-22 → 2026-10-22 (session) | 47 | View đặt gemini cạnh team theo (phiên, mã), kèm kết quả |

### Schema `public`

| Bảng | Dòng | Cột | Dung lượng | Khoá | Khoảng ngày | Số mã | Mô tả |
|---|--:|--:|--:|---|---|--:|---|
| `esg_addon` | 283 | 48 | 3,2 MB | `stock_id, year` | 2026-10-13 → 2026-10-13 (updated_at) | 48 | Nguồn ESG cũ, gồm điểm và văn bản trích |
| `esg_audit_discrepancies` | 1.518 | 15 | 848 kB | `discrepancy_id` | 2026-10-10 → 2026-10-10 (verified_at) | 48 | Sai khác phát hiện khi kiểm định ESG |
| `esg_evidence_units` | 1.916 | 20 | 1,4 MB | `evidence_id` | 2026-10-10 → 2026-10-10 (created_at) | 47 | Câu bằng chứng ESG cũ |
| `esg_metrics_yearly` | 293 | 23 | 600 kB | `id` | 2026-09-18 → 2026-10-10 (created_at) | 51 | Điểm ESG theo năm, 51 mã |
| `macro_indicators` | 2.677 | 7 | 416 kB | `date` | 2016-01-04 → 2026-09-23 (date) | — | Vĩ mô cũ: DXY, US10Y, Brent, USD/VND |
| `stock_ohlc` | 28.391 | 20 | 62,6 MB | `stock_id, Ngay` | 2023-01-03 → 2026-10-02 (Ngay) | 29 | OHLC cũ, 29 mã, từ 2023 |
| `stock_prices_vnstock` | 119.093 | 9 | 17,8 MB | `ticker, time` | 2016-01-04 → 2026-09-23 (date) | 48 | Giá cũ từ vnstock, 48 mã, từ 2016 |
| `stocks` | 227 | 8 | 112 kB | `stock_id` | 2006-11-15 → 2015-01-01 (first_trading_date) | 227 | Danh mục 227 mã, gồm công ty, ngành, VN30, VNSI |

### Nhóm cột chính của các bảng quan trọng

- **`finstar_gt.train_table_v4_1` (127 cột):** định danh `sample_id`, `ticker`, `date`, `split`, `prediction_at`; nhãn `label_direction`, `label_v3_old`, `label_abs_5d`, `excess_return_5d`, `excess_return_5d_clip`, `forward_return_5d`, `sigma_idio60`, `head1_mask`, `limit_lock_t`, `label_end_date`; đầu vào số dạng mảng `ohlcv_window` (60×5), `tabular_safe_vector` và `tabular_safe_mask` (6), `macro_tabular` (12); nhóm `bctc_*`, `raw_*`, `media_*`, `esg_*`; danh sách tin `news_all_article_ids`, `news_selected_article_ids`, `news_catalyst_types`; đích và audit `explanation_vi`, `explanation_source`, `audit_ok`, `audit_failed`, `kich_ban`, `nguoc_kich_ban`; lớp 1 `gt_*_vi`, `n_facts_*`; đầu vào văn bản `fact_sheet_vi`; `head2_mask`.
- **`finstar.ohlcv_daily` (45 cột):** giá `open`, `high`, `low`, `close`, `avg_price`, `ref_price`, `ceiling_price`, `floor_price`, `adj_close_pit`; khối lượng `volume`, `matched_value`, `deal_volume`, `deal_value`; nước ngoài `foreign_*`; sổ lệnh `buy_order_*`, `sell_order_*`; quy mô `shares_outstanding`, `market_cap`, `adv20`; nguồn và cờ `src_*`, `flag_*`, `m_foreign`.
- **`finstar.features_daily` (27 cột):** sổ lệnh `obi5`, `szr5`; xu hướng `ret5`, `ma20gap`, `ma20_50`, `mom_120_20`, `dist_hi252`, `dist_lo252`; biến động và thanh khoản `vol20`, `bbw`, `logval20`, `volratio`; thị trường `size`, `beta60`, `rs20`; nước ngoài `fnet5`, `fown`, `fown_chg20`; cờ `m_*`.
- **`finstar.macro_daily` (47 cột):** biến đổi `fx_*`, `usd_*`, `brent_*`, `spx_*`, `vni_*`; mức giá `*_level`; giá xăng dầu `e5ron92_price`, `do005s_price`; `policy_rate_refi`; tuổi dữ liệu `*_age_days`; cờ `m_*`; văn bản `text_vi`.
- **`news.news_articles_v2_4` (102 cột):** định danh `article_id`, `ticker`, `publish_time`, `source`, `url`; nội dung `title`, `content`, `sum_event_vi`, `sum_context_vi`, `sum_transmission_vi`, `text_summary_vi`; phân loại `catalyst_type_fixed`, `growth_direction_fixed`, `catalyst_group`; số trích xuất `feat_*` kèm `mask_*`; số đã hiệu chỉnh `feat_*_adj`; kiểm định `nli_*`, `is_quality_approved`; thời điểm `effective_trade_date`, `market_session_regime`; cụm `cluster_id_causal`, `cluster_size_causal`; cột nhãn phụ `label_cluster_*` (không được dùng làm đầu vào).
- **`news.news_media_attention_v2_4` (21 cột):** khoá (`ticker`, `trade_date`, `decision_regime`); số tin, tỷ lệ tin hữu ích, số nguồn, HHI nguồn, tốc độ tin 30/60 phút, cờ loại tin.
- **`esg.esg_daily_asof_strict_v32` (41 cột):** `stock_id`, `prediction_date`, `report_id`, `report_available`, `report_age_days`, `pit_mode_used`; `state_*`, `norm_*`, `log_*`, `delta_*` kèm `mask_*`; cờ trụ `mask_pillar_E`, `mask_pillar_S`, `mask_pillar_G`.
- **`bctc.train_ready_v5` (25 cột):** nhãn và lợi suất; `tabular_feature_vector` (8 ô), `tabular_mask_vector` (8), `ohlcv_window` (60×5), `macro_tabular` (12); `bctc_filing_id`, `bctc_version_id`, `bctc_published_at`, `bctc_available_at`, `bctc_publication_status`, `bctc_pdf_sha256`, `bctc_payload_sha256`, `bctc_age_days`.
- **`finstar.labels` (9 cột):** `sample_id`, `stock_id`, `date`, `y_5d`, `y_5d_rel`, `fwd_ret_5d`, `is_flat`, `label_end_date`, `split`.
- **`finstar.features_explain` (14 cột):** `stock_id`, `date`, `rsi14`, `macd_h`, `pctb`, `ma50gap`, `obv20`, `fnet20`, `rng20`, `downvol20`, `ret1`, `ret20`, `ret60`, `obc5`.
- **`finstar.macro_series` (11 cột):** `series`, `obs_date`, `value`, `unit`, `source`, `source_url`, `fetched_at`, `published_at`, `verified`, `flag`, `avail_date`.
- **`esg.esg_report_registry_v32` (27 cột):** `report_id`, `stock_id`, `fiscal_year`, `report_type`, `source_url`, `pdf_sha256`, `published_at`, `effective_session`, `publication_status`, `publication_verified`, `estimated_available_at`, `verification_confidence`.
- **`benchmark.predictions` (10 cột):** `session`, `ticker`, `system`, `label`, `p_flat`, `p_down`, `p_up`, `explanation`, `started_at`, `file_sha256`.
- **`benchmark.outcomes` (7 cột):** `session`, `ticker`, `end_date`, `fwd_pct`, `excess_pct`, `sigma_pct`, `label`.

## 3. Kiểm kê theo 5 nguồn đầu vào

| Nguồn | Bảng chính | Dòng | Khoảng ngày | Số mã |
|---|---|--:|---|--:|
| OHLCV | `finstar.ohlcv_daily` | 81.744 | 2020-01-02 → 2026-10-30 | 48 |
| BCTC | `bctc.train_ready_v5` | 79.676 dòng mẫu, 1.110 kỳ | công bố 2020-04-20 → 2026-09-07 | 48 |
| BCTN/ESG | `esg.esg_report_registry_v32` | 283 báo cáo | công bố 2021-01-14 → 2026-06-26 | 48 |
| Tin tức | `news.news_articles_v2_4` | 21.389 | 2020-01-01 → 2026-10-21 | 48 |
| Vĩ mô | `finstar.macro_series`, `finstar.macro_daily` | 22.926 quan sát, 1.703 phiên | 2014-11-22 → 2026-10-30 | không theo mã |

### 3.1. OHLCV

Bảng chính: `finstar.ohlcv_daily`, bảng cân đối 48 mã × 1.703 phiên = 81.744 dòng.

| Năm | Dòng | Phiên | Mã | Dòng không giao dịch |
|--:|--:|--:|--:|--:|
| 2020 | 12.096 | 252 | 48 | 28 |
| 2021 | 12.000 | 250 | 48 | 9 |
| 2022 | 11.952 | 249 | 48 | 0 |
| 2023 | 11.952 | 249 | 48 | 0 |
| 2024 | 12.000 | 250 | 48 | 69 |
| 2025 | 11.952 | 249 | 48 | 249 |
| 2026 | 9.792 | 204 | 48 | 204 |

Tỷ lệ NULL trên `finstar.ohlcv_daily`:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `open` | 81.185 | 559 | 0,7% |
| `high` | 81.185 | 559 | 0,7% |
| `low` | 81.185 | 559 | 0,7% |
| `close` | 81.185 | 559 | 0,7% |
| `volume` | 81.185 | 559 | 0,7% |
| `matched_value` | 81.185 | 559 | 0,7% |
| `adj_close_pit` | 81.185 | 559 | 0,7% |
| `foreign_buy_val` | 81.185 | 559 | 0,7% |
| `foreign_owned_pct` | 80.999 | 745 | 0,9% |
| `buy_order_count` | 81.012 | 732 | 0,9% |
| `market_cap` | 81.185 | 559 | 0,7% |
| `shares_outstanding` | 81.744 | 0 | 0,0% |

559 dòng thiếu giá trùng đúng tổng số dòng `flag_no_trade = 1`. Riêng ITA chiếm 522 dòng, từ 2024-09-26 đến 2026-10-30; các mã còn lại mỗi mã không quá 10 dòng. Không có NaN ở 9 cột đã kiểm.

Tỷ lệ NULL trên `finstar.features_daily`. Cờ `m_*` theo năm cho thấy phần thiếu tập trung ở năm 2020 và 2024–2026:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `obi5` | 81.010 | 734 | 0,9% |
| `ret5` | 80.916 | 828 | 1,0% |
| `ma20gap` | 80.140 | 1.604 | 2,0% |
| `mom_120_20` | 75.408 | 6.336 | 7,8% |
| `vol20` | 80.092 | 1.652 | 2,0% |
| `beta60` | 77.892 | 3.852 | 4,7% |
| `rs20` | 80.092 | 1.652 | 2,0% |
| `fnet5` | 80.965 | 779 | 1,0% |
| `fown` | 80.999 | 745 | 0,9% |
| `fown_chg20` | 80.002 | 1.742 | 2,1% |

Bảng cũ cùng loại dữ liệu, ngày cuối đã dừng và không có dòng ghi mới (`pg_verify.py` vẫn đọc để đếm):

- `public.stock_prices_vnstock`: 119.093 dòng, 48 mã, 2016-01-04 → 2026-09-23.
- `public.stock_ohlc`: 28.391 dòng, 29 mã, 2023-01-03 → 2026-10-02.

### 3.2. BCTC

DB **không có số liệu BCTC thô**. `bctc.train_ready_v5` chỉ giữ định danh, hash, ngày công bố và tuổi của kỳ đang hiệu lực theo từng mẫu. Bản gốc nằm ngoài DB (`BCTC_Crawler`, thư mục crawl trên minipc). Trong bảng huấn luyện có thêm `bctc_npat_yoy_pct`.

| Năm | Dòng mẫu | Dòng có kỳ BCTC | Kỳ hiệu lực trong năm | Kỳ công bố trong năm | Mã có kỳ |
|--:|--:|--:|--:|--:|--:|
| 2020 | 12.068 | 7.827 | 129 | 129 | 48 |
| 2021 | 11.991 | 11.991 | 216 | 168 | 48 |
| 2022 | 11.952 | 11.952 | 230 | 183 | 48 |
| 2023 | 11.952 | 11.952 | 216 | 168 | 48 |
| 2024 | 11.926 | 11.926 | 219 | 172 | 48 |
| 2025 | 11.703 | 11.703 | 219 | 172 | 47 |
| 2026 | 8.084 | 8.084 | 165 | 118 | 47 |

Tổng: 1.110 kỳ, 1.110 phiên bản, 1.105 PDF khác nhau, 48 mã. Số kỳ mỗi mã: thấp nhất 15, trung vị 24, cao nhất 26.

Theo quý: Q1 311, Q2 301, Q3 270, Q4 228. Theo năm tài chính: 2020: 166, 2021: 177, 2022: 168, 2023: 177, 2024: 174, 2025: 166, 2026: 82.

Mã thiếu theo năm tài chính: năm 2025 thiếu ITA; năm 2026 thiếu ITA, SBT, SSI, VCI, VND (năm 2026 chưa hết). Ít kỳ nhất: ITA 15 kỳ, VND 18 kỳ.

Nguồn ngày công bố:

| Trạng thái | Độ chính xác | Dòng mẫu | Kỳ |
|---|---|--:|--:|
| `PROVIDER_CONSENSUS` | date | 71.788 | 1.050 |
| NULL | NULL | 4.241 | 0 |
| `VERIFIED_PDF_DISCLOSURE` | date | 2.345 | 37 |
| `VERIFIED_OFFICIAL_PDF` | timestamp | 695 | 14 |
| `VERIFIED_OFFICIAL_PDF` | date | 607 | 9 |

Tỷ lệ NULL trên `bctc.train_ready_v5`:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `bctc_filing_id` | 75.435 | 4.241 | 5,3% |
| `bctc_version_id` | 75.435 | 4.241 | 5,3% |
| `bctc_published_at` | 75.435 | 4.241 | 5,3% |
| `bctc_available_at` | 75.435 | 4.241 | 5,3% |
| `bctc_published_precision` | 75.435 | 4.241 | 5,3% |
| `bctc_publication_status` | 75.435 | 4.241 | 5,3% |
| `bctc_pdf_sha256` | 75.435 | 4.241 | 5,3% |
| `bctc_payload_sha256` | 75.435 | 4.241 | 5,3% |
| `bctc_age_days` | 75.435 | 4.241 | 5,3% |
| `tabular_feature_vector` | 79.676 | 0 | 0,0% |
| `ohlcv_window` | 79.676 | 0 | 0,0% |
| `macro_tabular` | 79.676 | 0 | 0,0% |

4.241 dòng NULL là các mẫu trước khi có kỳ BCTC đầu tiên; mẫu sớm nhất có kỳ là ngày 2020-04-21. `bctc_npat_yoy_pct` trong `train_table_v4_1` có 67.704/79.676 giá trị, NULL 15,0%.

### 3.3. BCTN/ESG

Theo năm tài chính (`esg_report_registry_v32`, chỉ có loại `ANNUAL_REPORT`):

| Năm TC | Báo cáo | Mã | Có ngày công bố | Đã xác minh |
|--:|--:|--:|--:|--:|
| 2020 | 46 | 46 | 44 | 44 |
| 2021 | 48 | 48 | 45 | 45 |
| 2022 | 48 | 48 | 41 | 41 |
| 2023 | 48 | 48 | 45 | 45 |
| 2024 | 47 | 47 | 46 | 46 |
| 2025 | 46 | 46 | 46 | 46 |

Theo năm công bố: 2021: 44, 2022: 45, 2023: 41, 2024: 45, 2025: 46, 2026: 46, không rõ: 16.

Năm tài chính 2026 chưa có báo cáo, và không có báo cáo nào công bố trong năm 2020. Mã thiếu báo cáo: năm 2020 thiếu DCM, ITA; năm 2024 thiếu GAS; năm 2025 thiếu ITA, SBT. Mã có dưới 6 báo cáo: ITA (4), DCM (5), GAS (5), SBT (5). `esg_evidence_corpus_v32` không có câu nào của DGC.

Số báo cáo mỗi mã: thấp nhất 4, trung vị 6, cao nhất 6. 267/283 báo cáo có ngày công bố đã xác minh.

| Trạng thái công bố | Độ chính xác | Báo cáo |
|---|---|--:|
| `VERIFIED_OFFICIAL_EXCHANGE` | DAY | 199 |
| `VERIFIED_OFFICIAL_REGULATOR` | DAY | 62 |
| `UNVERIFIED` | UNKNOWN | 16 |
| `VERIFIED_IN_DOCUMENT` | DAY | 3 |
| `REVISION` | DAY | 3 |

16 báo cáo `UNVERIFIED` theo năm tài chính: 2020: BID, SHB; 2021: HDB, ITA, SAB; 2022: CII, HAG, HAH, HDB, ITA, SAB, VHM; 2023: HSG, ITA, PLX; 2024: ITA.

Đặc trưng theo phiên, bản strict và bản estimated:

| Năm | Dòng | Strict: có báo cáo | Strict: mã có báo cáo | Estimated: có báo cáo | Estimated: mã có báo cáo |
|--:|--:|--:|--:|--:|--:|
| 2020 | 8.083 | 0 | 0 | 0 | 0 |
| 2021 | 11.615 | 7.798 | 44 | 8.086 | 46 |
| 2022 | 11.933 | 11.509 | 47 | 11.801 | 48 |
| 2023 | 11.952 | 11.703 | 47 | 11.952 | 48 |
| 2024 | 11.926 | 11.750 | 47 | 11.926 | 48 |
| 2025 | 11.703 | 11.703 | 47 | 11.703 | 47 |
| 2026 | 8.789 | 8.789 | 47 | 8.789 | 47 |

Hai bảng này đến `prediction_date` 2026-10-07, bắt đầu từ 2020-05-04. Năm 2020 chưa có báo cáo vì báo cáo sớm nhất có hiệu lực từ 2021-01-15.

Tỷ lệ NULL trên `esg_canonical_raw_v32` (283 báo cáo):

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `published_at` | 267 | 16 | 5,7% |
| `effective_session` | 267 | 16 | 5,7% |
| `board_size` | 195 | 88 | 31,1% |
| `board_meetings` | 99 | 184 | 65,0% |
| `total_employee_count` | 77 | 206 | 72,8% |
| `training_hours_per_emp` | 22 | 261 | 92,2% |
| `independent_board_ratio` | 164 | 119 | 42,0% |
| `female_board_ratio` | 45 | 238 | 84,1% |
| `board_attendance_rate` | 75 | 208 | 73,5% |
| `female_workforce_ratio` | 63 | 220 | 77,7% |
| `employee_turnover_rate` | 17 | 266 | 94,0% |
| `has_ghg_inventory` | 283 | 0 | 0,0% |
| `audit_scope1_tco2e_raw` | 54 | 229 | 80,9% |

Tỷ lệ NULL trên `esg_daily_asof_strict_v32`:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `report_id` | 63.252 | 12.749 | 16,8% |
| `fiscal_year` | 63.252 | 12.749 | 16,8% |
| `effective_session` | 63.252 | 12.749 | 16,8% |
| `report_age_days` | 63.252 | 12.749 | 16,8% |
| `norm_female_workforce_ratio` | 13.094 | 62.907 | 82,8% |
| `norm_independent_board_ratio` | 35.753 | 40.248 | 53,0% |
| `norm_board_attendance_rate` | 16.185 | 59.816 | 78,7% |
| `norm_female_board_ratio` | 10.229 | 65.772 | 86,5% |
| `log_total_employee_count` | 17.256 | 58.745 | 77,3% |
| `log_board_size` | 42.687 | 33.314 | 43,8% |
| `delta_independent_board_ratio` | 22.931 | 53.070 | 69,8% |

**Ở ESG, `mask = 1` nghĩa là thiếu**, ngược với tin tức: `mask_female_workforce_ratio = 1` trùng đúng 62.907 dòng NULL của `norm_female_workforce_ratio`, và mọi dòng chưa có báo cáo đều có cờ trụ bằng 1. Mức có dữ liệu thực trên 76.001 dòng: có báo cáo 83,2%, trụ E 46,0%, trụ S 31,5%, trụ G 59,2%.

Năm chỉ tiêu có/không không dùng NULL mà dùng trạng thái `UNKNOWN`, nên phải đọc riêng:

| Chỉ tiêu | TRUE | UNKNOWN | Tỷ lệ UNKNOWN |
|---|--:|--:|--:|
| `has_ghg_inventory` | 54 | 229 | 80,9% |
| `has_gri_standards` | 100 | 183 | 64,7% |
| `has_independent_assurance` | 3 | 280 | 98,9% |
| `has_renewable_energy` | 63 | 220 | 77,7% |
| `has_sdgs_alignment` | 66 | 217 | 76,7% |

Bằng chứng: trụ G 1.192 câu, trụ E 769 câu, trụ S 241 câu. `esg_evidence_contexts_v32`: 247/283 báo cáo có đoạn ngữ cảnh, tổng 819 đoạn.

### 3.4. Tin tức

| Năm | Tin V2.4 | Tin V2.2 | Tin ngữ cảnh V2.4 | Dòng media V2.4 | Mã (tin V2.4) |
|--:|--:|--:|--:|--:|--:|
| 2020 | 1.819 | 1.816 | 294 | 2.996 | 48 |
| 2021 | 2.521 | 2.507 | 388 | 3.651 | 48 |
| 2022 | 2.720 | 2.704 | 525 | 4.109 | 48 |
| 2023 | 2.968 | 2.941 | 602 | 4.667 | 48 |
| 2024 | 3.399 | 3.378 | 766 | 5.583 | 48 |
| 2025 | 3.860 | 3.819 | 806 | 6.357 | 48 |
| 2026 | 4.102 | 3.599 | 977 | 5.790 | 48 |

Số tin V2.4 mỗi mã: thấp nhất 134 (BVH), trung vị 391, cao nhất 1.188 (MWG). Nguồn: cafef_search 11.108, tinnhanhchungkhoan 5.689, vietstock 4.592.

`news_context_v2_4`: 3.118 tin ngành/vĩ mô và 1.240 tin đối tác. `news_articles_v2_4` chỉ gồm tin đã lọc: 100% `is_useful` và `is_quality_approved`, 15.678 cụm tin, 1.094 tin tổng hợp nhiều mã, 0 tin nghi nhìn trước.

Nhóm sự kiện (12 nhóm lớn nhất): earnings_release 6.635, ownership_change 3.987, operational_expansion 3.837, dividend_issuance 1.821, debt_issuance 811, business_partnership 705, management_change 693, legal_penalty 607, m_and_a 575, debt_redemption 500, equity_issuance 454, macro_industry 366.

Tỷ lệ NULL trên `news_articles_v2_4`. Không có NULL, không có NaN ở 12 cột số đã kiểm, không có chuỗi rỗng ở 4 cột văn bản:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `title` | 21.389 | 0 | 0,0% |
| `content` | 21.389 | 0 | 0,0% |
| `sum_event_vi` | 21.389 | 0 | 0,0% |
| `text_summary_vi` | 21.389 | 0 | 0,0% |
| `catalyst_type_fixed` | 21.389 | 0 | 0,0% |
| `growth_direction_fixed` | 21.389 | 0 | 0,0% |
| `nli_consensus_score` | 21.389 | 0 | 0,0% |
| `cluster_id_causal` | 21.389 | 0 | 0,0% |
| `effective_trade_date` | 21.389 | 0 | 0,0% |
| `feat_net_profit_vnd_adj` | 21.389 | 0 | 0,0% |
| `feat_revenue_vnd_adj` | 21.389 | 0 | 0,0% |
| `feat_yoy_growth_pct_adj` | 21.389 | 0 | 0,0% |
| `feat_deal_value_vnd` | 21.389 | 0 | 0,0% |

**NULL 0% không có nghĩa là đủ dữ liệu.** Ở tin tức, `mask = 1` là có giá trị; số liệu trích xuất thiếu được ghi là 0 với `mask_* = 0`. Đã kiểm trên 2 cột: mọi dòng `mask = 0` đều có giá trị bằng 0. Mức có dữ liệu thực:

| Cờ | Tin có giá trị | Tỷ lệ |
|---|--:|--:|
| `mask_net_profit_adj` | 7.297 | 34,1% |
| `mask_revenue_adj` | 7.955 | 37,2% |
| `mask_pre_tax_profit_adj` | 3.364 | 15,7% |
| `mask_yoy_growth_adj` | 8.541 | 39,9% |
| `mask_cash_dividend` | 1.946 | 9,1% |
| `mask_stock_dividend` | 1.728 | 8,1% |
| `mask_shares_volume` | 6.828 | 31,9% |
| `mask_deal_value` | 6.098 | 28,5% |
| `mask_ownership_pct_target` | 3.954 | 18,5% |
| `mask_ownership_pct_change` | 2.604 | 12,2% |

Độ phủ tin trên từng mẫu của `train_table_v4_1` (cột đầu vào, không liên quan nhãn):

| Năm | Mẫu | Có tin trong 5 phiên | Tỷ lệ | Có dòng media | Tỷ lệ |
|--:|--:|--:|--:|--:|--:|
| 2020 | 12.068 | 4.809 | 39,8% | 1.777 | 14,7% |
| 2021 | 11.991 | 5.562 | 46,4% | 2.118 | 17,7% |
| 2022 | 11.952 | 5.665 | 47,4% | 2.407 | 20,1% |
| 2023 | 11.952 | 6.065 | 50,7% | 2.742 | 22,9% |
| 2024 | 11.926 | 6.440 | 54,0% | 3.269 | 27,4% |
| 2025 | 11.703 | 6.915 | 59,1% | 3.657 | 31,2% |
| 2026 | 8.084 | 5.173 | 64,0% | 2.790 | 34,5% |

Toàn bảng: 51,0% mẫu có tin trong 5 phiên, 23,5% mẫu có dòng media.

Luồng sau khi chốt V2.4:

- `news_articles_daily`: 1.227 tin, 2026-09-24 → 2026-10-21, lưu trữ; 485 tin đã vào V2.4.
- `news_articles_live`: 358 tin, 2026-10-21 → 2026-10-28, 39 mã; không trùng tin nào với V2.4.

### 3.5. Vĩ mô

| Năm | Phiên `macro_daily` | Quan sát `macro_series` | Số chuỗi | Sự kiện `macro_events` | Thiếu FX | Thiếu giá xăng dầu |
|--:|--:|--:|--:|--:|--:|--:|
| 2020 | 252 | 2.868 | 14 | 16 | 0 | 56 |
| 2021 | 250 | 2.850 | 14 | 4 | 0 | 205 |
| 2022 | 249 | 2.879 | 14 | 42 | 0 | 35 |
| 2023 | 249 | 3.000 | 14 | 50 | 6 | 20 |
| 2024 | 250 | 3.037 | 14 | 64 | 1 | 0 |
| 2025 | 249 | 2.990 | 14 | 82 | 103 | 4 |
| 2026 | 204 | 2.539 | 14 | 52 | 0 | 4 |

`m_usd`, `m_brent`, `m_spx`, `m_vni` bằng 0 ở mọi năm. Cờ `m_*` = 1 nghĩa là thiếu: tổng `m_fx` = 110 và `m_petrol` = 324 khớp đúng số NULL của `fx_level` và `e5ron92_price`; `m_orderbook` = 734 cũng khớp số NULL của `obi5` trong `features_daily`.

| Chuỗi | Quan sát | Từ | Đến | Đơn vị | Nguồn | Độ trễ `avail_date` (ngày, trung vị) |
|---|--:|---|---|---|---|--:|
| `brent` | 1.991 | 2018-12-03 | 2026-10-30 | USD/thùng | Yahoo:BZ=F | 1 |
| `brent_clean` | 1.991 | 2018-12-03 | 2026-10-30 | chỉ số (USD/thùng, neo ngày đầu) | Yahoo:BZ=F | 1 |
| `do005s_retail` | 208 | 2014-11-22 | 2026-10-29 | VND/lít | MOIT:thông báo điều hành giá xăng dầu | 1 |
| `dxy` | 1.990 | 2018-12-03 | 2026-10-30 | chỉ số | Yahoo:DX-Y.NYB | 1 |
| `e5ron92_retail` | 161 | 2018-01-04 | 2026-10-29 | VND/lít | MOIT:thông báo điều hành giá xăng dầu | 1 |
| `ref_fred_DCOILBRENTEU` | 2.000 | 2018-12-03 | 2026-10-27 | USD/thùng | FRED:DCOILBRENTEU | 14 |
| `ref_fred_DTWEXBGS` | 1.970 | 2018-12-03 | 2026-10-23 | chỉ số | FRED:DTWEXBGS | 1 |
| `ref_fred_SP500` | 1.986 | 2018-12-03 | 2026-10-28 | điểm | FRED:SP500 | 1 |
| `ref_yahoo_VND=X` | 2.059 | 2018-12-03 | 2026-10-30 | VND/USD | Yahoo:VND=X | 1 |
| `spx` | 1.987 | 2018-12-03 | 2026-10-29 | điểm | Yahoo:^GSPC | 1 |
| `usdvnd_sbv` | 1.584 | 2018-12-01 | 2026-10-30 | VND/USD | SBV:ty-gia-trung-tam | 0 |
| `usdvnd_vcb_sell` | 1.513 | 2020-02-03 | 2026-10-29 | VND/USD | VCB:exchangerates:sell | 1 |
| `usdvnd_vcb_transfer` | 1.513 | 2020-02-03 | 2026-10-29 | VND/USD | VCB:exchangerates:transfer | 1 |
| `vnindex` | 1.973 | 2018-12-03 | 2026-10-30 | điểm | vnstock:VCI:VNINDEX | 0 |

Các chuỗi `ref_*` có cờ `reference_only`. Chỉ hai chuỗi giá bán lẻ xăng dầu có `verified = 1`.

Tỷ lệ NULL trên `finstar.macro_daily`:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `fx_level` | 1.593 | 110 | 6,5% |
| `usd_level` | 1.703 | 0 | 0,0% |
| `brent_level` | 1.703 | 0 | 0,0% |
| `spx_level` | 1.703 | 0 | 0,0% |
| `vni_level` | 1.703 | 0 | 0,0% |
| `e5ron92_price` | 1.379 | 324 | 19,0% |
| `do005s_price` | 1.379 | 324 | 19,0% |
| `policy_rate_refi` | 841 | 862 | 50,6% |
| `vni_ret5` | 1.703 | 0 | 0,0% |
| `text_vi` | 1.703 | 0 | 0,0% |

Tỷ lệ NULL trên `finstar.macro_series`:

| Cột | Có giá trị | NULL | Tỷ lệ NULL |
|---|--:|--:|--:|
| `value` | 22.926 | 0 | 0,0% |
| `unit` | 22.926 | 0 | 0,0% |
| `source` | 22.926 | 0 | 0,0% |
| `source_url` | 22.926 | 0 | 0,0% |
| `published_at` | 4.979 | 17.947 | 78,3% |
| `avail_date` | 22.926 | 0 | 0,0% |
| `flag` | 8.422 | 14.504 | 63,3% |

- Thiếu FX tập trung năm 2025: 103 phiên từ 2025-01-06 đến 2025-06-10.
- `policy_rate_refi` chỉ bắt đầu từ 2023-06-19. `finstar_gt.sbv_policy_rate_events` (17 quyết định, 2019-09-16 → 2023-06-19) lấp khoảng trước đó.
- `macro_events`: `fuel_price` 369 sự kiện (2014-11-22 → 2026-10-29), `policy_rate` 2 sự kiện (2023-06-19 → 2023-06-19).
- `avail_date` lớn hơn ngày chạy là bình thường: bằng ngày quan sát cộng độ trễ, như chuỗi tham chiếu FRED Brent trễ 14 ngày.
- `public.macro_indicators` (bảng cũ): 2.677 dòng, 2016-01-04 → 2026-09-23.

## 4. `finstar_gt`: bảng huấn luyện và ground truth

| Bảng | Dòng | Cột | Dung lượng | Khác biệt |
|---|--:|--:|--:|---|
| `train_table_v3` | 79.676 | 120 | 1,16 GB | Như `ground_truth_final_v8`, đổi 2 cột `tabular_*` thành `tabular_safe_*` |
| `train_table_v4_1` | 79.676 | 127 | 1,16 GB | Thêm 7 cột so với v3: `label_v3_old`, `excess_return_5d_clip`, `sigma_idio60`, `head1_mask`, `limit_lock_t`, `label_abs_5d`, `label_end_date` |
| `ground_truth_final` | 79.676 | 120 | 1,16 GB | Cùng tên cột với `_v8`, nhưng `_v8` dựng trên News V2.3 |

Số dòng theo split, giống hệt nhau ở cả 8 bảng: `train_table_v3`, `train_table_v4_1`, `ground_truth_final`, `ground_truth_final_v8`, `ground_truth_v6`, `ground_truth_v7`, `ground_truth_v8`, `bctc.train_ready_v5`:

| Split | Dòng | Tỷ lệ | Từ | Đến | Phiên | Mã |
|---|--:|--:|---|---|--:|--:|
| `train` | 59.889 | 75,2% | 2020-01-02 | 2024-12-31 | 1250 | 48 |
| `embargo_1` | 235 | 0,3% | 2025-01-02 | 2025-01-08 | 5 | 47 |
| `val` | 5.358 | 6,7% | 2025-01-09 | 2025-06-30 | 114 | 47 |
| `embargo_2` | 235 | 0,3% | 2025-07-01 | 2025-07-07 | 5 | 47 |
| `test` | 13.959 | 17,5% | 2025-07-08 | 2026-09-16 | 297 | 47 |

`finstar.labels` có split khác: `train` 55.274 dòng (2020-05-04 → 2024-12-24); `none` 940 dòng (2024-12-25 → 2025-07-07); `val` 5.123 dòng (2025-01-09 → 2025-06-23); `test` 15.228 dòng (2025-07-08 → 2026-10-23). Bảng này cập nhật mỗi ngày nên split test của nó dài hơn bản đóng băng và **không dùng thay được** cho `finstar_gt`.

Phân bố nhãn **chỉ trên train và val**:

| Bảng | Split | Dòng | FLAT (-1) | DOWN (0) | UP (1) |
|---|---|--:|--:|--:|--:|
| `train_table_v4_1` | train | 59.889 | 15.864 (26,5%) | 21.651 (36,2%) | 22.374 (37,4%) |
| `train_table_v4_1` | val | 5.358 | 1.399 (26,1%) | 1.928 (36,0%) | 2.031 (37,9%) |
| `train_table_v4_1`, `head1_mask = 1` | train | 58.894 | 15.620 (26,5%) | 21.282 (36,1%) | 21.992 (37,3%) |
| `train_table_v4_1`, `head1_mask = 1` | val | 5.358 | 1.399 (26,1%) | 1.928 (36,0%) | 2.031 (37,9%) |
| `train_table_v3` | train | 59.889 | 15.864 (26,5%) | 21.687 (36,2%) | 22.338 (37,3%) |
| `train_table_v3` | val | 5.358 | 1.756 (32,8%) | 1.724 (32,2%) | 1.878 (35,1%) |
| `ground_truth_final` | train | 59.889 | 15.864 (26,5%) | 21.687 (36,2%) | 22.338 (37,3%) |
| `ground_truth_final` | val | 5.358 | 1.756 (32,8%) | 1.724 (32,2%) | 1.878 (35,1%) |

- Quy tắc v4 theo comment của bảng: FLAT nếu `|excess| < 0,2707 × sigma_idio60 × √5`, dùng `adj_close_pit`, 5 phiên giao dịch. Lấy nhãn thì phải có `head1_mask = 1`.
- v3 và `ground_truth_final` trùng nhãn 100% trên train và val. Nhãn v4 trùng v3: train 55.745/59.889 (93,1%), val 4.845/5.358 (90,4%).
- `head1_mask = 0`: 995 dòng train, 0 dòng val.
- `head2_mask = true` trong `train_table_v4_1`: train 59.623, val 5.303.
- `limit_lock_t = 1`: train 2.436, val 234.
- `audit_ok = true`: train 99,65%, val 99,05%.
- `explanation_source`: train `l2` 58.688; train `l2_retry` 958; train `template` 243; val `l2` 5.228; val `l2_retry` 76; val `template` 54.
- `finstar.labels.y_5d_rel` là nhãn 2 lớp, khác hệ `finstar_gt`: train 0/1 = 27.843/27.431, val 0/1 = 2.621/2.502.

## 5. `benchmark` (live benchmark)

- **Số phiên đã niêm phong:** 6, từ 2026-10-22 đến 2026-10-29. Lần niêm phong gần nhất: 2026-10-30 07:39.
- **Số hệ thống:** 4 (`gemini`, `naive_flat`, `naive_momentum`, `team`).
- **Dự báo:** 1.081 dòng, 47 mã.
- **Dòng đã chấm:** 188 = 47 mã × 4 hệ thống, chỉ phiên 2026-10-22 (kết thúc 2026-10-29). Bảng `outcomes` có 47 dòng.
- **Dự báo đã huỷ:** 141 dòng thẻ `v1` của phiên 2026-10-22, 47 dòng mỗi hệ `gemini`, `naive_flat`, `naive_momentum`. Bảng này tách riêng, không tính vào 1.081 dòng trên.

| Phiên | Niêm phong | gemini | naive_flat | naive_momentum | team | team có giải thích | Đã có kết quả |
|---|---|--:|--:|--:|--:|--:|---|
| 2026-10-22 | 2026-10-22 23:08 | 47 | 47 | 47 | 47 | 47 | có |
| 2026-10-23 | 2026-10-26 07:30 | 0 | 47 | 47 | 47 | 47 | chưa |
| 2026-10-26 | 2026-10-27 07:36 | 47 | 47 | 47 | 47 | 47 | chưa |
| 2026-10-27 | 2026-10-28 07:38 | 47 | 47 | 47 | 47 | 47 | chưa |
| 2026-10-28 | 2026-10-29 07:36 | 47 | 47 | 47 | 47 | 0 | chưa |
| 2026-10-29 | 2026-10-30 07:39 | 47 | 47 | 47 | 47 | 0 | chưa |

- Không có `gemini` ở phiên 2026-10-23: `BAO_CAO_TONG_HOP.md` ghi loại khỏi chấm vì `agy` tự cập nhật giữa lúc chạy, 0/47.
- `team` có giải thích ở 4/6 phiên. Ghi chú dự án cho biết head 2 lỡ phiên 28/10 và 29/10 vì PC1 bị tắt các đêm đó; hai phiên đã niêm phong không có giải thích, `h2_day.log` ghi bỏ qua phiên 29/10.
- Phiên 2026-10-30 đã chạy trên PC1 theo log: head 1 xong 21:34, head 2 xong 21:46. Phiên này chưa có trong DB; theo ghi chú dự án, phiên thứ Sáu niêm phong sáng thứ Hai 02/11.
- Kiểm lại lúc 2026-10-31 01:18: vẫn 6 phiên, 1.081 dự báo, 47 dòng `outcomes`.
- Điểm số (`acc`, `mcc`, ...) không có trong hồ sơ vì không nằm trong yêu cầu.

## 6. Quan hệ nối giữa các bảng

Định dạng khoá lấy từ dữ liệu thật: `sample_id` dạng text `ACB_20200102` trong `finstar_gt` và `bctc`; `report_id` dạng `REP_ACB_2020_v1`; `bctc_filing_id` dạng `ACB_Q1_2020`.

| Từ | Đến | Khoá nối | Kết quả kiểm | Ghi chú |
|---|---|---|---|---|
| `train_table_v4_1` | `train_table_v3`, `ground_truth_final`, `bctc.train_ready_v5` | `sample_id` | 79.676 / 79.676 / 79.676 trên 79.676 | 1–1 |
| `train_table_v4_1` | `ground_truth_v6`, `_v7`, `_v8`, `ground_truth_final_v8` | `sample_id` | 79.676 / 79.676 / 79.676 / 79.676 trên 79.676 | 1–1 |
| `finstar.features_explain` | `finstar.ohlcv_daily` | (`stock_id`, `date`) | 81.744/81.744 | 1–1 |
| `train_table_v4_1` | `finstar.ohlcv_daily`, `finstar.features_daily` | (`ticker`, `date`) = (`stock_id`, `date`) | 79.676 / 79.676 trên 79.676 | Đủ toàn bộ |
| `train_table_v4_1` | `finstar.macro_daily` | `date` | 79.676 trên 79.676 | Nhiều–1 |
| `train_table_v4_1` | `finstar.labels` | (`ticker`, `date`) = (`stock_id`, `date`) | 75.296 trên 79.676 | Thiếu 3.792 mẫu trước 2020-05-04 và 588 mẫu của VND (168), ACB, DGC, LPB, SHB, VIB (mỗi mã 84), trùng thời gian các đợt không giao dịch; nguyên nhân chưa đọc trong code |
| `train_table_v4_1` | `esg.esg_daily_asof_strict_v32` | (`ticker`, `date`) = (`stock_id`, `prediction_date`) | 75.296 trên 79.676 | Cùng số dòng với `finstar.labels` |
| `train_table_v4_1` | `esg.esg_report_registry_v32` | `esg_report_id` = `report_id` | 62.717/62.717 dòng có báo cáo, 267 báo cáo | Nhiều–1 |
| `train_table_v4_1` | `news.news_media_attention_v2_4` | (`ticker`, `date`) = (`ticker`, `trade_date`) | 18.760 mẫu | Khớp đúng `sum(media_has_row)`; mỗi mẫu có thể có 2 chế độ |
| `train_table_v4_1.news_all_article_ids[]` | `news.news_articles_v2_4` | `article_id` | 20.749/20.749 id | Chỉ 20.610 id có trong V2.2 |
| `train_table_v4_1.news_selected_article_ids[]` | `news.news_articles_v2_4` | `article_id` | 15.817/15.817 id |  |
| `news_articles_v2_4`, `news_context_v2_4` | `news_embeddings_v2_4` | `article_id` | 21.389/21.389, 4.358/4.358 | Bảng vector có 40.624 dòng, gồm cả tin ngoài hai tập này |
| `news_articles` (V2.2) | `news_articles_v2_4` | `article_id` | 20.764/20.764 | V2.2 nằm trọn trong V2.4 |
| `news_context_v2_4` | `news_articles_v2_4` | `article_id` | 0 dòng trùng | Hai tập rời nhau |
| `finstar.ohlcv_daily` | `finstar.dim_stock` | `stock_id` | FK khai báo trong DB |  |
| `finstar.labels` | `finstar.ohlcv_daily` | (`stock_id`, `date`) | FK khai báo trong DB |  |
| `finstar.labels` | `esg.esg_daily_asof_strict_v32` | (`stock_id`, `date`) = (`stock_id`, `prediction_date`) | 76.001 dòng | Dùng khoá này, không dùng `sample_id` |
| `esg_canonical_raw_v32`, `esg_features_report_level_v32`, `esg_evidence_contexts_v32` | `esg_report_registry_v32` | `report_id` | 283 / 283 / 283 trên 283 | 1–1 |
| `esg_boolean_evidence_v32`, `esg_evidence_corpus_v32` | `esg_report_registry_v32` | `report_id` | 1.415/1.415, 2.202/2.202 | Nhiều–1 |
| `esg_daily_asof_strict_v32` | `esg_report_registry_v32` | `report_id` | 63.252/63.252 dòng có báo cáo | Nhiều–1 |
| `esg_canonical_raw_v32` | `public.esg_addon` | (`stock_id`, `fiscal_year`) = (`stock_id`, `year`) | 283/283 | Truy vấn kiểm có dùng `trim` |
| `news_articles_live`, `news_articles_daily` | `news_embeddings_live`, `news_embeddings_daily` | `article_id` | 358/358, 1.227/1.227 | Vector khác chiều: 1024 và 768 |
| `benchmark.predictions` | `finstar.ohlcv_daily` | (`ticker`, `session`) = (`stock_id`, `date`) | 1.081/1.081 |  |
| `benchmark.predictions` | `benchmark.outcomes` | (`session`, `ticker`) | 188 dòng | Phần chưa có kết quả là các phiên sau 22/10 |
| `public.esg_metrics_yearly` | `public.stocks` | `stock_id` | FK khai báo trong DB |  |
| `public.stocks` | `finstar.dim_stock` | `stock_id` | 48/48 | Kiểu `character`; truy vấn kiểm có dùng `trim` |

**Không nối được:** `finstar.labels.sample_id` là số băm bigint, `esg_daily_asof_*.sample_id` là số thứ tự từ 0. Nối theo hai cột này ra 0 dòng. Hai bảng `ground_truth_v7`, `ground_truth_v8` lưu `date` kiểu `timestamp`, cần ép kiểu nếu nối theo ngày.

Sơ đồ để vẽ lại:

```mermaid
flowchart LR
  dim[finstar.dim_stock] --> ohlcv[finstar.ohlcv_daily]
  ohlcv --> feat[finstar.features_daily]
  ohlcv --> labels[finstar.labels]
  macro_s[finstar.macro_series] --> macro_d[finstar.macro_daily]
  sbv[finstar_gt.sbv_policy_rate_events] -.-> macro_d
  reg[esg.esg_report_registry_v32] --> esgd[esg.esg_daily_asof_strict_v32]
  art[news.news_articles_v2_4] --> media[news.news_media_attention_v2_4]
  art --> emb[news.news_embeddings_v2_4]
  ctx[news.news_context_v2_4] --> emb
  bctc[bctc.train_ready_v5] -- sample_id --> gt[finstar_gt.ground_truth_final_v8]
  ohlcv -- ticker, date --> gt
  macro_d -- date --> gt
  esgd -- ticker, date --> gt
  media -- ticker, date --> gt
  art -- article_id --> gt
  gt -- sample_id --> v3[finstar_gt.train_table_v3]
  v3 -- sample_id --> v41[finstar_gt.train_table_v4_1]
  ohlcv -- ticker, session --> pred[benchmark.predictions]
  pred -- session, ticker --> out[benchmark.outcomes]
```

Mũi tên là quan hệ dữ liệu suy từ comment bảng, tên cột và khoá đã kiểm ở bảng trên, không phải từ việc đọc script dựng bảng.

## 7. Lịch đang cập nhật DB

Lấy từ `crontab -l`, `systemctl --user list-timers` trên minipc và Task Scheduler trên PC1. Các dòng biến môi trường đã lọc bỏ; trong crontab chỉ có biến `CRON_TZ`. Cột "Ghi DB" dựa trên nội dung script và số dòng ghi trong `pg_stat_user_tables`.

| Lịch (giờ VN) | Máy, cơ chế | Việc | Ghi DB | Lần gần nhất |
|---|---|---|---|---|
| 18:00 và 20:00, T2–T6; 20:00 tự bỏ qua nếu 18:00 đã xong | minipc, timer `auto-crawl-ohlcv` | `finstar/daily.py`: crawl, đối chiếu, đặc trưng, nhãn, vĩ mô, xuất DB | **Có:** `pg_import.py` chạy `TRUNCATE` rồi `COPY` lại các bảng schema `finstar` | Thành công 30/10, 18:01–18:20 (`run_status.json`) |
| 07:30, T2–T6 | minipc, cron | `lb_runner/.../supervise.sh` = `night.sh` + Claude kiểm tra | **Có:** `benchmark.*` qua `publish_db.py` | Niêm phong 30/10 07:39, điểm cập nhật 08:04 |
| 08:00, T2–T6 | minipc, cron | `night.sh` dự phòng, tự thoát nếu đã niêm phong | **Có:** `benchmark.*` khi chạy | như trên |
| Không có lịch trên minipc | máy người phụ trách News | `News/daily/run_daily.py` | **Có:** `news.*_live` | Ghi cuối 28/10 20:46 |
| Mỗi 4 giờ (00, 04, 08, 12, 16, 20) | minipc, cron | `backup_fin_cap.sh` (pg_dump) | Không, chỉ đọc | OK 30/10 20:04, bản dump 1,7 GB, 57 bảng (`backup.log`) |
| 14:46, T2–T6 | minipc, cron | `snapshot_1445.py`: chụp nến 1 phút DNSE | Không, ghi ra file `dnse.parquet` | OK 30/10 14:46, 9.860 dòng (`snapshot.log`) |
| 06, 09, 12, 15, 18, 21 giờ hằng ngày | minipc, timer `auto-crawl-news` | `crawl_news.py`, ghi ra file | Không ghi; có đọc qua `pg_connect` chỉ đọc | 30/10 21:03, rc=0 |
| 21:30 hằng ngày | minipc, timer `auto-crawl-bctc` | `crawl_bctc.py` (Vietcap, CafeF, PDF), ghi ra file | Không ghi | 30/10 21:37, rc=0 |
| 02:00 Chủ nhật | minipc, timer `auto-crawl-bctn` | `crawl_bctn.py`, ghi ra file | Không ghi | 25/10 |
| 21:00 ngày làm việc | PC1, task `FinSTAR_TeamDaily` | Head 1 phiên mới, đọc DB qua `build_live_features.py` | Không: thư mục `b2` không có lệnh ghi DB trong file py, ps1, sh | Task Scheduler báo `0x800710E0` lúc 21:30, nhưng `daily.log` ghi phiên 30/10 xong 21:34 |
| 06:30 | PC1, task `FinSTAR_TeamH2` | Head 2, dự phòng | Không (như trên) | `h2_day.log` ghi phiên 30/10 xong 21:46 |

- `finstar.*` nạp lại khoảng 9 lần kể từ khi container Postgres khởi động lại cách đây 10 ngày (`n_tup_ins` của `ohlcv_daily` = 733.920).
- `finstar_gt`, `bctc`, `esg`, `public` không có lần ghi nào sau 21/10 theo `pg_stat_user_tables`. Bộ đếm của `esg`, `bctc`, `public` bằng 0 dù bảng `esg` nạp ngày 17/10, nhiều khả năng do thống kê mất khi container khởi động lại, nên kết luận này chỉ áp dụng từ khoảng 20/10.
- Ghi chú dự án: PC1 hay bị tắt nên lịch 21:00 và 06:30 có thể lỡ. Muốn biết một phiên đã chạy hay chưa, đọc `daily.log`, `h2_day.log`, `ledger.jsonl`, không dựa vào mã kết quả của Task Scheduler.
- `deploy/finstar-daily.timer` và `crontab.example` trong repo không được cài (`not-found`); lịch thật là `auto-crawl-ohlcv.timer`.
- Các timer còn lại của minipc thuộc dịch vụ khác (nextcloud, blog, taskmanage...), không xem chi tiết.

## 8. Tóm tắt một trang

DB `fin_cap`: 8.659 MB, 7 schema, 57 bảng, 3 view. Số liệu chạy ngày 2026-10-30, kiểm lại ngày 2026-10-31.

| Khối | Bảng tiêu biểu | Quy mô | Khoảng thời gian | Số mã | Trạng thái |
|---|---|---|---|--:|---|
| Giá | `finstar.ohlcv_daily` | 81.744 dòng, 1.703 phiên | 2020-01-02 → 2026-10-30 | 48 | Cập nhật T2–T6 |
| Đặc trưng kỹ thuật | `finstar.features_daily` | 81.744 dòng, 27 cột | 2020-01-02 → 2026-10-30 | 48 | Cập nhật T2–T6 |
| BCTC | `bctc.train_ready_v5` | 1.110 kỳ gắn trên 79.676 mẫu | công bố 2020-04-20 → 2026-09-07 | 48 | Đóng băng; không có số thô |
| BCTN/ESG | `esg.*_v32` | 283 báo cáo, 2.202 câu bằng chứng | công bố 2021-01-14 → 2026-06-26 | 48 | Đóng băng |
| Tin tức | `news.news_articles_v2_4` | 21.389 tin, 4.358 tin ngữ cảnh | 2020-01-01 → 2026-10-21 | 48 | Chốt 21/10; `_live` đến 28/10 |
| Vĩ mô | `finstar.macro_series`, `macro_daily` | 14 chuỗi, 22.926 quan sát, 1.703 phiên | 2014-11-22 → 2026-10-30 | — | Cập nhật T2–T6 |
| Huấn luyện | `finstar_gt.train_table_v4_1` | 79.676 mẫu, 127 cột | 2020-01-02 → 2026-09-16 | 48 | Đóng băng |
| Live benchmark | `benchmark.*` | 6 phiên, 4 hệ thống, 1.081 dự báo, 188 dòng đã chấm | 2026-10-22 → 2026-10-29 | 47 | Cập nhật T2–T6 |

**Split:** train 59.889 (2020-01-02 → 2024-12-31), val 5.358 (2025-01-09 → 2025-06-30), test 13.959 (2025-07-08 → 2026-09-16), embargo 2 × 235 dòng.

**Nhãn v4 (FLAT / DOWN / UP):** train 26,5% / 36,2% / 37,4%; val 26,1% / 36,0% / 37,9%.

**Những điểm dễ viết sai trong báo cáo:**

1. **48 hay 47 mã:** danh mục có 48 mã, nhưng `dim_stock` ghi 47 mã HSX và ITA ở UPCOM. ITA không giao dịch từ 2024-09-26, có 1.176 mẫu đến 2024-09-18 rồi hết. Từ val, test đến live benchmark chỉ còn 47 mã. `CLAUDE.md` đang ghi "48 HOSE stocks".
2. **Hai hệ nhãn:** `finstar.labels` (2 lớp `y_5d_rel`, split riêng) khác `finstar_gt` (3 lớp, 5 giá trị split). Không gộp, không so trực tiếp.
3. **`ground_truth_final` chưa phải bản mới nhất:** bản này dựng trên dữ liệu trước News V2.3. Bảng huấn luyện đi từ `ground_truth_final_v8` → `train_table_v3` → `train_table_v4_1`.
4. **Vector tabular:** dữ liệu thực có 8 ô ở `tabular_feature_vector` và 6 ô ở `tabular_safe_vector`. Mô tả skill `finstar-tabular-scaling` còn ghi 21 chiều; lấy số trong DB. Comment bảng cảnh báo ô `close` của vector 8 ô bị rò rỉ.
5. **BCTC:** DB không có số thô. 1.050/1.110 kỳ (94,6%) lấy ngày công bố từ `PROVIDER_CONSENSUS`, chỉ 60 kỳ có ngày xác minh từ PDF.
6. **NULL không phản ánh hết phần thiếu:** tin tức dùng `mask = 0` và giá trị 0, ESG có/không dùng `UNKNOWN`. Ví dụ `has_independent_assurance` có 280/283 báo cáo ở trạng thái `UNKNOWN`. Quy ước cờ cũng ngược nhau: tin tức `mask = 1` là có giá trị; ESG `mask = 1` là thiếu; `m_fx`, `m_petrol`, `m_orderbook` = 1 là thiếu.
7. **ESG thưa:** `employee_turnover_rate` chỉ có 17/283 báo cáo, `training_hours_per_emp` 22/283.
8. **FX:** 103 phiên năm 2025 thiếu `fx_level`, từ 2025-01-06 đến 2025-06-10.
9. **Chỉ một phiên live có kết quả:** 188 dòng đã chấm chưa đủ để kết luận về hệ thống. `gemini` thiếu phiên 23/10, `team` thiếu giải thích ở 28/10 và 29/10.
10. **`CLAUDE.md` liệt kê nhóm token `esg`, `bctc` là đầu vào cấm của mô hình.** Khi mô tả 5 nguồn cần nói rõ nguồn nào vào head 1, nguồn nào chỉ vào fact sheet của head 2; hồ sơ này không xác minh phần đó.

**Cần người phụ trách xem:**

- `news.*_live` vẫn dừng ở tin 2026-10-28 20:00, lần crawl cuối 2026-10-28 20:36 (kiểm lại 2026-10-31 01:18). Phiên 29/10 và 30/10 vì thế có thể thiếu tin mới; chưa đo ảnh hưởng.
- `FinSTAR_TeamDaily` lần 30/10 báo mã `0x800710E0` dù log ghi đã chạy xong. Không ảnh hưởng dữ liệu; chưa rõ mã này từ đâu ra.

**Chưa kiểm:** nội dung script dựng bảng; lý do thiếu 588 mẫu trong `finstar.labels`; ý nghĩa `m_foreign` của `ohlcv_daily` và `tabular_safe_mask`; script `News/daily/run_daily.py` nằm trên máy khác; số liệu trong file parquet ngoài DB.
