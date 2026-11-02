# Kiểm tra CafeF, Vnstock và Vietcap

Ngày kiểm tra trực tiếp: 14/10/2026. Không cần đăng nhập cho các request đã thử.

| Nguồn | Phạm vi đã kiểm tra | Kết quả |
|---|---|---|
| Vietcap IQ API | BALANCE_SHEET của toàn bộ 48 mã trong dataset | 1.633 bản ghi quý; lấy publicDate ứng viên cho đủ 1.226 kỳ hiện tại. Chưa liên kết PDF/payload gốc. |
| Vnstock 4.0.2 đang cài | Chạy Finance.balance_sheet của POW nguồn VCI | Trả 122 chỉ tiêu với 4 cột quý; output thông thường không có publicDate. Source local cho thấy lấy cùng Vietcap IQ API. Đây không phải hai nguồn xác minh độc lập. |
| CafeF | Danh sách BCTC năm 2024 của POW, HPG, VCI | 30 link PDF, tải thử 18 bản (hợp nhất, hoặc báo cáo VCI); 7 bản trùng SHA-256 PDF gốc. Cột Thời gian là Qx/YYYY hoặc CN/YYYY, không phải ngày công bố. |
| Vietcap quan hệ cổ đông | 6 trang danh sách, 40 trang báo cáo 2020–2026 và 40 PDF đính kèm | 2 PDF trùng hash kho gốc, có ngày đăng trên trang chính thức; đã bổ sung 2 kỳ VCI. |

## Khác biệt ngày provider

Đối chiếu với 58 kỳ đã xác minh trước lượt này, dùng ngày Việt Nam của bằng chứng gốc: 25 ngày trùng, 33 ngày khác; 3 ngày provider sớm hơn và 30 ngày muộn hơn. Chưa kết luận mọi khác biệt là lỗi provider: dữ liệu provider có thể dùng bản kiểm toán/soát xét khác hoặc mốc cập nhật khác.

- POW Q2/2024: publicDate API 29/08/2024; bằng chứng chính thức 28/08/2024 lúc 18:00.
- POW Q4/2022: publicDate API 31/01/2023; PDF snapshot gốc hiện tại trùng báo cáo công bố 15/03/2023. Dùng ngày API cho snapshot này có thể đưa phiên bản công bố sau vào quá khứ.
- Không dùng provider_update_date, serverDateTime, ngày trong tên URL/CDN hoặc ngày của bài phân tích thay ngày công bố báo cáo.

## Hai kỳ đã bổ sung

- [VCI Q2/2020](https://www.vietcap.com.vn/quan-he-co-dong/bao-cao-tai-chinh-6-thang-dau-nam-2020): 14/08/2020; PDF SHA-256 `a92b1d41ba9ebb5f3af5fd6cc8ee7a643e72d1202aef1772d8fc13ee1329e83a`.
- [VCI Q3/2024](https://www.vietcap.com.vn/quan-he-co-dong/bao-cao-tai-chinh-quy-3-nam-2024): 18/10/2024; PDF SHA-256 `8357dc73d66e476dd9da993ebe4b0ec76fb39fbdf39fc5842c4dac4db0c5a9cf`.

Mỗi kỳ được kiểm tra mapping PDF/payload đóng băng, ngày sau cuối kỳ và hash download trùng PDF gốc. Chỉ biết ngày nên available_at dùng phiên tiếp theo theo lịch giao dịch hiện có. Không thay timestamp của 58 phiên bản đã xác minh.

Đã cập nhật Parquet cuối, archive phiên bản, PostgreSQL và rebuild Ground_truth Phase 2/3/4: 60 kỳ xác minh, 1.166 kỳ chưa biết. 13.258/79.676 observation có BCTC đủ chứng cứ (16,64%). ESG vẫn chưa xác minh. 53 test liên quan pass, 293 test khác deselect.

## Bằng chứng được lưu

Trong `secondary_source_probe/`: raw JSON API 48 mã; `vci_publication_candidates.csv`; `verified_vs_provider_dates.csv`; output `vnstock_pow_balance_sheet.csv` và `vnstock_probe.json`; HTML CafeF/Vietcap; danh sách link, kết quả tải và hash trong `pdf_download_results.json`; hai manifest entry đã áp dụng trong `applied_publication_entries.jsonl`.

Các ngày API hiện chỉ là ứng viên và chưa được đưa vào published_at của những kỳ thiếu chứng cứ. Kết quả CafeF là thử nghiệm ba mã/năm 2024, không chứng minh đã kiểm tra đầy đủ CafeF của 48 mã. Vnstock bản mở rộng vnstock_data chưa cài và chưa được chạy trong lượt này.
