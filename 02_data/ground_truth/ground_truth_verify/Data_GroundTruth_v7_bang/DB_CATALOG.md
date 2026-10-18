# Danh mục database `fin_cap` (PostgreSQL trên minipc)

> Cập nhật: 2026-10-17. Ai thêm/xóa/đổi cấu trúc bảng thì sửa file này và báo vào nhóm chat **trước** khi chạy.
> Kết nối: `100.82.138.69:5432`, database `fin_cap` (Tailscale). Thông tin đăng nhập: `~/FPT_Capstone/.env` trên minipc.

## Quy tắc

1. **Một schema, một chủ.** Chỉ module chủ được ghi vào schema của mình; module khác chỉ đọc.
2. **Pipeline chỉ đụng schema của mình.** Ghép nhiều nguồn thì ghi kết quả vào `finstar_gt`, không ghi ngược vào schema khác.
3. **Bản đã đóng băng không ghi đè:** bản mới = bảng mới có version (`train_ready_v5`, `ground_truth_v6`, ...). Mỗi bảng có `COMMENT` ghi file nguồn + sha256.
4. **Không tạo view / khóa ngoại trỏ vào `finstar`** từ schema khác: pipeline OHLC xóa và dựng lại `finstar` mỗi ngày (`DROP SCHEMA ... CASCADE` xóa luôn các đối tượng phụ thuộc).
5. **Sao lưu tự động mỗi đêm** (mục cuối).

## Các schema

| Schema | Chủ | Cập nhật | Bảng chính | Khóa join |
|---|---|---|---|---|
| `finstar` | OHLC + vĩ mô (pipeline `~/FPT_Capstone/finstar/daily.py`) | Cron 18:00 (dự phòng 20:00), thứ 2–6. **Thay mới toàn bộ schema mỗi lần chạy** | `ohlcv_daily`, `features_daily`, `features_explain`, `labels`, `macro_daily`, `macro_events`, `macro_series`, `dim_stock`, `annual_summary` | `(stock_id, date)` |
| `news` | News | Đóng băng V2.2 (2026-10-16) | `news_articles` (20.764), view `news_articles_input` (bỏ 4 cột `label_cluster_*`), `news_media_attention`, `news_context`, `news_embeddings` (`vector(768)`) | `ticker = stock_id`; tin ↔ phiên qua `effective_trade_date`; media qua `(ticker, trade_date, decision_regime)` |
| `esg` | ESG / BCTN | Đóng băng v32 | `esg_report_registry_v32`, `esg_features_report_level_v32`, `esg_daily_asof_strict_v32` / `_estimated_v32`, `esg_canonical_raw_v32`, `esg_boolean_evidence_v32`, `esg_evidence_corpus_v32`, `esg_dataset_manifest_v32` | `(stock_id, prediction_date)`; as-of theo `effective_session` |
| `bctc` | BCTC | Đóng băng v5 | `train_ready_v5` (79.676), `train_ready_meta` | `sample_id` hoặc `(ticker, date)` |
| `finstar_gt` | Ground truth (`CapstoneProject/GroundTruth/`) | Theo phiên bản | `ground_truth_v6` (79.676 × 96); `sbv_policy_rate_events` (17 dòng: các quyết định lãi suất tái cấp vốn / tái chiết khấu của NHNN 2019–2023, mỗi dòng có link nguồn) | `sample_id` hoặc `(ticker, date)`; lãi suất: as-of theo `effective_date` |
| `public` | Dữ liệu cũ (crawler ban đầu) | Không cập nhật | `stock_prices_vnstock` (giá điều chỉnh của bên thứ 3, **không dùng cho text/giá tại thời điểm t**), `stock_ohlc`, `esg_*`, `macro_indicators`, `stocks` | |

### Ghi chú khôi phục 2026-10-17

Lúc 15:48 ngày 17/10, `pg_import.py` của pipeline OHLC thay toàn bộ schema `finstar`, làm mất các bảng News, ESG, BCTC đã nạp chung vào đó. Đã khôi phục sang schema riêng:

- `news`: nạp lại từ file V2.2 trên minipc (`~/FPT_Capstone/Data_Folder/Data_News/v2/data_v2_2/`, sha256 khớp `MANIFEST.json`).
- `esg`, `bctc`: nạp lại từ snapshot chụp lúc 15:38 cùng ngày (`CapstoneProject/GroundTruth/data/snapshot_20261017/`). Bảng `bctc.train_ready_v5` trước đây tên là `finstar."BCTC_train_ready_v5"`.
- `esg_evidence_contexts_v32`: **đã nạp lại** 17/10 23:30 từ `Data_BCTN_ESG/evidence_contexts.parquet` do bạn ESG gửi (283 dòng, `chunks_json` là jsonb).
- View `v_esg_model_ready_v32`: chưa có (chỉ là view chọn cột từ bảng strict; tạo lại khi cần).
- Kiểu cột của `esg`/`bctc` được suy ra từ parquet (mảng → `real[]`/`double precision[]` như v5, JSON → `jsonb`). Chủ module muốn kiểu cột y hệt bản gốc thì chạy lại script import của mình, đổi schema đích.

## Phân quyền (đề xuất, chưa áp dụng)

Hiện cả nhóm dùng chung user `cloud`, và đây là **superuser**: ai có file `.env` cũng xóa được mọi thứ. Đề xuất mỗi module một user chỉ ghi được schema của mình, cộng một role đọc chung: xem `db_ops/roles.sql`. Người giữ minipc chạy file này một lần, sau đó mỗi pipeline đổi `PG_USER`/`PG_PASSWORD` trong `.env` của mình.

## Sao lưu (đề xuất, chưa cài)

Thêm vào `crontab -e` của user `nhatbang` trên minipc (2:00 sáng mỗi ngày, giữ 7 bản gần nhất):

```cron
0 2 * * * mkdir -p ~/backups/fin_cap && docker exec postgres pg_dump -U cloud -d fin_cap -Fc > ~/backups/fin_cap/fin_cap_$(date +\%F).dump && find ~/backups/fin_cap -name '*.dump' -mtime +7 -delete
```

Khôi phục một schema từ bản sao lưu: `docker exec -i postgres pg_restore -U cloud -d fin_cap --schema=news --clean < ~/backups/fin_cap/fin_cap_<ngày>.dump`.
