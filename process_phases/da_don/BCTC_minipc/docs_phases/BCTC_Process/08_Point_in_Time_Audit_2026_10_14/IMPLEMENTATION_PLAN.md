# Kế hoạch sửa Point in Time

Phạm vi đã được người dùng yêu cầu triển khai tiếp ngày 14/10/2026 theo đề xuất trong PIT_AUDIT_REPORT.md. Thực hiện trực tiếp trong workspace để bảo toàn các artifact và thay đổi chưa commit hiện có; không commit/push.

## Contract

Mỗi phiên bản BCTC liên kết với hash PDF và hash summary, có published_at, published_precision, publication_status, evidence và available_at. Chỉ bằng chứng công bố của đúng tài liệu mới được dùng; ngày ký, ngày cuối kỳ và hạn nộp không được chuyển thành ngày công bố. Không có bằng chứng thì giữ null và pit_eligible=false.

Thời gian lưu UTC; nguồn Việt Nam dùng Asia/Ho_Chi_Minh. Có giờ công bố thì dùng phiên chứa quyết định cuối ngày 14:45 hoặc phiên kế tiếp nếu sau cutoff. Chỉ biết ngày thì dùng phiên giao dịch tiếp theo trong lịch giá thật. available_at là thời điểm quyết định 14:45 của phiên đầu tiên có thể sử dụng, không phải thời điểm đo được từ website. Thiếu lịch tương lai thì không tự đoán ngày nghỉ.

## Thực hiện theo thứ tự

1. Viết regression tests: POW không xuất hiện ngày 15–28/08, unknown không ghép, ngày-only/weekend/cutoff, bản điều chỉnh không xuất hiện trước ngày công bố mới, hash sai bị chặn, candidate chữ ký không được nâng trạng thái xác minh.
2. Tạo helper point_in_time.py để kiểm tra manifest, tính availability bằng lịch phiên thật, enrich metadata và backward join; giữ missingness và version ID.
3. Tạo công cụ recovery quét đủ 1.226 kỳ: metadata, PDF nguyên bản và full text; ưu tiên explicit disclosure trong PDF, giữ các kết quả OCR/summary ở trạng thái candidate. POW có bằng chứng hash-match độc lập. Lưu manifest, candidates và thống kê để tiếp tục thu hồi được.
4. Enrich Parquet cuối mà không reparse/sửa số tài chính. Backup snapshot gốc bằng hash; cập nhật ETL để những lần build sau không mất metadata. Canonical document model cũng giữ published_at và trạng thái chứng cứ.
5. Sửa đường import PostgreSQL: bảng phiên bản bất biến với payload JSON và hash, thêm metadata cho bảng compatibility, không biến report_date thành publication date. Apply migration additive/idempotent và xác minh counts.
6. Sửa Ground_truth phase 2 để lấy BCTC từ snapshot enriched và ghép only verified available_at; ESG chưa có snapshot provenance được giữ missing. Tạo lại phase 2, giải trình phase 3 và package phase 4 nếu script tương thích, backup các artifact cũ trước ghi. Không giữ giải trình đã sinh từ dữ liệu bị loại.
7. Chạy tests, compile, kiểm tra artifacts và DB. Đối chiếu POW trước/sau công bố và thống kê độ phủ thực tế. Báo riêng code đã sửa và số ngày thật đã xác minh; không gọi full coverage nếu vẫn còn unknown.

## Files

- Create: scripts/point_in_time.py, scripts/recover_publication_metadata.py, scripts/enrich_publication_dataset.py, tests/test_point_in_time.py, migrations/001_publication_versions.sql.
- Modify: scripts/etl_build_multimodal_dataset.py, scripts/sync_parquet_to_database.py, financial_pipeline/src/models/document.py, financial_pipeline/src/pipeline/quarterly_pipeline.py, financial_pipeline/src/storage/dataset_writer.py.
- Modify: Ground_truth/scripts/02_multimodal_pit_join.py và các test hardcode proxy liên quan.
- Artifacts: BCTC_Done/publication_manifest.jsonl, BCTC_Done/publication_candidates.jsonl, BCTC_Done/bctc_multimodal_dataset.parquet, Ground_truth/data/* và reports tương ứng.

## Verification

Chạy pytest với fixtures độc lập cho publication/version/cutoff và real POW snapshot; py_compile các script đã sửa; kiểm tra đủ 1.226 dòng tài chính giữ nguyên sau enrichment; kiểm tra pit_eligible chỉ true khi có đúng hash/evidence/time; kiểm tra toàn bộ join available_at <= prediction_at và không có unknown/estimated publication được dùng. Kiểm tra backup và snapshot report có checksum.
