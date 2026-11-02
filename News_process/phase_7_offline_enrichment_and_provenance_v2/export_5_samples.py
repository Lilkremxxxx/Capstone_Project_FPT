#!/usr/bin/env python3
"""
scripts/export_5_samples.py
--------------------------------------------------------------------------------
Exports 5 representative processed articles (with full content and complete
Format B API results) to both Markdown and JSON for quality inspection.
--------------------------------------------------------------------------------
"""

import json
from pathlib import Path
import pandas as pd

MASTER_PARQUET = Path("data/news.parquet")
CHECKPOINT_JSONL = Path("data/format_b_results.jsonl")
OUT_MD = Path("data/sample_5_processed_articles.md")
OUT_JSON = Path("data/sample_5_processed_articles.json")

def main():
    df = pd.read_parquet(MASTER_PARQUET)

    recent_records = []
    with open(CHECKPOINT_JSONL, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= 38740:
                try:
                    rec = json.loads(line)
                    recent_records.append(rec)
                except Exception:
                    pass

    mbb_div = next(r for r in recent_records if "Chia cổ tức 35%" in r.get("title", ""))
    nkg_earn = next(r for r in recent_records if "Thép Nam Kim (NKG) báo lỗ quý thứ 3" in r.get("title", ""))
    mbb_own = next(r for r in recent_records if "Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp" in r.get("title", ""))
    nvl_sub = next(r for r in recent_records if "Công ty con của Novaland báo lỗ" in r.get("title", ""))
    ctg_pr = next(r for r in recent_records if "VietinBank ra mắt V-Wealth" in r.get("title", ""))

    picks = [mbb_div, nkg_earn, mbb_own, nvl_sub, ctg_pr]

    json_export = []
    md_blocks = []

    md_blocks.append("""# 📑 BÁO CÁO ĐỐI SOÁT & KIỂM TRA CHẤT LƯỢNG TIỀN XỬ LÝ TIN TỨC TÀI CHÍNH (FORMAT B)
> **Dự án:** Multimodal Stock Trend Prediction with Explainable Financial Transformer  
> **Thời gian xuất mẫu:** 2026-09-28  
> **Mục đích:** Thẩm định chất lượng trích xuất số liệu định lượng (Raw Scalars), phân loại Catalyst Type, và Tóm tắt song ngữ 3 khía cạnh (Format B) trên nội dung toàn văn bài báo.

---
""")

    for i, p in enumerate(picks, 1):
        idx = p["index"]
        row = df.loc[idx]
        full_content = str(row["content"]).strip()
        ticker = p["ticker"]
        title = p["title"]

        export_item = {
            "sample_id": i,
            "index_in_dataset": int(idx),
            "ticker": ticker,
            "title": title,
            "url": str(row["url"]),
            "publish_time": str(row["publish_time"]),
            "source": str(row.get("source", "")),
            "model_used": p.get("model_used", ""),
            "api_results": {
                "is_useful": p.get("is_useful"),
                "rejection_reason": p.get("rejection_reason"),
                "catalyst_type": p.get("catalyst_type"),
                "numerical_features": p.get("numerical_features"),
                "summary_vi": p.get("summary_vi"),
                "summary_en": p.get("summary_en"),
            },
            "full_content": full_content
        }
        json_export.append(export_item)

        num_feats = p.get("numerical_features", {})
        num_table = []
        for k, v in num_feats.items():
            if v is not None:
                if isinstance(v, float) and v >= 1e9:
                    num_table.append(f"| `{k}` | **{v:,.0f}** ({v/1e9:.2f} tỷ VNĐ) |")
                elif isinstance(v, (int, float)):
                    num_table.append(f"| `{k}` | **{v:,.2f}** |")
                else:
                    num_table.append(f"| `{k}` | **{v}** |")
            else:
                num_table.append(f"| `{k}` | *null* |")
        num_table_str = "\n".join(num_table)

        sum_vi = p.get("summary_vi", {})
        sum_en = p.get("summary_en", {})
        rej_reason = p.get("rejection_reason", "")
        status_badge = "🟢 **HỮU ÍCH (is_useful = true)**" if p.get("is_useful") else "🔴 **REJECT (is_useful = false)**"

        md_blocks.append(f"""## 📌 MẪU {i}: [{ticker}] {title}

* **Mã cổ phiếu:** `{ticker}`
* **Thời gian xuất bản:** `{row['publish_time']}`
* **Nguồn báo:** `{row.get('source', '')}`
* **Link bài gốc:** [{row['url']}]({row['url']})
* **Trạng thái phân loại:** {status_badge}
* **Lý do từ chối (nếu có):** {rej_reason if rej_reason else "*(Không có - Bài viết hữu ích đối với định giá & xu hướng giá)*"}
* **Phân loại sự kiện (`catalyst_type`):** `{p.get('catalyst_type')}`
* **Model LLM thực thi:** `{p.get('model_used')}`

---

### 1. 📊 Các Số Liệu Định Lượng Trích Xuất (Numerical Features)

| Tên biến số định lượng | Giá trị trích xuất từ văn bản |
| :--- | :--- |
{num_table_str}

---

### 2. 📝 Tóm Tắt Format B Song Ngữ (3 Khía Cạnh)

#### 🇻🇳 Tiếng Việt (`summary_vi`):
* **Sự kiện & Thực thể (`su_kien_va_thuc_the`):**  
  > {sum_vi.get('su_kien_va_thuc_the', '')}
* **Sắc thái chiến lược (`sac_thai_chien_luoc`):**  
  > {sum_vi.get('sac_thai_chien_luoc', '')}
* **Kênh truyền dẫn thị trường (`kenh_truyen_dan_thi_truong`):**  
  > {sum_vi.get('kenh_truyen_dan_thi_truong', '')}

#### 🇬🇧 Tiếng Anh (`summary_en`):
* **Event & Entities (`event_and_entities`):**  
  > {sum_en.get('event_and_entities', '')}
* **Strategic Context (`strategic_context`):**  
  > {sum_en.get('strategic_context', '')}
* **Market Transmission Channel (`market_transmission_channel`):**  
  > {sum_en.get('market_transmission_channel', '')}

---

### 3. 📰 Nội Dung Toàn Văn Bài Báo (Full Content)

```text
{full_content}
```

---
""")

    OUT_JSON.write_text(json.dumps(json_export, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Đã ghi file JSON thành công: {OUT_JSON}")

    OUT_MD.write_text("\n".join(md_blocks), encoding="utf-8")
    print(f"✅ Đã ghi file Markdown thành công: {OUT_MD}")

if __name__ == "__main__":
    main()
