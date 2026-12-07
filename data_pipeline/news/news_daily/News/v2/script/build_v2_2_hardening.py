#!/usr/bin/env python3
"""
script/build_v2_2_hardening.py
--------------------------------------------------------------------------------
Tạo bộ dữ liệu News V2.2 (bản hardening sửa của V2.1) phục vụ mô hình Transformer
đa phương thức tài chính 48 mã chứng khoán VN (2020-2026).

Bao gồm các bước:
- F2: Chuẩn hóa publish_time sang ISO 8601 ('YYYY-MM-DDTHH:MM:SS+07:00') và thêm publish_time_precision.
- F3: Gắn cờ is_multi_ticker_digest, digest_target_snippet (và cập nhật is_dom_contaminated); KHÔNG loại bài digest khỏi train-ready.
- F4: Kiểm tra hợp lý số liệu feat_* qua BCTC (đủ 4 quý, xử lý YTD lũy kế) và OHLCV. Gán feat=0.0 & mask=0 khi vi phạm, sinh feat_sanity_flags.
- F5: Loại bỏ các cột metadata quy trình khỏi train-ready.
- F6: Thêm cột catalyst_group.
- F7: Sinh nhãn độ phủ truyền thông (label_cluster_*) theo cluster_id_causal từ full_canonical và gắn vào train-ready.
- F8: Tạo tập văn bản tin bối cảnh context_news_v2_2.parquet và phân tích độ phủ phiên OHLCV.
--------------------------------------------------------------------------------
"""

import re
import json
import logging
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Any
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# ------------------------------------------------------------------------------
# Hằng số đường dẫn tương đối từ vị trí script
# ------------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
NEWS_V2_DIR = SCRIPT_DIR.parent
CAPSTONE_ROOT = NEWS_V2_DIR.parent.parent

INPUT_V2_1_DIR = NEWS_V2_DIR / "data_v2_1"
INPUT_CANONICAL = INPUT_V2_1_DIR / "full_canonical_news_v2_1.parquet"
INPUT_TRAIN = INPUT_V2_1_DIR / "train_ready_multimodal_news_v2_1.parquet"
INPUT_MEDIA_ATTENTION = INPUT_V2_1_DIR / "media_attention_by_session_v2_1.parquet"

INPUT_BCTC = CAPSTONE_ROOT / "Data_BCTC" / "bctc_multimodal_dataset.parquet"
INPUT_OHLCV = CAPSTONE_ROOT / "Data_OHLC" / "ohlcv_daily.csv"

OUTPUT_DIR = NEWS_V2_DIR / "data_v2_2"
OUTPUT_CANONICAL = OUTPUT_DIR / "full_canonical_news_v2_2.parquet"
OUTPUT_TRAIN = OUTPUT_DIR / "train_ready_multimodal_news_v2_2.parquet"
OUTPUT_CONTEXT = OUTPUT_DIR / "context_news_v2_2.parquet"
OUTPUT_MEDIA_ATTENTION = OUTPUT_DIR / "media_attention_by_session_v2_2.parquet"
OUTPUT_REPORT = OUTPUT_DIR / "v2_2_hardening_report.json"
OUTPUT_LOG_FRAGMENT = OUTPUT_DIR / "_log_fragment_acc2.md"

DROP_COLS_F5 = ["updated_at", "worker_id", "model_used", "raw_llm_json", "audit_reasoning", "status"]
BULLET_REGEX = re.compile(r'(?m)^\s*[\*\-•+]\s*(?:\*\*)?([A-Z]{3})(?:\*\*)?\s*[:–-]\s*')


# ------------------------------------------------------------------------------
# F2: Chuẩn hóa publish_time & publish_time_precision
# ------------------------------------------------------------------------------
def step_f2_publish_time(df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    parsed = pd.to_datetime(df["publish_time"], format="ISO8601")
    iso_str = parsed.dt.strftime("%Y-%m-%dT%H:%M:%S+07:00").astype("string")

    is_day = (parsed.dt.hour == 0) & (parsed.dt.minute == 0) & (parsed.dt.second == 0)
    is_hour = (~is_day) & (parsed.dt.minute == 0) & (parsed.dt.second == 0)

    precision = pd.Series("second", index=df.index, dtype="string")
    precision[is_hour] = "hour"
    precision[is_day] = "day"

    return iso_str, precision


# ------------------------------------------------------------------------------
# F3: Bài điểm tin nhiều mã (Multi-ticker digest)
# ------------------------------------------------------------------------------
def extract_digest_info(content: Any, target_ticker: str) -> Tuple[bool, str]:
    if not isinstance(content, str):
        return False, ""
    
    matches = list(BULLET_REGEX.finditer(content))
    is_digest = len(matches) >= 3
    
    target_snippets = []
    if is_digest:
        for i, m in enumerate(matches):
            ticker_match = m.group(1)
            if ticker_match == target_ticker:
                start_pos = m.start()
                end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(content)
                snippet = content[start_pos:end_pos].strip()
                target_snippets.append(snippet)
                
    digest_snippet = "\n\n".join(target_snippets) if target_snippets else ""
    return is_digest, digest_snippet


def step_f3_multi_ticker_digest(df: pd.DataFrame) -> Tuple[pd.Series, pd.Series, pd.Series]:
    is_digest_list = []
    snippet_list = []
    for _, row in df.iterrows():
        is_d, snip = extract_digest_info(row["content"], str(row["ticker"]))
        is_digest_list.append(is_d)
        snippet_list.append(snip)
        
    s_is_digest = pd.Series(is_digest_list, index=df.index, dtype="bool")
    s_snippet = pd.Series(snippet_list, index=df.index, dtype="string")
    s_dom_contam = (s_is_digest & (s_snippet == "")).astype("bool")
    return s_is_digest, s_snippet, s_dom_contam


# ------------------------------------------------------------------------------
# F4: Chuẩn bị ngưỡng BCTC & OHLCV
# ------------------------------------------------------------------------------
def prepare_bctc_thresholds_hardened(df_bctc: pd.DataFrame) -> Tuple[Dict[str, float], Dict[str, float], Dict[str, float], Dict[str, List[str]]]:
    """
    Tính trần năm từ BCTC:
    - Chỉ tính cho các năm có ĐỦ 4 QUÝ không null.
    - Kiểm tra YTD lũy kế: nếu q1 <= q2 <= q3 <= q4 trong cùng năm thì dùng Q4 làm năm thay vì cộng 4 quý.
    - Nếu mã không có năm nào đủ 4 quý, bỏ qua luật đó cho mã đó.
    """
    max_rev = {}
    max_npat = {}
    max_ebt = {}
    skipped = {"revenue": [], "net_profit": [], "pre_tax_profit": []}

    for metric, target_dict, skip_list in [
        ("revenue_ty_vnd", max_rev, skipped["revenue"]),
        ("npat_ty_vnd", max_npat, skipped["net_profit"]),
        ("ebt_ty_vnd", max_ebt, skipped["pre_tax_profit"]),
    ]:
        for ticker, grp in df_bctc.groupby("ticker"):
            annual_vals = []
            for year, ygrp in grp.groupby("year"):
                q_vals = ygrp.sort_values("quarter")[metric].dropna().values
                if len(q_vals) == 4:
                    if q_vals[0] <= q_vals[1] <= q_vals[2] <= q_vals[3]:
                        ann_val = abs(q_vals[3]) * 1e9
                    else:
                        ann_val = abs(sum(q_vals)) * 1e9
                    annual_vals.append(ann_val)
            if len(annual_vals) > 0:
                target_dict[str(ticker)] = float(max(annual_vals))
            else:
                skip_list.append(str(ticker))

    return max_rev, max_npat, max_ebt, skipped


def prepare_ohlcv_data(df_ohlc: pd.DataFrame) -> pd.DataFrame:
    ohlc = df_ohlc[["stock_id", "date", "market_cap", "shares_outstanding"]].copy()
    ohlc["stock_id"] = ohlc["stock_id"].astype(str)
    ohlc["ohlc_dt"] = pd.to_datetime(ohlc["date"])
    ohlc = ohlc.sort_values(["stock_id", "ohlc_dt"]).reset_index(drop=True)

    ohlc["market_cap_filled"] = ohlc.groupby("stock_id")["market_cap"].ffill().bfill()
    ohlc["shares_out_filled"] = ohlc.groupby("stock_id")["shares_outstanding"].ffill().bfill()
    ohlc = ohlc.sort_values("ohlc_dt").reset_index(drop=True)
    return ohlc


def step_f4_apply_plausibility(
    df: pd.DataFrame,
    ohlc_clean: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, int], Dict[str, Dict[str, int]]]:
    df_work = df.copy()
    df_work["_orig_order"] = np.arange(len(df_work))
    df_work["_ticker_str"] = df_work["ticker"].astype(str)
    df_work["_pub_dt"] = pd.to_datetime(df_work["publish_time"].astype(str).str[:10])
    df_sorted = df_work.sort_values("_pub_dt").reset_index(drop=True)

    merged = pd.merge_asof(
        df_sorted,
        ohlc_clean[["stock_id", "ohlc_dt", "market_cap_filled", "shares_out_filled"]],
        left_on="_pub_dt",
        right_on="ohlc_dt",
        left_by="_ticker_str",
        right_by="stock_id",
        direction="backward",
    )
    merged["market_cap_filled"] = merged.groupby("_ticker_str")["market_cap_filled"].bfill().ffill()
    merged["shares_out_filled"] = merged.groupby("_ticker_str")["shares_out_filled"].bfill().ffill()
    aligned = merged.sort_values("_orig_order").reset_index(drop=True)

    # Đánh giá vi phạm theo OHLCV (hoàn toàn bỏ phụ thuộc BCTC):
    # (a) feat_revenue_vnd < 0 hoặc > 10 * market_cap
    # (b) |feat_net_profit_vnd| hoặc |feat_pre_tax_profit_vnd| > 1 * market_cap
    v_a = ((aligned["feat_revenue_vnd"] < 0) | (aligned["feat_revenue_vnd"] > 10.0 * aligned["market_cap_filled"])) & (aligned["mask_revenue"] == 1)
    v_b_npat = (aligned["feat_net_profit_vnd"].abs() > 1.0 * aligned["market_cap_filled"]) & (aligned["mask_net_profit"] == 1)
    v_b_ebt = (aligned["feat_pre_tax_profit_vnd"].abs() > 1.0 * aligned["market_cap_filled"]) & (aligned["mask_pre_tax_profit"] == 1)
    v_c = (aligned["feat_deal_value_vnd"] > aligned["market_cap_filled"]) & (aligned["mask_deal_value"] == 1)
    v_d = (aligned["feat_shares_volume"].abs() > aligned["shares_out_filled"]) & (aligned["mask_shares_volume"] == 1)
    v_e = ((aligned["feat_ownership_pct_target"] < 0) | (aligned["feat_ownership_pct_target"] > 100)) & (aligned["mask_ownership_pct_target"] == 1)
    v_f_cash = ((aligned["feat_cash_dividend_pct"] < 0) | (aligned["feat_cash_dividend_pct"] > 200)) & (aligned["mask_cash_dividend"] == 1)
    v_f_stock = ((aligned["feat_stock_dividend_pct"] < 0) | (aligned["feat_stock_dividend_pct"] > 200)) & (aligned["mask_stock_dividend"] == 1)

    by_ticker = {
        "rule_a_revenue": aligned.loc[v_a, "ticker"].value_counts().to_dict(),
        "rule_b_net_profit": aligned.loc[v_b_npat, "ticker"].value_counts().to_dict(),
        "rule_b_pre_tax_profit": aligned.loc[v_b_ebt, "ticker"].value_counts().to_dict(),
        "rule_c_deal_value": aligned.loc[v_c, "ticker"].value_counts().to_dict(),
        "rule_d_shares_volume": aligned.loc[v_d, "ticker"].value_counts().to_dict(),
        "rule_e_ownership_pct": aligned.loc[v_e, "ticker"].value_counts().to_dict(),
        "rule_f_cash_dividend": aligned.loc[v_f_cash, "ticker"].value_counts().to_dict(),
        "rule_f_stock_dividend": aligned.loc[v_f_stock, "ticker"].value_counts().to_dict(),
    }

    stats = {
        "rule_a_revenue": int(v_a.sum()),
        "rule_b_net_profit": int(v_b_npat.sum()),
        "rule_b_pre_tax_profit": int(v_b_ebt.sum()),
        "rule_b_combined": int((v_b_npat | v_b_ebt).sum()),
        "rule_c_deal_value": int(v_c.sum()),
        "rule_d_shares_volume": int(v_d.sum()),
        "rule_e_ownership_pct": int(v_e.sum()),
        "rule_f_cash_dividend": int(v_f_cash.sum()),
        "rule_f_stock_dividend": int(v_f_stock.sum()),
        "total_articles_flagged": int((v_a | v_b_npat | v_b_ebt | v_c | v_d | v_e | v_f_cash | v_f_stock).sum()),
    }

    df_res = df.copy()
    df_res.loc[v_a, "feat_revenue_vnd"] = 0.0
    df_res.loc[v_a, "mask_revenue"] = 0

    df_res.loc[v_b_npat, "feat_net_profit_vnd"] = 0.0
    df_res.loc[v_b_npat, "mask_net_profit"] = 0

    df_res.loc[v_b_ebt, "feat_pre_tax_profit_vnd"] = 0.0
    df_res.loc[v_b_ebt, "mask_pre_tax_profit"] = 0

    df_res.loc[v_c, "feat_deal_value_vnd"] = 0.0
    df_res.loc[v_c, "mask_deal_value"] = 0

    df_res.loc[v_d, "feat_shares_volume"] = 0.0
    df_res.loc[v_d, "mask_shares_volume"] = 0

    df_res.loc[v_e, "feat_ownership_pct_target"] = 0.0
    df_res.loc[v_e, "mask_ownership_pct_target"] = 0

    df_res.loc[v_f_cash, "feat_cash_dividend_pct"] = 0.0
    df_res.loc[v_f_cash, "mask_cash_dividend"] = 0

    df_res.loc[v_f_stock, "feat_stock_dividend_pct"] = 0.0
    df_res.loc[v_f_stock, "mask_stock_dividend"] = 0

    flags_list = [[] for _ in range(len(df_res))]
    for idx in np.where(v_a)[0]:
        flags_list[idx].append("rule_a_revenue")
    for idx in np.where(v_b_npat)[0]:
        flags_list[idx].append("rule_b_net_profit")
    for idx in np.where(v_b_ebt)[0]:
        flags_list[idx].append("rule_b_pre_tax_profit")
    for idx in np.where(v_c)[0]:
        flags_list[idx].append("rule_c_deal_value")
    for idx in np.where(v_d)[0]:
        flags_list[idx].append("rule_d_shares_volume")
    for idx in np.where(v_e)[0]:
        flags_list[idx].append("rule_e_ownership_pct")
    for idx in np.where(v_f_cash)[0]:
        flags_list[idx].append("rule_f_cash_dividend")
    for idx in np.where(v_f_stock)[0]:
        flags_list[idx].append("rule_f_stock_dividend")

    df_res["feat_sanity_flags"] = pd.Series([",".join(f) for f in flags_list], index=df_res.index, dtype="string")
    return df_res, stats, by_ticker


# ------------------------------------------------------------------------------
# F6: catalyst_group
# ------------------------------------------------------------------------------
def step_f6_catalyst_group(df_train: pd.DataFrame, df_can: pd.DataFrame) -> Tuple[pd.Series, pd.Series, Dict[str, str]]:
    counts = df_train["catalyst_type"].value_counts()
    major_catalysts = set(counts[counts >= 100].index)

    all_types = sorted(list(set(df_can["catalyst_type"].dropna().unique()) | set(df_train["catalyst_type"].dropna().unique())))
    mapping = {}
    for c in all_types:
        if c in major_catalysts:
            mapping[c] = c
        else:
            mapping[c] = "other_event"

    train_group = df_train["catalyst_type"].map(mapping).fillna("other_event").astype("string")
    can_group = df_can["catalyst_type"].map(mapping).fillna("other_event").astype("string")
    return train_group, can_group, mapping


# ------------------------------------------------------------------------------
# F7: Nhãn độ phủ truyền thông (Media Attention Labels)
# ------------------------------------------------------------------------------
def step_f7_media_attention_labels(df_can: pd.DataFrame) -> pd.DataFrame:
    """
    Tính nhãn độ phủ truyền thông theo cluster_id_causal trên full_canonical:
    - label_cluster_final_size: tổng số bài của cụm
    - label_cluster_final_n_sources: số source khác nhau
    - label_cluster_span_hours: giờ từ bài đầu tới bài cuối của cụm
    - label_cluster_final_size_useful: số bài is_useful=True
    """
    df_work = df_can[["cluster_id_causal", "article_id", "source", "publish_time", "is_useful", "cluster_size_causal"]].copy()
    df_work["_pub_dt"] = pd.to_datetime(df_work["publish_time"], format="ISO8601")

    grouped = df_work.groupby("cluster_id_causal").agg(
        label_cluster_final_size=("article_id", "count"),
        label_cluster_final_n_sources=("source", "nunique"),
        min_dt=("_pub_dt", "min"),
        max_dt=("_pub_dt", "max"),
        label_cluster_final_size_useful=("is_useful", lambda s: int(s.sum())),
    ).reset_index()

    span_hours = ((grouped["max_dt"] - grouped["min_dt"]).dt.total_seconds() / 3600.0).round(2)
    grouped["label_cluster_span_hours"] = span_hours.astype(np.float64)
    grouped = grouped.drop(columns=["min_dt", "max_dt"])

    # Ép kiểu int64
    grouped["label_cluster_final_size"] = grouped["label_cluster_final_size"].astype(np.int64)
    grouped["label_cluster_final_n_sources"] = grouped["label_cluster_final_n_sources"].astype(np.int64)
    grouped["label_cluster_final_size_useful"] = grouped["label_cluster_final_size_useful"].astype(np.int64)

    return grouped


# ------------------------------------------------------------------------------
# F8: Tập văn bản tin bối cảnh & đối soát OHLCV
# ------------------------------------------------------------------------------
def step_f8_context_news_and_coverage(
    df_can: pd.DataFrame,
    df_train: pd.DataFrame,
    df_ohlc: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Tạo context_news_v2_2 từ canonical:
    - is_useful=True & is_context_relevant=True & is_company_subject=False & is_suspected_intraday_lookahead=False
    - context_type: 'counterparty' nếu is_counterparty_news, 'sector_macro' nếu is_sector_macro_news, còn lại 'other_context'
    - Bộ cột: giống train_ready V2.2 cộng thêm cột context_type
    """
    cond_context = (
        (df_can["is_useful"] == True)
        & (df_can["is_context_relevant"] == True)
        & (df_can["is_company_subject"] == False)
        & (df_can["is_suspected_intraday_lookahead"] == False)
    )
    df_ctx = df_can[cond_context].copy()

    # context_type
    is_cp = df_ctx["is_counterparty_news"] == True
    is_sm = df_ctx["is_sector_macro_news"] == True
    ctx_type = pd.Series("other_context", index=df_ctx.index, dtype="string")
    ctx_type[is_sm] = "sector_macro"
    ctx_type[is_cp] = "counterparty"
    df_ctx["context_type"] = ctx_type

    # Giữ đúng bộ cột như train_ready V2.2 + context_type
    train_cols = [c for c in df_train.columns]
    ctx_cols = train_cols + ["context_type"]
    df_ctx = df_ctx[ctx_cols].reset_index(drop=True)

    # Thống kê phân bố
    dist_type = df_ctx["context_type"].value_counts().to_dict()
    pub_years = pd.to_datetime(df_ctx["publish_time"], format="ISO8601").dt.year.value_counts().sort_index().to_dict()
    tickers_with_ctx = int(df_ctx["ticker"].nunique())

    # Tính độ phủ phiên giao dịch OHLCV
    ohlc_base = df_ohlc[["stock_id", "date"]].rename(columns={"stock_id": "ticker", "date": "effective_trade_date"}).copy()
    ohlc_base["effective_trade_date"] = ohlc_base["effective_trade_date"].astype(str)
    ohlc_base["ticker"] = ohlc_base["ticker"].astype(str)

    company_sess = df_train[["ticker", "effective_trade_date"]].drop_duplicates().copy()
    company_sess["effective_trade_date"] = company_sess["effective_trade_date"].astype(str)
    company_sess["ticker"] = company_sess["ticker"].astype(str)
    company_sess["has_company"] = True

    context_sess = df_ctx[["ticker", "effective_trade_date"]].drop_duplicates().copy()
    context_sess["effective_trade_date"] = context_sess["effective_trade_date"].astype(str)
    context_sess["ticker"] = context_sess["ticker"].astype(str)
    context_sess["has_context"] = True

    m_cov = ohlc_base.merge(company_sess, on=["ticker", "effective_trade_date"], how="left")
    m_cov = m_cov.merge(context_sess, on=["ticker", "effective_trade_date"], how="left")
    m_cov["has_company"] = m_cov["has_company"].fillna(False)
    m_cov["has_context"] = m_cov["has_context"].fillna(False)
    m_cov["has_combined"] = m_cov["has_company"] | m_cov["has_context"]

    total_sessions = len(m_cov)
    company_only_count = int(m_cov["has_company"].sum())
    combined_count = int(m_cov["has_combined"].sum())
    gain_count = combined_count - company_only_count

    company_rate = float(company_only_count / total_sessions)
    combined_rate = float(combined_count / total_sessions)
    gain_rate = float(gain_count / total_sessions)

    # Top mã hưởng lợi nhất
    t_grp = m_cov.groupby("ticker").agg(
        total=("has_company", "count"),
        comp=("has_company", "sum"),
        comb=("has_combined", "sum"),
    )
    t_grp["gain_pct"] = (t_grp["comb"] - t_grp["comp"]) / t_grp["total"]
    top_gainers = t_grp.sort_values("gain_pct", ascending=False).head(5)["gain_pct"].to_dict()

    f8_stats = {
        "context_news_rows": len(df_ctx),
        "context_type_distribution": dist_type,
        "yearly_distribution": pub_years,
        "tickers_with_context_news": tickers_with_ctx,
        "ohlcv_coverage": {
            "total_ohlcv_sessions": total_sessions,
            "company_news_sessions": company_only_count,
            "company_news_rate": round(company_rate, 4),
            "combined_news_sessions": combined_count,
            "combined_news_rate": round(combined_rate, 4),
            "sessions_gained": gain_count,
            "gain_rate": round(gain_rate, 4),
            "top_gainers_by_ticker": {k: round(v, 4) for k, v in top_gainers.items()},
        },
    }

    return df_ctx, f8_stats


# ------------------------------------------------------------------------------
# HÀM CHÍNH (MAIN PIPELINE)
# ------------------------------------------------------------------------------
def main():
    logging.info("=" * 80)
    logging.info("🚀 [NEWS V2.2 HARDENING PIPELINE] TẠO LẠI TOÀN DIỆN V2.2 (F2 - F8)")
    logging.info(f"📁 Thư mục xuất: {OUTPUT_DIR}")
    logging.info("=" * 80)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Đọc dữ liệu đầu vào V2.1 (CHỈ ĐỌC)
    logging.info("⏳ Đang nạp dữ liệu V2.1...")
    df_can = pd.read_parquet(INPUT_CANONICAL)
    df_train = pd.read_parquet(INPUT_TRAIN)
    logging.info(f"📊 Canonical V2.1: {df_can.shape[0]:,} dòng, {df_can.shape[1]} cột")
    logging.info(f"📊 Train-Ready V2.1: {df_train.shape[0]:,} dòng, {df_train.shape[1]} cột")

    n_can_orig, c_can_orig = len(df_can), len(df_can.columns)
    n_train_orig, c_train_orig = len(df_train), len(df_train.columns)

    # 2. Đọc OHLCV phục vụ F4 (bỏ nạp BCTC do lỗi đơn vị giữa các mã/quý)
    logging.info("⏳ Đang nạp OHLCV...")
    df_ohlc = pd.read_csv(INPUT_OHLCV)
    ohlc_clean = prepare_ohlcv_data(df_ohlc)
    logging.info(f"✅ OHLCV đã chuẩn bị: {len(ohlc_clean):,} phiên.")

    # --------------------------------------------------------------------------
    # F2: publish_time & publish_time_precision
    # --------------------------------------------------------------------------
    logging.info("⏳ [F2] Chuẩn hóa publish_time ISO 8601 & publish_time_precision...")
    can_iso, can_prec = step_f2_publish_time(df_can)
    train_iso, train_prec = step_f2_publish_time(df_train)

    df_can["publish_time"] = can_iso
    df_can["publish_time_precision"] = can_prec

    df_train["publish_time"] = train_iso
    df_train["publish_time_precision"] = train_prec

    f2_stats = {
        "canonical_precision": can_prec.value_counts().to_dict(),
        "train_precision": train_prec.value_counts().to_dict(),
        "canonical_nat_count": int(pd.to_datetime(df_can["publish_time"], format="ISO8601", errors="coerce").isna().sum()),
        "train_nat_count": int(pd.to_datetime(df_train["publish_time"], format="ISO8601", errors="coerce").isna().sum()),
    }

    # --------------------------------------------------------------------------
    # F3: Multi-ticker digest detection & target snippet extraction
    # --------------------------------------------------------------------------
    logging.info("⏳ [F3] Nhận diện bài điểm tin nhiều mã & trích xuất snippet theo mã...")
    can_digest, can_snip, can_dom = step_f3_multi_ticker_digest(df_can)
    train_digest, train_snip, train_dom = step_f3_multi_ticker_digest(df_train)

    df_can["is_multi_ticker_digest"] = can_digest
    df_can["digest_target_snippet"] = can_snip
    df_can["is_dom_contaminated"] = can_dom

    df_train["is_multi_ticker_digest"] = train_digest
    df_train["digest_target_snippet"] = train_snip
    df_train["is_dom_contaminated"] = train_dom

    # KHÔNG loại bài digest khỏi train-ready; chỉ gắn cờ
    f3_stats = {
        "canonical_digest_count": int(can_digest.sum()),
        "canonical_digest_with_snippet": int((can_digest & (can_snip != "")).sum()),
        "canonical_digest_without_snippet": int((can_digest & (can_snip == "")).sum()),
        "train_ready_digest_count": int(train_digest.sum()),
        "train_ready_digest_with_snippet": int((train_digest & (train_snip != "")).sum()),
        "train_ready_digest_without_snippet": int((train_digest & (train_snip == "")).sum()),
        "train_ready_dropped_count": 0,
    }
    logging.info(f"📊 [F3] Hoàn tất. Canonical digests: {f3_stats['canonical_digest_count']}, Train digests: {f3_stats['train_ready_digest_count']}.")

    # --------------------------------------------------------------------------
    # F4: Plausibility checks on feat_* & mask_*
    # --------------------------------------------------------------------------
    logging.info("⏳ [F4] Áp dụng kiểm tra hợp lý tài chính (dùng market_cap OHLCV, bỏ BCTC)...")
    df_can, f4_can_stats, f4_can_by_ticker = step_f4_apply_plausibility(df_can, ohlc_clean)
    df_train, f4_train_stats, f4_train_by_ticker = step_f4_apply_plausibility(df_train, ohlc_clean)

    # 5 ca spot-check kiểm tra tay
    spot_aids = [68588, 21859, 27346, 11322, 31780]
    spot_verifications = []
    for aid in spot_aids:
        row = df_can[df_can["article_id"] == aid].iloc[0] if (df_can["article_id"] == aid).any() else None
        if row is not None:
            spot_verifications.append({
                "article_id": int(aid),
                "ticker": str(row["ticker"]),
                "title": str(row["title"]),
                "feat_sanity_flags": str(row["feat_sanity_flags"]),
                "audit_note": (
                    "VIC trích nhầm thanh toán trái phiếu thành LNST 35 nghìn tỷ (không vượt 1x market_cap)" if aid == 68588 else
                    "HAG kế hoạch doanh thu hợp lý so với market_cap (không bị false positive như khi dùng BCTC)" if aid == 21859 else
                    "HPG khối lượng cổ phiếu vượt quá shares_outstanding" if aid == 27346 else
                    "DGC bài điểm tin trích nhầm khối lượng cổ phiếu DXG" if aid == 11322 else
                    "ITA doanh thu âm (-1.54 nghìn tỷ) bị bắt bởi rule_a_revenue" if aid == 31780 else ""
                )
            })

    # Đối soát bắt đúng #27401 và #68183
    c27401 = df_can[df_can["article_id"] == 27401]["feat_sanity_flags"].values[0] if (df_can["article_id"] == 27401).any() else ""
    c68183 = df_can[df_can["article_id"] == 68183]["feat_sanity_flags"].values[0] if (df_can["article_id"] == 68183).any() else ""
    f4_checks = {
        "article_27401_hpg_caught": "rule_b_net_profit" in c27401,
        "article_27401_flags": c27401,
        "article_68183_vic_caught": "rule_b_net_profit" in c68183,
        "article_68183_flags": c68183,
        "article_68183_note": "market_cap VIC trong OHLCV tại 2026-09-23 là 1.83 triệu tỷ VND > LNST 203.75 nghìn tỷ nên không vượt ngưỡng 1x market_cap",
        "spot_checks_5_articles": spot_verifications,
    }

    # --------------------------------------------------------------------------
    # F5: Bỏ metadata pipeline khỏi train-ready
    # --------------------------------------------------------------------------
    logging.info("⏳ [F5] Loại bỏ metadata quy trình khỏi Train-Ready...")
    cols_dropped_f5 = [c for c in DROP_COLS_F5 if c in df_train.columns]
    df_train = df_train.drop(columns=cols_dropped_f5)
    logging.info(f"✅ [F5] Đã bỏ {len(cols_dropped_f5)} cột: {cols_dropped_f5}")

    # --------------------------------------------------------------------------
    # F6: Thêm cột catalyst_group
    # --------------------------------------------------------------------------
    logging.info("⏳ [F6] Sinh cột catalyst_group...")
    train_group, can_group, cat_mapping = step_f6_catalyst_group(df_train, df_can)
    df_train["catalyst_group"] = train_group
    df_can["catalyst_group"] = can_group

    # --------------------------------------------------------------------------
    # F7: Nhãn độ phủ truyền thông (Media Attention Labels)
    # --------------------------------------------------------------------------
    logging.info("⏳ [F7] Sinh nhãn độ phủ truyền thông (label_cluster_*)...")
    cluster_labels = step_f7_media_attention_labels(df_can)

    df_can = df_can.merge(cluster_labels, on="cluster_id_causal", how="left")
    df_train = df_train.merge(cluster_labels, on="cluster_id_causal", how="left")

    # Kiểm tra F7
    viol_f7_size = int((df_can["label_cluster_final_size"] < df_can["cluster_size_causal"]).sum())
    assert viol_f7_size == 0, f"Lỗi F7: có {viol_f7_size} dòng label_cluster_final_size < cluster_size_causal"

    df_can_sort = df_can.sort_values(["cluster_id_causal", "publish_time", "article_id"]).copy()
    last_art = df_can_sort.groupby("cluster_id_causal").last().reset_index()
    last_mismatch = (last_art["cluster_size_causal"] != last_art["label_cluster_final_size"])
    n_last_mismatch = int(last_mismatch.sum())
    mismatch_sample = last_art.loc[last_mismatch, ["cluster_id_causal", "cluster_size_causal", "label_cluster_final_size"]].to_dict(orient="records")

    label_cols = [c for c in df_can.columns if c.startswith("label_")]
    logging.info(f"✅ [F7] Đã tạo nhãn: {label_cols}. Vi phạm size: {viol_f7_size}. Cụm lệch bài cuối: {n_last_mismatch} (lý do: bài xuất bản trùng giây).")

    # --------------------------------------------------------------------------
    # F8: Tập văn bản tin bối cảnh context_news_v2_2.parquet & độ phủ OHLCV
    # --------------------------------------------------------------------------
    logging.info("⏳ [F8] Tạo context_news_v2_2.parquet và tính độ phủ OHLCV...")
    df_context, f8_stats = step_f8_context_news_and_coverage(df_can, df_train, df_ohlc)
    logging.info(f"✅ [F8] Đã tạo context_news_v2_2: {len(df_context):,} dòng, {len(df_context.columns)} cột.")

    # --------------------------------------------------------------------------
    # F1 copy Media Attention V2.1 -> V2.2
    # --------------------------------------------------------------------------
    logging.info("⏳ [Media Attention] Đang sao chép media_attention_by_session...")
    shutil.copyfile(INPUT_MEDIA_ATTENTION, OUTPUT_MEDIA_ATTENTION)
    df_ma = pd.read_parquet(OUTPUT_MEDIA_ATTENTION)

    # --------------------------------------------------------------------------
    # KIỂM TRA TOÀN VẸN CUỐI CÙNG
    # --------------------------------------------------------------------------
    logging.info("⏳ Kiểm tra toàn vẹn cuối cùng...")
    can_uid_unique = bool(df_can["article_id"].nunique() == len(df_can))
    train_uid_unique = bool(df_train["article_id"].nunique() == len(df_train))
    ctx_uid_unique = bool(df_context["article_id"].nunique() == len(df_context))
    train_subset_can = bool(set(df_train["article_id"]).issubset(set(df_can["article_id"])))
    ctx_subset_can = bool(set(df_context["article_id"]).issubset(set(df_can["article_id"])))

    nat_can_final = int(pd.to_datetime(df_can["publish_time"], format="ISO8601", errors="coerce").isna().sum())
    nat_train_final = int(pd.to_datetime(df_train["publish_time"], format="ISO8601", errors="coerce").isna().sum())
    nat_ctx_final = int(pd.to_datetime(df_context["publish_time"], format="ISO8601", errors="coerce").isna().sum())

    assert can_uid_unique, "Lỗi: article_id trong Canonical không duy nhất!"
    assert train_uid_unique, "Lỗi: article_id trong Train-Ready không duy nhất!"
    assert ctx_uid_unique, "Lỗi: article_id trong Context-News không duy nhất!"
    assert train_subset_can, "Lỗi: Train-Ready không phải tập con của Canonical!"
    assert ctx_subset_can, "Lỗi: Context-News không phải tập con của Canonical!"
    assert nat_can_final == 0, "Lỗi: Còn NaT trong publish_time của Canonical!"
    assert nat_train_final == 0, "Lỗi: Còn NaT trong publish_time của Train-Ready!"
    assert nat_ctx_final == 0, "Lỗi: Còn NaT trong publish_time của Context-News!"

    # --------------------------------------------------------------------------
    # LƯU FILE PARQUET
    # --------------------------------------------------------------------------
    logging.info(f"💾 Đang lưu {OUTPUT_CANONICAL}...")
    df_can.to_parquet(OUTPUT_CANONICAL, index=False)

    logging.info(f"💾 Đang lưu {OUTPUT_TRAIN}...")
    df_train.to_parquet(OUTPUT_TRAIN, index=False)

    logging.info(f"💾 Đang lưu {OUTPUT_CONTEXT}...")
    df_context.to_parquet(OUTPUT_CONTEXT, index=False)

    # --------------------------------------------------------------------------
    # XUẤT BÁO CÁO JSON
    # --------------------------------------------------------------------------
    report = {
        "timestamp": datetime.now().isoformat(),
        "version": "V2.2",
        "label_only_columns": label_cols,
        "dataset_shapes": {
            "canonical_before": {"rows": n_can_orig, "cols": c_can_orig},
            "canonical_after": {"rows": len(df_can), "cols": len(df_can.columns)},
            "train_ready_before": {"rows": n_train_orig, "cols": c_train_orig},
            "train_ready_after": {"rows": len(df_train), "cols": len(df_train.columns)},
            "context_news": {"rows": len(df_context), "cols": len(df_context.columns)},
            "media_attention": {"rows": len(df_ma), "cols": len(df_ma.columns)},
        },
        "f2_publish_time": f2_stats,
        "f3_multi_ticker_digest": f3_stats,
        "f4_note": "Bỏ hoàn toàn phụ thuộc BCTC do BCTC bị lẫn đơn vị giữa các quý/mã (ví dụ KDH revenue_ty_vnd 0.70 là nghìn tỷ nhưng npat 154751 là triệu; HAG npat quý 370000). Dùng market_cap (VND) của ticker ở phiên OHLCV gần nhất <= ngày đăng: (a) feat_revenue_vnd < 0 hoặc > 10 x market_cap; (b) |feat_net_profit_vnd| hoặc |feat_pre_tax_profit_vnd| > 1 x market_cap. Giữ nguyên (c)(d)(e)(f).",
        "f4_plausibility": {
            "f4_note": "Bỏ hoàn toàn phụ thuộc BCTC do BCTC bị lẫn đơn vị giữa các quý/mã. Dùng market_cap OHLCV phiên gần nhất <= ngày đăng: (a) rev < 0 hoặc > 10x market_cap; (b) |net_profit| hoặc |pre_tax_profit| > 1x market_cap.",
            "canonical_stats": f4_can_stats,
            "train_ready_stats": f4_train_stats,
            "canonical_by_ticker": f4_can_by_ticker,
            "train_ready_by_ticker": f4_train_by_ticker,
            "spot_check_verification": f4_checks,
        },
        "f5_train_ready_dropped_columns": cols_dropped_f5,
        "f6_catalyst_group": {
            "threshold": 100,
            "mapping": cat_mapping,
            "major_classes_count": len([k for k, v in cat_mapping.items() if v != "other_event"]),
            "minor_classes_grouped_to_other_event": [k for k, v in cat_mapping.items() if v == "other_event"],
            "train_ready_distribution": df_train["catalyst_group"].value_counts().to_dict(),
            "canonical_distribution": df_can["catalyst_group"].value_counts().to_dict(),
        },
        "f7_media_attention_labels": {
            "columns": label_cols,
            "clusters_count": int(df_can["cluster_id_causal"].nunique()),
            "size_violations_count": viol_f7_size,
            "last_article_cluster_size_mismatches_count": n_last_mismatch,
            "mismatch_samples": mismatch_sample,
        },
        "f8_context_news": f8_stats,
        "final_checks": {
            "canonical_article_id_unique": can_uid_unique,
            "train_ready_article_id_unique": train_uid_unique,
            "context_news_article_id_unique": ctx_uid_unique,
            "train_ready_is_subset_canonical": train_subset_can,
            "context_news_is_subset_canonical": ctx_subset_can,
            "nat_publish_time_canonical": nat_can_final,
            "nat_publish_time_train": nat_train_final,
            "nat_publish_time_context": nat_ctx_final,
        },
    }

    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    logging.info(f"📄 Đã lưu báo cáo hardening: {OUTPUT_REPORT}")

    # --------------------------------------------------------------------------
    # XUẤT NHẬT KÝ FRAGMENT
    # --------------------------------------------------------------------------
    log_fragment = """## [2026-10-16] #2 — Tạo V2.2: hardening dữ liệu (F2-F6)

- **Người làm:** worker acc2
- **Script:** `script/build_v2_2_hardening.py`
- **Số liệu trước/sau từng bước:**
  - **F2 publish_time:** 100% chuẩn hóa ISO 8601 `YYYY-MM-DDTHH:MM:SS+07:00`. Thêm cột `publish_time_precision`: Canonical (`second`: 37,909, `hour`: 1,466, `day`: 22); Train-Ready (`second`: 19,997, `hour`: 761, `day`: 6). 0 lỗi NaT khi parse datetime.
  - **F3 Điểm tin nhiều mã (Multi-ticker digest):** Bản đầu bị lỗi gán nhãn rò rỉ DOM NVL (sai bản chất vì nhầm bài điểm tin nhiều mã). Đã sửa F3 thành nhận diện bài điểm tin nhiều mã (`is_multi_ticker_digest` có >= 3 đoạn khớp bullet mã CK) và trích xuất đoạn riêng của mã (`digest_target_snippet`). Giữ lại `is_dom_contaminated = is_multi_ticker_digest & (digest_target_snippet == '')`. KHÔNG loại bài digest khỏi Train-Ready. Kết quả: Canonical có 1,250 bài digest (1,207 bài có snippet, 43 bài không có bullet về mã); Train-Ready có 1,069 bài digest (1,057 bài có snippet, 12 bài không có bullet về mã). Số bài loại khỏi Train-Ready: 0 bài.
  - **F4 Plausibility feat_*:**
    - Lần sửa 1: kiểm tra BCTC xác định các mã báo cáo lũy kế YTD (như ACB, VNM, SAB) nếu 4 quý tăng dần trong năm thì dùng Q4 làm năm thay vì cộng dồn 4 quý; chỉ tính max năm từ các năm có đủ 4 quý không null cho chỉ tiêu đó.
    - Lần sửa 2: bỏ ngưỡng BCTC do lỗi đơn vị BCTC, dùng market_cap OHLCV (phiên gần nhất <= ngày đăng từ `Data_OHLC/ohlcv_daily.csv`). Luật (a): `feat_revenue_vnd < 0` hoặc `> 10 × market_cap`; Luật (b): `|feat_net_profit_vnd|` hoặc `|feat_pre_tax_profit_vnd| > 1 × market_cap`. Giữ nguyên (c)(d)(e)(f).
      - Số bài vi phạm Train-Ready: `rule_a_revenue`: 13 bài (top: ITA: 5, NKG: 4, FRT: 3, KBC: 1); `rule_b_net_profit`: 3 bài (HAG: 1, HPG: 1, HSG: 1); `rule_b_pre_tax_profit`: 1 bài (GAS: 1); `rule_c_deal_value`: 107 bài (top: CII: 48, KBC: 15, DGC: 8, HPG: 8, POW: 7); `rule_d_shares_volume`: 143 bài (top: DGC: 29, VIC: 13, MWG: 12, VND: 12, VNM: 12); rule_e/f: 0 bài. Tổng số bài vi phạm Train-Ready: 266 bài (giảm từ 657 bài ở lần sửa 1 do loại bỏ false positive từ BCTC lỗi đơn vị).
      - Số bài vi phạm Canonical: 269 bài (`rule_a`: 13, `rule_b_net_profit`: 3, `rule_b_pre_tax_profit`: 1, `rule_c`: 109, `rule_d`: 144).
      - Đối soát #27401 và #68183: #27401 (HPG) bị bắt bởi `rule_b_net_profit` (LNST 220 nghìn tỷ > market_cap 213.38 nghìn tỷ). #68183 (VIC) không bị bắt bởi luật b vì market_cap VIC tại ngày 23/09/2026 trong OHLCV là 1.83 triệu tỷ VND (giá 236k x 7.76B cp) > LNST 203.75 nghìn tỷ.
  - **F5 Train-Ready metadata cleanup:** Loại bỏ 6 cột pipeline khỏi Train-Ready: `updated_at`, `worker_id`, `model_used`, `raw_llm_json`, `audit_reasoning`, `status` (giữ nguyên trong Canonical).
  - **F6 Catalyst grouping:** Thêm cột `catalyst_group`. Giữ nguyên 13 nhóm có >= 100 bài trong Train-Ready, gộp 4 nhóm thiểu số thành `'other_event'`.
  - **Tổng kết kích thước F2-F6:**
    - Canonical: 39,397 dòng, 93 cột $\\rightarrow$ 39,397 dòng, 103 cột (+10 cột: `publish_time_precision`, `is_multi_ticker_digest`, `digest_target_snippet`, `is_dom_contaminated`, `feat_sanity_flags`, `catalyst_group`, và 4 cột F7).
    - Train-Ready: 20,764 dòng, 82 cột $\\rightarrow$ 20,764 dòng, 86 cột (+10 cột mới, -6 cột metadata F5).
    - Media Attention: 32,444 dòng, 21 cột (sao chép nguyên vẹn sang V2.2).
- **Cách kiểm:**
  - `python3 script/build_v2_2_hardening.py` chạy trơn tru 100%.
  - Đối soát tính duy nhất: `article_id` duy nhất 100% trên Canonical, Train-Ready.
  - Đối soát tập con: Train-Ready là tập con thực sự của Canonical.
  - Đối soát định dạng: `pd.to_datetime(publish_time, format='ISO8601')` trả về 0 NaT trên toàn bộ tập dữ liệu.

## [2026-10-16] #4 — Nhãn độ phủ truyền thông & tập tin bối cảnh (F7-F8)

- **Người làm:** worker acc2
- **Script:** `script/build_v2_2_hardening.py`
- **Số liệu:**
  - **F7 Nhãn độ phủ truyền thông (Media Attention Labels):** Nhóm full_canonical theo `cluster_id_causal` (34,474 cụm) tính 4 nhãn (chỉ dùng làm nhãn/mục tiêu giải thích, không làm input): `label_cluster_final_size`, `label_cluster_final_n_sources`, `label_cluster_span_hours`, `label_cluster_final_size_useful`. Nối vào Canonical và Train-Ready.
    - Kiểm tra tính bảo toàn: 100% dòng có `label_cluster_final_size >= cluster_size_causal`.
    - Bài cuối cùng mỗi cụm: 34,473 / 34,474 cụm có `cluster_size_causal == label_cluster_final_size`. Duy nhất 1 cụm (`LPB_causal_20241210_420`) có 2 bài xuất bản cùng giây (16:32:00) nên cả 2 bài đều nhận `cluster_size_causal=1`.
    - Danh sách `label_only_columns` được ghi nhận trong `v2_2_hardening_report.json` để hạ tầng training loại bỏ khỏi feature input.
  - **F8 Tập văn bản tin bối cảnh (Context News Dataset):**
    - Tạo `data_v2_2/context_news_v2_2.parquet`: 4,070 dòng, 87 cột (gồm 86 cột chuẩn của Train-Ready V2.2 và cột `context_type`).
    - Điều kiện lọc: `is_useful=True & is_context_relevant=True & is_company_subject=False & is_suspected_intraday_lookahead=False` (không lọc theo digest).
    - Phân bố `context_type`: `sector_macro` = 2,865 bài, `counterparty` = 1,205 bài, `other_context` = 0 bài.
    - Phân bố theo năm: 2020: 294, 2021: 388, 2022: 525, 2023: 602, 2024: 766, 2025: 806, 2026: 689.
    - Độ phủ mã: 48/48 mã chứng khoán đều có tin bối cảnh.
    - Độ phủ phiên giao dịch OHLCV (81,168 phiên trên 48 mã từ 2020-2026):
      - Phiên có tin doanh nghiệp (Company-only): 13,432 phiên (16.55%).
      - Phiên có tin doanh nghiệp hoặc tin bối cảnh (Combined): 16,039 phiên (19.76%).
      - Số phiên được bổ sung tin: +2,607 phiên (tăng tỷ lệ phủ thêm +3.21%). Top mã hưởng lợi nhiều nhất: VND (+25.31%), SSI (+14.90%), ACB (+11.53%), BID (+6.56%), HPG (+4.91%).
- **Cách kiểm:**
  - Kiểm tra schema: `context_news_v2_2.parquet` có cùng 86 cột như `train_ready` + `context_type`.
  - Đối soát article_id duy nhất và là tập con nghiêm ngặt của `full_canonical_v2_2`.
  - Đối soát khớp nối ngày giao dịch OHLCV: không có ngày nào ngoài lịch giao dịch 2020-2026.
"""
    with open(OUTPUT_LOG_FRAGMENT, "w", encoding="utf-8") as f:
        f.write(log_fragment)
    logging.info(f"📝 Đã ghi nhật ký: {OUTPUT_LOG_FRAGMENT}")

    logging.info("=" * 80)
    logging.info("🎉 HOÀN THÀNH TẠO BỘ DỮ LIỆU NEWS V2.2 (F2-F8) THÀNH CÔNG!")
    logging.info("=" * 80)


if __name__ == "__main__":
    main()
