# Kiểm tra ngày công bố và rò rỉ thông tin BCTC

> Đây là snapshot kiểm tra trước khi sửa. Kết quả triển khai tiếp theo nằm trong [REPAIR_RESULTS.md](REPAIR_RESULTS.md); các count/trạng thái bên dưới mô tả artifact cũ.

Ngày kiểm tra: 14/10/2026. Dataset đích: `BCTC_Done/bctc_multimodal_dataset.parquet`.

## Kết luận

Nhận xét thiếu mốc công bố là có căn cứ trên artifact thật, không chỉ trên DDL trong Data.md. Parquet có 1.226 kỳ, 48 mã, 28 cột, không có `published_at` hoặc `available_at`. `period_end_date` là ngày kết thúc quý do ETL tạo, không phải ngày thông tin khả dụng.

Downstream trong Ground_truth có backward as-of join, nhưng lấy ngày công bố giả định. Vì vậy nhận định “pipeline chỉ ghép theo report year” cần chỉnh lại: pipeline đã ghép theo thời gian, song thời gian đó chưa được xác minh từ công bố gốc. Không thể kết luận “0 lookahead leakage” từ các kiểm tra hiện có.

Đã xác minh một sai lệch thời điểm cụ thể cho POW Q2/2024: PDF trong kho trùng SHA-256 với PDF công bố chính thức ngày 28/08/2024, nhưng artifact huấn luyện gán ngày 15/08/2024. Có 10 quan sát từ 15–28/08/2024 dùng bản ghi này. Ngày 28/08 cần loại theo cutoff cuối phiên nếu dùng thời gian 18:00 trên trang công bố. Chưa phục hồi lịch sử thời điểm xuất hiện sớm nhất trên mọi kênh khác.

## Phạm vi đã kiểm tra

- Đọc guidance bắt buộc hiện tại, task tracker và skill everything-claude-code.
- Quét 3.023 file Python/Markdown/SQL/YAML/JSON/JSONL trong BCTC_Crawler theo các trường thời gian; không tính Git, bytecode và pytest cache. Đây là tìm kiếm toàn phạm vi, không phải tuyên bố đọc thủ công từng file.
- Kiểm tra tất cả 1.226 dòng Parquet, đường dẫn summary và schema các bảng CSV/Parquet liên quan.
- Kiểm tra hai trang đầu của 1.208 PDF khớp tên filing trong BCTC_Done; 18 kỳ không tìm được PDF theo tên chính xác ở scope này. Không khẳng định các PDF đó không tồn tại ở folder khác.
- Kiểm tra canonical metadata, ETL, nạp PostgreSQL, schema PostgreSQL đang chạy bằng transaction chỉ đọc, và artifact Ground_truth gồm 79.676 quan sát.
- Tìm kiếm web và đối chiếu nguồn doanh nghiệp chính thức; kiểm tra trực quan trang công bố trong PDF POW.
- Chạy 15 test có liên quan tới disclosure/BCTC join: 15 pass, 293 deselected. Không chạy lại pipeline crawl, import hoặc training.

Không có skill tên search trong catalog/path skill kiểm tra được; dùng công cụ web search và rg. Không sửa Parquet gốc, source pipeline hoặc dữ liệu PostgreSQL.

## Những phát hiện chính

### 1. Dataset cuối không có mốc công bố

`scripts/etl_build_multimodal_dataset.py:91–95` tạo filing ID từ ticker/quý/năm rồi tạo `period_end_date` theo quý lịch. ETL đọc summary, không bổ sung bằng chứng công bố gốc. Ngày kết thúc kỳ không đáp ứng điều kiện `available_at <= prediction_at`.

SHA-256 của Parquet gốc:

`8d2e2e5e51632710dc03e1e58850960a5cd20d64cb1080ef8c23fee15e3145e1`

Không có filing ID trùng. Tất cả 1.226 đường dẫn source summary tồn tại. Đây là kiểm tra cấu trúc/provenance nội bộ, không chứng minh dữ liệu an toàn theo thời gian.

### 2. Trường published_at ở tầng candidate không đi tới output

`financial_pipeline/src/models/document.py:31` có `DocumentCandidate.published_at`, nhưng `ProcessedDocument` không có trường tương ứng. `quarterly_pipeline.py:185–194` chỉ đưa source và URL vào `source_records`.

Canonical Parquet có 451 bản ghi: 169 URL HTTP và 282 URL file local. 331/1.226 kỳ có metadata khớp ticker/quý/năm; chỉ 78 kỳ có URL HTTP ứng viên. Match theo kỳ chưa chứng minh đúng phiên bản PDF. `downloaded_at` là thời điểm thu thập, không phải thời điểm công bố lịch sử.

### 3. report_date trong PostgreSQL không phải ngày công bố

`scripts/sync_parquet_to_database.py:95–104` tự gán report_date thành ngày cuối quý. Live schema có report_date nhưng không có published_at/available_at. Các bảng ESG cũng không có mốc công bố lịch sử; created_at/updated_at phản ánh thao tác hệ thống.

DDL trong Data.md không hoàn toàn giống live schema. Live `financial_reports_quarterly` có 3.748 dòng; 1.226 dòng có report_date trùng ngày cuối quý lịch. Dataset 1.226 kỳ là một tập con của DB, không phải toàn bộ bảng hiện tại.

### 4. Ground_truth dùng ngày giả định

`Ground_truth/scripts/02_multimodal_pit_join.py:65–78` đặt:

| Kỳ | Ngày được pipeline giả định |
| --- | --- |
| Q1 | 30/04 năm Y |
| Q2 | 15/08 năm Y |
| Q3 | 30/10 năm Y |
| Q4 | 30/03 năm Y+1 |
| ESG năm Y | 30/04 năm Y+1 |

Backward as-of join tại dòng 144 và 159 là hướng ghép phù hợp, nhưng không thể sửa một khóa thời gian không đúng. Q2 thường và báo cáo bán niên soát xét có thể là hai phiên bản với hai mốc công bố khác nhau. Mốc hạn nộp/ngày giả định không bảo đảm báo cáo đã công bố trên thực tế.

Artifact 02_multimodal_features.parquet có 75.756 quan sát có BCTC và 63.367 có ESG. Không có ngày giả định lớn hơn ngày quan sát. Có 567 quan sát dùng BCTC ngay ngày giả định, nhưng không có giờ công bố để kiểm tra cutoff. Các con số này không phải số lượng mẫu đã xác minh an toàn theo công bố thật.

Ground_truth có 1.235 khóa BCTC độc nhất, trong đó 17 khóa không có trong Parquet cuối hiện tại; 8 khóa của Parquet cuối không xuất hiện trong artifact Ground_truth. Cần khóa snapshot/version của nguồn để tái lập. Danh sách 17 khóa được lưu riêng.

### 5. POW Q2/2024 có bằng chứng xác minh

[Trang công bố PV Power](https://pvpower.vn/vi/post/bao-cao-tai-chinh-ban-nien-nam-2024-sau-soat-xet-6137.htm) ghi ngày 28/08/2024 lúc 18:00, đính kèm báo cáo tài chính hợp nhất bán niên sau soát xét.

[PDF chính thức](https://pvpower.vn/pow-media/to-ir/20240828---POW---Bao-cao-tai-chinh-hop-nhat-ban-nien-nam-2024-sau-soat-xet.pdf) trùng hoàn toàn với `BCTC_Done/POW/POW_raw/POW_Q2_2024.pdf`. Trang đầu local PDF có công văn số 1631/TB-ĐLDK và xác nhận đã công bố trên website ngày 28/08/2024; đã render và xem trực quan.

SHA-256 hai PDF: `fc77788152af4d12ac5ed7d440e379b2dca4ffbeb226041da5a5e7f4f27adb8a`.

Parquet cuối và Ground_truth trùng tài sản 80.882,40 tỷ VND, vốn chủ sở hữu 34.136,96 tỷ VND, doanh thu 15.625,30 tỷ VND, lợi nhuận sau thuế 657,76 tỷ VND và trùng toàn bộ MD&A. CFO thiếu ở cả hai, không dùng làm bằng chứng khớp số liệu.

Ground_truth gán ngày 15/08/2024. Có 9 quan sát trước ngày công bố 28/08 và thêm 1 quan sát ngày 28/08 trước mốc 18:00 nếu quyết định tại cuối phiên. Cần ghép lại 10 quan sát này theo cutoff sử dụng thực tế và phiên bản thông tin đã khả dụng.

### 6. Không được thay ngày công bố bằng ngày ký PDF

496 kỳ có chuỗi timestamp ký trong hai trang đầu PDF. Có 29 kỳ có ngày ký muộn hơn ngày giả định. Đây là danh sách cảnh báo ưu tiên xác minh; timestamp ký chưa được kiểm chứng mật mã và không tự chứng minh thời điểm công bố.

Ví dụ POW Q2/2024 đã được xác minh độc lập bằng công văn và nguồn web ở trên. Các kỳ khác vẫn là ứng viên, không cộng thành số ca leakage chắc chắn.

[Trang báo cáo Hòa Phát](https://www.hoaphat.com.vn/quan-he-co-dong/bao-cao-tai-chinh) ghi báo cáo quý II/2026 ngày 30/07/2026 và báo cáo hợp nhất soát xét 6 tháng ngày 28/08/2026. Ví dụ này cho thấy cần phân biệt phiên bản, không chứng minh tất cả Q2 đều bị leakage.

### 7. ESG và thông tin so sánh cần thời gian theo nguồn công bố

Parquet ESG local tại `ESG_Crawler/annual_report_evidence_features.parquet` hiện có 131 dòng và không có publication timestamp. Live ESG addon có 283 dòng, ESG metrics yearly có 293, evidence units có 1.916; các bản local không thể được coi tự động là cùng snapshot với DB.

[Thông báo chính thức FPT](https://fpt.com/vi/tin-tuc/5-nam-lien-tiep-fpt-ra-mat-bao-cao-thuong-nien-ban-pdf-va-digital) ngày 02/04/2025 giới thiệu BCTN 2024. Không thể dùng toàn bộ nội dung báo cáo này cho dự báo ngày 10/02/2025 chỉ vì năm báo cáo là 2024. Ví dụ FPT đã xác minh ở cấp nguồn công bố, chưa hash-match với file ESG local.

Với số phát thải năm 2023 xuất hiện trong BCTN 2025 công bố năm 2026: giữ measurement_year=2023, source_report_year=2025 và thời điểm khả dụng theo chính phiên bản nguồn năm 2026. Nếu có công bố cũ thì giữ riêng bản cũ cùng timestamp của nó; không đưa giá trị mới hoặc số điều chỉnh ngược về mẫu 2023.

`filings_crawler.py:175–177` ở pipeline legacy cũng lấy BCTN cùng năm hoặc năm trước mà không kiểm tra ngày công bố. Đây là đường có nguy cơ đưa ngữ cảnh tương lai vào narrative. Chưa khẳng định summary cuối hiện tại được sinh từ đường legacy này.

### 8. Versioning hiện tại không đáp ứng tái lập point in time

ETL dedup theo filing_id và ưu tiên Phase 7. Canonical writer giữ bản cuối theo ticker/year/quarter/document_type; DB UPSERT theo ticker/year/quarter. Các cơ chế này không bảo tồn mọi phiên bản công bố có cùng kỳ báo cáo.

Thêm duy nhất ngày công bố đầu tiên rồi gắn vào số liệu điều chỉnh mới nhất vẫn gây rò rỉ. Cần lưu nội dung, hash, thời gian công bố của từng phiên bản.

## Cách khắc phục cần ưu tiên

1. Thu thập publication manifest theo từng tài liệu và phiên bản: ticker, kỳ thực tế, loại tài liệu, source URL, disclosure URL, PDF hash, published_at, timezone, độ chính xác timestamp, bằng chứng công bố và trạng thái xác minh.
2. Tách published_at khỏi downloaded_at/ingested_at; định nghĩa available_at theo cutoff dự báo và lịch phiên giao dịch. Nếu chỉ biết ngày thì dùng chính sách bảo thủ đã công bố, ví dụ phiên giao dịch tiếp theo, và ghi rõ đó là chính sách thay vì timestamp biết chắc.
3. Thiếu bằng chứng công bố thì giữ unknown và loại khỏi dataset PIT nghiêm ngặt. Proxy có thể dùng trong thí nghiệm độ nhạy nhưng phải có cờ is_estimated và không được tuyên bố không leakage.
4. Lưu phiên bản bất biến theo hash/ID cùng ngày hiệu lực; không ghi đè báo cáo cũ và không backfill giá trị restated theo ngày công bố bản gốc.
5. Ghép bằng available_at <= prediction_at cho cả bảng số, MD&A, ESG và evidence; số liệu so sánh giữ năm đo lường độc lập với năm công bố.
6. Rebuild Ground_truth sau khi manifest đủ; kiểm tra lại các khóa DB không thuộc Parquet snapshot. Không chỉ đổi tên các cột ngày hiện có.
7. Test bằng nguồn công bố độc lập: trước công bố, cùng ngày sau cutoff, cuối tuần/ngày nghỉ, unknown timestamp, bản điều chỉnh và comparative-year evidence. Các test hiện tại hardcode ngày proxy cần thay đổi khi sửa pipeline.

## Artifact kiểm tra

- `filing_publication_audit.csv`: tất cả 1.226 kỳ, nguồn local/metadata ứng viên, chữ ký ứng viên, proxy date và trạng thái xác minh.
- `signature_after_proxy_candidates.csv`: 29 ứng viên cần kiểm tra thêm.
- `pow_publication_evidence.json` và `pow_q2_2024_cover.png`: bằng chứng trường hợp POW.
- `pow_2024q2_before_publication_candidates.csv`: 10 quan sát cần kiểm tra/ghép lại.
- `database_schema_snapshot.json`: schema live không có credentials.
- `database_only_filing_keys.csv`, `ground_truth_only_filing_keys.csv`: chênh lệch phạm vi nguồn.
- `audit_summary.json`, `temporal_field_search.json`: số liệu và vị trí tìm kiếm có thể đối chiếu.

Đã kiểm tra toàn bộ dòng dataset và đường đi dữ liệu liên quan tới nhận xét. Chưa thu hồi ngày công bố gốc cho tất cả 1.226 tài liệu từ Internet: 1 tài liệu đã hash-match và xác minh ngày công bố, 1.225 kỳ còn cần xác minh. Việc thiếu publication metadata trên toàn bộ dataset không đồng nghĩa mọi dòng đều đã gây leakage trong mọi mẫu dự báo.
