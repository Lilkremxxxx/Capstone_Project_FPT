# FinSTAR Dataset v1 — Vietnamese stocks, point-in-time, with grounded explanations

> **Status: not yet public.** This branch is the release candidate. The data is frozen. The licence and third-party terms are still under review (see [LICENSE](LICENSE) and [SOURCES.md](SOURCES.md)).
>
> **How to publish safely.** Do **not** make the project repository public, because that would also publish every other branch and its history. This branch is an orphan branch with no shared history, so publish it on its own:
>
> ```
> git push <new-public-repo-url> dataset:main
> ```

This is the training table behind the FPT University AI capstone thesis *FinStar*. For each session *t* and each of 48 Vietnamese stocks, it gives:

- a label: does the stock beat or lag the market median over the next 5 sessions?
- numeric inputs that could be known **before 14:45** on *t*;
- a Vietnamese fact sheet;
- a reference Vietnamese explanation, checked by code against that fact sheet.

| | |
|---|---|
| Rows | 79,676 stock-sessions (the thesis table has 127 columns; this release has 117, see "What is removed") |
| Period | 02/01/2020 – 16/09/2026, 1,671 sessions |
| Universe | 48 stocks: 47 on HOSE, ITA on UPCoM (ITA suspended since 26/09/2024). See `sources/stock_universe.json` |
| Labels | `label_direction`: -1 FLAT, 0 DOWN, 1 UP. Train classes are 26.5% FLAT, 36.1% DOWN and 37.3% UP |
| Explanations | 79,355 rows pass all checks and are not a template. Of these, 79,322 also fit the token budget (`head2_mask`). The thesis reports 79,187 usable explanations, which applies one more filter that is not stored as a column here |
| Source table | `ready_to_train_v4_1.parquet`, sha256 `b6528a1f…473259c` (frozen, hash-checked) |

## Files

```
data/train_2020.parquet … train_2024.parquet   train split, one file per year
data/val.parquet                               validation 09/01/2025 – 30/06/2025
data/test.parquet                              test 08/07/2025 – 16/09/2026 (13,959 rows, 297 sessions)
data/embargo_1.parquet, embargo_2.parquet      5-session gaps between splits: never train or score on them
sources/news_articles.parquet                  article_id → ticker, time, site, url, title (joins news_*_article_ids)
sources/bctc_filings.parquet                   every financial-statement period: publication date, evidence URL, PDF sha256
sources/esg_reports.parquet                    annual / ESG reports used, with the first session they may be used
sources/stock_universe.json                    the 48 stocks and their groups
COLUMNS.md                                     column dictionary
SOURCES.md                                     where every modality comes from and how it was collected
SHA256SUMS                                     check with `sha256sum -c SHA256SUMS`
scripts/build_release.py                       rebuilds this folder from the frozen table and self-checks the counts
```

```python
import pandas as pd, glob
df = pd.concat(pd.read_parquet(p) for p in sorted(glob.glob("data/*.parquet")))
```

## Rules that keep the data honest

- **Point-in-time.** An input for session *t* uses only information published before 14:45 on *t*. In detail:
  - News published after 14:15 counts from the next session.
  - A financial statement counts only from `bctc_available_at`, which is the later of two vendors' publication dates. A period is dropped when the vendors differ by more than 14 days.
  - An annual or ESG report counts only from `esg_effective_session`.
  - Macro values published after 14:45 count from the next day.
- **Splits.** Splits are by time, with a 5-session embargo between them. Do not shuffle: with the same LightGBM model, a random split gives AUC 0.877 and a time split gives 0.546.
- **Never use these columns as model inputs.** They hold the answer or are derived from it:
  - `label_*`, `excess_return_5d*`, `forward_return_5d`, `sigma_idio60`, `label_end_date`;
  - `explanation_vi`, `kich_ban`, `nguoc_kich_ban`;
  - `gt_*`, `audit_*`, `head1_mask`, `head2_mask`.
- **Known timing exceptions** (thesis §4.6). Three values are treated as known at 14:45 although they are not:
  - the same-day US close;
  - same-day foreign flow;
  - the 15:00 closing price.

  If you need a strict setup, lag them yourself.

## What is removed, and why

The ten `raw_*` columns are removed. They held vendor prices, volume, matched value and foreign buy/sell value in VND. Redistributing vendor data is subject to the vendors' terms of use.

Some text columns still contain small amounts of source material, because they are facts the explanations rely on. In a sample of 2,000 rows:
- about 5% of fact sheets quote a price level in VND (for example a 52-week high);
- about 19% mention foreign flow;
- about 12% quote a short excerpt from the management discussion section (MD&A) of a financial statement.

Everything that remains was derived by the team:
- normalised windows (`ohlcv_window` holds returns and scaled volume, not prices);
- point-in-time features and labels;
- fact sheets and explanations.

Article bodies are not included either. Every article a row refers to is listed by id and URL in `sources/news_articles.parquet`, so it can be fetched again from the publisher.

## Known limitations

- **Explanation checks.** The checks C1–C7 test form and whether the numbers match the fact sheet, not whether each claim is true.
- **Explanation author.** The reference explanations were written by an LLM (Gemini 3.8 Flash).
- **Financial statements.** Numbers come from the vendor API. OCR from the PDFs agrees within 2% on only 67.4% of cells. Some vendor periods have unit errors.
- **Coverage.** News is sparse: 16.5% of stock-sessions have a usable article.
- **Survivorship.** No delisted stock is included, so survivorship bias is only partly reduced.
- **Feature order.** This release does not document the order of the elements inside `macro_tabular` and `tabular_safe_vector`.

## Cite

Nguyen Nhat Bang, Dang Phuong Nam, Doan Minh Tuan, Vu The Dien (supervisor: MSc. Do Thai Giang). *FinStar: A Multi-Task Transformer for Stock Trend Prediction from Multi-Source Financial Data with Automatic Rationalization.* Bachelor of AI capstone thesis, FPT University, 2026.
