"""Fetch Vietcap IQ quarterly statements (balance sheet, income, cash flow, notes) for the BCTC universe.

Output: BCTC_Done/vietcap_statements_quarterly.parquet, one row per (ticker, year, quarter) with the provider's raw
field codes (bsa*/bsb*, isa*/isb*, cfa*/cfb*, noc*/nob*) in VND and publicDate per section. Labels for the codes are
in BCTC_Process/10_Vietcap_Statements/raw/labels_*.tsv. Responses are cached by URL (collect_provider_publication_dates.fetch).
"""

import argparse
import json
import sys

import pandas as pd
import requests

from collect_provider_publication_dates import ROOT, UA, fetch

URL = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/{ticker}/financial-statement?section={section}"
SECTIONS = ["BALANCE_SHEET", "INCOME_STATEMENT", "CASH_FLOW", "NOTE"]
OUTPUT = ROOT / "BCTC_Done/vietcap_statements_quarterly.parquet"
META = {"ticker", "organCode", "yearReport", "lengthReport", "publicDate", "updateDate", "createDate"}


def rows_from_payload(payload, section):
    """(year, 'Qn') -> {field: value, '<section>_public_date': date}; lengthReport 5 is the annual row."""
    out = {}
    for q in payload.get("data", {}).get("quarters", []):
        if q.get("lengthReport") not in (1, 2, 3, 4):
            continue
        row = {k: v for k, v in q.items() if k not in META and isinstance(v, (int, float))}
        row[f"{section.lower()}_public_date"] = (q.get("publicDate") or "")[:10] or None
        out[(int(q["yearReport"]), f"Q{q['lengthReport']}")] = row
    return out


def collect(tickers, delay):
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept": "application/json",
                            "Origin": "https://trading.vietcap.com.vn", "Referer": "https://trading.vietcap.com.vn/"})
    records = []
    for n, ticker in enumerate(tickers, 1):
        merged = {}
        for section in SECTIONS:
            payload = json.loads(fetch(session, URL.format(ticker=ticker, section=section), delay))
            for key, row in rows_from_payload(payload, section).items():
                merged.setdefault(key, {}).update(row)
        records += [{"ticker": ticker, "year": y, "quarter": q, **row} for (y, q), row in merged.items()]
        print(f"[{n}/{len(tickers)}] {ticker}: {len(merged)} quarters", flush=True)
    return pd.DataFrame(records)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--tickers", nargs="*")
    parser.add_argument("--delay", type=float, default=0.6)
    args = parser.parse_args(argv)
    tickers = args.tickers or sorted(pd.read_parquet(ROOT / "BCTC_Done/bctc_multimodal_dataset.parquet",
                                                     columns=["ticker"]).ticker.unique())
    df = collect(tickers, args.delay)
    if df.duplicated(["ticker", "year", "quarter"]).any():
        raise ValueError("Duplicate (ticker, year, quarter) rows.")
    df.to_parquet(OUTPUT, index=False)
    print(f"Wrote {OUTPUT}: {df.shape}")


if __name__ == "__main__":
    main()
