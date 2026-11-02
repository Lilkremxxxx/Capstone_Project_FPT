# h2_facts: head-2 fact sheets for live sessions

`fact_sheet_vi` (the text input of head 2: `"{fact_sheet_vi}\n<|box_start|>Kịch bản: {kich_ban}\n"`) for live
sessions from 22/10/2026 on. It reruns the rule-based ground-truth fact chain (layer 1 + selector, GT v12). No LLM, no
GPU, no layer 2. The DB is read with SELECT only.

## Daily run (one command)

```bash
cd ~/FPT_Capstone/New_method_training/Seperate_task/b2/h2_facts
./build_day.sh 2026-10-27        # session t; run after the DB has t's ohlcv/features/macro (e.g. 21:00)
```

- Output: `live/fact_sheets_YYYYMMDD.parquet` (47 rows: ticker, date, sample_id `TICKER_YYYYMMDD`, fact_sheet_vi, selected_facts_json; the last column was added 27/10 for the C7 check, so files from before that lack it).
  `live_fact_sheets.parquet` is rebuilt as all sealed days together.
- A sealed day is never rewritten. `FORCE=1 ./build_day.sh D` rebuilds day D (a rebuild of 26/10 gave identical text).
- If the DB is missing t's rows (fewer than 47 in ohlcv_daily / features_daily / features_explain, or no macro_daily
  row), the script stops with exit code 2 and writes nothing.
- A skipped day is not filled in automatically. To fill it: `GT_SNAPSHOT=snapshot_ext GT_WORK=work_ext PYTHONPATH=.
  python scripts/build_fact_sheets.py --seal <last day> --seal-from <skipped day>`, run from `scripts/` after a build.
- Time: about 7 min on the minipc (chain about 6 min). Log: `logs/build_<D>.log`. Python: `~/FPT_Capstone/.venv/bin/python`
  (pandas 2.3.3). Override it with `PY=...`.

## What build_day.sh does

1. `scripts/extend_snapshot.py --until D`: builds `data/snapshot_ext/` = `Data_GroundTruth/data/snapshot_20261021_news_v2_3`
   (the V2.3 snapshot of GT v8–v12; its rows are kept unchanged) plus the DB rows it lacks:
   - `finstar.ohlcv_daily`, `features_daily`, `features_explain`, `macro_daily`: rows with date ≤ D.
   - News articles: `news.news_articles_input_v2_4` plus `news_articles_daily` and `news_articles_live`, deduplicated by
     article_id. The train-ready filter is `is_useful & is_company_subject & is_quality_approved &
     ~is_suspected_intraday_lookahead`. Only articles published at or before D 14:15 (Asia/Ho_Chi_Minh) are kept.
   - Context news: same sources with the V2.4 `context_table` filter.
   - Media attention: `news_media_attention_v2_4`, then `_daily`, then `_live` (first source wins).
   - Before appending, it checks that the DB→parquet conversion reproduces rows the base snapshot already has.
2. `scripts/extend_skeleton.py --until D`: builds `data/work_ext/skeleton.parquet` = the 79,676 base rows
   (`work_news_v2_3/skeleton.parquet`, v3 labels; this is what GT v8–v12 facts were built on) plus 47 tickers × every
   session from 17/09/2026 to D. All added rows have split `live`, and ITA is left out as in the base. Added rows:
   - BCTC fields and v5 text are carried forward from the ticker's 16/09 row. `bctc_age_days` is recomputed.
   - `excess_return_5d` comes from `finstar.labels` only when its label_end_date ≤ D. It is used only by
     past-precedent facts, which use an event from e+6 on.
   - The gap sessions 17/09–21/10 are included so that precedents and history have no hole.
3. `run_chain.sh` runs `02_tech_bctc → v6_news → v6_esg → v7_esg_quality → ref_sbv_policy_rates → v7_feat_bctc →
   v7_feat_ohlcv → v7_feat_market → v7_feat_news → v7_feat_sector → v7_feat_esg → v7_memory → 06_layer1 →
   patch_v11_v12 → 21_risk_facts (gt_v11) → 08_selector (gt_v11)`.
   It uses `GT_SNAPSHOT=snapshot_ext GT_WORK=work_ext`, so every path resolves inside `h2_facts/data/`.
4. `scripts/build_fact_sheets.py --seal D`: builds the request items of `16_l2_rerun_prep.request` (lens, direction,
   phrase + `interpretations.interpret` clause) and formats them with `17_build_final.fact_sheet`.
5. `scripts/acceptance.py --quick`: drift check. The old samples must still equal `ready_to_train_v4_4.parquet`.

## Script copies and changes (originals untouched)

`scripts/` holds copies of `Data_GroundTruth/scripts/*.py`, plus `code_v4/gt_v11/{08_selector,21_risk_facts}.py` and
`code_v4/gt_v12/common.py`. The module fixes of GT v11/v12 (`gt_v11/v7_feat_market.py`, `gt_v12/{06_layer1,v7_feat_sector}.py`)
are **not** used. GT v11/v12 did not rerun layer 1: they patched `facts_all_json` after the fact (23/27_gt_v1x_work.py)
and kept `sal_pct`. `patch_v11_v12.py` applies the same patches, so the train salience pools stay the same. The originals
are kept in `scripts/orig_v11_v12/` for reference. Edits made to the copies:

- `21_risk_facts.py`: `EVENTS` points to `~/FPT_Capstone/Data_Folder/Data_News/v2/process/phase_8_official_risk_events/events_hose.parquet`.
- `v6_esg.py`: the overlap assert with `esg_daily_asof_strict_v32` is `>= 75296` instead of `== 75296`, because live rows
  up to 07/10 add overlap. The added rows are still checked cell by cell.
- `v7_feat_news.py`: `main` computes old samples and live samples in two passes. Ties between catalysts in the
  precedent facts are broken by an unstable sort over all samples. Without the split, 15 old fact sheets (0.019%)
  flipped between two equal catalysts.

## Acceptance (26/10/2026, `acceptance_baseline.json`)

Old samples compared with `ready_to_train_v4_4.parquet`:

| | n | fact_sheet_vi | l2_input_json | selected_facts_json | facts_all_json |
|---|---|---|---|---|---|
| all | 79,676 | **100%** | 100% | 99.92% | 94.41% |
| val | 5,358 | 100% | 100% | 99.93% | 91.81% |
| test | 13,959 | 100% | 100% | 99.90% | 90.16% |
| 2026-08-01..09-16 | 1,410 | 100% | 100% | 100% | 88.87% |

- **facts_all_json** differences are only `source_span` (the article id) of `hist_last_*` news facts. Same-day
  articles tie in an unstable sort, and the phrase text is the same. The other differences are 4 rows of
  floor_hit/ceiling_hit, which also appear in a control rerun on the original snapshot.
- **Frozen percentiles**: the multiset of (metric, `sal_pct`) per sample is equal for 100% of old samples.
- **Control run**: the chain on the unextended snapshot (`data/snapshot_base`, `data/work_base`) gives fact_sheet_vi
  100%. The per-module outputs (`tech_bctc`, `news/esg_by_sample`, `feat_ohlcv/market/bctc/sector/esg/memory`) equal
  the historical `work_news_v2_3` files cell for cell. `data/snapshot_base` and `data/work_base` are only for this
  control run; they were removed on 27/10/2026.

- **No look-ahead check**: the 22/10 and 23/10 sheets were first built in a run with data through 26/10. They were
  then rebuilt with `FORCE=1 ./build_day.sh 2026-10-22` and `... 2026-10-23`, which use data only up to that day. All
  47 + 47 sheets came out identical. The 26/10 sheets came out identical in a second rebuild. The facts_all_json rate
  moves slightly with the until-date (the source_span tie above); fact_sheet_vi stays 100%.

## Known stale or missing inputs for live sessions

- **BCTC**: there is no filing after v5. Each ticker carries its last v5 filing: Q2/2026 for most, MWG Q1/2026,
  SBT Q4/2025, SSI and VCI Q3/2025, VND Q2/2025. Live BCTC facts therefore describe old quarters, and Q3/2026 results
  appear only through news.
- **HOSE official risk events** (`events_hose.parquet`) end on 02/10/2026, so court, warning and debt facts after that
  date are missing. Legal-news risk facts still work.
- **ESG**: the v32 registry is frozen. The as-of report is carried forward, which is correct until new annual reports appear.
- **News**: live coverage depends on `news.news_articles_live` (crawler `daily-b/2.0`). For 26/10 it had articles up
  to 14:11. Cluster label columns of live rows are NULL and stored as -1; they are labels and never read.
- Precedent outcomes for 17/09–19/10 come from `finstar.labels` (v5 definition, within 0.02 pp of the base labels).
