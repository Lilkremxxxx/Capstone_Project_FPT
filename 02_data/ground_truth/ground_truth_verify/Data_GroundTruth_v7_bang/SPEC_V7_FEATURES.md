# SPEC v7: explanation features (shared contract for every module)

Goal: for each of the 79,676 samples (ticker, session t, decision at 14:45 local on t) compute human-meaningful
facts that an equity analyst would cite, each with a salience score, so a later step can pick the 4-6 most
salient facts across modalities and write an expert explanation. This step builds features only; it does NOT
write explanations and does NOT call any LLM.

## Inputs (read-only)
- `scripts/common.py`: `snap(table)` reads `data/snapshot_20261017/<table>.parquet`; `work("skeleton")` = the
  79,676 samples (`sample_id`, `ticker`, `date`, `split`, `label_direction`, `excess_return_5d`,
  `forward_return_5d`, raw_* prices, `v5_text_prompt_prefix`, `bctc_*`...). Helpers: `calendar()`,
  `expanding_z`, `fact`, `to_json`, `fmt_num`, `fmt_pct`, `fmt_ty`, `fmt_price_k`, `LABEL_KNOWN_AFTER`.
- Python: `/home/zafkiel/miniconda3/envs/capstone/bin/python`; run scripts with `PYTHONPATH=scripts`.

## Output contract (each module `<m>`)
`data/work/feat_<m>.parquet`, exactly one row per skeleton `sample_id`, columns:
- `sample_id`
- numeric features `f_<m>_<name>` (float; NaN when not computable),
- `facts_<m>`: JSON list (via `to_json`) of dicts built ONLY with `common.fact(...)`:
  `modality`, `metric`, `value`, `unit`, `period`, `source_span` (table.column or id), `phrase_vi`
  (one short Vietnamese clause), `salience` (>= 0, larger = more unusual/important), `direction` ('+', '-', None).

## Hard rules
1. **No lookahead.** A value for session t may use only rows with date <= t (and for news only articles
   with `effective_trade_date` <= t). Past LABELS (`excess_return_5d`) of an earlier session e may be used
   only when e's index + `LABEL_KNOWN_AFTER` <= t's index in `calendar()`.
2. **Truncation test (mandatory, in your pytest file):** pick 20 random samples (seed 0); for each, cut every
   input DataFrame to dates <= t (and articles to effective_trade_date <= t), recompute, and assert every
   `f_<m>_*` value and every fact `value` for that sample is identical. To make this possible, expose a pure
   function `compute(inputs: dict) -> DataFrame` keyed by (ticker, date) that reads only from `inputs`.
3. **Numbers in phrases:** every number in `phrase_vi` must be produced by the `fmt_*` helpers from the fact's
   own `value` (or be a date/period). No hard-coded or rounded-differently numbers.
4. **Salience:** use `expanding_z` (abs value) against the ticker's own past where meaningful; for rare
   discrete events (limit hits, breakouts, records) define a clear rule and document it. Emit a fact only when it
   says something (do not emit "normal" facts with salience ~0, cap the list at 8 facts per sample per module).
5. **Vectorized:** no per-sample loop that rescans history. Whole module < 3 minutes.
6. **Vietnamese phrases**, analyst tone, no hype words, no prediction of the future ("sẽ tăng" is forbidden).
7. Write only your own files (listed in your task). Do not edit `scripts/common.py` or other modules.
8. Log in Vietnamese: `reports/_log_v7_<m>.md` (what, counts, coverage by split, 3 example samples with facts,
   doubts). Reply to the orchestrator in English, <= 20 lines.
