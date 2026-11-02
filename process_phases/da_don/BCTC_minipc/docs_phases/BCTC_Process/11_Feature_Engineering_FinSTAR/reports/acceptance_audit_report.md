# Kết quả đóng gói sau sửa ngày công bố BCTC và ESG

- Số quan sát: 79,676.
- Số quan sát có BCTC xác minh nguồn và phiên bản: 75,448.
- Số quan sát có ESG xác minh: 0.
- Vi phạm available_at > prediction_at của BCTC đã ghép: 0 (đã kiểm tra toàn bộ trước đóng gói).
- Vi phạm kiểm tra cắt theo ngày trên ba mốc 2022/2023/2024: 0.
- Dữ liệu publication/version/hash được giữ trong canonical Parquet.
- Tabular feature mask giữ các trường BCTC/ESG chưa khả dụng ở trạng thái thiếu.

Độ phủ ngày công bố chưa đầy đủ. News giữ snapshot cũ; vĩ mô và OHLCV giữ cách xử lý hiện có.
Các kết quả trên kiểm tra BCTC/ESG; không chứng nhận mọi nguồn dữ liệu hoặc toàn bộ mô hình không leakage.
