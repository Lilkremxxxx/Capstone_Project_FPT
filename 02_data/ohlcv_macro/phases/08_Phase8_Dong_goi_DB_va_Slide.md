# Phase 8: Chẩn đoán khối lượng, snapshot tăng dần, xuất database, dựng bộ slide

**Thời gian (mốc file):** 08/10/2026 11:53 (`diag_volume.json`), 11:57 (snapshot Vietcap, `incremental.py`), 12:17 (`export_db.py`, `db_export/MANIFEST.json`), 18:45 (bản sao lưu slide); `slides/build_deck.js` cập nhật 09/10 20:39 và 11/10 20:06.
**Thư mục:** `ohlcv/data/snapshots/`, `ohlcv/diag_volume.py`, `db_export/`, `export_db.py`, `slides/`

## 1. Chẩn đoán khối lượng (`diag_volume.py`)
Bốn cách định nghĩa khối lượng được thử trên 80.211 cặp: Vietcap khớp vs SSI khớp (38,61%); Vietcap tổng (khớp + thỏa thuận) vs SSI khớp (22,43%); các tổ hợp có thỏa thuận của SSI (0%). Tỷ lệ khớp theo năm: 2020 90,76%; 2021 97,46%; 2022 69,15%; 2023 0,03%; 2024 0%; 2025 0%; 2026 1,05%. Tỷ lệ SSI/Vietcap có trung vị 0,9997; độ chênh tuyệt đối trung vị 2.525 cp và chỉ 1,15% độ chênh chia hết cho 100.
**Đọc kết quả (suy luận):** Vietcap có phần lô lẻ mà SSI không có từ 2023. Chưa có tài liệu của nhà cung cấp xác nhận, và chưa xác định nguồn nào đổi cách tính. Cũng có kết quả về giá mở cửa: 1.122 ô lệch đều ở 2020-2021; `shares_outstanding` đổi 8,5 lần/mã (trung vị), chỉ 4/48 mã không đổi.

## 2. Tải tăng dần và phát hiện sửa lịch sử (`datafetch/incremental.py`)
- Gọi API cho N phiên gần nhất; lưu phản hồi JSON gốc vào `data/snapshots/vietcap/<ngày>/<mã>.json` kèm SHA-256 và `fetched_at` trong `MANIFEST.jsonl`; so từng ô số với cache và ghi mọi thay đổi vào `revisions.jsonl` (không ghi đè); 403/429 dừng và cooldown 6 giờ; 1 yêu cầu/giây, tuần tự.
- Lần chạy 08/10/2026 (04:57Z): 25 dòng mỗi mã; `revisions.jsonl` = **0 dòng** (chưa phát hiện nhà cung cấp sửa lịch sử).

## 3. Xuất database (`export_db.py`)
- 9 bảng: `ohlcv_daily` (80.832 x 45), `features_daily` (80.832 x 25), `features_explain`, `labels` (75.672), `dim_stock` (48), `annual_summary` (336), `macro_daily` (1.684 x 47), `macro_events` (367), `macro_series` (22.703).
- Quy ước: dòng no_trade → NULL; không xuất `adj_open/high/low/close` và `adj_factor` của file gốc (neo ở phiên cuối); `adj_close_pit` chỉ dùng tỷ lệ; `volume` gồm lô lẻ; `foreign_*` và `avg_price` gồm thỏa thuận; macro dùng `avail_date`.
- `MANIFEST.json`: số dòng, SHA-256 từng CSV, **34 kiểm tra toàn vẹn**. Không xuất tensor, scaler, evidence cards.
- **Chưa chạy thử** DDL và lệnh nạp PostgreSQL trên server thật (ghi trong README).

## 4. Bộ slide (`slides/`)
- Bộ 30 slide gồm bốn khối dữ liệu (BCTC, tin tức, giá và vĩ mô, báo cáo thường niên), dựng bằng `pptxgenjs` từ `build_deck.js`; mọi sơ đồ và biểu đồ là hình khối gốc để sửa được. Mục 03 "Giá và vĩ mô" là slide 15-21.
- 11/10/2026: viết ghi chú diễn giả cho slide 15-21 (lời nói + số thật) và thêm bảng bốn fold vào slide 20; thêm bước tách đoạn cho ghi chú; kết quả lưu ở `FinSTAR_DuLieu_v2.pptx` (file gốc đang mở trong PowerPoint nên không ghi đè; bản trước khi sửa: `FinSTAR_DuLieu.before_notes.pptx`). Chỉ slide 20 và ghi chú 15-21 thay đổi so với bản trước (đã so từng slide).
