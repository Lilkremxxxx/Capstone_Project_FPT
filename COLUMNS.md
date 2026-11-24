# Column dictionary (`data/*.parquet`)

| Column | Type | Description |
|---|---|---|
| `sample_id` | large_string | Unique id `<ticker>_<YYYY-MM-DD>` |
| `ticker` | large_string | Stock code (see sources/stock_universe.json) |
| `date` | date32[day] | Session t (prediction made at 14:45 of this session) |
| `split` | large_string | train / val / test / embargo_1 / embargo_2 |
| `label_direction` | int64 | 3-class label: -1 FLAT, 0 DOWN, 1 UP (excess return vs market median over next 5 sessions) |
| `excess_return_5d` | double | 5-session return minus same-day cross-sectional median, percentage points (TARGET, never an input) |
| `forward_return_5d` | double | Raw 5-session forward return, % (TARGET, never an input) |
| `prediction_at` | timestamp[ns, tz=UTC] | Prediction timestamp (UTC) = 14:45 Asia/Ho_Chi_Minh of `date` |
| `ohlcv_window` | list<item: list<item: double>> | 60×5 normalised window (returns of O/H/L/C vs previous close, scaled volume); no raw prices |
| `tabular_safe_vector` | list<item: float> | 6 point-in-time numeric inputs |
| `tabular_safe_mask` | list<item: float> | Mask for tabular_safe_vector (1 = present) |
| `macro_tabular` | list<item: double> | 12 point-in-time macro inputs (standardised) |
| `bctc_filing_id` | large_string | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_version_id` | large_string | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_published_at` | timestamp[ns, tz=UTC] | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_available_at` | timestamp[ns, tz=UTC] | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_published_precision` | large_string | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_publication_status` | large_string | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_pdf_sha256` | large_string | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_payload_sha256` | large_string | Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash) |
| `bctc_age_days` | double | Days since the latest available filing |
| `bctc_npat_yoy_pct` | double | Net profit after tax YoY % of the latest filing available at 14:45 |
| `news_n_articles_5s` | int64 | Usable articles in the last 5 sessions |
| `media_has_row` | int64 | News coverage statistics up to 14:15 of t |
| `media_company_news_volume_total` | int64 | News coverage statistics up to 14:15 of t |
| `media_company_news_volume_useful` | int64 | News coverage statistics up to 14:15 of t |
| `media_company_news_volume_noise` | int64 | News coverage statistics up to 14:15 of t |
| `media_useful_news_ratio` | double | News coverage statistics up to 14:15 of t |
| `media_counterparty_news_volume` | int64 | News coverage statistics up to 14:15 of t |
| `media_sector_macro_context_volume` | int64 | News coverage statistics up to 14:15 of t |
| `media_total_context_volume` | int64 | News coverage statistics up to 14:15 of t |
| `media_unique_sources_count` | int64 | News coverage statistics up to 14:15 of t |
| `media_source_hhi` | double | News coverage statistics up to 14:15 of t |
| `media_max_cluster_size_so_far` | int64 | News coverage statistics up to 14:15 of t |
| `media_max_minutes_since_first_article` | double | News coverage statistics up to 14:15 of t |
| `media_news_velocity_30m_sum` | int64 | News coverage statistics up to 14:15 of t |
| `media_news_velocity_60m_sum` | int64 | News coverage statistics up to 14:15 of t |
| `media_has_earnings_news` | int64 | News coverage statistics up to 14:15 of t |
| `media_has_corporate_action` | int64 | News coverage statistics up to 14:15 of t |
| `media_has_debt_news` | int64 | News coverage statistics up to 14:15 of t |
| `esg_report_id` | large_string | Id of the latest annual/ESG report available |
| `esg_fiscal_year` | double | Fiscal year of that report |
| `esg_effective_session` | null | First session the report may be used (30/04 lag rule) |
| `esg_report_available` | int64 | ESG report availability / age |
| `esg_report_age_days` | double | ESG report availability / age |
| `esg_report_age_years` | double | ESG report availability / age |
| `esg_state_has_ghg_inventory` | int64 | ESG disclosure flag from the annual report |
| `esg_mask_has_ghg_inventory` | int64 | 1 if the matching ESG value is present |
| `esg_state_has_renewable_energy` | int64 | ESG disclosure flag from the annual report |
| `esg_mask_has_renewable_energy` | int64 | 1 if the matching ESG value is present |
| `esg_state_has_gri_standards` | int64 | ESG disclosure flag from the annual report |
| `esg_mask_has_gri_standards` | int64 | 1 if the matching ESG value is present |
| `esg_state_has_sdgs_alignment` | int64 | ESG disclosure flag from the annual report |
| `esg_mask_has_sdgs_alignment` | int64 | 1 if the matching ESG value is present |
| `esg_state_has_independent_assurance` | int64 | ESG disclosure flag from the annual report |
| `esg_mask_has_independent_assurance` | int64 | 1 if the matching ESG value is present |
| `esg_norm_female_workforce_ratio` | double | ESG ratio (0–1) |
| `esg_mask_female_workforce_ratio` | int64 | 1 if the matching ESG value is present |
| `esg_norm_independent_board_ratio` | double | ESG ratio (0–1) |
| `esg_mask_independent_board_ratio` | int64 | 1 if the matching ESG value is present |
| `esg_norm_board_attendance_rate` | double | ESG ratio (0–1) |
| `esg_mask_board_attendance_rate` | int64 | 1 if the matching ESG value is present |
| `esg_norm_female_board_ratio` | double | ESG ratio (0–1) |
| `esg_mask_female_board_ratio` | int64 | 1 if the matching ESG value is present |
| `esg_log_total_employee_count` | double | log of an ESG count |
| `esg_mask_total_employee_count` | int64 | 1 if the matching ESG value is present |
| `esg_log_board_size` | double | log of an ESG count |
| `esg_mask_board_size` | int64 | 1 if the matching ESG value is present |
| `esg_log_board_meetings` | double | log of an ESG count |
| `esg_mask_board_meetings` | int64 | 1 if the matching ESG value is present |
| `esg_delta_independent_board_ratio` | double | Year-on-year change of an ESG ratio |
| `esg_mask_delta_independent_board_ratio` | int64 | 1 if the matching ESG value is present |
| `esg_mask_pillar_E` | int64 | 1 if the matching ESG value is present |
| `esg_mask_pillar_S` | int64 | 1 if the matching ESG value is present |
| `esg_mask_pillar_G` | int64 | 1 if the matching ESG value is present |
| `news_all_article_ids` | large_string | Ids of all articles linked to the row |
| `news_selected_article_ids` | large_string | Ids of articles used in the fact sheet |
| `news_catalyst_types` | large_string | Catalyst types extracted from news |
| `explanation_vi` | large_string | Reference Vietnamese explanation (120–220 words, 5 parts), written by Gemini from the fact sheet |
| `explanation_source` | large_string | How explanation_vi was produced (l2 = LLM tier 2; template = fallback, never a training target) |
| `audit_ok` | bool | True if the explanation passes all 7 code checks C1–C7 |
| `audit_failed` | large_string | Names of the failed checks |
| `n_words` | int64 | Word count of explanation_vi |
| `nguoc_kich_ban` | bool | True if most facts oppose the scenario |
| `kich_ban` | large_string | Scenario the explanation argues for (from the label) |
| `l2_input_json` | large_string | Facts given to the explanation writer (JSON) |
| `selected_facts_json` | large_string | Facts selected for the explanation (JSON) |
| `lenses` | large_string | Viewpoints covered (current / surrounding / memory) |
| `has_counter` | bool | Explanation contains opposing factors |
| `n_selected` | int64 | Number of selected facts |
| `gt_ohlcv_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_ohlcv` | int64 | Number of facts in the matching gt_ section |
| `gt_market_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_market` | int64 | Number of facts in the matching gt_ section |
| `gt_news_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_news` | int64 | Number of facts in the matching gt_ section |
| `gt_bctc_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_bctc` | int64 | Number of facts in the matching gt_ section |
| `gt_sector_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_sector` | int64 | Number of facts in the matching gt_ section |
| `gt_esg_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_esg` | int64 | Number of facts in the matching gt_ section |
| `gt_memory_vi` | large_string | Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory) |
| `n_facts_memory` | int64 | Number of facts in the matching gt_ section |
| `facts_all_json` | large_string | All candidate facts (JSON) |
| `fact_sheet_vi` | large_string | Full Vietnamese fact sheet (model input for the explainer) |
| `n_tokens_fact_sheet` | int64 | Qwen2.5 tokens in fact_sheet_vi |
| `n_tokens_explanation` | int64 | Qwen2.5 tokens in explanation_vi |
| `extra_word_not_in_facts` | bool | True if the explanation has a content word absent from the facts |
| `head2_mask` | bool | True = row usable as explanation training target |
| `label_v3_old` | int8 | Label of the previous table version (kept for audit) |
| `excess_return_5d_clip` | double | excess_return_5d clipped at ±15 pp (regression target) |
| `sigma_idio60` | double | 60-session idiosyncratic volatility used for the FLAT band (k = 0.2707) (TARGET helper) |
| `head1_mask` | int8 | 1 = row usable for the forecaster |
| `limit_lock_t` | int8 | 1 if the stock was locked at ceiling/floor on t |
| `label_abs_5d` | int8 | Absolute-direction label (audit) |
| `label_end_date` | timestamp[us] | Last session of the 5-session label window |
