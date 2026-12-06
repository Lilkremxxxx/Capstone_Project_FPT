# FinSTAR

FinSTAR is a forecasting and explanation system for Vietnamese equities. For each of 48 stocks listed on HOSE (`Stock_universe.json`) and each trading day, it predicts whether the stock will beat or lag the market over the next 5 sessions, and writes a short Vietnamese explanation grounded in facts about that stock. Every input is point-in-time: only data published before 14:45 on the forecast day is used.

> FinSTAR is a research project. Its forecasts are not investment advice.

## How it works

1. **Collect.** Daily prices, macro series, news, quarterly financial statements (BCTC) and annual reports (BCTN, ESG) are loaded into PostgreSQL. Each record carries the time it became public.
2. **Label.** Each (stock, day) is labelled by its 5-session return relative to the median of the 48 stocks: UP, DOWN, or FLAT inside a band set per stock from its idiosyncratic volatility.
3. **Build facts.** Seven rule-based modules (price, market, news, financial statements, sector, ESG, past events) turn the data into Vietnamese fact sentences. A selector keeps at most 6 of them as the fact sheet. Reference explanations are written from the fact sheet and kept only if they pass checks C1–C7.
4. **Package** one training table with numeric features, the price window, the fact sheet and the labels.
5. **Train.** Two approaches are implemented:
   - **Multi-task Transformer:** Qwen2.5-1.5B with LoRA. Numbers enter as 11 soft tokens (6 price patches, 4 feature groups, ticker and sector). A forecast head reads the hidden state at a decision token placed after the fact sheet, and the same model then writes the explanation.
   - **LightGBM + explainer:** LightGBM over 5 horizons with quarterly walk-forward retraining and probability calibration, plus a text-only Qwen2.5-1.5B LoRA that explains the LightGBM forecast. This pair runs live.
6. **Run live.** Forecasts are made every evening, sealed with a SHA-256 hash before the market opens, and scored once the 5-session outcome is known.

### Evaluation

- Splits are by time (train, validation, test, with embargo gaps). Epochs, thresholds and checkpoints are chosen on an inner split: the last 10% of training days, after a 5-session purge. The test split is scored once, after the models are frozen.
- Forecasts are scored with AUC (UP vs DOWN), MCC and log-loss, with 95% confidence intervals from a 5-session block bootstrap.
- Explanations are checked with C1–C7: structure (C1), header matches the label (C2), every number comes from the fact sheet (C3), no other tickers (C4), no forbidden wording (C5), 100–280 words (C6), and an explicit note when the facts oppose the forecast (C7).

## Repository layout

| Folder | Contents |
| --- | --- |
| `data_pipeline/finstar/` | Daily OHLCV (Vietcap, SSI) and macro data (SBV, FRED, MOIT, VCB, Yahoo): fetch, clean, features, PostgreSQL load |
| `data_pipeline/Script_auto_crawl/` | Scheduled crawlers for news, financial statements and annual reports, with systemd units |
| `data_pipeline/intraday/` | One-minute price snapshot at 14:45, the point-in-time cut-off |
| `data_pipeline/news/` | Daily news pipeline (stage A: collect and extract, stage B: clean and load) and the news processing steps (filtering, clustering, embeddings, media attention) |
| `data_pipeline/bctc/` | Financial statement parsing and point-in-time features (`scripts/finstar/05a`–`06`, live filings `11`) |
| `data_pipeline/bctn_esg/` | ESG evidence extracted from annual reports, joined as of the publication date |
| `data_pipeline/ground_truth/` | Fact modules (`v7_feat_*.py`, `v7_memory.py`), fact sentences (`06_layer1.py`), selector (`08_selector.py`), reference explanations (`10_l2_requests.py`, `13_l2_run_fast.py`, `15_finalize.py`), live fact sheets (`build_day.sh`), C1–C7 checker (`ground_truth_verify/.../12_l2_audit.py`) |
| `data_pipeline/package_v4/` | Relative labels (`build_labels_v4.py`), training table (`package_v4.py`), numeric tokens (`finstar_tokens.py`), baseline gate (`gate_v4.py`) |
| `model/finstar_train/` | Shared code: paths and splits, inner split, forbidden columns, metrics, prompt and decision token |
| `model/t1/` | Multi-task Transformer: model (`model_t1.py`), training (`train_t1.py`), prediction (`predict_t1.py`), explanation scoring (`eval_head2.py`), one-time test scoring (`score_t1_test_once.py`) |
| `model/experiments/laptop_head1_xs/` | Walk-forward LightGBM (`run_rolling.py`) and the frozen live model (`train_final.py`) |
| `model/h2/` | Text-only explainer: training and generation (`train_h2.py`) |
| `model/head1/`, `model/data_v4/`, `model/exp_text_v2/`, `model/FinSTAR_data_v4/` | Time-series baselines (LSTM, GRU, TCN, PatchTST, iTransformer) against LightGBM on the same inputs |
| `model/experiments/ablation/` | Leave-one-group-out ablation and a random vs time split leakage check |
| `model/live/` | Live features, calibration, forecasts and explanations |
| `model/live_benchmark/` | Live benchmark: sealing (`seal.py`), scoring (`score.py`), reports, schedules and the tables behind the results page (`publish_db.py`) |
| `model/tests/` | Tests for data rules, leakage guard, metrics, prompt and model shapes |
| `model/weights/` | Trained models |

### Trained models (`model/weights/`)

| Folder | Description |
| --- | --- |
| `MHQc_live/` | LightGBM, 5 horizons × 5 seeds (`h<horizon>_s<seed>.txt`), calibration (`calib.json`) and feature manifest. This is the live model. |
| `t1_v4_run1/`, `t1_v4_run1_s1/`, `t1_v4_run1_s2/` | Multi-task Transformer, seeds 0–2: LoRA adapter (`lora/`), number encoder and forecast head (`heads.pt`), training config and the checkpoint chosen on the inner split. Base model: `unsloth/Qwen2.5-1.5B`. |
| `q15b_ck1872/` | Explainer LoRA for Qwen2.5-1.5B |

## Getting started

Requirements:

- **Python 3.11.** `pip install -r requirements.txt` covers the data pipeline, LightGBM and the tests. The LLM parts (`model/t1`, `model/h2`) also need `pip install -r requirements-head2.txt` and an NVIDIA GPU; install the CUDA build of PyTorch first. Some pipeline folders have their own `requirements.txt`.
- **PostgreSQL** for the data pipeline and the live chain. Credentials come from the `PG_*` environment variables.

```bash
pip install -r requirements.txt
cd model && python -m pytest tests      # tests that need the training table skip themselves
```

On Windows, run Python with `python -X utf8 ...` (or set `PYTHONIOENCODING=utf-8`); otherwise `--help` and logs with Vietnamese text can fail with `UnicodeEncodeError`.

## Data

The data is not in this repository: the database and the parquet tables take several GB. The code, the trained models and the data manifests are.

- The training table is read from `FINSTAR_PARQUET` (`ready_to_train_v4_4.parquet` for the released models). Its sha256 is checked against `<table>.manifest.json` next to it, or against `FINSTAR_MANIFEST` if set.
- `package_v4.py` and `build_labels_v4.py` rebuild the table from an earlier data package (`FinSTAR_data_v3_2026-10-21/`, `data_v4/labels_v4.parquet`).

## Configuration

Paths are relative to the repository or come from environment variables:

| Variable | Used for |
| --- | --- |
| `FINSTAR_PARQUET`, `FINSTAR_MANIFEST` | Training table and its manifest |
| `FINSTAR_PY` | Python used by the `.ps1` scripts (default: `python` on `PATH`) |
| `FINSTAR_PY_FACTS` | Python for `build_day.sh` in `model/live/run_h2_day.ps1` |
| `FINSTAR_DATA_DIR` | Folder holding `ready_to_train_v4_4.parquet` and its manifest, for `model/live/run_h2_day.ps1` |
| `FINSTAR_PG_CONTAINER`, `PG_USER`, `PG_DATABASE` | PostgreSQL container and database read by `model/live/build_live_features.py` |
| `FINSTAR_TOKEN_SPEC` | Frozen feature scalers (default: `data_pipeline/package_v4/token_features_v3/token_spec.json`) |
| `LB_PY`, `LB_REMOTE_DIR` | Python for the live benchmark shell scripts, and the live benchmark folder on the server |
| `FINSTAR_EMBED_BENCH`, `FINSTAR_BGE_M3_DIR`, `FINSTAR_REMOTE_NEWS` | News embedding benchmark, local bge-m3 model, news folder on the database server |

The live scripts reach the database server through the ssh host alias `minipc`; define it in `~/.ssh/config`. Deploy templates use `<user>` or `%h` (systemd user units) for the home folder; replace `<user>` before installing.

## Usage

```bash
# Data pipeline
python data_pipeline/finstar/daily.py --status                     # daily OHLCV + macro job; --only <step>
cd data_pipeline/finstar/ohlcv && python -m datafetch.run          # then: python -m pipeline.run --market ew
cd data_pipeline/finstar/macro && python -m pipeline_macro.run --ohlcv <ohlcv csv>
bash data_pipeline/Script_auto_crawl/run.sh news                   # or bctc | bctn | ohlcv
bash data_pipeline/ground_truth/h2_facts/build_day.sh 2026-10-27   # live fact sheets for one session
python data_pipeline/package_v4/code_v4/build_labels_v4.py
python data_pipeline/package_v4/code_v4/package_v4.py

# Multi-task Transformer
python model/t1/train_t1.py --run <name>
python model/t1/predict_t1.py --run <name>
python model/t1/eval_head2.py --run <name> --split val

# LightGBM + text-only explainer
python model/experiments/laptop_head1_xs/run_rolling.py
python model/experiments/laptop_head1_xs/train_final.py
python model/h2/train_h2.py --run h2/<name> --model Qwen/Qwen2.5-1.5B

# Baselines and ablation
python model/head1/neural_v4.py --encoder lstm gru --fold Fval --seeds 0
python model/experiments/ablation/run_ablation.py logo             # or: leak

# Live forecast for one session
python model/live/predict_live.py --feats <features.parquet> --universe model/live/lb_universe.json --out <dir> --sessions 2026-10-30
```

## License

Apache License 2.0. See `LICENSE`.
