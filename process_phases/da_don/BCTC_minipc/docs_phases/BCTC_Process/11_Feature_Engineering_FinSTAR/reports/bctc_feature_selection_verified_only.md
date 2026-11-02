# Chọn feature BCTC (số + text)

Sinh bởi `scripts/finstar/06_bctc_feature_selection.py`. Train: 59,889 quan sát, val: 5,358; test **không đọc**.
Seeds [0, 1, 2]. Target IC: `excess_return_5d` (so với median 48 mã). Label: `label_direction` (±1%).

> **Cấu hình: chỉ VERIFIED.**
> PROVIDER_CONSENSUS (Vietcap + CafeF, `BCTC_Process/09_Provider_Consensus_Dates/RESULTS.md`) chưa được xác minh độc lập:
> backtest trên 60 kỳ verified cho 0 kỳ sớm hơn ngày thật, nhưng 1.061 kỳ còn lại chưa kiểm PDF. Không báo cáo kết
> quả này như thể đã xác minh. Rerun `05c → 06` nếu có thêm kỳ VERIFIED. Số liệu BCTC đi từ OCR + LLM;
> lỗi đơn vị đã được sửa theo `reports/bctc_input_audit.md`, nhưng vẫn còn nhiễu không phát hiện được
> (vd. filing ghi số lũy kế thay vì số quý).

## Trạng thái nguồn ngày công bố (tỷ lệ dòng)
| split     |   VERIFIED_OFFICIAL_PDF |   VERIFIED_PDF_DISCLOSURE |
|:----------|------------------------:|--------------------------:|
| embargo_1 |                   0.273 |                     0.727 |
| embargo_2 |                   0.273 |                     0.727 |
| test      |                   0.273 |                     0.727 |
| train     |                   0.360 |                     0.640 |
| val       |                   0.273 |                     0.727 |

## Phân phối nhãn
Train: {'UP': 0.373, 'DOWN': 0.362, 'FLAT': 0.265} · Val: {'UP': 0.351, 'FLAT': 0.328, 'DOWN': 0.322}

## Cổng lọc
1. Coverage trên dòng train có BCTC ≥ 30% (plan ghi 60%, hạ xuống 30% để giữ YoY/TTM/SUE vốn cần 5–12 kỳ lịch sử).
2. Rank-IC theo ngày (mỗi 5 phiên, ≥15 mã/ngày), Newey-West |t| ≥ 1.5, cùng dấu ≥ 3/4 năm 2021–2024.
2b. IC sau khi trừ trung bình train của từng mã phải cùng dấu và |t| ≥ 1.0 (thứ hạng lợi nhuận vượt trội
   theo mã không lặp lại train→val, nên feature chỉ mã hóa "mã nào" sẽ không tổng quát hóa).
3. Spearman |rho| > 0.8 → giữ feature |t| lớn hơn.
4. Ablation HistGradientBoosting train → val (trung bình 3 seed).

Ứng viên: 54 · qua cổng 1: 44 · qua cổng 2: 0 · qua cổng 2b: 0 · **được chọn: 0** (0 số, 0 text).

## Feature được chọn
| name   | kind   | coverage_train   | ic_mean   | ic_tstat   | folds_sign_consistent   | within_ic_tstat   | ticker_var_share   | val_ic_mean   | val_perm_importance   | reason   |
|--------|--------|------------------|-----------|------------|-------------------------|-------------------|--------------------|---------------|-----------------------|----------|

## Ablation trên val
Naive (luôn đoán lớp phổ biến nhất của train): macro-F1 0.173.

| block                       |   macro_f1 |   mcc |   auc_up |   auc_down |   rank_ic |   rank_ic_t |
|:----------------------------|-----------:|------:|---------:|-----------:|----------:|------------:|
| A. price + macro (baseline) |      0.383 | 0.075 |    0.539 |      0.537 |     0.030 |       0.857 |
| B. A + BCTC thô v1          |      0.353 | 0.029 |    0.481 |      0.514 |    -0.048 |      -1.252 |
| C. A + BCTC số đã chọn      |      0.383 | 0.075 |    0.539 |      0.537 |     0.030 |       0.857 |
| D. C + text đã chọn         |      0.383 | 0.075 |    0.539 |      0.537 |     0.030 |       0.857 |
| E. A + toàn bộ ứng viên     |      0.363 | 0.045 |    0.507 |      0.511 |    -0.013 |       0.388 |

## Toàn bộ ứng viên
| name                  | kind    |   coverage_train |   ic_mean |   ic_tstat |   folds_sign_consistent |   within_ic_tstat |   ticker_var_share |   val_ic_mean |   val_perm_importance | reason                          |
|:----------------------|:--------|-----------------:|----------:|-----------:|------------------------:|------------------:|-------------------:|--------------:|----------------------:|:--------------------------------|
| log_total_assets      | numeric |            0.816 |       nan |        nan |                       0 |               nan |              0.938 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| log_equity            | numeric |            0.816 |       nan |        nan |                       0 |               nan |              0.940 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| roa_q                 | numeric |            0.695 |       nan |        nan |                       0 |               nan |              0.537 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| roe_q                 | numeric |            0.695 |       nan |        nan |                       0 |               nan |              0.686 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| roa_ttm               | numeric |            0.375 |       nan |        nan |                       0 |               nan |              0.775 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| roe_ttm               | numeric |            0.375 |       nan |        nan |                       0 |               nan |              0.757 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| net_margin            | numeric |            0.689 |       nan |        nan |                       0 |               nan |              0.767 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| ebt_margin            | numeric |            0.564 |       nan |        nan |                       0 |               nan |              0.304 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| tax_burden            | numeric |            0.487 |       nan |        nan |                       0 |               nan |              0.109 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| minority_share        | numeric |            0.572 |       nan |        nan |                       0 |               nan |              0.020 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| rev_yoy               | numeric |            0.524 |       nan |        nan |                       0 |               nan |              0.567 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| npat_yoy              | numeric |            0.537 |       nan |        nan |                       0 |               nan |              0.625 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| rev_qoq               | numeric |            0.691 |       nan |        nan |                       0 |               nan |              0.842 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| npat_ttm_yoy          | numeric |            0.163 |       nan |        nan |                       0 |               nan |              0.231 |           nan |                   nan | coverage 16% < 30%              |
| asset_yoy             | numeric |            0.566 |       nan |        nan |                       0 |               nan |              0.565 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| equity_yoy            | numeric |            0.527 |       nan |        nan |                       0 |               nan |              0.670 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| accruals              | numeric |            0.092 |       nan |        nan |                       0 |               nan |              1.473 |           nan |                   nan | coverage 9% < 30%               |
| cfo_to_ta             | numeric |            0.092 |       nan |        nan |                       0 |               nan |              0.533 |           nan |                   nan | coverage 9% < 30%               |
| cfo_to_npat           | numeric |            0.092 |       nan |        nan |                       0 |               nan |              1.539 |           nan |                   nan | coverage 9% < 30%               |
| debt_to_equity        | numeric |            0.816 |       nan |        nan |                       0 |               nan |              0.948 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| leverage              | numeric |            0.816 |       nan |        nan |                       0 |               nan |              0.948 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| d_leverage_yoy        | numeric |            0.527 |       nan |        nan |                       0 |               nan |              0.680 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| sue                   | numeric |            0.247 |       nan |        nan |                       0 |               nan |              0.294 |           nan |                   nan | coverage 25% < 30%              |
| d_roe_yoy             | numeric |            0.163 |       nan |        nan |                       0 |               nan |              0.153 |           nan |                   nan | coverage 16% < 30%              |
| d_roa_yoy             | numeric |            0.163 |       nan |        nan |                       0 |               nan |              0.088 |           nan |                   nan | coverage 16% < 30%              |
| d_asset_turnover_yoy  | numeric |            0.097 |       nan |        nan |                       0 |               nan |              0.483 |           nan |                   nan | coverage 10% < 30%              |
| fscore_partial        | numeric |            0.155 |       nan |        nan |                       0 |               nan |              0.376 |           nan |                   nan | coverage 16% < 30%              |
| is_bank               | numeric |            1.000 |       nan |        nan |                       0 |               nan |              1.000 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| is_q4                 | numeric |            1.000 |       nan |        nan |                       0 |               nan |              0.507 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| has_mda               | text    |            1.000 |       nan |        nan |                       0 |               nan |            nan     |           nan |                   nan | constant                        |
| mda_len_log           | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.635 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| number_density        | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.657 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_boilerplate       | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.056 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_profit_dir        | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.721 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| tone_net              | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.722 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| uncertainty_ratio     | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.854 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| text_num_mismatch     | text    |            0.310 |       nan |        nan |                       0 |               nan |              0.092 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc1               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.721 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc2               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.433 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc3               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.688 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc4               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.786 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc5               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.825 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc6               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.719 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc7               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.879 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_pc8               | text    |            1.000 |       nan |        nan |                       0 |               nan |              0.929 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_sim_yoy           | text    |            0.635 |       nan |        nan |                       0 |               nan |              0.670 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| mda_sim_qoq           | text    |            0.784 |       nan |        nan |                       0 |               nan |              0.836 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| days_since_disclosure | numeric |            1.000 |       nan |        nan |                       0 |               nan |              0.436 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| net_margin_grank      | numeric |            0.689 |       nan |        nan |                       0 |               nan |              0.636 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| ebt_margin_grank      | numeric |            0.564 |       nan |        nan |                       0 |               nan |              0.570 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| roa_ttm_grank         | numeric |            0.375 |       nan |        nan |                       0 |               nan |              0.821 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| roe_ttm_grank         | numeric |            0.375 |       nan |        nan |                       0 |               nan |              0.833 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| leverage_grank        | numeric |            0.816 |       nan |        nan |                       0 |               nan |              0.775 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |
| debt_to_equity_grank  | numeric |            0.816 |       nan |        nan |                       0 |               nan |              0.775 |           nan |                   nan | IC yếu: t=nan, cùng dấu 0/4 năm |

Không chứng nhận toàn bộ mô hình không leakage; xem `reports/bctc_features_join_summary.json` cho số vi phạm PIT.
