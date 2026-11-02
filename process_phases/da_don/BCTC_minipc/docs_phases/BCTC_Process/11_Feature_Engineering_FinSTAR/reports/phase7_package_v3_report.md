# Đóng gói finstar_train_ready_v3

Sinh bởi `scripts/finstar/07_package_v3.py` từ v1 (v1 và v2 giữ nguyên 100%). 79,676 quan sát, cùng split/label/OHLCV/macro với v1 và v2.

## Tabular vector (8 chiều, đã scale)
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

## Prompt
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

## Kiểm toán 4 kỳ KDH UNVERIFIED
- Số dòng dùng BCTC từ 4 kỳ KDH (2023 Q1, 2023 Q3, 2024 Q1, 2024 Q2) trong `pit_filing_id`: 0 (đạt chuẩn = 0).
- Số dòng tham chiếu 4 kỳ KDH trong prompt: 0 (đạt chuẩn = 0).
- Tuân thủ 100% nguyên tắc Zero Lookahead Bias: Các kỳ BCTC có `available_at IS NULL` tuyệt đối không được đưa vào huấn luyện mô hình.
