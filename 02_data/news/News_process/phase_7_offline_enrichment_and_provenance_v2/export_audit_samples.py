#!/usr/bin/env python3
"""
scripts/export_audit_samples.py
--------------------------------------------------------------------------------
Exports 6 diverse, audited sample articles into Markdown format for user inspection.
Includes full before/after cleaning metrics, provenance source sentences,
accounting classifications, multi-horizon impact, and market excess returns.
--------------------------------------------------------------------------------
"""

import sys
import json
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
from scripts.offline_enrichment_pipeline import (
    MarketContextEngine,
    enrich_single_article
)


def main():
    output_md = Path("data/audit_samples_after_enrichment.md")

    print("📊 Khởi tạo MarketContextEngine và nạp cơ sở dữ liệu...")
    market_engine = MarketContextEngine()
    df_news = pd.read_parquet("data/news.parquet")

    # 6 Target representative queries
    sample_queries = [
        {"ticker": "MBB", "pat": "MB dự chia cổ tức 35%"},
        {"ticker": "NKG", "pat": "Thép Nam Kim (NKG) báo lỗ quý thứ 3"},
        {"ticker": "NVL", "pat": "Công ty con của Novaland (NVL) báo lãi"},
        {"ticker": "MBB", "pat": "Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp"},
        {"ticker": "CTG", "pat": "VietinBank ra mắt tính năng “Đầu tư tự động”"},
        {"ticker": "VHM", "pat": "Vinhomes dự kiến chào bán 5.000 tỷ đồng trái phiếu riêng lẻ"}
    ]

    found_records = []

    with open("data/format_b_results.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            title = item.get("title", "")
            ticker = item.get("ticker", "")
            for q in sample_queries:
                if q["ticker"] == ticker and q["pat"] in title:
                    found_records.append(item)
                    break
            if len(found_records) >= len(sample_queries):
                break

    print(f"📦 Đã tìm thấy {len(found_records)} mẫu khớp chính xác.")

    md_lines = []
    md_lines.append("# BÁO CÁO HẬU KIỂM DỮ LIỆU BÁO CHÍ (AUDIT SAMPLES AFTER OFFLINE ENRICHMENT)")
    md_lines.append("")
    md_lines.append("> **Mục đích:** Đánh giá chất lượng thực tế của dữ liệu sau khi thực hiện bóc tách boilerplate, xác thực provenance câu nguồn, ánh xạ danh mục catalyst đa nhãn và tích hợp bối cảnh thị trường.")
    md_lines.append("")

    for i, raw_article in enumerate(found_records, 1):
        idx = raw_article.get("index")

        # Merge fields from df_news
        if idx in df_news.index:
            row = df_news.loc[idx]
            raw_article["content"] = str(row["content"]) if pd.notna(row["content"]) else ""
            raw_article["publish_time"] = str(row["publish_time"]) if pd.notna(row["publish_time"]) else ""
            raw_article["url"] = str(row["url"]) if pd.notna(row["url"]) else ""
            raw_article["source"] = str(row["source"]) if pd.notna(row["source"]) else ""

        enriched = enrich_single_article(raw_article, market_engine)
        r = enriched["news"]

        meta = r.get("metadata") or {}
        prov = r.get("provenance_spans") or {}
        cats = r.get("catalysts") or {}
        lbls = r.get("labels") or {}
        ctx = r.get("market_context") or {}
        causal = r.get("causal_time") or {}
        dims = r.get("impact_dimensions") or {}

        raw_len = meta.get("raw_content_length", 0)
        clean_len = meta.get("cleaned_content_length", 0)
        stripped = max(0, raw_len - clean_len)

        md_lines.append(f"## MẪU {i}: [{r['ticker']}] {r['title']}")
        md_lines.append(f"- **URL:** {r['url']}")
        md_lines.append(f"- **Nguồn báo chí (Source):** `{r.get('source')}` | **Tác giả (Author):** `{r.get('author')}`")
        md_lines.append(f"- **Thời điểm công bố (Publish Time):** `{r.get('publish_time')}` | **Ngày (Date):** `{r.get('date')}`")
        md_lines.append(f"- **Causal Alignment:** Phiên hiệu lực: `{causal.get('effective_session')}` | Ngày T0 tính giá: `{causal.get('t0_date')}`")
        is_useful_str = "HỮU ÍCH (Có catalyst trọng yếu)" if meta.get("is_useful") else f"LOẠI BỎ (Lý do: {meta.get('rejection_reason')})"
        md_lines.append(f"- **Phân loại hữu ích (is_useful):** `{is_useful_str}`")
        md_lines.append(f"- **Dọn rác semantic:** Gốc `{raw_len:,} ký tự` $\\rightarrow$ Sau dọn `{clean_len:,} ký tự` (Đã bóc tách **{stripped:,}** ký tự sidebar/rác)")
        md_lines.append("")

        # 1. Catalysts
        md_lines.append("### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)")
        md_lines.append(f"- **Primary Catalyst:** `{cats.get('primary')}`")
        md_lines.append(f"- **Secondary Catalysts:** `{list(cats.get('secondary', []))}`")
        conf_dict = {k: v for k, v in cats.get("confidence", {}).items() if v is not None}
        md_lines.append(f"- **Catalyst Confidence:** `{json.dumps(conf_dict, ensure_ascii=False)}`")
        md_lines.append(f"- **Impact Dimensions:**")
        md_lines.append(f"  - Tác động Cơ bản (Fundamental): `{dims.get('fundamental')}`")
        md_lines.append(f"  - Tâm lý Ngắn hạn (Short-term Sentiment): `{dims.get('short_term_sentiment')}`")
        md_lines.append(f"  - Kinh doanh Dài hạn (Long-term Business): `{dims.get('long_term_business')}`")
        md_lines.append("")

        # 2. Reasoning
        md_lines.append("### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)")
        md_lines.append("- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**")
        for ev in r.get("grounded_evidence", []):
            md_lines.append(f"  > \"{ev}\"")
        md_lines.append(f"- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**")
        md_lines.append(f"  > \"{r.get('financial_mechanism')}\"")
        md_lines.append("")

        # 3. Provenance
        md_lines.append("### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)")
        if prov and isinstance(prov, dict):
            for f_name, p_info in prov.items():
                if not isinstance(p_info, dict):
                    continue
                is_corrected = p_info.get("field") != p_info.get("original_field")
                audit_note = f" ⚠️ **ĐÃ SỬA LỖI PHÂN LOẠI KẾ TOÁN:** Từ `{p_info.get('original_field')}` thành `{p_info.get('field')}`" if is_corrected else ""
                val = p_info.get("value")
                val_fmt = f"{val:,.0f}" if isinstance(val, (int, float)) and abs(val) > 1000 else f"{val}"
                md_lines.append(f"- **Chỉ tiêu `{p_info.get('field')}`**{audit_note}:")
                md_lines.append(f"  - **Giá trị:** `{val_fmt} {p_info.get('unit')}` (Độ tin cậy: `{p_info.get('confidence')}`)")
                md_lines.append(f"  - **Câu nguồn trích xuất:** *\"{p_info.get('source_sentence')}\"*")
        else:
            md_lines.append("*(Không có chỉ tiêu định lượng cần đối soát trong bài viết này)*")
        md_lines.append("")

        # 4. Market Context & Labels
        md_lines.append("### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)")
        tech = ctx.get("technical_features", {}) or {}
        ohlcv = ctx.get("ohlcv", {}) or {}
        md_lines.append(f"- **T0 OHLCV ({causal.get('t0_date')}):** Mở `{ohlcv.get('open')}` | Cao `{ohlcv.get('high')}` | Thấp `{ohlcv.get('low')}` | Đóng `{ohlcv.get('close')}` | Khối lượng `{ohlcv.get('volume', 0):,}`")
        md_lines.append(f"- **Chỉ báo T0:** Return 1D=`{tech.get('return_1d_pct')}%` | Return 5D=`{tech.get('return_5d_pct')}%` | RSI 14=`{tech.get('rsi_14')}` | Vol Ratio 20D=`{tech.get('vol_ratio_20d')}` | Biến động 20D=`{tech.get('volatility_20d')}` | Beta 60D=`{tech.get('beta_60d')}`")
        md_lines.append("- **Bộ nhãn phản ứng giá tương lai:**")
        md_lines.append(f"  - `forward_return_1d`: `{lbls.get('forward_return_1d')}%` | `forward_return_5d`: `{lbls.get('forward_return_5d')}%` | `forward_return_20d`: `{lbls.get('forward_return_20d')}%`")
        md_lines.append(f"  - `vnindex_return_5d`: `{lbls.get('vnindex_return_5d')}%`")
        md_lines.append(f"  - **`excess_return_5d` (Alpha vs VN-Index):** **`{lbls.get('excess_return_5d')}%`**")
        md_lines.append(f"  - `abnormal_return_5d` (CAPM Model): `{lbls.get('abnormal_return_5d')}%`")
        md_lines.append(f"  - `risk_adjusted_return_5d` (Volatility Scaled): `{lbls.get('risk_adjusted_return_5d')}`")
        md_lines.append(f"  - 🎯 **`direction` (Primary Target):** **`{lbls.get('direction')}`**")
        md_lines.append(f"  - 🩺 **`reaction_regime` (Auxiliary Target):** **`{lbls.get('reaction_regime')}`**")
        md_lines.append("")

        # 5. Cleaned text preview
        md_lines.append("### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)")
        lines = str(r.get("content", "")).split("\n")
        preview = "\n".join(lines[:15])
        md_lines.append("```text")
        md_lines.append(preview)
        if len(lines) > 15:
            md_lines.append(f"... [Đã hiển thị 15/{len(lines)} dòng. Toàn bộ nội dung sạch được lưu trong dataset] ...")
        md_lines.append("```")
        md_lines.append("\n---\n")

    with open(output_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    print(f"✅ Đã xuất thành công {len(found_records)} mẫu đối soát vào: {output_md}")


if __name__ == "__main__":
    main()
