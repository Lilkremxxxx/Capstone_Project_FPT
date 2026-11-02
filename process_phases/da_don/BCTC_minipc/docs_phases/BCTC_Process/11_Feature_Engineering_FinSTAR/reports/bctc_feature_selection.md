# Chọn feature BCTC số (Vietcap IQ, tách ngân hàng / phi ngân hàng)

Sinh bởi `scripts/06_bctc_feature_selection.py`. Train: 59,889 quan sát, val: 5,358; test **không đọc**.
Seeds [0, 1, 2]. Target IC: `excess_return_20d` (so với median 48 mã, không vượt ranh giới split). Label ablation: `label_direction` 5 phiên (±1%).

> **Cấu hình: VERIFIED + PROVIDER_CONSENSUS.**
> PROVIDER_CONSENSUS (Vietcap + CafeF, `BCTC_Process/09_Provider_Consensus_Dates/RESULTS.md`) chưa được xác minh độc lập:
> backtest trên 60 kỳ verified cho 0 kỳ sớm hơn ngày thật, nhưng 1.061 kỳ còn lại chưa kiểm PDF. Không báo cáo kết
> quả này như thể đã xác minh. Rerun `05c → 06` nếu có thêm kỳ VERIFIED. Số liệu BCTC lấy từ Vietcap IQ
> (số quý), OCR chỉ để đối chứng: `reports/bctc_ocr_vs_api_reconciliation.md`. Giá trị API là bản mới nhất của
> nhà cung cấp, có thể đã điều chỉnh hồi tố; ngày hiệu lực lấy muộn hơn giữa ngày công bố và publicDate API.

## Trạng thái nguồn ngày công bố (tỷ lệ dòng)
| split     |   PROVIDER_CONSENSUS |   VERIFIED_OFFICIAL_PDF |   VERIFIED_PDF_DISCLOSURE |
|:----------|---------------------:|------------------------:|--------------------------:|
| embargo_1 |                0.936 |                   0.021 |                     0.043 |
| embargo_2 |                0.957 |                   0.000 |                     0.043 |
| test      |                0.948 |                   0.012 |                     0.040 |
| train     |                0.953 |                   0.019 |                     0.028 |
| val       |                0.948 |                   0.013 |                     0.039 |

## Phân phối nhãn
Train: {'UP': 0.373, 'DOWN': 0.362, 'FLAT': 0.265} · Val: {'UP': 0.351, 'FLAT': 0.328, 'DOWN': 0.322}

## Cổng lọc
1. Coverage trên dòng train có BCTC **trong nhóm của feature** (`b_*` ngân hàng, `c_*` phi ngân hàng) ≥ 30%.
2. Rank-IC 20 phiên theo ngày, trong nhóm (mỗi 5 phiên, ≥15 mã/ngày; ngân hàng ≥8), p-value Newey-West,
   Benjamini-Hochberg FDR ≤ 10% trên toàn bộ ứng viên, cùng dấu ≥ 3/4 năm 2021–2024.
   `event_ic5_mean`: IC 5 phiên trong 10 ngày đầu sau công bố (chỉ báo cáo).
2b. IC sau khi trừ trung bình train của từng mã phải cùng dấu và |t| ≥ 1.0 (thứ hạng lợi nhuận vượt trội
   theo mã không lặp lại train→val, nên feature chỉ mã hóa "mã nào" sẽ không tổng quát hóa).
3. Spearman |rho| > 0.8 → giữ feature |t| lớn hơn.
4. Ablation HistGradientBoosting: walk-forward theo năm [2022, 2023, 2024] (train các năm trước → năm đó) và train → val (trung bình 3 seed).

Ứng viên: 23 · qua cổng 1: 23 · qua cổng 2: 0 · qua cổng 2b: 0 · **được chọn: 0** (0 ngân hàng, 0 phi ngân hàng).

## Feature được chọn
| name   | kind   | coverage_train   | ic_mean   | ic_tstat   | ic_pvalue   | folds_sign_consistent   | within_ic_tstat   | ticker_var_share   | event_ic5_mean   | val_ic_mean   | val_perm_importance   | reason   |
|--------|--------|------------------|-----------|------------|-------------|-------------------------|-------------------|--------------------|------------------|---------------|-----------------------|----------|

## Ablation (walk-forward + val)
Naive (luôn đoán lớp phổ biến nhất của train): macro-F1 0.173.

| block                       |   wf_macro_f1 |   wf_rank_ic |   val_macro_f1 |   val_mcc |   val_auc_up |   val_auc_down |   val_rank_ic |   val_rank_ic_t |
|:----------------------------|--------------:|-------------:|---------------:|----------:|-------------:|---------------:|--------------:|----------------:|
| A. price + macro (baseline) |         0.293 |        0.018 |          0.379 |     0.068 |        0.534 |          0.532 |         0.024 |           1.127 |
| B. A + BCTC thô v1          |         0.316 |        0.011 |          0.355 |     0.035 |        0.493 |          0.512 |        -0.047 |          -1.292 |
| C. A + BCTC đã chọn         |         0.293 |        0.018 |          0.379 |     0.068 |        0.534 |          0.532 |         0.024 |           1.127 |
| E. A + toàn bộ ứng viên     |         0.316 |        0.029 |          0.360 |     0.040 |        0.488 |          0.524 |        -0.041 |          -2.158 |

## Toàn bộ ứng viên
| name                     | kind     |   coverage_train |   ic_mean |   ic_tstat |   ic_pvalue |   folds_sign_consistent |   within_ic_tstat |   ticker_var_share |   event_ic5_mean |   val_ic_mean |   val_perm_importance | reason                                            |
|:-------------------------|:---------|-----------------:|----------:|-----------:|------------:|------------------------:|------------------:|-------------------:|-----------------:|--------------:|----------------------:|:--------------------------------------------------|
| b_cost_to_income         | bank     |            0.987 |     0.088 |      2.313 |       0.021 |                       4 |            -0.690 |              0.659 |            0.059 |        -0.209 |                   nan | IC 20d yếu: t=2.31 (FDR trượt), cùng dấu 4/4 năm  |
| c_accruals               | non-bank |            0.987 |    -0.054 |     -2.260 |       0.024 |                       4 |            -2.437 |              0.394 |           -0.022 |        -0.010 |                   nan | IC 20d yếu: t=-2.26 (FDR trượt), cùng dấu 4/4 năm |
| b_npl_ratio              | bank     |            1.000 |    -0.051 |     -1.731 |       0.083 |                       3 |            -1.400 |              0.814 |           -0.052 |         0.027 |                   nan | IC 20d yếu: t=-1.73 (FDR trượt), cùng dấu 3/4 năm |
| b_d_nim_yoy              | bank     |            0.959 |    -0.044 |     -1.504 |       0.133 |                       3 |            -1.707 |              0.222 |            0.080 |        -0.048 |                   nan | IC 20d yếu: t=-1.50 (FDR trượt), cùng dấu 3/4 năm |
| b_credit_growth_yoy      | bank     |            1.000 |     0.050 |      1.235 |       0.217 |                       3 |             1.762 |              0.418 |            0.034 |         0.033 |                   nan | IC 20d yếu: t=1.23 (FDR trượt), cùng dấu 3/4 năm  |
| c_inv_minus_sales_growth | non-bank |            0.887 |    -0.023 |     -1.129 |       0.259 |                       2 |            -0.563 |              0.045 |           -0.043 |        -0.126 |                   nan | IC 20d yếu: t=-1.13 (FDR trượt), cùng dấu 2/4 năm |
| b_ppop_yoy               | bank     |            1.000 |     0.050 |      1.127 |       0.260 |                       3 |             0.693 |              0.168 |           -0.089 |        -0.082 |                   nan | IC 20d yếu: t=1.13 (FDR trượt), cùng dấu 3/4 năm  |
| days_since_disclosure    | all      |            1.000 |     0.012 |      0.931 |       0.352 |                       3 |             1.148 |              0.047 |           -0.013 |        -0.036 |                   nan | IC 20d yếu: t=0.93 (FDR trượt), cùng dấu 3/4 năm  |
| c_net_debt_to_equity     | non-bank |            1.000 |     0.024 |      0.835 |       0.404 |                       2 |            -1.762 |              0.872 |           -0.005 |         0.167 |                   nan | IC 20d yếu: t=0.84 (FDR trượt), cùng dấu 2/4 năm  |
| b_llr_coverage           | bank     |            1.000 |     0.025 |      0.692 |       0.489 |                       2 |             0.734 |              0.734 |            0.018 |        -0.015 |                   nan | IC 20d yếu: t=0.69 (FDR trượt), cùng dấu 2/4 năm  |
| b_d_npl_yoy              | bank     |            1.000 |    -0.023 |     -0.681 |       0.496 |                       3 |            -1.251 |              0.072 |           -0.093 |        -0.047 |                   nan | IC 20d yếu: t=-0.68 (FDR trượt), cùng dấu 3/4 năm |
| c_sue                    | non-bank |            0.989 |     0.017 |      0.557 |       0.577 |                       2 |            -0.089 |              0.099 |            0.081 |        -0.018 |                   nan | IC 20d yếu: t=0.56 (FDR trượt), cùng dấu 2/4 năm  |
| b_credit_cost_ttm        | bank     |            0.987 |    -0.015 |     -0.462 |       0.644 |                       3 |             1.016 |              0.912 |           -0.036 |        -0.007 |                   nan | IC 20d yếu: t=-0.46 (FDR trượt), cùng dấu 3/4 năm |
| c_asset_yoy              | non-bank |            1.000 |    -0.013 |     -0.437 |       0.662 |                       2 |            -0.993 |              0.217 |            0.003 |         0.007 |                   nan | IC 20d yếu: t=-0.44 (FDR trượt), cùng dấu 2/4 năm |
| b_d_roe_yoy              | bank     |            0.959 |    -0.017 |     -0.437 |       0.662 |                       2 |            -0.323 |              0.128 |           -0.071 |         0.168 |                   nan | IC 20d yếu: t=-0.44 (FDR trượt), cùng dấu 2/4 năm |
| b_sue                    | bank     |            0.977 |    -0.014 |     -0.400 |       0.690 |                       2 |             0.448 |              0.083 |           -0.023 |        -0.024 |                   nan | IC 20d yếu: t=-0.40 (FDR trượt), cùng dấu 2/4 năm |
| c_d_gross_margin_yoy     | non-bank |            0.925 |    -0.013 |     -0.378 |       0.705 |                       3 |            -0.533 |              0.108 |           -0.037 |        -0.006 |                   nan | IC 20d yếu: t=-0.38 (FDR trượt), cùng dấu 3/4 năm |
| c_d_roe_yoy              | non-bank |            0.955 |    -0.015 |     -0.362 |       0.717 |                       3 |            -0.639 |              0.044 |           -0.051 |         0.036 |                   nan | IC 20d yếu: t=-0.36 (FDR trượt), cùng dấu 3/4 năm |
| c_rev_yoy                | non-bank |            0.971 |    -0.010 |     -0.357 |       0.721 |                       2 |            -0.666 |              0.057 |            0.024 |         0.021 |                   nan | IC 20d yếu: t=-0.36 (FDR trượt), cùng dấu 2/4 năm |
| b_npat_yoy               | bank     |            0.979 |     0.011 |      0.357 |       0.721 |                       2 |             0.593 |              0.087 |           -0.033 |        -0.090 |                   nan | IC 20d yếu: t=0.36 (FDR trượt), cùng dấu 2/4 năm  |
| c_fscore                 | non-bank |            0.955 |    -0.007 |     -0.235 |       0.814 |                       2 |            -0.892 |              0.277 |           -0.037 |        -0.076 |                   nan | IC 20d yếu: t=-0.23 (FDR trượt), cùng dấu 2/4 năm |
| c_npat_yoy               | non-bank |            0.937 |     0.005 |      0.131 |       0.896 |                       2 |            -0.414 |              0.091 |            0.071 |        -0.056 |                   nan | IC 20d yếu: t=0.13 (FDR trượt), cùng dấu 2/4 năm  |
| b_casa                   | bank     |            1.000 |     0.002 |      0.069 |       0.945 |                       2 |             0.179 |              0.930 |           -0.050 |         0.096 |                   nan | IC 20d yếu: t=0.07 (FDR trượt), cùng dấu 2/4 năm  |

Không chứng nhận toàn bộ mô hình không leakage; xem `reports/bctc_features_join_summary.json` cho số vi phạm PIT.
