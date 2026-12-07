# FinStar: A Multi-Task Transformer for Stock Trend Prediction from Multi-Source Financial Data with Automatic Rationalization

Bachelor of Artificial Intelligence capstone project, FPT University. Group AIP491_G19.

- **Team:** Nguyen Nhat Bang, Dang Phuong Nam, Doan Minh Tuan, Vu The Dien
- **Supervisor:** MSc. Do Thai Giang

The system is called **FinSTAR** in the code and documents. The registered thesis title writes it "FinStar". This repository is the source code and released artifacts accompanying the final thesis (`main.pdf`, 5 December 2026). The thesis is the authoritative source for every research claim. Where this README quotes a number, it gives the thesis table or the result file in [`results/`](results/).

> **Research only.** FinSTAR's forecasts are not investment advice. Neither forecasting approach demonstrates statistically established forecasting skill on the test set (see [Main results](#main-results)).

## Research problem

For each trading session and each stock of a 48-stock HOSE research universe, FinSTAR does two things:

1. **Forecast** whether the stock will **beat** or **lag** the same-day **cross-sectional median return** of the universe over the next **five trading sessions**. The benchmark is that median, not the VN-Index.
2. **Write** a short Vietnamese rationale grounded in a fact sheet of at most six facts about that stock.

**Point-in-time rule.** Only information published before **14:45** of the forecast session may be used. News is cut at **14:15**. Order-book and foreign-flow values enter **lagged by one session**. Known exceptions to this rule are listed under [Evaluation protocol and leakage safeguards](#evaluation-protocol-and-leakage-safeguards) (Known deviations 1–3).

**Labels.** Labels are relative to the universe median, not absolute price moves. With *e* the 5-session return minus the universe median return, and σ a stock's 60-session idiosyncratic volatility:

| Label | Code name | Meaning |
|---|---|---|
| beat | `UP` | *e* > 0 and outside the band k·σ·√5 |
| lag | `DOWN` | *e* < 0 and outside the band |
| FLAT | `FLAT` | inside the band. Volatility-scaled and defined by the outcome; k = 0.271 is fitted on train so that 26.5% of training rows are FLAT |

The published product is two-class (beat or lag).

**Universe.** The research list is 48 stocks: 47 trade on HOSE, and ITA trades on UPCoM and has been halted since 26/09/2024. ITA appears in training rows only. Validation, test and the live benchmark use **47 stocks**.

## Contributions

1. A point-in-time, multi-source dataset: prices, macro, news, financial statements and annual reports/ESG. Every value is joined by its recorded publication date. The result is one hash-checked training table of 79,676 stock-days with relative labels and grounded reference explanations.
2. Two forecasting-and-explanation approaches evaluated under one protocol: chronological splits, purge and embargo, inner-split selection, five-session block bootstrap, and a test split scored once.
3. An automatic explanation checker (C1–C7) with a refusal step (E3).
4. A live benchmark from 22/10/2026 in which forecasts are sealed by SHA-256 before their outcome exists (except documented back-fills: the first two FinSTAR sessions and five late files, listed by `tools/verify_ledger.py`), compared with a Gemini web-search agent and simple baselines.
5. Negative and null findings reported as such: no test-set forecasting skill, and no extra data source passing the keep rule.

## System architecture

```mermaid
flowchart LR
    S[Sources: prices, macro, news,<br/>financial statements, annual reports] --> DB[(PostgreSQL,<br/>publication timestamps)]
    DB --> L[Relative labels<br/>5 sessions vs universe median]
    DB --> F[7 rule-based fact modules<br/>selector: at most 6 facts]
    L --> T[Training table v4_4<br/>79,676 x 127]
    F --> T
    T --> A1[Approach 1, research:<br/>multi-task Transformer]
    T --> A2[Approach 2, deployed:<br/>LightGBM MHQc_live + text-only explainer]
    A2 --> LIVE[Nightly forecast 47 stocks<br/>SHA-256 seal before the open]
    LIVE --> SC[Scoring after 5 sessions<br/>vs Gemini agent and baselines]
```

The five collected source groups are not all model inputs:

| Source | Forecaster input? |
|---|---|
| Prices, order flow, calendar, news coverage, sector, macro | Yes: the 79 MHQc columns (65 in MHQc_live) |
| Financial statements, annual reports/ESG | No numeric input (none passed feature selection) |

The fact sheets used for explanations draw on all sources.

## The two approaches (distinct models)

| | Approach 1: multi-task Transformer (research) | Approach 2: decoupled forecaster + explainer (deployed) |
|---|---|---|
| Forecast | Qwen2.5-1.5B + LoRA (r = 16, α = 32). 11 numeric soft tokens (6 price patches, 4 feature groups, 1 stock + sector) plus the Vietnamese fact sheet. A forecast head on the hidden state of a decision token placed after the fact sheet outputs 3 class logits and an excess-return regression | LightGBM, five horizons (1–5 sessions) × five seeds, retrained quarterly (walk-forward). Score = mean within-session percentile rank of P(beat) − P(lag); a multinomial logistic calibrator turns it into p_flat / p_down / p_up |
| Explanation | The same model generates the rationale after the decision token | A separate text-only Qwen2.5-1.5B + LoRA conditioned on the fact sheet and the forecast scenario |
| Loss / selection | L = CE_w + 0.5 · Huber + μ · LM, μ ∈ {0, 0.5, 1}; checkpoint by inner MCC | Trees chosen with early stopping on inner; explainer checkpoint by lowest inner loss |
| Released weights | `model/weights/t1_v4_run1` (seeds 0, 1, 2 as `_s1`, `_s2`) | `model/weights/MHQc_live` (65 columns) and `model/weights/q15b_ck1872` (explainer, step 1872) |

The explanations are **grounded, scenario-conditioned rationalizations**: every number must come from the fact sheet, and the text argues for the forecast scenario it is given. They are not proven to be faithful accounts of how the forecaster decided. The project website (FastAPI + React; not part of this repository, see [Repository structure](#repository-structure)) shows TreeSHAP feature attributions of the LightGBM forecaster separately (computed after sealing, not part of the seal). Those are not the generated Vietnamese text.

**C1–C7** (Table 3.2):

| Check | Requirement |
|---|---|
| C1 | Structure: correct heading and five sections in order |
| C2 | The heading matches the label |
| C3 | Every number appears in the facts, the session date or the scenario sentence |
| C4 | No other stock is named unless a fact contains it |
| C5 | No certainty or promise phrases |
| C6 | 100–280 words |
| C7 | A counter-scenario fact is acknowledged in the conclusion |

If C2, C3 or C4 fails, the **E3** refusal step replaces the text with "[KHÔNG ĐỦ BẰNG CHỨNG]" (not enough evidence). C1–C7 measure format and number adherence, not the soundness of the argument. No human evaluation was performed.

## Dataset

The final training table `ready_to_train_v4_4` has 79,676 stock-days × 127 columns covering 1,671 sessions (02/01/2020–16/09/2026). Of these rows, 79,187 carry a reference explanation (Table 3.4); within training and validation, 421 rows that fail a check, carry a template or exceed the 960-token input budget are excluded, leaving 64,826 for training. Its sha256 and manifest are in [`data_pipeline/package_v4/ready_to_train_v4_4.manifest.json`](data_pipeline/package_v4/ready_to_train_v4_4.manifest.json).

| Split | Rows |
|---|---|
| Train (2020–2024) | 59,889 |
| Embargo | 235 |
| Validation (2025H1) | 5,358 |
| Embargo | 235 |
| Test (08/07/2025–16/09/2026) | 13,959 |

**The data is not distributed.** It contains vendor prices, crawled news and company reports. See [DATA_ACCESS.md](DATA_ACCESS.md) for the schema, what is public, and how the committee can request access.

## Released checkpoints

| Directory | Model | Base model | Independent test score? |
|---|---|---|---|
| `MHQc_live/` | LightGBM, 5 horizons × 5 seeds, 65 columns, `calib.json`, `manifest.json` (feature order + sha256) | — | **No.** The live fit was checked for non-inferiority on the development folds (Δ −0.0019 [−0.006, +0.003]) |
| `q15b_ck1872/` | Text-only explainer LoRA, step 1872 (inner-loss optimum, deployed) | `unsloth/Qwen2.5-1.5B` (adapter config; the training config names `Qwen/Qwen2.5-1.5B`) | **No.** 99.0% C1–C7 on 200 validation samples, 99.3% on all 5,296 |
| `t1_v4_run1/`, `_s1/`, `_s2/` | Multi-task Transformer seeds 0–2: LoRA + number encoder and forecast head (`heads.pt`) | `unsloth/Qwen2.5-1.5B` | Yes, Table 5.1 (scored once) |

- **Hashes:** `model/weights/SHA256SUMS` covers every file; `MHQc_live/manifest.json` and the recorded explainer hash are the hashes written when those models were frozen.
- **Base model:** revision `1582479a65dd3252951448feee6868d2cfda6452` of `unsloth/Qwen2.5-1.5B` is the one in the team's cache. The thesis does not record a revision.
- **Storage:** the weights are plain Git objects, not Git LFS.
- **Check:** `python tools/verify_weights.py` (add `--load-lm` to load each LoRA).

## Main results

All numbers below are from the thesis, Chapter 5. The backing files are in [`results/`](results/README.md).

| Result | Value | Source |
|---|---|---|
| Multi-task Transformer, fixed-band label, validation MCC | 0.059 [0.029, 0.082] vs LightGBM baseline 0.107; Δ −0.048 [−0.079, −0.019] | Table 5.2 |
| Multi-task Transformer, final label, test AUC, seed 0 | 0.489 [0.469, 0.510]; Δ vs MHQc −0.031 [−0.050, −0.014] | Table 5.1 |
| Multi-task Transformer, three-seed rank ensemble, test AUC | 0.504 [0.489, 0.521] (an ensemble, not the seed-0 model) | Table 5.1 |
| MHQc (historical walk-forward, 79 columns), development AUC | 0.559 [0.542, 0.577] (harmonised scale) | Table 5.5 |
| MHQc, test AUC (scored once) | 0.520 [0.497, 0.544]. The lower bound is below 0.5, so skill is not demonstrated | Table 5.5 |
| Explainer step 800 (test-scored checkpoint), C1–C7 | 97.4% on 1,000 test samples; E3 refusals 0.0% | Table 5.4 |
| Explainer step 1872 (deployed), C1–C7 | 99.0% on 200 validation samples, 99.3% on all 5,296; **no test score** | §5.3 |
| Random vs chronological split, one LightGBM, development AUC | 0.877 vs 0.546 | §5.4.4 |
| Live benchmark, 13 scored sessions (22/10–09/11/2026; the first two FinSTAR sessions were back-filled) | FinSTAR acc 0.362, AUC 0.510, log-loss 1.099 (uniform = 1.0986); Gemini agent 0.358 / 0.466 / 1.145; Δ accuracy +0.007 [−0.064, +0.080] | Table 5.7 |

How to read these results:

- **MHQc and MHQc_live are different fits.** The deployed MHQc_live weights do not share the 0.520 test score of the historical MHQc.
- **The 97.4% is a checker pass rate.** It is not forecast accuracy, factual accuracy or causal faithfulness.
- **Live results are descriptive.** Fewer than 40 scored sessions is below the threshold fixed in advance. The live intervals resample whole sessions and are too narrow.
- **The defense slides use a later snapshot.** It has 19 sessions (as of 26/11/2026) and is kept separately; see [`results/README.md`](results/README.md#table-57-live-benchmark-two-separate-snapshots-never-merged).

## Evaluation protocol and leakage safeguards

**Safeguards:**

- Chronological train / validation / test splits with 5-session embargoes. No random cross-validation.
- Three development folds (F2023, F2024, Fval). Epochs, trees and checkpoints are chosen on an **inner split**: the last 10% of training days after a 5-session purge.
- A **keep rule**: mean gain ≥ +0.005 AUC and positive on at least 2 of 3 folds.
- Paired 95% **five-session block bootstrap** (B = 1,000).
- **Test scored once** per model after the freeze ([`results/protocol/FROZEN.md`](results/protocol/FROZEN.md)).
- Forbidden input columns enforced by tests (`model/tests/test_leakage_guard.py`).
- In code, test rows are only read with an explicit switch: `FINSTAR_D3=1`, or `FINSTAR_ALLOW_TEST` inside the frozen-model script.

**Known deviations, disclosed in thesis §6.2. They were not rebuilt away, because that would break comparability with the reported results:**

1. Six legacy macro columns of the test-scored model use same-day US closes.
2. The explanation fact sheets include session-t foreign flow.
3. The 15:00 close is treated as known at 14:45.
4. The regression scale c was 4.59 on the two earlier table versions, computed on the full table including test rows. The final version uses 4.34 from training rows only.
5. A calibration class-naming bug labelled the lag class as FLAT in the first explainer test run and in three live sessions. The explainer was re-run once (97.3% → 97.4%); the forecaster AUC was unaffected.
6. Before the freeze, the test region was read once for a descriptive check of a legal-news hypothesis. It chose no model.
7. 1,061 of 1,121 financial-statement publication dates rest on a two-vendor consensus, not on the PDFs.
8. 25 of 66 checked annual-report governance facts are wrong. The data has no external audit.
9. The universe has no delisted stock, so survivorship bias is only partly reduced.
10. The validation score informed several design decisions, and 56 logged comparisons plus 504 neural-grid runs were tried.

Any future strict point-in-time rebuild must be versioned separately and must not overwrite these frozen artifacts.

## Repository structure

```text
data_pipeline/   collection and processing: finstar/ (OHLCV, macro), intraday/ (14:45 snapshot), news/, bctc/,
                 bctn_esg/, Script_auto_crawl/, ground_truth/ (fact modules, C1-C7 checker), package_v4/ (labels, table)
model/
  finstar_train/ shared code: data access, splits, forbidden columns, metrics, prompt, checkpoints
  t1/            approach 1: multi-task Transformer (train, predict, explanation scoring, one-time test scoring)
  experiments/   approach 2 forecaster (laptop_head1_xs: walk-forward MHQc, train_final), ablation, extra data tests
  h2/            approach 2 text-only explainer training/generation
  head1/, data_v4/, exp_text_v2/, FinSTAR_data_v4/   time-series baselines (LSTM, GRU, TCN, PatchTST, iTransformer)
  live/          nightly live chain (features, calibration, forecast, explanation)
  live_benchmark/ protocol, sealing, scoring, sealed predictions (30 sessions), ledger, score snapshot
  demo/          offline fixture for main.py
  tests/         unit and regression tests
  weights/       released checkpoints + SHA256SUMS
results/         frozen result files for thesis Chapter 5 (+ MANIFEST.tsv)
tools/           verify_weights.py, verify_ledger.py (read-only checks)
research/relation_graph/  point-in-time relation graph of the 48 stocks (thesis Ch3, Ch5); not used by the released models
report/          final thesis (LaTeX sources, FinSTAR_Thesis.pdf; build with thesis/build.bat or tectonic) and defense slides
main.py          offline demo entry point
```

The website (FastAPI backend, React + Vite + TypeScript frontend) is not in this branch. Its public source is the [`Web` branch of this repository, folder `UI_UX`](https://github.com/Lilkremxxxx/Capstone_Project_FPT/tree/Web/UI_UX) (`BE` = FastAPI, `FE` = React). A copy is also in this repository's history at tag `backup/main-before-submission` under `05_web/`, and in the companion repository Finstar_Capstone_Detailed (private, available on request).

## Installation

Requirements: Python 3.11 (tested with 3.11.17 on Windows 11). The CPU part needs no GPU, database or network after installation.

```bash
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt                    # LightGBM, pandas, pyarrow, scikit-learn, scipy, pytest
```

The LLM parts need an NVIDIA GPU (≥ 8 GB for inference) and `pip install -r requirements-head2.txt`, after installing the CUDA build of PyTorch. The team used torch 2.11.0+cu128, transformers 5.17.0, peft 0.21.2 and Unsloth 2026.10.6. See [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

## Offline demo (CPU, no data access needed)

```bash
python main.py            # check, predict, explain, score
python main.py test       # unit tests (tests needing the restricted table are skipped)
```

| Step | What it does | Mode printed |
|---|---|---|
| `check` | Verifies the installed libraries, the explainer LoRA hash and the fixture | — |
| `predict --session 2026-10-30` | Runs the released MHQc_live boosters on the derived-feature fixture of 22/10–30/10/2026. Ranks within the 47-stock live universe (ITA dropped) and checks that the forecast covers exactly the 47 stocks and matches the sealed file in label and all three probabilities (the 22–26/10 files are read with the FLAT/DOWN names swapped, PROTOCOL §8) | **actual model inference** |
| `explain --ticker FPT` | Prints the sealed explanation | **cached historical replay**, nothing generated |
| `explain --generate` | Generates with the released explainer (GPU) | **new generation** |
| `score` | Prints the 26/11/2026 score snapshot | **frozen snapshot** |

No default command reads test rows. The fixture is real derived data for 7 sessions, not synthetic.

## Released-model inference

```bash
python tools/verify_weights.py --load-lm                       # all released models load (GPU recommended)
# Multi-task Transformer on validation rows (needs the restricted table, FINSTAR_PARQUET, and a GPU):
python model/t1/predict_t1.py --ckpt-dir t1_v4_run1 --gen-val 0
# Test rows only under the frozen protocol:
FINSTAR_D3=1 python model/t1/predict_t1.py --ckpt-dir t1_v4_run1 --include-test
```

`--ckpt-dir` accepts a released name or a path. It checks the required files, the base-model consistency and `SHA256SUMS`, and writes outputs to `runs/t1/released_<name>`, never into `model/weights`. The historical `--run <name>` form (local `runs/t1/<name>`) is unchanged.

## Reproduction

[REPRODUCIBILITY.md](REPRODUCIBILITY.md) separates three levels:

1. Checks that run from this repository alone.
2. Reproducing historical scores from authorized data.
3. Retraining.

It also lists the exact commands, versions, seeds and expected outputs, and states which workflows were verified for this release.

## Limitations

- **Scope:** 48 stocks, 2020–2026, a five-session relative label, Qwen2.5-1.5B with a limited tuning budget.
- **Forecasting:** no approach shows test-set skill. The multi-task Transformer trails LightGBM, and training was unstable (2 of 5 scored fixed-band runs collapsed).
- **Test coverage:** MHQc_live and the deployed explainer step 1872 have no test score.
- **Metrics:** the primary AUC excludes the 26.5% FLAT rows. Development, test and live use different metrics.
- **Explanations:** C1–C7 do not test the soundness of the argument. 63.7% of test explanations argue for a label other than the realised one. Counter-scenario acknowledgement fails for about one in eight beat samples (C7 87.6%).
- **Live benchmark:** short. The first two FinSTAR sessions were back-filled. In the thesis period the Gemini agent could read news after the 14:15 cut-off, so its numbers are an upper bound. A same-cut-off Gemini variant (`gemini_close`) started on 17/11/2026, after the thesis snapshot.
- **Data:** see the deviations above and [DATA_ACCESS.md](DATA_ACCESS.md).

## License and third-party restrictions

- **Code:** Apache License 2.0 ([LICENSE](LICENSE)).
- **Base model:** Qwen2.5-1.5B (`unsloth/Qwen2.5-1.5B`, a re-upload of `Qwen/Qwen2.5-1.5B`) is Apache-2.0 according to its model card. The LoRA adapters are derivative weights of it.
- **Data:** vendor price data (Vietcap, SSI, DNSE), news articles, company financial statements and annual reports belong to their owners. They are **not** covered by this license and are not redistributed. Data obtained through the `vnstock` library (Community edition) is for research and education only.
