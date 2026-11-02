# Bổ sung ngày công bố từ website chính thức

Ngày kiểm tra: 14/10/2026.

Đã khai thác [kho báo cáo Hòa Phát](https://www.hoaphat.com.vn/quan-he-co-dong/bao-cao-tai-chinh) và [kho công bố PV Power](https://pvpower.vn/vi/tag/bao-cao-tai-chinh-10.htm). Ngày/giờ trên trang chỉ được gắn với snapshot hiện tại khi PDF đính kèm tải về trùng SHA-256 với PDF gốc và mapping PDF/payload đã đóng băng.

- Tải 90 PDF ứng viên, có 21 bản trùng hash; 1 kỳ đã xác minh trước và 20 kỳ được bổ sung mới.
- Tổng hiện tại: 58/1.226 kỳ xác minh; 1.168 kỳ chưa biết, không được ghép vào dự báo.
- Parquet cuối, archive phiên bản, PostgreSQL và Ground_truth Phase 2/3/4 đã cập nhật.
- Ground_truth: 11.741/79.676 observation có BCTC xác minh (14,74%); ESG vẫn chưa có snapshot đủ bằng chứng.
- 53 test liên quan pass, 293 test khác deselect. Kiểm tra toàn bộ observation: không có BCTC ghép với available_at sau prediction_at. Các cột số liệu/text gốc không thay đổi.
- Recovery chạy lại giữ đủ 58 kỳ, bao gồm bằng chứng website bổ sung.

Ví dụ: [báo cáo năm 2024 của PV Power](https://pvpower.vn/vi/post/bao-cao-tai-chinh-nam-2024-6314.htm) công bố 31/03/2025 lúc 19:35; PDF trùng phiên bản gốc. Không thay ngày này bằng ngày công bố một bản quý IV chưa kiểm toán có hash khác.

Danh sách 20 kỳ và chứng cứ: `official_web_recovery/applied_publication_entries.jsonl`. Kết quả tải/đối chiếu và HTML nguồn được giữ trong cùng thư mục. Kiểm chứng hiện tại: `repair_verification.json`.

Các hướng bổ sung tiếp theo gồm kho công bố sàn giao dịch, kho quan hệ cổ đông của các doanh nghiệp còn lại và OCR ảnh trang công văn công bố. Với OCR, cần kiểm tra ảnh gốc, câu khẳng định đã công bố, ngày và đúng tài liệu trước khi nâng trạng thái xác minh. Nguồn trung gian có thể giúp tìm liên kết; muốn gắn ngày cho snapshot phải chứng minh đúng phiên bản. Ngày ký, hạn nộp và HTTP Last-Modified riêng lẻ không đủ để chứng minh ngày công bố.

Đối với BCTN/ESG, phải giữ measurement_year khác source_report_year và xác minh ngày khả dụng của chính báo cáo chứa số liệu; không đưa số so sánh được công bố sau về các mẫu quá khứ.
