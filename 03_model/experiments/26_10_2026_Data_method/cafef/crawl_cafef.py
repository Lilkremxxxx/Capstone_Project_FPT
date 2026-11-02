"""Crawl per-ticker daily data from CafeF AJAX endpoints (see ENDPOINTS.md).

One cache file per (endpoint, ticker, calendar-year chunk) holding every page of that chunk:
    raw/<endpoint>/<ticker>_<YYYYMMDD>_<YYYYMMDD>.json  = {"request": {...}, "pages": [raw json, ...]}
Re-running skips chunks already cached (resumable). Failures go to crawl.log.

Usage:
    python crawl_cafef.py                         # all endpoints, all tickers
    python crawl_cafef.py --endpoints PriceHistory ThongKeDL --tickers FPT HPG
"""
import argparse, datetime as dt, json, logging, sys, time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
UNIVERSE = HERE.parents[2] / "Stock_universe.json"
BASE = "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/{}.ashx"
ENDPOINTS = ["GDTuDoanh", "PriceHistory", "ThongKeDL", "GDKhoiNgoai"]
START, END = dt.date(2020, 1, 1), dt.date(2026, 10, 26)
PAGE_SIZE = 30  # server caps PageSize at 30 for 3 endpoints; GDTuDoanh accepts more but 30 is fine everywhere
SLEEP = 1.0
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
           "Referer": "https://cafef.vn/"}

logging.basicConfig(filename=HERE / "crawl.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("cafef")


class Blocked(Exception):
    pass


def rows_of(endpoint, page):
    d = page["Data"]["Data"]
    return (d or {}).get("ListDataTudoanh") or [] if endpoint == "GDTuDoanh" else (d or [])


def date_of(row):
    return dt.datetime.strptime(row.get("Ngay") or row["Date"], "%d/%m/%Y").date()


def year_chunks(start=START, end=END):
    # server silently clips windows longer than ~1 year to the last year -> never ask for more than one calendar year
    for y in range(start.year, end.year + 1):
        yield max(start, dt.date(y, 1, 1)), min(end, dt.date(y, 12, 31))


def fetch_page(sess, endpoint, ticker, s, e, page_idx):
    params = dict(Symbol=ticker, StartDate=s.strftime("%m/%d/%Y"), EndDate=e.strftime("%m/%d/%Y"),
                  PageIndex=page_idx, PageSize=PAGE_SIZE)
    blocked = 0
    for attempt in range(6):
        time.sleep(SLEEP)
        try:
            r = sess.get(BASE.format(endpoint), params=params, headers=HEADERS, timeout=60)
            if r.status_code in (403, 429) or "captcha" in r.text[:2000].lower():
                blocked += 1
                log.warning("BLOCK? %s %s %s p%d status=%s (#%d)", endpoint, ticker, s, page_idx, r.status_code, blocked)
                if blocked >= 3:
                    raise Blocked(f"{endpoint} {ticker} status {r.status_code}")
                time.sleep(60 * blocked)
                continue
            r.raise_for_status()
            j = r.json()
            if not j.get("Success"):
                raise ValueError(f"Success=false: {r.text[:200]}")
            return j
        except Blocked:
            raise
        except Exception as ex:  # network / JSON errors -> backoff and retry
            wait = 2 ** attempt * 3
            log.warning("retry %s %s %s p%d attempt %d: %r (sleep %ss)", endpoint, ticker, s, page_idx, attempt, ex, wait)
            time.sleep(wait)
    raise RuntimeError(f"gave up {endpoint} {ticker} {s} page {page_idx}")


def fetch_chunk(sess, endpoint, ticker, s, e):
    pages, n = [], 0
    for page_idx in range(1, 200):
        j = fetch_page(sess, endpoint, ticker, s, e, page_idx)
        pages.append(j)
        rows = rows_of(endpoint, j)
        n += len(rows)
        total = j["Data"].get("TotalCount") or 0
        if not rows or n >= total:
            break
    rows = [r for p in pages for r in rows_of(endpoint, p)]
    if n != total:
        log.warning("count mismatch %s %s %s: got %d rows, TotalCount %d", endpoint, ticker, s, n, total)
    if rows:
        ds = [date_of(r) for r in rows]
        if min(ds) < s or max(ds) > e:  # wrong date format / clipping would show up here
            raise ValueError(f"{endpoint} {ticker}: returned {min(ds)}..{max(ds)} outside request {s}..{e}")
    return pages, n


def valid_cache(path):
    try:
        j = json.loads(path.read_text(encoding="utf-8"))
        return all(p.get("Success") for p in j["pages"])
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoints", nargs="+", default=ENDPOINTS, choices=ENDPOINTS)
    ap.add_argument("--tickers", nargs="+")
    a = ap.parse_args()
    tickers = a.tickers or json.loads(UNIVERSE.read_text(encoding="utf-8"))["symbols_list"]
    sess = requests.Session()
    t0 = time.time()
    for endpoint in a.endpoints:
        out = HERE / "raw" / endpoint
        out.mkdir(parents=True, exist_ok=True)
        for ticker in tickers:
            for s, e in year_chunks():
                path = out / f"{ticker}_{s:%Y%m%d}_{e:%Y%m%d}.json"
                if path.exists() and valid_cache(path):
                    continue
                try:
                    pages, n = fetch_chunk(sess, endpoint, ticker, s, e)
                except Blocked as ex:
                    log.error("STOP, looks blocked: %s", ex)
                    print("STOP, looks blocked:", ex, file=sys.stderr)
                    sys.exit(2)
                except Exception as ex:
                    log.error("FAIL %s %s %s..%s: %r", endpoint, ticker, s, e, ex)
                    continue
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps({"request": {"endpoint": endpoint, "ticker": ticker, "start": str(s), "end": str(e),
                                                       "fetched_at": dt.datetime.now().isoformat(timespec="seconds")},
                                           "pages": pages}, ensure_ascii=False), encoding="utf-8")
                tmp.replace(path)  # atomic: a killed run never leaves a half-written cache file
                log.info("ok %s %s %s..%s rows=%d pages=%d (%.0fs)", endpoint, ticker, s, e, n, len(pages), time.time() - t0)
            print(f"{endpoint} {ticker} done ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
