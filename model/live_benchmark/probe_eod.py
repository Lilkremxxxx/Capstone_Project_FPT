"""Read-only probe (16/11/2026, user: run the whole chain right after the close): when do Vietcap and SSI have the
complete daily row of today's session (close, volume, foreign buy/sell)? The FinSTAR crawler waits until 17:00
(config session_cutoff_hour) and runs at 18:00; this checks whether ~15:00–16:00 would already be enough.

    python probe_eod.py            # one snapshot now -> logs/probe_eod_<day>.jsonl
    python probe_eod.py --compare  # after the 18:00 crawl: compare every snapshot with finstar.ohlcv_daily

Uses the crawler's own source helpers (finstar/ohlcv/datafetch) but writes nothing outside that log; no cache, no DB.
"""
import argparse
import json
import os
import sys
from datetime import datetime

import lib

OHLCV = os.path.expanduser("~/FPT_Capstone/finstar/ohlcv")
SAMPLE = ["ACB", "FPT", "HPG", "VCB", "VIC", "MWG", "SSI", "PNJ"]
FIELDS_VC = {"closePrice": "close", "totalMatchVolume": "volume", "foreignBuyValueTotal": "fbuy", "foreignSellValueTotal": "fsell"}
FIELDS_SSI = {"close": "close", "totalMatchVol": "volume", "foreignBuyValTotal": "fbuy", "foreignSellValTotal": "fsell"}
LOG = os.path.join(lib.HERE, "logs", f"probe_eod_{datetime.now():%Y-%m-%d}.jsonl")


def snapshot():
    sys.path.insert(0, OHLCV)
    from datafetch import common, ssi, vietcap
    from pipeline import io as pio
    cfg = pio.load_config(os.path.join(OHLCV, "config.yaml"))
    today = datetime.now().date()
    out = {"at": datetime.now().isoformat(timespec="seconds"), "vietcap": {}, "ssi": {}, "dnse_1d": {}, "dnse_1m_last": {}}
    import requests
    t0 = int(datetime.combine(today, datetime.min.time()).timestamp())
    sv, ss = common.session(cfg, "vietcap"), common.session(cfg, "ssi")
    for sym in SAMPLE:
        try:
            rows, _ = vietcap.fetch_range(sv, cfg, sym, today, today)
            r = None  # the first row of today, if any
            for x in rows:
                if str(x.get("tradingDate", ""))[:10] == f"{today}":
                    r = x
                    break
            if r:
                vc_row = {}
                for k, v in FIELDS_VC.items():
                    vc_row[v] = r.get(k)
                out["vietcap"][sym] = vc_row
            else:
                out["vietcap"][sym] = None
        except Exception as e:  # noqa: BLE001 - a probe records every failure
            out["vietcap"][sym] = f"error: {e}"[:200]
        try:
            df = ssi.fetch_range(ss, cfg, sym, today, today)
            df = df[df["tradingDate"] == f"{today:%d/%m/%Y}"]
            if len(df):
                ssi_row = {}
                for k, v in FIELDS_SSI.items():
                    ssi_row[v] = float(df.iloc[-1][k])
                out["ssi"][sym] = ssi_row
            else:
                out["ssi"][sym] = None
        except Exception as e:  # noqa: BLE001
            out["ssi"][sym] = f"error: {e}"[:200]
        for res, key in (("1D", "dnse_1d"), ("1", "dnse_1m_last")):  # DNSE/Entrade chart API (intraday/README.md)
            try:
                j = requests.get("https://services.entrade.com.vn/chart-api/v2/ohlcs/stock",
                                 params={"resolution": res, "symbol": sym, "from": t0, "to": t0 + 86400}, timeout=20).json()
                if j.get("t"):
                    out[key][sym] = {"ts": datetime.fromtimestamp(j["t"][-1]).isoformat(timespec="minutes"),
                                     "close": j["c"][-1] * 1000, "volume": sum(j["v"]) if res == "1" else j["v"][-1]}
                else:
                    out[key][sym] = None
            except Exception as e:  # noqa: BLE001
                out[key][sym] = f"error: {e}"[:200]
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        line = json.dumps(out, ensure_ascii=False, default=str) + "\n"
        f.write(line)
    got = sum(1 for v in out["vietcap"].values() if isinstance(v, dict))
    print(f"{out['at']}: vietcap has today for {got}/{len(SAMPLE)}; ssi rows {sum(1 for v in out['ssi'].values() if isinstance(v, dict))}")


def compare():
    p = lib.prices(10)
    today = p.date.max()
    db = p[p.date == today].set_index("ticker")
    print(f"DB session {today:%Y-%m-%d}")
    for ln in open(LOG):
      s = json.loads(ln)
      for src in ("vietcap", "ssi", "dnse_1d", "dnse_1m_last"):
        same, diff, missing = 0, [], 0
        for sym, v in s.get(src, {}).items():
            if not isinstance(v, dict) or sym not in db.index:
                missing += 1
                continue
            d = db.loc[sym]
            fnet = (v.get("fbuy") or 0) - (v.get("fsell") or 0)
            has_f = "fbuy" in v  # DNSE has no foreign flows: close + volume only
            ok = (abs((v.get("close") or 0) - d.close) < 1 and abs((v.get("volume") or 0) - d.volume) <= 0.01 * d.volume
                  and (not has_f or abs(fnet - d.foreign_net) < 1e6))
            same += ok
            if not ok:
                diff.append(f"{sym}: close {v.get('close')}/{d.close} vol {v.get('volume')}/{d.volume:.0f}"
                            + (f" fnet {fnet / 1e9:.2f}/{d.foreign_net / 1e9:.2f} tỷ" if has_f else f" ts {v.get('ts')}"))
        print(f"{s['at']} {src}: {same}/{len(SAMPLE)} match the DB row, {missing} missing; " + "; ".join(diff[:3]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    compare() if a.compare else snapshot()
