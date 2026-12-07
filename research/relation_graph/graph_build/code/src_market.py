"""Sources 2-3: rolling co-movement of excess returns and rolling macro betas, as quarterly PIT snapshots.

Snapshot dates = first VN session of each quarter (2020Q3 ...). Each snapshot uses the WIN sessions strictly before it
(window ends t-1), so valid_from = snapshot date is a real availability date; valid_to = next snapshot date.
"""
import datetime as dt

import numpy as np
import pandas as pd

from common import MACRO, OHLCV, RAW, TICKERS

WIN, MIN_OBS = 120, 100
CORR_MIN, TOP_K = 0.30, 3          # ~3.3 standard errors under no correlation (se ~ 1/sqrt(120) = 0.09)
T_MIN = 2.0                        # keep a macro beta only when |t| >= 2
FACTORS = {"brent_clean": "macro:brent", "dxy": "macro:dxy", "spx": "macro:sp500", "vnindex": "macro:vnindex"}


def returns():
    px = pd.read_csv(OHLCV, usecols=["stock_id", "date", "return"], parse_dates=["date"])
    r = px.pivot(index="date", columns="stock_id", values="return").sort_index()
    return r[[t for t in TICKERS if t in r.columns]]


def snapshot_dates(sessions):
    s = pd.Series(sessions, index=sessions)
    first = s.groupby(s.index.to_period("Q")).min()
    return [d for d in first.tolist() if (sessions < d).sum() >= WIN]


def comove_edges(r):
    ex = r.sub(r.median(axis=1), axis=0)                    # excess vs same-day cross-sectional median of the 48
    snaps = snapshot_dates(r.index)
    rows = []
    for k, t in enumerate(snaps):
        w = ex[ex.index < t].tail(WIN)
        c = w.corr(min_periods=MIN_OBS)
        vt = snaps[k + 1] if k + 1 < len(snaps) else pd.NaT
        keep = set()
        for a in c.columns:
            top = c[a].drop(a).dropna().sort_values(ascending=False).head(TOP_K)
            keep |= {tuple(sorted((a, b))) for b, v in top.items() if v >= CORR_MIN}
        for a, b in sorted(keep):
            rows.append(dict(src=a, dst=b, rel_type="co_moves_with", source="ohlcv_excess_corr",
                             evidence=f"corr of daily excess returns (vs median of 48), {len(w)} sessions "
                                      f"{w.index[0].date()}..{w.index[-1].date()}",
                             valid_from=t, valid_to=vt, value=round(float(c.loc[a, b]), 3),
                             confidence="statistical", pit_safe=True))
    return rows, snaps


def macro_returns(sessions, extra=None):
    """Log return of each factor between consecutive VN sessions, using values with avail_date <= session."""
    m = pd.read_csv(MACRO, usecols=["series", "obs_date", "value", "avail_date"], parse_dates=["obs_date", "avail_date"])
    m = m[m.series.isin(FACTORS)]
    if extra is not None:
        m = pd.concat([m, extra])
    out = {}
    sess = pd.DataFrame({"d": sessions})
    for s, g in m.groupby("series"):
        g = g.sort_values("avail_date").drop_duplicates("avail_date", keep="last")
        lv = pd.merge_asof(sess, g[["avail_date", "value"]].rename(columns={"avail_date": "d"}), on="d")
        out[s] = np.log(lv.set_index("d").value).diff()
    return pd.DataFrame(out)


def macro_edges(r, snaps, extra=None, factors=None):
    mr = macro_returns(r.index, extra)
    names = dict(FACTORS, **(factors or {}))
    rows = []
    for k, t in enumerate(snaps):
        vt = snaps[k + 1] if k + 1 < len(snaps) else pd.NaT
        win = r.index[r.index < t][-WIN:]
        for f, node in names.items():
            if f not in mr:
                continue
            x = mr.loc[win, f]
            for tk in r.columns:
                y = r.loc[win, tk]
                ok = x.notna() & y.notna()
                if ok.sum() < MIN_OBS or x[ok].var() == 0:
                    continue
                xv, yv = x[ok].values, y[ok].values
                beta = np.cov(xv, yv)[0, 1] / np.var(xv, ddof=1)
                resid = yv - yv.mean() - beta * (xv - xv.mean())
                se = np.sqrt(resid.var(ddof=2) / ((len(xv) - 1) * np.var(xv, ddof=1)))
                tstat = beta / se if se > 0 else 0
                if abs(tstat) < T_MIN:
                    continue
                rows.append(dict(src=tk, dst=node, rel_type="sensitive_to",
                                 source="macro_beta_gold_yahoo_NEW" if f == "gold" else "macro_beta",
                                 evidence=f"OLS beta of daily return on {f} log-return (avail_date <= session), "
                                          f"{ok.sum()} sessions to {win[-1].date()}, t={tstat:.1f}",
                                 valid_from=t, valid_to=vt, value=round(float(beta), 3),
                                 confidence="statistical", pit_safe=True))
    return rows


def fetch_gold():
    """NEW source: Yahoo GC=F (gold futures). US close dated d is available on d+1 (same rule as the other US series)."""
    path = RAW / "gold_gcf_yahoo.csv"
    if not path.exists():
        import yfinance as yf
        df = yf.download("GC=F", start="2018-12-01", end="2026-11-30", progress=False, auto_adjust=False)
        if df is None or df.empty:
            raise RuntimeError("yfinance returned no rows for GC=F")
        close = df["Close"].squeeze()
        out = pd.DataFrame({"series": "gold", "obs_date": close.index.date, "value": close.values,
                            "source": "Yahoo:GC=F via yfinance", "fetched_at": dt.datetime.utcnow().isoformat() + "Z"})
        out.to_csv(path, index=False)
    g = pd.read_csv(path, parse_dates=["obs_date"])
    g["avail_date"] = g.obs_date + pd.Timedelta(days=1)
    return g[["series", "obs_date", "value", "avail_date"]]


def build():
    r = returns()
    rows, snaps = comove_edges(r)
    gold, note = None, "gold: ok"
    try:
        gold = fetch_gold()
    except Exception as e:                    # report, do not fail the build
        note = f"gold: FAILED ({e})"
    rows += macro_edges(r, snaps, extra=gold, factors={"gold": "macro:gold"} if gold is not None else None)
    return rows, snaps, note
