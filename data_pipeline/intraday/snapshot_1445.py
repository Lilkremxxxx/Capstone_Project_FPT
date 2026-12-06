"""Daily intraday snapshot, meant to run ~14:46 Asia/Ho_Chi_Minh (after ATC closes at 14:45).
Writes snapshots/<YYYY-MM-DD>/dnse.parquet (never overwrites: dnse_2.parquet, dnse_3.parquet, ...).
Each row has collected_at = local time the response for that symbol arrived.

Only DNSE answers to a plain client (checked 2026-10-26). Foreign flow, order book and tick-side
sources (SSI iBoard, TCBS, VNDirect, Vietcap, KBS, VPS) all refuse automated requests -> not collected.
"""
import logging, sys
from pathlib import Path
import pandas as pd

from backfill_dnse import URL, Blocked, fetch, symbols, to_frame

HERE = Path(__file__).resolve().parent
TZ = "Asia/Ho_Chi_Minh"
logging.basicConfig(filename=HERE / "snapshot.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("snapshot")


def free_path(folder, stem):
    p, k = folder / f"{stem}.parquet", 2
    while p.exists():
        p, k = folder / f"{stem}_{k}.parquet", k + 1
    return p


def main():
    now = pd.Timestamp.now(tz=TZ)
    if now.weekday() >= 5:
        log.info("weekend %s - skip", now.date())
        return
    day0 = int(now.normalize().timestamp())
    frames, failed = [], []
    for sym, kind in symbols():
        try:
            js = fetch(URL.format(kind=kind, sym=sym, frm=day0, to=int(pd.Timestamp.now(tz=TZ).timestamp())))
        except Blocked as e:
            log.error("DNSE blocked at %s: %s - stopping", sym, e)
            break
        except Exception as e:
            failed.append(sym)
            log.warning("DNSE %s failed: %r", sym, e)
            continue
        df = to_frame(js, sym, kind)
        df["collected_at"] = pd.Timestamp.now(tz=TZ)
        frames.append(df)
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if df.empty:
        log.warning("no bars for %s (holiday? source down?) - nothing written", now.date())
        return
    out_dir = HERE / "snapshots" / now.date().isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    out = free_path(out_dir, "dnse")
    df.to_parquet(out, index=False)
    log.info("wrote %s rows=%d tickers=%d last_ts=%s failed=%s started=%s",
             out.name, len(df), df.ticker.nunique(), df.ts.max(), failed, now)
    log.info("not collected (sources blocked): foreign buy/sell, bid/ask book, tick trades with side")
    print(out, len(df), df.ticker.nunique(), df.ts.max())


if __name__ == "__main__":
    sys.exit(main())
