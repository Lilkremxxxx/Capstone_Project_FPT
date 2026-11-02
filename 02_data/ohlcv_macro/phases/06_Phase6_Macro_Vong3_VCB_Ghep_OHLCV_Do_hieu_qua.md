# Phase 6: Macro vòng 3, Vietcombank, ghép OHLCV, mô hình (b)/(c), `--market vnindex`

**Thời gian (mốc file):** 07/10/2026 22:47 (`splits.py` macro) → 08/10/2026 02:15; snapshot trước ghép OHLCV 07/10 22:56; cache VCB hoàn tất 08/10 01:36; `vcb.py`, `checks.py`, `report.py` 08/10 01:54; hoàn tất toàn bộ vòng 3 lúc 08/10 02:15 (theo ghi nhận phiên làm việc).
**Thư mục:** `macro/pipeline_macro/` (`join.py`, `evaluate.py`, `sources/vcb.py`), `ohlcv/pipeline/market.py`, `ohlcv/out_vnindex/`

## 1. Mục tiêu
Thử Vietcombank làm nguồn tỷ giá thay thế; ghép macro vào chỉ mục mẫu của OHLCV; đo (b) chỉ OHLCV và (c) OHLCV + macro; thêm tùy chọn chỉ số thị trường VN-Index vào pipeline OHLCV.

## 2. Quyết định người dùng
- **Bỏ VietDataverse** (D31): xóa `sources/vdv.py`, mọi lệnh gọi `api.vietdataverse.online` và mọi chỗ đọc khóa API; tài liệu nguồn chỉ dùng như bản đồ nguồn gốc, mã là cài đặt độc lập. Số yêu cầu tới `vietdataverse.online` trong mọi nhật ký: **0**.
- **Đường dẫn pipeline OHLCV** do người dùng chỉ định: `finstar/ohlcv/out`. Bản `Desktop/finstar_ohlcv` (30 mã, đến 05/2023) không dùng.

## 3. Vietcombank (thăm dò, backfill, đánh giá)
- Endpoint công khai `vietcombank.com.vn/api/exchangerates?date=YYYY-MM-DD`; `robots.txt` cho phép; UA tự khai báo, 1 yêu cầu/10 giây, ≤ 250 yêu cầu/lần chạy, chạy tiếp từ cache.
- Đã hỏi 1.733 ngày: 1.495 ngày có số đúng ngày, 238 ngày rỗng (`Count = 0`: 2019: 49, 2020: 67, 2021: 60, 2022: 62), 0 ngày trả sai ngày; 2 phản hồi có byte lặp thừa ở cuối (đọc đối tượng đầu).
- `UpdatedDate` luôn 23:00 của chính ngày dữ liệu → bản cuối ngày, dùng từ phiên sau (`d < t`, D33).
- **Tiêu chí đặt trước khi xem kết quả (D34):** lịch sử ≥ 2 năm, tương quan log-return ngày (giá bán) với SBV ≥ 0,8, chuỗi không đổi dài nhất ≤ 10 phiên, phủ đúng ngày ≥ 98%.
- **Kết quả:** lịch sử ~6,67 năm (Đạt); tương quan 0,1880 trên 961 cặp và chuỗi không đổi dài nhất 16 phiên (Không đạt); phủ 88,78% (Không đạt). → tỷ giá vẫn dùng SBV ở trạng thái degraded.

## 4. Ghép OHLCV
- 75.672 mẫu từ `ohlcv/out/samples_index.parquet`; mốc chia tập lấy từ `splits.json` (quy tắc gán theo OHLCV; D12).
- `macro_X.npy` [75.672, 16]; thứ tự dòng khớp (0 ô lệch); NaN chỉ ở nơi mặt nạ ghi thiếu (0 ô NaN mà mask = 0); scaler chỉ fit trên 1.245 ngày train (2020-01-02 → 2024-12-24); cắt cụt 200 mẫu: 0 lệch.
- Mô hình (b) = 21 đặc trưng thật, (c) = + 16 macro; mỗi fold dùng scaler fit trên train của chính fold (D14).
- **Trước/sau khi ghép OHLCV (D39):** AUC (a) fold 2023 0,4914 → 0,5529; fold 2024 0,5207 → 0,5020; fold 2025 0,4967 → 0,5197; fold 2026 0,5913 → 0,5787. AUC đổi tới ±0,06 chỉ vì tập dòng, nên tín hiệu mức ngày không bền.

## 5. `--market vnindex` (OHLCV, D25-D26)
`r_mkt` = ln(1 + ret VN-Index) từ `vni_returns.parquet` thay trung bình đều trong `beta60`, `rs20`; ghi ra `out_vnindex/` để giữ nguyên `out/`. Tương quan r_mkt 0,9545 (1.683 phiên); `beta60`: Pearson 0,8689; IC 0,0289 → 0,0259; `rs20`: tương quan 0,9659; IC 0,0057 → 0,0057 (trùng vì Σr_mkt giống nhau cho mọi mã trong cùng ngày). Không chọn bản nào dựa trên IC.

## 6. Giá xăng và thẻ bằng chứng vòng 3
- `moit_fill`: thử 4 mẫu URL theo ngày cho thứ Năm còn thiếu; `moit_manual` hỗ trợ nhập thủ công. Kết quả: 63 kỳ còn thiếu (48 kỳ không có trang).
- Thẻ: chỉ driver `ready` được phát thẻ; 51 thẻ, 76 dữ kiện đều `weak`, `use_in_explanation = false`; 0 thẻ strong.

## 7. Tái lập và kiểm thử
Chạy hai lần: 30/30 file SHA-256 trùng nhau; pytest macro 28/28 và OHLCV 16/16 tại thời điểm đó (macro nay 29/29). Vận hành: job dài chạy tách rời bằng `Start-Process (bash.exe)` vì Claude Code thu hồi shell nền khi RAM thấp (máy 7,5 GB, Chrome nặng).
