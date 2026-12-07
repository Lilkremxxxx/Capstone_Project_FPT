# Submission audit: branch `main`

- **Date:** 6 December 2026
- **Scope:** the `main` branch of `Capstone_Project_FPT` (identical tree to the audited `code` branch), checked against the final thesis (`main.pdf`, 54 pages, built 05/12/2026 16:56 from the current LaTeX sources) and the defense slides (`FinSTAR_Final_Slide.pptx`, 38 slides).
- **Baseline:** commit `90a4c9a`.
- **Changes:** pushed with the authors' approval on 6 December 2026, without force. `main` received a new commit on top of the previous `main` (`69e8c68`, kept as tag `backup/main-before-submission`); the release commit is tagged `v1.0-submission` (`74fed0b`).
- **Verified remote commit:** `origin/main` = `42f0d296363f93b37d279d48e4862594a71e18da` (see §9). This audit file itself is updated in the commit that follows it.

## 1. Findings

Severity: **P0** blocks submission; **P1** is an important reproducibility or documentation problem; **P2** is optional. Each finding is either a **Confirmed** defect or an **Unverified** risk.

| ID | Sev. | Status | Finding | Resolution |
|---|---|---|---|---|
| F1 | P0 | Confirmed | `predict_t1.py` only loaded `runs/t1/<run>`, which is git-ignored. The released checkpoints in `model/weights/` could not be used | Fixed: `--ckpt-dir`, validation, hashes (§2) |
| F2 | P0 | Confirmed | `model/live/calibrate.py` pointed to a non-existent `model/26_10_2026_Data_method/eval_mhqc`. Its default output `model/models/MHQc_live/calib.json` was a hazard: "fixing" it to `weights/` would overwrite the frozen calibration | Fixed: correct path; refit output goes to `FINSTAR_CALIB_OUT` (default `runs/`) and never to `model/weights` |
| F3 | P0 | Confirmed | Machine-specific paths broke entry points: `score_t1_test_once.py` (`New_method_training/…`, `Seperate_task/…`), `run_h2_day.ps1` (user profile path, hard-coded Git Bash), `build_live_features.py`, `neural_v4.py` | Fixed: environment variables with clear errors; repo-relative defaults (§2) |
| F4 | P0 | Confirmed | `model/live_benchmark/PROTOCOL.md`, the sealed predictions, the ledger and the scores were missing, although the code, thesis and README refer to them. The live benchmark could not be audited | Added: 30 sealed sessions, `ledger.jsonl`, `predictions_void/`, `scores/`, `PROTOCOL.md`; all 150 hashes verified |
| F5 | P0 | Confirmed | No offline demo on this branch | Added `main.py` + `model/demo/` (real derived fixture). Verified in a clean environment |
| F6 | P1 | Confirmed | `pytest tests` crashed during collection on a CPU-only install: `test_t1_model.py` and `test_h2.py` import torch at module level | Fixed: `pytest.importorskip` |
| F7 | P1 | Confirmed | The live benchmark scripts on this branch predated the scripts that sealed the sessions after 16/11 (end-of-session Gemini protocol, back-fill sealing, Claude agent, probes) | Aligned with the runner versions; protocol unchanged (§2) |
| F8 | P1 | Confirmed | `score.py` does not check files against the ledger. No independent integrity check existed | Added read-only `tools/verify_ledger.py` (§4) |
| F9 | P1 | Confirmed | No hash list for the T1 checkpoints. No released-weights check | Added `model/weights/SHA256SUMS` (recorded 06/12/2026, not a historical seal) and `tools/verify_weights.py` |
| F10 | P1 | Confirmed | Only the `v4_1` table manifest was in the repository; the final models use `v4_4` | Added `ready_to_train_v4_4.manifest.json` (hashes and counts, no rows) |
| F11 | P1 | Confirmed | No `results/` artifacts for the thesis tables | Added 50 authentic result files with `MANIFEST.tsv` (§5) |
| F12 | P1 | Confirmed | The README did not separate the research model from the deployed model, the historical MHQc test score from the untested MHQc_live, or the step-800 explainer from step 1872. It also lacked the §6.2 exceptions | README rewritten; REPRODUCIBILITY.md and DATA_ACCESS.md added |
| F13 | P1 | Confirmed | Defense slide 31 mixes snapshots (§6) | Documented. The slides are not modified |
| F14 | P1 | Confirmed | The live `score.py` failed from 26/11/2026: an empty system file (Gemini 0/47) gave object-typed probability columns and `np.log` failed | Fixed with the authors' approval (2026-12-06), on the data server and here: two `to_numpy(dtype=float)` casts, no scoring rule changed. Rescored: 26 sessions, saved as a separate post-thesis snapshot |
| F15 | P2 | Confirmed | Historical ground-truth scripts `17_*`–`21_*` and some docstrings still assume the original workspace (`Training_model/`, `New_method_training/` as siblings). Data-server deployment files keep production paths | Documented in DATA_ACCESS/REPRODUCIBILITY; production paths made overridable rather than replaced |
| F16 | P2 | Confirmed | `model/weights/q15b_ck1872/config.json` records a local Windows path in `"preds"` | Left unchanged (frozen training record; not a secret) |
| F17 | P2 | Confirmed | Released T1 seeds had never been re-run from `model/weights` | Done: full validation inference of seeds 0–2 reproduces the frozen validation AUC/MCC exactly (§3) |
| F18 | P1 | Confirmed | Secret scan of all 285 commits on 14 branches with 12 credential patterns. All hits are templates or test fixtures except one: an older commit in the history of `main`/`source` contains a database connection string with an embedded password for the team database (private network address) | The file is not in the released tree. The authors were told privately; they should check that credential and rotate it if it is still in use. History is not rewritten |

## 2. Files changed (code)

| File | Change | Reason |
|---|---|---|
| `model/t1/predict_t1.py` | `--ckpt-dir`, `--out-dir`, `--include-test`. Released checkpoints run validation only unless `--include-test` and `FINSTAR_D3=1`. Outputs never go to the checkpoint directory. `--run` behaviour unchanged | F1, frozen protocol |
| `model/finstar_train/checkpoints.py` (new) | Resolve a released name or path; check required files, Git LFS pointers, base model vs config, and `SHA256SUMS` | F1, F9 |
| `model/live/calibrate.py` | Correct `eval_mhqc` path; output via `FINSTAR_CALIB_OUT`; clear error when inputs are missing | F2 |
| `model/t1/score_t1_test_once.py` | Requires `FINSTAR_D3=1`, `FINSTAR_PARQUET`, `FINSTAR_LABEL_TABLE`, `FINSTAR_MHQC_FTEST`; scoring logic unchanged | F3; prevents accidental test scoring |
| `model/live/build_live_features.py`, `model/head1/neural_v4.py` | Env-var paths with explicit errors; production defaults kept | F3 |
| `model/live/run_h2_day.ps1`, `run_daily.ps1`, `run_h2_cron.ps1` | Repo-relative `h2_facts` default, auto-detected bash, overridable server paths (`FINSTAR_REMOTE_*`, `LB_REMOTE_RUNNER`) | F3 |
| `model/live_benchmark/*.py, *.sh, prompts/` | Aligned with the runner versions that sealed the sessions (personal paths removed earlier) | F7 |
| `model/tests/test_t1_model.py`, `test_h2.py` | `importorskip` for torch/transformers | F6 |
| `main.py` | Offline demo; each step prints its mode (actual inference / cached replay / frozen snapshot) | F5 |
| `tools/verify_weights.py`, `tools/verify_ledger.py` (new) | Read-only checks | F8, F9 |
| `model/tests/test_checkpoints.py`, `test_verify_ledger.py`, `test_live_fixture.py` (new) | Regression tests for the fixes | §16 of the brief |
| `.gitattributes` | `-text` for weights, demo fixture, sealed predictions, ledger, results | Byte-for-byte integrity under `core.autocrlf` |

Artifacts added without modification:

- `model/live_benchmark/{predictions, predictions_void, ledger.jsonl, scores, docs, PROTOCOL.md, BAO_CAO_TONG_HOP.md}`
- `model/demo/`
- `results/`
- `data_pipeline/package_v4/ready_to_train_v4_4.manifest.json`

Documentation added or rewritten: `README.md`, `REPRODUCIBILITY.md`, `DATA_ACCESS.md`, `.env.example`, `results/README.md`, this file.

Not changed:

- weights, manifests, sealed predictions, ledger and result files (all hashes verified);
- the thesis and the slides;
- the scoring protocol.

## 3. Validation actually run

| Check | Environment | Result |
|---|---|---|
| `pip install -r requirements.txt` | fresh clone of `code`, new venv, Python 3.11.17, Windows 11, CPU | exit 0 |
| `python tools/verify_weights.py` | same | ALL OK (heads.pt skipped, no torch) |
| `python tools/verify_weights.py --load-lm` | training PC, RTX 5060 Ti, torch 2.11.0+cu128 | ALL OK. 46/46 sums; 25/25 boosters; LoRA hash; 4 LoRAs load on `unsloth/Qwen2.5-1.5B`; heads.pt 5,261,060 params × 3 |
| `python tools/verify_ledger.py` | clean venv | 30 sessions, 150 files, **0 failures**; 5 LATE back-fills listed; 11 warnings (Gemini empty in 10 sessions, no FinSTAR file on 26/11) |
| `python main.py` | clean venv | check OK; **predict: 47/47 match the sealed 30/10 forecast (label and probability)**; replay and score OK |
| `pytest tests` (model/) | clean venv | **37 passed, 12 skipped**. 3 skips: no torch/transformers. 9 skips: restricted table |
| `pytest tests` | training PC, LLM stack, no table | 47 passed, 9 skipped |
| `pytest tests` with `FINSTAR_PARQUET=finstar_train_table_v4_1.parquet` | training PC | **56 passed, 0 skipped**: split sizes, label map, manifest sha256, leakage guard and decision-token tests included |
| `predict_t1.py --ckpt-dir t1_v4_run1 --limit 64 --gen-val 0` | training PC, GPU | 5 files sha256-checked; 64 validation rows only; finite, non-negative probabilities summing to 1 |
| `predict_t1.py --ckpt-dir {t1_v4_run1,_s1,_s2} --gen-val 0` on `table_v4` | training PC, GPU | **validation AUC 0.45660 / 0.52763 / 0.48117, MCC −0.03193 / 0.00000 / 0.01476: identical to the frozen `T1_TEST_ONCE.csv`**; 0 test rows |
| `score.py` after the dtype fix | data server | 26 sessions scored; separate post-thesis snapshot; sealed files untouched |
| `predict_t1.py --help`, bad `--ckpt-dir`, `--include-test` without `FINSTAR_D3`, missing `--run` | training PC | actionable error messages |
| Python AST parse of every changed `.py`; PowerShell parser on every changed `.ps1` | training PC | OK |
| Git history secret scan, all 285 commits | training PC | see F18 |

Not run:

- full training;
- any test-split scoring;
- web backend/frontend (not on this branch);
- the data pipeline (needs PostgreSQL and vendor access).

## 4. Benchmark integrity

`seal.py` writes `{session, sealed_at, files: {name: sha256}}` lines and refuses to re-seal a session. `seal_backfill.py` adds a line that keeps the earlier hashes. `lib.ledger()` keeps the latest line per session and drops voided sessions. `score.py` reads the prediction files directly and does **not** compare them with the ledger.

`tools/verify_ledger.py` is read-only. It checks:

- session identity and ledger membership;
- file hashes and lineage: back-fills keep the earlier hashes, voids point to `predictions_void/`;
- each file's first sealing time against the protocol deadline (09:00 of the next weekday);
- the schema: unique tickers, the 47-stock universe, labels, and probabilities that are finite, non-negative and sum to 1.

`--strict` also fails on late or incomplete files.

The ledger is held by the same team that wrote the predictions. A match proves the files are unchanged since the ledger line was written, not when they first existed. External evidence (the runner's git history and the copies made on the data server at sealing time) is not part of this repository.

## 5. Thesis-to-code traceability

| Thesis | Data / manifest | Code | Checkpoint | Result artifact |
|---|---|---|---|---|
| §3.1–3.2 sources, point-in-time joins | DB (restricted) | `data_pipeline/finstar`, `intraday`, `news`, `bctc`, `bctn_esg`, `Script_auto_crawl` | — | `data_pipeline/*/docs` |
| §3.3.1 relative label (k = 0.271, σ60, 5 sessions) | `ready_to_train_v4_4.manifest.json` (`labels`) | `data_pipeline/package_v4/code_v4/build_labels_v4.py` | — | — |
| §3.3.2 facts, selector, C1–C7, E3 | ground truth (restricted) | `data_pipeline/ground_truth/h2_facts/scripts/v7_feat_*.py`, `08_selector.py`, `12_l2_audit.py`, `model/live/gen_live_h2.py` | — | — |
| §3.4–3.5 table, splits, inner split, forbidden columns | v4_4 manifest (79,676 × 127) | `package_v4.py`, `model/finstar_train/data.py`, `tests/test_leakage_guard.py` | — | — |
| §4.2 multi-task Transformer | table_v4 / v4_1 | `model/t1/model_t1.py`, `train_t1.py`, `predict_t1.py`, `finstar_train/{text,heads}.py` | `weights/t1_v4_run1{,_s1,_s2}` | `results/table_5_1_*`, `table_5_2_*` |
| §4.3 text-only explainer | v4_4 | `model/h2/train_h2.py`, `model/t1/eval_head2.py` | `weights/q15b_ck1872` (step 800: not released) | `results/table_5_4_*` |
| §4.4 LightGBM MHQc / MHQc_live, calibration | v4_4 + tokens | `model/experiments/laptop_head1_xs/run_rolling.py`, `train_final.py`, `model/live/{head1_model,calibrate,predict_live}.py` | `weights/MHQc_live` | `results/table_5_5_*` |
| §4.6 protocol, block bootstrap | — | `model/finstar_train/metrics.py`, `results/protocol/FROZEN.md` | — | — |
| §4.7 live chain, sealing | — | `model/live/*`, `model/live_benchmark/{seal,score,lib}.py` | — | `model/live_benchmark/{predictions,ledger.jsonl}` |
| §5.2 Tables 5.1–5.3 | — | `t1/score_t1_test_once.py`, `head1/{neural_v4,lgbm_v4,compare_v4}.py` | as above | `results/table_5_1..5_3` |
| §5.3 Table 5.4 | — | `t1/eval_head2.py` | step 800 (not released), step 1872 | `results/table_5_4_explanations` |
| §5.4 Tables 5.5–5.6, leakage demonstration | — | `experiments/ablation/run_ablation.py` | — | `results/table_5_5..5_6`, `random_vs_chronological_split` |
| §5.5 Table 5.7, public data | — | `live_benchmark/score.py`; public-data scripts (on the team laptop, not in the repository) | — | `results/table_5_7_live_benchmark`, `public_data` |

## 6. Report versus slides

1. **Slide 31 (live benchmark):** FinSTAR's numbers come from the 19-session snapshot (26/11/2026: acc 34.9%, log-loss 1.098, Δ vs Gemini +0.007 [−0.066, +0.082]). Every Gemini number is the 13-session thesis value (35.8%, 1.145, 12 sessions). The slide therefore compares different windows, and it states a positive Δ while showing 34.9% < 35.8%. The Δ is computed on paired sessions only (the 12 Gemini sessions), so it is not inconsistent with the two accuracies, but the slide does not explain this. The slide also drops the thesis warning that the session-level interval is too narrow. **Proposed correction:** show the 13-session thesis table (Table 5.7), or label the column "19 sessions, Gemini 12 paired sessions" and add the interval caveat.
2. **Slides 34 and 36** say "19 sessions"; thesis §6.2 says 13. Proposed: "13 scored sessions in the thesis; 19 as of 26/11/2026".
3. **Slide 35 (CSI300):** "0.559 (vs 0.52 Vietnamese)" compares the CSI300 AUC with the Vietnamese **test** AUC. The thesis's "also 0.559" refers to the Vietnamese **development** AUC. The slide also says "UP/DOWN", whereas the thesis uses beat/lag, and it presents the post hoc union as "worked best". Proposed: "CSI300 AUC 0.559, same as the Vietnamese development AUC; union gain is post hoc".
4. **Slide 25:** the title calls LightGBM a "time series model", and its speaker notes are copied from slide 17.
5. **Slide 30:** "0,881" uses a decimal comma.
6. **Content on slides but not in the compiled thesis:**
   - 97.7% vendor price agreement and the 2023 volume break (slide 8);
   - ESG flags 160 → 63 (slide 9);
   - "57 indicators", "GELU" (slide 19);
   - 14:30 auction start (slide 10);
   - "Gemini to 13/11" and the website URL (slide 33);
   - "8 GB RTX 4060" for the explainer (slide 29).
7. **Slide 12:** "489 not used" (79,676 − 79,187, whole table) against §3.3.2's 421 (train + validation only). Both are right for their scope.
8. **Thesis limitations absent from the slides:**
   - the class-naming bug;
   - the earlier test read;
   - the full-table scale c = 4.59;
   - the block-length caveat;
   - the failed stock-identity removal step;
   - survivorship bias;
   - the FPT consolidation error (96 test and 10 live fact sheets);
   - unscored live explanations.

**For the thesis authors to resolve:**

- The thesis does not describe the same-cut-off Gemini variant (`gemini_close`, from 17/11/2026), and it is not in the 13-session snapshot.
- The thesis prints no base-model revision, software versions or table hash. This repository records them.

## 7. Unverified claims and unavailable artifacts

- Some Table 5.2 rows exist only in hand-written logs:
  - fold MCCs −0.011 / 0.069 / 0.070;
  - the collapsed μ = 0 AUC of 0.538;
  - "stopped at 65%".
- Two Table 5.2 values come from machine logs that are not distributed because they contain local paths.
- Several Table 5.4 values exist only in hand-written reports: the counter-scenario C7 figures (87.6% and 91.4%) and the timing of 2.17 s/sample.
- "504 runs" is 324 + 180; no single file states it.
- Qlib's "0.050 measured / 0.047 published" is only in a hand-written log.
- The public-data and XGBoost scripts ran on the team laptop and are not in this repository; only their outputs are.
- Per-sample prediction parquets and all raw data are restricted ([DATA_ACCESS.md](DATA_ACCESS.md)).

## 8. Remaining blockers and decisions for the authors

1. **Push and tag.** Done (see the header). Tag `v1.0-submission` stays on the release commit `74fed0b`; later commits only update documentation.
2. **Data request contact.** Requests go to the authors or through the supervisor (no public address, by the authors' choice).
3. **Slide corrections.** Optional; listed in §6.
4. **`.env.example`.** It exists here because the brief requires it. It holds placeholders only.

## 9. Final verification of the remote `main` branch

Fresh clone of `https://github.com/Lilkremxxxx/Capstone_Project_FPT.git`, branch `main`, at `42f0d296363f93b37d279d48e4862594a71e18da` (646 files), new venv from Python 3.11.17 on Windows 11, `pip install -r requirements.txt` only (exit 0):

| Command | Result |
|---|---|
| `python tools/verify_weights.py` | ALL OK: SHA256SUMS 46/46; MHQc_live 25/25 boosters with the manifest feature order; explainer LoRA = recorded hash; T1 layouts OK (heads.pt not opened: no torch) |
| `python tools/verify_ledger.py` | OK: 30 sessions, 150 sealed files, 0 failures; the documented late back-fills and empty Gemini files are listed |
| `python main.py` | check OK; predict: 47/47 match the sealed 30/10/2026 forecast in label and probability; replay and snapshot OK |
| `python main.py test` | 37 passed, 10 skipped (torch/transformers tests excluded on a CPU install; 9 skipped for the restricted table) |

Content present: `data_pipeline/`, `model/` (46 weight files + `SHA256SUMS`), `results/` (57 artifacts + README + manifest), `model/live_benchmark/` (30 sealed sessions, 37-line ledger), `model/demo/` (4 fixture files), `tools/`, `main.py`, README, REPRODUCIBILITY, DATA_ACCESS, `.env.example`, LICENSE. All relative links in the five documents resolve.

**Website source (FastAPI + React):** not in `main`. Public: branch `Web`, folder `UI_UX` (https://github.com/Lilkremxxxx/Capstone_Project_FPT/tree/Web/UI_UX). Also at tag `backup/main-before-submission` (`05_web/`) and in the private companion repository `Finstar_Capstone_Detailed`.

**Exposed database credential (F18), status on 6 December 2026:** it is absent from the tip of every remote branch (`main`, `code`, `Bang`, `Tuan`, `Web`, `crawl_bctc`, `dataset`, `news`) and from `v1.0-submission`. It remains in older commits and at the tip of `backup/main-before-submission`. Whether the live database still accepts it could not be checked without reading the server credentials; rotating it is the remaining action for the authors.

## 10. Final patch (on top of `e81738f`)

| Change | Check |
|---|---|
| README: public `Web/UI_UX` link; architecture diagram says MHQc_live; point-in-time rule links to the known deviations; sealing claim names the back-fills; the 421 excluded rows are checker failures, templates and token-budget overflows (thesis §3) | links resolve |
| `predict_t1.py`: refuses an output directory inside `model/weights` or inside the checkpoint it reads (`checkpoints.check_out_dir`) | new test `test_outputs_never_go_into_frozen_dirs`; `--out-dir weights/t1_v4_run1` and `--out-dir weights/new` exit before loading the model; `model/weights` unchanged |
| `main.py predict`: checks the ticker set equals the 47-stock universe and the sealed file, and compares the label and all three probabilities; sessions 22, 23, 26/10 map the swapped FLAT/DOWN names (PROTOCOL §8) | `main.py predict` 47/47 on all five fixture sessions 22, 23, 26, 27, 30/10; `test_checkpoints.py` + `test_live_fixture.py` 16 passed; full suite with torch on the training PC 48 passed, 9 skipped (restricted table absent) |

No weights, predictions, ledgers, manifests or results changed. **Open action for the authors:** confirm that the historical database credential (F18) has been rotated or revoked.

## 11. Report added (7 December 2026)

`report/` was added on top of `f3d96d5`: the final thesis LaTeX sources with `FinSTAR_Thesis.pdf` (54 pages; rebuilt from this folder with Tectonic 0.15.0, also 54 pages) and the defense slides. Code, weights, results and ledgers are unchanged, so §9 and §10 still apply. From this commit, `main` differs from the `code` branch only by `report/` and this note.

## 12. Relation-graph code and readability pass (7 December 2026)

- `research/relation_graph/` adds the code and frozen outputs behind the "Relation graph" paragraphs of thesis Ch3 and Ch5 (see its README). The released models do not use it. Raw OCR text, LLM request/response files and news titles are left out per `DATA_ACCESS.md`.
- Readability pass, no behaviour change intended: 98 one-line expressions that mixed a list/set/dict/generator comprehension with `a if c else b` were rewritten as explicit `if`/`else` and `for` statements, in 69 files across `data_pipeline/`, `model/`, `tools/` and `research/`. One site inside a `lambda` (`data_pipeline/ground_truth/h2_facts/scripts/extend_skeleton.py`) was left as it is.
- Re-run after the pass, same results as before it: `python main.py test` (48 passed, 9 skipped), `python main.py` (47/47 match the sealed 30/10/2026 file, label and three probabilities), `tools/verify_weights.py` (ALL OK), `tools/verify_ledger.py` (output identical to the previous code: 30 sessions, 150 sealed files, 0 failures), `data_pipeline/finstar/ohlcv/tests`, `data_pipeline/finstar/macro/tests` and `data_pipeline/Script_auto_crawl/tests` (same pass/skip counts and the same 4 failures as before the pass: `statsmodels` missing and 3 crawl tests that already failed). Scripts that need restricted data were checked by compiling and code review only.
- No weights, predictions, ledgers, manifests or result files changed.

## 13. Second readability pass: model code (7 December 2026)

- Scope: `model/` (except `model/tests/`, which is the check), `main.py`, `tools/`, plus the two `data_pipeline/package_v4` files that are byte copies of model files (they stay identical). Dense statements were split into named steps and explicit loops: comprehensions whose element calls a function, and statements that chain several calls with indexing or arithmetic (for example `NumEncoder.forward` in `model/t1/model_t1.py`). A static scan flagged 347 such statements; 72 remain on purpose (a single step the scan flags only by syntax, a `lambda`, or text formatting for printing). `data_pipeline/` and `research/` were not part of this pass.
- No behaviour change intended. Checks, all old (HEAD `b252c98`) against new on the same inputs:
  - bit-identical state_dict (keys, order, values), outputs and gradients for T1 on a tiny Qwen2 (with and without the feature token), `make_batch`, `NumEncoder`, all 7 numeric encoders in both encoder packages, `AttentionPool`, `Head1`, and `finstar_train.metrics` (point, daily, bootstrap);
  - `python main.py`: 47/47 match the sealed 30/10/2026 file; the regenerated forecast file differs from the old code's only in `started_at`;
  - `tools/verify_ledger.py` and `tools/verify_weights.py`: output identical to the old code;
  - `python main.py test`: 48 passed, 9 skipped;
  - live benchmark: `seal.py`/`seal_backfill.py` rebuild the 30 seal and 5 back-fill ledger lines byte for byte; `score.py`, `report.py`, `publish_db.py`, `explain_shap.py` give the same outputs on the sealed files.
  Training scripts (`train_t1.py`, `train_h2.py`, `neural_v4.py`, `model/experiments/*`) need restricted data or a GPU and were checked by compiling and code review only.
- No weights, predictions, ledgers, manifests or result files changed.

## Verdict

**READY WITH DOCUMENTED LIMITATIONS.**

The offline demo, the weight and ledger checks and the test suite pass in a clean environment. The released checkpoints load, and a released-checkpoint inference run works. Every thesis table is backed by a frozen artifact or explicitly labelled as partial.

The remaining limits:

- restricted data;
- partial, hand-logged rows;
- slide discrepancies;
- no test-set forecasting skill, which is a research finding, not a repository defect.

All are documented above.
