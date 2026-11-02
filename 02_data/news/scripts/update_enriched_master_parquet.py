import pandas as pd
import numpy as np
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def parse_summary_json(json_str, lang="vi"):
    if not isinstance(json_str, str) or not json_str.strip():
        return "", "", "", ""
    try:
        d = json.loads(json_str)
    except Exception:
        return json_str, "", "", json_str
    
    if not isinstance(d, dict):
        return str(d), "", "", str(d)

    if lang == "vi":
        ev = (d.get("su_kien_va_thuc_the") or d.get("event_and_entities") or 
              d.get("su_kien_va_thuc_THE") or d.get("su_kien_va_thuc_text") or 
              d.get("su_kien_va_cho_thue") or "")
        ctx = (d.get("sac_thai_chien_luoc") or d.get("strategic_context") or 
               d.get("sec_thai_chien_luoc") or d.get("sac_thai_chien_luộc") or "")
        trans = (d.get("kenh_truyen_dan_thi_truong") or d.get("market_transmission_channel") or 
                 d.get("kenh_truyen_dan_thi_trung") or d.get("kenh_truyen_dan_thi_troong") or 
                 d.get("kenh_truyen_dan_thi_triong") or d.get("kenh_truyen_dan_thi_truoc") or "")
    else:
        ev = d.get("event_and_entities") or d.get("su_kien_va_thuc_the") or ""
        ctx = d.get("strategic_context") or d.get("sac_thai_chien_luoc") or ""
        trans = (d.get("market_transmission_channel") or d.get("kenh_truyen_dan_thi_truong") or 
                 d.get("kenh_transmission_channel") or "")

    ev, ctx, trans = str(ev).strip(), str(ctx).strip(), str(trans).strip()
    full_text = " ".join([part for part in [ev, ctx, trans] if part]).strip()
    return ev, ctx, trans, full_text

def update_master_parquet():
    en_path = Path("data/enriched_news_v2.parquet")
    news_path = Path("data/news.parquet")

    logging.info(f"Loading {en_path} and {news_path}...")
    df_en = pd.read_parquet(en_path)
    df_news = pd.read_parquet(news_path)

    logging.info(f"Total articles in df_en: {len(df_en)}")

    # 1. Map is_useful, rejection_reason & news metadata from df_news
    logging.info("Mapping news metadata and rejection info...")
    df_en["is_useful"] = df_en["article_id"].map(df_news["is_useful"]).astype(bool)
    df_en["rejection_reason"] = df_en["article_id"].map(df_news["rejection_reason"]).fillna("")
    df_en["summary_vi"] = df_en["article_id"].map(df_news["summary_vi"])
    df_en["summary_en"] = df_en["article_id"].map(df_news["summary_en"])
    df_en["content"] = df_en["article_id"].map(df_news["content"]).fillna(df_en["content"])
    df_en["catalyst_type"] = df_en["article_id"].map(df_news["catalyst_type"]).fillna("other")
    df_en["relevance_scope"] = df_en["article_id"].map(df_news["relevance_scope"]).fillna("company_specific")
    df_en["cluster_id"] = df_en["article_id"].map(df_news["cluster_id"])
    df_en["cluster_size"] = df_en["article_id"].map(df_news["cluster_size"])
    df_en["media_burst_flag"] = df_en["article_id"].map(df_news["media_burst_flag"])
    df_en["is_pre_market"] = df_en["article_id"].map(df_news["is_pre_market"])
    df_en["source_tier_score"] = df_en["article_id"].map(df_news["source_tier_score"])

    # 2. Extract and Flatten Provenance Spans
    if "feat_net_profit_vnd" not in df_en.columns:
        logging.info("Flattening financial features and missingness masks...")
        target_spans = [
            ("net_profit_vnd", "feat_net_profit_vnd", "mask_net_profit"),
            ("revenue_vnd", "feat_revenue_vnd", "mask_revenue"),
            ("pre_tax_profit_vnd", "feat_pre_tax_profit_vnd", "mask_pre_tax_profit"),
            ("yoy_growth_pct", "feat_yoy_growth_pct", "mask_yoy_growth"),
            ("cash_dividend_pct", "feat_cash_dividend_pct", "mask_cash_dividend"),
            ("stock_dividend_pct", "feat_stock_dividend_pct", "mask_stock_dividend"),
            ("shares_volume", "feat_shares_volume", "mask_shares_volume"),
            ("deal_value_vnd", "feat_deal_value_vnd", "mask_deal_value"),
            ("ownership_pct_target", "feat_ownership_pct_target", "mask_ownership_pct_target"),
            ("ownership_pct_change", "feat_ownership_pct_change", "mask_ownership_pct_change"),
        ]

        for raw_k, feat_col, mask_col in target_spans:
            vals = []
            masks = []
            for item_raw in df_en["provenance_spans"]:
                span_dict = json.loads(item_raw) if isinstance(item_raw, str) else item_raw
                if isinstance(span_dict, dict) and raw_k in span_dict and span_dict[raw_k] is not None:
                    item = span_dict[raw_k]
                    v = item.get("value") if isinstance(item, dict) else item
                    if v is not None and not pd.isna(v):
                        vals.append(float(v))
                        masks.append(1)
                    else:
                        vals.append(0.0)
                        masks.append(0)
                else:
                    vals.append(0.0)
                    masks.append(0)
            df_en[feat_col] = vals
            df_en[mask_col] = masks

    # 3. Extract and Flatten Technical Context
    if "tech_return_1d_pct" not in df_en.columns:
        logging.info("Flattening technical indicators...")
        tech_keys = [
            "return_1d_pct", "return_5d_pct", "return_20d_pct",
            "rsi_14", "vol_ratio_20d", "price_vs_sma20_pct",
            "volatility_20d", "beta_60d"
        ]
        ohlcv_keys = ["open", "high", "low", "close", "volume"]

        for k in tech_keys:
            col_name = f"tech_{k}"
            df_en[col_name] = df_en["market_context"].apply(
                lambda x: (json.loads(x) if isinstance(x, str) else x).get("technical_features", {}).get(k) if isinstance(x, (dict, str)) else np.nan
            )

        for k in ohlcv_keys:
            col_name = f"tech_ohlcv_{k}"
            df_en[col_name] = df_en["market_context"].apply(
                lambda x: (json.loads(x) if isinstance(x, str) else x).get("ohlcv", {}).get(k) if isinstance(x, (dict, str)) else np.nan
            )

    # 4. Extract and Flatten Targets
    if "target_forward_return_1d" not in df_en.columns:
        logging.info("Flattening targets and labels...")
        label_keys = [
            "forward_return_1d", "forward_return_5d", "forward_return_20d",
            "vnindex_return_5d", "excess_return_5d", "abnormal_return_5d",
            "risk_adjusted_return_5d", "direction", "reaction_regime"
        ]
        for k in label_keys:
            col_name = f"target_{k}"
            df_en[col_name] = df_en["labels"].apply(
                lambda x: (json.loads(x) if isinstance(x, str) else x).get(k) if isinstance(x, (dict, str)) else None
            )

    # 5. Extract Impact Dimensions
    if "dim_fundamental" not in df_en.columns and "impact_dimensions" in df_en.columns:
        for k in ["fundamental", "short_term_sentiment", "long_term_business"]:
            df_en[f"dim_{k}"] = df_en["impact_dimensions"].apply(
                lambda x: (json.loads(x) if isinstance(x, str) else x).get(k) if isinstance(x, (dict, str)) else None
            )

    # 6. Parse Summaries
    logging.info("Parsing summaries into clean natural text...")
    vi_parsed = [parse_summary_json(s, lang="vi") for s in df_en["summary_vi"]]
    df_en["sum_event_vi"] = [p[0] for p in vi_parsed]
    df_en["sum_context_vi"] = [p[1] for p in vi_parsed]
    df_en["sum_transmission_vi"] = [p[2] for p in vi_parsed]
    df_en["text_summary_vi"] = [p[3] for p in vi_parsed]

    en_parsed = [parse_summary_json(s, lang="en") for s in df_en["summary_en"]]
    raw_ev_en = [p[0] for p in en_parsed]
    raw_ctx_en = [p[1] for p in en_parsed]
    raw_trans_en = [p[2] for p in en_parsed]

    # Apply precision quadrillion fix on English summaries
    import re
    def _fix_quad(vi_text, en_text):
        if not vi_text or not en_text:
            return en_text
        vi_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*triệu\s+tỷ", str(vi_text), flags=re.I)
        res = str(en_text)
        for num_str in vi_matches:
            num_norm = num_str.replace(",", ".")
            num_pat = re.escape(num_norm).replace(r"\.", r"[.,]")
            pat = rf"\b({num_pat})\s*trillion\b"
            res = re.sub(pat, r"\1 quadrillion", res, flags=re.I)
        return res

    vi_texts = df_en["summary_vi"].tolist()
    fixed_ev = [_fix_quad(vi_texts[i], raw_ev_en[i]) for i in range(len(df_en))]
    fixed_ctx = [_fix_quad(vi_texts[i], raw_ctx_en[i]) for i in range(len(df_en))]
    fixed_trans = [_fix_quad(vi_texts[i], raw_trans_en[i]) for i in range(len(df_en))]

    df_en["sum_event_en"] = fixed_ev
    df_en["sum_context_en"] = fixed_ctx
    df_en["sum_transmission_en"] = fixed_trans
    df_en["text_summary_en"] = [" ".join([p for p in [fixed_ev[i], fixed_ctx[i], fixed_trans[i]] if p]).strip() for i in range(len(df_en))]

    # 7. Reorder Columns for Database / SQL Cleanliness (EXACTLY 79 COLUMNS)
    id_cols = [
        "article_id", "ticker", "relevance_scope", "catalyst_type",
        "is_useful", "rejection_reason", "publish_time", "date",
        "source", "url", "title"
    ]
    clean_text_cols = [
        "text_summary_vi", "text_summary_en", 
        "sum_event_vi", "sum_context_vi", "sum_transmission_vi",
        "sum_event_en", "sum_context_en", "sum_transmission_en",
        "grounded_evidence", "financial_mechanism", "content"
    ]
    raw_summary_cols = ["summary_vi", "summary_en"]
    feat_cols = [c for c in df_en.columns if c.startswith("feat_")]
    mask_cols = [c for c in df_en.columns if c.startswith("mask_")]
    tech_cols = [c for c in df_en.columns if c.startswith("tech_")]
    dim_cols = [c for c in df_en.columns if c.startswith("dim_")]
    cluster_cols = ["cluster_id", "cluster_size", "media_burst_flag", "is_pre_market", "source_tier_score"]
    target_cols = [c for c in df_en.columns if c.startswith("target_")]
    nested_cols = ["provenance_spans", "catalysts", "market_context", "labels", "metadata"]

    final_cols = id_cols + clean_text_cols + raw_summary_cols + feat_cols + mask_cols + tech_cols + dim_cols + cluster_cols + target_cols + nested_cols
    df_en = df_en[[c for c in final_cols if c in df_en.columns]]

    logging.info(f"Saving database-ready master table to {en_path}...")
    df_en.to_parquet(en_path, index=False)
    logging.info(f"Done! Final master enriched table shape: {df_en.shape}")

    print("\n=== MASTER DATABASE TABLE SANITY CHECK ===")
    print(f"Total Rows: {len(df_en)}")
    print(f"Total Columns: {len(df_en.columns)}")
    print("\nis_useful distribution:")
    print(df_en["is_useful"].value_counts(dropna=False))
    print("\nTop rejection reasons:")
    print(df_en[df_en["is_useful"] == False]["rejection_reason"].value_counts().head(3))

if __name__ == "__main__":
    update_master_parquet()
