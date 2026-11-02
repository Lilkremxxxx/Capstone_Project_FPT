"""
FE-0A: backfill official annual-report publication dates from HOSE disclosures.

Source: HOSE public disclosure API used by www.hsx.vn ("Tin Tổ chức niêm yết"). Each match is checked on
its detail record: exact issuer code, title = "Báo cáo thường niên <fiscal year>", HOSE postedDate.
HOSE's public API only serves disclosures from 2025-05-07 onward, so older reports stay UNVERIFIED.

Checkpointed per ticker under data/esg_v3_1/backfill_state/hose/<TICKER>.json (resume = skip cached tickers).
Run:  python -m src.pit.publication_backfill
"""
import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = ROOT / "data" / "esg_v3_1" / "backfill_state" / "hose"
API = "https://api.hsx.vn/n/api/v1/1/news"
HEADERS = {"User-Agent": "Mozilla/5.0", "Origin": "https://www.hsx.vn", "Referer": "https://www.hsx.vn/"}
VN_TZ = timezone(timedelta(hours=7))

AR_TITLE = re.compile(r"báo cáo thường niên", re.IGNORECASE)
NOT_AR = re.compile(r"đhđcđ|đhcđ|đkcc|đại hội|tài chính|bền vững|quản trị|giải trình|nghị quyết|biên bản|thông báo|tổ chức", re.IGNORECASE)
REVISION = re.compile(r"bổ sung|điều chỉnh|sửa đổi|thay thế|cập nhật|đính chính|cải chính", re.IGNORECASE)
ENGLISH = re.compile(r"tiếng anh|english", re.IGNORECASE)
YEAR = re.compile(r"(20\d{2})(?:\s*[-–/]\s*(20\d{2}))?")


def _get(url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    for attempt in range(3):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


def fetch_ticker(ticker: str, page_size: int = 50) -> Dict[str, Any]:
    """All listed-company disclosures whose title mentions the ticker, plus details of AR candidates."""
    items: List[Dict[str, Any]] = []
    page = 1
    while True:
        data = _get(f"{API}/cate", {"pageIndex": page, "pageSize": page_size,
                                    "aliasCate": "tin-tuc/tin-to-chuc-niem-yet", "title": ticker})["data"]
        items += data["list"]
        if page >= data["paging"]["totalPages"]:
            break
        page += 1
        time.sleep(0.2)
    details = {}
    for it in items:
        if AR_TITLE.search(it["title"]) and not NOT_AR.search(it["title"]):
            details[str(it["id"])] = _get(f"{API}/{it['id']}")["data"]
            time.sleep(0.2)
    return {"ticker": ticker, "fetched_at": datetime.now(timezone.utc).isoformat(), "n_items": len(items),
            "archive_first_posted": min((i["postedDate"] for i in items), default=None),
            "items": items, "ar_details": details}


def classify(ticker: str, detail: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Map one HOSE disclosure detail to (fiscal_year, kind) or None if it is not this issuer's annual report."""
    title = detail["title"]
    if (detail.get("code") or "").upper() != ticker or not AR_TITLE.search(title) or NOT_AR.search(title):
        return None
    posted = datetime.fromtimestamp(int(detail["postedDate"]), VN_TZ)
    return {
        "news_id": int(detail["id"]),
        "title": title,
        "posted_at_vn": posted.isoformat(),
        "fiscal_year": ssc_fiscal_year(ticker, title),  # same year rules as SSC; None -> ambiguous
        "kind": "REVISION" if REVISION.search(title) else ("ENGLISH" if ENGLISH.search(title) else "ORIGINAL"),
        "source_url": f"{API}/{detail['id']}",
        "related_id": detail.get("relatedId"),
    }


def run(tickers: List[str]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    for t in tickers:
        path = STATE_DIR / f"{t}.json"
        if path.exists():
            continue  # checkpoint: already fetched
        path.write_text(json.dumps(fetch_ticker(t), ensure_ascii=False), encoding="utf-8")
        print(f"{t}: cached")


# Stage 2: the per-issuer endpoint (/news/securities/{relatedId}/1) is NOT limited to the recent archive
# (ACB goes back to 2020-10), unlike the category listing used in stage 1.
ISSUER_DIR = ROOT / "data" / "esg_v3_1" / "backfill_state" / "hose_issuer"


def related_id(ticker: str) -> Optional[int]:
    """Issuer id from a cached stage-1 detail, else from the detail of a cached '<TICKER>:' item."""
    state = json.loads((STATE_DIR / f"{ticker}.json").read_text(encoding="utf-8"))
    for d in state["ar_details"].values():
        if (d.get("code") or "").upper() == ticker and d.get("relatedId"):
            return int(d["relatedId"])
    for it in state["items"]:
        if it["title"].upper().startswith(f"{ticker}:"):
            d = _get(f"{API}/{it['id']}")["data"]
            if (d.get("code") or "").upper() == ticker and d.get("relatedId"):
                return int(d["relatedId"])
    return None


def fetch_issuer(ticker: str, page_size: int = 50) -> Dict[str, Any]:
    rid = related_id(ticker)
    items: List[Dict[str, Any]] = []
    if rid is not None:
        page = 1
        while True:
            data = _get(f"{API}/securities/{rid}/1", {"pageIndex": page, "pageSize": page_size})["data"]
            items += data["list"]
            if page >= data["paging"]["totalPages"]:
                break
            page += 1
            time.sleep(0.2)
    details = {}
    for it in items:
        if AR_TITLE.search(it["title"]) and not NOT_AR.search(it["title"]):
            details[str(it["id"])] = _get(f"{API}/{it['id']}")["data"]
            time.sleep(0.2)
    return {"ticker": ticker, "related_id": rid, "fetched_at": datetime.now(timezone.utc).isoformat(),
            "n_items": len(items), "archive_first_posted": min((i["postedDate"] for i in items), default=None),
            "items": items, "ar_details": details}


def run_issuer(tickers: List[str]) -> None:
    ISSUER_DIR.mkdir(parents=True, exist_ok=True)
    for t in tickers:
        path = ISSUER_DIR / f"{t}.json"
        if not path.exists():  # checkpoint
            path.write_text(json.dumps(fetch_issuer(t), ensure_ascii=False), encoding="utf-8")
            print(f"{t}: issuer archive cached")


def load_candidates(include_issuer: bool = True) -> List[Dict[str, Any]]:
    out, seen = [], set()
    issuer = sorted(ISSUER_DIR.glob("*.json")) if include_issuer else []  # v3.1.1 was built without stage 2
    for path in sorted(STATE_DIR.glob("*.json")) + issuer:
        state = json.loads(path.read_text(encoding="utf-8"))
        for d in state["ar_details"].values():
            c = classify(state["ticker"], d)
            if c and c["news_id"] not in seen:  # same disclosure can appear in both stages
                seen.add(c["news_id"])
                out.append({"ticker": state["ticker"], **c})
    return out


# --- SSC disclosure portal (congbothongtin.ssc.gov.vn) --------------------------------------------
# Rows were captured from the public NewsSearch grid ("Định kỳ khác", report type "Báo cáo thường niên")
# with a scripted browser and checkpointed as JSON. The grid shows the submission date only (no time).
SSC_DIR = ROOT / "data" / "esg_v3_1" / "backfill_state" / "ssc"
SSC_URL = "https://congbothongtin.ssc.gov.vn/faces/NewsSearch"
AR_SUMMARY = re.compile(r"thường niên|thuong nien|annual report|\bbctn\b", re.IGNORECASE)
SSC_REVISION = re.compile(REVISION.pattern + r"|bản thiết kế", re.IGNORECASE)
# Split fiscal years ("2023-2024"): SBT labels by start year, HSG by end year (HSG FY label 2024 = NĐTC
# 2023-2024, signed Jan 2025).
SPLIT_YEAR_LABEL = {"SBT": 0, "HSG": 1}


AR_YEAR = re.compile(r"(?:thường niên|thuong nien|bctn|annual report)\D{0,12}?\b(20\d{2})\b", re.IGNORECASE)
STANDALONE_YEAR = re.compile(r"(?<![\d/])\b(20\d{2})\b(?![\d/-])")


def ssc_fiscal_year(ticker: str, summary: str) -> Optional[int]:
    """Year named right after 'thường niên/BCTN/Annual Report' wins (document numbers like 128/2026-CV and
    date stamps like 20260404 are ignored); split years only count as consecutive pairs."""
    split = [(int(a), int(b)) for a, b in YEAR.findall(summary) if b and int(b) == int(a) + 1]
    if split:
        return split[0][SPLIT_YEAR_LABEL[ticker]] if ticker in SPLIT_YEAR_LABEL else None
    m = AR_YEAR.search(summary)
    if m:
        return int(m.group(1))
    years = {int(y) for y in STANDALONE_YEAR.findall(summary)}
    return years.pop() if len(years) == 1 else None


def load_ssc_rows() -> List[Dict[str, Any]]:
    out = []
    for path in sorted(SSC_DIR.glob("ssc_batch*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data = json.loads(data) if isinstance(data, str) else data
        for ticker, rows in data["tickers"].items():
            for r in rows:
                s = r["summary"]
                if r["report_type"] != "Báo cáo thường niên" or not AR_SUMMARY.search(s):
                    continue  # e.g. ESG / sustainability reports filed under the AR type
                out.append({
                    "ticker": ticker,
                    "fiscal_year": ssc_fiscal_year(ticker, s),
                    "date": datetime.strptime(r["submitted"], "%d/%m/%Y").date(),
                    "title": s,
                    "kind": "REVISION" if SSC_REVISION.search(s) else ("ENGLISH" if ENGLISH.search(s) else "ORIGINAL"),
                    "source": "SSC",
                    "source_url": f"{SSC_URL} (MCK={ticker}, Định kỳ khác, Báo cáo thường niên)",
                })
    return out


def official_events(include_issuer: bool = True) -> List[Dict[str, Any]]:
    """HOSE + SSC annual-report disclosures as one list of dated events."""
    events = load_ssc_rows()
    for c in load_candidates(include_issuer):
        events.append({
            "ticker": c["ticker"], "fiscal_year": c["fiscal_year"],
            "date": datetime.fromisoformat(c["posted_at_vn"]).date(), "title": c["title"], "kind": c["kind"],
            "source": "HOSE", "source_url": c["source_url"],
        })
    return events


def _plausible(stock_id: str, fy: int, d) -> bool:
    from src.features.export_canonical_esg import fiscal_year_end
    end = fiscal_year_end(stock_id, fy)
    if stock_id in SPLIT_YEAR_LABEL and SPLIT_YEAR_LABEL[stock_id] == 1:
        end = end.replace(month=9, day=30)  # HSG fiscal year ends 30/9 of the label year
    return end < d <= end + timedelta(days=550)


def apply_official_dates(registry, calendar, events: Optional[List[Dict[str, Any]]] = None):
    """Returns (verified_registry, ambiguous_events). Never touches ESTIMATED columns.

    Availability date = first official public disclosure (HOSE posting or SSC submission). If a later
    revision of the same report exists, the revision date is used unless the copy we hold is provably the
    first version, because our extracted values may come from the revised document."""
    import pandas as pd
    from src.features.export_canonical_esg import next_session

    events = official_events() if events is None else events
    keys = set(zip(registry["stock_id"], registry["fiscal_year"]))
    by_key: Dict[tuple, List[Dict[str, Any]]] = {}
    ambiguous = []
    for e in events:
        k = (e["ticker"], e["fiscal_year"])
        if e["fiscal_year"] is None:
            ambiguous.append({**e, "reason": "no fiscal year in title"})
        elif k not in keys:
            ambiguous.append({**e, "reason": "ticker-year not in canonical dataset (or title year typo)"})
        elif not _plausible(e["ticker"], e["fiscal_year"], e["date"]):
            ambiguous.append({**e, "reason": "date implausible for the fiscal year"})
        else:
            by_key.setdefault(k, []).append(e)

    rows = []
    for r in registry.to_dict(orient="records"):
        k = (r["stock_id"], int(r["fiscal_year"]))
        evs = sorted(by_key.get(k, []), key=lambda e: (e["date"], e["source"] != "HOSE"))
        # Our PDF cannot have been public before a date printed inside it (e.g. VJC-2024 contains a document
        # dated 10/05/2025 but HOSE posted an AR on 24/04/2025): keep only official events on/after that date.
        doc_lb = r.get("audit_legacy_published_at")
        doc_lb = None if doc_lb is None or pd.isna(doc_lb) else pd.Timestamp(doc_lb).date()
        content_later = bool(evs) and doc_lb is not None and all(e["date"] < doc_lb for e in evs)
        if doc_lb is not None:
            evs = [e for e in evs if e["date"] >= doc_lb]
        base = {**r, "first_publication_at": None, "revision_publication_at": None, "verification_confidence": None,
                "publication_source_type": None, "publication_source_url": None, "notes": None,
                "n_official_events": len(evs)}
        if r["publication_verified"]:
            # previously verified (in-document statement): kept as-is, official events only corroborate
            same = [e for e in evs if e["kind"] != "REVISION" and e["date"] == r["published_at"]]
            base.update(publication_status="VERIFIED_IN_DOCUMENT", publication_source_type="IN_DOCUMENT_AR_DISCLOSURE_STATEMENT",
                        first_publication_at=r["published_at"], verification_confidence="HIGH" if same else "MEDIUM",
                        notes=f"corroborated by {same[0]['source']} {same[0]['date']}" if same else None)
            rows.append(base)
            continue
        originals = [e for e in evs if e["kind"] != "REVISION"]
        revisions = [e for e in evs if e["kind"] == "REVISION"]
        if not evs:
            base.update(publication_status="UNVERIFIED", report_version=r["report_version"],
                        notes="document content dated after every official AR record" if content_later else None)
            rows.append(base)
            continue
        first = (originals or revisions)[0]
        later_revs = [e for e in revisions if e["date"] > first["date"]]
        avail = later_revs[-1] if later_revs else first
        sources = sorted({e["source"] for e in originals})
        agree = len(sources) > 1 and max(abs((e["date"] - first["date"]).days) for e in originals) <= 3
        status = ("REVISION" if later_revs or not originals else
                  "VERIFIED_OFFICIAL_EXCHANGE" if first["source"] == "HOSE" else "VERIFIED_OFFICIAL_REGULATOR")
        base.update(
            publication_verified=True, publication_status=status, published_at=avail["date"],
            publication_precision="DAY", publication_source=avail["source"],
            publication_source_type="HOSE_DISCLOSURE" if avail["source"] == "HOSE" else "SSC_DISCLOSURE_PORTAL",
            publication_source_url=avail["source_url"], publication_evidence=avail["title"],
            first_publication_at=first["date"], revision_publication_at=later_revs[-1]["date"] if later_revs else None,
            report_version=f"v{1 + len(later_revs)}", effective_session=next_session(calendar, avail["date"]),
            verification_confidence="HIGH" if agree else "MEDIUM",
            notes=("availability uses latest revision; first version " + str(first["date"])) if later_revs else
                  ("HOSE+SSC agree" if agree else f"single official source ({first['source']})"),
        )
        rows.append(base)
    out = pd.DataFrame(rows)
    return out, ambiguous


def backfill_state_hashes() -> Dict[str, str]:
    import hashlib
    files = sorted(STATE_DIR.glob("*.json")) + sorted(ISSUER_DIR.glob("*.json")) + sorted(SSC_DIR.glob("ssc_batch*.json"))
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def assemble(out_path: Optional[Path] = None):
    """Writes data/esg_v3_1/report_registry_verified.parquet (+ ambiguous events JSON). Current registry untouched."""
    import pandas as pd
    from src.features.export_canonical_esg import OUT_DIR, _connect, _query_df

    conn = _connect()
    try:
        calendar = sorted(_query_df(conn, "SELECT DISTINCT date FROM finstar.ohlcv_daily")["date"].tolist())
    finally:
        conn.close()
    registry = pd.read_parquet(OUT_DIR / "report_registry.parquet")
    verified, ambiguous = apply_official_dates(registry, calendar)
    out_path = out_path or OUT_DIR / "report_registry_verified.parquet"
    verified.to_parquet(out_path, index=False)
    (OUT_DIR / "backfill_state" / "ambiguous_events.json").write_text(
        json.dumps(ambiguous, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(verified["publication_status"].value_counts().to_dict(), "ambiguous events:", len(ambiguous))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["assemble"]:
        assemble()
    elif sys.argv[1:] == ["issuer"]:
        run_issuer(json.loads((ROOT / "Universe.json").read_text(encoding="utf-8"))["symbols_list"])
    else:
        universe = json.loads((ROOT / "Universe.json").read_text(encoding="utf-8"))
        run(universe["symbols_list"])
