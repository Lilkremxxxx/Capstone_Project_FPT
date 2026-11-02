import pandas as pd
import numpy as np
import json
import re
import unicodedata
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 48 Tickers and their Vietnamese aliases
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

def is_entity_mentioned(ticker: str, title: str, content: str) -> bool:
    """Verifies that either the ticker symbol or the company name/aliases appear in the text."""
    t_clean = str(ticker).strip().lower()
    text = (str(title) + " " + str(content)).lower()
    
    # Word boundary match for ticker
    if re.search(r'\b' + re.escape(t_clean) + r'\b', text):
        return True
        
    aliases = COMPANY_ALIASES.get(ticker.upper(), [])
    for a in aliases:
        if a in text:
            return True
    return False

def run_phase_9_hardening():
    en_path = Path("data/enriched_news_v2.parquet")
    train_path = Path("data/train_ready_useful_news_v2.parquet")
    audit_csv_path = Path("data/archive/audit_phase_9_purged_records.csv")
    master_audit_csv = Path("data/archive/audit_empty_stubs_filtered.csv")
    
    logging.info(f"Loading {en_path}...")
    df_en = pd.read_parquet(en_path)
    df_train = pd.read_parquet(train_path)
    logging.info(f"Loaded {len(df_en)} rows from enriched, {len(df_train)} rows from current train_ready.")
    
    # Identify records currently in train_ready
    useful_indices = df_en[df_en["is_useful"] == True].index
    
    df_en["dt_parsed"] = pd.to_datetime(df_en["date"], errors="coerce")
    
    purge_reasons = {}
    
    for idx in useful_indices:
        r = df_en.loc[idx]
        t = str(r["ticker"]).strip().upper()
        title = str(r["title"])
        content = str(r["content"])
        dt = r["dt_parsed"]
        
        # 1. Temporal filter: Must be within 2020-2026
        if pd.isna(dt) or dt.year < 2020 or dt.year > 2026:
            purge_reasons[idx] = f"Ngoài phạm vi nghiên cứu (2020-2026): Năm {dt.year if not pd.isna(dt) else 'NaN'}"
            continue
            
        # 2. Entity binding filter: Must mention ticker or company name
        if not is_entity_mentioned(t, title, content):
            purge_reasons[idx] = "Rò rỉ chéo thực thể: cả Ticker lẫn Tên doanh nghiệp mục tiêu đều không xuất hiện trong bài."
            continue
            
        # 3. Market Wrap-up / Tu doanh filter: Regurgitation of end-of-day broker flows
        if "tự doanh" in title.lower():
            purge_reasons[idx] = "Tin tường thuật hồi tố giao dịch tự doanh cuối ngày, trùng lặp với nhánh kỹ thuật/OHLCV."
            continue
            
    logging.info(f"Total articles flagged for Phase 9 purge: {len(purge_reasons)}")
    
    # Apply purge to df_en
    audit_rows = []
    for idx, reason in purge_reasons.items():
        r = df_en.loc[idx]
        df_en.at[idx, "is_useful"] = False
        df_en.at[idx, "rejection_reason"] = reason
        
        # Set catalyst to other/administrative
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
        
        audit_rows.append({
            "article_id": r["article_id"],
            "ticker": r["ticker"],
            "date": str(r["date"])[:10],
            "title": r["title"],
            "content_len": len(str(r["content"]).strip()),
            "content_snippet": str(r["content"]).replace("\n", " ").strip()[:180],
            "purge_reason": reason,
        })
        
    df_en_to_save = df_en.drop(columns=["dt_parsed"])
    logging.info(f"Saving updated master {en_path}...")
    df_en_to_save.to_parquet(en_path, index=False)
    
    # Save final hardened train_ready dataset
    df_train_final = df_en_to_save[df_en_to_save["is_useful"] == True].copy().reset_index(drop=True)
    logging.info(f"Saving hardened train_ready dataset: {len(df_train_final)} rows to {train_path}...")
    df_train_final.to_parquet(train_path, index=False)
    
    # Export audit files
    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(audit_csv_path, index=False)
    logging.info(f"Saved Phase 9 audit CSV to {audit_csv_path}")
    
    # Also append to master audit CSV
    if master_audit_csv.exists():
        master_old = pd.read_csv(master_audit_csv)
        audit_renamed = audit_df.rename(columns={"purge_reason": "stub_reason", "date": "publish_time"})
        master_combined = pd.concat([master_old, audit_renamed], ignore_index=True).drop_duplicates(subset=["article_id"])
        master_combined.to_csv(master_audit_csv, index=False)
        logging.info(f"Updated master audit CSV ({len(master_combined)} total rejected records).")
        
    logging.info(f"PHASE 9 HARDENING COMPLETED SUCCESSFULLY! Final Train-Ready size: {len(df_train_final)} articles.")

if __name__ == "__main__":
    run_phase_9_hardening()
