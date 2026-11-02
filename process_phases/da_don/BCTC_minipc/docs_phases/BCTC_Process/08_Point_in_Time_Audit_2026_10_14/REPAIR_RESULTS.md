# Kết quả sửa ngày công bố BCTC và bước ghép PIT

Ngày triển khai: 14/10/2026. Đã sửa code, Parquet cuối, metadata PostgreSQL và tạo lại các artifact Ground_truth. Việc thu hồi ngày công bố thật chưa đạt đủ 1.226 kỳ: 60 kỳ hiện được xác minh, 1.166 kỳ giữ trạng thái chưa biết.

## Dataset cuối hiện tại

`BCTC_Done/bctc_multimodal_dataset.parquet` vẫn có đủ 1.226 dòng. Schema tăng từ 28 lên 42 cột; các cột số tài chính, tỷ số và MD&A gốc giữ nguyên, đã so sánh trực tiếp với backup gốc có SHA-256 `8d2e2e5e51632710dc03e1e58850960a5cd20d64cb1080ef8c23fee15e3145e1`.

Các cột bổ sung gồm published_at, published_precision, available_at, publication_status, publication_source_url, publication_evidence, publication_evidence_page, pdf_sha256, payload_sha256, version_id, pit_eligible, availability_policy, publication_pdf_path và publication_checked_at.

60 kỳ có bằng chứng công bố trong PDF hoặc trên website doanh nghiệp, kèm PDF tải về trùng SHA-256 với bản gốc và hash liên kết với numeric/text snapshot. 1.166 kỳ không có ngày đã xác minh: published_at/available_at null và pit_eligible=false. Không dùng ngày ký, kỳ báo cáo hoặc hạn nộp làm ngày công bố. Những ngày chỉ xuất hiện trong OCR/VLM full text được giữ trong publication_candidates.jsonl, không nâng thành dữ liệu xác minh.

Recovery đã quét đủ 1.226 kỳ, đọc ba trang đầu của PDF tương ứng khi tìm được, tìm explicit issuer disclosure trong nội dung native PDF và đối chiếu full text để tìm ứng viên. Đây không phải việc đã truy tìm đủ ngày lịch sử của mọi tài liệu trên tất cả website. Ngày native được xác minh theo lời công bố trong PDF; không đồng nghĩa mọi kỳ đều đã đối chiếu thêm sàn giao dịch. POW Q2/2024 có bằng chứng web độc lập và PDF online/local trùng hash.

## Quy tắc thời gian và phiên bản

- Timestamp lưu UTC, nguồn giờ địa phương Việt Nam quy đổi từ Asia/Ho_Chi_Minh.
- Cutoff quyết định cuối phiên đang dùng: 14:45. Có giờ công bố thì chỉ dùng tại quyết định từ thời điểm công bố trở đi.
- Chỉ biết ngày công bố: sử dụng từ phiên giao dịch tiếp theo trong lịch phiên của stock_prices_vnstock.csv. Không đoán phiên bằng cộng một ngày hoặc bằng lịch thứ Hai–thứ Sáu.
- available_at là mốc quyết định đầu tiên được phép sử dụng theo chính sách này, không phải thời gian công bố quan sát trực tiếp.
- Thiếu phiên tương lai trong lịch thì không tự tạo thời gian khả dụng.
- Publication manifest liên kết cả PDF hash và payload hash; thay số liệu hoặc thay PDF làm mất eligibility cho đến khi có bằng chứng tương ứng.
- Recovery bắt buộc mapping PDF/payload trong `publication_lineage.jsonl`, được đóng băng từ snapshot và PDF inventory của lượt audit gốc. Không tự tạo mapping mới từ summary đã bị sửa. Mapping này chứng minh snapshot không bị thay, không thay thế kiểm toán ngữ nghĩa từng câu summary so với PDF.
- Các PDF xác minh được giữ theo hash trong `publication_pdf_versions/`. `bctc_multimodal_versions.parquet` giữ mọi numeric/text snapshot xác minh đã gặp; Ground_truth đọc archive này, không chỉ đọc bản cuối của mỗi kỳ.
- Archive và bước replay đều từ chối thay payload hoặc timestamp của cùng phiên bản; cần xử lý bằng chứng thay đổi trước khi replay. Parser chỉ chấp nhận câu khẳng định đã công bố, không chấp nhận kế hoạch, phủ định, khả năng hoặc nghĩa vụ công bố.
- Khi ghép, chọn kỳ mới nhất đã khả dụng và phiên bản mới nhất của kỳ đó; công bố điều chỉnh cho kỳ cũ không thay thế báo cáo kỳ mới hơn.
- Canonical writer giữ các PDF có hash khác nhau thay vì ghi đè theo ticker/quý/năm; archive hỏng gây dừng, không tự xóa lịch sử bằng một file mới.

## PostgreSQL

Migration additive/idempotent đã chạy. `public.financial_report_versions` hiện có 60 snapshot BCTC xác minh, chứa payload JSONB, hash, published_at/available_at và evidence. Bản ghi đã tồn tại không bị UPSERT thay payload mới.

`financial_reports_quarterly` vẫn có 3.748 dòng; lượt migration/import metadata không đổi số liệu tài chính. 60 dòng tương thích có trạng thái CORE_MATCH_ONLY vì chỉ các trường core/MD&A được đối chiếu với PDF snapshot. Các trường legacy khác như EPS, PE hoặc gross_profit không được chứng nhận theo ngày của snapshot này. Consumer PIT phải dùng payload phiên bản hoặc Parquet enriched, không coi toàn bộ legacy row đã được xác minh.

Bảng ESG metrics/addon/evidence đã có chỗ lưu published_at, available_at, publication_status, source_report_year, measurement_year và version_id. Dữ liệu ESG hiện tại giữ UNVERIFIED; việc thêm cột không có nghĩa đã tìm được ngày công bố.

## Ground_truth đã tạo lại

Đã rebuild:

1. `Ground_truth/data/02_multimodal_features.parquet`.
2. `Ground_truth/data/03_groundtruth_explanations.parquet`.
3. `Ground_truth/data/finstar_train_ready_v1.parquet`.

Giữ 79.676 observation/labels. Có 13.258 observation dùng BCTC xác minh, độ phủ 16,64%; 66.418 observation không có BCTC đủ bằng chứng trong nguồn hiện tại. ESG chưa có snapshot numeric/text gắn bằng chứng thời gian nên bị giữ thiếu trên toàn bộ observation. Mask tài chính/ESG của dữ liệu thiếu bằng 0; không thay bằng số được giả định đã công bố.

Canonical output giữ prediction_at, publication/version/hash để audit lại. Giải trình và prompt đã tạo lại từ các trường sau sửa, không tái sử dụng giải trình có BCTC/ESG bị loại. DataLoader ví dụ bắt buộc prediction_at có timezone và kiểm tra lại manifest trước lọc.

News giữ frozen snapshot cũ; xử lý vĩ mô/OHLCV giữ như trước. Lượt sửa này không chứng nhận ba khối đó hoặc toàn bộ mô hình là không leakage.

## POW Q2/2024

[Trang công bố PV Power](https://pvpower.vn/vi/post/bao-cao-tai-chinh-ban-nien-nam-2024-sau-soat-xet-6137.htm) hiển thị 28/08/2024 lúc 18:00. PDF original trong kho trùng hash với PDF đính kèm chính thức; công văn đầu PDF xác nhận ngày công bố 28/08/2024.

Theo chính sách cutoff 14:45, available_at là 29/08/2024 lúc 14:45 +07:00. Đã kiểm tra toàn bộ 10 observation POW từ 15–28/08/2024: không còn dùng POW_Q2_2024, số liệu và giải trình cũ tương ứng đã bị loại. Observation ngày 29/08/2024 dùng đúng phiên bản này.

## Kiểm chứng

- 53 test publication/PIT liên quan pass; 293 test khác trong ba file Ground_truth được deselect. Không tuyên bố toàn bộ test suite đã pass.
- Các test bắt lỗi cutoff, ngày-only, ngày nghỉ, unknown, bản điều chỉnh, chữ ký không phải publication, hash thay đổi, archive phiên bản, DataLoader thiếu cutoff và real POW join.
- 13 file Python thay đổi compile thành công.
- So sánh đủ các cột tài chính/text gốc: không đổi giá trị.
- Kiểm tra đủ 79.676 observation: 0 bản ghi BCTC đã ghép có available_at lớn hơn prediction_at.
- Kiểm tra toàn bộ mask BCTC/ESG thiếu, provenance canonical và giải trình POW trước ngày công bố.
- Schema/counts live DB đã kiểm tra; chạy lại publication-only sync không nhân đôi version.
- Backup trước sửa giữ trong `backups/`, gồm Parquet/CSV BCTC và các artifact Ground_truth cũ.

Chi tiết máy đọc được: `repair_verification.json` và `publication_recovery_summary.json`.

## Công việc dữ liệu còn lại

Phải tiếp tục thu hồi bằng chứng cho 1.166 kỳ BCTC và các snapshot ESG/BCTN trước khi lấy lại độ phủ cao. Quy tắc comparative-year: giữ measurement_year khác source_report_year; số liệu so sánh xuất hiện lần đầu trong báo cáo mới chỉ dùng từ ngày công bố của báo cáo mới. Pipeline hiện tại loại ESG chưa chứng minh được điều này; chưa triển khai bộ thu hồi đầy đủ lịch sử ESG.

Không nên mô tả đầu ra hiện tại là dataset multimodal có đầy đủ nguồn BCTC/ESG để huấn luyện sản xuất. Cơ chế chặn dữ liệu thiếu chứng cứ đã chạy; độ phủ ngày công bố thật vẫn là một hạng mục dữ liệu chưa hoàn tất.

## Chạy lại

Tại workspace AI Capstone, chạy tuần tự:

```powershell
python BCTC_Crawler/scripts/recover_publication_metadata.py
python BCTC_Crawler/scripts/enrich_publication_dataset.py
python BCTC_Crawler/scripts/sync_parquet_to_database.py --publication-only
python Ground_truth/scripts/02_multimodal_pit_join.py
python Ground_truth/scripts/03_synthesize_xai_explanations.py
python Ground_truth/scripts/04_package_and_audit.py
python -m pytest BCTC_Crawler/tests/test_point_in_time.py Ground_truth/tests/test_tier1_feature_coverage.py Ground_truth/tests/test_tier2_boundary_corner.py Ground_truth/tests/test_tier3_cross_feature.py -k 'point_in_time or disclosure or bctc_join' -q -p no:cacheprovider
```

Recovery tạo manifest từ bằng chứng native PDF và POW audit, có kiểm tra lineage đóng băng và giữ các chứng cứ lịch sử đã xác minh. Dữ liệu mới cần có lineage nguồn được kiểm tra độc lập trước khi được bổ sung; không tự gắn số liệu mới vào ngày công bố PDF cũ. Không sửa ngày trực tiếp trong Parquet.

## Bổ sung từ website doanh nghiệp

Đã đối chiếu kho báo cáo Hòa Phát và PV Power: tải 90 PDF ứng viên, tìm được 21 bản trùng hash với PDF gốc; 1 kỳ đã xác minh trước đó và 20 kỳ bổ sung mới. Recovery chạy lại vẫn giữ đủ 60 kỳ, không mất bằng chứng website. Chi tiết và danh sách kỳ tại `official_web_recovery/summary.json`, `applied_publication_entries.jsonl` và `WEB_RECOVERY_RESULTS.md`.

## CafeF / Vnstock / Vietcap

Lượt kiểm tra tiếp theo thu hồi thêm VCI Q2/2020 và Q3/2024 từ trang quan hệ cổ đông chính thức; tổng hiện tại 60 kỳ. Ngày publicDate API cho đủ 1.226 kỳ chỉ giữ là ứng viên. Chi tiết: `SECONDARY_SOURCE_RESULTS.md`.
