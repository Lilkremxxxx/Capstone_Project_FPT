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

def export_train_ready_dataset():
    en_path = Path("data/enriched_news_v2.parquet")
    news_path = Path("data/news.parquet")
    out_path = Path("data/train_ready_useful_news_v2.parquet")

    logging.info(f"Loading {en_path} and {news_path}...")
    df_en = pd.read_parquet(en_path)
    df_news = pd.read_parquet(news_path)

    # 1. Filter Useful Articles (36,192 records)
    is_useful_mask = df_en["article_id"].map(df_news["is_useful"]) == True
    df_useful = df_en[is_useful_mask].copy().reset_index(drop=True)
    logging.info(f"Filtered useful articles: {len(df_useful)} / {len(df_en)}")

    # 2. Extract and Flatten Provenance Spans (Financial Features & Missingness Masks)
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
        for span_dict in df_useful["provenance_spans"]:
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
        df_useful[feat_col] = vals
        df_useful[mask_col] = masks

    # 3. Extract and Flatten Technical Context (market_context)
    tech_keys = [
        "return_1d_pct", "return_5d_pct", "return_20d_pct",
        "rsi_14", "vol_ratio_20d", "price_vs_sma20_pct",
        "volatility_20d", "beta_60d"
    ]
    ohlcv_keys = ["open", "high", "low", "close", "volume"]

    for k in tech_keys:
        col_name = f"tech_{k}"
        df_useful[col_name] = df_useful["market_context"].apply(
            lambda x: x.get("technical_features", {}).get(k) if isinstance(x, dict) and isinstance(x.get("technical_features"), dict) else np.nan
        )

    for k in ohlcv_keys:
        col_name = f"tech_ohlcv_{k}"
        df_useful[col_name] = df_useful["market_context"].apply(
            lambda x: x.get("ohlcv", {}).get(k) if isinstance(x, dict) and isinstance(x.get("ohlcv"), dict) else np.nan
        )

    # 4. Extract and Flatten Labels (labels)
    label_keys = [
        "forward_return_1d", "forward_return_5d", "forward_return_20d",
        "vnindex_return_5d", "excess_return_5d", "abnormal_return_5d",
        "risk_adjusted_return_5d", "direction", "reaction_regime"
    ]
    for k in label_keys:
        col_name = f"target_{k}"
        df_useful[col_name] = df_useful["labels"].apply(
            lambda x: x.get(k) if isinstance(x, dict) else None
        )

    # 5. Extract Impact Dimensions
    for k in ["fundamental", "short_term_sentiment", "long_term_business"]:
        df_useful[f"dim_{k}"] = df_useful["impact_dimensions"].apply(
            lambda x: x.get(k) if isinstance(x, dict) else None
        )

    # 6. Map Enrichments from df_news (Cluster info, summaries, pre-market, source tier)
    df_useful["summary_vi"] = df_useful["article_id"].map(df_news["summary_vi"])
    df_useful["summary_en"] = df_useful["article_id"].map(df_news["summary_en"])
    df_useful["relevance_scope"] = df_useful["article_id"].map(df_news["relevance_scope"]) if "relevance_scope" in df_news.columns else "company_specific"
    df_useful["cluster_id"] = df_useful["article_id"].map(df_news["cluster_id"])
    df_useful["cluster_size"] = df_useful["article_id"].map(df_news["cluster_size"])
    df_useful["media_burst_flag"] = df_useful["article_id"].map(df_news["media_burst_flag"])
    df_useful["is_pre_market"] = df_useful["article_id"].map(df_news["is_pre_market"])
    df_useful["source_tier_score"] = df_useful["article_id"].map(df_news["source_tier_score"])

    # 7. Parse & Flatten Structured Summaries into Natural Clean Text & Distinct Fields
    logging.info("Parsing structured summaries into clean natural text and distinct semantic columns...")
    vi_parsed = [parse_summary_json(s, lang="vi") for s in df_useful["summary_vi"]]
    df_useful["sum_event_vi"] = [p[0] for p in vi_parsed]
    df_useful["sum_context_vi"] = [p[1] for p in vi_parsed]
    df_useful["sum_transmission_vi"] = [p[2] for p in vi_parsed]
    df_useful["text_summary_vi"] = [p[3] for p in vi_parsed]

    en_parsed = [parse_summary_json(s, lang="en") for s in df_useful["summary_en"]]
    df_useful["sum_event_en"] = [p[0] for p in en_parsed]
    df_useful["sum_context_en"] = [p[1] for p in en_parsed]
    df_useful["sum_transmission_en"] = [p[2] for p in en_parsed]
    df_useful["text_summary_en"] = [p[3] for p in en_parsed]

    # 8. Reorder Columns for Optimal Machine Learning / DataLoader Access
    id_cols = ["article_id", "ticker", "relevance_scope", "publish_time", "date", "source", "url", "title"]
    clean_text_cols = [
        "text_summary_vi", "text_summary_en", 
        "sum_event_vi", "sum_context_vi", "sum_transmission_vi",
        "sum_event_en", "sum_context_en", "sum_transmission_en",
        "grounded_evidence", "financial_mechanism", "content"
    ]
    raw_summary_cols = ["summary_vi", "summary_en"]
    feat_cols = [c for c in df_useful.columns if c.startswith("feat_")]
    mask_cols = [c for c in df_useful.columns if c.startswith("mask_")]
    tech_cols = [c for c in df_useful.columns if c.startswith("tech_")]
    dim_cols = [c for c in df_useful.columns if c.startswith("dim_")]
    cluster_cols = ["cluster_id", "cluster_size", "media_burst_flag", "is_pre_market", "source_tier_score"]
    target_cols = [c for c in df_useful.columns if c.startswith("target_")]
    nested_cols = ["provenance_spans", "catalysts", "market_context", "labels", "metadata"]

    final_cols = id_cols + clean_text_cols + raw_summary_cols + feat_cols + mask_cols + tech_cols + dim_cols + cluster_cols + target_cols + nested_cols
    df_useful = df_useful[[c for c in final_cols if c in df_useful.columns]]

    logging.info(f"Saving train-ready dataset to {out_path}...")
    df_useful.to_parquet(out_path, index=False)
    logging.info(f"Done! Final train-ready dataset shape: {df_useful.shape}")

    # Sanity checks
    print("\n=== TRAIN-READY DATASET SANITY CHECK ===")
    print(f"Total Rows: {len(df_useful)}")
    print(f"Total Columns: {len(df_useful.columns)}")
    print("Sample text_summary_vi (first 150 chars):", repr(df_useful["text_summary_vi"].iloc[0][:150]))
    print("Sample text_summary_en (first 150 chars):", repr(df_useful["text_summary_en"].iloc[0][:150]))
    print("Empty rate of text_summary_vi:", (df_useful["text_summary_vi"] == "").mean())
    print("Empty rate of text_summary_en:", (df_useful["text_summary_en"] == "").mean())

if __name__ == "__main__":
    export_train_ready_dataset()
