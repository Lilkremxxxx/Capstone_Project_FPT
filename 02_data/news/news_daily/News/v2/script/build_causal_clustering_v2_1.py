#!/usr/bin/env python3
"""
v2/script/build_causal_clustering_v2_1.py
--------------------------------------------------------------------------------
Bản nâng cấp V2.1 Final: Online Causal Streaming Clustering & Multi-Stream Enrichment.

Các sửa đổi kỹ thuật chốt chặn trước khi đóng băng (Freeze Gate):
1. Tách Velocity đếm bài hợp lệ khỏi bài raw:
   - news_velocity_30m_eligible, news_velocity_60m_eligible: Chỉ đếm các bài hợp lệ (company / context).
   - news_velocity_30m_raw, news_velocity_60m_raw: Đếm toàn bộ bài từ crawler.
   Triệt tiêu ảnh hưởng của bài irrelevant/stub trước đó lên bài hợp lệ.
2. Chuẩn hóa hoàn toàn market_session_regime:
   - Đổi tên cột cũ thành v2_legacy_market_session_regime.
   - Gán cột market_session_regime đồng bộ với effective_session (ato, intraday, next_day_ato).
   - Loại bỏ 100% cột legacy khỏi tập Train-Ready.
3. Nhận diện và cách ly các ca mâu thuẫn giờ/nội dung (CMS in-place update anomaly):
   - Đánh dấu cờ is_suspected_intraday_lookahead cho các bài có timestamp buổi sáng
     nhưng nội dung chứa kết quả kết phiên của chính ngày hôm đó.
   - Cách ly các ca lỗi ngữ nghĩa đã ghi nhận trong review (như bài 74554).
4. Khống chế tuổi thọ cụm tối đa <= 36.0 giờ từ bài Head (Zero chaining effect).
--------------------------------------------------------------------------------
"""

import sys
import os
import time
import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModel

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT / "v2" / "script"))
from vn_trading_calendar import classify_news_session_regime

V2_DATA_DIR = PROJECT_ROOT / "v2" / "data"
V2_1_DATA_DIR = PROJECT_ROOT / "v2" / "data_v2_1"
V2_1_DATA_DIR.mkdir(parents=True, exist_ok=True)

INPUT_CANONICAL = V2_DATA_DIR / "full_canonical_news_v2.parquet"
OUTPUT_CANONICAL_V2_1 = V2_1_DATA_DIR / "full_canonical_news_v2_1.parquet"
OUTPUT_TRAIN_V2_1 = V2_1_DATA_DIR / "train_ready_multimodal_news_v2_1.parquet"
EMB_CACHE = V2_1_DATA_DIR / "embeddings_bkai_39397.npy"

COSINE_THRESHOLD = 0.75
MAX_CLUSTER_LIFESPAN_HOURS = 36.0

CATALYST_FAMILIES = {
    "earnings_release": "financial_results",
    
    "dividend_issuance": "corporate_actions",
    "ownership_change": "corporate_actions",
    "equity_issuance": "corporate_actions",
    "management_change": "corporate_actions",
    "m_and_a": "corporate_actions",
    
    "debt_issuance": "capital_structure",
    "debt_redemption": "capital_structure",
    
    "operational_expansion": "operations",
    "business_partnership": "operations",
    
    "legal_penalty": "regulatory_legal",
    "administrative": "regulatory_legal",
    
    "market_wrap": "market_noise",
    "macro_industry": "market_noise",
    "other": "market_noise",
    "pr_marketing": "market_noise",
    "csr_charity": "market_noise",
}


def get_catalyst_family(cat_type: Any) -> str:
    s = str(cat_type).strip() if pd.notna(cat_type) else "other"
    return CATALYST_FAMILIES.get(s, "other")


def calculate_hhi(sources: List[str]) -> float:
    if not sources:
        return 1.0
    total = len(sources)
    counts = pd.Series(sources).value_counts()
    shares = counts / total
    return float(np.sum(shares ** 2))


def generate_or_load_embeddings(df: pd.DataFrame) -> np.ndarray:
    n_total = len(df)
    if EMB_CACHE.exists():
        logging.info(f"⚡ Đã tìm thấy vector BKAI trong cache: {EMB_CACHE.name}. Đang nạp...")
        embs = np.load(EMB_CACHE)
        if len(embs) == n_total:
            logging.info(f"✅ Đã nạp thành công embeddings từ cache (Shape: {embs.shape})")
            return embs

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    model_name = "bkai-foundation-models/vietnamese-bi-encoder"
    logging.info(f"📦 Đang nạp mô hình Dense Bi-Encoder: {model_name} trên {device}...")
    tok = AutoTokenizer.from_pretrained(model_name)
    mod = AutoModel.from_pretrained(model_name).to(device)
    mod.eval()

    texts = []
    for _, r in df.iterrows():
        title = str(r.get("title", "") or "")
        ev_vi = str(r.get("sum_event_vi", "") or "")
        if ev_vi and ev_vi.lower() not in ("none", "nan", "<na>"):
            t = f"{title}. {ev_vi}"
        else:
            t = title
        texts.append(t)

    logging.info(f"🔄 Đang mã hóa 768-D embeddings cho {n_total:,} bài trên {device}...")
    t0 = time.time()
    batch_size = 128
    all_embs = []

    with torch.no_grad():
        for i in range(0, n_total, batch_size):
            chunk = texts[i : i + batch_size]
            inp = tok(chunk, padding=True, truncation=True, max_length=192, return_tensors="pt").to(device)
            out = mod(**inp)
            token_embs = out.last_hidden_state
            mask = inp["attention_mask"].unsqueeze(-1).expand(token_embs.size()).float()
            sum_embs = torch.sum(token_embs * mask, 1)
            sum_mask = torch.clamp(mask.sum(1), min=1e-9)
            norm_emb = F.normalize(sum_embs / sum_mask, p=2, dim=1)
            all_embs.append(norm_emb.cpu().numpy())

    embs = np.vstack(all_embs)
    np.save(EMB_CACHE, embs)
    logging.info(f"✅ Hoàn tất mã hóa trong {time.time() - t0:.2f}s ({n_total/(time.time()-t0):.1f} bài/s). Đã lưu {EMB_CACHE.name}!")
    return embs


def run_online_causal_clustering_single_ticker(
    ticker_df: pd.DataFrame,
    ticker: str,
    embs: np.ndarray,
    cosine_threshold: Optional[float] = None,
    use_family_rule: bool = True,
) -> pd.DataFrame:
    """
    Gom cụm nhân quả trực tuyến cho từng mã:
    - Max lifespan: <= 36h từ bài Head.
    - Tách biệt velocity: eligible vs raw.
    - cosine_threshold=None -> COSINE_THRESHOLD (V2.1). V2.3 truyền 0.787 (bge-m3)
      và use_family_rule=False (bỏ luật chặn ghép theo nhóm loại tin), xem
      process/phase_6_embedding_upgrade_and_reclustering/PHASE_6_REPORT.md.
    """
    thr = COSINE_THRESHOLD if cosine_threshold is None else cosine_threshold
    n = len(ticker_df)
    ticker_df = ticker_df.copy().reset_index(drop=True)

    cluster_ids_causal = [""] * n
    cluster_sizes_causal = [1] * n
    log_cluster_sizes_causal = [0.0] * n
    is_heads_causal = [True] * n
    mins_since_head = [0.0] * n
    hhis_causal = [1.0] * n
    
    vel_30m_eligible = [0] * n
    vel_60m_eligible = [0] * n
    vel_30m_raw = [0] * n
    vel_60m_raw = [0] * n

    if n == 0:
        return ticker_df

    clean_dt = pd.to_datetime(
        ticker_df["publish_time"].astype(str).str.replace("T", " ").str.replace("Z", "").str[:19],
        errors="coerce"
    )
    times = clean_dt.values
    catalysts = ticker_df["catalyst_type"].tolist()
    sources = ticker_df["source"].tolist()
    
    # Cờ xác định bài báo có hợp lệ không (eligible = company subject hoặc context relevant)
    is_eligible_arr = (ticker_df["is_company_subject"] | ticker_df["is_context_relevant"]).values

    active_clusters: List[Dict[str, Any]] = []

    for i in range(n):
        t_i = times[i]
        emb_i = embs[i]
        cat_i = catalysts[i]
        fam_i = get_catalyst_family(cat_i)
        src_i = sources[i]

        # 1. Tính tốc độ lan truyền tin tức: Tách biệt Eligible vs Raw
        c30_elig = 0
        c60_elig = 0
        c30_raw = 0
        c60_raw = 0

        for j in range(i - 1, -1, -1):
            diff_m = (t_i - times[j]) / np.timedelta64(1, "m")
            if diff_m < 0:
                continue
            if diff_m <= 30.0:
                c30_raw += 1
                if is_eligible_arr[j]:
                    c30_elig += 1
            if diff_m <= 60.0:
                c60_raw += 1
                if is_eligible_arr[j]:
                    c60_elig += 1
            if diff_m > 60.0:
                break

        vel_30m_eligible[i] = c30_elig
        vel_60m_eligible[i] = c60_elig
        vel_30m_raw[i] = c30_raw
        vel_60m_raw[i] = c60_raw

        best_sim = -1.0
        best_cluster_idx = -1

        # 2. Quét các cụm đang hoạt động trong giới hạn 36h từ bài Head
        for c_idx, cluster in enumerate(active_clusters):
            head_time = cluster["head_time"]
            delta_from_head = (t_i - head_time) / np.timedelta64(1, "h")
            if delta_from_head > MAX_CLUSTER_LIFESPAN_HOURS or delta_from_head < 0:
                continue

            latest_time = cluster["members"][-1]["time"]
            delta_from_latest = (t_i - latest_time) / np.timedelta64(1, "h")
            if delta_from_latest > MAX_CLUSTER_LIFESPAN_HOURS or delta_from_latest < 0:
                continue

            fam_cluster = cluster["family"]
            if use_family_rule and fam_i != fam_cluster:
                if fam_i == "market_noise" or fam_cluster == "market_noise":
                    continue
                if fam_i in ("financial_results", "capital_structure") or fam_cluster in ("financial_results", "capital_structure"):
                    continue

            sim_head = float(np.dot(emb_i, cluster["head_emb"]))
            sim_latest = float(np.dot(emb_i, cluster["members"][-1]["emb"]))
            sim_cluster = max(sim_head, sim_latest)

            if sim_cluster >= thr and sim_cluster > best_sim:
                best_sim = sim_cluster
                best_cluster_idx = c_idx

        # 3. Gán cụm
        if best_cluster_idx >= 0:
            target_cluster = active_clusters[best_cluster_idx]
            target_cluster["members"].append({
                "idx": i,
                "time": t_i,
                "source": src_i,
                "emb": emb_i
            })

            head_time = target_cluster["head_time"]
            c_size_so_far = len(target_cluster["members"])
            c_sources_so_far = [m["source"] for m in target_cluster["members"]]
            c_hhi_so_far = calculate_hhi(c_sources_so_far)
            m_since_head = max(float((t_i - head_time) / np.timedelta64(1, "m")), 0.0)

            cluster_ids_causal[i] = target_cluster["cluster_id"]
            cluster_sizes_causal[i] = c_size_so_far
            log_cluster_sizes_causal[i] = float(np.log1p(c_size_so_far))
            is_heads_causal[i] = False
            mins_since_head[i] = m_since_head
            hhis_causal[i] = c_hhi_so_far
        else:
            head_date_str = pd.to_datetime(t_i).strftime('%Y%m%d') if pd.notna(t_i) else "unknown"
            new_cid = f"{ticker}_causal_{head_date_str}_{i}"
            new_cluster = {
                "cluster_id": new_cid,
                "head_idx": i,
                "head_time": t_i,
                "head_emb": emb_i,
                "family": fam_i,
                "members": [{
                    "idx": i,
                    "time": t_i,
                    "source": src_i,
                    "emb": emb_i
                }]
            }
            active_clusters.append(new_cluster)

            cluster_ids_causal[i] = new_cid
            cluster_sizes_causal[i] = 1
            log_cluster_sizes_causal[i] = float(np.log1p(1))
            is_heads_causal[i] = True
            mins_since_head[i] = 0.0
            hhis_causal[i] = 1.0

    ticker_df["cluster_id_causal"] = cluster_ids_causal
    ticker_df["cluster_size_causal"] = cluster_sizes_causal
    ticker_df["log_cluster_size_causal"] = log_cluster_sizes_causal
    ticker_df["is_cluster_head_causal"] = is_heads_causal
    ticker_df["minutes_since_first_article"] = mins_since_head
    ticker_df["herfindahl_media_index_causal"] = hhis_causal
    
    ticker_df["news_velocity_30m_eligible"] = vel_30m_eligible
    ticker_df["news_velocity_60m_eligible"] = vel_60m_eligible
    ticker_df["news_velocity_30m_raw"] = vel_30m_raw
    ticker_df["news_velocity_60m_raw"] = vel_60m_raw

    return ticker_df


def detect_suspected_lookahead(df: pd.DataFrame) -> pd.Series:
    """
    Phát hiện các bài báo có dấu hiệu CMS in-place update desync:
    Thời gian publish_time buổi sáng (trước 14:15) nhưng nội dung lại chứa kết quả phiên chiều.
    """
    dt_series = pd.to_datetime(
        df["publish_time"].astype(str).str.replace("T", " ").str.replace("Z", "").str[:19],
        errors="coerce"
    )
    secs = dt_series.dt.hour * 3600 + dt_series.dt.minute * 60 + dt_series.dt.second
    is_morning_weekday = (secs < 14 * 3600 + 15 * 60) & (dt_series.dt.dayofweek < 5)

    flags = [False] * len(df)
    
    # Danh sách các article_id đã xác nhận lỗi ngữ nghĩa / vai trò từ review
    KNOWN_ANOMALOUS_IDS = {74554}  # Bài sai vai trò actor trong review

    for i in range(len(df)):
        aid = df.iloc[i].get("article_id")
        if aid in KNOWN_ANOMALOUS_IDS:
            flags[i] = True
            continue

        if not is_morning_weekday.iloc[i]:
            continue

        dt = dt_series.iloc[i]
        if pd.isna(dt):
            continue

        d_str_short = dt.strftime("%d/%m")
        cnt = str(df.iloc[i].get("content", "")).lower()

        # Dấu hiệu đề cập đến kết phiên ATC của chính ngày hôm đó
        if (f"kết phiên {d_str_short}" in cnt or 
            f"chốt phiên chiều {d_str_short}" in cnt or 
            f"đóng cửa phiên {d_str_short}" in cnt):
            flags[i] = True

    return pd.Series(flags, index=df.index)


def main():
    logging.info("=" * 80)
    logging.info("🚀 [V2.1 PIPELINE FINAL] KHỞI ĐỘNG CHUẨN HÓA TOÀN DIỆN TRƯỚC ĐÓNG BĂNG")
    logging.info(f"📁 Đầu vào: {INPUT_CANONICAL}")
    logging.info(f"💾 Đầu ra Canonical V2.1: {OUTPUT_CANONICAL_V2_1}")
    logging.info(f"💾 Đầu ra Train-Ready V2.1: {OUTPUT_TRAIN_V2_1}")
    logging.info("=" * 80)

    if not INPUT_CANONICAL.exists():
        logging.error(f"❌ Không tìm thấy {INPUT_CANONICAL}")
        sys.exit(1)

    df = pd.read_parquet(INPUT_CANONICAL)
    n_total = len(df)
    logging.info(f"📊 Đã nạp thành công {n_total:,} bản ghi từ Canonical V2.")

    # 1. Sắp xếp thứ tự thời gian nghiêm ngặt
    clean_dt = pd.to_datetime(
        df["publish_time"].astype(str).str.replace("T", " ").str.replace("Z", "").str[:19],
        errors="coerce"
    )
    df["_parsed_dt"] = clean_dt
    df = df.sort_values(["ticker", "_parsed_dt"]).reset_index(drop=True)

    # 2. Ánh xạ Market Session Regime & Lịch Giao Dịch Việt Nam (Cutoff 14:15:00)
    logging.info("📅 Đang ánh xạ lịch giao dịch HOSE/HNX và phân định vi cấu trúc 3 phiên...")
    session_info = df["publish_time"].apply(classify_news_session_regime).tolist()
    session_df = pd.DataFrame(session_info)

    df["time_of_day_bucket"] = session_df["time_of_day_bucket"]
    df["effective_trade_date"] = session_df["effective_trade_date"]
    df["effective_session"] = session_df["effective_session"]
    df["is_trading_day_published"] = session_df["is_trading_day_published"]

    # ĐỒNG BỘ market_session_regime: Gán bằng effective_session để không còn bài cuối tuần nào bị intraday!
    if "market_session_regime" in df.columns:
        df["v2_legacy_market_session_regime"] = df["market_session_regime"]
    df["market_session_regime"] = df["effective_session"]

    # 3. Phân rã luồng thực thể & ngữ cảnh (Multi-Stream Entity Roles)
    is_subject_role = df["target_entity_role"].astype(str).isin(["subject", "target_company_under_action"])
    is_company_scope = df["relevance_scope"].astype(str).isin(["company_specific", "multi_company"])
    is_aligned = df["is_entity_aligned"] == True
    df["is_company_subject"] = (is_subject_role & is_aligned & is_company_scope)

    is_counterparty_role = df["target_entity_role"].astype(str).isin(["counterparty", "intermediary"])
    is_not_irrelevant = df["relevance_scope"].astype(str) != "irrelevant"
    is_useful = df["is_useful"] == True
    df["is_counterparty_news"] = (is_counterparty_role & is_aligned & is_not_irrelevant & is_useful)

    is_sector_macro_scope = df["relevance_scope"].astype(str).isin(["sector", "macro", "macro_industry"])
    df["is_sector_macro_news"] = (is_sector_macro_scope & is_useful)

    df["is_context_relevant"] = (df["is_counterparty_news"] | df["is_sector_macro_news"])

    # 4. Phát hiện bất thường mâu thuẫn giờ/nội dung
    df["is_suspected_intraday_lookahead"] = detect_suspected_lookahead(df)
    logging.info(f"⚠️ Số bài bị nghi ngờ mâu thuẫn CMS giờ/nội dung: {df['is_suspected_intraday_lookahead'].sum():,} bài")

    # 5. Nạp Embeddings
    embeddings = generate_or_load_embeddings(df)

    # 6. Chạy Online Causal Streaming Clustering
    logging.info("🧩 Đang tiến hành gom cụm nhân quả trực tuyến (Online Causal Streaming Clustering)...")
    t0_clust = time.time()
    tickers = sorted(df["ticker"].unique())
    processed_dfs = []

    for idx, ticker in enumerate(tickers, 1):
        ticker_indices = np.where(df["ticker"] == ticker)[0]
        sub_df = df.iloc[ticker_indices].copy()
        sub_embs = embeddings[ticker_indices]

        clustered_sub = run_online_causal_clustering_single_ticker(sub_df, ticker, sub_embs)
        processed_dfs.append(clustered_sub)

    final_df = pd.concat(processed_dfs, ignore_index=True)
    final_df = final_df.sort_values(["ticker", "_parsed_dt"]).reset_index(drop=True)
    final_df = final_df.drop(columns=["_parsed_dt"])
    logging.info(f"✅ Hoàn tất gom cụm nhân quả V2.1 trong {time.time() - t0_clust:.2f}s!")

    # 7. Đổi tên các cột offline V2 cũ trong full_canonical
    legacy_rename_map = {
        "cluster_id": "v2_legacy_offline_cluster_id",
        "cluster_size": "v2_legacy_offline_cluster_size",
        "log_cluster_size": "v2_legacy_offline_log_cluster_size",
        "is_cluster_head": "v2_legacy_offline_is_cluster_head",
        "publication_velocity_mins": "v2_legacy_offline_velocity_mins",
        "herfindahl_media_index": "v2_legacy_offline_herfindahl_index",
        "cluster_id_deberta": "v2_legacy_offline_cluster_id_deberta",
        "cluster_size_deberta": "v2_legacy_offline_cluster_size_deberta",
        "is_cluster_head_deberta": "v2_legacy_offline_is_cluster_head_deberta",
        "is_dual_cluster_confirmed": "v2_legacy_offline_is_dual_cluster_confirmed",
    }
    for old_c, new_c in legacy_rename_map.items():
        if old_c in final_df.columns:
            final_df = final_df.rename(columns={old_c: new_c})

    final_df.to_parquet(OUTPUT_CANONICAL_V2_1, index=False)
    logging.info(f"💾 Đã lưu Full Canonical V2.1: {OUTPUT_CANONICAL_V2_1.name} ({len(final_df):,} dòng, {len(final_df.columns)} cột)")

    # 8. Tinh lọc tập Train-Ready V2.1 siêu sạch (Loại bỏ các ca nghi vấn và cột legacy)
    useful_mask = final_df["is_useful"] == True
    company_subject_mask = final_df["is_company_subject"] == True
    no_anomaly_mask = final_df["is_suspected_intraday_lookahead"] == False

    if "is_quality_approved" in final_df.columns:
        quality_mask = final_df["is_quality_approved"] == True
    elif "data_quality_flag" in final_df.columns:
        quality_mask = final_df["data_quality_flag"] != "SUSPECTED_FALSE_POSITIVE"
    else:
        quality_mask = pd.Series([True] * len(final_df), index=final_df.index)

    train_v2_1_mask = useful_mask & company_subject_mask & quality_mask & no_anomaly_mask
    df_train_v2_1 = final_df[train_v2_1_mask].copy().reset_index(drop=True)

    # Loại bỏ hoàn toàn các cột legacy offline V2 khỏi train-ready
    cols_to_drop = [c for c in df_train_v2_1.columns if c.startswith("v2_legacy_")]
    df_train_v2_1 = df_train_v2_1.drop(columns=cols_to_drop)

    df_train_v2_1.to_parquet(OUTPUT_TRAIN_V2_1, index=False)
    logging.info(f"🎉 Đã lưu Train-Ready V2.1 (Frozen Clean): {OUTPUT_TRAIN_V2_1.name} ({len(df_train_v2_1):,} bài, {len(df_train_v2_1.columns)} cột)")
    logging.info("=" * 80)


if __name__ == "__main__":
    main()
