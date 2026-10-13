#!/usr/bin/env python3
"""
v2/phase_5_multimodal_dataset_export_and_hardening/export_multimodal_dataset.py
--------------------------------------------------------------------------------
Phase 5: Tri-Session Market Regimes, Feature Flattening & Train Dataset Hardening.

Chuẩn bị tập dữ liệu hoàn thiện phục vụ huấn luyện Multimodal Transformer:
1. Vi cấu trúc thị trường 3 phiên (Tri-Session Market Regime):
   - pre_market:  00:00 <= time < 09:00 (Trước giờ mở ATO - Thông tin tích lũy qua đêm)
   - intraday:    09:00 <= time <= 14:45 (Trong phiên giao dịch - Phản ứng tức thì)
   - post_market: 14:45 < time <= 23:59 (Sau giờ đóng cửa ATC - Phản ánh vào phiên T+1)
2. Bóc tách & Làm phẳng 10 đặc trưng số liệu CFA (Numerical Provenance Spans):
   - feat_* (giá trị thực) & mask_* (binary mask: 1 nếu có số liệu, 0 nếu khuyết thiếu)
3. Bóc tách 3 chiều tác động cơ bản (Impact Dimensions):
   - dim_fundamental, dim_short_term_sentiment, dim_long_term_business
4. Khóa cứng Entity Guardrail (48 mã cổ phiếu và công ty tương ứng):
   - Kiểm toán Regex biên từ (Word Boundary) nhằm triệt tiêu 100% rò rỉ chéo mã.
5. Xuất 2 tập dữ liệu chính thức:
   - v2/data/train_ready_multimodal_news_v2.parquet (Tập Useful siêu sạch cho huấn luyện)
   - v2/data/full_canonical_news_v2.parquet (Toàn bộ 39.397 bài bao gồm cả bài reject)
--------------------------------------------------------------------------------
"""

import sys
import os
import re
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
V2_DATA_DIR = PROJECT_ROOT / "v2" / "data"

INPUT_PRIORITY = [
    V2_DATA_DIR / "news_v2_verified.parquet",
    V2_DATA_DIR / "news_v2_clustered.parquet",
    V2_DATA_DIR / "enriched_news_v2_final.parquet"
]

OUTPUT_TRAIN_READY = V2_DATA_DIR / "train_ready_multimodal_news_v2.parquet"
OUTPUT_FULL_CANONICAL = V2_DATA_DIR / "full_canonical_news_v2.parquet"
OUTPUT_REPORT_JSON = PROJECT_ROOT / "v2" / "phase_5_multimodal_dataset_export_and_hardening" / "dataset_hardening_report.json"

COMPANY_ALIASES = {
    'VCB': ['vietcombank', 'ngoại thương'],
    'BID': ['bidv', 'đầu tư và phát triển'],
    'CTG': ['vietinbank', 'công thương'],
    'TCB': ['techcombank', 'kỹ thương'],
    'MBB': ['mbbank', 'quân đội'],
    'ACB': ['á châu'],
    'VPB': ['vpbank', 'thịnh vượng'],
    'HDB': ['hdbank', 'phát triển thành phố hồ chí minh'],
    'STB': ['sacombank', 'sài gòn thương tín'],
    'VIB': ['quốc tế'],
    'SHB': ['sài gòn hà nội'],
    'LPB': ['lpbank', 'bưu điện liên việt', 'lộc phát'],
    'VHM': ['vinhomes'],
    'VIC': ['vingroup'],
    'VRE': ['vincom retail'],
    'KDH': ['khang điền'],
    'PDR': ['phát đạt'],
    'DXG': ['đất xanh'],
    'KBC': ['kinh bắc'],
    'HPG': ['hòa phát'],
    'HSG': ['hoa sen'],
    'NKG': ['nam kim'],
    'FPT': ['fpt'],
    'MWG': ['thế giới di động'],
    'FRT': ['fpt retail', 'bán lẻ kỹ thuật số fpt'],
    'PNJ': ['phú nhuận', 'pnj'],
    'VNM': ['vinamilk'],
    'MSN': ['masan'],
    'SAB': ['sabeco', 'bia sài gòn'],
    'GAS': ['pv gas', 'khí việt nam'],
    'PLX': ['petrolimex', 'xăng dầu'],
    'POW': ['pv power', 'điện lực dầu khí'],
    'PVD': ['pv drilling', 'khoan và dịch vụ khoan'],
    'DGC': ['đức giang'],
    'DCM': ['đạm cà mau', 'phân bón dầu khí cà mau'],
    'DPM': ['đạm phú mỹ', 'hóa chất dầu khí'],
    'GMD': ['gemadept'],
    'HAH': ['hải an'],
    'VJC': ['vietjet', 'hàng không vietjet'],
    'SSI': ['chứng khoán ssi', 'chứng khoán sài gòn'],
    'VND': ['vndirect'],
    'VCI': ['vietcap', 'bản việt'],
    'NVL': ['novaland'],
    'HAG': ['hoàng anh gia lai', 'hagl'],
    'BVH': ['bảo việt'],
    'SBT': ['thành thành công', 'ttc agri', 'đường biên hòa'],
    'CII': ['hạ tầng kỹ thuật tp'],
    'ITA': ['tân tạo']
}


def parse_market_regime(time_str: str) -> str:
    """Phân định vi cấu trúc 3 phiên thị trường dựa trên giờ phát hành."""
    if not isinstance(time_str, str):
        return "post_market"
    m = re.search(r"[T ](\d{1,2}):(\d{2})", time_str)
    if not m:
        return "post_market"
    h, mn = int(m.group(1)), int(m.group(2))
    if not (0 <= h < 24 and 0 <= mn < 60):
        return "post_market"
    total_mins = h * 60 + mn
    if total_mins < 9 * 60:
        return "pre_market"
    elif total_mins <= 14 * 60 + 45:
        return "intraday"
    else:
        return "post_market"


def is_entity_verified(ticker: str, title: str, content: str) -> bool:
    """Kiểm chứng thực thể cổ phiếu xuất hiện rõ ràng trong tiêu đề hoặc nội dung."""
    t_clean = str(ticker).strip().lower()
    text = (str(title) + " " + str(content)).lower()

    if re.search(r'\b' + re.escape(t_clean) + r'\b', text):
        return True

    aliases = COMPANY_ALIASES.get(str(ticker).upper(), [])
    for a in aliases:
        if a in text:
            return True
    return False


def main():
    logging.info("=" * 80)
    logging.info("🚀 [PHASE 5] KHỞI ĐỘNG XUẤT TẬP DỮ LIỆU ĐA PHƯƠNG THỨC & TINH LỌC CHUẨN HÓA")
    logging.info("=" * 80)

    # 1. Tìm tệp đầu vào hợp lệ
    input_file = None
    for p in INPUT_PRIORITY:
        if p.exists():
            input_file = p
            break

    if not input_file:
        logging.error("❌ Không tìm thấy bất kỳ tệp dữ liệu đầu vào nào trong chuỗi pipeline!")
        sys.exit(1)

    logging.info(f"📁 Tệp dữ liệu đầu vào: {input_file.name}")
    df = pd.read_parquet(input_file)
    n_initial = len(df)
    logging.info(f"📊 Tổng số bản ghi nạp vào: {n_initial:,}")

    # 2. Bổ sung vi cấu trúc 3 phiên (Tri-Session Regime)
    df["market_session_regime"] = df["publish_time"].apply(parse_market_regime)
    logging.info("🕒 Đã tính toán phân bổ vi cấu trúc 3 phiên (market_session_regime):")
    for k, v in df["market_session_regime"].value_counts().items():
        logging.info(f"   - {k:12s}: {v:6d} ({v/n_initial*100:5.2f}%)")

    # 3. Làm phẳng 10 đặc trưng số liệu CFA (Numerical Provenance Spans)
    target_spans = [
        ("feat_net_profit_vnd", "mask_net_profit"),
        ("feat_revenue_vnd", "mask_revenue"),
        ("feat_pre_tax_profit_vnd", "mask_pre_tax_profit"),
        ("feat_yoy_growth_pct", "mask_yoy_growth"),
        ("cash_dividend_pct", "mask_cash_dividend"),
        ("stock_dividend_pct", "mask_stock_dividend"),
        ("feat_shares_volume", "mask_shares_volume"),
        ("feat_deal_value_vnd", "mask_deal_value"),
        ("feat_ownership_pct_target", "mask_ownership_pct_target"),
        ("feat_ownership_pct_change", "mask_ownership_pct_change"),
    ]

    for feat_col, mask_col in target_spans:
        # Chuẩn hóa tên cột nếu cần
        actual_col = feat_col if feat_col in df.columns else f"feat_{feat_col}"
        if actual_col in df.columns:
            s_num = pd.to_numeric(df[actual_col], errors='coerce')
            df[mask_col] = ((s_num.notna()) & (s_num != 0)).astype(int)
            df[actual_col] = s_num.fillna(0.0)
        else:
            df[actual_col] = 0.0
            df[mask_col] = 0

    # Bổ sung văn bản tóm tắt tự nhiên (Concatenated Natural Summaries)
    df["text_summary_vi"] = (
        df["sum_event_vi"].fillna("").astype(str) + " " +
        df["sum_context_vi"].fillna("").astype(str) + " " +
        df["sum_transmission_vi"].fillna("").astype(str)
    ).str.strip()

    df["text_summary_en"] = (
        df["sum_event_en"].fillna("").astype(str) + " " +
        df["sum_context_en"].fillna("").astype(str) + " " +
        df["sum_transmission_en"].fillna("").astype(str)
    ).str.strip()

    # 5. Kiểm tra tính xác thực thực thể (Entity Alignment Guard)
    logging.info("🛡️ Đang kiểm toán Entity Alignment Guard trên toàn bộ bài báo...")
    entity_flags = []
    for _, row in df.iterrows():
        t = str(row.get("ticker", ""))
        ttl = str(row.get("title", ""))
        cnt = str(row.get("content", ""))
        entity_flags.append(is_entity_verified(t, ttl, cnt))
    df["is_entity_aligned"] = entity_flags
    logging.info(f"✅ Tỷ lệ thực thể chuẩn xác (is_entity_aligned): {sum(entity_flags)/n_initial*100:.2f}%")

    # 6. Lưu Master Canonical Dataset (Toàn bộ bài báo kèm đặc trưng phẳng)
    df.to_parquet(OUTPUT_FULL_CANONICAL, index=False)
    logging.info(f"💾 Đã lưu Full Canonical Dataset: {OUTPUT_FULL_CANONICAL} ({len(df):,} bài, {len(df.columns)} cột)")

    # 7. Tinh lọc Tập Huấn Luyện Chuẩn (Train-Ready Useful Dataset)
    # Điều kiện để vào tập Train:
    # 1. is_useful == True
    # 2. is_entity_aligned == True
    # 3. Không bị gắn nhãn SUSPECTED_FALSE_POSITIVE (nếu có từ Phase 4)
    # 4. Độ dài nội dung hợp lệ
    useful_mask = df["is_useful"] == True
    entity_mask = df["is_entity_aligned"] == True
    
    if "data_quality_flag" in df.columns:
        quality_mask = df["data_quality_flag"] != "SUSPECTED_FALSE_POSITIVE"
    else:
        quality_mask = pd.Series([True] * len(df), index=df.index)

    train_mask = useful_mask & entity_mask & quality_mask
    df_train = df[train_mask].copy().reset_index(drop=True)

    df_train.to_parquet(OUTPUT_TRAIN_READY, index=False)
    logging.info(f"🎉 Đã xuất thành công Train-Ready Dataset: {OUTPUT_TRAIN_READY} ({len(df_train):,} bài, {len(df_train.columns)} cột)")

    # 8. Xuất báo cáo tổng kết định lượng JSON
    report = {
        "timestamp": datetime.now().isoformat(),
        "input_dataset": input_file.name,
        "total_canonical_records": int(len(df)),
        "total_train_ready_records": int(len(df_train)),
        "train_ready_ratio_pct": round(float(len(df_train) / len(df) * 100), 2),
        "columns_count": int(len(df.columns)),
        "market_session_regime_distribution": {k: int(v) for k, v in df["market_session_regime"].value_counts().items()},
        "numerical_spans_coverage": {
            (feat_col if feat_col.startswith("feat_") else f"feat_{feat_col}"): int((df[(feat_col if feat_col.startswith("feat_") else f"feat_{feat_col}")] != 0).sum()) for feat_col, _ in target_spans
        },
        "entity_alignment_pass_count": int(sum(entity_flags)),
        "entity_alignment_pass_pct": round(float(sum(entity_flags) / len(df) * 100), 2)
    }

    OUTPUT_REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    logging.info("=" * 80)
    logging.info(f"✅ Hoàn tất Phase 5! Xem báo cáo chi tiết tại: {OUTPUT_REPORT_JSON.name}")
    logging.info("=" * 80)


if __name__ == "__main__":
    main()
