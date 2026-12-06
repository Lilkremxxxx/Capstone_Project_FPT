# Data access

The code, the trained weights, the sealed live forecasts and the result files are in this repository. **The research data is not.** It includes vendor price data, crawled news, company reports and the training table built from them. The thesis states: "The assembled dataset and the code are available to the examination committee on request; redistribution of the vendor data is subject to the vendors' terms of use."

## How to request access

Requests from the examination committee go to the thesis authors (group AIP491_G19) through the supervisor named in the thesis. **Contact address: _to be filled in by the authors_.** This repository does not grant any data permission and does not provide download links.

## What is restricted and what is public

| Item | In this repository | Notes |
|---|---|---|
| Source code (pipelines, models, live chain, tools, tests) | yes | Apache-2.0 (see [LICENSE](LICENSE)) |
| Trained weights (`model/weights/`) | yes | LoRA adapters on Qwen2.5-1.5B (Apache-2.0); LightGBM boosters |
| Sealed live forecasts, ledger, score snapshots (`model/live_benchmark/`) | yes | Model outputs and outcomes for 47 tickers |
| Result files for Chapter 5 (`results/`) | yes | Aggregate metrics only |
| Demo fixture `model/demo/` | yes | Derived, scaled features and fact sheets for 48 stocks and 7 sessions (22/10–30/10/2026). Not raw vendor prices |
| Table manifests (`*.manifest.json`) | yes | Hashes, row counts, label constants; no rows |
| Training table `ready_to_train_v4_4.parquet` and token features | **no** | Restricted research data |
| Raw prices (Vietcap, SSI, DNSE intraday), macro, news text, financial-statement PDFs, annual reports | **no** | Third-party content; vendor terms apply |
| PostgreSQL database and backups | **no** | Lives on the team's data server |

## Training table (final version)

| Property | Value |
|---|---|
| File | `ready_to_train_v4_4.parquet` |
| Manifest | [`data_pipeline/package_v4/ready_to_train_v4_4.manifest.json`](data_pipeline/package_v4/ready_to_train_v4_4.manifest.json) |
| sha256 | `d1d3f1b74ca66dd8dea50e0b939a5b2372b6b3928a8a163b409aafa727341167`. The same hash is recorded as `table_sha256` in `model/weights/MHQc_live/manifest.json` and as `parquet_sha256` in `model/weights/q15b_ck1872/config.json` |
| Size | 79,676 stock-days × 127 columns; 1,671 sessions, 02/01/2020–16/09/2026; 48 stocks |
| Splits (`split` column) | train 59,889; embargo_1 235; val 5,358; embargo_2 235; test 13,959. `embargo_*` rows are never used |
| Key columns | `sample_id`, `ticker`, `date`, `split`, `label_direction`, `excess_return_5d` (`model/finstar_train/data.py`) |
| Label | `label_direction` −1 = FLAT, 0 = lag (`DOWN`), 1 = beat (`UP`); mapped to class indices 0/1/2 in this order (`data.LABEL_MAP`, `data.CLASSES = ("FLAT", "DOWN", "UP")`). Band constant k = 0.270749; σ over 60 sessions; horizon 5 sessions |
| Forbidden as model input | columns matching `label_*`, `excess_*`, `raw_*`, `gt_*`, `audit_*`, `esg.*`, `bctc.*`, plus `forward_return_5d`, `sigma_idio60`, `explanation_vi`, `kich_ban`, `nguoc_kich_ban`, `head1_mask`, `head2_mask`, `label_end_date` (enforced in `model/tests/test_leakage_guard.py`) |
| Earlier versions | `ready_to_train_v4_1` (manifest in the repository; earlier label text) and table versions 1–2 with the fixed-band label (multi-task Transformer runs of Table 5.2). `t1_v4_run1*` were trained on `table_v4` (sha256 `c809100c…`, listed under `built_from` in the v4_4 manifest) |

`FINSTAR_PARQUET` points to the table. `finstar_train.data.verify_parquet()` and the training scripts refuse a file whose sha256 differs from the manifest.

## Live and demo inputs

| Item | Schema | Notes |
|---|---|---|
| Live features (`live_feats_<date>.parquet`) | `ticker`, `date` + the 65 MHQc_live columns listed in `model/weights/MHQc_live/manifest.json` (`features`) | Built on the data server by `model/live/build_live_features.py` from PostgreSQL, using the frozen scalers in `token_spec.json` |
| Fact sheets (`fact_sheets_<YYYYMMDD>.parquet`) | `ticker`, `date`, `fact_sheet_vi`, `selected_facts_json`, … | Built by `data_pipeline/ground_truth/h2_facts/build_day.sh` |
| Sealed predictions (`model/live_benchmark/predictions/<date>/<system>.json`) | `session`, `system` metadata + `predictions` [`ticker`, `label`, `p_flat`, `p_down`, `p_up`, `score`, `explanation`] | Hashes in `ledger.jsonl`; check with `python tools/verify_ledger.py` |

## Rebuilding the dataset

A full rebuild is **not** possible from this repository alone. It needs all of the following:

1. The data-server database (`fin_cap`) with prices, macro, news, financial statements and annual reports, filled by the pipelines in `data_pipeline/` with vendor credentials.
2. The team's earlier data package `FinSTAR_data_v3_2026-10-21` (`table_v3` in the manifest), which `data_pipeline/package_v4/code_v4/build_labels_v4.py` and `package_v4.py` start from.
3. The ground-truth work folders used by `data_pipeline/ground_truth/h2_facts/scripts/17_*`–`21_*`. These scripts still expect the original workspace layout, with sibling `Training_model/` and `New_method_training/` folders.

The live pipeline was run with LLM services: Gemini for news extraction and reference explanations, and Gemini/Claude agents for the benchmark. These need the operators' own accounts. Re-running them gives different text, so the frozen table cannot be re-created byte for byte.
