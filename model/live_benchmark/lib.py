"""Live benchmark: prices from the team DB (minipc), labels v4, shared helpers. No vnstock.

Prices: finstar.ohlcv_daily on the minipc Postgres (updated by the minipc cron at 18:00 and 20:00 on weekdays).
Label v4 (New_method_training/code_v4/build_labels_v4.py, k from ready_to_train_v4_4.manifest.json):
  fwd      = adj_close_pit(t+5 sessions) / adj_close_pit(t) - 1, in %
  valid    = traded on t and on each of t+1..t+5, sigma available
  excess   = fwd - median(fwd of the valid tickers of the universe on t)
  sigma    = 60-session std (min 20) of (daily return - same-day median return), up to t, in %
  FLAT if |excess| < k * sigma * sqrt(5), else UP if excess > 0, else DOWN
"""
import io
import json
import os
import subprocess

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
K = 0.270749
H = 5
CLASSES = ["FLAT", "DOWN", "UP"]  # probability order p_flat, p_down, p_up (team convention)
universe_file = json.load(open(os.path.join(HERE, "universe.json")))
UNIVERSE = universe_file["tickers"]


def ledger():
    """Ledger entries in force: the latest entry per session; a session whose latest entry is a void is left out
    (void_session.py: a sealed run replaced before its outcome existed, files kept under predictions_void/)."""
    f = os.path.join(HERE, "ledger.jsonl")
    last = {}
    for ln in (open(f) if os.path.exists(f) else []):
        e = json.loads(ln)
        last[e["session"]] = e
    return [e for e in last.values() if not e.get("void")]


def prices(days=200):
    """Last `days` calendar-day window of daily prices for the universe, from the minipc DB."""
    q = ("copy (select stock_id, date, open, high, low, close, \\\"return\\\", adj_close_pit, coalesce(flag_no_trade,0) flag_no_trade, volume, "
         "coalesce(foreign_buy_val,0) - coalesce(foreign_sell_val,0) foreign_net "
         f"from finstar.ohlcv_daily where date > current_date - {int(days)} order by stock_id, date) to stdout with csv header")
    cmd = ("cd ~/FPT_Capstone && set -a && . ./.env && set +a && "
           f"docker exec -e PGPASSWORD=\"$PG_PASSWORD\" postgres psql -U \"$PG_USER\" -d fin_cap -c \"{q}\"")
    out = subprocess.run(["ssh", "minipc", cmd], capture_output=True, text=True, timeout=300, check=True).stdout
    p = pd.read_csv(io.StringIO(out), parse_dates=["date"]).rename(columns={"stock_id": "ticker"})
    return p[p.ticker.isin(UNIVERSE)].sort_values(["ticker", "date"]).reset_index(drop=True)


def state_at(p, t):
    """Per ticker at session t (data up to t only): close, sigma_idio60 (%), FLAT band (%), past-5 excess (%)."""
    p = p[p.date <= t].copy()
    day_median = p.groupby("date")["return"].transform("median")
    p["res"] = p["return"] - day_median
    sigma = p.groupby("ticker")["res"].transform(lambda s: s.rolling(60, min_periods=20).std())
    p["sigma"] = sigma * 100
    past5 = p.groupby("ticker")["adj_close_pit"].transform(lambda s: s / s.shift(H) - 1)
    p["past5"] = past5 * 100
    s = p[p.date == t].set_index("ticker")
    s["past5_excess"] = s["past5"] - s["past5"].median()
    s["band"] = K * s["sigma"] * np.sqrt(H)
    return s[["close", "sigma", "band", "past5_excess", "flag_no_trade", "volume"]]


def labels_for(p, t):
    """Realised v4 labels for decision session t, or None if t+5 is not in the data yet."""
    dates = np.sort(p.date.unique())
    if t not in set(dates):
        return None
    positions = np.where(dates == t)[0]
    i = int(positions[0])
    if i + H >= len(dates):
        return None
    end = dates[i + H]
    st = state_at(p, t)
    w = p[(p.date > t) & (p.date <= end)]
    nt_fwd = w.groupby("ticker")["flag_no_trade"].sum()
    a0 = p[p.date == t].set_index("ticker")["adj_close_pit"]
    a5 = p[p.date == end].set_index("ticker")["adj_close_pit"]
    d = pd.DataFrame({"fwd": (a5 / a0 - 1) * 100, "sigma": st["sigma"], "nt0": st["flag_no_trade"],
                      "nt_fwd": nt_fwd}).dropna(subset=["fwd", "sigma"])
    d["valid"] = (d.nt0 == 0) & (d.nt_fwd == 0) & (d.sigma > 0)
    d["excess"] = d["fwd"] - d.loc[d.valid, "fwd"].median()
    scale = d["sigma"] * np.sqrt(H)
    z = (d["excess"] / scale).abs()
    d["label"] = np.select([z < K, d["excess"] > 0], ["FLAT", "UP"], "DOWN")
    d["end_date"] = pd.Timestamp(end)
    return d[d.valid][["fwd", "excess", "sigma", "label", "end_date"]]
