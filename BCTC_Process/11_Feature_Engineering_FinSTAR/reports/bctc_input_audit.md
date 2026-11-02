# Audit dữ liệu BCTC đầu vào (Phase 1 – feature engineering)

Nguồn: `BCTC_Crawler/BCTC_Done/bctc_multimodal_dataset.parquet` (1.226 filing × 42 cột) và `bctc_multimodal_versions.parquet` (1.121 version). Env `finstar` (pyarrow 26, pandas 3.0).

## 1. CFO lũy kế hay theo quý
- Median |x_q| / |x_Q1| trong cùng (ticker, năm): CFO 1,00 / 1,44 / 2,58 / 3,56 → **CFO là lũy kế YTD**. NPAT 1,00 / 1,21 / 1,19 / 1,60 và revenue 1,00 / 1,15 / 1,15 / 1,33 → **theo quý**.
- Quyết định: de-cumulate CFO theo (ticker, năm): `cfo_q = ytd_q - ytd_{q-1}` (Q1 giữ nguyên); thiếu kỳ trước → NaN. CFO thiếu 54,6% nên feature dựa CFO sẽ có coverage thấp.

## 2. Trùng kỳ / kỳ năm / hợp nhất
- Trùng (ticker, year, quarter): 0. Trùng filing_id: 0 (dataset), 0 (versions).
- Chỉ có Q1–Q4 (Q1 329, Q2 332, Q3 283, Q4 282), không có kỳ năm riêng.
- Chuẩn mực: 920 TT200 (CORPORATE), 306 TT49 (BANKING).

## 3. Đơn vị / giá trị bất thường
- `liabilities = TA − EQ` đúng ở 98,5% dòng.
- Total assets theo độ lớn (tỷ VND): ≤100: 53 dòng, 100–1e3: 3, 1e3–5e6 (hợp lý): 1.116, >5e6: 48.
- Lỗi hệ thống theo bội 1000ᵏ: GAS 22/26 và PLX 23/26 dòng ~1e11 (lệch ×1e6), HAG 22/26 và KDH 15/20 ~1e1 (lệch ×1e-3), một số dòng VIB/VND/POW/SSI/FPT lệch ×1e±3.
- Lỗi OCR không phải bội 1000 (vd. PVD TA = 0,91; VNM Q2/2020 TA = 4,5) → không cứu được.
- Các cột khác cũng lệch độc lập với TA (vd. PLX Q2/2020 revenue 2,67e10 nhưng TA 3.548).
- Quyết định: làm sạch **từng giá trị** bằng tỷ lệ với TA: chọn k ∈ {−3..3} sao cho `x·1000ᵏ / TA` nằm trong khoảng hợp lý của cột; ưu tiên k gần median tỷ lệ của ticker; không có k hợp lệ → NaN + đếm. TA được chuẩn trước theo median log10 của các dòng TA nằm trong [1e3, 5e6] tỷ của ticker.

## 4. Map filing ↔ version, thời điểm công bố
- Mọi `filing_id` của versions đều có trong dataset; 105 filing (UNVERIFIED) không có version → không bao giờ được join.
- Status trong versions: PROVIDER_CONSENSUS 1.061, VERIFIED_PDF_DISCLOSURE 37, VERIFIED_OFFICIAL_PDF 23.
- `available_at <= period_end`: 0 dòng. Độ trễ công bố median 34 ngày (provider 14–135, verified 21–91).
- Lần chạy PIT gần nhất với `--include-provider` (`phase2_publication_pit_summary.json`): coverage BCTC 94,69%, 0 vi phạm tương lai. Mặc định (verified) chỉ ~16,6%.

## 5. Text
- `has_mda = 0`: 7 filing. MD&A median 400 ký tự.
