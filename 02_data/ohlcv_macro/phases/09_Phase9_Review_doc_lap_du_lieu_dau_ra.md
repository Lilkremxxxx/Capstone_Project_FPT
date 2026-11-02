# Phase 9: Review độc lập dữ liệu đầu ra (11/10/2026)

**Thời gian:** 11/10/2026.
**Phương pháp:** không tin báo cáo của pipeline; tự tính lại từ dữ liệu gốc rồi so với file đầu ra. Mức kết luận: Đạt / Không đạt / Chưa thể đánh giá.

## 1. Kiểm tra đã thực hiện

| Kiểm tra | Kết quả |
|---|---|
| Nhãn `y_5d`, `fwd_ret_5d`, `is_flat`, `y_5d_rel`, `label_end_date` tính lại từ `ohlcv_clean` cho 75.672 mẫu | **Đạt**, 0 lệch (sai số lớn nhất 5e-16) |
| `sample_id` = 0..N−1, không trùng (mã, ngày), đúng thứ tự | **Đạt** |
| Chia tập: nhãn train kết thúc trước ngày đầu val; nhãn val kết thúc trước ngày đầu test | **Đạt** |
| `windows_X` [75.672, 60, 5]: NaN, vô cùng; tính lại 300 mẫu từ giá gốc | **Đạt**: 0 NaN, 0 inf; sai số lớn nhất 2,1e-7 |
| Scaler OHLCV: tính lại trung vị và p1 trên train cho 21 đặc trưng; áp scaler tái tạo `features_z` | **Đạt**, khớp (sai số 1,2e-7) |
| `ohlcv_clean`: OHLC, giá ngoài trần/sàn, volume ≤ 0, trùng lặp, `return` vs `close/ref − 1`, no_trade → NaN | **Đạt**, tất cả bằng 0 |
| Macro: tính lại 11 đặc trưng từ `macro_series_clean` theo `avail_date` | **Đạt**, sai số lớn nhất 4e-8, cùng mẫu NaN |
| PIT: `obs_date` của Mỹ ≥ t (vi phạm); VN-Index > t | **Đạt**, 0 vi phạm; tuổi Mỹ 1-4 ngày; không có giá trị nào vượt ngưỡng tuổi mà vẫn được dùng |
| `macro_X` khớp `macro_features_z` theo ngày; 1.684 ngày VN-Index trùng lịch OHLCV | **Đạt** |
| SHA-256: 15 file `ohlcv/out`, 17 file `handover_macro`, 9 CSV `db_export`; SQLite `integrity_check` | **Đạt** |
| `db_export`: số dòng khớp; `labels.csv` khớp `samples_index`; 34/34 kiểm tra manifest | **Đạt** |
| Thẻ bằng chứng: 75.672 thẻ; lấy mẫu khoảng 50 thẻ so với `features_raw` | **Đạt** (chỉ là kiểm tra mẫu) |
| Test macro | **Đạt**, 29/29 (chạy lại) |
| Test OHLCV (khoảng 4 phút) | **Chưa chạy lại** trong phiên này |

## 2. Phát hiện cần biết (chưa xử lý)
1. `dist_hi252` và `dist_lo252` thiếu 7,5%, `mom_120_20` thiếu 2,65% trong mẫu hợp lệ (đầu 2020); không có cờ mặt nạ riêng.
2. `fown_chg20`: 1.058 dòng (1,3%) có |z| > 10 (max 9,5, min −10,7), do thang MAD rất nhỏ (0,003); đã bị cắt ở p1/p99 nên bị chặn.
3. Nhãn "tăng": train 52,8%, val 55,5%, test 46,6%.
4. Trôi phân phối: ví dụ `logval20` trung vị z trên test = +0,65, `fnet5` = −0,30.
5. Macro: `fx_ret5` thiếu 24,9% và `fx_ret20` thiếu 26,6% trong các mẫu; hai đặc trưng xăng thiếu 18,1%; 12 đặc trưng được dùng thiếu 0%.
6. `brent_clean` là chỉ số tích lũy (phiên cuối 81,24 so với Yahoo 100,32), chỉ dùng tính lợi suất.
7. Nghiệm thu của chính pipeline: IC `obi5` LỆCH; MCC lớn nhất 0,0405 Không đạt (kỳ vọng < 0,03).

## 3. Chưa thể đánh giá
Độ đúng của giá so với số liệu gốc HOSE/HNX; độ đúng của tỷ giá, Yahoo, FRED so với nguồn gốc; điểm gãy khối lượng năm 2023; thiên lệch chọn mẫu (48 mã lớn đang giao dịch); khả năng dự báo thật; PostgreSQL trên server thật.

## 4. Đính chính của phiên review
- **ρ = 0,207 trên slide 18 là đúng:** `acceptance_report.md` mục 7 ghi Spearman 0,2070 (CI95 0,157-0,251, n = 1.697, từ 2020). Một lần trả lời trước, mình nói "chưa tìm thấy nguồn" là chưa tìm kỹ. Phép tính lại nhanh của mình (log-return, từ 12/2018) ra khoảng 0,22 là do khác định nghĩa và mẫu.
- **Nguyên nhân lệch khối lượng:** ghi chú diễn giả ban đầu của slide 16 viết "Vietcap thiếu phiên ATC"; dữ liệu cho thấy SSI thường nhỏ hơn Vietcap và độ chênh lẻ, phù hợp với lô lẻ. Ghi chú đã được viết lại (suy luận, chưa có xác nhận của nhà cung cấp).
- **Slide 20:** chỉ nêu fold 2023 là dễ gây hiểu lầm vì 12 đặc trưng sạch vượt placebo ở 2024 và 2026; đã thêm bảng bốn fold.

## 5. Kết luận
Về kỹ thuật, dữ liệu đầu ra chuẩn và nhất quán: nhãn, cửa sổ, scaler và đặc trưng macro tái tạo được chính xác, không phát hiện rò rỉ thời điểm, ghép macro với OHLCV khớp từng dòng, file bàn giao toàn vẹn. Chưa thể khẳng định chuẩn về nguồn gốc vì chưa đối chiếu với nguồn chính thức. Đủ tốt để vào giai đoạn 3, với điều kiện xử lý NaN (mục 2.1), chú ý `fown_chg20` (2.2) và dùng AUC hoặc MCC thay vì độ chính xác thô (2.3).
