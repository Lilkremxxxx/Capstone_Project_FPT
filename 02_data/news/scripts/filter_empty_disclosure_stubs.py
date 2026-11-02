import pandas as pd
import numpy as np
import json
import re
import unicodedata
import logging
from pathlib import Path
from difflib import SequenceMatcher

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def normalize_text(text: str) -> str:
    """Normalizes Unicode NFC, spaces, and common acronyms."""
    text = unicodedata.normalize('NFC', str(text).lower())
    text = text.replace('\xa0', ' ')
    text = text.replace('qúy', 'quý')
    text = re.sub(r'\bhđqt\b', 'hội đồng quản trị', text)
    text = re.sub(r'\bbctc\b', 'báo cáo tài chính', text)
    text = re.sub(r'\bđhđcđ\b', 'đại hội đồng cổ đông', text)
    text = re.sub(r'\bcbtt\b', 'công bố thông tin', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def is_line_trivial(line: str, t_norm: str) -> bool:
    """Determines if a single line inside the content is just title or announcement boilerplate."""
    if len(line) < 15:
        return True
    if line in t_norm or t_norm in line:
        return True
    # Strip ticker from title
    t_core = re.sub(r'^[a-z0-9_]{3,4}\s+', '', t_norm)
    if line in t_core or t_core in line:
        return True
    # High sequence similarity with title
    if SequenceMatcher(None, line, t_norm).ratio() > 0.65:
        return True
    if SequenceMatcher(None, line, t_core).ratio() > 0.65:
        return True
    # Boilerplate patterns
    bp_patterns = [
        r'thông báo .* như sau',
        r'công bố .* như sau',
        r'báo cáo .* như sau',
        r'giải trình .* như sau',
        r'công bố thông tin',
        r'tài liệu đính kèm',
        r'file đính kèm',
        r'announces the reviewed',
        r'thông qua việc triển khai phương án',
    ]
    if any(re.search(p, line) for p in bp_patterns):
        return True
    return False

def is_empty_disclosure_stub(title: str, content: str, has_numeric_feat: bool) -> tuple[bool, str]:
    """
    Determines if an article is an empty disclosure stub with zero analytical content.
    Returns: (is_stub: bool, reason: str)
    """
    # Rule 1: Always protect articles with verified provenance numeric features
    if has_numeric_feat:
        return False, "has_numeric_features"
        
    c = str(content).strip()
    t = str(title).strip()
    
    # Rule 2: Empty or trivial content length
    if not c or len(c) < 30:
        return True, "content_empty_or_trivial"
        
    # Long articles (> 350 chars) are kept unless purely repetitive
    if len(c) > 350:
        return False, "content_long_enough"
        
    t_norm = normalize_text(t)
    lines = [normalize_text(l) for l in c.split('\n') if len(normalize_text(l)) > 5]
    
    if len(lines) == 0:
        return True, "no_valid_lines"
        
    # Rule 3: Direct line repetition (e.g. title repeated multiple times)
    if len(lines) >= 2 and len(set(lines)) < len(lines):
        return True, "repetitive_lines_stub"
        
    # Rule 4: All lines are trivial or match title/boilerplate
    if all(is_line_trivial(l, t_norm) for l in lines):
        return True, "all_lines_trivial_stub"
        
    # Rule 5: Very short content (< 180 chars) without journalistic reporting or metrics
    if len(c) < 180:
        c_low = c.lower()
        # Exceptions for genuine short journalistic sentences (e.g., BT projects, market digests)
        if any(w in c_low for w in ["tỷ đồng", "triệu đồng", "%", "khối ngoại", "tự doanh", "nhà đầu tư", "quy mô lớn"]):
            return False, "short_news_with_facts"
        # If it has attachment markers or is just filing headers
        if any(p in c_low for p in [".pdf", "đính kèm", "cbtt", "bctc", "nghị quyết", "giải trình"]):
            return True, "short_attachment_filing"
            
    return False, "valid"

def run_thorough_filtering():
    en_path = Path("data/enriched_news_v2.parquet")
    train_path = Path("data/train_ready_useful_news_v2.parquet")
    audit_csv_path = Path("data/archive/audit_empty_stubs_filtered.csv")
    audit_md_path = Path("data/archive/audit_empty_stubs_filtered.md")
    
    logging.info(f"Loading {en_path}...")
    df_en = pd.read_parquet(en_path)
    logging.info(f"Loaded {len(df_en)} rows from enriched_news_v2.")
    
    mask_cols = [c for c in df_en.columns if c.startswith('mask_')]
    df_en['has_num_feat'] = (df_en[mask_cols].sum(axis=1) > 0)
    
    useful_mask = df_en["is_useful"] == True
    logging.info(f"Current useful articles: {useful_mask.sum()} / {len(df_en)}")
    
    stub_flags = []
    stub_reasons = []
    
    for idx, r in df_en.iterrows():
        if not r["is_useful"]:
            stub_flags.append(False)
            stub_reasons.append("already_rejected")
            continue
            
        is_stub, reason = is_empty_disclosure_stub(r["title"], r["content"], r["has_num_feat"])
        stub_flags.append(is_stub)
        stub_reasons.append(reason)
        
    df_en["new_stub_flag"] = stub_flags
    df_en["stub_reason"] = stub_reasons
    
    stubs_df = df_en[df_en["new_stub_flag"]].copy()
    num_stubs = len(stubs_df)
    logging.info(f"Identified {num_stubs} empty disclosure stubs among currently useful articles.")
    
    # Update df_en columns for stubs
    rejection_text = "Bản tin công bố thông tin dạng đầu mục đính kèm tệp PDF, không chứa nội dung phân tích chi tiết."
    
    for idx in stubs_df.index:
        df_en.at[idx, "is_useful"] = False
        df_en.at[idx, "rejection_reason"] = rejection_text
        
        # Reset catalysts to administrative.general
        cat_val = df_en.at[idx, "catalysts"]
        cat_dict = {}
        if isinstance(cat_val, str):
            try:
                cat_dict = json.loads(cat_val)
            except Exception:
                pass
        elif isinstance(cat_val, dict):
            cat_dict = cat_val.copy()
            
        cat_dict["primary"] = "administrative.general"
        cat_dict["secondary"] = []
        cat_dict["confidence"] = {"administrative.general": 0.95}
        df_en.at[idx, "catalysts"] = json.dumps(cat_dict, ensure_ascii=False) if isinstance(cat_val, str) else cat_dict
        
    df_en_to_save = df_en.drop(columns=["has_num_feat", "new_stub_flag", "stub_reason"])
    
    logging.info(f"Saving updated {en_path}...")
    df_en_to_save.to_parquet(en_path, index=False)
    
    # Save train_ready dataset (only is_useful == True)
    df_train = df_en_to_save[df_en_to_save["is_useful"] == True].copy().reset_index(drop=True)
    logging.info(f"Saving train-ready dataset: {len(df_train)} rows to {train_path}...")
    df_train.to_parquet(train_path, index=False)
    
    # Export audit files
    logging.info("Generating comprehensive audit files...")
    audit_data = []
    for idx, r in stubs_df.iterrows():
        audit_data.append({
            "article_id": r["article_id"],
            "ticker": r["ticker"],
            "publish_time": str(r["publish_time"])[:10],
            "title": r["title"],
            "content_len": len(str(r["content"])),
            "content_snippet": str(r["content"])[:200].replace("\n", " ").strip(),
            "stub_reason": r["stub_reason"],
        })
    audit_export_df = pd.DataFrame(audit_data)
    # Append to existing audit csv if exists
    if audit_csv_path.exists():
        old_audit = pd.read_csv(audit_csv_path)
        combined_audit = pd.concat([old_audit, audit_export_df], ignore_index=True).drop_duplicates(subset=["article_id"])
        combined_audit.to_csv(audit_csv_path, index=False)
        total_stubs_filtered = len(combined_audit)
    else:
        audit_export_df.to_csv(audit_csv_path, index=False)
        total_stubs_filtered = len(audit_export_df)
        
    with open(audit_md_path, "w", encoding="utf-8") as f:
        f.write("# BÁO CÁO KIỂM TOÁN LOẠI BỎ BẢN TIN RỖNG / ĐÍNH KÈM PDF (EMPTY DISCLOSURE STUBS)\n\n")
        f.write(f"- **Tổng số bài bị loại bỏ khỏi train-ready (toàn bộ đợt lọc):** {total_stubs_filtered:,} bài\n")
        f.write(f"- **Tập train-ready sạch cuối cùng:** {len(df_train):,} bài\n")
        f.write(f"- **File CSV chi tiết toàn bộ các bài bị loại:** `{audit_csv_path}`\n\n")
        
        f.write("## 1. Phân loại lý do loại bỏ trong đợt lọc này\n\n")
        f.write("| Lý do nhận diện | Số lượng | Tỷ lệ (%) | Bản chất |\n")
        f.write("|---|---:|---:|---|\n")
        for reason, count in stubs_df["stub_reason"].value_counts().items():
            f.write(f"| `{reason}` | {count:,} | {count/num_stubs*100:.2f}% | Phát hiện vỏ bài báo lặp lại tiêu đề / không chứa dữ kiện |\n")
            
        f.write("\n## 2. Danh sách 30 bài mẫu mới nhất vừa được xử lý\n\n")
        f.write("| Article ID | Ticker | Ngày | Tiêu đề | Độ dài Content | Trích đoạn nội dung |\n")
        f.write("|---:|:---:|:---:|:---|---:|:---|\n")
        for idx, r in audit_export_df.head(30).iterrows():
            clean_snip = r["content_snippet"].replace("|", "\\|")
            clean_title = r["title"].replace("|", "\\|")
            f.write(f"| {r['article_id']} | `{r['ticker']}` | {r['publish_time']} | {clean_title} | {r['content_len']} | {clean_snip[:120]}... |\n")
            
    logging.info(f"Saved audit Markdown to {audit_md_path}")
    logging.info("Thorough filtering complete!")

if __name__ == "__main__":
    run_thorough_filtering()
