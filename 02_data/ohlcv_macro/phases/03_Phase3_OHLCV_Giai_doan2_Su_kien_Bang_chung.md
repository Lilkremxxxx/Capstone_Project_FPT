# Phase 3: OHLCV giai đoạn 2, định giá, tổng hợp năm, event study, thẻ bằng chứng

**Thời gian (mốc file):** 06/10/2026 18:32-18:38 (`calendar.py`, `event_study.py`, `phase2.py`); đầu ra cuối 07/10/2026 23:12.
**Thư mục:** `ohlcv/pipeline/`, `ohlcv/out/`
**Mã nguồn:** `calendar.py`, `event_study.py`, `phase2.py`; test `test_phase2.py`

## 1. Mục tiêu
Cung cấp cho nhánh giải trình và nhóm tin tức các công cụ gắn sự kiện vào đúng phiên và các dữ kiện có nguồn truy nguyên được.

## 2. Thành phần
- **`valuation_inputs.parquet`:** (mã, ngày, close, shares_outstanding, market_cap, adv20).
- **`annual_summary.parquet`:** 336 dòng (48 mã x 7 năm): lợi suất năm, biến động năm hóa (√252), sụt giảm tối đa, thanh khoản trung bình, thay đổi sở hữu ngoại, cờ `is_partial_year` (D23).
- **Lịch phiên và ánh xạ thời điểm (`calendar.map_to_session`, D21):** thời điểm không múi giờ hiểu là giờ Việt Nam; công bố đúng hoặc trước 14:45 thuộc phiên đó; sau 14:45 hoặc ngày nghỉ thuộc phiên kế tiếp; vượt lịch → NaT.
- **Event study (`EventStudy`, D22):** CAR cộng `ar` trên phiên event+a..event+b; phiên no_trade đếm vào `n_missing`; `abn_vol` dùng trung vị 60 phiên trước.
- **Thẻ bằng chứng (`evidence_cards.jsonl.gz`, D20):** 75.672 thẻ, 2.862.150 dữ kiện; mỗi dữ kiện `{id, field, value, unit, as_of, source, text_vi}`, `source` dạng `<bảng>.<cột>`, bỏ dữ kiện NaN. Ghi nén gzip (`mtime=0` để SHA-256 tái lập) vì bản không nén khoảng 940 MB.

## 3. Quyết định
- Mặc định `r_mkt` = trung bình đều (D5); bản VN-Index ghi ra thư mục riêng (D25).
- Thẻ chỉ chứa dữ kiện truy về được tới (mã, ngày) trong file cùng tên ở `out/`.

## 4. Kiểm chứng
- Test `test_phase2.py` kiểm công thức CAR, `abn_vol`, `map_to_session`, tổng hợp năm.
- Phiên review 11/10/2026: lấy mẫu khoảng 50 thẻ (mỗi 1.500 thẻ) và so giá trị dữ kiện với `features_raw`: 0 lệch (chỉ là kiểm tra lấy mẫu).
