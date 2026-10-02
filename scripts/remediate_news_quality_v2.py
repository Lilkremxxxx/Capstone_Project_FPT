#!/usr/bin/env python3
"""
scripts/remediate_news_quality_v2.py
--------------------------------------------------------------------------------
Phase 2 Comprehensive Offline Quality Remediation Engine based on review.md.

Deterministic, zero-LLM-quota remediation addressing:
1. Stale financial_mechanism & Repeated Title in content (ACB12512).
2. Scalar/provenance extraction audit for deal_value_vnd (nullifies fee 5500, customer tax debts, celebrity wealth).
3. Third-party incidental / custodian gate (banks executing tax deduction orders for customers).
4. Relevance scope reconciliation: sets 'irrelevant' for entity mismatches (Châu Tinh Trì, AIG, Phú Nhuận).
5. Synchronizes and standardizes all 3 parquet files:
   - data/news.parquet (61,173 rows x 27 cols)
   - data/enriched_news_v2.parquet (61,173 rows x 79 cols)
   - data/train_ready_useful_news_v2.parquet (filtered useful rows x 79 cols)
--------------------------------------------------------------------------------
"""

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

import sys
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.offline_enrichment_pipeline import (
    clean_article_content,
    classify_relevance_scope,
    is_obvious_ticker_leak_data,
    is_third_party_custodian
)

# -----------------------------------------------------------------------------
# 1. SUMMARY JSON PARSER & QUADRILLION PRECISION
# -----------------------------------------------------------------------------

def fix_quadrillion_precision(sum_vi: str, sum_en: str) -> str:
    """Replaces 'X trillion' with 'X quadrillion' when X is 'triệu tỷ' in Vietnamese."""
    if not sum_vi or not sum_en or not isinstance(sum_vi, str) or not isinstance(sum_en, str):
        return sum_en

    vi_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*triệu\s+tỷ", sum_vi, flags=re.I)
    if not vi_matches:
        if "triệu tỷ" in sum_vi.lower() and "trillion" in sum_en.lower():
            return re.sub(r"\btrillion\b", "quadrillion", sum_en, flags=re.I)
        return sum_en

    res_en = sum_en
    for num_str in vi_matches:
        num_norm = num_str.replace(",", ".")
        num_pat = re.escape(num_norm).replace(r"\.", r"[.,]")
        pat = rf"\b({num_pat})\s*trillion\b"
        res_en = re.sub(pat, r"\1 quadrillion", res_en, flags=re.I)

    return res_en


def parse_summary_json(json_str: str, lang: str = "vi") -> Tuple[str, str, str, str]:
    if not isinstance(json_str, str) or not json_str.strip():
        return "", "", "", ""
    try:
        d = json.loads(json_str)
    except Exception:
        return json_str, "", "", json_str

    if not isinstance(d, dict):
        return str(d), "", "", str(d)

    if lang == "vi":
        ev = (d.get("su_kien_va_thuc_the") or d.get("event_and_entities") or "")
        ctx = (d.get("sac_thai_chien_luoc") or d.get("strategic_context") or "")
        trans = (d.get("kenh_truyen_dan_thi_truong") or d.get("market_transmission_channel") or "")
    else:
        ev = (d.get("event_and_entities") or d.get("su_kien_va_thuc_the") or "")
        ctx = (d.get("strategic_context") or d.get("sac_thai_chien_luoc") or "")
        trans = (d.get("market_transmission_channel") or d.get("kenh_truyen_dan_thi_truong") or "")

    ev, ctx, trans = str(ev).strip(), str(ctx).strip(), str(trans).strip()
    full_text = " ".join([p for p in [ev, ctx, trans] if p]).strip()
    return ev, ctx, trans, full_text

# -----------------------------------------------------------------------------
# 2. DEAL VALUE AUDIT RULES
# -----------------------------------------------------------------------------

DEAL_TRIGGERS = [
    "giá trị giao dịch", "thương vụ", "chuyển nhượng", "mua bán cổ phần",
    "mua bán sáp nhập", "m&a", "phát hành", "chào bán", "quy mô dự án",
    "tổng mức đầu tư", "giá trị hợp đồng", "hợp đồng", "rót vốn", "thoái vốn",
    "góp vốn", "dư nợ trái phiếu", "khoản vay", "huy động vốn", "huy động",
    "chia cổ tức", "trả cổ tức", "cổ tức", "mua lại cổ phiếu", "cổ phiếu quỹ",
    "thâu tóm", "đầu tư", "giao dịch thỏa thuận", "sang tay", "khối lượng giao dịch",
    "vay vốn", "giải ngân", "bảo lãnh", "trái phiếu", "chứng quyền"
]

NON_DEAL_TRIGGERS = [
    "phí dịch vụ", "biểu phí", "phí chuyển", "thu phí", "phí quản lý", "mất phí", "miễn phí",
    "nợ thuế", "tiền thuế", "cưỡng chế thuế", "phong toả", "phong tỏa", "trích tiền", "trừ tiền",
    "xử phạt", "phạt nguội", "giá gas", "giá xăng", "giá dầu", "giá heo", "heo hơi", "đồng/kg",
    "vé máy bay", "săn vé", "giá vé", "khối tài sản", "tài sản của", "người giàu", "châu tinh trì",
    "hút ròng vnd", "bán ngoại tệ"
]

def is_valid_deal_value(val: float, title: str, src_sentence: str) -> bool:
    """Validates whether a numerical scalar is legitimately a corporate deal / transaction."""
    if val is None or pd.isna(val) or val <= 0:
        return False

    combined = f"{(title or '')} {(src_sentence or '')}".lower()

    if any(junk in combined for junk in NON_DEAL_TRIGGERS):
        return False

    # Below 50M VND without explicit security/dividend context cannot be a corporate deal
    if val < 50_000_000 and not any(k in combined for k in ["cổ phiếu", "trái phiếu", "cổ tức", "chào bán"]):
        return False

    if not any(k in combined for k in DEAL_TRIGGERS):
        return False

    return True

# -----------------------------------------------------------------------------
# 3. MAIN REMEDIATION PIPELINE
# -----------------------------------------------------------------------------

def run_remediation_v2():
    news_path = Path("data/news.parquet")
    enriched_path = Path("data/enriched_news_v2.parquet")
    train_path = Path("data/train_ready_useful_news_v2.parquet")

    logging.info(f"Loading {news_path} and {enriched_path}...")
    df_news = pd.read_parquet(news_path)
    df_en = pd.read_parquet(enriched_path)

    total_rows = len(df_en)
    assert len(df_news) == total_rows, f"Row count mismatch: news={len(df_news)}, enriched={len(df_en)}"
    logging.info(f"Loaded {total_rows:,} records across both datasets.")

    # Explicitly map article_id 1:1
    article_ids = df_en["article_id"].values
    df_news["article_id"] = article_ids
    df_news.index = article_ids

    # -------------------------------------------------------------------------
    # STEP 1: Content Cleaner & Start-of-Content Title Deduplication
    # -------------------------------------------------------------------------
    logging.info("Step 1: Running upgraded content cleaner with start-of-content title deduplication...")
    cleaned_contents = []
    for idx in range(total_rows):
        r_title = df_news.iloc[idx]["title"]
        r_ticker = df_news.iloc[idx]["ticker"]
        r_content = df_news.iloc[idx]["content"]
        c = clean_article_content(r_content, r_ticker, r_title)
        cleaned_contents.append(c)

    df_news["content"] = cleaned_contents
    df_en["content"] = cleaned_contents

    # -------------------------------------------------------------------------
    # STEP 2: Sparse Disclosure Grounding & Full Reasoning Synchronization (ACB12512)
    # -------------------------------------------------------------------------
    logging.info("Step 2: Enforcing strict grounding & synchronizing financial_mechanism on sparse disclosures...")
    acb12512_mask = (df_en["title"].str.contains("ACB12512", case=False, na=False)) & (df_en["ticker"] == "ACB")
    logging.info(f"Identified {acb12512_mask.sum()} ACB12512 records.")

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
    json_vi_str = json.dumps(grounded_vi, ensure_ascii=False)
    json_en_str = json.dumps(grounded_en, ensure_ascii=False)

    for aid in df_en[acb12512_mask]["article_id"]:
        # Update df_news
        df_news.loc[aid, "summary_vi"] = json_vi_str
        df_news.loc[aid, "summary_en"] = json_en_str
        df_news.loc[aid, "catalyst_type"] = "administrative"
        df_news.loc[aid, "is_useful"] = False
        df_news.loc[aid, "rejection_reason"] = "Công bố thông tin tất toán dư nợ trái phiếu định kỳ, mang tính thủ tục hành chính và không kèm báo cáo tài chính trọng yếu."

        # Update df_en
        df_en.loc[df_en["article_id"] == aid, "summary_vi"] = json_vi_str
        df_en.loc[df_en["article_id"] == aid, "summary_en"] = json_en_str
        df_en.loc[df_en["article_id"] == aid, "catalyst_type"] = "administrative"
        df_en.loc[df_en["article_id"] == aid, "is_useful"] = False
        df_en.loc[df_en["article_id"] == aid, "rejection_reason"] = "Công bố thông tin tất toán dư nợ trái phiếu định kỳ, mang tính thủ tục hành chính và không kèm báo cáo tài chính trọng yếu."

    # -------------------------------------------------------------------------
    # STEP 3: Third-Party Custodian / Intermediary Gate (Tax freeze on customers)
    # -------------------------------------------------------------------------
    logging.info("Step 3: Enforcing third-party custodian gate (banks executing tax freeze/garnishment on customers)...")
    custodian_count = 0
    for idx in range(total_rows):
        r_ticker = df_en.iloc[idx]["ticker"]
        r_title = df_en.iloc[idx]["title"]
        r_content = df_en.iloc[idx]["content"]
        aid = df_en.iloc[idx]["article_id"]

        if is_third_party_custodian(r_ticker, r_title, r_content):
            custodian_count += 1
            reason = "Doanh nghiệp mục tiêu chỉ đóng vai trò ngân hàng/trung gian thanh toán thực hiện cưỡng chế tài khoản đối với bên thứ ba, không phải đối tượng chịu chế tài tài chính."
            
            df_en.at[idx, "is_useful"] = False
            df_en.at[idx, "catalyst_type"] = "administrative"
            df_en.at[idx, "relevance_scope"] = "incidental_mention"
            df_en.at[idx, "rejection_reason"] = reason

            df_news.loc[aid, "is_useful"] = False
            df_news.loc[aid, "catalyst_type"] = "administrative"
            df_news.loc[aid, "relevance_scope"] = "incidental_mention"
            df_news.loc[aid, "rejection_reason"] = reason

    logging.info(f"Third-Party Custodian Gate: Re-classified {custodian_count} custodian/intermediary articles to is_useful=False & relevance_scope='incidental_mention'.")

    # -------------------------------------------------------------------------
    # STEP 4: Entity Mismatch / Ticker Collision Gate (Châu Tinh Trì, AIG, Phú Nhuận)
    # -------------------------------------------------------------------------
    logging.info("Step 4: Reconciling relevance_scope for entity mismatches & ticker collisions...")
    entity_leak_count = 0
    for idx in range(total_rows):
        r_ticker = df_en.iloc[idx]["ticker"]
        r_title = df_en.iloc[idx]["title"]
        r_content = df_en.iloc[idx]["content"]
        aid = df_en.iloc[idx]["article_id"]
        reason = str(df_en.iloc[idx]["rejection_reason"])

        if is_obvious_ticker_leak_data(r_ticker, r_title, r_content) or any(k in reason.lower() for k in ["ngoại cảnh", "không thuộc về doanh nghiệp", "trùng khớp alias", "entity mismatch"]):
            entity_leak_count += 1
            rej_msg = f"Tin tức ngoại cảnh bị kéo nhầm do trùng khớp alias ('{r_ticker}'). Không thuộc về doanh nghiệp mục tiêu."
            df_en.at[idx, "is_useful"] = False
            df_en.at[idx, "catalyst_type"] = "administrative"
            df_en.at[idx, "relevance_scope"] = "irrelevant"
            df_en.at[idx, "rejection_reason"] = rej_msg

            df_news.loc[aid, "is_useful"] = False
            df_news.loc[aid, "catalyst_type"] = "administrative"
            df_news.loc[aid, "relevance_scope"] = "irrelevant"
            df_news.loc[aid, "rejection_reason"] = rej_msg

    logging.info(f"Entity Mismatch Gate: Reconciled {entity_leak_count} articles to relevance_scope='irrelevant'.")

    # -------------------------------------------------------------------------
    # STEP 5: Strict Audit & Disqualification of Non-Deal `deal_value_vnd`
    # -------------------------------------------------------------------------
    logging.info("Step 5: Auditing deal_value_vnd against non-deal triggers and requiring genuine corporate deal context...")
    disqualified_deals = 0
    kept_deals = 0

    new_feat_deal_val = []
    new_mask_deal_val = []
    new_prov_spans = []

    for idx in range(total_rows):
        val = df_en.iloc[idx]["feat_deal_value_vnd"]
        mask = df_en.iloc[idx]["mask_deal_value"]
        title = df_en.iloc[idx]["title"]
        r_scope = df_en.iloc[idx]["relevance_scope"]
        prov = df_en.iloc[idx]["provenance_spans"]

        # Parse provenance spans
        prov_dict = json.loads(prov) if isinstance(prov, str) else (prov.copy() if isinstance(prov, dict) else {})
        src_sentence = ""
        if isinstance(prov_dict, dict) and "deal_value_vnd" in prov_dict and isinstance(prov_dict["deal_value_vnd"], dict):
            src_sentence = prov_dict["deal_value_vnd"].get("source_sentence", "")

        # If relevance_scope is irrelevant or incidental_mention, never assign deal_value_vnd
        if r_scope in ["irrelevant", "incidental_mention"]:
            valid = False
        elif mask == 1:
            valid = is_valid_deal_value(val, title, src_sentence)
        else:
            valid = False

        if valid:
            kept_deals += 1
            new_feat_deal_val.append(val)
            new_mask_deal_val.append(1)
            new_prov_spans.append(prov_dict)
        else:
            if mask == 1:
                disqualified_deals += 1
            new_feat_deal_val.append(0.0)
            new_mask_deal_val.append(0)
            if isinstance(prov_dict, dict) and "deal_value_vnd" in prov_dict:
                prov_dict["deal_value_vnd"] = None
            new_prov_spans.append(prov_dict)

    df_en["feat_deal_value_vnd"] = new_feat_deal_val
    df_en["mask_deal_value"] = new_mask_deal_val
    df_en["provenance_spans"] = new_prov_spans
    logging.info(f"Deal Value Audit: Disqualified {disqualified_deals} invalid deal scalars (fees, taxes, wealth, non-deals). Kept {kept_deals} genuine corporate transactions.")

    # -------------------------------------------------------------------------
    # STEP 6: Full Summary & Reasoning Synchronization (Zero Stale Fields)
    # -------------------------------------------------------------------------
    logging.info("Step 6: Synchronizing all summary and grounded reasoning fields across enriched_news_v2...")
    vi_parsed = [parse_summary_json(s, lang="vi") for s in df_en["summary_vi"]]
    en_parsed = [parse_summary_json(s, lang="en") for s in df_en["summary_en"]]

    df_en["sum_event_vi"] = [p[0] for p in vi_parsed]
    df_en["sum_context_vi"] = [p[1] for p in vi_parsed]
    df_en["sum_transmission_vi"] = [p[2] for p in vi_parsed]
    df_en["text_summary_vi"] = [p[3] for p in vi_parsed]

    # Synchronize financial_mechanism & grounded_evidence strictly from summary_vi
    new_fin_mech = []
    new_grounded_ev = []
    for ctx, trans, ev in zip(df_en["sum_context_vi"], df_en["sum_transmission_vi"], df_en["sum_event_vi"]):
        mech = f"{ctx} | {trans}".strip(" |")
        new_fin_mech.append(mech)
        new_grounded_ev.append(np.array([ev], dtype=object) if ev else np.array([], dtype=object))

    df_en["financial_mechanism"] = new_fin_mech
    df_en["grounded_evidence"] = new_grounded_ev

    # English summary quadrillion precision
    vi_texts = df_en["summary_vi"].tolist()
    fixed_ev_en = [fix_quadrillion_precision(vi_texts[i], en_parsed[i][0]) for i in range(total_rows)]
    fixed_ctx_en = [fix_quadrillion_precision(vi_texts[i], en_parsed[i][1]) for i in range(total_rows)]
    fixed_trans_en = [fix_quadrillion_precision(vi_texts[i], en_parsed[i][2]) for i in range(total_rows)]
    fixed_text_en = [" ".join([p for p in [fixed_ev_en[i], fixed_ctx_en[i], fixed_trans_en[i]] if p]).strip() for i in range(total_rows)]

    df_en["sum_event_en"] = fixed_ev_en
    df_en["sum_context_en"] = fixed_ctx_en
    df_en["sum_transmission_en"] = fixed_trans_en
    df_en["text_summary_en"] = fixed_text_en

    # Synchronize metadata dict
    new_metadata = []
    for idx in range(total_rows):
        m = df_en.iloc[idx]["metadata"]
        m_dict = json.loads(m) if isinstance(m, str) else (m.copy() if isinstance(m, dict) else {})
        m_dict["is_useful"] = bool(df_en.iloc[idx]["is_useful"])
        m_dict["relevance_scope"] = str(df_en.iloc[idx]["relevance_scope"])
        m_dict["rejection_reason"] = str(df_en.iloc[idx]["rejection_reason"])
        new_metadata.append(m_dict)
    df_en["metadata"] = new_metadata

    # -------------------------------------------------------------------------
    # STEP 7: Save Scoped data/news.parquet (61,173 rows x 27 cols)
    # -------------------------------------------------------------------------
    logging.info(f"Step 7: Saving updated {news_path}...")
    # Update df_news numerical_features if deal_value_vnd was removed
    new_num_feats = []
    for idx in range(total_rows):
        nf = df_news.iloc[idx]["numerical_features"]
        nf_dict = json.loads(nf) if isinstance(nf, str) else (nf.copy() if isinstance(nf, dict) else {})
        if isinstance(nf_dict, dict) and "deal_value_vnd" in nf_dict:
            if df_en.iloc[idx]["mask_deal_value"] == 0:
                nf_dict.pop("deal_value_vnd", None)
        new_num_feats.append(nf_dict)
    df_news["numerical_features"] = new_num_feats

    # Sync relevance_scope, is_useful, catalyst_type, rejection_reason into df_news
    df_news["relevance_scope"] = df_en["relevance_scope"].values
    df_news["is_useful"] = df_en["is_useful"].values
    df_news["catalyst_type"] = df_en["catalyst_type"].values
    df_news["rejection_reason"] = df_en["rejection_reason"].values

    cols_news_27 = [
        'url', 'ticker', 'title', 'publish_time', 'source', 'content', 'is_useful',
        'category', 'rejection_reason', 'summary_vi', 'summary_en', 'status',
        'model_used', 'updated_at', 'cluster_id', 'is_representative', 'cluster_size',
        'log_cluster_size', 'media_burst_flag', 'cluster_source_diversity',
        'cluster_time_span_h', 'is_pre_market', 'lead_source', 'source_tier_score',
        'numerical_features', 'catalyst_type', 'relevance_scope'
    ]
    df_news_clean = df_news[cols_news_27].copy()
    df_news_clean.to_parquet(news_path, index=True)
    logging.info(f"Saved {news_path}: shape {df_news_clean.shape}")

    # -------------------------------------------------------------------------
    # STEP 8: Save data/enriched_news_v2.parquet (61,173 rows x 79 cols)
    # -------------------------------------------------------------------------
    logging.info(f"Step 8: Saving updated {enriched_path}...")
    cols_79 = [
        'article_id', 'ticker', 'relevance_scope', 'catalyst_type', 'is_useful',
        'rejection_reason', 'publish_time', 'date', 'source', 'url', 'title',
        'text_summary_vi', 'text_summary_en', 'sum_event_vi', 'sum_context_vi',
        'sum_transmission_vi', 'sum_event_en', 'sum_context_en', 'sum_transmission_en',
        'grounded_evidence', 'financial_mechanism', 'content', 'summary_vi',
        'summary_en', 'feat_net_profit_vnd', 'feat_revenue_vnd', 'feat_pre_tax_profit_vnd',
        'feat_yoy_growth_pct', 'feat_cash_dividend_pct', 'feat_stock_dividend_pct',
        'feat_shares_volume', 'feat_deal_value_vnd', 'feat_ownership_pct_target',
        'feat_ownership_pct_change', 'mask_net_profit', 'mask_revenue',
        'mask_pre_tax_profit', 'mask_yoy_growth', 'mask_cash_dividend',
        'mask_stock_dividend', 'mask_shares_volume', 'mask_deal_value',
        'mask_ownership_pct_target', 'mask_ownership_pct_change', 'tech_return_1d_pct',
        'tech_return_5d_pct', 'tech_return_20d_pct', 'tech_rsi_14', 'tech_vol_ratio_20d',
        'tech_price_vs_sma20_pct', 'tech_volatility_20d', 'tech_beta_60d',
        'tech_ohlcv_open', 'tech_ohlcv_high', 'tech_ohlcv_low', 'tech_ohlcv_close',
        'tech_ohlcv_volume', 'dim_fundamental', 'dim_short_term_sentiment',
        'dim_long_term_business', 'cluster_id', 'cluster_size', 'media_burst_flag',
        'is_pre_market', 'source_tier_score', 'target_forward_return_1d',
        'target_forward_return_5d', 'target_forward_return_20d', 'target_vnindex_return_5d',
        'target_excess_return_5d', 'target_abnormal_return_5d', 'target_risk_adjusted_return_5d',
        'target_direction', 'target_reaction_regime', 'provenance_spans', 'catalysts',
        'market_context', 'labels', 'metadata'
    ]
    df_en_clean = df_en[cols_79].copy()
    df_en_clean.to_parquet(enriched_path, index=False)
    logging.info(f"Saved {enriched_path}: shape {df_en_clean.shape}")

    # -------------------------------------------------------------------------
    # STEP 9: Re-export data/train_ready_useful_news_v2.parquet (Exact 79 cols)
    # -------------------------------------------------------------------------
    logging.info(f"Step 9: Re-exporting {train_path}...")
    df_train = df_en_clean[df_en_clean["is_useful"] == True].copy().reset_index(drop=True)
    df_train.to_parquet(train_path, index=False)
    logging.info(f"Saved {train_path}: shape {df_train.shape}")

    # -------------------------------------------------------------------------
    # SUMMARY REPORT
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("🏆 PHASE 2 NEWS QUALITY REMEDIATION AUDIT REPORT")
    print("=" * 70)
    print(f"1. news.parquet:                     {df_news_clean.shape}")
    print(f"2. enriched_news_v2.parquet:         {df_en_clean.shape}")
    print(f"3. train_ready_useful_news_v2:       {df_train.shape}")
    print(f"Exact 79-column schema match:        {list(df_en_clean.columns) == list(df_train.columns)}")
    print(f"Relevance Scopes Distribution:\n{df_en_clean['relevance_scope'].value_counts().to_string()}")
    print(f"Deal Values Active (mask=1):         {df_en_clean['mask_deal_value'].sum():,} articles")
    print("=" * 70)

if __name__ == "__main__":
    run_remediation_v2()
