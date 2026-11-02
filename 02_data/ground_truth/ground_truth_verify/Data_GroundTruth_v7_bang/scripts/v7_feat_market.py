"""Market feature and explanation pipeline module (v7).

Computes market regime, relative strength vs VN-Index and sector peers,
notable global/macro shifts, foreign flows, and market history/crisis memory for 79,676 samples.
"""
import os
import sys
import time
import re

import numpy as np
import pandas as pd

# Support running directly or as module
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

from common import WORK, expanding_z, fact, fmt_num, fmt_pct, snap, to_json, work


def compute(inputs: dict) -> pd.DataFrame:
    """Pure transformation from inputs dictionary to market features DataFrame.

    Reads ONLY from inputs to guarantee leak-free truncation testing.
    """
    sk_in = inputs["skeleton"].copy()
    md_in = inputs["macro_daily"].copy()
    fd_in = inputs["features_daily"].copy()
    od_in = inputs["ohlcv_daily"].copy()
    esg_in = inputs.get("esg_canonical_raw_v32")
    if esg_in is None:
        esg_in = inputs["esg"]
    esg_in = esg_in.copy()

    # Standardize dates to Timestamp for consistent comparisons
    sk_in["date"] = pd.to_datetime(sk_in["date"])
    md_in["date"] = pd.to_datetime(md_in["date"])
    fd_in["date"] = pd.to_datetime(fd_in["date"])
    od_in["date"] = pd.to_datetime(od_in["date"])

    # 1. Sector mapping: sector fallback to sector_group if count < 3 tickers.
    esg_in = esg_in.drop_duplicates("stock_id")
    sec_counts = esg_in["sector"].value_counts()
    esg_in["eff_sector"] = esg_in.apply(
        lambda r: r["sector"] if sec_counts.get(r["sector"], 0) >= 3 else r["sector_group"],
        axis=1
    )

    # 2. OHLCV daily calculations
    od_work = od_in.sort_values(["stock_id", "date"]).copy()
    od_work["stock_ret20"] = od_work.groupby("stock_id")["adj_close_pit"].pct_change(20, fill_method=None)

    # Sector median on date t
    n_rows = len(od_work)
    od_work = od_work.merge(esg_in[["stock_id", "eff_sector"]], on="stock_id", how="left")
    assert len(od_work) == n_rows, "sector merge must not duplicate daily rows"
    od_work["sector_med_ret20"] = od_work.groupby(["date", "eff_sector"])["stock_ret20"].transform("median")
    od_work["rs20_sector"] = od_work["stock_ret20"] - od_work["sector_med_ret20"]

    # Rolling foreign flows over 5 and 20 sessions
    od_work["fnet_val5"] = (
        od_work.groupby("stock_id")["foreign_buy_val"].transform(lambda s: s.rolling(5).sum())
        - od_work.groupby("stock_id")["foreign_sell_val"].transform(lambda s: s.rolling(5).sum())
    )
    od_work["tot_matched5"] = od_work.groupby("stock_id")["matched_value"].transform(lambda s: s.rolling(5).sum())
    od_work["fnet5_pct"] = od_work["fnet_val5"] / od_work["tot_matched5"].replace(0, np.nan)

    od_work["fnet_val20"] = (
        od_work.groupby("stock_id")["foreign_buy_val"].transform(lambda s: s.rolling(20).sum())
        - od_work.groupby("stock_id")["foreign_sell_val"].transform(lambda s: s.rolling(20).sum())
    )
    od_work["tot_matched20"] = od_work.groupby("stock_id")["matched_value"].transform(lambda s: s.rolling(20).sum())
    od_work["fnet20_pct"] = od_work["fnet_val20"] / od_work["tot_matched20"].replace(0, np.nan)

    # Foreign room exhausted (< 5% of total room)
    od_work["foreign_room_pct"] = np.where(
        od_work["foreign_total_room"] > 0,
        np.clip(od_work["foreign_current_room"] / od_work["foreign_total_room"], 0.0, 1.0),
        np.nan
    )

    # Merge features_daily
    od_work = od_work.merge(
        fd_in[["stock_id", "date", "beta60", "fown", "fown_chg20", "rs20"]],
        on=["stock_id", "date"],
        how="left"
    )

    # 3. Macro daily processing and expanding_z
    md_work = md_in.sort_values("date").reset_index(drop=True)
    # macro_daily stores LOG returns (checked against the *_level columns: log matches, simple does not).
    # Convert to simple returns before any phrase or comparison with stock simple returns
    # (Brent 20/03/2020 log -0.73 was printed as "giảm 77,4%" instead of -52%).
    for c in [c for c in md_work.columns if re.fullmatch(r"(vni|fx|usd|brent|spx)_ret\d+", c)]:
        md_work[c] = np.expm1(md_work[c])
    md_work["market"] = "MKT"
    # Before 60 sessions of history exist (01-03/2020, i.e. the Covid crash) expanding_z is NaN and the
    # crash produced no market fact. Fall back to value / a fixed prior scale: constants chosen a priori,
    # NOT estimated from later data (that would leak future information into early samples).
    prior_sigma = {"vni_ret5": 0.03, "vni_ret20": 0.06, "vni_dd252": 0.10, "fx_ret20": 0.01,
                   "usd_ret20": 0.02, "brent_ret20": 0.12, "spx_ret5": 0.03}
    for col, sigma in prior_sigma.items():
        md_work["z_" + col] = expanding_z(md_work, col, by="market", min_periods=60).fillna(md_work[col] / sigma)

    # Policy-rate cycle from SBV decisions (finstar_gt.sbv_policy_rate_events): macro_daily.policy_rate_refi only
    # starts 2023-06-19, so the level, last change and sessions since it are taken as-of from the decision table
    refi = inputs["policy_events"]
    refi = refi[refi["series"] == "refinancing"].assign(eff=lambda d: pd.to_datetime(d["effective_date"]))
    refi = refi.sort_values("eff")[["eff", "value", "direction", "is_baseline"]]
    md_work = pd.merge_asof(md_work, refi, left_on="date", right_on="eff", direction="backward")
    md_work["policy_rate_refi"] = md_work["value"]
    changed = ~md_work["is_baseline"].fillna(True).astype(bool)
    md_work["policy_last_eff"] = md_work["eff"].where(changed)
    md_work["policy_last_dir"] = md_work["direction"].where(changed)
    md_work["policy_rate_refi_age_days"] = (md_work["date"] - md_work["policy_last_eff"]).dt.days
    trading_days = pd.Series(range(len(md_work)), index=md_work["date"])
    first_session = md_work["policy_last_eff"].map(lambda e: md_work["date"][md_work["date"] >= e].iloc[0] if pd.notna(e) else pd.NaT)
    md_work["policy_sessions"] = trading_days.loc[md_work["date"]].values - trading_days.reindex(first_session).values
    md_work = md_work.drop(columns=["eff", "value", "direction", "is_baseline"])

    # Merge macro into od_work
    macro_merge_cols = [
        "date", "vni_ret5", "vni_ret20", "vni_dd252", "vni_vol20",
        "z_vni_ret5", "z_vni_ret20", "z_vni_dd252",
        "fx_ret20", "usd_ret20", "brent_ret20", "spx_ret5",
        "fx_age_days", "usd_age_days", "brent_age_days", "spx_age_days",
        "petrol_chg_last", "petrol_age_days", "policy_rate_refi", "policy_rate_refi_age_days",
        "policy_sessions", "policy_last_eff", "policy_last_dir", "z_fx_ret20"
    ]
    od_work = od_work.merge(md_work[macro_merge_cols], on="date", how="left")

    od_work["rs20_market"] = od_work["stock_ret20"] - od_work["vni_ret20"]

    # 4. Expanding_z for stock-level features
    for col in ["rs20_market", "rs20_sector", "fnet5_pct", "fnet20_pct", "fown_chg20"]:
        od_work["z_" + col] = expanding_z(od_work, col, by="stock_id", min_periods=60)

    # 5. History episodes detection and precomputation
    px_table = od_work.pivot(index="date", columns="stock_id", values="adj_close_pit")

    def _detect_episodes(series, max_gap=10, min_len=1):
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

    regime_conds = {
        "deep_dd": md_work["vni_dd252"] <= -0.15,
        "sharp_drop": md_work["vni_ret20"] <= -0.10,
        "sharp_rally": md_work["vni_ret20"] >= +0.10,
        "fx_shock": md_work["z_fx_ret20"] >= 2.0,
    }

    episodes_info = {}
    for reg, cond in regime_conds.items():
        episodes_info[reg] = []
        for s_idx, e_idx in _detect_episodes(cond):
            s_d = md_work.loc[s_idx, "date"]
            e_d = md_work.loc[e_idx, "date"]
            s_loc = px_table.index.get_indexer([s_d], method="pad")[0]
            prev_d = px_table.index[max(0, s_loc - 1)]
            e_loc = px_table.index.get_indexer([e_d], method="pad")[0]
            p_prev = px_table.loc[prev_d]
            p_end = px_table.loc[px_table.index[e_loc]]
            ret = p_end / p_prev - 1.0
            med = ret.median()
            ex = (ret - med) * 100.0
            episodes_info[reg].append({
                "start_date": s_d,
                "end_date": e_d,
                "mm_yyyy": s_d.strftime("%m/%Y"),
                "excess": ex,
            })

    # 6. Precompute date-level market facts (identical across all tickers on each date)
    date_facts_map = {}
    for r in md_work.itertuples():
        d_facts = []
        # VN-Index 20-session return
        if pd.notna(r.z_vni_ret20) and abs(r.z_vni_ret20) >= 0.8:
            val = round(r.vni_ret20 * 100, 1)
            d_facts.append(fact("market", "vni_ret20", val, "%", "20 phiên", "macro_daily.vni_ret20",
                                f"VN-Index 20 phiên {fmt_pct(val)}", abs(r.z_vni_ret20), "+" if val > 0 else "-"))
        # VN-Index 5-session return
        if pd.notna(r.z_vni_ret5) and abs(r.z_vni_ret5) >= 0.8:
            val = round(r.vni_ret5 * 100, 1)
            d_facts.append(fact("market", "vni_ret5", val, "%", "5 phiên", "macro_daily.vni_ret5",
                                f"VN-Index 5 phiên {fmt_pct(val)}", abs(r.z_vni_ret5), "+" if val > 0 else "-"))
        # VN-Index drawdown from 252-session peak (Peak 1 year wording fix)
        if pd.notna(r.z_vni_dd252) and abs(r.z_vni_dd252) >= 0.8:
            val = round(r.vni_dd252 * 100, 1)
            if r.vni_dd252 >= -0.01:
                d_facts.append(fact("market", "vni_dd252", val, "%", "1 năm", "macro_daily.vni_dd252",
                                    "VN-Index đang ở vùng đỉnh 1 năm", abs(r.z_vni_dd252), "+"))
            else:
                d_facts.append(fact("market", "vni_dd252", val, "%", "252 phiên", "macro_daily.vni_dd252",
                                    f"VN-Index cách đỉnh 252 phiên {fmt_pct(val)}", abs(r.z_vni_dd252), "-" if val < -5 else None))
        # USD/VND 20 sessions (fresh within 4 calendar days, capitalized)
        if pd.notna(r.z_fx_ret20) and abs(r.z_fx_ret20) >= 1.2 and r.fx_age_days <= 4:
            val = round(r.fx_ret20 * 100, 1)
            act = "tăng" if val >= 0 else "giảm"
            d_facts.append(fact("market", "fx_ret20", val, "%", "20 phiên", "macro_daily.fx_ret20",
                                f"Tỷ giá USD/VND {act} {fmt_pct(abs(val), 1, signed=False)} trong 20 phiên", abs(r.z_fx_ret20), "-" if val > 0 else "+"))
        # DXY 20 sessions (capitalized)
        if pd.notna(r.z_usd_ret20) and abs(r.z_usd_ret20) >= 1.2 and r.usd_age_days <= 4:
            val = round(r.usd_ret20 * 100, 1)
            act = "tăng" if val >= 0 else "giảm"
            d_facts.append(fact("market", "usd_ret20", val, "%", "20 phiên", "macro_daily.usd_ret20",
                                f"Chỉ số DXY {act} {fmt_pct(abs(val), 1, signed=False)} trong 20 phiên", abs(r.z_usd_ret20), "-" if val > 0 else "+"))
        # Brent 20 sessions (capitalized)
        if pd.notna(r.z_brent_ret20) and abs(r.z_brent_ret20) >= 1.2 and r.brent_age_days <= 4:
            val = round(r.brent_ret20 * 100, 1)
            act = "tăng" if val >= 0 else "giảm"
            d_facts.append(fact("market", "brent_ret20", val, "%", "20 phiên", "macro_daily.brent_ret20",
                                f"Giá dầu Brent {act} {fmt_pct(abs(val), 1, signed=False)} trong 20 phiên", abs(r.z_brent_ret20), None))
        # SPX 5 sessions (capitalized)
        if pd.notna(r.z_spx_ret5) and abs(r.z_spx_ret5) >= 1.2 and r.spx_age_days <= 4:
            val = round(r.spx_ret5 * 100, 1)
            act = "tăng" if val >= 0 else "giảm"
            d_facts.append(fact("market", "spx_ret5", val, "%", "5 phiên", "macro_daily.spx_ret5",
                                f"Chỉ số SPX {act} {fmt_pct(abs(val), 1, signed=False)} trong 5 phiên", abs(r.z_spx_ret5), "+" if val > 0 else "-"))
        # Domestic fuel price change (recent within 14 days, capitalized)
        if pd.notna(r.petrol_chg_last) and r.petrol_age_days <= 14 and abs(r.petrol_chg_last) >= 0.02:
            val = round(r.petrol_chg_last * 100, 1)
            act = "tăng" if val >= 0 else "giảm"
            sal = min(3.0, 1.0 + abs(r.petrol_chg_last) * 10)
            d_facts.append(fact("market", "petrol_chg_last", val, "%", "kỳ gần nhất", "macro_daily.petrol_chg_last",
                                f"Giá xăng dầu trong nước kỳ điều hành gần nhất {act} {fmt_pct(abs(val), 1, signed=False)}", sal, "-" if val > 0 else "+"))
        # Policy rate: a change in the last 20 sessions, else how long the current level has held
        if pd.notna(r.policy_sessions) and r.policy_sessions <= 20:
            val = round(r.policy_rate_refi, 2)
            eff = r.policy_last_eff.strftime("%d/%m/%Y")
            d_facts.append(fact("market", "policy_rate_refi", val, "%", eff, "finstar_gt.sbv_policy_rate_events",
                                f"NHNN vừa {r.policy_last_dir} lãi suất tái cấp vốn {'xuống' if r.policy_last_dir == 'giảm' else 'lên'} "
                                f"{fmt_num(val, 1)}% (hiệu lực {eff})", 2.5, "+" if r.policy_last_dir == "giảm" else "-"))
        elif pd.notna(r.policy_sessions):
            val_p = float(r.policy_sessions)
            sal_p = 2.0 if val_p <= 60 else 1.0
            when = r.policy_last_eff.strftime("%m/%Y")
            d_facts.append(fact("market", "hist_policy_sessions", val_p, "phiên", when, "finstar_gt.sbv_policy_rate_events",
                                f"Lãi suất tái cấp vốn giữ nguyên {fmt_num(val_p, 0)} phiên kể từ lần {r.policy_last_dir} gần nhất ({when})",
                                sal_p, None))

        d_facts.sort(key=lambda f: f["salience"] if f["salience"] is not None else 0, reverse=True)
        date_facts_map[r.date] = d_facts[:3]

    # 7. Merge onto skeleton samples preserving exact row order
    sk_merged = sk_in[["sample_id", "ticker", "date"]].merge(
        od_work,
        left_on=["ticker", "date"],
        right_on=["stock_id", "date"],
        how="left"
    )

    facts_col = []
    hist_regime_excess_list = []
    hist_crisis_med_list = []

    for r in sk_merged.itertuples():
        m_facts = list(date_facts_map.get(r.date, []))
        t_facts = []
        ticker = r.ticker
        d = r.date

        # Relative strength vs market
        if pd.notna(r.z_rs20_market) and abs(r.z_rs20_market) >= 0.8:
            val = round(r.rs20_market * 100, 1)
            t_facts.append(fact("market", "rs20_market", val, "điểm %", "20 phiên", "features_daily.rs20",
                                f"Lợi suất 20 phiên {'cao' if val > 0 else 'thấp'} hơn VN-Index {fmt_num(abs(val), 1)} điểm %", abs(r.z_rs20_market), "+" if val > 0 else "-"))

        # Relative strength vs sector median
        if pd.notna(r.z_rs20_sector) and abs(r.z_rs20_sector) >= 0.8:
            val = round(r.rs20_sector * 100, 1)
            t_facts.append(fact("market", "rs20_sector", val, "điểm %", "20 phiên", "ohlcv_daily.adj_close_pit",
                                f"Lợi suất 20 phiên {'cao' if val > 0 else 'thấp'} hơn trung vị ngành {fmt_num(abs(val), 1)} điểm %", abs(r.z_rs20_sector), "+" if val > 0 else "-"))

        # Beta60 market context
        if pd.notna(r.beta60) and pd.notna(r.vni_ret20):
            val = round(r.beta60, 2)
            if val >= 1.2 and r.vni_ret20 < -0.02:
                t_facts.append(fact("market", "beta60_context", val, "lần", "60 phiên", "features_daily.beta60",
                                    f"Hệ số beta 60 phiên {fmt_num(val, 2)} (cổ phiếu beta cao trong thị trường giảm)", 1.5, "-"))
            elif val >= 1.2 and r.vni_ret20 > 0.02:
                t_facts.append(fact("market", "beta60_context", val, "lần", "60 phiên", "features_daily.beta60",
                                    f"Hệ số beta 60 phiên {fmt_num(val, 2)} (cổ phiếu beta cao trong thị trường tăng)", 1.3, "+"))
            elif val <= 0.8 and r.vni_ret20 < -0.02:
                t_facts.append(fact("market", "beta60_context", val, "lần", "60 phiên", "features_daily.beta60",
                                    f"Hệ số beta 60 phiên {fmt_num(val, 2)} (cổ phiếu beta thấp phòng thủ trong thị trường giảm)", 1.3, "+"))

        # Net foreign value 5 sessions as % of matched value
        if pd.notna(r.z_fnet5_pct) and abs(r.z_fnet5_pct) >= 0.8:
            val = round(r.fnet5_pct * 100, 1)
            act = "mua ròng" if val >= 0 else "bán ròng"
            t_facts.append(fact("market", "foreign_net_val5_pct", val, "%", "5 phiên", "ohlcv_daily.foreign_buy_val",
                                f"Khối ngoại {act} 5 phiên {fmt_pct(val)} giá trị khớp lệnh", abs(r.z_fnet5_pct), "+" if val > 0 else "-"))

        # Net foreign value 20 sessions as % of matched value
        if pd.notna(r.z_fnet20_pct) and abs(r.z_fnet20_pct) >= 0.8:
            val = round(r.fnet20_pct * 100, 1)
            act = "mua ròng" if val >= 0 else "bán ròng"
            t_facts.append(fact("market", "foreign_net_val20_pct", val, "%", "20 phiên", "ohlcv_daily.foreign_buy_val",
                                f"Khối ngoại {act} 20 phiên {fmt_pct(val)} giá trị khớp lệnh", abs(r.z_fnet20_pct), "+" if val > 0 else "-"))

        # Foreign ownership change over 20 sessions (Phrase fix 2: điểm %)
        if pd.notna(r.z_fown_chg20) and abs(r.z_fown_chg20) >= 0.8:
            val = round(r.fown_chg20 * 100, 2)
            act = "tăng" if val >= 0 else "giảm"
            t_facts.append(fact("market", "foreign_ownership_chg20_pct", val, "điểm %", "20 phiên", "features_daily.fown_chg20",
                                f"Tỷ lệ sở hữu nước ngoài {act} {fmt_num(abs(val), 2)} điểm % trong 20 phiên", abs(r.z_fown_chg20), "+" if val > 0 else "-"))

        # Foreign room nearly exhausted (< 5%)
        if pd.notna(r.foreign_room_pct) and r.foreign_room_pct < 0.05:
            val = round(r.foreign_room_pct * 100, 1)
            t_facts.append(fact("market", "foreign_room_pct", val, "%", "phiên t", "ohlcv_daily.foreign_current_room",
                                f"Room khối ngoại còn lại ở mức {fmt_pct(val, 1, signed=False)}", 2.0, "+"))

        # History 1: Market regime memory
        curr_reg = None
        if pd.notna(r.vni_dd252) and r.vni_dd252 <= -0.15:
            curr_reg = "deep_dd"
        elif pd.notna(r.vni_ret20) and r.vni_ret20 <= -0.10:
            curr_reg = "sharp_drop"
        elif pd.notna(r.vni_ret20) and r.vni_ret20 >= +0.10:
            curr_reg = "sharp_rally"
        elif pd.notna(r.z_fx_ret20) and r.z_fx_ret20 >= 2.0:
            curr_reg = "fx_shock"

        reg_excess = np.nan
        if curr_reg is not None:
            past_eps = [ep for ep in episodes_info[curr_reg] if ep["end_date"] < d]
            if past_eps:
                last_ep = past_eps[-1]
                ep_ex = last_ep["excess"].get(ticker, np.nan)
                if pd.notna(ep_ex):
                    val = round(float(ep_ex), 1)
                    reg_excess = val
                    act = "vượt thị trường" if val >= 0 else "kém thị trường"
                    mm_yyyy = last_ep["mm_yyyy"]
                    if curr_reg == "deep_dd":
                        p_str = f"Lần gần nhất VN-Index giảm sâu tương tự là {mm_yyyy}, cổ phiếu {act} {fmt_num(abs(val), 1)} điểm %"
                    elif curr_reg == "sharp_drop":
                        p_str = f"Lần gần nhất VN-Index giảm mạnh tương tự là {mm_yyyy}, cổ phiếu {act} {fmt_num(abs(val), 1)} điểm %"
                    elif curr_reg == "sharp_rally":
                        p_str = f"Lần gần nhất VN-Index tăng mạnh tương tự là {mm_yyyy}, cổ phiếu {act} {fmt_num(abs(val), 1)} điểm %"
                    else:
                        p_str = f"Lần gần nhất tỷ giá USD/VND biến động mạnh tương tự là {mm_yyyy}, cổ phiếu {act} {fmt_num(abs(val), 1)} điểm %"
                    t_facts.append(fact("market", "hist_regime_memory", val, "%", mm_yyyy, "ohlcv_daily.adj_close_pit",
                                        p_str, 1.8, "+" if val >= 0 else "-"))
        hist_regime_excess_list.append(reg_excess)

        # History 2: Crisis behaviour (median excess during past market drawdown windows known at t)
        past_dd_eps = [ep for ep in episodes_info["deep_dd"] if ep["end_date"] < d]
        ticker_dd_exs = [ep["excess"].get(ticker) for ep in past_dd_eps if pd.notna(ep["excess"].get(ticker))]
        crisis_med = np.nan
        if len(ticker_dd_exs) > 0:
            med_ex = float(np.median(ticker_dd_exs))
            val = round(med_ex, 1)
            crisis_med = val
            # Emit crisis behavior when market is in drawdown or stress
            if (pd.notna(r.vni_dd252) and r.vni_dd252 <= -0.10) or (pd.notna(r.z_vni_dd252) and r.z_vni_dd252 <= -0.8) or (pd.notna(r.vni_ret20) and r.vni_ret20 <= -0.05):
                if val >= 0:
                    p_str = "Trong các đợt thị trường giảm sâu trước đây, cổ phiếu thường giảm ít hơn thị trường"
                    dir_c = "+"
                else:
                    p_str = "Trong các đợt thị trường giảm sâu trước đây, cổ phiếu thường giảm nhiều hơn thị trường"
                    dir_c = "-"
                t_facts.append(fact("market", "hist_crisis_behavior", val, "%", "các đợt trước", "ohlcv_daily.adj_close_pit",
                                    p_str, 1.6, dir_c))
        hist_crisis_med_list.append(crisis_med)

        # Sort stock facts by salience descending and cap total facts at 8
        t_facts.sort(key=lambda f: f["salience"] if f["salience"] is not None else 0, reverse=True)
        all_facts = m_facts + t_facts[:(8 - len(m_facts))]
        facts_col.append(to_json(all_facts))

    out_df = pd.DataFrame({"sample_id": sk_in["sample_id"]})
    feat_map = {
        "f_market_vni_ret5": sk_merged["vni_ret5"].astype(float),
        "f_market_vni_ret20": sk_merged["vni_ret20"].astype(float),
        "f_market_vni_dd252": sk_merged["vni_dd252"].astype(float),
        "f_market_vni_vol20": sk_merged["vni_vol20"].astype(float),
        "f_market_vni_z_ret5": sk_merged["z_vni_ret5"].astype(float),
        "f_market_vni_z_ret20": sk_merged["z_vni_ret20"].astype(float),
        "f_market_vni_z_dd252": sk_merged["z_vni_dd252"].astype(float),
        "f_market_stock_ret20": sk_merged["stock_ret20"].astype(float),
        "f_market_rs20_market": sk_merged["rs20_market"].astype(float),
        "f_market_sector_med_ret20": sk_merged["sector_med_ret20"].astype(float),
        "f_market_rs20_sector": sk_merged["rs20_sector"].astype(float),
        "f_market_beta60": sk_merged["beta60"].astype(float),
        "f_market_fx_ret20": sk_merged["fx_ret20"].astype(float),
        "f_market_usd_ret20": sk_merged["usd_ret20"].astype(float),
        "f_market_brent_ret20": sk_merged["brent_ret20"].astype(float),
        "f_market_spx_ret5": sk_merged["spx_ret5"].astype(float),
        "f_market_petrol_chg_last": sk_merged["petrol_chg_last"].astype(float),
        "f_market_petrol_age_days": sk_merged["petrol_age_days"].astype(float),
        "f_market_policy_rate_refi": sk_merged["policy_rate_refi"].astype(float),
        "f_market_policy_age_days": sk_merged["policy_rate_refi_age_days"].astype(float),
        "f_market_fnet5_pct": sk_merged["fnet5_pct"].astype(float),
        "f_market_fnet20_pct": sk_merged["fnet20_pct"].astype(float),
        "f_market_fown": sk_merged["fown"].astype(float),
        "f_market_fown_chg20": sk_merged["fown_chg20"].astype(float),
        "f_market_foreign_room_pct": sk_merged["foreign_room_pct"].astype(float),
        "f_market_hist_regime_excess": pd.Series(hist_regime_excess_list, dtype=float),
        "f_market_hist_crisis_med_excess": pd.Series(hist_crisis_med_list, dtype=float),
        "f_market_hist_policy_sessions": sk_merged["policy_sessions"].astype(float),
        # +1 last change was a cut (easing), -1 a hike (tightening), NaN no change since the sample window began
        "f_market_hist_policy_direction": sk_merged["policy_last_dir"].map({"giảm": 1.0, "tăng": -1.0}).astype(float),
    }
    for k, v in feat_map.items():
        out_df[k] = np.asarray(v)
    out_df["facts_market"] = facts_col
    return out_df


def main():
    t0 = time.time()
    print("Loading datasets for market feature pipeline...")
    sk = work("skeleton")
    md = snap("macro_daily")
    fd = snap("features_daily")
    od = snap("ohlcv_daily", [
        "stock_id", "date", "adj_close_pit", "foreign_buy_val",
        "foreign_sell_val", "matched_value", "foreign_owned_pct",
        "foreign_current_room", "foreign_total_room"
    ])
    esg = snap("esg_canonical_raw_v32", ["stock_id", "sector", "sector_group"]).drop_duplicates()
    policy = work("sbv_policy_rate_events")  # built by scripts/ref_sbv_policy_rates.py

    inputs = {
        "policy_events": policy,
        "skeleton": sk,
        "macro_daily": md,
        "features_daily": fd,
        "ohlcv_daily": od,
        "esg": esg
    }

    print("Computing market features and explanation facts...")
    out_df = compute(inputs)

    out_path = os.path.join(WORK, "feat_market.parquet")
    out_df.to_parquet(out_path, index=False)
    elapsed = time.time() - t0
    print(f"Saved {len(out_df)} rows to {out_path} in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
