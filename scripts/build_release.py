"""Build the FinSTAR dataset release from the frozen training table (v4_1).

Run from the project root (the folder that holds New_method_training/ and BCTC_Crawler/):
    python FinSTAR_dataset/scripts/build_release.py
Writes data/, sources/, COLUMNS.md and SHA256SUMS next to this script's parent folder, then self-checks.
"""
import hashlib, json, os, shutil, sys
import pandas as pd
import pyarrow as pa, pyarrow.parquet as pq

ROOT = os.getcwd()
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TABLE = "New_method_training/Seperate_task/data/ready_to_train_v4_1.parquet"
TABLE_SHA = "b6528a1f00781f485a81dd1174101a41e4bb6fa8a5168ff2231c7a8cb473259c"  # from ready_to_train_v4_1.manifest.json
NEWS = "news_daily_pc1/News/v2/data_v2_4/full_canonical_news_v2_4.parquet"
NEWS_COLS = ["article_id", "ticker", "publish_time", "effective_session", "source", "url", "title", "is_useful", "catalyst_type_fixed"]
BCTC = "Final_Capstone/02_data/bctc/BCTC_Process/07_Phase7_Universal_Semantic_Summary/bctc_multimodal_dataset.parquet"
UNIVERSE = "Stock_universe.json"
MAX_MB = 90  # GitHub rejects files over 100 MB

# Vendor prices/volumes/foreign flow in VND are not ours to redistribute (vendor terms of use).
DROP = [c for c in pq.ParquetFile(os.path.join(ROOT, TABLE)).schema_arrow.names if c.startswith("raw_")]

DESC = {
    "sample_id": "Unique id `<ticker>_<YYYY-MM-DD>`", "ticker": "Stock code (see sources/stock_universe.json)",
    "date": "Session t (prediction made at 14:45 of this session)", "split": "train / val / test / embargo_1 / embargo_2",
    "prediction_at": "Prediction timestamp (UTC) = 14:45 Asia/Ho_Chi_Minh of `date`",
    "label_direction": "3-class label: -1 FLAT, 0 DOWN, 1 UP (excess return vs market median over next 5 sessions)",
    "excess_return_5d": "5-session return minus same-day cross-sectional median, percentage points (TARGET, never an input)",
    "excess_return_5d_clip": "excess_return_5d clipped at ±15 pp (regression target)",
    "forward_return_5d": "Raw 5-session forward return, % (TARGET, never an input)",
    "sigma_idio60": "60-session idiosyncratic volatility used for the FLAT band (k = 0.2707) (TARGET helper)",
    "label_v3_old": "Label of the previous table version (kept for audit)", "label_abs_5d": "Absolute-direction label (audit)",
    "label_end_date": "Last session of the 5-session label window", "limit_lock_t": "1 if the stock was locked at ceiling/floor on t",
    "head1_mask": "1 = row usable for the forecaster", "head2_mask": "True = row usable as explanation training target",
    "ohlcv_window": "60×5 normalised window (returns of O/H/L/C vs previous close, scaled volume); no raw prices",
    "tabular_safe_vector": "6 point-in-time numeric inputs", "tabular_safe_mask": "Mask for tabular_safe_vector (1 = present)",
    "macro_tabular": "12 point-in-time macro inputs (standardised)",
    "bctc_npat_yoy_pct": "Net profit after tax YoY % of the latest filing available at 14:45",
    "bctc_age_days": "Days since the latest available filing", "news_n_articles_5s": "Usable articles in the last 5 sessions",
    "esg_report_id": "Id of the latest annual/ESG report available", "esg_fiscal_year": "Fiscal year of that report",
    "esg_effective_session": "First session the report may be used (30/04 lag rule)",
    "news_all_article_ids": "Ids of all articles linked to the row", "news_selected_article_ids": "Ids of articles used in the fact sheet",
    "news_catalyst_types": "Catalyst types extracted from news",
    "explanation_vi": "Reference Vietnamese explanation (120–220 words, 5 parts), written by Gemini from the fact sheet",
    "explanation_source": "How explanation_vi was produced (l2 = LLM tier 2; template = fallback, never a training target)",
    "audit_ok": "True if the explanation passes all 7 code checks C1–C7", "audit_failed": "Names of the failed checks",
    "n_words": "Word count of explanation_vi", "kich_ban": "Scenario the explanation argues for (from the label)",
    "nguoc_kich_ban": "True if most facts oppose the scenario", "l2_input_json": "Facts given to the explanation writer (JSON)",
    "selected_facts_json": "Facts selected for the explanation (JSON)", "lenses": "Viewpoints covered (current / surrounding / memory)",
    "has_counter": "Explanation contains opposing factors", "n_selected": "Number of selected facts",
    "facts_all_json": "All candidate facts (JSON)", "fact_sheet_vi": "Full Vietnamese fact sheet (model input for the explainer)",
    "n_tokens_fact_sheet": "Qwen2.5 tokens in fact_sheet_vi", "n_tokens_explanation": "Qwen2.5 tokens in explanation_vi",
    "extra_word_not_in_facts": "True if the explanation has a content word absent from the facts",
}
PREFIX = [("bctc_", "Financial-statement filing metadata (point-in-time: published_at/available_at, PDF hash)"),
          ("media_", "News coverage statistics up to 14:15 of t"), ("esg_state_", "ESG disclosure flag from the annual report"),
          ("esg_mask_", "1 if the matching ESG value is present"), ("esg_norm_", "ESG ratio (0–1)"), ("esg_log_", "log of an ESG count"),
          ("esg_delta_", "Year-on-year change of an ESG ratio"), ("esg_report_", "ESG report availability / age"),
          ("gt_", "Vietnamese fact-sheet section (ohlcv / market / news / bctc / sector / esg / memory)"),
          ("n_facts_", "Number of facts in the matching gt_ section")]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write(df, rel):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), p, compression="zstd", compression_level=9)
    return p


def main():
    src = os.path.join(ROOT, TABLE)
    assert sha(src) == TABLE_SHA, "training table hash mismatch"
    d = pd.read_parquet(src).drop(columns=DROP)

    # One file per split; train is cut by year so every file stays under MAX_MB.
    data = [write(d[d.split == s], f"data/{s}.parquet") for s in ["val", "test", "embargo_1", "embargo_2"]]
    tr = d[d.split == "train"]
    yr = pd.to_datetime(tr.date).dt.year
    data += [write(tr[yr == y], f"data/train_{y}.parquet") for y in sorted(yr.unique())]

    n = pd.read_parquet(os.path.join(ROOT, NEWS), columns=NEWS_COLS).sort_values("article_id")  # no article bodies
    b = pd.read_parquet(os.path.join(ROOT, BCTC))
    keep = ["ticker", "year", "quarter", "filing_id", "version_id", "period_end_date", "accounting_standard",
            "published_at", "available_at", "published_precision", "publication_status", "availability_policy",
            "pit_eligible", "publication_source_url", "publication_evidence", "publication_evidence_page",
            "pdf_sha256", "payload_sha256"]
    e = d[d.esg_report_id.notna()][["ticker", "esg_report_id", "esg_fiscal_year", "esg_effective_session"]]
    e = e.drop_duplicates("esg_report_id").sort_values(["ticker", "esg_fiscal_year"])
    srcs = [write(n, "sources/news_articles.parquet"),
            write(b[keep], "sources/bctc_filings.parquet"), write(e, "sources/esg_reports.parquet")]
    shutil.copy(os.path.join(ROOT, UNIVERSE), os.path.join(OUT, "sources", "stock_universe.json"))
    srcs.append(os.path.join(OUT, "sources", "stock_universe.json"))

    with open(os.path.join(OUT, "COLUMNS.md"), "w", encoding="utf-8") as f:
        f.write("# Column dictionary (`data/*.parquet`)\n\n| Column | Type | Description |\n|---|---|---|\n")
        for fld in pa.Table.from_pandas(d.head(1), preserve_index=False).schema:
            desc = DESC.get(fld.name) or next((v for k, v in PREFIX if fld.name.startswith(k)), "")
            f.write(f"| `{fld.name}` | {fld.type} | {desc} |\n")

    # Self-check against the figures published in the thesis (Ch. 3).
    back = pd.concat(pd.read_parquet(p) for p in data)
    assert len(back) == 79676 and back.ticker.nunique() == 48
    assert (back.split == "test").sum() == 13959 and back[back.split == "test"].date.nunique() == 297
    assert not any(c.startswith("raw_") for c in back.columns) and len(back.columns) == 127 - len(DROP)
    filed = set(d.bctc_filing_id.dropna())
    assert filed <= set(b.filing_id), "filing id missing from sources/bctc_filings"
    art = {int(i) for c in ["news_all_article_ids", "news_selected_article_ids"] for s in back[c] for i in json.loads(s)}
    assert art <= set(n.article_id) and n.article_id.is_unique, "article id missing from sources/news_articles"
    rows = []
    for p in sorted(data + srcs):
        mb = os.path.getsize(p) / 2**20
        assert mb < MAX_MB, f"{p} is {mb:.0f} MB"
        rows.append(f"{sha(p)}  {os.path.relpath(p, OUT).replace(os.sep, '/')}")
    with open(os.path.join(OUT, "SHA256SUMS"), "w", newline="\n") as f:
        f.write("\n".join(rows) + "\n")
    print(f"OK: {len(back)} rows, {len(back.columns)} columns, explanations {back.explanation_vi.notna().sum()}, "
          f"head2_mask {int(back.head2_mask.sum())}; {len(n)} articles ({len(art)} referenced), {len(b)} filings "
          f"({len(filed)} referenced), {len(e)} ESG reports")


if __name__ == "__main__":
    sys.exit(main())
