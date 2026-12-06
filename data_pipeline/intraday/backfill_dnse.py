"""Backfill 1-minute bars from DNSE/Entrade (the only free source that still answers, 2026-10-26).
Raw JSON cached in raw/dnse/<SYMBOL>_<run-date>.json (re-run same day = no new requests).
Output: bars_1m_dnse.parquet  (ticker, ts[Asia/Ho_Chi_Minh], open, high, low, close, volume, kind)
"""
import json, sys, time, datetime as dt
from pathlib import Path
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
UNIVERSE = next(p / "Stock_universe.json" for p in HERE.parents if (p / "Stock_universe.json").exists())  # PC1 và minipc sâu khác nhau
RAW = HERE / "raw" / "dnse"
URL = "https://services.entrade.com.vn/chart-api/v2/ohlcs/{kind}?resolution=1&symbol={sym}&from={frm}&to={to}"
INDICES = ["VNINDEX", "VN30"]
DAYS_BACK = 120  # DNSE keeps ~3 months; asking more just returns what exists


class Blocked(Exception):
    pass


def fetch(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, timeout=30)
            if r.status_code in (403, 429):
                raise Blocked(f"{r.status_code} {r.text[:200]}")
            r.raise_for_status()
            return r.json()
        except Blocked:
            raise
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 ** (i + 1))
        finally:
            time.sleep(1)  # ~1 request/second


def symbols():
    stocks = json.loads(UNIVERSE.read_text(encoding="utf-8"))["symbols_list"]
    return [(s, "stock") for s in stocks] + [(s, "index") for s in INDICES]


def to_frame(js, sym, kind):
    if not js.get("t"):
        return pd.DataFrame()
    df = pd.DataFrame({"ts": js["t"], "open": js["o"], "high": js["h"], "low": js["l"],
                       "close": js["c"], "volume": js["v"]})
    df["ts"] = pd.to_datetime(df["ts"], unit="s", utc=True).dt.tz_convert("Asia/Ho_Chi_Minh")
    df.insert(0, "ticker", sym)
    df["kind"] = kind
    return df


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    now = int(time.time())
    frames = []
    for sym, kind in symbols():
        f = RAW / f"{sym}_{today}.json"
        if not f.exists():
            try:
                js = fetch(URL.format(kind=kind, sym=sym, frm=now - 86400 * DAYS_BACK, to=now))
            except Blocked as e:
                print(f"BLOCKED at {sym}: {e} -- stopping", file=sys.stderr)
                break
            f.write_text(json.dumps(js), encoding="utf-8")
            print(sym, len(js.get("t") or []))
    # build tidy file from ALL raw files ever saved (older runs keep days that rolled off the API)
    for f in sorted(RAW.glob("*.json")):
        sym = f.stem.rsplit("_", 1)[0]
        frames.append(to_frame(json.loads(f.read_text(encoding="utf-8")), sym, "index" if sym in INDICES else "stock"))
    df = pd.concat(frames, ignore_index=True)
    # later raw file wins on overlap (sorted by name => by date)
    df = df.drop_duplicates(["ticker", "ts"], keep="last").sort_values(["ticker", "ts"]).reset_index(drop=True)
    df.to_parquet(HERE / "bars_1m_dnse.parquet", index=False)
    print("rows", len(df), "tickers", df.ticker.nunique(), "from", df.ts.min(), "to", df.ts.max())


if __name__ == "__main__":
    main()
