"""Explanation feature module for quarterly fundamentals (BCTC) - v7.

Extracts point-in-time financial metrics from audited BCTC prompt lines,
computes leak-free rolling changes, streak, operating cash flow divergence,
freshness/staleness flags, expanding-z salience, historical records, turning points,
YoY vs range, earnings-reaction precedents, and structured explanation facts.
"""
import os
import re
import numpy as np
import pandas as pd

from common import LABEL_KNOWN_AFTER, WORK, calendar, expanding_z, fact, fmt_num, fmt_pct, to_json, work

HEADER_RE = re.compile(r"^BCTC Q(\d)/(\d{4}) \[SRC: ([^\]]+)\]: Số liệu: (.*?)(?: MD&A: (.*))?$")

METRIC_SPECS = [
    ("Doanh thu thuần", r"^Doanh thu thuần ([-+]?[\d.,]+) (tỷ)(?: \(([+-]?[\d.,]+)% YoY\))?$"),
    ("Tổng thu nhập hoạt động", r"^Tổng thu nhập hoạt động ([-+]?[\d.,]+) (tỷ)(?: \(([+-]?[\d.,]+)% YoY\))?$"),
    ("LNST công ty mẹ", r"^LNST công ty mẹ ([-+]?[\d.,]+) (tỷ)(?: \(([+-]?[\d.,]+)% YoY\))?$"),
    ("Biên LN gộp 4 quý", r"^Biên LN gộp 4 quý ([-+]?[\d.,]+)(%)$"),
    ("LCTT kinh doanh quý", r"^LCTT kinh doanh quý ([-+]?[\d.,]+) (tỷ)$"),
    ("Tăng trưởng tín dụng YoY", r"^Tăng trưởng tín dụng YoY ([+-]?[\d.,]+)(%)$"),
    ("Tỷ lệ nợ xấu", r"^Tỷ lệ nợ xấu ([-+]?[\d.,]+)(%)$"),
    ("CASA", r"^CASA ([-+]?[\d.,]+)(%)$"),
]
COMPILED_METRIC_SPECS = [(name, re.compile(pat)) for name, pat in METRIC_SPECS]

FEATURE_COLS = [
    "f_bctc_npat",
    "f_bctc_npat_yoy",
    "f_bctc_revenue",
    "f_bctc_revenue_yoy",
    "f_bctc_npat_streak",
    "f_bctc_gross_margin",
    "f_bctc_gross_margin_change",
    "f_bctc_ocf",
    "f_bctc_ocf_sign",
    "f_bctc_ocf_profit_divergence",
    "f_bctc_sessions_since_available",
    "f_bctc_is_fresh",
    "f_bctc_age_days",
    "f_bctc_is_stale",
    "f_bctc_credit_growth",
    "f_bctc_credit_growth_change",
    "f_bctc_npl_ratio",
    "f_bctc_npl_ratio_change",
    "f_bctc_casa",
    "f_bctc_casa_change",
]


def vn_float(s: str) -> float:
    """Parse Vietnamese number format ('1.234,5' -> 1234.5)."""
    return float(s.replace(".", "").replace(",", "."))


def get_bctc_line(prompt: str) -> str:
    """Extract BCTC line from prompt prefix text."""
    for ln in prompt.split("\n"):
        if ln.startswith("BCTC "):
            return ln
    return ""


def parse_filings_table(sk: pd.DataFrame) -> pd.DataFrame:
    """Step 1: parse every distinct filing into normalized metrics DataFrame."""
    bctc_sk = sk.dropna(subset=["bctc_filing_id"])
    filings = bctc_sk[["ticker", "bctc_filing_id", "bctc_available_at", "v5_text_prompt_prefix"]].drop_duplicates("bctc_filing_id")

    rows = []
    for r in filings.itertuples(index=False):
        fid = r.bctc_filing_id
        ticker = r.ticker
        avail = r.bctc_available_at
        bctc_ln = get_bctc_line(r.v5_text_prompt_prefix)
        m = HEADER_RE.match(bctc_ln)
        if not m:
            continue
        q = int(m.group(1))
        yr = int(m.group(2))
        so_lieu = m.group(4).rstrip(".")
        parts = [p.strip() for p in so_lieu.split(";") if p.strip()]

        for p in parts:
            for name, rx in COMPILED_METRIC_SPECS:
                m_p = rx.match(p)
                if m_p:
                    val = vn_float(m_p.group(1))
                    unit = m_p.group(2)
                    yoy = vn_float(m_p.group(3)) if len(m_p.groups()) >= 3 and m_p.group(3) is not None else np.nan
                    rows.append({
                        "ticker": ticker,
                        "filing_id": fid,
                        "year": yr,
                        "quarter": q,
                        "available_at": avail,
                        "name": name,
                        "value": val,
                        "unit": unit,
                        "yoy": yoy,
                        "yoy_pct": yoy,
                    })
                    break

    df_out = pd.DataFrame(rows)
    return df_out


def calc_streak(s: pd.Series) -> pd.Series:
    """Count consecutive quarters of positive (>0) or negative (<0) YoY profit growth."""
    streaks = []
    curr = 0
    for val in s:
        if pd.isna(val) or val == 0:
            curr = 0
        elif val > 0:
            curr = curr + 1 if curr > 0 else 1
        else:
            curr = curr - 1 if curr < 0 else -1
        streaks.append(float(curr) if pd.notna(val) else np.nan)
    return pd.Series(streaks, index=s.index)


def compute(inputs: dict) -> pd.DataFrame:
    """Pure, leak-free feature and fact builder reading only from inputs dictionary.

    Args:
        inputs: dict containing:
            - 'skeleton': pd.DataFrame with sample_id, ticker, date, bctc_filing_id,
                          bctc_available_at, bctc_age_days, v5_text_prompt_prefix
            - 'calendar': optional DatetimeIndex of market trading sessions
    Returns:
        pd.DataFrame with sample_id, f_bctc_*, and facts_bctc columns.
    """
    sk = inputs["skeleton"]
    if len(sk) == 0:
        return pd.DataFrame(columns=["sample_id"] + FEATURE_COLS + ["facts_bctc"])

    cal_idx = inputs.get("calendar")
    max_d = sk["date"].max()
    if cal_idx is None:
        cal_idx = calendar()
    cal_idx = cal_idx[cal_idx <= max_d]
    cal_map = {d: i for i, d in enumerate(cal_idx)}

    out = pd.DataFrame({"sample_id": sk["sample_id"]}, index=sk.index)
    for c in FEATURE_COLS:
        out[c] = np.nan
    out["facts_bctc"] = "[]"

    bctc_sk = sk.dropna(subset=["bctc_filing_id"])
    if len(bctc_sk) == 0:
        return out

    # Unique filings available in this input cut
    filings = bctc_sk[["ticker", "bctc_filing_id", "bctc_available_at", "v5_text_prompt_prefix"]].drop_duplicates("bctc_filing_id")
    filings_dict = {}

    for r in filings.itertuples(index=False):
        fid = r.bctc_filing_id
        t = r.ticker
        avail = r.bctc_available_at
        bctc_ln = get_bctc_line(r.v5_text_prompt_prefix)
        m = HEADER_RE.match(bctc_ln)
        if not m:
            continue
        q = int(m.group(1))
        yr = int(m.group(2))
        so_lieu = m.group(4).rstrip(".")
        parts = [p.strip() for p in so_lieu.split(";") if p.strip()]

        fm = {
            "ticker": t,
            "filing_id": fid,
            "year": yr,
            "quarter": q,
            "available_at": avail,
            "is_bank": False,
            "npat": np.nan,
            "npat_yoy": np.nan,
            "revenue": np.nan,
            "revenue_yoy": np.nan,
            "gross_margin": np.nan,
            "ocf": np.nan,
            "credit_growth": np.nan,
            "npl_ratio": np.nan,
            "casa": np.nan,
        }

        for p in parts:
            for name, rx in COMPILED_METRIC_SPECS:
                m_p = rx.match(p)
                if m_p:
                    val = vn_float(m_p.group(1))
                    yoy = vn_float(m_p.group(3)) if len(m_p.groups()) >= 3 and m_p.group(3) is not None else np.nan
                    if name == "LNST công ty mẹ":
                        fm["npat"] = val
                        fm["npat_yoy"] = yoy
                    elif name == "Doanh thu thuần":
                        fm["revenue"] = val
                        fm["revenue_yoy"] = yoy
                        fm["is_bank"] = False
                    elif name == "Tổng thu nhập hoạt động":
                        fm["revenue"] = val
                        fm["revenue_yoy"] = yoy
                        fm["is_bank"] = True
                    elif name == "Biên LN gộp 4 quý":
                        fm["gross_margin"] = val
                    elif name == "LCTT kinh doanh quý":
                        fm["ocf"] = val
                    elif name == "Tăng trưởng tín dụng YoY":
                        fm["credit_growth"] = val
                    elif name == "Tỷ lệ nợ xấu":
                        fm["npl_ratio"] = val
                    elif name == "CASA":
                        fm["casa"] = val
                    break
        filings_dict[fid] = fm

    df_wide = pd.DataFrame.from_dict(filings_dict, orient="index")
    df_wide = df_wide.sort_values(["ticker", "year", "quarter"]).reset_index(drop=True)

    # Streak & differences vs previous filing
    df_wide["npat_streak"] = df_wide.groupby("ticker")["npat_yoy"].transform(calc_streak)
    g = df_wide.groupby("ticker")
    df_wide["gross_margin_change"] = g["gross_margin"].diff()
    df_wide["credit_growth_change"] = g["credit_growth"].diff()
    df_wide["npl_ratio_change"] = g["npl_ratio"].diff()
    df_wide["casa_change"] = g["casa"].diff()

    # OCF sign and profit divergence
    def get_ocf_sign(r):
        if r["is_bank"] or pd.isna(r["ocf"]):
            return np.nan
        return 1.0 if r["ocf"] > 0 else (-1.0 if r["ocf"] < 0 else 0.0)

    def get_ocf_divergence(r):
        if r["is_bank"] or pd.isna(r["ocf"]) or pd.isna(r["npat"]):
            return np.nan
        npat_s = 1 if r["npat"] > 0 else (-1 if r["npat"] < 0 else 0)
        ocf_s = 1 if r["ocf"] > 0 else (-1 if r["ocf"] < 0 else 0)
        if npat_s == 0 or ocf_s == 0:
            return 0.0
        return 1.0 if npat_s != ocf_s else 0.0

    df_wide["ocf_sign"] = df_wide.apply(get_ocf_sign, axis=1)
    df_wide["ocf_profit_divergence"] = df_wide.apply(get_ocf_divergence, axis=1)

    # Expanding Z salience (min_periods=4 quarters)
    df_wide["z_npat"] = expanding_z(df_wide, "npat_yoy", by="ticker", min_periods=4)
    df_wide["z_revenue"] = expanding_z(df_wide, "revenue_yoy", by="ticker", min_periods=4)

    df_wide["month"] = df_wide["quarter"] * 3
    ticker_filings = {t: grp.to_dict("records") for t, grp in df_wide.groupby("ticker")}

    # First session index & known reaction index per filing in trading calendar
    first_session_by_fid = bctc_sk.groupby("bctc_filing_id")["date"].min()
    first_cal_idx = first_session_by_fid.map(cal_map)

    first_session_df = (
        bctc_sk[["ticker", "bctc_filing_id", "date", "excess_return_5d"]]
        .sort_values("date")
        .groupby(["ticker", "bctc_filing_id"])
        .first()
        .reset_index()
    )
    first_session_df["e_idx"] = first_session_df["date"].map(cal_map)
    first_session_df["known_idx"] = first_session_df["e_idx"] + LABEL_KNOWN_AFTER
    first_session_df = first_session_df.sort_values(["ticker", "e_idx"]).reset_index(drop=True)
    ticker_first_rows = {t: grp.reset_index(drop=True) for t, grp in first_session_df.groupby("ticker")}
    ticker_known_indices = {t: grp["known_idx"].values for t, grp in ticker_first_rows.items()}

    # Build base filing candidate facts cache for each (filing_id, is_fresh, is_stale)
    filing_facts_cache = {}
    for t, flist in ticker_filings.items():
        f0 = flist[0]
        for k in range(len(flist)):
            F_k = flist[k]
            fid = F_k["filing_id"]
            yr = int(F_k["year"])
            q = int(F_k["quarter"])
            period = f"Q{q}/{yr}"
            source_span = fid
            is_bank = F_k["is_bank"]
            earlier = flist[:k]

            base_cands = []

            # 1. NPAT YoY
            if pd.notna(F_k["npat_yoy"]):
                ny = F_k["npat_yoy"]
                base_s = abs(F_k["z_npat"]) if pd.notna(F_k["z_npat"]) else min(3.0, abs(ny) / 50.0)
                base_cands.append((
                    "npat_yoy", ny, "%", period, source_span,
                    f"LNST công ty mẹ tăng trưởng {fmt_pct(ny)} YoY",
                    base_s, 2.0, "+" if ny > 0 else ("-" if ny < 0 else None)
                ))

            # 2. Revenue YoY
            if pd.notna(F_k["revenue_yoy"]):
                ry = F_k["revenue_yoy"]
                base_s = abs(F_k["z_revenue"]) if pd.notna(F_k["z_revenue"]) else min(3.0, abs(ry) / 50.0)
                lbl = "Tổng thu nhập hoạt động" if is_bank else "Doanh thu thuần"
                base_cands.append((
                    "revenue_yoy", ry, "%", period, source_span,
                    f"{lbl} tăng trưởng {fmt_pct(ry)} YoY",
                    base_s, 2.0, "+" if ry > 0 else ("-" if ry < 0 else None)
                ))

            # 3. Streak
            if pd.notna(F_k["npat_streak"]) and abs(F_k["npat_streak"]) >= 2:
                stk = F_k["npat_streak"]
                base_s = 2.0 if abs(stk) >= 4 else 1.2
                txt = (
                    f"Chuỗi {fmt_num(stk, 0)} quý liên tiếp LNST tăng trưởng dương YoY"
                    if stk > 0
                    else f"Chuỗi {fmt_num(abs(stk), 0)} quý liên tiếp LNST tăng trưởng âm YoY"
                )
                base_cands.append((
                    "npat_streak", stk, "quý", period, source_span,
                    txt, base_s, 1.0, "+" if stk > 0 else "-"
                ))

            # 4. Gross Margin Change (in điểm %)
            if not is_bank and pd.notna(F_k["gross_margin_change"]) and abs(F_k["gross_margin_change"]) >= 0.05:
                gmc = F_k["gross_margin_change"]
                base_s = min(3.0, abs(gmc) / 2.0)
                txt = (
                    f"Biên lợi nhuận gộp 4 quý tăng {fmt_num(gmc, 1)} điểm % so với quý trước"
                    if gmc > 0
                    else f"Biên lợi nhuận gộp 4 quý giảm {fmt_num(abs(gmc), 1)} điểm % so với quý trước"
                )
                base_cands.append((
                    "gross_margin_change", gmc, "điểm %", period, source_span,
                    txt, base_s, 1.5, "+" if gmc > 0 else "-"
                ))

            # 5. Gross Margin
            if not is_bank and pd.notna(F_k["gross_margin"]):
                gm = F_k["gross_margin"]
                base_cands.append((
                    "gross_margin", gm, "%", period, source_span,
                    f"Biên lợi nhuận gộp 4 quý đạt {fmt_pct(gm, 1, signed=False)}",
                    0.8, 1.0, None
                ))

            # 6. OCF / Profit Divergence
            if not is_bank and pd.notna(F_k["ocf"]):
                ocf_val = F_k["ocf"]
                if F_k["ocf_profit_divergence"] == 1.0:
                    base_cands.append((
                        "ocf_profit_divergence", ocf_val, "tỷ", period, source_span,
                        f"LCTT kinh doanh quý đạt {fmt_num(ocf_val, 0)} tỷ, phân kỳ so với lợi nhuận",
                        2.5, 1.5, "-" if ocf_val < 0 else "+"
                    ))
                else:
                    base_cands.append((
                        "ocf", ocf_val, "tỷ", period, source_span,
                        f"LCTT kinh doanh quý đạt {fmt_num(ocf_val, 0)} tỷ",
                        0.8, 1.0, "+" if ocf_val > 0 else ("-" if ocf_val < 0 else None)
                    ))

            # 7. Bank items (ratio changes in điểm %)
            if is_bank:
                if pd.notna(F_k["credit_growth"]):
                    cg = F_k["credit_growth"]
                    base_cands.append((
                        "credit_growth", cg, "%", period, source_span,
                        f"Tăng trưởng tín dụng đạt {fmt_pct(cg, 1, signed=True)} YoY",
                        min(3.0, abs(cg) / 15.0), 1.5, "+" if cg > 0 else ("-" if cg < 0 else None)
                    ))
                if pd.notna(F_k["credit_growth_change"]) and abs(F_k["credit_growth_change"]) >= 0.05:
                    cgc = F_k["credit_growth_change"]
                    txt = (
                        f"Tăng trưởng tín dụng tăng {fmt_num(cgc, 1)} điểm % so với quý trước"
                        if cgc > 0
                        else f"Tăng trưởng tín dụng giảm {fmt_num(abs(cgc), 1)} điểm % so với quý trước"
                    )
                    base_cands.append((
                        "credit_growth_change", cgc, "điểm %", period, source_span,
                        txt, min(3.0, abs(cgc) / 5.0), 1.0, "+" if cgc > 0 else "-"
                    ))
                if pd.notna(F_k["npl_ratio"]):
                    npl = F_k["npl_ratio"]
                    base_cands.append((
                        "npl_ratio", npl, "%", period, source_span,
                        f"Tỷ lệ nợ xấu ở mức {fmt_pct(npl, 1, signed=False)}",
                        2.0 if npl >= 3.0 else 0.8, 1.0, "-" if npl >= 3.0 else None
                    ))
                if pd.notna(F_k["npl_ratio_change"]) and abs(F_k["npl_ratio_change"]) >= 0.05:
                    nplc = F_k["npl_ratio_change"]
                    txt = (
                        f"Tỷ lệ nợ xấu tăng {fmt_num(nplc, 1)} điểm % so với quý trước"
                        if nplc > 0
                        else f"Tỷ lệ nợ xấu giảm {fmt_num(abs(nplc), 1)} điểm % so với quý trước"
                    )
                    base_cands.append((
                        "npl_ratio_change", nplc, "điểm %", period, source_span,
                        txt, min(3.0, abs(nplc) / 0.3), 1.0, "-" if nplc > 0 else "+"
                    ))
                if pd.notna(F_k["casa"]):
                    casa = F_k["casa"]
                    base_cands.append((
                        "casa", casa, "%", period, source_span,
                        f"Tỷ lệ CASA đạt {fmt_pct(casa, 1, signed=False)}",
                        min(3.0, abs(casa) / 20.0), 1.0, None
                    ))
                if pd.notna(F_k["casa_change"]) and abs(F_k["casa_change"]) >= 0.05:
                    casac = F_k["casa_change"]
                    txt = (
                        f"Tỷ lệ CASA tăng {fmt_num(casac, 1)} điểm % so với quý trước"
                        if casac > 0
                        else f"Tỷ lệ CASA giảm {fmt_num(abs(casac), 1)} điểm % so với quý trước"
                    )
                    base_cands.append((
                        "casa_change", casac, "điểm %", period, source_span,
                        txt, min(3.0, abs(casac) / 2.0), 1.0, "+" if casac > 0 else "-"
                    ))

            # 8. HISTORY 1: Records (NPAT & Revenue)
            if len(earlier) >= 3 and pd.notna(F_k["npat"]):
                past_npat = [x["npat"] for x in earlier if pd.notna(x["npat"])]
                if len(past_npat) >= 3:
                    max_n = max(past_npat)
                    min_n = min(past_npat)
                    if F_k["npat"] > max_n:
                        txt = f"LNST quý đạt {fmt_num(F_k['npat'], 0)} tỷ, cao nhất trong {k+1} quý có dữ liệu kể từ {int(f0['month']):02d}/{int(f0['year'])}"
                        base_cands.append(("hist_record_npat", F_k["npat"], "tỷ", period, source_span, txt, 2.8, 2.0, "+"))
                    elif F_k["npat"] < min_n:
                        txt = f"LNST quý đạt {fmt_num(F_k['npat'], 0)} tỷ, thấp nhất trong {k+1} quý có dữ liệu kể từ {int(f0['month']):02d}/{int(f0['year'])}"
                        base_cands.append(("hist_record_npat", F_k["npat"], "tỷ", period, source_span, txt, 2.8, 2.0, "-"))
                    else:
                        m_high = next((j for j in range(k - 1, -1, -1) if pd.notna(earlier[j]["npat"]) and earlier[j]["npat"] >= F_k["npat"]), None)
                        if m_high is not None and (k - m_high) >= 4:
                            fm = earlier[m_high]
                            txt = f"LNST quý đạt {fmt_num(F_k['npat'], 0)} tỷ, cao nhất kể từ Q{int(fm['quarter'])}/{int(fm['year'])} ({int(fm['month']):02d}/{int(fm['year'])})"
                            base_cands.append(("hist_record_npat", F_k["npat"], "tỷ", period, source_span, txt, 2.2, 2.0, "+"))
                        else:
                            m_low = next((j for j in range(k - 1, -1, -1) if pd.notna(earlier[j]["npat"]) and earlier[j]["npat"] <= F_k["npat"]), None)
                            if m_low is not None and (k - m_low) >= 4:
                                fm = earlier[m_low]
                                txt = f"LNST quý đạt {fmt_num(F_k['npat'], 0)} tỷ, thấp nhất kể từ Q{int(fm['quarter'])}/{int(fm['year'])} ({int(fm['month']):02d}/{int(fm['year'])})"
                                base_cands.append(("hist_record_npat", F_k["npat"], "tỷ", period, source_span, txt, 2.2, 2.0, "-"))

            if len(earlier) >= 3 and pd.notna(F_k["revenue"]):
                past_rev = [x["revenue"] for x in earlier if pd.notna(x["revenue"])]
                lbl = "Tổng thu nhập hoạt động" if is_bank else "Doanh thu thuần"
                if len(past_rev) >= 3:
                    max_r = max(past_rev)
                    min_r = min(past_rev)
                    if F_k["revenue"] > max_r:
                        txt = f"{lbl} quý đạt {fmt_num(F_k['revenue'], 0)} tỷ, cao nhất trong {k+1} quý có dữ liệu kể từ {int(f0['month']):02d}/{int(f0['year'])}"
                        base_cands.append(("hist_record_revenue", F_k["revenue"], "tỷ", period, source_span, txt, 2.8, 2.0, "+"))
                    elif F_k["revenue"] < min_r:
                        txt = f"{lbl} quý đạt {fmt_num(F_k['revenue'], 0)} tỷ, thấp nhất trong {k+1} quý có dữ liệu kể từ {int(f0['month']):02d}/{int(f0['year'])}"
                        base_cands.append(("hist_record_revenue", F_k["revenue"], "tỷ", period, source_span, txt, 2.8, 2.0, "-"))
                    else:
                        m_high = next((j for j in range(k - 1, -1, -1) if pd.notna(earlier[j]["revenue"]) and earlier[j]["revenue"] >= F_k["revenue"]), None)
                        if m_high is not None and (k - m_high) >= 4:
                            fm = earlier[m_high]
                            txt = f"{lbl} quý đạt {fmt_num(F_k['revenue'], 0)} tỷ, cao nhất kể từ Q{int(fm['quarter'])}/{int(fm['year'])} ({int(fm['month']):02d}/{int(fm['year'])})"
                            base_cands.append(("hist_record_revenue", F_k["revenue"], "tỷ", period, source_span, txt, 2.2, 2.0, "+"))
                        else:
                            m_low = next((j for j in range(k - 1, -1, -1) if pd.notna(earlier[j]["revenue"]) and earlier[j]["revenue"] <= F_k["revenue"]), None)
                            if m_low is not None and (k - m_low) >= 4:
                                fm = earlier[m_low]
                                txt = f"{lbl} quý đạt {fmt_num(F_k['revenue'], 0)} tỷ, thấp nhất kể từ Q{int(fm['quarter'])}/{int(fm['year'])} ({int(fm['month']):02d}/{int(fm['year'])})"
                                base_cands.append(("hist_record_revenue", F_k["revenue"], "tỷ", period, source_span, txt, 2.2, 2.0, "-"))

            # 9. HISTORY 2: Turning points
            if k >= 1 and pd.notna(F_k["npat"]):
                if F_k["npat"] < 0:
                    sp = 0
                    for j in range(k - 1, -1, -1):
                        if pd.notna(earlier[j]["npat"]) and earlier[j]["npat"] > 0:
                            sp += 1
                        else:
                            break
                    if sp >= 2:
                        f_start = earlier[k - sp]
                        txt = f"Lần đầu báo lỗ ({fmt_num(F_k['npat'], 0)} tỷ) sau {sp} quý có lãi liên tiếp kể từ {int(f_start['month']):02d}/{int(f_start['year'])}"
                        base_cands.append(("hist_turning_point", F_k["npat"], "tỷ", period, source_span, txt, min(3.0, 1.8 + 0.2 * sp), 2.0, "-"))
                elif F_k["npat"] > 0:
                    sn = 0
                    for j in range(k - 1, -1, -1):
                        if pd.notna(earlier[j]["npat"]) and earlier[j]["npat"] < 0:
                            sn += 1
                        else:
                            break
                    if sn >= 1:
                        f_start = earlier[k - sn]
                        txt = (
                            f"Có lãi trở lại ({fmt_num(F_k['npat'], 0)} tỷ) sau quý lỗ liền trước kể từ {int(f_start['month']):02d}/{int(f_start['year'])}"
                            if sn == 1
                            else f"Có lãi trở lại ({fmt_num(F_k['npat'], 0)} tỷ) sau {sn} quý lỗ liên tiếp kể từ {int(f_start['month']):02d}/{int(f_start['year'])}"
                        )
                        base_cands.append(("hist_turning_point", F_k["npat"], "tỷ", period, source_span, txt, min(3.0, 1.8 + 0.2 * sn), 2.0, "+"))

            if k >= 1 and pd.notna(F_k["npat_yoy"]):
                if F_k["npat_yoy"] < 0:
                    sp = 0
                    for j in range(k - 1, -1, -1):
                        if pd.notna(earlier[j]["npat_yoy"]) and earlier[j]["npat_yoy"] > 0:
                            sp += 1
                        else:
                            break
                    if sp >= 2:
                        f_start = earlier[k - sp]
                        txt = f"LNST lần đầu tăng trưởng âm ({fmt_pct(F_k['npat_yoy'])}) sau {sp} quý tăng trưởng liên tiếp kể từ {int(f_start['month']):02d}/{int(f_start['year'])}"
                        base_cands.append(("hist_turning_point_yoy", F_k["npat_yoy"], "%", period, source_span, txt, min(3.0, 1.8 + 0.2 * sp), 2.0, "-"))
                elif F_k["npat_yoy"] > 0:
                    sn = 0
                    for j in range(k - 1, -1, -1):
                        if pd.notna(earlier[j]["npat_yoy"]) and earlier[j]["npat_yoy"] < 0:
                            sn += 1
                        else:
                            break
                    if sn >= 2:
                        f_start = earlier[k - sn]
                        txt = f"LNST tăng trưởng dương trở lại ({fmt_pct(F_k['npat_yoy'])}) sau {sn} quý suy giảm liên tiếp kể từ {int(f_start['month']):02d}/{int(f_start['year'])}"
                        base_cands.append(("hist_turning_point_yoy", F_k["npat_yoy"], "%", period, source_span, txt, min(3.0, 1.8 + 0.2 * sn), 2.0, "+"))

            # 10. HISTORY 3: YoY vs own range
            if k >= 4 and pd.notna(F_k["npat_yoy"]):
                w_len = min(8, k)
                past_yoys = [x["npat_yoy"] for x in earlier[k - w_len:] if pd.notna(x["npat_yoy"])]
                if len(past_yoys) >= 4:
                    f_w = earlier[k - w_len]
                    max_y = max(past_yoys)
                    min_y = min(past_yoys)
                    if F_k["npat_yoy"] > max_y:
                        txt = f"Tăng trưởng LNST đạt {fmt_pct(F_k['npat_yoy'])}, mức cao nhất trong {w_len} quý gần nhất kể từ {int(f_w['month']):02d}/{int(f_w['year'])}"
                        base_cands.append(("hist_npat_yoy_vs_range", F_k["npat_yoy"], "%", f"{w_len} quý", source_span, txt, 2.0, 2.0, "+"))
                    elif F_k["npat_yoy"] < min_y:
                        txt = f"Tăng trưởng LNST đạt {fmt_pct(F_k['npat_yoy'])}, mức thấp nhất trong {w_len} quý gần nhất kể từ {int(f_w['month']):02d}/{int(f_w['year'])}"
                        base_cands.append(("hist_npat_yoy_vs_range", F_k["npat_yoy"], "%", f"{w_len} quý", source_span, txt, 2.0, 2.0, "-"))

            for is_fresh_val in [1.0, 0.0]:
                for is_stale_val in [1.0, 0.0]:
                    mult = 0.5 if (is_stale_val == 1.0 and is_fresh_val == 0.0) else 1.0
                    bonus_m = 1.0 if is_fresh_val == 1.0 else 0.0
                    cand_list = []
                    for m_name, val, unit, per, src, txt, b_s, f_bonus, d in base_cands:
                        sal = round((b_s * mult) + (f_bonus * bonus_m), 3)
                        cand_list.append(fact("bctc", m_name, val, unit, per, src, txt, sal, d))
                    filing_facts_cache[(fid, is_fresh_val, is_stale_val)] = cand_list

    # Precompute HISTORY 4: Earnings-reaction precedents
    reaction_cache = {}
    for t, frows in ticker_first_rows.items():
        excess_arr = frows["excess_return_5d"].values
        fids_arr = frows["bctc_filing_id"].values
        dates_arr = frows["date"].values
        valid_mask = ~np.isnan(excess_arr)

        for m in range(3, len(frows) + 1):
            sub_mask = valid_mask[:m]
            n_valid = int(sub_mask.sum())
            if n_valid < 3:
                continue
            sub_excess = excess_arr[:m][sub_mask]
            sub_fids = fids_arr[:m][sub_mask]
            sub_dates = dates_arr[:m][sub_mask]

            beats = int((sub_excess > 0).sum())
            lags = int((sub_excess < 0).sum())
            f0_date = sub_dates[0]
            f_rec_fid = sub_fids[-1]
            f_rec_date = sub_dates[-1]
            rec_excess = float(sub_excess[-1])
            med_excess = float(np.median(sub_excess))

            win_rate = beats / n_valid
            base_s = max(0.6, min(2.5, 0.8 + abs(win_rate - 0.5) * 3.0))

            q_lbl = f_rec_fid.split("_", 1)[1].replace("_", "/")
            f0_date_str = pd.to_datetime(f0_date).strftime("%m/%Y")
            f_rec_date_str = pd.to_datetime(f_rec_date).strftime("%m/%Y")

            base_rx_cands = []
            # 1. Precedent beats/count
            txt_prec = f"Ở {n_valid} lần công bố BCTC trước kể từ {f0_date_str}, cổ phiếu vượt thị trường {fmt_num(beats, 0)} lần trong 5 phiên sau"
            base_rx_cands.append((
                "hist_reaction_precedent", float(beats), "lần", f"{n_valid} kỳ",
                "skeleton.excess_return_5d", txt_prec, base_s, 1.0,
                "+" if beats > lags else ("-" if beats < lags else None)
            ))

            # 2. Most recent reaction
            if abs(rec_excess) >= 0.8:
                rec_base_s = min(2.5, abs(rec_excess) / 2.0)
                txt_rec = f"Tại kỳ BCTC gần nhất ({q_lbl} công bố {f_rec_date_str}), cổ phiếu {'vượt' if rec_excess > 0 else 'kém'} thị trường {fmt_num(abs(rec_excess), 1)} điểm % trong 5 phiên sau"
                base_rx_cands.append((
                    "hist_reaction_recent", rec_excess, "điểm %", "5d",
                    "skeleton.excess_return_5d", txt_rec, rec_base_s, 1.0,
                    "+" if rec_excess > 0 else "-"
                ))

            # 3. Median reaction
            if abs(med_excess) >= 0.8:
                med_base_s = min(2.5, abs(med_excess) / 2.0)
                txt_med = f"Ở {n_valid} lần công bố BCTC trước kể từ {f0_date_str}, trung vị chênh lệch so với thị trường 5 phiên sau là {'+' if med_excess > 0 else ''}{fmt_num(med_excess, 1)} điểm %"
                base_rx_cands.append((
                    "hist_reaction_median", med_excess, "điểm %", f"{n_valid} kỳ",
                    "skeleton.excess_return_5d", txt_med, med_base_s, 1.0,
                    "+" if med_excess > 0 else ("-" if med_excess < 0 else None)
                ))

            for is_fresh_val in [1.0, 0.0]:
                for is_stale_val in [1.0, 0.0]:
                    rx_mult = 0.5 if (is_stale_val == 1.0 and is_fresh_val == 0.0) else 1.0
                    rx_bonus = 1.0 if is_fresh_val == 1.0 else 0.0
                    rx_list = []
                    for m_name, val, unit, per, src, txt, b_s, f_b, d in base_rx_cands:
                        sal = round((b_s * rx_mult) + (f_b * rx_bonus), 3)
                        rx_list.append(fact("bctc", m_name, val, unit, per, src, txt, sal, d))
                    reaction_cache[(t, m, is_fresh_val, is_stale_val)] = rx_list

    df_wide_indexed = df_wide.set_index("filing_id")
    sk_fids = sk["bctc_filing_id"]

    for col in [
        "npat", "npat_yoy", "revenue", "revenue_yoy", "npat_streak",
        "gross_margin", "gross_margin_change", "ocf", "ocf_sign", "ocf_profit_divergence",
        "credit_growth", "credit_growth_change", "npl_ratio", "npl_ratio_change",
        "casa", "casa_change"
    ]:
        out[f"f_bctc_{col}"] = sk_fids.map(df_wide_indexed[col]).astype(float)

    has_filing = sk_fids.notna()
    sample_cal = sk["date"].map(cal_map)
    filing_cal = sk_fids.map(first_cal_idx)

    sess_diff = pd.Series(np.nan, index=sk.index, dtype=float)
    sess_diff.loc[has_filing] = (sample_cal.loc[has_filing] - filing_cal.loc[has_filing]).astype(float)
    out["f_bctc_sessions_since_available"] = sess_diff

    is_fresh_series = pd.Series(np.nan, index=sk.index, dtype=float)
    is_fresh_series.loc[has_filing] = (sess_diff.loc[has_filing] <= 10.0).astype(float)
    out["f_bctc_is_fresh"] = is_fresh_series

    age_days_series = pd.Series(np.nan, index=sk.index, dtype=float)
    age_days_series.loc[has_filing] = sk.loc[has_filing, "bctc_age_days"].astype(float)
    out["f_bctc_age_days"] = age_days_series

    is_stale_series = pd.Series(np.nan, index=sk.index, dtype=float)
    is_stale_series.loc[has_filing] = (age_days_series.loc[has_filing] > 120.0).astype(float)
    out["f_bctc_is_stale"] = is_stale_series

    tickers = sk["ticker"].values
    sample_cal_vals = sample_cal.values
    m_known_arr = np.zeros(len(sk), dtype=int)
    for t_tick, known_idxs in ticker_known_indices.items():
        mask = (tickers == t_tick)
        if len(known_idxs) > 0 and mask.any():
            m_known_arr[mask] = np.searchsorted(known_idxs, sample_cal_vals[mask], side="right")

    sk_fids_arr = sk_fids.values
    fresh_arr = is_fresh_series.values
    stale_arr = is_stale_series.values

    sample_facts_cache = {}
    facts_list = []
    for i in range(len(sk)):
        fid = sk_fids_arr[i]
        if pd.isna(fid):
            facts_list.append("[]")
            continue
        t_tick = tickers[i]
        fresh = fresh_arr[i]
        stale = stale_arr[i]
        m_val = m_known_arr[i]

        k_tup = (t_tick, fid, fresh, stale, m_val)
        cached = sample_facts_cache.get(k_tup)
        if cached is not None:
            facts_list.append(cached)
        else:
            cands = list(filing_facts_cache.get((fid, fresh, stale), []))
            rx = reaction_cache.get((t_tick, m_val, fresh, stale), [])
            cands.extend(rx)
            # Filter trivial facts (salience < 0.5) unless the sample would otherwise have no BCTC fact
            filt = [f for f in cands if f["salience"] is not None and f["salience"] >= 0.5]
            if not filt and cands:
                cands.sort(key=lambda x: -x["salience"])
                filt = [cands[0]]
            filt.sort(key=lambda x: -x["salience"])
            j_str = to_json(filt[:8])
            sample_facts_cache[k_tup] = j_str
            facts_list.append(j_str)

    out["facts_bctc"] = facts_list
    return out


def main():
    sk = work("skeleton")
    cal = calendar()

    # Step 1: parse distinct filings table
    filings_df = parse_filings_table(sk)
    filings_path = os.path.join(WORK, "bctc_filings_v7.parquet")
    filings_df.to_parquet(filings_path, index=False)
    print(f"Step 1: Saved {len(filings_df)} rows to {filings_path}")

    # Step 2: compute features and facts
    feat_df = compute({"skeleton": sk, "calendar": cal})
    feat_path = os.path.join(WORK, "feat_bctc.parquet")
    feat_df.to_parquet(feat_path, index=False)
    print(f"Step 2: Saved {len(feat_df)} rows to {feat_path}")


if __name__ == "__main__":
    main()
