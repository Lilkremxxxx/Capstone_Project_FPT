"""V7 Ground Truth News Feature Module: Explanation features and facts.

Pure function compute(inputs: dict) -> pd.DataFrame
Generates data/work/feat_news.parquet:
- sample_id
- numeric features f_news_*
- facts_news: JSON list of explanation facts built with common.fact(...)
"""
import math
import os
import re
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (
    LABEL_KNOWN_AFTER,
    WORK,
    expanding_z,
    fact,
    fmt_num,
    fmt_pct,
    fmt_price_k,
    fmt_ty,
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
CATALYST_PRIO = {cat: i for i, cat in enumerate(CATALYST_VN.keys())}

FIGURE_SPECS = [
    ("feat_net_profit_vnd_adj", "mask_net_profit_adj", "VND", "LNST"),
    ("feat_revenue_vnd_adj", "mask_revenue_adj", "VND", "Doanh thu"),
    ("feat_pre_tax_profit_vnd_adj", "mask_pre_tax_profit_adj", "VND", "LNTT"),
    ("feat_yoy_growth_pct_adj", "mask_yoy_growth_adj", "%", "Tăng trưởng lợi nhuận"),
    ("feat_cash_dividend_pct", "mask_cash_dividend", "%", "Cổ tức tiền mặt"),
    ("feat_stock_dividend_pct", "mask_stock_dividend", "%", "Cổ tức cổ phiếu"),
    ("feat_deal_value_vnd", "mask_deal_value", "VND", "Giá trị thương vụ"),
    ("feat_shares_volume", "mask_shares_volume", "shares", "Khối lượng giao dịch"),
    ("feat_ownership_pct_target", "mask_ownership_pct_target", "%", "Tỷ lệ sở hữu mục tiêu"),
    ("feat_ownership_pct_change", "mask_ownership_pct_change", "%", "Tỷ lệ sở hữu thay đổi"),
]


def _format_figure_fact(f_col, val, unit, label, art_dt_str):
    """Format figure fact with article date and label, strictly following fmt_* rules."""
    prefix = f"Tin ngày {art_dt_str}: {label}"
    if unit == "VND":
        phrase = f"{prefix} {fmt_ty(val)} đồng"
    elif unit == "%":
        signed = f_col in ("feat_yoy_growth_pct_adj", "feat_ownership_pct_change")
        phrase = f"{prefix} {fmt_pct(val, 1, signed=signed)}"
    elif unit == "shares":
        phrase = f"{prefix} {fmt_num(val, 0)} cổ phiếu"
    else:
        phrase = f"{prefix} {fmt_num(val, 1)} {unit}"
    return phrase


def compute(inputs: dict, sample_ids: list = None) -> pd.DataFrame:
    """Pure function computing news features and facts from inputs dict.

    Parameters
    ----------
    inputs : dict
        Contains 'skeleton', 'articles' (or 'news_articles_input'), 'media'
        (or 'news_media_attention'), 'context' (or 'news_context'), 'ohlcv'
        (or 'ohlcv_daily').
    sample_ids : list, optional
        If provided, only output rows for these sample_ids (useful for fast testing).

    Returns
    -------
    pd.DataFrame
        DataFrame with sample_id, f_news_* features, and facts_news JSON.
    """
    sk = inputs.get("skeleton") if "skeleton" in inputs else inputs.get("sk")
    if sk is None:
        sk = work("skeleton")

    articles = inputs.get("news_articles_input") if "news_articles_input" in inputs else inputs.get("articles")
    if articles is None:
        articles = snap("news_articles_input")

    media = inputs.get("news_media_attention") if "news_media_attention" in inputs else inputs.get("media")
    if media is None:
        media = snap("news_media_attention")

    context = inputs.get("news_context") if "news_context" in inputs else inputs.get("context")
    if context is None:
        context = snap("news_context")

    ohlcv = inputs.get("ohlcv_daily") if "ohlcv_daily" in inputs else inputs.get("ohlcv")
    if ohlcv is None:
        ohlcv = snap("ohlcv_daily")

    # Align dates
    sk_df = sk.copy()
    sk_df["date"] = pd.to_datetime(sk_df["date"]).astype("datetime64[ns]")

    if sample_ids is not None:
        target_set = set(sample_ids)
    else:
        target_set = None

    # Derive trading calendar strictly from available ohlcv or sk dates
    ohlcv_df = ohlcv.copy()
    ohlcv_df["date"] = pd.to_datetime(ohlcv_df["date"]).astype("datetime64[ns]")
    ohlcv_dates = ohlcv_df["date"].drop_duplicates().sort_values()
    cal = pd.DatetimeIndex(ohlcv_dates.values).astype("datetime64[ns]")
    cal_list = list(cal)
    cal_map = {d: i for i, d in enumerate(cal_list)}
    d_to_w5 = {d: cal_list[max(0, i - 4): i + 1] for i, d in enumerate(cal_list)}
    d_to_w3 = {d: cal_list[max(0, i - 2): i + 1] for i, d in enumerate(cal_list)}

    # 1. Price and Volatility from OHLCV
    ohlcv_w = ohlcv_df[["stock_id", "date", "adj_close_pit"]].copy()
    ohlcv_w = ohlcv_w.sort_values(["stock_id", "date"])
    ohlcv_w["ret"] = ohlcv_w.groupby("stock_id")["adj_close_pit"].pct_change(fill_method=None)
    ohlcv_w["vol20"] = (
        ohlcv_w.groupby("stock_id")["ret"].rolling(20, min_periods=20).std().reset_index(level=0, drop=True)
    )
    vol_map = ohlcv_w.set_index(["stock_id", "date"])["vol20"].to_dict()

    # 2. Media Attention (intraday_atc regime)
    m_atc = media[media["decision_regime"] == "intraday_atc"].copy()
    m_atc["date"] = pd.to_datetime(m_atc["trade_date"]).astype("datetime64[ns]")
    media_map = m_atc.set_index(["ticker", "date"]).to_dict("index")

    # 3. Context articles
    ctx = context.copy()
    ctx["eff_dt"] = pd.to_datetime(ctx["effective_trade_date"]).astype("datetime64[ns]")
    ctx_by_td = defaultdict(list)
    for r in ctx[["ticker", "eff_dt", "article_id", "catalyst_type_fixed"]].itertuples(index=False):
        ctx_by_td[(r.ticker, r.eff_dt)].append(r)

    # 4. Company news articles
    art = articles.copy()
    art["eff_dt"] = pd.to_datetime(art["effective_trade_date"]).astype("datetime64[ns]")
    fig_cols_needed = [col for col, _, _, _ in FIGURE_SPECS] + [m_col for _, m_col, _, _ in FIGURE_SPECS]
    art_cols = [
        "ticker",
        "eff_dt",
        "article_id",
        "catalyst_type_fixed",
        "growth_direction_fixed",
        "source",
        "cluster_id_causal",
        "cluster_size_causal",
        "is_cluster_head_causal",
    ] + [c for c in fig_cols_needed if c in art.columns]

    art_by_td = defaultdict(list)
    for r in art[art_cols].itertuples(index=False):
        art_by_td[(r.ticker, r.eff_dt)].append(r)

    # 5. Continuous Calendar Grid per ticker across all trading sessions
    grid = ohlcv_df[["stock_id", "date"]].drop_duplicates().rename(columns={"stock_id": "ticker"}).sort_values(["ticker", "date"]).copy()
    art_daily = art.groupby(["ticker", "eff_dt"]).size().rename("daily_cnt").reset_index().rename(columns={"eff_dt": "date"})
    grid = grid.merge(art_daily, on=["ticker", "date"], how="left")
    grid["daily_cnt"] = grid["daily_cnt"].fillna(0).astype(int)

    g_grp = grid.groupby("ticker")
    grid["cnt_5s"] = g_grp["daily_cnt"].rolling(5, min_periods=1).sum().reset_index(level=0, drop=True)
    grid["cnt_3s"] = g_grp["daily_cnt"].rolling(3, min_periods=1).sum().reset_index(level=0, drop=True)
    grid["z_5s"] = expanding_z(grid, "cnt_5s", by="ticker", min_periods=60)
    grid["mean_5s"] = g_grp["cnt_5s"].transform(lambda s: s.shift(1).expanding(60).mean())
    grid["burst_ratio_5s"] = grid["cnt_5s"] / grid["mean_5s"].where(grid["mean_5s"] > 0)

    # HISTORY 1: Media record via Monotonic Stack on 5-session news counts
    rec_since_list = []
    rec_gap_list = []
    for ticker, grp in grid.groupby("ticker", sort=False):
        vals = grp["cnt_5s"].values
        dts = grp["date"].values
        stack_val = []
        stack_idx = []
        for i in range(len(vals)):
            add_idx = i - 5
            if add_idx >= 0:
                nv = vals[add_idx]
                while stack_val and stack_val[-1] <= nv:
                    stack_val.pop()
                    stack_idx.pop()
                stack_val.append(nv)
                stack_idx.append(add_idx)
            v = vals[i]
            if v < 2 or not stack_val:
                if v >= 2 and i >= 60:
                    rec_since_list.append(pd.to_datetime(dts[0]).strftime("%m/%Y"))
                    rec_gap_list.append(float(i))
                else:
                    rec_since_list.append(None)
                    rec_gap_list.append(np.nan)
                continue
            found_j = -1
            for k in range(len(stack_val) - 1, -1, -1):
                if stack_val[k] >= v:
                    found_j = stack_idx[k]
                    break
            if found_j == -1:
                if i >= 60:
                    rec_since_list.append(pd.to_datetime(dts[0]).strftime("%m/%Y"))
                    rec_gap_list.append(float(i))
                else:
                    rec_since_list.append(None)
                    rec_gap_list.append(np.nan)
            else:
                gap = i - found_j
                if gap >= 60:
                    rec_since_list.append(pd.to_datetime(dts[found_j]).strftime("%m/%Y"))
                    rec_gap_list.append(float(gap))
                else:
                    rec_since_list.append(None)
                    rec_gap_list.append(np.nan)
    grid["hist_record_since"] = rec_since_list
    grid["hist_record_gap"] = rec_gap_list

    # HISTORY 2: Story persistence (same catalyst type in >= 3 different sessions in last 60 sessions)
    cat_sess = art[["ticker", "eff_dt", "catalyst_type_fixed"]].drop_duplicates()
    if len(cat_sess) > 0:
        cat_piv = cat_sess.assign(val=1).pivot_table(
            index=["ticker", "eff_dt"], columns="catalyst_type_fixed", values="val", fill_value=0
        ).reset_index()
        grid_m = grid[["ticker", "date"]].merge(
            cat_piv, left_on=["ticker", "date"], right_on=["ticker", "eff_dt"], how="left"
        )
        avail_cat_cols = [c for c in cat_piv.columns if c not in ("ticker", "eff_dt")]
        avail_cat_cols = sorted(avail_cat_cols, key=lambda c: CATALYST_PRIO.get(c, 99))
        grid_m[avail_cat_cols] = grid_m[avail_cat_cols].fillna(0).astype(int)
        g_piv = grid_m.groupby("ticker")[avail_cat_cols]
        rolled_cats = g_piv.rolling(60, min_periods=1).sum().reset_index(level=0, drop=True)
        max_pers = rolled_cats.max(axis=1).values
        top_cat_idx = rolled_cats.values.argmax(axis=1)
        top_cat_names = [avail_cat_cols[idx] for idx in top_cat_idx]
        grid["hist_story_pers_n"] = np.where(max_pers >= 3, max_pers, np.nan)
        grid["hist_story_top_cat"] = np.where(max_pers >= 3, top_cat_names, None)
    else:
        grid["hist_story_pers_n"] = np.nan
        grid["hist_story_top_cat"] = None

    # HISTORY 3: Tone trend (share of negative news over last 20 and 60 sessions vs expanding past)
    is_neg = (art["growth_direction_fixed"] == "negative") | (
        (art["catalyst_type_fixed"] == "legal_penalty") & (art["growth_direction_fixed"] == "not_applicable")
    )
    art_neg = art[is_neg]
    daily_neg = (
        art_neg.groupby(["ticker", "eff_dt"])
        .size()
        .rename("neg_cnt")
        .reset_index()
        .rename(columns={"eff_dt": "date"})
    )
    grid = grid.merge(daily_neg, on=["ticker", "date"], how="left")
    grid["neg_cnt"] = grid["neg_cnt"].fillna(0).astype(int)

    g_neg = grid.groupby("ticker")
    grid["tot_20s"] = g_neg["daily_cnt"].rolling(20, min_periods=1).sum().reset_index(level=0, drop=True)
    grid["neg_20s"] = g_neg["neg_cnt"].rolling(20, min_periods=1).sum().reset_index(level=0, drop=True)
    grid["share_20s"] = (grid["neg_20s"] / grid["tot_20s"].where(grid["tot_20s"] > 0)).fillna(0.0) * 100.0

    grid["tot_60s"] = g_neg["daily_cnt"].rolling(60, min_periods=1).sum().reset_index(level=0, drop=True)
    grid["neg_60s"] = g_neg["neg_cnt"].rolling(60, min_periods=1).sum().reset_index(level=0, drop=True)
    grid["share_60s"] = (grid["neg_60s"] / grid["tot_60s"].where(grid["tot_60s"] > 0)).fillna(0.0) * 100.0

    grid["z_20s"] = expanding_z(grid, "share_20s", by="ticker", min_periods=60)
    grid["z_60s"] = expanding_z(grid, "share_60s", by="ticker", min_periods=60)
    grid["mean_20s"] = g_neg["share_20s"].transform(lambda s: s.shift(1).expanding(60).mean())
    grid["mean_60s"] = g_neg["share_60s"].transform(lambda s: s.shift(1).expanding(60).mean())
    first_dates = g_neg["date"].transform("first")
    grid["ticker_start_mmyyyy"] = pd.to_datetime(first_dates).dt.strftime("%m/%Y")

    # HISTORY 4: Rare catalysts last time before current window
    grid["d_idx"] = grid["date"].map(cal_map)
    grid["asof_date"] = pd.to_datetime(grid["d_idx"].map(lambda idx: cal_list[idx - 5] if idx >= 5 else pd.NaT)).astype("datetime64[ns]")

    legal_art = art[art["catalyst_type_fixed"] == "legal_penalty"][["ticker", "eff_dt", "article_id"]].drop_duplicates().sort_values("eff_dt")
    mgmt_art = art[art["catalyst_type_fixed"] == "management_change"][["ticker", "eff_dt", "article_id"]].drop_duplicates().sort_values("eff_dt")
    debt_art = art[art["catalyst_type_fixed"].isin(["debt_issuance", "debt_redemption"])][["ticker", "eff_dt", "article_id"]].drop_duplicates().sort_values("eff_dt")

    def _merge_rare(grid_df, art_df, pfx):
        if len(art_df) == 0:
            grid_df[f"{pfx}_last_dt"] = pd.NaT
            grid_df[f"{pfx}_last_art_id"] = None
            grid_df[f"{pfx}_sessions_since"] = np.nan
            return grid_df
        valid = grid_df[grid_df["asof_date"].notna()].sort_values("asof_date").copy()
        valid["asof_date"] = pd.to_datetime(valid["asof_date"]).astype("datetime64[ns]")
        art_clean = art_df.copy()
        art_clean["eff_dt"] = pd.to_datetime(art_clean["eff_dt"]).astype("datetime64[ns]")
        m = pd.merge_asof(
            valid[["ticker", "date", "asof_date", "d_idx"]],
            art_clean[["ticker", "eff_dt", "article_id"]],
            left_on="asof_date",
            right_on="eff_dt",
            by="ticker",
            direction="backward",
        )
        m[f"{pfx}_sessions_since"] = (m["d_idx"] - m["eff_dt"].map(cal_map)).astype(float)
        m = m.rename(columns={"eff_dt": f"{pfx}_last_dt", "article_id": f"{pfx}_last_art_id"})
        grid_df = grid_df.merge(
            m[["ticker", "date", f"{pfx}_last_dt", f"{pfx}_last_art_id", f"{pfx}_sessions_since"]],
            on=["ticker", "date"],
            how="left",
        )
        return grid_df

    grid = _merge_rare(grid, legal_art, "legal")
    grid = _merge_rare(grid, mgmt_art, "mgmt")
    grid = _merge_rare(grid, debt_art, "debt")

    grid_map = grid.set_index(["ticker", "date"]).to_dict("index")

    # 6. Vectorized Precedent Table (Cumulative sums + merge_asof on known_from)
    # An event session e has its 5d excess return known at known_from = cal[e_idx + LABEL_KNOWN_AFTER]
    events = art[["ticker", "catalyst_type_fixed", "eff_dt"]].drop_duplicates().copy()
    events = events.rename(columns={"eff_dt": "event_date"})
    sk_lbls = sk_df[["ticker", "date", "excess_return_5d"]].dropna(subset=["excess_return_5d"])
    events = events.merge(sk_lbls, left_on=["ticker", "event_date"], right_on=["ticker", "date"], how="inner")
    events["e_idx"] = events["event_date"].map(cal_map)
    events = events[events["e_idx"].notna()].copy()
    events["e_idx"] = events["e_idx"].astype(int)
    events["known_from_idx"] = events["e_idx"] + LABEL_KNOWN_AFTER
    events = events[events["known_from_idx"] < len(cal_list)].copy()
    events["known_from"] = pd.to_datetime(events["known_from_idx"].map(lambda idx: cal_list[idx])).astype("datetime64[ns]")
    events = events.sort_values(["ticker", "catalyst_type_fixed", "known_from"])

    if len(events) > 0:
        grp_e = events.groupby(["ticker", "catalyst_type_fixed"])
        events["prec_n_events"] = grp_e.cumcount() + 1
        events["prec_beat_cnt"] = grp_e["excess_return_5d"].transform(lambda s: (s >= 1.0).cumsum())
        events["prec_drop_cnt"] = grp_e["excess_return_5d"].transform(lambda s: (s <= -1.0).cumsum())
        events["prec_median_excess"] = grp_e["excess_return_5d"].transform(lambda s: s.expanding().median())
        events["prec_last_date"] = events["event_date"]
        events["prec_last_excess"] = events["excess_return_5d"]
        events["prec_beat_share"] = events["prec_beat_cnt"] / events["prec_n_events"] * 100.0
        events["prec_drop_share"] = events["prec_drop_cnt"] / events["prec_n_events"] * 100.0
        events_stats = (
            events.drop_duplicates(subset=["ticker", "catalyst_type_fixed", "known_from"], keep="last")
            .sort_values("known_from")
        )
    else:
        events_stats = pd.DataFrame()

    # Pre-aggregate sample catalysts for vectorized precedent lookup
    sample_cats = []
    sample_meta = {}
    for r in sk_df[["sample_id", "ticker", "date"]].itertuples(index=False):
        if target_set is not None and r.sample_id not in target_set:
            continue
        w5 = d_to_w5.get(r.date, [])
        arts = []
        for wd in w5:
            arts.extend(art_by_td.get((r.ticker, wd), []))
        if arts:
            c_counts = Counter(a.catalyst_type_fixed for a in arts)
            sorted_cats = sorted(c_counts.keys(), key=lambda c: (-c_counts[c], CATALYST_PRIO.get(c, 99)))
            dom_cat = sorted_cats[0]
            sample_meta[r.sample_id] = (dom_cat, c_counts[dom_cat], arts)
            for cat in sorted_cats:
                sample_cats.append({
                    "sample_id": r.sample_id,
                    "ticker": r.ticker,
                    "date": r.date,
                    "catalyst_type_fixed": cat,
                })
        else:
            sample_meta[r.sample_id] = (None, 0, [])

    prec_lookup = defaultdict(dict)
    if len(sample_cats) > 0 and len(events_stats) > 0:
        df_cats = pd.DataFrame(sample_cats).sort_values("date")
        df_cats["date"] = pd.to_datetime(df_cats["date"]).astype("datetime64[ns]")
        events_stats["known_from"] = pd.to_datetime(events_stats["known_from"]).astype("datetime64[ns]")
        m_prec = pd.merge_asof(
            df_cats,
            events_stats,
            left_on="date",
            right_on="known_from",
            by=["ticker", "catalyst_type_fixed"],
            direction="backward",
            allow_exact_matches=True,
        )
        for row in m_prec.itertuples(index=False):
            if pd.notna(row.prec_n_events):
                prec_lookup[row.sample_id][row.catalyst_type_fixed] = row

    # 7. Generate features and facts for each sample
    results = []
    for r in sk_df.itertuples(index=False):
        sid = r.sample_id
        if target_set is not None and sid not in target_set:
            continue

        ticker = r.ticker
        d = r.date
        dom_cat, dom_count, arts = sample_meta.get(sid, (None, 0, []))
        n_articles_5s = float(len(arts))

        # Media stats & burst
        grid_row = grid_map.get((ticker, d), {})
        burst_z = grid_row.get("z_5s", np.nan)
        burst_ratio = grid_row.get("burst_ratio_5s", np.nan)
        cnt_3s = grid_row.get("cnt_3s", 0)

        media_row = media_map.get((ticker, d), {})
        if media_row:
            u_sources = float(media_row.get("unique_sources_count", 0))
            max_cluster = float(media_row.get("max_cluster_size_so_far", 0))
            vel_60m = float(media_row.get("news_velocity_60m_sum", 0))
        elif n_articles_5s > 0:
            u_sources = float(len(set(a.source for a in arts)))
            max_cluster = float(max((getattr(a, "cluster_size_causal", 1) for a in arts), default=1))
            vel_60m = 0.0
        else:
            u_sources = np.nan
            max_cluster = np.nan
            vel_60m = np.nan

        # Dominant catalyst & representative article
        dom_dir_num = np.nan
        has_key_fig = np.nan
        key_fig_val = np.nan
        rep_art = None
        key_fig_spec = None

        if n_articles_5s > 0 and dom_cat is not None:
            dom_arts = [a for a in arts if a.catalyst_type_fixed == dom_cat]
            # Order representative: prefer cluster head, then latest eff_dt, then article_id
            dom_arts.sort(
                key=lambda a: (
                    1 if getattr(a, "is_cluster_head_causal", False) else 0,
                    a.eff_dt.value,
                    a.article_id,
                ),
                reverse=True,
            )
            rep_art = dom_arts[0]
            g_dir = getattr(rep_art, "growth_direction_fixed", "neutral")
            dom_dir_num = 1.0 if g_dir == "positive" else (-1.0 if g_dir == "negative" else 0.0)

            # Check key figure from representative or dominant articles
            for f_col, m_col, unit, lbl in FIGURE_SPECS:
                for candidate in dom_arts:
                    if hasattr(candidate, m_col) and getattr(candidate, m_col) == 1:
                        f_val = getattr(candidate, f_col, None)
                        if f_val is not None and pd.notna(f_val):
                            has_key_fig = 1.0
                            key_fig_val = float(f_val)
                            key_fig_spec = (f_col, key_fig_val, unit, lbl, candidate.article_id, candidate.eff_dt)
                            break
                if key_fig_spec is not None:
                    break
            if key_fig_spec is None:
                has_key_fig = 0.0

        # Context news in 5 sessions
        w5 = d_to_w5.get(d, [])
        ctx_arts = []
        for wd in w5:
            ctx_arts.extend(ctx_by_td.get((ticker, wd), []))
        context_count_5s = float(len(ctx_arts))

        # Price session change and 20-session volatility
        raw_close = getattr(r, "raw_close", np.nan)
        raw_ref = getattr(r, "raw_ref_price", np.nan)
        if pd.notna(raw_close) and pd.notna(raw_ref) and raw_ref > 0:
            session_chg_dec = raw_close / raw_ref - 1.0
            session_chg_pct = session_chg_dec * 100.0
        else:
            session_chg_dec = np.nan
            session_chg_pct = np.nan

        vol20 = vol_map.get((ticker, d), np.nan)

        # Silent move condition:
        # |session change| >= 2x vol20 and 0 company news in last 3 sessions
        is_silent = False
        silent_ratio = np.nan
        if pd.notna(session_chg_dec) and pd.notna(vol20) and vol20 > 0:
            if abs(session_chg_dec) >= 2.0 * vol20 and cnt_3s == 0:
                is_silent = True
                silent_ratio = abs(session_chg_dec) / vol20
        silent_move_flag = 1.0 if is_silent else 0.0

        # Precedent stats for dominant catalyst
        prec_row = prec_lookup.get(sid, {}).get(dom_cat) if dom_cat else None
        if prec_row is not None and pd.notna(prec_row.prec_n_events):
            p_n_events = float(prec_row.prec_n_events)
            p_beat_share = float(prec_row.prec_beat_share)
            p_drop_share = float(prec_row.prec_drop_share)
            p_median_excess = float(prec_row.prec_median_excess)
            p_last_excess = float(prec_row.prec_last_excess)
            p_last_date = prec_row.prec_last_date
        else:
            p_n_events = np.nan
            p_beat_share = np.nan
            p_drop_share = np.nan
            p_median_excess = np.nan
            p_last_excess = np.nan
            p_last_date = None

        # Assemble candidate facts
        facts = []

        # Fact A: Media burst (elevated coverage or strong multi-source reporting)
        if n_articles_5s > 0:
            # Volume burst ratio vs normal
            if pd.notna(burst_ratio) and burst_ratio >= 1.5:
                val = round(burst_ratio, 1)
                sal = round(abs(burst_z), 3) if pd.notna(burst_z) else 1.5
                phrase_ratio = fmt_num(val, 0 if val == int(val) else 1)
                facts.append(
                    fact(
                        "news",
                        "news_volume_burst",
                        val,
                        "x",
                        "5s",
                        "news_articles_input",
                        f"Số tin doanh nghiệp 5 phiên gấp {phrase_ratio} lần mức bình thường",
                        sal,
                    )
                )

            # Unique sources
            if pd.notna(u_sources) and u_sources >= 2:
                facts.append(
                    fact(
                        "news",
                        "unique_sources_count",
                        u_sources,
                        "sources",
                        "5s",
                        "news_media_attention.unique_sources_count",
                        f"Sự kiện được {fmt_num(u_sources, 0)} nguồn đưa tin",
                        round(u_sources / 2.0, 3),
                    )
                )

            # Cluster size
            if pd.notna(max_cluster) and max_cluster >= 3:
                facts.append(
                    fact(
                        "news",
                        "max_cluster_size",
                        max_cluster,
                        "articles",
                        "5s",
                        "news_media_attention.max_cluster_size_so_far",
                        f"Cụm tin lớn nhất gồm {fmt_num(max_cluster, 0)} bài viết",
                        round(max_cluster / 3.0, 3),
                    )
                )

            # Velocity
            if pd.notna(vel_60m) and vel_60m >= 2:
                facts.append(
                    fact(
                        "news",
                        "news_velocity_60m",
                        vel_60m,
                        "articles/hour",
                        "60m",
                        "news_media_attention.news_velocity_60m_sum",
                        f"Tốc độ đưa tin đạt {fmt_num(vel_60m, 0)} tin trong 60 phút",
                        round(vel_60m / 2.0, 3),
                    )
                )

        # Fact B: Content (Dominant catalyst & key figure)
        if n_articles_5s > 0 and dom_cat is not None and rep_art is not None:
            g_dir = getattr(rep_art, "growth_direction_fixed", "neutral")
            dir_sign = "+" if g_dir == "positive" else ("-" if g_dir == "negative" else None)
            dir_vn = "tích cực" if dir_sign == "+" else ("tiêu cực" if dir_sign == "-" else "trung tính")
            cat_vn = CATALYST_VN.get(dom_cat, "Khác")
            facts.append(
                fact(
                    "news",
                    "dominant_catalyst",
                    float(dom_count),
                    "articles",
                    "5s",
                    f"news_articles_input:{rep_art.article_id}",
                    f"Xúc tác chủ đạo 5 phiên là {cat_vn} ({dir_vn}) với {fmt_num(dom_count, 0)} tin",
                    1.2 if dir_sign is not None else 0.8,
                    direction=dir_sign,
                )
            )

            # Key figure with article date and label
            if key_fig_spec is not None:
                f_col, f_val, f_unit, f_lbl, art_id, art_dt = key_fig_spec
                art_dt_str = art_dt.strftime("%d/%m/%Y")
                phrase_fig = _format_figure_fact(f_col, f_val, f_unit, f_lbl, art_dt_str)
                fig_dir = None
                if f_col in ("feat_net_profit_vnd_adj", "feat_revenue_vnd_adj", "feat_yoy_growth_pct_adj"):
                    fig_dir = "+" if f_val > 0 else "-"
                facts.append(
                    fact(
                        "news",
                        f_col.removeprefix("feat_"),
                        f_val,
                        f_unit,
                        None,
                        f"news_articles_input:{art_id}:{f_col}",
                        phrase_fig,
                        1.5,
                        direction=fig_dir,
                    )
                )

        # Fact C: Context news (counterparty / sector macro)
        if context_count_5s > 0:
            ctx_c = Counter(a.catalyst_type_fixed for a in ctx_arts)
            top_ctx_cat = ctx_c.most_common(1)[0][0]
            rep_ctx_id = ctx_arts[0].article_id
            facts.append(
                fact(
                    "news",
                    "context_news_count",
                    context_count_5s,
                    "articles",
                    "5s",
                    f"news_context:{rep_ctx_id}",
                    f"Có {fmt_num(context_count_5s, 0)} tin bối cảnh đối tác/ngành trong 5 phiên (nhóm: {CATALYST_VN.get(top_ctx_cat, 'Khác')})",
                    0.8,
                )
            )

        # Fact D: Silent move
        if is_silent:
            dir_sil = "+" if session_chg_dec > 0 else "-"
            facts.append(
                fact(
                    "news",
                    "silent_move",
                    round(silent_ratio, 2),
                    "x",
                    "1s",
                    "ohlcv_daily",
                    "Biến động mạnh nhưng không có tin doanh nghiệp",
                    round(silent_ratio, 3),
                    direction=dir_sil,
                )
            )

        # Fact E: Precedents (dominant catalyst and other catalysts present in 5s)
        sample_prec_dict = prec_lookup.get(sid, {})
        for cat_name, p_row in sample_prec_dict.items():
            if pd.notna(p_row.prec_n_events) and p_row.prec_n_events > 0:
                cat_vn = CATALYST_VN.get(cat_name, "Khác")
                n_ev = float(p_row.prec_n_events)
                b_share = round(float(p_row.prec_beat_share), 1)
                med_ex = round(float(p_row.prec_median_excess), 2)
                l_ex = round(float(p_row.prec_last_excess), 2)
                l_dt_str = p_row.prec_last_date.strftime("%d/%m/%Y")

                # Precedent counts phrase: "11/27 lần trước có tin Kết quả kinh doanh, cổ phiếu vượt thị trường trong 5 phiên sau (gần nhất 31/10/2024: +0,6 điểm %)"
                beat_str = fmt_num(p_row.prec_beat_cnt, 0)
                tot_str = fmt_num(p_row.prec_n_events, 0)
                l_ex_str = ("+" if l_ex > 0 else "") + fmt_num(l_ex, 1)
                phrase_prec = (
                    f"{beat_str}/{tot_str} lần trước có tin {cat_vn}, "
                    f"cổ phiếu vượt thị trường trong 5 phiên sau (gần nhất {l_dt_str}: {l_ex_str} điểm %)"
                )
                b_dir = "+" if b_share >= 50.0 else "-"
                b_sal = round(abs(b_share - 50.0) / 25.0 + min(1.0, n_ev / 10.0), 3)
                facts.append(
                    fact(
                        "news",
                        "precedent_beat_share",
                        b_share,
                        "%",
                        "past",
                        f"skeleton.excess_return_5d:{cat_name}:{l_dt_str}",
                        phrase_prec,
                        b_sal,
                        direction=b_dir,
                    )
                )

                # Median excess in điểm % (if material)
                if abs(med_ex) >= 0.5:
                    m_dir = "+" if med_ex > 0 else "-"
                    m_sal = round(abs(med_ex) / 2.0, 3)
                    med_ex_str = ("+" if med_ex > 0 else "") + fmt_num(med_ex, 1)
                    facts.append(
                        fact(
                            "news",
                            "precedent_median_excess",
                            med_ex,
                            "điểm %",
                            "past",
                            f"skeleton.excess_return_5d:{cat_name}",
                            f"Trung vị lợi suất vượt trội 5 phiên sau xúc tác {cat_vn} đạt {med_ex_str} điểm %",
                            m_sal,
                            direction=m_dir,
                        )
                    )

        # HISTORY FACT 1: Media record (monotonic stack)
        rec_gap = grid_row.get("hist_record_gap", np.nan)
        rec_since = grid_row.get("hist_record_since")
        if pd.notna(rec_gap) and rec_gap >= 60 and rec_since:
            sal_rec = min(3.0, round(1.0 + float(rec_gap) / 250.0, 3))
            rec_dir = None if pd.isna(dom_dir_num) else ("+" if dom_dir_num > 0 else ("-" if dom_dir_num < 0 else None))
            facts.append(
                fact(
                    "news",
                    "hist_media_record",
                    float(n_articles_5s),
                    "articles",
                    "5s",
                    "news_articles_input",
                    f"Số tin trong 5 phiên cao nhất kể từ {rec_since}",
                    sal_rec,
                    direction=rec_dir,
                )
            )

        # HISTORY FACT 2: Story persistence
        story_n = grid_row.get("hist_story_pers_n", np.nan)
        story_cat = grid_row.get("hist_story_top_cat")
        if pd.notna(story_n) and story_n >= 3 and story_cat:
            sal_pers = round(min(3.0, 0.5 + float(story_n) * 0.15), 3)
            cat_vn = CATALYST_VN.get(story_cat, "Khác")
            cat_vn_lower = cat_vn if story_cat in ("m_and_a",) else cat_vn.lower()
            facts.append(
                fact(
                    "news",
                    "hist_story_persistence",
                    float(story_n),
                    "sessions",
                    "60s",
                    f"news_articles_input:{story_cat}",
                    f"Chủ đề {cat_vn_lower} xuất hiện ở {fmt_num(story_n, 0)} phiên trong 3 tháng",
                    sal_pers,
                )
            )

        # HISTORY FACT 3: Tone trend
        z_20 = grid_row.get("z_20s", np.nan)
        z_60 = grid_row.get("z_60s", np.nan)
        tot_20 = grid_row.get("tot_20s", 0)
        tot_60 = grid_row.get("tot_60s", 0)
        share_20 = grid_row.get("share_20s", 0.0)
        share_60 = grid_row.get("share_60s", 0.0)
        mean_20 = grid_row.get("mean_20s", np.nan)
        mean_60 = grid_row.get("mean_60s", np.nan)
        t_start_mmyyyy = grid_row.get("ticker_start_mmyyyy", "")

        chosen_w = None
        if tot_20 > 0 and pd.notna(z_20) and abs(z_20) >= 1.5 and (tot_60 == 0 or pd.isna(z_60) or abs(z_20) >= abs(z_60)):
            chosen_w, chosen_z, chosen_share, chosen_mean = 20, z_20, share_20, mean_20
        elif tot_60 > 0 and pd.notna(z_60) and abs(z_60) >= 1.5:
            chosen_w, chosen_z, chosen_share, chosen_mean = 60, z_60, share_60, mean_60

        if chosen_w is not None:
            diff_pp = round(chosen_share - chosen_mean, 1) if pd.notna(chosen_mean) else 0.0
            neg_share_val = round(float(chosen_share), 1)
            if diff_pp >= 0:
                phrase_tone = (
                    f"Tỷ lệ tin tiêu cực trong {chosen_w} phiên đạt {fmt_pct(neg_share_val, 1, signed=False)}, "
                    f"tăng {fmt_num(diff_pp, 1)} điểm % so với trung bình từ {t_start_mmyyyy}"
                )
                dir_tone = "-"
            else:
                phrase_tone = (
                    f"Tỷ lệ tin tiêu cực trong {chosen_w} phiên đạt {fmt_pct(neg_share_val, 1, signed=False)}, "
                    f"giảm {fmt_num(abs(diff_pp), 1)} điểm % so với trung bình từ {t_start_mmyyyy}"
                )
                dir_tone = "+"
            sal_tone = round(abs(chosen_z), 3)
            facts.append(
                fact(
                    "news",
                    "hist_tone_trend",
                    neg_share_val,
                    "%",
                    f"{chosen_w}s",
                    "news_articles_input",
                    phrase_tone,
                    sal_tone,
                    direction=dir_tone,
                )
            )

        # HISTORY FACT 4: Rare catalysts last time before current window
        rare_specs = [
            ("legal", "hist_last_legal_penalty", "tin pháp lý", "-", ["legal_penalty"]),
            ("mgmt", "hist_last_management_change", "tin nhân sự", None, ["management_change"]),
            ("debt", "hist_last_debt", "tin nợ/trái phiếu", None, ["debt_issuance", "debt_redemption"]),
        ]
        for pfx, metric, lbl, dir_rare, cat_list in rare_specs:
            in_w5 = any(getattr(a, "catalyst_type_fixed", None) in cat_list for a in arts)
            sess_since = grid_row.get(f"{pfx}_sessions_since", np.nan)
            l_dt = grid_row.get(f"{pfx}_last_dt")
            l_art_id = grid_row.get(f"{pfx}_last_art_id")
            if pd.notna(sess_since) and pd.notna(l_dt):
                dt_mmyyyy = pd.to_datetime(l_dt).strftime("%m/%Y")
                l_art_id_str = str(int(l_art_id)) if pd.notna(l_art_id) else "unknown"
                if in_w5:
                    sal_last = 1.8
                    facts.append(
                        fact(
                            "news",
                            metric,
                            float(sess_since),
                            "sessions",
                            "past",
                            f"news_articles_input:{l_art_id_str}",
                            f"Lần gần nhất có {lbl}: {dt_mmyyyy}",
                            sal_last,
                            direction=dir_rare,
                        )
                    )
                elif sess_since <= 60:
                    sal_last = round(max(0.6, 1.3 - float(sess_since) / 60.0), 3)
                    facts.append(
                        fact(
                            "news",
                            metric,
                            float(sess_since),
                            "sessions",
                            "past",
                            f"news_articles_input:{l_art_id_str}",
                            f"Lần gần nhất có {lbl}: {dt_mmyyyy}",
                            sal_last,
                            direction=dir_rare,
                        )
                    )

        # Cap facts at 8, sorted by salience descending
        facts.sort(key=lambda f: (f["salience"] if f["salience"] is not None else 0.0), reverse=True)
        facts = facts[:8]

        results.append({
            "sample_id": sid,
            "f_news_n_articles_5s": n_articles_5s,
            "f_news_burst_z": float(burst_z) if pd.notna(burst_z) else np.nan,
            "f_news_burst_ratio_5s": float(burst_ratio) if pd.notna(burst_ratio) else np.nan,
            "f_news_unique_sources": u_sources,
            "f_news_max_cluster_size": max_cluster,
            "f_news_velocity_60m": vel_60m,
            "f_news_dominant_direction": dom_dir_num,
            "f_news_has_key_figure": has_key_fig,
            "f_news_key_figure_val": key_fig_val,
            "f_news_context_count_5s": context_count_5s,
            "f_news_session_change_pct": session_chg_pct,
            "f_news_daily_vol20": vol20,
            "f_news_silent_move": silent_move_flag,
            "f_news_prec_n_events": p_n_events,
            "f_news_prec_beat_share": p_beat_share,
            "f_news_prec_drop_share": p_drop_share,
            "f_news_prec_median_excess": p_median_excess,
            "f_news_prec_last_excess": p_last_excess,
            "f_news_hist_media_record_sessions": float(grid_row.get("hist_record_gap", np.nan)),
            "f_news_hist_story_persistence_sessions": float(grid_row.get("hist_story_pers_n", np.nan)),
            "f_news_hist_neg_share_20s": float(grid_row.get("share_20s", np.nan)),
            "f_news_hist_neg_share_60s": float(grid_row.get("share_60s", np.nan)),
            "f_news_hist_neg_z_20s": float(grid_row.get("z_20s", np.nan)),
            "f_news_hist_neg_z_60s": float(grid_row.get("z_60s", np.nan)),
            "f_news_hist_sessions_since_legal": float(grid_row.get("legal_sessions_since", np.nan)),
            "f_news_hist_sessions_since_mgmt": float(grid_row.get("mgmt_sessions_since", np.nan)),
            "f_news_hist_sessions_since_debt": float(grid_row.get("debt_sessions_since", np.nan)),
            "facts_news": to_json(facts),
        })

    out_df = pd.DataFrame(results)
    return out_df


def main():
    t_start = time.time()
    print("Loading inputs for module news...")
    inputs = {
        "skeleton": work("skeleton"),
        "articles": snap("news_articles_input"),
        "media": snap("news_media_attention"),
        "context": snap("news_context"),
        "ohlcv": snap("ohlcv_daily"),
    }
    print(f"Inputs loaded in {time.time() - t_start:.2f}s. Computing features and facts...")
    # h2_facts: old samples and live samples in two passes. Precedent ties between catalysts are broken by the row order
    # of an unstable sort over all samples' catalysts; computing the old samples alone keeps their historical order
    # (fact sheets identical to the training table), live samples get the same rule among themselves.
    live = (inputs["skeleton"]["split"] == "live").to_numpy()
    parts = [compute(inputs, inputs["skeleton"]["sample_id"][m].tolist()) for m in (~live, live) if m.any()]
    df_feat = pd.concat(parts).set_index("sample_id").loc[inputs["skeleton"]["sample_id"]].reset_index()

    assert len(df_feat) == len(inputs["skeleton"]), f"Count mismatch: {len(df_feat)} vs {len(inputs['skeleton'])}"
    assert df_feat["sample_id"].is_unique, "sample_id is not unique"
    assert (df_feat["sample_id"] == inputs["skeleton"]["sample_id"]).all(), "sample_id alignment mismatch"

    os.makedirs(WORK, exist_ok=True)
    out_path = os.path.join(WORK, "feat_news.parquet")
    print(f"Writing to {out_path}...")
    df_feat.to_parquet(out_path, index=False)
    elapsed = time.time() - t_start
    print(f"Done in {elapsed:.2f}s. Saved {len(df_feat):,} rows with {len(df_feat.columns)} columns.")
    return df_feat


if __name__ == "__main__":
    main()
