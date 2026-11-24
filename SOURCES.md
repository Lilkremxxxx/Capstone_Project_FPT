# Data sources

Every value in this release comes from one of the sources below. The collectors (crawlers) live in the `main` branch of this repository, under `02_data/`.

| Modality | Provider(s) | Where | Collected | Used as | Shipped here | Collector (in `main`) |
|---|---|---|---|---|---|---|
| Daily prices, volume, order book, foreign flow | **Vietcap** (primary), **SSI iBoard** (cross-check, merged per cell) | vendor APIs | 2020-01 → 2026-09, 1,703 sessions | `ohlcv_window`, price features, labels | Derived only (returns, scaled volume, labels). Raw VND values removed | `02_data/finstar/`, `02_data/ohlcv_macro/` |
| Macro (14 series → 12 kept, ≥ 95% coverage) | State Bank of Vietnam (SBV), Ministry of Industry and Trade (MOIT), FRED (St. Louis Fed: DXY, US 10Y), Yahoo Finance (Brent `BZ=F`, S&P 500), Vietcombank (USD/VND), GSO | public websites / APIs | 2020 → 2026 | `macro_tabular`, macro facts | Standardised values only | `02_data/ohlcv_macro/` |
| Financial statements (BCTC) | Vietcap API (numbers); company PDFs from the exchanges / company sites (cross-check, publication date) | API + PDF | 1,226 periods, 1,215 PDFs, 65,612 pages | `bctc_*` features, statement facts | `sources/bctc_filings.parquet`: publication date, evidence URL, PDF sha256 | `02_data/bctc/`, `02_data/Script_auto_crawl/crawl_bctc.py` |
| Annual / ESG reports (BCTN) | Company annual and sustainability reports (PDF) | company sites | 283 reports | `esg_*` features, governance facts | `sources/esg_reports.parquet` (report id, year, first usable session). Report URLs and PDF hashes are not included yet | `02_data/bctn_esg/`, `02_data/Script_auto_crawl/crawl_bctn.py` |
| News | **Vietstock** (vietstock.vn), **CafeF** (cafef.vn), **Tin Nhanh Chứng Khoán** (tinnhanhchungkhoan.vn) | public web pages | 61,173 cleaned articles, 20,904 usable | `media_*`, `news_*`, news facts | `sources/news_articles.parquet`: id, URL, title, time, site. No article bodies | `02_data/news/`, `02_data/Script_auto_crawl/crawl_news.py` |
| Fact sheets and explanations | Team pipeline. The explanation text was written by Gemini 3.8 Flash from the fact sheet and checked by code (C1–C7) | — | 79,676 rows | `fact_sheet_vi`, `gt_*`, `explanation_vi` | Yes, in full | `02_data/ground_truth/` |

## Notes on the source tables

- **`news_articles.parquet`**
  - It holds the 40,624 articles of the canonical news store (v2.4), covering 01/2020 to 10/2026: CafeF 21,691, Tin Nhanh Chứng Khoán 10,421 and Vietstock 8,512.
  - Every id in `news_all_article_ids` (20,749 ids) and in `news_selected_article_ids` (15,817 ids) is present, so a row joins to its articles by `article_id`.
  - `effective_session` is the first session in which the article may be used.
  - `is_useful` and `catalyst_type_fixed` are team labels.
- **`bctc_filings.parquet`**
  - Every `bctc_filing_id` used in the data table (1,110 of 1,110) is present.
  - `pit_eligible` marks the periods with a usable publication date. The thesis counts 1,121 such periods: 60 checked against a PDF and 1,061 from the two-vendor consensus.
  - `publication_source_url` and `publication_evidence` show where each date came from.
  - `pdf_sha256` identifies the exact PDF that was read.
- **Point-in-time rule** for every source: a value counts from the first session that starts after it was published, with 14:45 as the cut-off. News uses 14:15 as the cut-off.

## Terms of use of the sources

This release does **not** redistribute raw vendor data or article text. Users who re-fetch prices or articles must follow each provider's own terms of use.
