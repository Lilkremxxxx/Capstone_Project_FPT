# Báo cáo đóng gói dữ liệu v2 đến v5

_Gộp ngày 02/11/2026 từ 4 file cùng loại; nội dung giữ nguyên._

## Gói v2

_File cũ: `phase7_package_v2_report.md`_

## Đóng gói finstar_train_ready_v2

Sinh bởi `scripts/finstar/07_package_v2.py` từ v1 (v1 giữ nguyên). 79,676 quan sát, cùng split/label/OHLCV/macro với v1.

### Tabular vector (8 chiều, đã scale)
Thứ tự: `close`, `daily_return`, `volume`, `news_max_deal_value`, `news_max_shares_volume`, `news_yoy_growth_pct`, `news_dividend_pct`, `news_7d_count`.
- Bỏ 9 slot BCTC thô (val macro-F1 0,383 → 0,353 khi thêm) và 4 slot ESG luôn trống.
- Feature BCTC thêm vào lấy từ `bctc_feature_registry.csv` (selected): không có.
- Scaler fit trên train, lưu `BCTC_Done/finstar/finstar_v2_tabular_scaler.json`; giá trị thiếu = 0 sau scale, mask giữ nguyên.
- `macro_tabular` vẫn là giá trị thô như v1 (chưa scale).

Kiểm tra trên train (giá trị có mặt):
|                        |   mean |   std |   coverage_all |   clipped_abs_z_gt_5 |
|:-----------------------|-------:|------:|---------------:|---------------------:|
| close                  | -0.000 | 1.000 |          1.000 |                0.000 |
| daily_return           |  0.041 | 1.099 |          0.999 |                3.000 |
| volume                 |  0.000 | 1.000 |          1.000 |                5.000 |
| news_max_deal_value    | -0.000 | 1.000 |          1.000 |              128.000 |
| news_max_shares_volume | -0.000 | 1.000 |          1.000 |                0.000 |
| news_yoy_growth_pct    |  0.199 | 0.712 |          1.000 |              707.000 |
| news_dividend_pct      |  0.122 | 0.572 |          1.000 |              357.000 |
| news_7d_count          |  0.315 | 1.032 |          1.000 |              899.000 |

### Prompt
- Dòng BCTC: fact sheet số liệu Vietcap IQ (`05d_bctc_api_facts.parquet`) + MD&A đã làm sạch (NFC, bỏ markdown/HTML/URL),
  tối đa 512 token Qwen2.5, chung một tag `[SRC: BCTC_Q{q}_{y}]`.
- Filing trong prompt = filing PIT của `05_bctc_features_obs` (VERIFIED + PROVIDER_CONSENSUS); trùng filing của v1 ở 74,619 / 75,435 dòng có BCTC.
- Số token toàn prompt (Qwen/Qwen2.5-1.5B):
| split     |     count |    mean |     std |     min |     50% |     95% |     99% |     max |
|:----------|----------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|
| embargo_1 |   235.000 | 388.000 | 187.000 | 165.000 | 344.000 | 741.000 | 754.000 | 757.000 |
| embargo_2 |   235.000 | 436.000 | 207.000 | 170.000 | 360.000 | 746.000 | 764.000 | 764.000 |
| test      | 13959.000 | 429.000 | 193.000 | 155.000 | 357.000 | 750.000 | 759.000 | 780.000 |
| train     | 59889.000 | 379.000 | 195.000 |  54.000 | 326.000 | 747.000 | 758.000 | 773.000 |
| val       |  5358.000 | 410.000 | 193.000 | 165.000 | 345.000 | 749.000 | 759.000 | 777.000 |
- Prompt có dòng BCTC: 75,435 / 79,676 (v1: 75,387).
- p99 train = 758 ≤ 1024. Prompt còn `\x00`/HTML/URL: 0. Tag SRC sai định dạng: 0.

Ngày công bố PROVIDER_CONSENSUS chưa được xác minh độc lập (xem `bctc_feature_selection.md`).

## Gói v3

_File cũ: `phase7_package_v3_report.md`_

## Đóng gói finstar_train_ready_v3

Sinh bởi `scripts/finstar/07_package_v3.py` từ v1 (v1 và v2 giữ nguyên 100%). 79,676 quan sát, cùng split/label/OHLCV/macro với v1 và v2.

### Tabular vector (8 chiều, đã scale)
Thứ tự: `close`, `daily_return`, `volume`, `news_max_deal_value`, `news_max_shares_volume`, `news_yoy_growth_pct`, `news_dividend_pct`, `news_7d_count`.
- Bỏ 9 slot BCTC thô (val macro-F1 0,383 → 0,353 khi thêm) và 4 slot ESG luôn trống.
- Feature BCTC thêm vào lấy từ `bctc_feature_registry.csv` (selected): không có (0/22 feature qua cổng FDR q=0.10).
- Scaler fit trên train, lưu `BCTC_Done/finstar/finstar_v3_tabular_scaler.json`; giá trị thiếu = 0 sau scale, mask giữ nguyên.
- `macro_tabular` vẫn là giá trị thô như v1 (chưa scale).

Kiểm tra trên train (giá trị có mặt):
|                        |   mean |   std |   coverage_all |   clipped_abs_z_gt_5 |
|:-----------------------|-------:|------:|---------------:|---------------------:|
| close                  | -0.000 | 1.000 |          1.000 |                0.000 |
| daily_return           |  0.041 | 1.099 |          0.999 |                3.000 |
| volume                 |  0.000 | 1.000 |          1.000 |                5.000 |
| news_max_deal_value    | -0.000 | 1.000 |          1.000 |              128.000 |
| news_max_shares_volume | -0.000 | 1.000 |          1.000 |                0.000 |
| news_yoy_growth_pct    |  0.199 | 0.712 |          1.000 |              707.000 |
| news_dividend_pct      |  0.122 | 0.572 |          1.000 |              357.000 |
| news_7d_count          |  0.315 | 1.032 |          1.000 |              899.000 |

### Prompt
- Dòng BCTC: fact sheet số liệu Vietcap IQ (`05d_bctc_api_facts.parquet`) + MD&A đã làm sạch (NFC, bỏ markdown/HTML/URL),
  tối đa 512 token Qwen2.5, chung một tag `[SRC: BCTC_Q{q}_{y}]`.
- Filing trong prompt = filing PIT của `05_bctc_features_obs` (VERIFIED + PROVIDER_CONSENSUS); trùng filing của v1 ở 74,619 / 75,435 dòng có BCTC.
- Số token toàn prompt (Qwen/Qwen2.5-1.5B):
| split     |     count |    mean |     std |     min |     50% |     95% |     99% |     max |
|:----------|----------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|
| embargo_1 |   235.000 | 388.000 | 187.000 | 165.000 | 344.000 | 741.000 | 754.000 | 757.000 |
| embargo_2 |   235.000 | 436.000 | 207.000 | 170.000 | 360.000 | 746.000 | 764.000 | 764.000 |
| test      | 13959.000 | 429.000 | 193.000 | 155.000 | 357.000 | 750.000 | 759.000 | 780.000 |
| train     | 59889.000 | 379.000 | 195.000 |  54.000 | 326.000 | 747.000 | 758.000 | 773.000 |
| val       |  5358.000 | 410.000 | 193.000 | 165.000 | 345.000 | 749.000 | 759.000 | 777.000 |
- Prompt có dòng BCTC: 75,435 / 79,676 (v1: 75,387).
- p99 train = 758 ≤ 1024. Prompt còn `\x00`/HTML/URL: 0. Tag SRC sai định dạng: 0.

### Kiểm toán 4 kỳ KDH UNVERIFIED
- Số dòng dùng BCTC từ 4 kỳ KDH (2023 Q1, 2023 Q3, 2024 Q1, 2024 Q2) trong `pit_filing_id`: 0 (đạt chuẩn = 0).
- Số dòng tham chiếu 4 kỳ KDH trong prompt: 0 (đạt chuẩn = 0).
- Tuân thủ 100% nguyên tắc Zero Lookahead Bias: Các kỳ BCTC có `available_at IS NULL` tuyệt đối không được đưa vào huấn luyện mô hình.

## Gói v4

_File cũ: `phase7_package_v4_report.md`_

## Đóng gói finstar_train_ready_v4

Sinh bởi `scripts/finstar/07_package_v4.py` từ v1 + `03_groundtruth_explanations.parquet` (v1–v3 giữ nguyên 100%). 79,676 quan sát, cùng split/label/OHLCV/macro với v1–v3.

### 1. Mục tiêu và cải tiến của v4
1. **Triệt tiêu 100% rò rỉ tương lai trong Ground Truth:**
   - Loại bỏ dòng 61 `excess_return_5d` / `forward_return_5d`.
   - Bổ sung bằng chứng động lượng phiên giao dịch (khối lượng, biên độ giá trong phiên, giá mở cửa) từ tín hiệu OHLCV lịch sử.
2. **Khớp số liệu BCTC giữa Prompt Prefix và Giải trình:**
   - Lấy đồng bộ từ Fact Sheet Vietcap API (`05d_bctc_api_facts.parquet`).
   - Loại bỏ hoàn toàn số 0 ảo (`Doanh thu đạt 0.0 tỷ`, `LNST đạt 0.0 tỷ`, `ROE: 0.00%`).
   - Mã bảo hiểm BVH tự động loại bỏ mệnh đề doanh thu.
   - Thể hiện chính xác số âm (lỗ kinh doanh).
3. **Ngân sách Token kiểm soát nghiêm ngặt:**
   - Ngưỡng MD&A prompt: 120 tokens Qwen2.5.
   - p99 kết hợp `(prompt + giải thích)` trên tập train: 985.0 tokens (chuẩn $\le 1024$).
   - p99 riêng prompt trên tập train: 369.0 tokens.

### 2. Kiểm toán Truncation & Zero Lookahead Bias
- Vi phạm Point-in-Time (`available_at > prediction_at`): 0.
- Vi phạm kiểm toán cắt cụt (Truncation Leakage Audit) tại 2022/2023/2024: 0.
- 4 kỳ KDH UNVERIFIED: 0 dòng trong v4 dùng làm PIT input hoặc xuất hiện trong prompt tag.

### 3. Mã băm SHA-256
- `v1`: `18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66` (bảo toàn nguyên vẹn)
- `v2`: `dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2` (bảo toàn nguyên vẹn)
- `v3`: `b1e9b7974b341f831cf95f4b6abe7a7174b82b9d1da24f628ff918776cc1a9cf` (bảo toàn nguyên vẹn)
- `v4`: `d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d`

## Gói v5

_File cũ: `phase7_package_v5_report.md`_

## Đóng gói finstar_train_ready_v5

Sinh bởi `scripts/finstar/07_package_v5.py` từ v4 (sha256 `d4a062892d07…` được ghim; v1–v4 giữ nguyên 100%). 79,676 dòng × 25 cột, 2020-01-02 → 2026-09-16.

### 1. Thay đổi so với v4
| # | Lỗi (audit 2026-10-16) | Cách sửa | Số lượng |
|---|---|---|---|
| 1 | MD&A mâu thuẫn Vietcap: ghi sai đơn vị (Mã 10 / Mã 60 lệch ≥100×: 50 kỳ) hoặc ghi 0 ở dòng Mã 01/10/11/20/60/61/270/400/CFO khi Vietcap ≥ 1 tỷ (số 0 giả do OCR thiếu: 22 kỳ) | Bỏ MD&A khỏi **prompt và giải thích**, giữ fact sheet | 69 kỳ BCTC → 4,553 dòng đổi |
| 2 | BVH: "Doanh thu thuần 0 tỷ" | Doanh thu đúng bằng 0 coi như thiếu | 1,499 dòng chỉ đổi do lỗi này; tổng prompt đổi 6,052 |
| 3 | `bctc_*` theo ngày PDF, lệch tag prompt | Gán lại theo kỳ trong prompt, `bctc_available_at` = `available_at_eff`; dòng không có BCTC trong prompt → NULL | 829 dòng đổi `bctc_filing_id` |
| 4 | Cột bẩn/chết | Bỏ `revenue`, `net_profit`, `total_esg_score`, `esg_available_at`, `esg_publication_status` | 5 cột |
| 5 | `macro_tabular` chưa scale | Robust z (hoặc z nếu >5% train bị clip), fit train, clip ±5 | 12 chiều, spec ở khóa `macro` của `finstar_v5_tabular_scaler.json` |
| 6 | Không ghi tuổi BCTC | Cột `bctc_age_days` (prompt không đổi) | 1,143 dòng > 200 ngày |

Cách phát hiện MD&A mâu thuẫn: regex cũ `VND (0.0x tỷ VND)` vừa gắn cờ nhầm các số nhỏ khác 0 (lợi ích cổ đông thiểu số…) vừa bỏ sót số 0 giả. v5 đối chiếu từng dòng có mã (Mã NN, CFO) trong MD&A với Vietcap của đúng kỳ và đánh dấu kỳ vi phạm (mã: CII, DCM, DGC, DPM, DXG, FPT, HAG, HPG, ITA, NVL, PDR, VHM, VIC, VND). Kiểm tra sau khi sửa: còn 0 dòng `0 VND (0.00 tỷ VND)` trong prompt/giải thích; còn 0 dòng prompt chứa số nhỏ **khác 0** (mẫu `0.0x tỷ VND`) ở các kỳ mà mọi dòng có mã đều khớp Vietcap.

### 2. Kiểm tra (đều assert trong script)
- Dựng lại prompt v4 bằng hàm gốc → trùng từng byte trước khi áp bản sửa.
- Chỉ đổi đúng các dòng dự kiến: prompt = dòng MD&A lỗi ∪ dòng doanh thu 0; giải thích = dòng MD&A lỗi.
- Giữ nguyên so với v4: `sample_id`, `ticker`, `date`, `split`, nhãn, `excess/forward_return_5d`, `close`, `prediction_at`, `tabular_*`, `ohlcv_window`.
- `bctc_available_at ≤ prediction_at`: 0 vi phạm. Tag prompt = `bctc_filing_id` trên mọi dòng có tag.
- Số trong bullet BCTC của giải thích không có trong prompt: v4 0, v5 0.
- Giải thích và prompt trích cùng một kỳ BCTC (`[SRC: BCTC_…]`); dòng không có BCTC trong prompt thì giải thích không có tag hay bullet BCTC.
- Scaler macro nạp lại từ JSON tái tạo đúng `macro_tabular` (sai số < 1e-9).
- Token (prompt + giải thích) train p99 = 983 (đạt chuẩn ≤ 1024), nhưng lớn nhất 1029 và có 4 dòng > 1024 (v4 cũng vậy; v5 chỉ rút ngắn) → trainer phải cắt (`truncation`). Prompt riêng p99 train 369.
- Phạm vi 2020–2026 (lịch sử Vietcap 2018–2019 chỉ làm lag ở bước trước, không có dòng nào trong v5).

### 3. Số giá trị macro bị clip (|z| > 5)
| Chiều | Kiểu | train | val | test |
|---|---|---:|---:|---:|
| `brent_oil` | robust | 0 | 0 | 0 |
| `brent_ret5` | robust | 576 | 0 | 0 |
| `brent_ret20` | robust | 288 | 0 | 47 |
| `dxy` | robust | 0 | 0 | 0 |
| `dxy_ret5` | robust | 0 | 0 | 0 |
| `us10y` | robust | 0 | 0 | 0 |
| `us10y_diff5` | robust | 0 | 0 | 0 |
| `usdvnd` | robust | 0 | 0 | 0 |
| `vcb_ret5` | z | 384 | 0 | 0 |
| `mkt_ret5` | robust | 144 | 47 | 0 |
| `mkt_vol20` | robust | 0 | 0 | 0 |
| `macro_stress_index` | robust | 864 | 0 | 94 |

### 4. SHA-256
`v5`: `f529abd20b867179cf18302ed198dc01740391322f0899cb3d64fc900d2ad416`
