"""V6 Ground Truth News Module: News context and media attention by sample.

Builds data/work/news_by_sample.parquet:
- 5-trading-session window of approved news articles (positions t-4..t).
- Up to 3 selected articles prioritized by catalyst type and recency.
- Exact Vietnamese pillar text and model input prompt text.
- Provenance facts JSON with masked quantitative figures.
- Joined media attention features for decision_regime == 'intraday_atc'.
"""
import os
import time
from collections import Counter, defaultdict

import pandas as pd

from common import (
    NEWS_WINDOW_SESSIONS,
    TZ,
    WORK,
    calendar,
    snap,
    to_json,
    work,
)

CATALYST_VN = {
    "earnings_release": "Kết quả kinh doanh",
    "ownership_change": "Thay đổi sở hữu",
    "operational_expansion": "Mở rộng hoạt động",
    "dividend_issuance": "Cổ tức",
    "debt_issuance": "Phát hành nợ",
    "business_partnership": "Hợp tác kinh doanh",
    "management_change": "Thay đổi nhân sự quản lý",
    "legal_penalty": "Pháp lý/xử phạt",
    "m_and_a": "M&A",
    "debt_redemption": "Mua lại/trả nợ trái phiếu",
    "equity_issuance": "Phát hành cổ phiếu",
    "macro_industry": "Vĩ mô/ngành",
    "market_wrap": "Diễn biến thị trường",
    "administrative": "Hành chính",
    "other": "Khác",
}

CATALYST_ORDER = list(CATALYST_VN.keys())
CATALYST_PRIO = {cat: i for i, cat in enumerate(CATALYST_ORDER)}
CATALYST_VN_ORDER_IDX = {vn: i for i, vn in enumerate(CATALYST_VN.values())}

FIGURE_SPECS = [
    ("feat_revenue_vnd_adj", "mask_revenue_adj", "VND"),
    ("feat_net_profit_vnd_adj", "mask_net_profit_adj", "VND"),
    ("feat_pre_tax_profit_vnd_adj", "mask_pre_tax_profit_adj", "VND"),
    ("feat_yoy_growth_pct_adj", "mask_yoy_growth_adj", "%"),
    ("feat_cash_dividend_pct", "mask_cash_dividend", "%"),
    ("feat_stock_dividend_pct", "mask_stock_dividend", "%"),
    ("feat_shares_volume", "mask_shares_volume", "shares"),
    ("feat_deal_value_vnd", "mask_deal_value", "VND"),
    ("feat_ownership_pct_target", "mask_ownership_pct_target", "%"),
    ("feat_ownership_pct_change", "mask_ownership_pct_change", "%"),
]

NUMERIC_MEDIA_COLS = [
    "company_news_volume_total",
    "company_news_volume_useful",
    "company_news_volume_noise",
    "useful_news_ratio",
    "counterparty_news_volume",
    "sector_macro_context_volume",
    "total_context_volume",
    "unique_sources_count",
    "media_source_hhi",
    "max_cluster_size_so_far",
    "max_minutes_since_first_article",
    "news_velocity_30m_sum",
    "news_velocity_60m_sum",
    "has_earnings_news",
    "has_corporate_action",
    "has_debt_news",
]

PILLAR_EMPTY = (
    "3. SỰ KIỆN XÚC TÁC & TIN TỨC (5 PHIÊN GẦN NHẤT):\n"
    "- Không có tin doanh nghiệp đã kiểm duyệt trong 5 phiên gần nhất."
)
PROMPT_EMPTY = "Tin tức 5 phiên gần nhất: không có tin doanh nghiệp đã kiểm duyệt."


def format_event_text(text: str) -> str:
    """Event text = sum_event_vi stripped; if longer than 320 characters cut at

    the last sentence end ('. ') or ';' before 320 and end with '…'. Never invent text.
    """
    s = (text or "").strip()
    if len(s) <= 320:
        return s
    sub = s[:320]
    pos_dot = sub.rfind(". ")
    pos_semi = sub.rfind(";")
    cut = max(pos_dot, pos_semi)
    if cut != -1:
        return sub[:cut].rstrip(".,; ") + "…"
    return sub.rstrip(".,; ") + "…"


class ArticleRecord:
    __slots__ = (
        "article_id",
        "ticker",
        "effective_trade_date",
        "eff_dt",
        "date_str",
        "publish_time_local",
        "pub_dt_local",
        "pub_ts",
        "source",
        "catalyst_type_fixed",
        "catalyst_vn",
        "catalyst_prio",
        "growth_direction_fixed",
        "cluster_id_causal",
        "is_cluster_head_causal",
        "event_text",
        "figures",
    )

    def __init__(self, r):
        self.article_id = int(r["article_id"])
        self.ticker = str(r["ticker"])
        eff = r["effective_trade_date"]
        self.effective_trade_date = eff
        self.eff_dt = pd.to_datetime(eff)
        self.date_str = eff.strftime("%d/%m/%Y")

        pub = r["publish_time"]
        pub_local = pub.tz_convert(TZ) if hasattr(pub, "tz_convert") else pd.to_datetime(pub).tz_convert(TZ)
        self.pub_dt_local = pub_local
        self.publish_time_local = pub_local.isoformat()
        self.pub_ts = pub_local.timestamp()

        self.source = str(r["source"]) if pd.notna(r["source"]) else ""
        c_type = str(r["catalyst_type_fixed"]) if pd.notna(r["catalyst_type_fixed"]) else "other"
        self.catalyst_type_fixed = c_type
        self.catalyst_vn = CATALYST_VN.get(c_type, "Khác")
        self.catalyst_prio = CATALYST_PRIO.get(c_type, 99)

        g_dir = str(r["growth_direction_fixed"]) if pd.notna(r["growth_direction_fixed"]) else "neutral"
        self.growth_direction_fixed = g_dir

        self.cluster_id_causal = str(r["cluster_id_causal"])
        self.is_cluster_head_causal = bool(r["is_cluster_head_causal"])
        self.event_text = format_event_text(r["sum_event_vi"])

        figs = []
        for f_col, m_col, unit in FIGURE_SPECS:
            if r[m_col] == 1 and pd.notna(r[f_col]):
                figs.append({
                    "subject_entity": self.ticker,
                    "metric": f_col.removeprefix("feat_"),
                    "value": float(r[f_col]),
                    "unit": unit,
                    "period": None,
                    "source_span": f"news:{self.article_id}:{f_col}",
                })
        self.figures = figs


def build_news_by_sample():
    start_time = time.time()
    print("Loading inputs...")
    sk = work("skeleton")
    news = snap("news_articles_input")
    media = snap("news_media_attention")

    print(f"Skeleton samples: {len(sk):,}, News articles: {len(news):,}, Media rows: {len(media):,}")

    cal = calendar()
    cal_dates = list(cal)
    date_to_window = {d: cal_dates[max(0, pos - NEWS_WINDOW_SESSIONS + 1) : pos + 1] for pos, d in enumerate(cal_dates)}

    # Index articles by ticker and effective_trade_date
    print("Indexing articles...")
    articles_by_ticker_date = defaultdict(lambda: defaultdict(list))
    for _, r in news.iterrows():
        art = ArticleRecord(r)
        articles_by_ticker_date[art.ticker][art.eff_dt].append(art)

    print("Processing samples for news pillars, prompts, and facts...")
    records = []
    cutoff_violations = 0

    for _, row in sk.iterrows():
        sample_id = row["sample_id"]
        ticker = row["ticker"]
        d = row["date"]
        cutoff_dt = pd.to_datetime(d).tz_localize(TZ) + pd.Timedelta(hours=14, minutes=15)

        w_dates = date_to_window.get(d, [])
        t_news = articles_by_ticker_date.get(ticker, {})

        eligible = []
        for wd in w_dates:
            if wd in t_news:
                eligible.extend(t_news[wd])

        n = len(eligible)
        if n == 0:
            records.append({
                "sample_id": sample_id,
                "news_n_articles_5s": 0,
                "news_all_article_ids": "[]",
                "news_selected_article_ids": "[]",
                "news_catalyst_types": "[]",
                "news_facts_json": "[]",
                "news_pillar_vi": PILLAR_EMPTY,
                "news_prompt_vi": PROMPT_EMPTY,
            })
            continue

        # Hard check: publish_time (local) <= t 14:15 local
        for a in eligible:
            if a.pub_dt_local > cutoff_dt:
                cutoff_violations += 1

        # Sort all eligible articles: order eligible by catalyst priority,
        # then effective_trade_date desc, then publish_time desc
        eligible.sort(key=lambda a: (a.catalyst_prio, -a.eff_dt.value, -a.pub_ts))

        # Cluster deduplication: keep at most one article per cluster_id_causal (prefer is_cluster_head_causal)
        by_cluster = defaultdict(list)
        for a in eligible:
            by_cluster[a.cluster_id_causal].append(a)

        cluster_reps = []
        for cid, arts in by_cluster.items():
            head = next((a for a in arts if a.is_cluster_head_causal), None)
            if head is not None:
                cluster_reps.append(head)
            else:
                best = min(arts, key=lambda a: (a.catalyst_prio, -a.eff_dt.value, -a.pub_ts))
                cluster_reps.append(best)

        # Re-sort representatives and take the first 3
        cluster_reps.sort(key=lambda a: (a.catalyst_prio, -a.eff_dt.value, -a.pub_ts))
        selected = cluster_reps[:3]

        # Distinct VN labels of all eligible, most frequent first
        c_counts = Counter(a.catalyst_vn for a in eligible)
        sorted_labels = sorted(c_counts.keys(), key=lambda lbl: (-c_counts[lbl], CATALYST_VN_ORDER_IDX.get(lbl, 99)))
        labels_str = ", ".join(sorted_labels)

        # Pillar text
        pillar_header = (
            f"3. SỰ KIỆN XÚC TÁC & TIN TỨC (5 PHIÊN GẦN NHẤT):\n"
            f"- Có {n} tin doanh nghiệp trong 5 phiên gần nhất (nhóm xúc tác: {labels_str})."
        )
        pillar_lines = [pillar_header]
        prompt_lines = [f"Tin tức 5 phiên gần nhất ({n} tin):"]

        facts = []
        for a in selected:
            pillar_lines.append(f"- [{a.date_str}] {a.catalyst_vn}: {a.event_text} [SRC: News_{a.article_id}]")
            prompt_lines.append(f"- [{a.date_str}] {a.catalyst_vn}: {a.event_text}")
            facts.append({
                "article_id": a.article_id,
                "effective_trade_date": str(a.effective_trade_date),
                "publish_time_local": a.publish_time_local,
                "source": a.source,
                "catalyst_type": a.catalyst_type_fixed,
                "growth_direction": a.growth_direction_fixed,
                "event_text": a.event_text,
                "figures": a.figures,
            })

        records.append({
            "sample_id": sample_id,
            "news_n_articles_5s": n,
            "news_all_article_ids": to_json([a.article_id for a in eligible]),
            "news_selected_article_ids": to_json([a.article_id for a in selected]),
            "news_catalyst_types": to_json([a.catalyst_type_fixed for a in eligible]),
            "news_facts_json": to_json(facts),
            "news_pillar_vi": "\n".join(pillar_lines),
            "news_prompt_vi": "\n".join(prompt_lines),
        })

    assert cutoff_violations == 0, f"Found {cutoff_violations} cutoff violations!"
    print("0 cutoff violations confirmed across all eligible articles.")

    df_news = pd.DataFrame(records)

    # Process media attention
    print("Joining media attention...")
    m_atc = media[media["decision_regime"] == "intraday_atc"].copy()
    m_atc["date"] = pd.to_datetime(m_atc["trade_date"])

    media_renames = {}
    for c in NUMERIC_MEDIA_COLS:
        if c.startswith("media_"):
            media_renames[c] = c
        else:
            media_renames[c] = f"media_{c}"
    m_atc = m_atc.rename(columns=media_renames)
    renamed_media_cols = list(media_renames.values())

    m_atc["media_has_row"] = 1
    media_keep = ["ticker", "date", "media_has_row"] + renamed_media_cols

    sk_keys = sk[["sample_id", "ticker", "date"]]
    df_media = sk_keys.merge(m_atc[media_keep], on=["ticker", "date"], how="left")
    df_media["media_has_row"] = df_media["media_has_row"].fillna(0).astype(int)
    for c in renamed_media_cols:
        df_media[c] = df_media[c].fillna(0)

    # Combine news and media features
    out_cols = [
        "sample_id",
        "news_n_articles_5s",
        "news_all_article_ids",
        "news_selected_article_ids",
        "news_catalyst_types",
        "news_facts_json",
        "news_pillar_vi",
        "news_prompt_vi",
        "media_has_row",
    ] + renamed_media_cols

    merged_df = df_news.merge(
        df_media[["sample_id", "media_has_row"] + renamed_media_cols],
        on="sample_id",
        how="left",
        validate="one_to_one",
    )[out_cols]

    assert len(merged_df) == len(sk), f"Row count mismatch: {len(merged_df)} vs {len(sk)}"
    assert merged_df["sample_id"].is_unique, "sample_id is not unique"
    assert (merged_df["sample_id"] == sk["sample_id"]).all(), "sample_id alignment mismatch"

    os.makedirs(WORK, exist_ok=True)
    out_path = os.path.join(WORK, "news_by_sample.parquet")
    print(f"Writing to {out_path}...")
    merged_df.to_parquet(out_path, index=False)

    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.2f}s. Saved {len(merged_df):,} rows with {len(merged_df.columns)} columns.")
    return merged_df, elapsed


if __name__ == "__main__":
    build_news_by_sample()
