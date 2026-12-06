# Reproducibility

This guide separates three levels. Each level states whether it was **verified for this release** (6 December 2026) and on which machine. Nothing below claims a workflow that was not run.

| Level | Needs | Verified |
|---|---|---|
| A. Repository checks and offline demo | this repository + `requirements.txt` | yes, clean venv (Windows 11, Python 3.11.17, CPU) |
| B. Released-model inference and historical scores | restricted data ([DATA_ACCESS.md](DATA_ACCESS.md)), GPU for LLM parts | partly (see B) |
| C. Retraining and the live pipeline | restricted data, PostgreSQL, vendor and LLM accounts | no (historical runs only) |

**Default commands never read test rows.** Test rows need `FINSTAR_D3=1`, or `FINSTAR_ALLOW_TEST` set inside the frozen-model script, and are meant for the single pre-registered scoring only. Reproducing historical scores is not new model development: do not tune anything on validation or test outcomes.

## Environment

| Item | Value |
|---|---|
| OS used | Windows 11 (training PC and clean check); Ubuntu (data server). Bash scripts target Linux; `.ps1` scripts target PowerShell 7 |
| Python | 3.11 (3.11.17 verified) |
| CPU packages (`requirements.txt`, verified install) | lightgbm 4.7.0, numpy 2.4.6, pandas 3.0.6, pyarrow 26.0.0, scikit-learn 1.9.1, scipy 1.17.1 (unpinned), pytest 9.1.1 |
| LLM packages (`requirements-head2.txt`) | torch 2.11.0 (+cu128), transformers 5.17.0, peft 0.21.2, trl 1.15.0, datasets 4.8.5, accelerate 1.15.0, bitsandbytes 0.50.2, unsloth 2026.10.6, rouge-score 0.1.2 |
| GPU | Research: RTX 5060 Ti 16 GB and RTX 4060 8 GB. LoRA loading verified on the RTX 5060 Ti (CUDA 12.8) |
| Base model | `unsloth/Qwen2.5-1.5B`, cache revision `1582479a65dd3252951448feee6868d2cfda6452`. Downloaded from Hugging Face on first use; set `HF_HOME` to choose the cache |
| Seeds | LightGBM seeds 0–4 per horizon; multi-task Transformer seeds 0, 1, 2; PatchTST 5 seeds; bootstrap B = 1,000 (dev/test), 2,000 (live); explainer decoding is greedy (deterministic) |
| Label mapping | `label_direction` −1/0/1 → class 0/1/2 = FLAT / DOWN (lag) / UP (beat); probability columns `p_flat, p_down, p_up` (`model/finstar_train/data.py`) |

## A. Repository checks and offline demo (verified)

```bash
python -m venv .venv && .venv/Scripts/activate      # Linux/macOS: . .venv/bin/activate
pip install -r requirements.txt
python tools/verify_weights.py      # weights: hashes, layout, LightGBM boosters
python tools/verify_ledger.py       # sealed live benchmark: hashes, schema, timing
python main.py                      # offline demo (see README)
cd model && python -m pytest tests  # unit and regression tests
```

Verified results from a fresh clone of the `code` branch in a new venv with `requirements.txt` only:

| Command | Result |
|---|---|
| `pip install -r requirements.txt` | exit 0 |
| `tools/verify_weights.py` | `ALL OK`: SHA256SUMS 46/46; MHQc_live 25/25 boosters with the manifest feature order (65 columns); explainer LoRA = recorded hash; T1 layouts OK (heads.pt skipped: no torch) |
| `tools/verify_ledger.py` | 30 sessions in force (22/10–03/12/2026), 150 sealed files, 0 failures. Listed: 5 late back-filled files (FinSTAR team.json for 22–23/10 and explanation files for 22, 23 and 26/10, sealed 26–27/10); 10 sessions where the Gemini file is empty; 26/11 without a FinSTAR file |
| `main.py` | `check` OK; `predict`: the 47 universe stocks match the sealed file of 30/10/2026 in label and all three probabilities; `explain` replays the sealed text; `score` prints the 26/11 snapshot |
| `pytest tests` (in `model/`) | 37 passed, 12 skipped. 3 skips: torch/transformers not installed. 9 skips: restricted training table not available |

With the LLM requirements and the restricted v4_1 table (`FINSTAR_PARQUET=.../finstar_train_table_v4_1.parquet`) on the training PC: **56 passed, 0 skipped**. Without the table: 47 passed, 9 skipped.

The new regression tests cover:

- released-checkpoint resolution and validation (`test_checkpoints.py`);
- ledger verification, including a tampered file (`test_verify_ledger.py`);
- the demo fixture: the 47-stock ranking universe without ITA, unique tickers, finite non-negative probabilities in FLAT/DOWN/UP order summing to 1, and a match with the sealed forecast (`test_live_fixture.py`).

The existing `test_t1_model.py` checks that the decision-token representation cannot see the scenario or explanation tokens.

## B. Released models and historical scores (restricted data)

Set `FINSTAR_PARQUET` and `FINSTAR_MANIFEST` to the authorized table and manifest (`.env.example` lists every variable). The sha256 is checked before use.

| Workflow | Command | Status |
|---|---|---|
| Load every released LoRA on its base model | `python tools/verify_weights.py --load-lm` | **verified** (4 LoRAs, 18,464,768 LoRA parameters each; T1 heads 5,261,060 parameters, total trainable 23.7 M as in the thesis) |
| Multi-task Transformer, released seeds 0–2, full validation | `FINSTAR_PARQUET=.../finstar_train_table_v4.parquet python model/t1/predict_t1.py --ckpt-dir t1_v4_run1 --gen-val 0` (same for `_s1`, `_s2`) | **verified, exact match**: validation AUC 0.45660 / 0.52763 / 0.48117 and MCC −0.03193 / 0.00000 / 0.01476 for seeds 0/1/2, identical to `results/table_5_1_multitask_final_label/T1_TEST_ONCE.csv`. 5,358 rows each; 0 test rows read. Use the table the seeds were trained on (`table_v4`, sha256 `c809100c…`) |
| Multi-task Transformer, test (frozen protocol) | `FINSTAR_D3=1 FINSTAR_LABEL_TABLE=... FINSTAR_MHQC_FTEST=... python model/t1/score_t1_test_once.py --runs v4_run1 v4_run1_s1 v4_run1_s2` | **not re-run**. The historical output is `results/table_5_1_multitask_final_label/T1_TEST_ONCE.csv`. Re-running reads test rows; only do it to audit the frozen score |
| Explainer scoring on validation | `python model/t1/eval_head2.py --run <run> --split val` | not re-run; historical outputs in `results/table_5_4_explanations/` |
| LightGBM walk-forward benchmark | `python model/experiments/laptop_head1_xs/run_rolling.py` | not re-run; outputs `results/table_5_5_lightgbm/bench_*.csv` |
| Feature-group ablation / random vs time split | `python model/experiments/ablation/run_ablation.py logo` / `leak` | not re-run; outputs `results/table_5_6_ablation/`, `results/random_vs_chronological_split/leak.csv` |
| Time-series baselines | `python model/head1/neural_v4.py --encoder lstm gru tcn patchtst itransformer --fold Fval --seeds 0` | not re-run; outputs `results/table_5_3_time_series/` |
| Live calibration refit | `python model/live/calibrate.py` | not re-run. It needs `eval_mhqc/preds/*.parquet` from `run_mhqc_ext.py`, and it writes to `FINSTAR_CALIB_OUT`, never to `model/weights` |

Expected values are the ones in [`results/README.md`](results/README.md). Re-running a historical script under the same data version and seeds should give the same LightGBM numbers up to floating-point differences. GPU runs of the LLMs are not bit-exact across hardware and library versions.

## C. Retraining and the live pipeline (not verified for this release)

| Step | Entry point | Prerequisites |
|---|---|---|
| Daily data collection | `data_pipeline/finstar/daily.py`, `data_pipeline/Script_auto_crawl/run.sh {news,bctc,bctn,ohlcv}`, `data_pipeline/intraday/` | PostgreSQL (`PG_*`), vendor access, Linux scheduler units in `deploy/`/`systemd/` |
| Labels and table | `data_pipeline/package_v4/code_v4/build_labels_v4.py`, `package_v4.py` | the earlier package `FinSTAR_data_v3_2026-10-21` (not included) |
| Fact sheets and reference explanations | `data_pipeline/ground_truth/h2_facts/run_chain.sh`, `build_day.sh` | database, Gemini account for layer-2 text |
| Multi-task Transformer | `python model/t1/train_t1.py --run <name>` | GPU ≥ 16 GB recommended |
| Explainer | `python model/h2/train_h2.py --run h2/<name> --model Qwen/Qwen2.5-1.5B` | GPU |
| LightGBM live model | `MHQC_LIVE=1 python model/experiments/laptop_head1_xs/train_final.py` | table + tokens. Refitting gives a **new** model; never overwrite `model/weights/MHQc_live` |
| Nightly live chain | `model/live/run_daily.ps1`, `run_h2_day.ps1`, `model/live_benchmark/night.sh`, `seal.py`, `score.py` | data server reached as ssh host `minipc`, scheduler, accounts |

Known state of the live chain:

- `score.py` failed with a TypeError from 26/11/2026 (empty Gemini files). It was fixed on 06/12/2026 with a dtype cast only, and rescoring gave 26 sessions (`results/table_5_7_live_benchmark/live_snapshot_20261206_26sessions_post_thesis`).
- The historical ground-truth scripts `17_*`–`21_*` expect the original workspace layout (sibling `Training_model/` and `New_method_training/`).
