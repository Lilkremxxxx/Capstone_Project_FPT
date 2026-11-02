# Đối chứng số BCTC: OCR (đã làm sạch bởi 05a) vs Vietcap IQ

Sinh bởi `scripts/05d_bctc_api_features.py`. Khớp = lệch tương đối ≤ 2%. CFO so theo lũy kế năm.
Feature số cho model lấy từ **API**; OCR chỉ để đối chứng. Filing OCR không có dòng API: 0.

| field               |        n |   match_rate |   median_rel_diff |
|:--------------------|---------:|-------------:|------------------:|
| cfo_ty_vnd          |  548.000 |        0.619 |             0.000 |
| equity_ty_vnd       | 1121.000 |        0.827 |             0.000 |
| npat_parent_ty_vnd  |  934.000 |        0.396 |             0.326 |
| npat_ty_vnd         | 1065.000 |        0.559 |             0.002 |
| revenue_ty_vnd      |  757.000 |        0.638 |             0.000 |
| total_assets_ty_vnd | 1185.000 |        0.901 |             0.000 |

Chi tiết từng filing (lệch lớn nhất trước): `reports/bctc_ocr_vs_api_reconciliation.csv`.

## Point-in-time
Filing có `available_at_eff` muộn hơn ngày công bố vì ngày API muộn hơn (thường Q2 soát xét, Q4 kiểm toán):
69 / 1121.

## Coverage feature (filing có ngày công bố)
|                          |   coverage_pct |
|:-------------------------|---------------:|
| c_sue                    |           75.1 |
| c_npat_yoy               |           70.6 |
| c_rev_yoy                |           73.1 |
| c_d_gross_margin_yoy     |           71   |
| c_d_roe_yoy              |           73.4 |
| c_accruals               |           75.1 |
| c_asset_yoy              |           75.7 |
| c_net_debt_to_equity     |           75.7 |
| c_inv_minus_sales_growth |           67.4 |
| c_fscore                 |           73.4 |
| b_sue                    |           23.8 |
| b_npat_yoy               |           23.8 |
| b_ppop_yoy               |           24.3 |
| b_credit_growth_yoy      |           24.3 |
| b_d_nim_yoy              |           23.2 |
| b_npl_ratio              |           24.3 |
| b_d_npl_yoy              |           24.3 |
| b_credit_cost_ttm        |           24   |
| b_llr_coverage           |           24.3 |
| b_casa                   |           24.3 |
| b_cost_to_income         |           24   |
| b_d_roe_yoy              |           23.2 |
