# Research results: thesis tables and the files behind them

This folder holds the frozen result files that support Chapter 5 of the thesis. They were copied unchanged from the team's
working directories. Each file's origin and sha256 are listed in [`MANIFEST.tsv`](MANIFEST.tsv). **Nothing here was recomputed
for this release.** "Thesis" means the submitted `main.pdf` (5 December 2026).

Verdicts:

- **MATCH**: a script-written file in this folder contains the thesis number.
- **PARTIAL**: some numbers come only from a hand-written report or log. Where the per-sample predictions exist, they could be recomputed with authorized data.
- **MISSING**: no artifact could be found.

Values marked "transcribed" are copied from the thesis, not reproduced.

## Protocol shared by all tables

| Item | Value |
|---|---|
| Training table | `ready_to_train_v4_4.parquet`, 79,676 stock-days × 127 columns, sha256 `d1d3f1b7…` (see [DATA_ACCESS.md](../DATA_ACCESS.md)) |
| Splits | train 02/01/2020–31/12/2024; validation 09/01/2025–30/06/2025; test 08/07/2025–16/09/2026; two 5-session embargoes |
| Development folds | F2023, F2024, Fval. Each is fit / inner / scored; the inner split is the last 10% of training days after a 5-session purge |
| Selection | Epochs, trees and checkpoints are chosen on the inner split only. Validation and the folds are for scoring |
| Test | Scored once per model after the freeze ([`protocol/FROZEN.md`](protocol/FROZEN.md)) |
| Intervals | Paired 95% five-session block bootstrap, B = 1,000. Live benchmark: session-level bootstrap with 2,000 draws |
| Label | beat (code: `UP`) / lag (`DOWN`) / FLAT, relative to the same-day cross-sectional median of the universe over 5 sessions |

## Table 5.1: final-label multi-task Transformer against MHQc (test scored once, 21/11/2026)

Files: [`table_5_1_multitask_final_label/T1_TEST_ONCE.csv`](table_5_1_multitask_final_label/T1_TEST_ONCE.csv) and `.md`. Verdict: **MATCH** for every cell, including the paired Δ intervals.

| Run | Test AUC [95% CI] | Δ vs MHQc |
|---|---|---|
| Seed 0 (`t1_v4_run1`, selected at inner MCC 0.024) | 0.489 [0.469, 0.510] | −0.031 [−0.050, −0.014] |
| Seed 1 (`t1_v4_run1_s1`, nearly one class, MCC 0) | 0.509 [0.493, 0.523] | −0.012 [−0.038, +0.015] |
| Seed 2 (`t1_v4_run1_s2`) | 0.511 [0.495, 0.526] | −0.009 [−0.039, +0.021] |
| Three-seed rank mean (not a single model) | 0.504 [0.489, 0.521] | −0.016 [−0.036, +0.004] |
| MHQc, historical walk-forward (reference) | 0.520 [0.497, 0.544] | — |

No test interval lies above 0.5. The multi-task Transformer does not demonstrate forecasting skill on test.

## Table 5.2: multi-task Transformer on the fixed-band label (validation MCC)

Files: [`table_5_2_fixed_band/`](table_5_2_fixed_band/) (`v2_run1_report_val.md`, `run2b_report_val.md`, `run2b_report_pair_run1.md`, `v2_run1_head2_val.md`).

- **MATCH:** table version 2, inner-selected run: MCC 0.059 [0.029, 0.082] against 0.107 for the LightGBM baseline, Δ −0.048 [−0.079, −0.019]. Its explanations pass C1–C7 on 96.5% of 200 validation samples.
- **MATCH:** the table version 1 rows: μ = 1 gives 0.073 and μ = 0.5 two-phase gives 0.086, against a baseline of 0.112.
- **MATCH:** the extra-feature-token run, 0.096.
- **PARTIAL:** μ = 0 with lr 5 × 10⁻⁵ (MCC 0.071) and the no-fact-sheet run (AUC 0.498). Both are in machine logs (`runs/t1/run2a_lr5_predict.log`, `runs/t1/v2_abl_facts_predict.log`) that are not distributed because they contain local paths. They are available on request.
- **PARTIAL:** the 2023/2024 fold MCCs (−0.011, 0.069, 0.070) and the AUC 0.538 of the collapsed μ = 0 run are only in hand-written logs. The fold predictions exist and are part of the restricted data.
- **MISSING (not checked):** "no numeric tokens, stopped at 65%".

Table version 1 runs selected their checkpoint on validation, so those comparisons are optimistic.

## Table 5.3: time-series encoders against MHQc (development AUC, harmonised scale)

Files: [`table_5_3_time_series/`](table_5_3_time_series/).

- **MATCH** (`bench_mean.csv`):
  - MHQc 0.559 [0.542, 0.577]
  - PatchTST with 5 seeds: 0.537, Δ −0.023 [−0.039, −0.006]
  - MHQc + PatchTST rank blend (row `E_MHQc`): 0.553, Δ −0.007
- **MATCH:** the neural grid, inner-selected (TCN, `compare.md` and `summary.csv`): 0.510 against LightGBM 0.534 (`summary_lgbm.csv`).
- **PARTIAL:** "504 runs" = 324 runs on the training PC (`summary.csv`, 324 rows) + 180 runs on the laptop. No single file states 504.

## Table 5.4: explanation quality

Files: [`table_5_4_explanations/`](table_5_4_explanations/).

| Checkpoint | Data | C1–C7 pass | File | Verdict |
|---|---|---|---|---|
| Step 800 (test-scored) | 1,000 test samples | 97.4%; C3 100%; E3 refusals 0.0%; ROUGE-L 0.431; bge-m3 0.881 | `ck800_head2_test.md` | MATCH |
| Step 800 | 200 validation samples | 97.5%; E3 0.5% | `ck800_A0_fix_head2_val.md` | MATCH |
| Step 800, stricter checker C1–C10 | 200 validation samples | 97.5% vs fixed template 93.5%, Δ +4.0 [+1.0, +7.5]; base model 0%, copied text 0% | `ck800_stricter_checker_compare.csv` | MATCH |
| Step 1872 (deployed, **no test score**) | 200 validation samples | 99.0% | `ck1872_ladder_200val_head2_val.md` | MATCH |
| Step 1872 (deployed) | all 5,296 validation samples | 99.3% | `ck1872_full_val_head2_val.md` | MATCH |
| Qwen2.5-3B / 7B 4-bit | 200 validation samples | 99.5% / 98.0% | `size_ladder_*.md` | MATCH |

- **PARTIAL:** the counter-scenario C7 figures (lag/beat 99.3/87.6% on test, 100/91.4% on validation) and the 2.17 s/sample timing appear only in the hand-written reports `ck800_report_test.md` and `protocol/FROZEN.md`.
- **MATCH:** adding the forecaster's probabilities to the fact sheet lowers counter-scenario C7 from 94.3% to 37.1% (`A0_base_*`, `A0_plus_*`).
- **Conflicting later file, kept for transparency:** `later_rerun_cmp200_COMPARE.md` re-ran the stricter checker on a newer table version: step 800 96.5%, Δ +3.0 [0.0, +6.0]. The thesis uses the earlier laptop run above.

The C1–C7 pass rate measures format and number adherence to the fact sheet. It is **not** forecast accuracy, factual correctness of the explanation, or evidence that the explanation reflects how the forecaster decided.

## Table 5.5: LightGBM forecaster, development folds and test

Files: [`table_5_5_lightgbm/`](table_5_5_lightgbm/).

- **MATCH:** the development columns, harmonised scale (`bench_mean.csv`, `bench_dev.csv`, `bench_paired.csv`). Rows: `MOM5` momentum, `A_ob` single horizon with stock identity, `S_nt` single horizon static, `Q_nt` single horizon quarterly, `MHc` multi-horizon static, `MHQc` 0.559 [0.542, 0.577], and `MHQc_live` 0.558 [0.540, 0.575] with Δ −0.0019 [−0.006, +0.003].
- **MATCH:** the XGBoost twin, 0.561, row `XGB_MH` in `bench_xgb_row.csv`. The `MHX` row of `bench_mean.csv` is a different model.
- **MATCH:** MHQc on its own (native) scale, 0.561 (`eval_mhqc_RESULTS.md`, `eval_mhqc_auc.csv`).
- **MATCH:** the test column, each model scored once (`test_once.csv`): MHQc 0.520 [0.497, 0.544], multi-horizon static (`XMH`) 0.522, `S_nt` 0.518, `A_ob` 0.508, `Q_nt` 0.506.
- **PARTIAL:** MHQc − Q_nt on test is +0.014 [+0.002, +0.027]. It appears only in a hand-written report and is exploratory.

MHQc uses 79 columns. MHQc_live, the released live model, uses 65 columns and is a separate fit **without a test score**. The 0.520 belongs to the historical walk-forward MHQc, not to the released `model/weights/MHQc_live`.

## Table 5.6: feature-group ablation of MHQc

Files: [`table_5_6_ablation/`](table_5_6_ablation/) (`logo_paired.csv`, `logo_auc.csv`, `RESULTS.md`). Verdict: **MATCH**. The means of the three per-fold Δ values give:

| Group removed | Δ mean AUC |
|---|---|
| Price | −0.026 |
| Order flow (lagged) | −0.012 |
| Macro | −0.005 |
| Calendar | −0.004 |
| News | −0.001 |
| Sector | +0.000 |

Reference AUCs: 0.564 / 0.545 / 0.575.

## Random versus chronological split

File: [`random_vs_chronological_split/leak.csv`](random_vs_chronological_split/leak.csv). Verdict: **MATCH** (means of three folds):

| Evaluation design | Mean AUC |
|---|---|
| Correct time split | 0.546 |
| Random split | 0.877 |
| One future column | 0.745 |
| No purge | 0.540 |

## Public-data comparison

Files: [`public_data/`](public_data/).

- **MATCH:** FinSTAR's 79 columns against Alpha158 give +0.007, with an interval containing zero. The post hoc union gives +0.021 [+0.009, +0.033] (`public_B_lgbgpu_pooled.csv`, rows B3–B2 and B4–B2).
- **MATCH:** CSI300 AUC 0.559 and Rank-IC 0.054 (`public_A1.csv`).
- **PARTIAL:** Qlib's measured 0.050 and published 0.047 appear only in a hand-written laptop log.

## Table 5.7: live benchmark (two separate snapshots, never merged)

Both snapshots were exported read-only from the git history of the runner repository on the data server. Each folder has a `SOURCE.txt` with the commit.

| Snapshot | Commit | Scored sessions | FinSTAR | Gemini | Use |
|---|---|---|---|---|---|
| [`live_snapshot_20261117_13sessions/`](table_5_7_live_benchmark/live_snapshot_20261117_13sessions/) | `e4fa625`, 17/11/2026 07:30 | 13 (22/10–09/11/2026) | 611 forecasts, acc 0.362, AUC 0.510, log-loss 1.099 | 12 sessions, 564 forecasts, acc 0.358, AUC 0.466, log-loss 1.145 | **Thesis Table 5.7**: MATCH for every cell |
| [`live_snapshot_20261126_19sessions/`](table_5_7_live_benchmark/live_snapshot_20261126_19sessions/) | `ddd2bbf`, 26/11/2026 07:30 | 19 (22/10–17/11/2026) | 893 forecasts, acc 0.349, AUC 0.481, log-loss 1.098 | still 12 sessions / 564 forecasts | Defense slide 31. Byte-identical to `model/live_benchmark/scores/` |
| [`live_snapshot_20261206_26sessions_post_thesis/`](table_5_7_live_benchmark/live_snapshot_20261206_26sessions_post_thesis/) | runner working tree, 06/12/2026 | 26 (22/10–27/11/2026); FinSTAR 25 | 1,175 forecasts, acc 0.323, AUC 0.450, log-loss 1.105 | `gemini` 12 sessions (unchanged); `gemini_close` (same 14:15 cut-off) 9 sessions, acc 0.312, AUC 0.477, log-loss 1.148 | **Post-thesis**, after the dtype fix of `score.py` (no rule changed); not used in the thesis or slides |

- **Accuracy difference vs Gemini:** +0.007 [−0.064, +0.080] in the 13-session snapshot, +0.007 [−0.066, +0.082] in the 19-session one.
- **Gemini sessions:** the Gemini rows are the same in both snapshots because Gemini produced no scored forecast after the 13th session, so slide 31 effectively compares FinSTAR over 19 sessions with Gemini over 12. See [SUBMISSION_AUDIT.md](../SUBMISSION_AUDIT.md) §6.
- **Back-fills:** the first two FinSTAR sessions (22–23/10) were back-filled, sealed on 26/10.
- **Gemini protocol:** in the thesis period, Gemini could read news published after FinSTAR's 14:15 cut-off, so its numbers are an upper bound. A same-cut-off end-of-session variant (`gemini_close`, `prompts/agent_close.md`) started on 17/11/2026, after the thesis snapshot. Only 2 of its sessions are scored.
- **Bootstrap:** the intervals resample whole sessions and ignore the five-session overlap of the labels, so they are too narrow.
- **40-session rule:** fewer than 40 scored sessions is descriptive only, as fixed in advance.
- **Integrity:** `python tools/verify_ledger.py` checks the sealed files behind both snapshots.

## Not in this folder

- Per-sample prediction parquets (`runs/preds_*.parquet`, `head2_test.parquet`). They are derived from restricted data; see [DATA_ACCESS.md](../DATA_ACCESS.md).
- Training logs that contain local machine paths. They are available on request.
