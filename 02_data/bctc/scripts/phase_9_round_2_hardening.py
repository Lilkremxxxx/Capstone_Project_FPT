#!/usr/bin/env python3
"""
scripts/phase_9_round_2_hardening.py
--------------------------------------------------------------------------------
Phase 9 - Vòng 2: Thanh lọc triệt để các dạng nhiễu dữ liệu:
1. Empty Disclosure Stubs & Triplicate Titles (gỡ bỏ bypass độ dài > 350).
2. Market Digests, Daily Trading Recaps, Lịch sự kiện chứng khoán hàng ngày.
3. Covered Warrant (chứng quyền phái sinh) do CTCK phát hành gán nhầm mã cơ sở.
4. Index / ETF Rebalancing không nhắc đến Ticker mục tiêu trên tiêu đề.
5. Thủ tục hành chính thuần túy không có số liệu kinh doanh (0 metrics).

Đồng bộ hóa:
- train_ready_useful_news_v2.parquet
- enriched_news_v2.parquet
- data/archive/audit_phase_9_round_2_purged.csv
--------------------------------------------------------------------------------
"""

import sys
import json
import re
import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def load_universe_aliases():
    univ_path = PROJECT_ROOT / "stocks_universe.json"
    with open(univ_path, "r", encoding="utf-8") as f:
        stocks_data = json.load(f)

    aliases = {}
    for s in stocks_data.get("stocks", []):
        t = s["symbol"]
        names = [t, s.get("company_name", ""), s.get("short_name", "")]
        aliases[t] = [n.lower() for n in names if n]

    custom_brands = {
        "MWG": ["thế giới di động", "tgdd", "bách hóa xanh", "điện máy xanh", "erablue"],
        "VNM": ["vinamilk"],
        "HPG": ["hòa phát"],
        "VCB": ["vietcombank"],
        "TCB": ["techcombank"],
        "MBB": ["mbbank", "ngân hàng quân đội", "quân đội"],
        "VPB": ["vpbank"],
        "ACB": ["á châu"],
        "CTG": ["vietinbank"],
        "BID": ["bidv"],
        "STB": ["sacombank"],
        "HDB": ["hdbank"],
        "TPB": ["tpbank"],
        "SHB": ["sài gòn - hà nội", "shbank"],
        "SSB": ["seabank"],
        "MSB": ["hàng hải"],
        "EIB": ["eximbank"],
        "OCB": ["phương đông"],
        "VIB": ["quốc tế"],
        "LPB": ["lpbank", "bưu điện liên việt", "liên việt"],
        "VHM": ["vinhomes"],
        "VIC": ["vingroup", "vinfast"],
        "VRE": ["vincom retail", "vincom"],
        "NVL": ["novaland"],
        "PDR": ["phát đạt"],
        "KDH": ["khang điền"],
        "DXG": ["đất xanh"],
        "NLG": ["nam long"],
        "DIG": ["dic corp", "đầu tư phát triển xây dựng"],
        "CII": ["hạ tầng kỹ thuật tp.hcm"],
        "ITA": ["tân tạo"],
        "SAB": ["sabeco", "bia sài gòn"],
        "MSN": ["masan"],
        "FPT": ["fpt"],
        "DGC": ["đức giang"],
        "DCM": ["đạm cà mau", "phân bón dầu khí cà mau"],
        "DPM": ["đạm phú mỹ", "phân bón hóa chất dầu khí"],
        "GVR": ["cao su việt nam"],
        "PLX": ["petrolimex"],
        "POW": ["pv power", "điện lực dầu khí"],
        "GAS": ["pv gas", "khí việt nam"],
        "PVD": ["pv drilling", "khoan dầu khí"],
        "PVS": ["dịch vụ kỹ thuật dầu khí"],
        "VJC": ["vietjet"],
        "HVN": ["vietnam airlines"],
        "GMD": ["gemadept"],
        "SSI": ["chứng khoán ssi", "chứng khoán sài gòn"],
        "VND": ["vndirect"],
        "VCI": ["vietcap", "bản việt"],
        "HCM": ["hsc", "chứng khoán tp.hcm"],
        "BVH": ["bảo việt"],
        "SBT": ["thành thành công", "ttc agri-s", "ttc agri", "mía đường thành thành công"]
    }
    for t, blist in custom_brands.items():
        if t in aliases:
            aliases[t].extend(blist)
        else:
            aliases[t] = blist
    return aliases

def has_ticker_or_brand_in_title(title: str, ticker: str, aliases: dict) -> bool:
    t = ticker.lower()
    t_low = str(title).lower()
    if re.search(r'\b' + re.escape(t) + r'\b', t_low):
        return True
    for a in aliases.get(ticker, []):
        if len(a) >= 3 and a in t_low:
            return True
    return False

def is_stub_purged(content: str, title: str) -> bool:
    c = str(content).strip()
    t = str(title).strip()
    lines = [l.strip() for l in c.split('\n') if len(l.strip()) > 5]
    if len(lines) < 2:
        return True
    title_lines = [l for l in lines if l.lower() in t.lower() or t.lower() in l.lower()]
    if len(title_lines) >= 2 or (len(lines) <= 3 and len(title_lines) >= 1):
        non_title = [l for l in lines if l.lower() not in t.lower() and t.lower() not in l.lower()]
        non_title_str = ' '.join(non_title).lower()
        if any(p in non_title_str for p in ['đính kèm', 'file', 'kính gửi']) or non_title_str.endswith('như sau:') or len(non_title_str) < 150:
            return True
    return False

def is_cw_noise(title: str, ticker: str) -> bool:
    t = str(title).lower()
    if 'thị trường chứng quyền' in t:
        return True
    if 'mã chứng khoán cơ sở' in t or 'chứng khoán cơ sở' in t:
        return True
    if 'niêm yết' in t and 'chứng quyền' in t and ticker not in ['SSI', 'VND', 'VCI', 'HCM']:
        return True
    if 'chứng quyền mới' in t and ticker not in ['SSI', 'VND', 'VCI', 'HCM']:
        return True
    return False

def main():
    logging.info("Bắt đầu thực thi Phase 9 Vòng 2...")
    train_path = PROJECT_ROOT / "data" / "train_ready_useful_news_v2.parquet"
    en_path = PROJECT_ROOT / "data" / "enriched_news_v2.parquet"

    df_train = pd.read_parquet(train_path)
    df_en = pd.read_parquet(en_path)
    logging.info(f"Loaded train_ready: {len(df_train)} rows; master enriched: {len(df_en)} rows.")

    aliases = load_universe_aliases()

    # Calculate masks
    stubs_mask = [is_stub_purged(r["content"], r["title"]) for _, r in df_train.iterrows()]
    df_train["mask_stubs"] = stubs_mask

    digest_patterns = [
        r'sự kiện chứng khoán đáng chú ý', r'sự kiện chứng khoán ngày', r'lịch sự kiện chứng khoán', r'lịch chốt quyền',
        r'phiên giao dịch sáng', r'phiên giao dịch chiều', r'nhận định thị trường', r'bản tin thị trường',
        r'bản tin chứng khoán', r'tổng kết phiên', r'điểm tin thị trường', r'chuyển động thị trường',
        r'toàn cảnh thị trường', r'thị trường chứng khoán ngày', r'nhịp đập thị trường', r'chứng khoán phái sinh',
        r'chứng khoán tuần qua', r'thị trường tuần qua', r'nhìn lại tuần qua',
    ]
    digest_regex = re.compile('|'.join(digest_patterns), re.IGNORECASE)
    df_train["mask_digest"] = df_train["title"].str.contains(digest_regex, na=False)

    cw_mask = [is_cw_noise(r["title"], r["ticker"]) for _, r in df_train.iterrows()]
    df_train["mask_cw"] = cw_mask

    in_title_mask = [has_ticker_or_brand_in_title(r["title"], r["ticker"], aliases) for _, r in df_train.iterrows()]
    df_train["in_title"] = in_title_mask

    roundup_patterns = [
        r'cổ phiếu cần quan tâm', r'cổ phiếu tiềm năng', r'gợi ý \d+ cổ phiếu', r'danh mục khuyến nghị',
        r'đảo danh mục', r'cơ cấu danh mục', r'rổ vn30', r'quỹ etf', r'review etf',
    ]
    roundup_regex = re.compile('|'.join(roundup_patterns), re.IGNORECASE)
    df_train["mask_roundup"] = df_train["title"].str.contains(roundup_regex, na=False) & (~df_train["in_title"])

    mask_cols = [c for c in df_train.columns if c.startswith("mask_") and c not in ["mask_stubs", "mask_digest", "mask_cw", "mask_roundup"]]
    has_no_metrics = (df_train[mask_cols].sum(axis=1) == 0)
    admin_patterns = [
        r'ngày gdkhq lấy ý kiến', r'lấy ý kiến cổ đông bằng văn bản', r'ngày gdkhq tham dự đhđcđ',
        r'ngày đăng ký cuối cùng để thực hiện quyền tham dự',
    ]
    admin_regex = re.compile('|'.join(admin_patterns), re.IGNORECASE)
    df_train["mask_admin"] = df_train["title"].str.contains(admin_regex, na=False) & has_no_metrics

    purge_mask = (
        df_train["mask_stubs"] |
        df_train["mask_digest"] |
        df_train["mask_cw"] |
        df_train["mask_roundup"] |
        df_train["mask_admin"]
    )

    purged_df = df_train[purge_mask].copy()
    clean_df = df_train[~purge_mask].copy()

    logging.info(f"Tổng số bài bị thanh lọc: {len(purged_df)}")
    logging.info(f"  - Empty Stubs / Triplicate: {df_train['mask_stubs'].sum()}")
    logging.info(f"  - Market Digests / Recaps: {df_train['mask_digest'].sum()}")
    logging.info(f"  - Covered Warrant Noise: {df_train['mask_cw'].sum()}")
    logging.info(f"  - Index/ETF Rebalancing (no ticker in title): {df_train['mask_roundup'].sum()}")
    logging.info(f"  - Pure Admin Calendar (0 metrics): {df_train['mask_admin'].sum()}")
    logging.info(f"Quy mô train_ready sạch cuối cùng: {len(clean_df)}")

    # Assign rejection reasons
    reasons = []
    for _, r in purged_df.iterrows():
        if r["mask_stubs"]:
            reasons.append("Bản tin công bố thông tin dạng đầu mục đính kèm tệp PDF hoặc lặp lại tiêu đề, không chứa nội dung phân tích chi tiết.")
        elif r["mask_digest"]:
            reasons.append("Bản tin tổng hợp diễn biến thị trường / lịch sự kiện chứng khoán hàng ngày, nhại lại dữ liệu giao dịch OHLCV.")
        elif r["mask_cw"]:
            reasons.append("Tin tức về chứng quyền phái sinh (Covered Warrant) của CTCK bên thứ ba, không phản ánh hoạt động kinh doanh của doanh nghiệp cơ sở.")
        elif r["mask_roundup"]:
            reasons.append("Tin tức cơ cấu chỉ số VN30 / quỹ ETF thị trường chung, mã cổ phiếu không phải thực thể tiêu điểm trong bài.")
        elif r["mask_admin"]:
            reasons.append("Thông báo thủ tục hành chính thuần túy không chứa số liệu hay nội dung kinh doanh trọng yếu.")
        else:
            reasons.append("Bài viết ngoài phạm vi tiêu điểm của cổ phiếu mục tiêu.")

    purged_df["round_2_rejection_reason"] = reasons

    # Drop temporary calculation columns
    drop_temp = ["mask_stubs", "mask_digest", "mask_cw", "in_title", "mask_roundup", "mask_admin"]
    clean_df = clean_df.drop(columns=drop_temp)

    # Save clean train_ready
    logging.info(f"Ghi file train_ready_useful_news_v2.parquet ({len(clean_df)} dòng)...")
    clean_df.to_parquet(train_path, index=False)

    # Update enriched_news_v2
    logging.info("Đồng bộ hóa nhãn loại trừ sang enriched_news_v2.parquet...")
    purged_id_map = dict(zip(purged_df["article_id"], purged_df["round_2_rejection_reason"]))

    for idx, r in df_en.iterrows():
        aid = r["article_id"]
        if aid in purged_id_map:
            df_en.at[idx, "is_useful"] = False
            df_en.at[idx, "rejection_reason"] = purged_id_map[aid]

            cat_val = df_en.at[idx, "catalysts"]
            cat_dict = {}
            if isinstance(cat_val, str):
                try:
                    cat_dict = json.loads(cat_val)
                except Exception:
                    pass
            elif isinstance(cat_val, dict):
                cat_dict = cat_val.copy()

            cat_dict["primary"] = "other.general"
            cat_dict["secondary"] = []
            cat_dict["confidence"] = {"other.general": 0.95}
            df_en.at[idx, "catalysts"] = json.dumps(cat_dict, ensure_ascii=False) if isinstance(cat_val, str) else cat_dict

    df_en.to_parquet(en_path, index=False)
    logging.info("Đã đồng bộ enriched_news_v2.parquet thành công.")

    # Save audit CSV
    audit_csv = PROJECT_ROOT / "data" / "archive" / "audit_phase_9_round_2_purged.csv"
    purged_df[["article_id", "ticker", "date", "title", "url", "round_2_rejection_reason"]].to_csv(audit_csv, index=False)
    logging.info(f"Đã lưu audit log tại {audit_csv}")
    print("HOÀN THÀNH XUẤT SẮC!")

if __name__ == "__main__":
    main()
