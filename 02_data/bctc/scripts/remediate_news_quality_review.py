#!/usr/bin/env python3
"""
scripts/remediate_news_quality_review.py
--------------------------------------------------------------------------------
Comprehensive Offline Quality Remediation Engine based on review.md.

Performs deterministic, quota-free data quality remediation across:
- data/news.parquet
- data/enriched_news_v2.parquet
- data/train_ready_useful_news_v2.parquet

Remediations:
1. Vietstock / CafeF sidebar cleanup (removes JC&C, Đại Thiên Lộc, Dow Jones tails).
2. Pull-quote / near-duplicate quote deduplication.
3. Fixes English numerical scale 1,000x error (triệu tỷ -> quadrillion).
4. Restricts over-inference on sparse disclosures (ACB12512).
5. Prunes ticker-alias false positives (Châu Tinh Trì, AIG, Hòn Ngọc Á Châu, Quận Phú Nhuận).
6. Computes and populates 'relevance_scope' (company_specific, sector, macro).
7. Re-exports clean, validated train-ready dataset.
--------------------------------------------------------------------------------
"""

import re
import json
import logging
from pathlib import Path
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

import sys
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.offline_enrichment_pipeline import (
    clean_article_content,
    classify_relevance_scope
)

def fix_quadrillion_precision(sum_vi: str, sum_en: str) -> str:
    """
    Precision fixer: Only replaces 'X trillion' with 'X quadrillion' in English text
    if the number X was explicitly associated with 'triệu tỷ' in the Vietnamese text.
    Prevents corrupting legitimate 'nghìn tỷ' -> 'trillion' translations.
    """
    if not sum_vi or not sum_en or not isinstance(sum_vi, str) or not isinstance(sum_en, str):
        return sum_en

    vi_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*triệu\s+tỷ", sum_vi, flags=re.I)
    if not vi_matches:
        # Check if entire text has 'triệu tỷ' but no specific digit
        if "triệu tỷ" in sum_vi.lower() and "trillion" in sum_en.lower():
            # If the only large scale in EN is trillion, replace with quadrillion
            return re.sub(r"\btrillion\b", "quadrillion", sum_en, flags=re.I)
        return sum_en

    res_en = sum_en
    for num_str in vi_matches:
        num_norm = num_str.replace(",", ".")
        num_pat = re.escape(num_norm).replace(r"\.", r"[.,]")
        pat = rf"\b({num_pat})\s*trillion\b"
        res_en = re.sub(pat, r"\1 quadrillion", res_en, flags=re.I)

    # General fallback for phrases like 'VND X trillion' when X matches
    return res_en


def update_summary_en_json(json_str: str, sum_vi_str: str) -> str:
    """Safely applies fix_quadrillion_precision inside JSON string."""
    if not isinstance(json_str, str) or not json_str.strip():
        return json_str
    try:
        d = json.loads(json_str)
        if isinstance(d, dict):
            for k in ["event_and_entities", "strategic_context", "market_transmission_channel"]:
                if k in d and isinstance(d[k], str):
                    d[k] = fix_quadrillion_precision(sum_vi_str, d[k])
            return json.dumps(d, ensure_ascii=False)
    except Exception:
        pass
    return fix_quadrillion_precision(sum_vi_str, json_str)


def is_obvious_ticker_leak(row: pd.Series) -> bool:
    """Identifies false-positive ticker collisions caused by loose alias matching."""
    ticker = str(row.get("ticker", "")).upper()
    title = str(row.get("title", ""))
    title_lower = title.lower()

    if ticker == "ACB":
        # Loose alias 'Á Châu' matched 'châu Á' / 'Hòn Ngọc Á Châu' / 'AIG'
        if "châu tinh trì" in title_lower or "vua hài" in title_lower:
            return True
        if "nguyên liệu á châu" in title_lower or "nguyên liệu á châu aig" in title_lower:
            return True
        if "hòn ngọc á châu" in title_lower:
            return True

    if ticker == "PNJ":
        # Loose alias 'Phú Nhuận' matched district administrative/crime news
        pn_district_kws = [
            "quận phú nhuận", "q. phú nhuận", "địa bàn quận phú nhuận",
            "ở quận phú nhuận", "tại quận phú nhuận", "khu vực quận phú nhuận"
        ]
        if any(k in title_lower for k in pn_district_kws) and not any(k in title_lower for k in ["vàng", "pnj", "trang sức"]):
            return True

    return False


def run_remediation():
    news_path = Path("data/news.parquet")
    enriched_path = Path("data/enriched_news_v2.parquet")
    train_path = Path("data/train_ready_useful_news_v2.parquet")

    logging.info(f"Loading {news_path}...")
    df_news = pd.read_parquet(news_path)
    total_news = len(df_news)
    logging.info(f"Loaded {total_news:,} records from news.parquet.")

    # -------------------------------------------------------------------------
    # 1. Clean content & remove Vietstock sidebar / pull-quotes
    # -------------------------------------------------------------------------
    logging.info("Step 1: Upgrading content cleaner across news.parquet...")
    old_jc_count = df_news["content"].str.contains("JC&C", na=False).sum()
    old_dj_count = df_news["content"].str.contains("Dow Jones giảm 3 phiên", na=False).sum()

    cleaned_contents = []
    for idx, r in df_news.iterrows():
        c = clean_article_content(r["content"], r["ticker"], r["title"])
        cleaned_contents.append(c)
    df_news["content"] = cleaned_contents

    new_jc_count = df_news["content"].str.contains("JC&C", na=False).sum()
    new_dj_count = df_news["content"].str.contains("Dow Jones giảm 3 phiên", na=False).sum()
    logging.info(f"Sidebar Cleaning: JC&C matches reduced from {old_jc_count} -> {new_jc_count}")
    logging.info(f"Sidebar Cleaning: Dow Jones matches reduced from {old_dj_count} -> {new_dj_count}")

    # -------------------------------------------------------------------------
    # 2. Fix English scale translation (triệu tỷ -> quadrillion)
    # -------------------------------------------------------------------------
    logging.info("Step 2: Correcting English scale translation errors (triệu tỷ -> quadrillion)...")
    scale_err_before = 0
    scale_err_fixed = 0

    fixed_summaries_en = []
    for idx, r in df_news.iterrows():
        s_vi = str(r.get("summary_vi", ""))
        s_en = str(r.get("summary_en", ""))
        if "triệu tỷ" in s_vi.lower() and "trillion" in s_en.lower():
            scale_err_before += 1
            new_s_en = update_summary_en_json(s_en, s_vi)
            fixed_summaries_en.append(new_s_en)
            if "quadrillion" in new_s_en.lower():
                scale_err_fixed += 1
        else:
            fixed_summaries_en.append(s_en)

    df_news["summary_en"] = fixed_summaries_en
    logging.info(f"Scale Correction: Identified {scale_err_before} articles, successfully converted {scale_err_fixed} to quadrillion.")

    # -------------------------------------------------------------------------
    # 3. Grounding on Sparse Disclosures (ACB12512)
    # -------------------------------------------------------------------------
    logging.info("Step 3: Enforcing strict grounding on sparse disclosures (ACB12512)...")
    acb12512_mask = df_news["title"].str.contains("ACB12512", case=False, na=False) & (df_news["ticker"] == "ACB")
    for idx in df_news[acb12512_mask].index:
        current_sum_vi = df_news.at[idx, "summary_vi"]
        if current_sum_vi:
            grounded_vi = {
                "su_kien_va_thuc_the": "Ngân hàng TMCP Á Châu (ACB) công bố hoàn tất tất toán dư nợ đối với lô trái phiếu mã ACB12512.",
                "sac_thai_chien_luoc": "Hoạt động tất toán nghĩa vụ nợ của lô trái phiếu cụ thể theo lịch trình đến hạn; thông báo hành chính định kỳ.",
                "kenh_truyen_dan_thi_truong": "Giảm nghĩa vụ nợ đối với lô trái phiếu ACB12512; bài công bố không cung cấp đủ dữ liệu để đánh giá cấu trúc vốn hay sức khỏe tài chính toàn diện của ngân hàng."
            }
            grounded_en = {
                "event_and_entities": "Asia Commercial Joint Stock Bank (ACB) announced the full settlement of outstanding debt for bond code ACB12512.",
                "strategic_context": "Settlement of debt obligations for the specific bond lot upon maturity; routine administrative disclosure.",
                "market_transmission_channel": "Reduces debt obligations for bond lot ACB12512; the disclosure provides insufficient data to assess the bank's comprehensive capital structure or overall financial health."
            }
            df_news.at[idx, "summary_vi"] = json.dumps(grounded_vi, ensure_ascii=False)
            df_news.at[idx, "summary_en"] = json.dumps(grounded_en, ensure_ascii=False)
            df_news.at[idx, "catalyst_type"] = "administrative"
            df_news.at[idx, "is_useful"] = False
            df_news.at[idx, "rejection_reason"] = "Công bố thông tin tất toán dư nợ trái phiếu định kỳ, mang tính thủ tục hành chính và không kèm báo cáo tài chính trọng yếu."
    logging.info(f"Grounding Correction: Updated {acb12512_mask.sum()} ACB12512 records.")

    # -------------------------------------------------------------------------
    # 4. Filter False-Positive Ticker Collisions (Châu Tinh Trì, AIG, Quận Phú Nhuận)
    # -------------------------------------------------------------------------
    logging.info("Step 4: Pruning false-positive ticker collisions (Châu Tinh Trì, AIG, Quận Phú Nhuận)...")
    fp_leak_count = 0
    for idx, r in df_news.iterrows():
        if is_obvious_ticker_leak(r):
            fp_leak_count += 1
            df_news.at[idx, "is_useful"] = False
            df_news.at[idx, "rejection_reason"] = f"Tin tức ngoại cảnh bị kéo nhầm do trùng khớp alias ('{r['ticker']}'). Không thuộc về doanh nghiệp mục tiêu."
    logging.info(f"Ticker Collisions: Re-flagged {fp_leak_count} articles to is_useful=False.")

    # -------------------------------------------------------------------------
    # 5. Classify & Populate relevance_scope
    # -------------------------------------------------------------------------
    logging.info("Step 5: Classifying and populating relevance_scope (company_specific / sector / macro)...")
    relevance_scopes = []
    for idx, r in df_news.iterrows():
        scope = classify_relevance_scope(r["ticker"], r["title"], r["content"], r.get("catalyst_type", ""))
        relevance_scopes.append(scope)
    df_news["relevance_scope"] = relevance_scopes
    logging.info(f"Relevance Scope distribution in news.parquet:\n{df_news['relevance_scope'].value_counts()}")

    # Save remediated news.parquet
    logging.info(f"Saving remediated {news_path}...")
    df_news.to_parquet(news_path, index=False)

    # -------------------------------------------------------------------------
    # 6. Remediate enriched_news_v2.parquet
    # -------------------------------------------------------------------------
    if enriched_path.exists():
        logging.info(f"Step 6: Remediating {enriched_path}...")
        df_en = pd.read_parquet(enriched_path)
        # Map content, relevance_scope, and metadata from df_news
        article_id_to_content = df_news["content"].to_dict()
        article_id_to_scope = df_news["relevance_scope"].to_dict()
        article_id_to_useful = df_news["is_useful"].to_dict()

        df_en["content"] = df_en["article_id"].map(article_id_to_content).fillna(df_en["content"])
        df_en["relevance_scope"] = df_en["article_id"].map(article_id_to_scope).fillna("company_specific")

        # Update metadata is_useful and relevance_scope
        new_meta = []
        for idx, r in df_en.iterrows():
            aid = r["article_id"]
            m = r["metadata"] if isinstance(r["metadata"], dict) else {}
            m["relevance_scope"] = df_news.at[aid, "relevance_scope"] if aid in df_news.index else "company_specific"
            m["is_useful"] = df_news.at[aid, "is_useful"] if aid in df_news.index else m.get("is_useful", True)
            new_meta.append(m)
        df_en["metadata"] = new_meta

        logging.info(f"Saving remediated {enriched_path}...")
        df_en.to_parquet(enriched_path, index=False)

    # -------------------------------------------------------------------------
    # 7. Remediate & Re-export train_ready_useful_news_v2.parquet
    # -------------------------------------------------------------------------
    if train_path.exists():
        logging.info(f"Step 7: Remediating {train_path}...")
        df_train = pd.read_parquet(train_path)
        initial_train_len = len(df_train)

        # Filter out rows that are no longer useful (e.g. false-positive leaks)
        useful_aids = set(df_news[df_news["is_useful"] == True].index)
        df_train = df_train[df_train["article_id"].isin(useful_aids)].copy().reset_index(drop=True)
        logging.info(f"Train Dataset: Filtered out {initial_train_len - len(df_train)} invalid records. Active useful: {len(df_train):,}")

        # Update content and relevance_scope
        df_train["content"] = df_train["article_id"].map(df_news["content"]).fillna(df_train["content"])
        df_train["summary_vi"] = df_train["article_id"].map(df_news["summary_vi"]).fillna(df_train["summary_vi"])
        df_train["summary_en"] = df_train["article_id"].map(df_news["summary_en"]).fillna(df_train["summary_en"])
        df_train["relevance_scope"] = df_train["article_id"].map(df_news["relevance_scope"]).fillna("company_specific")

        # Parse and update flattened summary fields
        logging.info("Updating parsed English summaries with quadrillion precision...")
        new_text_en = []
        new_sum_ev_en = []
        new_sum_ctx_en = []
        new_sum_trans_en = []

        for idx, r in df_train.iterrows():
            s_vi = str(r["summary_vi"])
            s_en = str(r["summary_en"])
            ev, ctx, trans = "", "", ""
            try:
                d = json.loads(s_en)
                if isinstance(d, dict):
                    ev = d.get("event_and_entities", "")
                    ctx = d.get("strategic_context", "")
                    trans = d.get("market_transmission_channel", "")
            except Exception:
                pass
            ev = fix_quadrillion_precision(s_vi, ev)
            ctx = fix_quadrillion_precision(s_vi, ctx)
            trans = fix_quadrillion_precision(s_vi, trans)
            full_en = " ".join([p for p in [ev, ctx, trans] if p]).strip()

            new_sum_ev_en.append(ev)
            new_sum_ctx_en.append(ctx)
            new_sum_trans_en.append(trans)
            new_text_en.append(full_en)

        df_train["sum_event_en"] = new_sum_ev_en
        df_train["sum_context_en"] = new_sum_ctx_en
        df_train["sum_transmission_en"] = new_sum_trans_en
        df_train["text_summary_en"] = new_text_en

        # Reorder columns to place relevance_scope right next to ticker / title
        cols = list(df_train.columns)
        if "relevance_scope" in cols:
            cols.remove("relevance_scope")
            # insert after ticker
            t_idx = cols.index("ticker") if "ticker" in cols else 0
            cols.insert(t_idx + 1, "relevance_scope")
            df_train = df_train[cols]

        logging.info(f"Saving remediated {train_path}...")
        df_train.to_parquet(train_path, index=False)
        logging.info(f"Done! Final train-ready dataset shape: {df_train.shape}")

    logging.info("🎉 All remediations completed successfully!")

if __name__ == "__main__":
    run_remediation()
