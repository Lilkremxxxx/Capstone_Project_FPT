# Phase 5: Macro vòng 2, chẩn đoán SBV, crawl MOIT, quy tắc Brent v2, mô-đun phản ứng ngành

**Thời gian (mốc file):** 07/10/2026, từ 14:34 (`sbv_backfill.py`) đến 22:26 (`moit_manual.py`); lần SBV trả 403 lúc 14:35 (07:35Z); crawl MOIT cache 17:12-20:58; mô-đun ngành `sector/` 15:42-18:26.
**Thư mục:** `macro/pipeline_macro/sources/`, `macro/pipeline_macro/sector/`, `macro/out_macro/raw/{sbv,moit}/`

## 1. Mục tiêu
Kiểm tra giả thuyết lỗ hổng SBV do cách truy vấn; dựng chuỗi giá xăng từ nguồn gốc; sửa quy tắc Brent; xây mô-đun đo phản ứng của ngành với các cú sốc vĩ mô.

## 2. Chẩn đoán lỗ hổng SBV
- **Giả thuyết:** phần thiếu do cách truy vấn (giới hạn bản ghi, phân trang, cửa sổ ngày).
- **Kiểm tra cache:** mỗi cửa sổ năm trả 196-283 bản ghi, `totalCount` = số bản ghi, `lastPage` = 1 (không bị cắt).
- **Truy vấn kiểm tra (UA tự khai báo, 10 giây/yêu cầu):** tuần 26/10-02/11/2024 theo `datePublished` và theo `dateCreated` chỉ trả 1 bản ghi (01/11/2024); lọc tiêu đề `28/10/2024` trả 0; cửa sổ 24/12/2024-08/01/2025 trả 1 bản ghi. Yêu cầu thứ 5 (`title eq '02/01/2025'`) bị **HTTP 403** lúc 2026-10-07T07:35:35Z; dừng ngay, cooldown 6 giờ.
- **Kết luận:** giả thuyết bị bác bỏ; cổng không lưu các bản ghi đó (số thông báo nhảy cóc 369 → 383). Không chạy `--backfill`.
- **Độ phủ đúng ngày theo năm:** 2020 77,38%; 2021 74,00%; 2022 75,10%; 2023 75,10%; 2024 76,80%; 2025 57,43%; 2026 100%. Tổng 75,65%.

## 3. Crawl giá xăng MOIT (người dùng cho phép)
- URL tìm kiếm gợi ý (`/tim-kiem.html`) trả 404; đường đúng lấy từ biểu mẫu của trang: `/?page=search&keyword=...`. Các trang sau tải bằng POST tới `/?module=Content.Listing&cmd=redraw`, `itemsPerPage` = 50.
- Đọc `robots.txt` trước (không chặn `/tin-tuc/`, `/?page=search`); UA tự khai báo; 1 yêu cầu/10 giây; ≤ 250 yêu cầu/lần; dừng khi 403/429.
- **Kết quả:** 891 trang đọc, 169 trang có giá E5RON92, 674 trang lỗi đọc (chủ yếu "văn bản điều hành" chỉ có PDF). E5RON92: 159 kỳ (01/2018-10/2026); DO 0,05S: 206 kỳ (11/2014-10/2026). Kiểm tra nhất quán nội tại: 88/132 (E5) và 95/143 (DO) kỳ khớp; các kỳ không khớp đều giải thích được bằng kỳ bị thiếu. Xung đột giữa trang cùng kỳ: 0.
- **Thời điểm:** thông báo đăng ~14:36-15:00 nên dùng từ phiên kế tiếp (`period < t`).

## 4. Quy tắc Brent v2
Thay lợi suất Yahoo bằng FRED khi **đồng thời** (i) |r_yahoo − r_fred| > 0,05 (cùng khoảng lợi suất) và (ii) ngày là ứng viên đổi hợp đồng (3 ngày làm việc cuối tháng hoặc 2 ngày đầu tháng). Số ngày bị thay 27 → 9; 18 ngày giữ Yahoo gắn `spot_futures_gap`. Cú sập 21/04/2020 (19,33 USD) giữ nguyên.

## 5. Mô-đun phản ứng ngành (`sector/`)
- **Sơ đồ ngành:** ICB từ vnstock (VCI), 8 nhóm (Ngân hàng 12 mã, Bất động sản 9, Tiêu dùng và bán lẻ 8, Vật liệu cơ bản 6, Dầu khí-năng lượng-tiện ích 4, Chứng khoán 3, Vận tải-hàng không 3, Khác 3: BVH, CII, FPT).
- **Cú sốc, đợt, trạng thái:** gộp sự kiện cùng driver, cùng hướng cách nhau ≤ 5 phiên (D25); ngưỡng Q90 trên lịch phiên mở rộng về trước 2020 (D24).
- **Bảng sự kiện:** 8 ngành x 5 driver; p thô bằng t-test một mẫu, CI95 bằng bootstrap (2.000 lần, seed từ sha256) (D26); độ nhạy OLS với HAC Newey-West (D27).
- **Kiểm chứng:** 81 bảng as_of, 15.059 lượt đợt đều có t*+5 ≤ as_of; 12 ô độ nhạy khớp `statsmodels` (sai khác 2,89e-15); 12 ô sự kiện khớp cài đặt thứ hai (9,99e-16).

## 6. Kết quả đo
89/1.888 ô p < 0,05 (4,7%) so với placebo trung bình 4,6% (p95 6,1%): không vượt p95. Tỷ lệ cùng dấu sau 12 tháng 0,580 (CI95 [0,550; 0,609]) và beta5f 0,549 (CI95 [0,521; 0,577]); ghi chú là cận lạc quan vì các ô tương quan.

## 7. Lãi suất điều hành
Cổng SBV chỉ có 1 bản ghi (QĐ 1123/QĐ-NHNN ngày 16/06/2023: tái cấp vốn 4,5%, tái chiết khấu 3,0%). Trường `ngayApDung` (19/03/2023) mâu thuẫn với ngày ký → dùng ngày trong tiêu đề (19/06/2023), gắn cờ. Không điền lịch sử từ trí nhớ.
