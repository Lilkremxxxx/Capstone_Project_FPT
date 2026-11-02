"""Sector and market breadth feature & explanation pipeline module (v7).

Computes sector momentum and rotation, stock position in sector, market breadth,
sector-wide news, and sector drawdown memory for 79,676 samples.
"""
import os
import sys
import time
import numpy as np
import pandas as pd

# Support running directly or as module
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

from common import WORK, expanding_z, fact, fmt_num, fmt_pct, snap, to_json, work

SECTOR_NAME_VI = {
    "banking": "ngân hàng",
    "real_estate": "bất động sản",
    "consumer_goods": "hàng tiêu dùng",
    "energy_oil_gas": "dầu khí",
    "technology_retail": "công nghệ - bán lẻ",
    "financials": "tài chính",
    "non_financials": "phi tài chính",
}

MAX_GAP_DRAWDOWN = 5


def load_inputs() -> dict:
    """Load default inputs required by the sector pipeline module."""
    return {
        "skeleton": work("skeleton"),
        "ohlcv_daily": snap("ohlcv_daily", ["stock_id", "date", "adj_close_pit", "close", "volume", "matched_value"]),
        "features_daily": snap("features_daily", ["stock_id", "date", "ma20gap", "ma20_50"]),
        "esg_canonical_raw_v32": snap("esg_canonical_raw_v32", ["stock_id", "sector", "sector_group"]).drop_duplicates("stock_id"),
        "news_articles_input": snap("news_articles_input"),
        "bctc_filings_v7": work("bctc_filings_v7"),
    }


def _detect_episodes(series: pd.Series, max_gap: int = MAX_GAP_DRAWDOWN, min_len: int = 1):
    """Detect contiguous or near-contiguous episodes in a boolean series."""
    idx = series[series].index
    if len(idx) == 0:
        return []
    eps = []
    start = idx[0]
    prev = idx[0]
    for i in idx[1:]:
        if i - prev <= max_gap + 1:
            prev = i
        else:
            if prev - start + 1 >= min_len:
                eps.append((start, prev))
            start = i
            prev = i
    if prev - start + 1 >= min_len:
        eps.append((start, prev))
    return eps


def compute(inputs: dict) -> pd.DataFrame:
    """Pure transformation from inputs dictionary to sector features DataFrame.

    Reads ONLY from inputs to guarantee leak-free truncation testing.
    """
    sk_in = inputs.get("skeleton") if "skeleton" in inputs else inputs["sk"]
    od_in = inputs.get("ohlcv_daily") if "ohlcv_daily" in inputs else inputs["od"]
    fd_in = inputs.get("features_daily") if "features_daily" in inputs else inputs["fd"]
    esg_in = inputs.get("esg_canonical_raw_v32") if "esg_canonical_raw_v32" in inputs else inputs.get("esg")
    news_in = inputs.get("news_articles_input") if "news_articles_input" in inputs else inputs.get("news", inputs.get("articles"))
    bctc_in = inputs.get("bctc_filings_v7") if "bctc_filings_v7" in inputs else inputs.get("bctc")

    sk_in = sk_in.copy()
    od_in = od_in.copy()
    fd_in = fd_in.copy()
    esg_in = esg_in.copy()
    news_in = news_in.copy()
    bctc_in = bctc_in.copy()

    # Standardize dates
    sk_in["date"] = pd.to_datetime(sk_in["date"])
    od_in["date"] = pd.to_datetime(od_in["date"])
    fd_in["date"] = pd.to_datetime(fd_in["date"])

    # 1. Sector mapping:
    # IMPORTANT: Keep ONE row per stock_id from esg_canonical_raw_v32.
    # Effective sector = sector if that sector has >= 4 tickers, else sector_group. Count tickers, not rows.
    esg_dedup = esg_in[["stock_id", "sector", "sector_group"]].drop_duplicates("stock_id").copy()
    assert len(esg_dedup) == 48, f"Expected 48 tickers in ESG table, got {len(esg_dedup)}"
    sec_counts = esg_dedup["sector"].value_counts()
    esg_dedup["effective_sector"] = esg_dedup.apply(
        lambda r: r["sector"] if sec_counts.get(r["sector"], 0) >= 4 else r["sector_group"],
        axis=1
    )
    sec_ticker_counts = esg_dedup.groupby("effective_sector")["stock_id"].count().to_dict()
    sec_stock_list = esg_dedup.groupby("effective_sector")["stock_id"].apply(list).to_dict()
    all_tickers = sorted(esg_dedup["stock_id"].unique())

    # 2. Daily OHLCV processing:
    od_work = od_in.sort_values(["stock_id", "date"]).copy()
    od_work["stock_ret20"] = od_work.groupby("stock_id")["adj_close_pit"].pct_change(20, fill_method=None)

    n_rows = len(od_work)
    od_work = od_work.merge(esg_dedup[["stock_id", "effective_sector"]], on="stock_id", how="left")
    assert len(od_work) == n_rows, "sector merge must not duplicate daily rows"

    cal_dates = pd.DatetimeIndex(od_work["date"].drop_duplicates().sort_values().values)
    px_table = od_work.pivot(index="date", columns="stock_id", values="adj_close_pit").sort_index()

    # 3. Sector momentum & rotation:
    # VN-Index proxy (median of all 48 tickers on date t)
    mkt_ret20 = od_work.groupby("date")["stock_ret20"].median()

    # Equal-weight median 20-session return per sector
    sec_daily = od_work.groupby(["effective_sector", "date"])["stock_ret20"].median().reset_index()
    sec_daily = sec_daily.rename(columns={"stock_ret20": "sec_ret20"})
    sec_daily = sec_daily.merge(mkt_ret20.rename("mkt_ret20"), on="date", how="left")
    sec_daily["sec_excess20"] = sec_daily["sec_ret20"] - sec_daily["mkt_ret20"]

    # Rank among sectors on date t (1 = strongest, 7 = weakest)
    sec_daily["sec_rank_ret20"] = sec_daily.groupby("date")["sec_ret20"].rank(ascending=False, method="min")

    # Expanding z on sector series
    sec_daily = sec_daily.sort_values(["effective_sector", "date"]).reset_index(drop=True)
    sec_daily["z_sec_ret20"] = expanding_z(sec_daily, "sec_ret20", by="effective_sector", min_periods=60)
    sec_daily["z_sec_excess20"] = expanding_z(sec_daily, "sec_excess20", by="effective_sector", min_periods=60)

    # 4. Stock position in sector:
    od_work = od_work.merge(
        sec_daily[["effective_sector", "date", "sec_ret20", "sec_excess20", "sec_rank_ret20", "z_sec_ret20", "z_sec_excess20"]],
        on=["effective_sector", "date"],
        how="left"
    )
    od_work["stock_sec_excess20"] = od_work["stock_ret20"] - od_work["sec_ret20"]
    od_work["stock_sec_ret20_rank"] = od_work.groupby(["effective_sector", "date"])["stock_ret20"].rank(ascending=False, method="min")
    od_work["stock_sec_ret20_peers"] = od_work["effective_sector"].map(sec_ticker_counts).astype(float)

    od_work = od_work.sort_values(["stock_id", "date"]).reset_index(drop=True)
    od_work["z_stock_sec_excess20"] = expanding_z(od_work, "stock_sec_excess20", by="stock_id", min_periods=60)

    # 5. Market Breadth (same across all tickers on each date):
    # Share of 48 tickers above MA20 (from features_daily ma20gap)
    # Share of 48 tickers with positive 20-session return
    fd_clean = fd_in.dropna(subset=["date"]).copy()
    fd_clean["date"] = pd.to_datetime(fd_clean["date"])
    fd_piv = fd_clean.pivot(index="date", columns="stock_id", values="ma20gap").reindex(index=cal_dates).fillna(np.nan)
    ma20_pos_count = (fd_piv > 0).sum(axis=1)

    od_piv = od_work.pivot(index="date", columns="stock_id", values="stock_ret20").reindex(index=cal_dates).fillna(np.nan)
    ret20_pos_count = (od_piv > 0).sum(axis=1)

    breadth_df = pd.DataFrame({
        "date": cal_dates,
        "breadth_ma20_count": ma20_pos_count.values.astype(float),
        "breadth_ret20_count": ret20_pos_count.values.astype(float),
    })
    breadth_df["breadth_ma20_share"] = breadth_df["breadth_ma20_count"] / 48.0
    breadth_df["breadth_ret20_share"] = breadth_df["breadth_ret20_count"] / 48.0
    breadth_df["mkt"] = "MKT"
    breadth_df["breadth_ma20_z"] = expanding_z(breadth_df, "breadth_ma20_share", by="mkt", min_periods=60)
    breadth_df["breadth_ret20_z"] = expanding_z(breadth_df, "breadth_ret20_share", by="mkt", min_periods=60)

    # Precompute breadth facts per date
    breadth_facts_map = {}
    for r in breadth_df.itertuples():
        b_facts = []
        # MA20 breadth fact
        if pd.notna(r.breadth_ma20_z) and (r.breadth_ma20_z <= -1.2 or r.breadth_ma20_count <= 14):
            val = float(r.breadth_ma20_count)
            sal = round(max(1.2, abs(r.breadth_ma20_z)), 3)
            p_str = f"Chỉ {int(val)}/48 mã nằm trên MA20, thị trường suy yếu trên diện rộng"
            b_facts.append(fact("sector", "breadth_above_ma20", val, "mã", "phiên t", "features_daily.ma20gap", p_str, sal, "-"))
        elif pd.notna(r.breadth_ma20_z) and (r.breadth_ma20_z >= 1.2 or r.breadth_ma20_count >= 36):
            val = float(r.breadth_ma20_count)
            sal = round(max(1.2, abs(r.breadth_ma20_z)), 3)
            p_str = f"Có {int(val)}/48 mã nằm trên MA20, thị trường tăng điểm trên diện rộng"
            b_facts.append(fact("sector", "breadth_above_ma20", val, "mã", "phiên t", "features_daily.ma20gap", p_str, sal, "+"))

        # Positive ret20 breadth fact
        if pd.notna(r.breadth_ret20_z) and (r.breadth_ret20_z <= -1.2 or r.breadth_ret20_count <= 12):
            val = float(r.breadth_ret20_count)
            sal = round(max(1.2, abs(r.breadth_ret20_z)), 3)
            p_str = f"Chỉ {int(val)}/48 mã có lợi suất 20 phiên dương, áp lực điều chỉnh diện rộng"
            b_facts.append(fact("sector", "breadth_pos_ret20", val, "mã", "20 phiên", "ohlcv_daily.adj_close_pit", p_str, sal, "-"))
        elif pd.notna(r.breadth_ret20_z) and (r.breadth_ret20_z >= 1.2 or r.breadth_ret20_count >= 36):
            val = float(r.breadth_ret20_count)
            sal = round(max(1.2, abs(r.breadth_ret20_z)), 3)
            p_str = f"Có {int(val)}/48 mã có lợi suất 20 phiên dương, sắc xanh lan tỏa toàn thị trường"
            b_facts.append(fact("sector", "breadth_pos_ret20", val, "mã", "20 phiên", "ohlcv_daily.adj_close_pit", p_str, sal, "+"))

        breadth_facts_map[r.date] = b_facts

    # 6. BCTC Filings: latest NPAT YoY rank among sector peers available at prediction time (14:45 local on t)
    bctc_clean = bctc_in[(bctc_in["name"] == "LNST công ty mẹ") & (bctc_in["yoy"].notna())].copy()
    bctc_clean = bctc_clean.sort_values("available_at")
    dates_utc = pd.to_datetime(cal_dates).tz_localize("Asia/Ho_Chi_Minh").tz_convert("UTC") + pd.Timedelta(hours=14, minutes=45)

    npat_dfs = []
    for t in all_tickers:
        grp = bctc_clean[bctc_clean["ticker"] == t]
        df_t = pd.DataFrame({"date": cal_dates, "date_utc": dates_utc})
        if len(grp) > 0:
            merged = pd.merge_asof(
                df_t,
                grp[["available_at", "yoy", "filing_id"]],
                left_on="date_utc",
                right_on="available_at",
                direction="backward"
            )
        else:
            merged = df_t.copy()
            merged["available_at"] = pd.NaT
            merged["yoy"] = np.nan
            merged["filing_id"] = np.nan
        merged["stock_id"] = t
        npat_dfs.append(merged[["stock_id", "date", "available_at", "yoy", "filing_id"]])

    all_npat_daily = pd.concat(npat_dfs, ignore_index=True)
    all_npat_daily = all_npat_daily.merge(esg_dedup[["stock_id", "effective_sector"]], on="stock_id", how="left")
    all_npat_daily["npat_peers"] = all_npat_daily.groupby(["effective_sector", "date"])["yoy"].transform("count")
    all_npat_daily["npat_rank"] = all_npat_daily.groupby(["effective_sector", "date"])["yoy"].rank(ascending=False, method="min")

    # 7. News Articles (Sector-wide news in last 5 sessions):
    news_clean = news_in.dropna(subset=["effective_trade_date", "ticker"]).copy()
    news_clean["etd"] = pd.to_datetime(news_clean["effective_trade_date"])
    news_clean["is_legal"] = (news_clean["catalyst_type_fixed"] == "legal_penalty")
    news_clean["is_negative"] = (news_clean["growth_direction_fixed"] == "negative") | (
        news_clean["is_legal"] & (news_clean["growth_direction_fixed"] == "not_applicable")
    )
    news_clean = news_clean[news_clean["ticker"].isin(all_tickers)]

    # Aggregate by (etd, ticker)
    news_agg = news_clean.groupby(["etd", "ticker"]).agg(
        has_news=("article_id", "count"),
        has_neg=("is_negative", "max"),
        has_legal=("is_legal", "max"),
        first_art=("article_id", "first")
    ).reset_index()

    piv_news = news_agg.pivot(index="etd", columns="ticker", values="has_news").reindex(index=cal_dates, columns=all_tickers).fillna(0) > 0
    piv_neg = news_agg.pivot(index="etd", columns="ticker", values="has_neg").reindex(index=cal_dates, columns=all_tickers).infer_objects(copy=False).fillna(False)
    piv_legal = news_agg.pivot(index="etd", columns="ticker", values="has_legal").reindex(index=cal_dates, columns=all_tickers).infer_objects(copy=False).fillna(False)

    roll_news = (piv_news.rolling(5, min_periods=1).sum() > 0).astype(int)
    roll_neg = (piv_neg.rolling(5, min_periods=1).sum() > 0).astype(int)
    roll_legal = (piv_legal.rolling(5, min_periods=1).sum() > 0).astype(int)

    # Precompute sector totals for O(1) peer news calculation
    roll_news_sec = {sec: roll_news[sec_stocks].sum(axis=1).to_dict() for sec, sec_stocks in sec_stock_list.items()}
    roll_neg_sec = {sec: roll_neg[sec_stocks].sum(axis=1).to_dict() for sec, sec_stocks in sec_stock_list.items()}
    roll_legal_sec = {sec: roll_legal[sec_stocks].sum(axis=1).to_dict() for sec, sec_stocks in sec_stock_list.items()}

    # 8. Sector Memory: Past sector drawdowns (sector median ret20 <= -15%)
    sec_episodes = {}
    sec_past_episodes_lookup = {}
    for sec, df_sec in sec_daily.groupby("effective_sector"):
        df_sec = df_sec.sort_values("date").reset_index(drop=True)
        cond = df_sec["sec_ret20"] <= -0.15
        eps_idx = _detect_episodes(cond, max_gap=MAX_GAP_DRAWDOWN, min_len=1)
        ep_list = []
        sec_stocks = sec_stock_list[sec]
        for s_idx, e_idx in eps_idx:
            s_d = df_sec.loc[s_idx, "date"]
            e_d = df_sec.loc[e_idx, "date"]
            trough_sub = df_sec.loc[s_idx:e_idx]
            trough_d = trough_sub.loc[trough_sub["sec_ret20"].idxmin(), "date"]
            mm_yyyy = trough_d.strftime("%m/%Y")

            # Measure the fall itself: from the base of the 20-session window that first crossed -15% to the
            # trough. (Measuring from the crossing day to the episode end only captured the rebound: PNJ fell
            # ~48% in 07/2026 vs a ~13% sector median but was reported as "giảm ít hơn trung vị ngành".)
            s_loc = px_table.index.get_indexer([s_d], method="pad")[0]
            prev_d = px_table.index[max(0, s_loc - 20)]
            t_loc = px_table.index.get_indexer([trough_d], method="pad")[0]

            p_prev = px_table.loc[prev_d, sec_stocks]
            p_end = px_table.loc[px_table.index[t_loc], sec_stocks]
            ret = p_end / p_prev - 1.0
            med_ret = ret.median()
            diff = (ret - med_ret) * 100.0

            ep_list.append({
                "start_date": s_d,
                "end_date": e_d,
                "end_idx": e_idx,
                "trough_date": trough_d,
                "mm_yyyy": mm_yyyy,
                "sec_med_ret": med_ret,
                "stock_rets": ret.to_dict(),
                "diffs": diff.to_dict(),
            })
        sec_episodes[sec] = (df_sec, ep_list)

        # Precompute O(1) date lookup map for past drawdowns
        date_map = {}
        for row in df_sec.itertuples():
            d_idx = row.Index
            past_eps = [ep for ep in ep_list if ep["end_idx"] + MAX_GAP_DRAWDOWN < d_idx]
            if past_eps:
                date_map[row.date] = (float(len(past_eps)), past_eps[-1])
            else:
                date_map[row.date] = (np.nan, None)
        sec_past_episodes_lookup[sec] = date_map

    # 9. Merge all tables onto skeleton samples preserving exact row order
    sk_merged = sk_in[["sample_id", "ticker", "date"]].merge(
        od_work,
        left_on=["ticker", "date"],
        right_on=["stock_id", "date"],
        how="left"
    )
    sk_merged = sk_merged.merge(
        all_npat_daily[["stock_id", "date", "yoy", "npat_rank", "npat_peers", "filing_id"]],
        on=["stock_id", "date"],
        how="left"
    )
    sk_merged = sk_merged.merge(
        breadth_df[["date", "breadth_ma20_count", "breadth_ma20_share", "breadth_ma20_z",
                    "breadth_ret20_count", "breadth_ret20_share", "breadth_ret20_z"]],
        on="date",
        how="left"
    )

    # Pre-index rolling news matrices for fast row iteration
    roll_news_dict = {t: roll_news[t].to_dict() for t in all_tickers}
    roll_neg_dict = {t: roll_neg[t].to_dict() for t in all_tickers}
    roll_legal_dict = {t: roll_legal[t].to_dict() for t in all_tickers}

    # Lists for numeric features and facts
    f_peer_news_cnt_list = []
    f_neg_peer_cnt_list = []
    f_has_negative_list = []
    f_has_legal_list = []

    f_past_dd_cnt_list = []
    f_last_dd_excess_list = []
    f_last_dd_stock_ret_list = []
    f_last_dd_sec_ret_list = []

    facts_col = []

    for r in sk_merged.itertuples():
        d = r.date
        ticker = r.ticker
        sec = r.effective_sector
        sec_vi = SECTOR_NAME_VI.get(sec, sec)
        sec_n = sec_ticker_counts.get(sec, 0)
        sec_peers = [p for p in sec_stock_list.get(sec, []) if p != ticker]

        sample_facts = []

        # 1. Market Breadth facts (identical across all tickers on date d)
        d_breadth = breadth_facts_map.get(d, [])
        for bf in d_breadth:
            sample_facts.append(dict(bf))

        # 2. Sector momentum and rotation facts
        if pd.notna(r.sec_rank_ret20):
            val_sec_ret = round(float(r.sec_ret20) * 100.0, 1)
            verb = "tăng" if val_sec_ret >= 0 else "giảm"
            ret_str = fmt_pct(abs(val_sec_ret), 1, signed=False)
            if r.sec_rank_ret20 == 1.0:
                p_str = f"Nhóm {sec_vi} {verb} {ret_str} trong 20 phiên, mạnh nhất trong 7 nhóm ngành"
                sal = round(max(1.5, abs(r.z_sec_ret20)), 3) if pd.notna(r.z_sec_ret20) else 1.5
                sample_facts.append(fact(
                    "sector", "sec_momentum_rank", val_sec_ret, "%", "20 phiên",
                    "ohlcv_daily.adj_close_pit", p_str, sal, "+" if val_sec_ret >= 0 else None
                ))
            elif r.sec_rank_ret20 == 7.0:
                p_str = f"Nhóm {sec_vi} {verb} {ret_str} trong 20 phiên, yếu nhất trong 7 nhóm ngành"
                sal = round(max(1.5, abs(r.z_sec_ret20)), 3) if pd.notna(r.z_sec_ret20) else 1.5
                sample_facts.append(fact(
                    "sector", "sec_momentum_rank", val_sec_ret, "%", "20 phiên",
                    "ohlcv_daily.adj_close_pit", p_str, sal, "-" if val_sec_ret <= 0 else None
                ))
            elif pd.notna(r.z_sec_excess20) and abs(r.z_sec_excess20) >= 1.2:
                val_ex = round(float(r.sec_excess20) * 100.0, 1)
                act = "vượt trội" if val_ex >= 0 else "kém"
                p_str = f"Nhóm {sec_vi} {act} trung vị thị trường {fmt_num(abs(val_ex), 1)} điểm % trong 20 phiên"
                sample_facts.append(fact(
                    "sector", "sec_excess20", val_ex, "điểm %", "20 phiên",
                    "ohlcv_daily.adj_close_pit", p_str, round(abs(r.z_sec_excess20), 3),
                    "+" if val_ex >= 0 else "-"
                ))

        # 3. Position in the sector
        # Rank on 20-session return
        if pd.notna(r.stock_sec_ret20_rank):
            rnk = int(r.stock_sec_ret20_rank)
            if rnk <= 2 or rnk >= sec_n - 1:
                p_str = f"Đứng thứ {rnk}/{sec_n} trong nhóm {sec_vi} về lợi suất 20 phiên"
                sal = 1.8 if rnk in (1, sec_n) else 1.4
                sample_facts.append(fact(
                    "sector", "stock_sec_ret20_rank", float(rnk), "thứ hạng", "20 phiên",
                    "ohlcv_daily.adj_close_pit", p_str, sal, "+" if rnk <= 2 else "-"
                ))

        # Rank on latest NPAT YoY among available sector peers
        if pd.notna(r.npat_rank) and pd.notna(r.npat_peers) and r.npat_peers >= 3:
            np_rnk = int(r.npat_rank)
            np_tot = int(r.npat_peers)
            is_top = (np_rnk <= 2) or (np_tot >= 8 and np_rnk <= 3)
            is_bot = (np_rnk >= np_tot - 1) or (np_tot >= 8 and np_rnk >= np_tot - 2)
            if is_top or is_bot:
                p_str = f"Tăng trưởng LNST đứng thứ {np_rnk}/{np_tot} trong nhóm {sec_vi}"
                sal = 1.6 if (np_rnk == 1 or np_rnk == np_tot) else 1.3
                sample_facts.append(fact(
                    "sector", "stock_sec_npat_rank", float(np_rnk), "thứ hạng", "kỳ gần nhất",
                    "bctc_filings_v7.yoy", p_str, sal, "+" if is_top else "-"
                ))

        # 4. Sector-wide news in last 5 sessions
        # Fast O(1) peer counts via sector totals minus ticker
        p_news_cnt = roll_news_sec[sec].get(d, 0) - roll_news_dict[ticker].get(d, 0)
        p_neg_cnt = roll_neg_sec[sec].get(d, 0) - roll_neg_dict[ticker].get(d, 0)
        p_legal_cnt = roll_legal_sec[sec].get(d, 0) - roll_legal_dict[ticker].get(d, 0)

        f_peer_news_cnt_list.append(float(p_news_cnt))
        f_neg_peer_cnt_list.append(float(p_neg_cnt))
        f_has_negative_list.append(1.0 if p_neg_cnt > 0 else 0.0)
        f_has_legal_list.append(1.0 if p_legal_cnt > 0 else 0.0)

        # Peer negative / legal news facts
        if p_legal_cnt > 0:
            legal_peer = next(p for p in sec_peers if roll_legal_dict[p].get(d, 0) > 0)
            p_str = f"Doanh nghiệp cùng ngành {legal_peer} vừa có tin pháp lý tiêu cực"
            sample_facts.append(fact(
                "sector", "sec_peer_negative_legal", None, None, "5 phiên",
                "news_articles_input.catalyst_type_fixed", p_str, 1.8, "-"
            ))
        elif p_neg_cnt > 0:
            neg_peer = next(p for p in sec_peers if roll_neg_dict[p].get(d, 0) > 0)
            p_str = f"Doanh nghiệp cùng ngành {neg_peer} vừa có thông tin tiêu cực"
            sample_facts.append(fact(
                "sector", "sec_peer_negative_news", None, None, "5 phiên",
                "news_articles_input.growth_direction_fixed", p_str, 1.4, "-"
            ))

        # Sector peer news count fact
        if p_news_cnt >= 2:
            p_str = f"{p_news_cnt} doanh nghiệp cùng ngành có tin trong 5 phiên"
            sal = round(min(1.8, 0.8 + 0.2 * (p_news_cnt - 1)), 3)
            sample_facts.append(fact(
                "sector", "sec_peer_news_count", float(p_news_cnt), "doanh nghiệp", "5 phiên",
                "news_articles_input.ticker", p_str, sal, None
            ))

        # 5. Sector memory (past sector drawdowns whose window ended before d)
        past_dd_cnt, last_ep = sec_past_episodes_lookup.get(sec, {}).get(d, (np.nan, None))
        last_dd_ex = np.nan
        last_dd_stk = np.nan
        last_dd_sec = np.nan

        if last_ep is not None:
            diff_val = last_ep["diffs"].get(ticker, np.nan)
            if pd.notna(diff_val):
                last_dd_ex = round(float(diff_val), 1)
                last_dd_stk = round(float(last_ep["stock_rets"].get(ticker, np.nan)), 4)
                last_dd_sec = round(float(last_ep["sec_med_ret"]), 4)

                mm_yyyy = last_ep["mm_yyyy"]
                act_str = "ít hơn" if last_dd_ex >= 0 else "nhiều hơn"
                p_str = f"Trong đợt nhóm {sec_vi} giảm sâu {mm_yyyy}, cổ phiếu giảm {act_str} trung vị ngành {fmt_num(abs(last_dd_ex), 1)} điểm %"
                is_sector_stress = (pd.notna(r.sec_ret20) and r.sec_ret20 <= -0.05) or (pd.notna(r.z_sec_ret20) and r.z_sec_ret20 <= -0.8)
                sal_mem = 1.8 if is_sector_stress else 1.2
                sample_facts.append(fact(
                    "sector", "sec_memory_last_drawdown", last_dd_ex, "điểm %", mm_yyyy,
                    "ohlcv_daily.adj_close_pit", p_str, sal_mem, "+" if last_dd_ex >= 0 else "-"
                ))

        f_past_dd_cnt_list.append(past_dd_cnt)
        f_last_dd_excess_list.append(last_dd_ex)
        f_last_dd_stock_ret_list.append(last_dd_stk)
        f_last_dd_sec_ret_list.append(last_dd_sec)

        # Sort facts by salience descending and cap at 8
        sample_facts.sort(key=lambda f: f["salience"] if f["salience"] is not None else 0.0, reverse=True)
        facts_col.append(to_json(sample_facts[:8]))

    # Construct final output DataFrame
    out_df = pd.DataFrame({"sample_id": sk_in["sample_id"].values})
    out_df["f_sector_ret20"] = sk_merged["sec_ret20"].astype(float)
    out_df["f_sector_excess20"] = sk_merged["sec_excess20"].astype(float)
    out_df["f_sector_rank_ret20"] = sk_merged["sec_rank_ret20"].astype(float)
    out_df["f_sector_z_ret20"] = sk_merged["z_sec_ret20"].astype(float)
    out_df["f_sector_z_excess20"] = sk_merged["z_sec_excess20"].astype(float)

    out_df["f_sector_stock_ret20"] = sk_merged["stock_ret20"].astype(float)
    out_df["f_sector_stock_ret20_rank"] = sk_merged["stock_sec_ret20_rank"].astype(float)
    out_df["f_sector_stock_ret20_peers"] = sk_merged["stock_sec_ret20_peers"].astype(float)
    out_df["f_sector_stock_excess20"] = sk_merged["stock_sec_excess20"].astype(float)
    out_df["f_sector_stock_z_excess20"] = sk_merged["z_stock_sec_excess20"].astype(float)

    out_df["f_sector_npat_yoy"] = sk_merged["yoy"].astype(float)
    out_df["f_sector_npat_yoy_rank"] = sk_merged["npat_rank"].astype(float)
    out_df["f_sector_npat_yoy_peers"] = sk_merged["npat_peers"].astype(float)

    out_df["f_sector_breadth_ma20_count"] = sk_merged["breadth_ma20_count"].astype(float)
    out_df["f_sector_breadth_ma20_share"] = sk_merged["breadth_ma20_share"].astype(float)
    out_df["f_sector_breadth_ma20_z"] = sk_merged["breadth_ma20_z"].astype(float)
    out_df["f_sector_breadth_ret20_count"] = sk_merged["breadth_ret20_count"].astype(float)
    out_df["f_sector_breadth_ret20_share"] = sk_merged["breadth_ret20_share"].astype(float)
    out_df["f_sector_breadth_ret20_z"] = sk_merged["breadth_ret20_z"].astype(float)

    out_df["f_sector_news_peer_count_5d"] = pd.Series(f_peer_news_cnt_list, dtype=float)
    out_df["f_sector_news_neg_peer_count_5d"] = pd.Series(f_neg_peer_cnt_list, dtype=float)
    out_df["f_sector_news_has_negative_5d"] = pd.Series(f_has_negative_list, dtype=float)
    out_df["f_sector_news_has_legal_penalty_5d"] = pd.Series(f_has_legal_list, dtype=float)

    out_df["f_sector_past_drawdown_count"] = pd.Series(f_past_dd_cnt_list, dtype=float)
    out_df["f_sector_last_drawdown_excess"] = pd.Series(f_last_dd_excess_list, dtype=float)
    out_df["f_sector_last_drawdown_stock_ret"] = pd.Series(f_last_dd_stock_ret_list, dtype=float)
    out_df["f_sector_last_drawdown_sec_ret"] = pd.Series(f_last_dd_sec_ret_list, dtype=float)

    out_df["facts_sector"] = facts_col
    return out_df


def main():
    t0 = time.time()
    print("Loading inputs for sector pipeline...")
    inputs = load_inputs()
    print(f"Inputs loaded in {time.time() - t0:.2f}s. Computing features...")
    t1 = time.time()
    res = compute(inputs)
    print(f"Features computed in {time.time() - t1:.2f}s (Total: {time.time() - t0:.2f}s). Shape: {res.shape}")
    out_path = os.path.join(WORK, "feat_sector.parquet")
    res.to_parquet(out_path, index=False)
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
