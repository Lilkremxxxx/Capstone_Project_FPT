# Phase 4: Macro vòng 1, sáu nguồn, quy tắc thời điểm, 16 đặc trưng, đo giá trị

**Thời gian (mốc file):** code 06/10/2026 18:49-19:19 (`__init__`, `asof`, `join`, `scale`, `sources/yahoo|fred|vnindex|sbv`); cache FRED/Yahoo 06/10 19:01; snapshot kết thúc vòng 1 lúc 07/10 14:40 (`out_macro_round1_snapshot/`); VN-Index qua vnstock cache 07/10 15:39.
**Thư mục:** `macro/pipeline_macro/`, `macro/out_macro/`
**Mã nguồn:** `fetch.py` (RawCache), `asof.py`, `clean.py`, `features.py`, `scale.py`, `splits.py`, `evaluate.py`, `sources/`

> Ghi chú: phần chuyển thư mục `Desktop/macro` → `Desktop/finstar/macro` diễn ra ngày 07/10/2026 (theo ghi nhận phiên làm việc). Từ đó pipeline OHLCV nằm ở `finstar/ohlcv/` và macro ở `finstar/macro/`.

## 1. Mục tiêu
Thu thập các biến vĩ mô từ nguồn công bố gốc, gắn đúng thời điểm khả dụng, sinh đặc trưng cho từng phiên và đo giá trị thật của chúng.

## 2. Thực nghiệm
- **Kho dữ liệu thô `raw/`:** mọi phản hồi lưu kèm `.meta.json` (URL, tham số, SHA-256, `fetched_at`); không ghi header (tránh lộ khóa API); gặp 401/403/captcha ném `SourceBlocked`.
- **Nguồn:** SBV (API Liferay `content-structures/137473`, cửa sổ theo năm của `datePublished`), Yahoo (`yfinance`, `auto_adjust=False`) cho DXY, Brent, S&P 500, FRED chỉ để đối chiếu, vnstock cho VN-Index.
- **Quy tắc thời điểm:** `avail_date` cho từng dòng; USD/Brent/S&P: d+1; VN-Index: d; SBV: d (hoặc ngày sau ngày đăng nếu đăng muộn); xăng: kỳ+1 (D6).
- **Gộp thông báo SBV:** gộp theo (số văn bản, ngày ban hành), bỏ 320 bản ghi cuối tuần lặp lại thông báo thứ Sáu (D2); còn 1.565 thông báo.
- **Xác minh giờ đăng SBV:** 333 bản ghi có dấu thời gian thật, 325 đăng trước 09:00 (sớm nhất 07:32); 8 bản đăng muộn lùi sang ngày sau (D3).
- **16 đặc trưng, mặt nạ, tuổi dữ liệu:** `fx_ret5/20`, `usd_ret5/20`, `usd_vol20`, `brent_ret5/20`, `brent_vol20`, `petrol_chg_last`, `petrol_age`, `spx_ret1/5`, `vni_ret5/20`, `vni_vol20`, `vni_dd252`.

## 3. Rào cản và quyết định
- **SBV vòng 1:** sau khi tải các cửa sổ năm 2018-2026, các lần thăm dò thêm bị WAF trả 403; đã dừng (mốc cooldown bảo thủ 06/10 12:17Z, D44). Cổng thiếu bản ghi (xem Phase 5).
- **Brent vòng 1:** thay lợi suất Yahoo bằng FRED ở mọi ngày chênh > 0,05 → 27 ngày bị thay (quá rộng, sửa ở Phase 5).
- **"k phiên trước" của fx** đổi thành "phiên VN thứ k trước d" (D4); các phương án (i)-(iv) đã thử và loại ghi trong `DECISIONS.md`.
- **UA:** FRED treo với UA tùy biến nên giữ UA mặc định (D5).
- **Chuẩn hóa MAD = 0:** dùng độ lệch chuẩn dữ liệu đã cắt đuôi (D11).

## 4. Số liệu thu được (cuối vòng 1, sau đó được cập nhật)
Đối chiếu: DXY vs FRED 0,7664 (Đạt); S&P vs FRED lệch lớn nhất 0,1189% (Đạt có ghi chú); Brent vs FRED 0,8289; VN-Index vs trung bình 48 mã 0,9540 (Đạt, 1.683 phiên).

## 5. Bằng chứng
`macro/out_macro_round1_snapshot/`, `macro/out_macro/source_audit.md`, `macro/out_macro/DECISIONS.md` (mục 1-12).
