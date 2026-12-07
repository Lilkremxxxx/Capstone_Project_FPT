"""Collect provider publication dates as candidates: Vietcap publicDate and CafeF disclosure feed.

Output: BCTC_Done/provider_publication_dates.jsonl, one row per (filing, source). Never certifies a date;
apply_provider_consensus.py decides what becomes PROVIDER_CONSENSUS.
"""

import argparse
import hashlib
import html as htmllib
import json
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "BCTC_Process/09_Provider_Consensus_Dates/raw"
CAFEF_FEED = ("https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx"
              "?symbol={ticker}&floorID=0&configID=0&PageIndex={page}&PageSize=30&Type=2")
# Same endpoint/headers as crawler.py::fetch_vietcap_financial_statements, which drops publicDate.
VIETCAP_URL = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/{ticker}/financial-statement?section=BALANCE_SHEET"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4}


def vietcap_public_dates(payload):
    """(year, 'Qn') -> publicDate. updateDate is a provider edit time, never a publication date."""
    dates = {}
    for q in payload.get("data", {}).get("quarters", []):
        if q.get("publicDate") and q.get("lengthReport") in (1, 2, 3, 4):
            dates[(int(q["yearReport"]), f"Q{q['lengthReport']}")] = q["publicDate"][:10]
    return dates


def parse_cafef_events(page_html):
    items = []
    for m in re.finditer(r'class="timeTitle">\s*(\d{2})/(\d{2})/(\d{4})[^<]*</span>.*?<a[^>]*href="([^"]+)"[^>]*title="([^"]*)"',
                         page_html, re.S):
        day, month, year, href, title = m.groups()
        url = href if href.startswith("http") else "https://cafef.vn" + href
        items.append({"date": f"{year}-{month}-{day}", "title": htmllib.unescape(title).strip(),
                      "url": url.split("?")[0]})
    return items


def cafef_period(title, ticker):
    """Map an issuer disclosure title to (year, 'Qn'); press articles and other reports return None."""
    text = unicodedata.normalize("NFC", title).strip().lower()
    if not text.startswith(ticker.lower() + ":"):
        return None  # issuer filings are prefixed "TICKER:"; journalist articles are not
    if "bctc" not in text and "báo cáo tài chính" not in text:
        return None
    m = re.search(r"(?:quý|q)\s*(iv|iii|ii|i|[1-4])\s*(?:[/.\-]|năm)\s*(20\d{2})", text)
    if m:
        q = m.group(1)
        return int(m.group(2)), f"Q{ROMAN.get(q, q)}"
    m = re.search(r"(?:6 tháng|sáu tháng|bán niên|giữa niên độ).*?(20\d{2})", text)
    if m:
        return int(m.group(1)), "Q2"
    m = re.search(r"năm\s*(?:tài chính\s*)?(20\d{2})", text)
    if m:
        return int(m.group(1)), "Q4"
    return None


def fetch(session, url, delay):
    """GET with a raw-response cache keyed by URL, so reruns are offline and idempotent."""
    RAW.mkdir(parents=True, exist_ok=True)
    cache = RAW / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".txt")
    if cache.exists():
        return cache.read_text(encoding="utf-8")
    for attempt in range(3):
        try:
            response = session.get(url, timeout=20)
            response.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    time.sleep(delay)
    cache.write_text(response.text, encoding="utf-8")
    return response.text


def cafef_items(session, ticker, delay, oldest="2019-10-01", max_pages=60):
    items = []
    for page in range(1, max_pages + 1):
        batch = parse_cafef_events(fetch(session, CAFEF_FEED.format(ticker=ticker, page=page), delay))
        if not batch:
            break
        items += batch
        if min(i["date"] for i in batch) < oldest:
            break
    return items


def filings_from_manifest(root):
    rows = [json.loads(line) for line in (root / "BCTC_Done/publication_manifest.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    filings = {}
    for row in rows:
        ticker, quarter, year = row["filing_id"].split("_")[:3]
        filings[row["filing_id"]] = (ticker, int(year), quarter)
    return filings


def collect(root=ROOT, tickers=None, delay=0.6):
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept": "application/json, text/html, */*",
                            "Origin": "https://trading.vietcap.com.vn", "Referer": "https://trading.vietcap.com.vn/"})
    filings = filings_from_manifest(root)
    if not tickers:
        wanted_set = set()
        for t, _, _ in filings.values():
            wanted_set.add(t)
    else:
        wanted_set = set(tickers)
    wanted = sorted(wanted_set)
    fetched_at = datetime.now(timezone.utc).isoformat()
    out = []
    for n, ticker in enumerate(wanted, 1):
        vietcap_raw = fetch(session, VIETCAP_URL.format(ticker=ticker), delay)
        vietcap = vietcap_public_dates(json.loads(vietcap_raw))
        events = cafef_items(session, ticker, delay)
        by_period = {}
        for item in events:
            period = cafef_period(item["title"], ticker)
            if period:
                by_period.setdefault(period, []).append(item)
        for filing_id, (t, year, quarter) in sorted(filings.items()):
            if t != ticker:
                continue
            base = {"filing_id": filing_id, "ticker": t, "year": year, "quarter": quarter, "fetched_at": fetched_at}
            date = vietcap.get((year, quarter))
            out.append({**base, "source": "vietcap", "provider_dates": [date] if date else [],
                        "raw_field": "publicDate", "source_url": VIETCAP_URL.format(ticker=ticker),
                        "response_sha256": hashlib.sha256(vietcap_raw.encode()).hexdigest(), "evidence": []})
            hits = sorted(by_period.get((year, quarter), []), key=lambda i: i["date"])
            out.append({**base, "source": "cafef", "provider_dates": [i["date"] for i in hits],
                        "raw_field": "disclosure_feed_timeTitle", "source_url": CAFEF_FEED.format(ticker=t, page=1),
                        "response_sha256": None, "evidence": hits})
        print(f"[{n}/{len(wanted)}] {ticker}: vietcap {len(vietcap)} periods, cafef {len(events)} items / "
              f"{len(by_period)} BCTC periods", flush=True)
    path = root / "BCTC_Done/provider_publication_dates.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    print(json.dumps({"rows": len(out), "tickers": len(wanted), "output": str(path)}), flush=True)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--tickers", nargs="*")
    parser.add_argument("--delay", type=float, default=0.6)
    args = parser.parse_args()
    collect(args.root, args.tickers, args.delay)
