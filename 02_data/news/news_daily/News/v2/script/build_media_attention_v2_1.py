#!/usr/bin/env python3
"""
v2/script/build_media_attention_v2_1.py
--------------------------------------------------------------------------------
Bản nâng cấp V2.1 Final: Bảng Độ Phủ Truyền Thông Điểm Thời Gian (Media Attention Stream).

Sửa đổi kỹ thuật chốt chặn:
1. Tính total_context_volume theo HỢP TẬP HỢP (Union of Distinct Articles):
   - Thay vì cộng số học (n_cp + n_sec gây đếm trùng ở 63 mốc do 39 bài mang cả hai cờ),
     tính trực tiếp trên tập các bài có is_context_relevant == True.
   - Bảo toàn 2 số đếm thành phần: counterparty_news_volume và sector_macro_context_volume.
2. Bảo toàn 100% bài báo không để hở khoảng trống (14:15:00 - 14:45:00).
3. Hỗ trợ đầy đủ các mốc chỉ có context ngành/vĩ mô/quan hệ.
--------------------------------------------------------------------------------
"""

import sys
import os
import time
import json
import logging
from pathlib import Path
from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Tuple, Optional
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT / "v2" / "script"))
from vn_trading_calendar import is_trading_day, get_next_trading_day

V2_1_DATA_DIR = PROJECT_ROOT / "v2" / "data_v2_1"
INPUT_CANONICAL_V2_1 = V2_1_DATA_DIR / "full_canonical_news_v2_1.parquet"
OUTPUT_MEDIA_ATTENTION = V2_1_DATA_DIR / "media_attention_by_session_v2_1.parquet"


def calculate_hhi(sources: List[str]) -> float:
    if not sources:
        return 1.0
    total = len(sources)
    counts = pd.Series(sources).value_counts()
    shares = counts / total
    return float(np.sum(shares ** 2))


def build_media_stream_table():
    logging.info("=" * 80)
    logging.info("🚀 [V2.1 MEDIA ATTENTION STREAM FINAL] XÂY DỰNG BẢNG ĐỘ PHỦ TRUYỀN THÔNG CHỐT ĐÓNG BĂNG")
    logging.info(f"📁 Tệp đầu vào: {INPUT_CANONICAL_V2_1}")
    logging.info(f"💾 Tệp đầu ra:  {OUTPUT_MEDIA_ATTENTION}")
    logging.info("=" * 80)

    if not INPUT_CANONICAL_V2_1.exists():
        logging.error(f"❌ Chưa tìm thấy {INPUT_CANONICAL_V2_1.name}. Vui lòng chạy build_causal_clustering_v2_1.py trước!")
        sys.exit(1)

    df = pd.read_parquet(INPUT_CANONICAL_V2_1)
    logging.info(f"📊 Đã nạp thành công {len(df):,} bản ghi từ Canonical V2.1.")

    t0 = time.time()
    media_df = compute_media_attention(df)
    media_df.to_parquet(OUTPUT_MEDIA_ATTENTION, index=False)
    logging.info("=" * 80)
    logging.info(f"✅ Hoàn tất xây dựng Media Attention Table V2.1 trong {time.time() - t0:.2f}s!")
    logging.info(f"💾 Tệp đầu ra: {OUTPUT_MEDIA_ATTENTION.name}")
    logging.info(f"   - Tổng số mốc quan sát ghi nhận tin tức/ngữ cảnh: {len(media_df):,} dòng")
    logging.info(f"   - Mốc có tin công ty trực tiếp: {(media_df['company_news_volume_total'] > 0).sum():,} mốc")
    logging.info(f"   - Mốc chỉ có tin bối cảnh ngành/vĩ mô/quan hệ: {((media_df['company_news_volume_total'] == 0) & (media_df['total_context_volume'] > 0)).sum():,} mốc")
    logging.info(f"   - Phân bổ theo Decision Regime: {dict(media_df['decision_regime'].value_counts())}")
    logging.info("=" * 80)


def compute_media_attention(df: pd.DataFrame) -> pd.DataFrame:
    """Bảng media theo (ticker, trade_date, decision_regime) từ canonical đã gom cụm.
    Cần các cột: publish_time, ticker, effective_trade_date, source, catalyst_type, is_useful,
    is_company_subject, is_counterparty_news, is_sector_macro_news, is_context_relevant,
    cluster_size_causal, minutes_since_first_article, news_velocity_{30,60}m_eligible.
    Dùng chung cho V2.1 (main bên dưới) và V2.3 (build_v2_3_recluster.py)."""
    df = df.copy()
    df["_dt"] = pd.to_datetime(
        df["publish_time"].astype(str).str.replace("T", " ").str.replace("Z", "").str[:19],
        errors="coerce"
    )
    df = df.dropna(subset=["_dt"]).sort_values("_dt").reset_index(drop=True)

    tickers = sorted(df["ticker"].unique())
    trade_dates = sorted([d for d in df["effective_trade_date"].unique() if d != "unknown"])
    logging.info(f"🏢 Tổng số mã cổ phiếu: {len(tickers)} | Số ngày giao dịch ghi nhận: {len(trade_dates)}")

    trade_date_objs = [datetime.strptime(d, "%Y-%m-%d").date() for d in trade_dates]
    date_to_prev_map = {}
    for i, curr_d in enumerate(trade_date_objs):
        if i == 0:
            prev_d = curr_d - timedelta(days=1)
            while not is_trading_day(prev_d):
                prev_d -= timedelta(days=1)
            date_to_prev_map[curr_d.strftime("%Y-%m-%d")] = prev_d
        else:
            date_to_prev_map[curr_d.strftime("%Y-%m-%d")] = trade_date_objs[i - 1]

    records: List[Dict[str, Any]] = []

    for t_idx, ticker in enumerate(tickers, 1):
        ticker_df = df[df["ticker"] == ticker].copy()

        # 1. Tập tin chủ thể cốt lõi (Company Subject)
        comp_df = ticker_df[ticker_df["is_company_subject"] == True]
        comp_times = comp_df["_dt"].values
        comp_useful = comp_df["is_useful"].values
        comp_sources = comp_df["source"].values
        comp_cats = comp_df["catalyst_type"].tolist()
        comp_csizes = comp_df["cluster_size_causal"].values
        comp_mins_head = comp_df["minutes_since_first_article"].values
        comp_vel30 = comp_df["news_velocity_30m_eligible"].values if "news_velocity_30m_eligible" in comp_df.columns else comp_df["news_velocity_30m"].values
        comp_vel60 = comp_df["news_velocity_60m_eligible"].values if "news_velocity_60m_eligible" in comp_df.columns else comp_df["news_velocity_60m"].values

        # 2. Tập tin quan hệ (Counterparty)
        cp_df = ticker_df[ticker_df["is_counterparty_news"] == True]
        cp_times = cp_df["_dt"].values

        # 3. Tập tin ngành/vĩ mô hữu ích (Sector / Macro Context)
        sec_df = ticker_df[(ticker_df["is_sector_macro_news"] == True) & (ticker_df["is_useful"] == True)]
        sec_times = sec_df["_dt"].values

        # 4. Tập hợp ngữ cảnh chung (Union Distinct: is_context_relevant == True)
        ctx_df = ticker_df[ticker_df["is_context_relevant"] == True]
        ctx_times = ctx_df["_dt"].values

        for d_str in trade_dates:
            prev_date = date_to_prev_map[d_str]

            # Cửa sổ liên tục, bắt đầu chính xác từ 14:15:00 của ngày giao dịch trước
            t_start_session = pd.Timestamp(f"{prev_date.strftime('%Y-%m-%d')} 14:15:00")
            t_cutoff_ato = pd.Timestamp(f"{d_str} 08:45:00")
            t_cutoff_atc = pd.Timestamp(f"{d_str} 14:15:00")

            # --- MỐC 1: PRE-MARKET ATO ---
            mask_comp_ato = (comp_times > np.datetime64(t_start_session)) & (comp_times <= np.datetime64(t_cutoff_ato))
            n_comp_ato = int(mask_comp_ato.sum())
            n_cp_ato = int(((cp_times > np.datetime64(t_start_session)) & (cp_times <= np.datetime64(t_cutoff_ato))).sum())
            n_sec_ato = int(((sec_times > np.datetime64(t_start_session)) & (sec_times <= np.datetime64(t_cutoff_ato))).sum())
            
            # TÍNH THEO HỢP TẬP HỢP (UNION OF DISTINCT CONTEXT ARTICLES):
            total_context_ato = int(((ctx_times > np.datetime64(t_start_session)) & (ctx_times <= np.datetime64(t_cutoff_ato))).sum())

            if n_comp_ato > 0 or total_context_ato > 0:
                if n_comp_ato > 0:
                    useful_ato = int((mask_comp_ato & (comp_useful == True)).sum())
                    noise_ato = n_comp_ato - useful_ato
                    sources_ato = [comp_sources[i] for i in np.where(mask_comp_ato)[0]]
                    cats_ato = [comp_cats[i] for i in np.where(mask_comp_ato)[0]]
                    csizes_ato = [comp_csizes[i] for i in np.where(mask_comp_ato)[0]]
                    mins_ato = [comp_mins_head[i] for i in np.where(mask_comp_ato)[0]]
                    v30_ato = int(sum([comp_vel30[i] for i in np.where(mask_comp_ato)[0]]))
                    v60_ato = int(sum([comp_vel60[i] for i in np.where(mask_comp_ato)[0]]))

                    u_ratio = round(float(useful_ato / n_comp_ato), 4)
                    u_src = len(set(sources_ato))
                    hhi = round(calculate_hhi(sources_ato), 4)
                    max_csize = int(max(csizes_ato))
                    max_mins_head = float(max(mins_ato))
                    has_earn = int(any(c == "earnings_release" for c in cats_ato))
                    has_corp = int(any(c in ("dividend_issuance", "ownership_change", "equity_issuance") for c in cats_ato))
                    has_debt = int(any(c in ("debt_issuance", "debt_redemption") for c in cats_ato))
                else:
                    useful_ato = 0
                    noise_ato = 0
                    u_ratio = 0.0
                    u_src = 0
                    hhi = 1.0
                    max_csize = 0
                    max_mins_head = 0.0
                    v30_ato = 0
                    v60_ato = 0
                    has_earn = 0
                    has_corp = 0
                    has_debt = 0

                records.append({
                    "ticker": ticker,
                    "trade_date": d_str,
                    "decision_regime": "pre_market_ato",
                    "cutoff_timestamp": f"{d_str} 08:45:00",
                    "window_start_timestamp": f"{prev_date.strftime('%Y-%m-%d')} 14:15:00",
                    "company_news_volume_total": n_comp_ato,
                    "company_news_volume_useful": useful_ato,
                    "company_news_volume_noise": noise_ato,
                    "useful_news_ratio": u_ratio,
                    "counterparty_news_volume": n_cp_ato,
                    "sector_macro_context_volume": n_sec_ato,
                    "total_context_volume": total_context_ato,
                    "unique_sources_count": u_src,
                    "media_source_hhi": hhi,
                    "max_cluster_size_so_far": max_csize,
                    "max_minutes_since_first_article": max_mins_head,
                    "news_velocity_30m_sum": v30_ato,
                    "news_velocity_60m_sum": v60_ato,
                    "has_earnings_news": has_earn,
                    "has_corporate_action": has_corp,
                    "has_debt_news": has_debt,
                })

            # --- MỐC 2: INTRADAY ATC ---
            mask_comp_atc = (comp_times > np.datetime64(t_start_session)) & (comp_times <= np.datetime64(t_cutoff_atc))
            n_comp_atc = int(mask_comp_atc.sum())
            n_cp_atc = int(((cp_times > np.datetime64(t_start_session)) & (cp_times <= np.datetime64(t_cutoff_atc))).sum())
            n_sec_atc = int(((sec_times > np.datetime64(t_start_session)) & (sec_times <= np.datetime64(t_cutoff_atc))).sum())
            
            # TÍNH THEO HỢP TẬP HỢP (UNION OF DISTINCT CONTEXT ARTICLES):
            total_context_atc = int(((ctx_times > np.datetime64(t_start_session)) & (ctx_times <= np.datetime64(t_cutoff_atc))).sum())

            if n_comp_atc > 0 or total_context_atc > 0:
                if n_comp_atc > 0:
                    useful_atc = int((mask_comp_atc & (comp_useful == True)).sum())
                    noise_atc = n_comp_atc - useful_atc
                    sources_atc = [comp_sources[i] for i in np.where(mask_comp_atc)[0]]
                    cats_atc = [comp_cats[i] for i in np.where(mask_comp_atc)[0]]
                    csizes_atc = [comp_csizes[i] for i in np.where(mask_comp_atc)[0]]
                    mins_atc = [comp_mins_head[i] for i in np.where(mask_comp_atc)[0]]
                    v30_atc = int(sum([comp_vel30[i] for i in np.where(mask_comp_atc)[0]]))
                    v60_atc = int(sum([comp_vel60[i] for i in np.where(mask_comp_atc)[0]]))

                    u_ratio_atc = round(float(useful_atc / n_comp_atc), 4)
                    u_src_atc = len(set(sources_atc))
                    hhi_atc = round(calculate_hhi(sources_atc), 4)
                    max_csize_atc = int(max(csizes_atc))
                    max_mins_head_atc = float(max(mins_atc))
                    has_earn_atc = int(any(c == "earnings_release" for c in cats_atc))
                    has_corp_atc = int(any(c in ("dividend_issuance", "ownership_change", "equity_issuance") for c in cats_atc))
                    has_debt_atc = int(any(c in ("debt_issuance", "debt_redemption") for c in cats_atc))
                else:
                    useful_atc = 0
                    noise_atc = 0
                    u_ratio_atc = 0.0
                    u_src_atc = 0
                    hhi_atc = 1.0
                    max_csize_atc = 0
                    max_mins_head_atc = 0.0
                    v30_atc = 0
                    v60_atc = 0
                    has_earn_atc = 0
                    has_corp_atc = 0
                    has_debt_atc = 0

                records.append({
                    "ticker": ticker,
                    "trade_date": d_str,
                    "decision_regime": "intraday_atc",
                    "cutoff_timestamp": f"{d_str} 14:15:00",
                    "window_start_timestamp": f"{prev_date.strftime('%Y-%m-%d')} 14:15:00",
                    "company_news_volume_total": n_comp_atc,
                    "company_news_volume_useful": useful_atc,
                    "company_news_volume_noise": noise_atc,
                    "useful_news_ratio": u_ratio_atc,
                    "counterparty_news_volume": n_cp_atc,
                    "sector_macro_context_volume": n_sec_atc,
                    "total_context_volume": total_context_atc,
                    "unique_sources_count": u_src_atc,
                    "media_source_hhi": hhi_atc,
                    "max_cluster_size_so_far": max_csize_atc,
                    "max_minutes_since_first_article": max_mins_head_atc,
                    "news_velocity_30m_sum": v30_atc,
                    "news_velocity_60m_sum": v60_atc,
                    "has_earnings_news": has_earn_atc,
                    "has_corporate_action": has_corp_atc,
                    "has_debt_news": has_debt_atc,
                })

        if t_idx % 12 == 0 or t_idx == len(tickers):
            logging.info(f"[{t_idx:2d}/{len(tickers):2d}] Đã xử lý media stream cho {ticker:5s}...")

    return pd.DataFrame(records)


if __name__ == "__main__":
    build_media_stream_table()
