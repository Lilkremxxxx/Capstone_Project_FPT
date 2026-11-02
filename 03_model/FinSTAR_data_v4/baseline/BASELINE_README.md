> **Trong gói này:** chạy từ thư mục gốc của gói
> `python metrics.py preds_cua_ban_val.parquet --baseline baseline/BASELINE_lgbm_ens_val.parquet`
> (`metrics.py` đọc `data/finstar_train_table_v2.parquet` cạnh nó). Đường dẫn `Training_model/...` bên dưới là trong repo nhóm;
> `code/` chỉ để tham khảo, chạy được khi đặt vào cấu trúc repo (`Training_model/`). Kết quả 3 fold: `ideaB_crossfold.csv`.

# Head-1 baseline: LightGBM `cls`, 5-seed ensemble (val)

File: `BASELINE_lgbm_ens_val.parquet` — 5,358 val rows, columns `sample_id, p_flat, p_down, p_up, pred_excess`
(probability order as in `metrics.py`: FLAT, DOWN, UP; label codes -1 FLAT, 0 DOWN, 1 UP).
Metrics: `BASELINE_metrics_val.json` (output of `metrics.evaluate`, all groups).

## Val metrics (95% CI, block bootstrap of 5 trading dates, 1,000 draws)

| | value | CI |
|---|---|---|
| MCC | 0.1066 | [0.0688; 0.1380] |
| Macro-F1 | 0.3769 | [0.3417; 0.4071] |
| Accuracy | 0.3985 | [0.3715; 0.4209] (majority class 0.3505) |
| IC (daily rank IC of `pred_excess`) | −0.0064 | [−0.0568; 0.0469] |

Single seeds 0–4: MCC 0.0999 / 0.0961 / 0.1068 / 0.1057 / 0.0988 (mean 0.1015). IC is ≈ 0: if you compare on IC,
`p_up − p_down` is not used — `metrics.py` uses `pred_excess` when present.

## Exact protocol

- Data: `data/finstar_train_table_v2.parquet` + `data/token_features_v2/token_features.parquet` (rows with
  `split != "test"` only; test is never loaded).
- 106 features: `tabular_safe_vector` (6 slots) + token groups tech 22, trade 6, esg 18, media 18, bctc 8, macro 23,
  cal 3; masked values set to NaN; `ticker_id`, `sector_id` as LightGBM categoricals. No OHLCV window, no news text.
- Split: fit = train dates 2020-01-02..2024-06-28 (53,723 rows); 5-session purge; inner = last 10% of train dates
  (125 dates, 2024-07-08..2024-12-31, 5,926 rows). No refit on full train. Val is scored once.
- Classifier: `objective=multiclass`, balanced class weights (from fit frequencies, also on inner), num_leaves 31,
  learning_rate 0.03, min_data_in_leaf 200, feature_fraction 0.8, bagging_fraction 0.8, bagging_freq 1, lambda_l2 1,
  num_threads 6, max 3,000 rounds, early stopping 100 rounds on inner multi_logloss. Best iterations 154/111/117/131/125.
- `pred_excess`: separate L2 regressor on `excess_return_5d` clipped ±20, same params, early stopping on inner l2
  (27/20/19/10/7 trees).
- Seeds 0–4 (LightGBM `seed`); ensemble = plain mean of `p_*` and of `pred_excess`. No tuning of any parameter.

## Reproduce

Scripts copied to `code/` (originals in the laptop scratchpad); run from `code/head1_exp2/`:

```
python lgbm2.py --fold Fval --head cls --seeds 0 1 2 3 4   # -> Fval/preds_cls_lgbm_s*_{inner,eval}.parquet
python analyze2.py baseline                                 # -> BASELINE_lgbm_ens_val.parquet + metrics json
```

LightGBM 4.7.0, python env `capstone`. Seed-0 reruns gave identical numbers with num_threads 8 and 6.

## Comparing your model

```
python Training_model/metrics.py preds_yours_val.parquet --baseline Training_model/results/head1_v2/BASELINE_lgbm_ens_val.parquet
```

Use the same rule for your own epoch/threshold choices (inner = last 10% train dates, 5-session purge, never val).
The CI on the difference is paired (same bootstrap blocks). On this val (114 dates) a ΔMCC below ~0.02 is usually
inside the noise. Over 3 folds (2023, 2024, val) the LightGBM ensemble scored MCC 0.092 / 0.047 / 0.107 (IC 0.106 / 0.029 / −0.006) — see
`ideaB_crossfold.csv`.
