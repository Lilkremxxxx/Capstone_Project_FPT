"""Merge HOSE official rows (build_hose.py) with web-research rows into ../index_events.csv.
Usage: python merge.py <research_csv> [<research_csv> ...]"""
import csv, datetime, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "index_events.csv"
UNIVERSE = set(json.load(open(HERE.parents[3] / "Stock_universe.json", encoding="utf-8"))["symbols_list"])
COLS = ["index", "review_period", "announce_date", "announce_time", "first_usable_date", "effective_date", "ticker",
        "in_universe", "action", "estimated_etf_flow", "flow_pub_date", "source_url", "source_type", "verified", "note"]
ALIAS = {"VNDIAMOND": "VNDiamond", "VN DIAMOND": "VNDiamond", "VNFINLEAD": "VNFinLead", "VNFIN LEAD": "VNFinLead",
         "VNFINSELECT": "VNFinSelect", "VNX 50": "VNX50"}
CLOSE = "14:45"
AS_OF = "2026-10-26"  # data collection date
HOSE = {"VN30", "VN100", "VNX50", "VNDiamond", "VNFinLead", "VNFinSelect"}  # end of the ATC session on HOSE


def first_usable(date, time):
    """Day a feature may first use the event: same day if announced before 14:45, else next weekday.
    shortcut: weekends only, Vietnamese public holidays ignored - join to the trading calendar downstream for exact days."""
    if not date:
        return ""
    d = datetime.date.fromisoformat(date)
    if time and time < CLOSE:
        return date
    d += datetime.timedelta(days=1)
    while d.weekday() >= 5:
        d += datetime.timedelta(days=1)
    return d.isoformat()


def norm(r):
    r = {k: (r.get(k) or "").strip() for k in COLS}
    r["index"] = ALIAS.get(r["index"].upper(), ALIAS.get(r["index"], r["index"]))
    r["ticker"] = r["ticker"].upper()
    t = re.search(r"\b(\d{1,2}):(\d{2})\b", r["announce_time"])
    if r["announce_time"] and (not t or r["announce_time"] != f"{int(t.group(1)):02d}:{t.group(2)}"):
        r["note"] = (r["note"] + f"; announce_time as found: {r['announce_time']}").strip("; ")
    r["announce_time"] = f"{int(t.group(1)):02d}:{t.group(2)}" if t else ""
    if r["action"] == "unknown" and not r["ticker"] and "NO_CHANGE" in r["note"].upper() and r["announce_date"]:
        r["action"] = "no_change"  # research convention: source states the review changed nothing
    if r["source_type"] not in ("official", "news", "broker"):
        r["source_type"] = "news"
    if r["source_type"] != "official":
        r["verified"] = "no"
    r["verified"] = "yes" if r["verified"] == "yes" else "no"
    return r


rows = [norm(r) for r in csv.DictReader(open(HERE / "hose_rows.csv", encoding="utf-8"))]
official = {(r["index"], r["review_period"], r["ticker"], r["action"]): r for r in rows if r["source_type"] == "official"}
adhoc = {(r["index"], r["ticker"], r["action"]): r for r in rows if r["review_period"].startswith("adhoc-")}
# official dates per scheduled review; research rows of the same review take them (HOSE notice beats news timing)
review_dates = {}
for r in rows:  # prefer a row whose action is known: it means HOSE published a diffable list for that review
    if r["source_type"] == "official" and not r["review_period"].startswith("adhoc-"):
        k = (r["index"], r["review_period"])
        if k not in review_dates or review_dates[k]["action"] == "unknown":
            review_dates[k] = r
for path in sys.argv[1:]:
    for r in map(norm, csv.DictReader(open(path, encoding="utf-8"))):
        key = (r["index"], r["review_period"], r["ticker"], r["action"])
        o = official.get(key) or (adhoc.get((r["index"], r["ticker"], r["action"])) if "adhoc" in r["review_period"].lower() else None)
        rd = review_dates.get((r["index"], r["review_period"]))
        if not o and rd and rd["action"] != "unknown" and r["action"] in ("add", "delete"):
            # HOSE's own list for this review disagrees: keep it as an unconfirmed forecast, dated when it was published
            r["note"] = (f"FORECAST NOT CONFIRMED by HOSE list (forecast {r['action']}); " + r["note"]).strip("; ")
            r["action"] = "unknown"
            r["announce_date"] = r["flow_pub_date"].split(" | ")[0] or r["announce_date"]
            r["announce_time"] = ""
        elif not o and rd and (r["announce_date"], r["announce_time"], r["effective_date"]) != (rd["announce_date"], rd["announce_time"], rd["effective_date"]):
            r["note"] = (r["note"] + f"; dates replaced by HOSE notice (research had announce {r['announce_date']} {r['announce_time']}, effective {r['effective_date']})").strip("; ")
            r["announce_date"], r["announce_time"], r["effective_date"] = rd["announce_date"], rd["announce_time"], rd["effective_date"]
        hose_pending = r["index"] in HOSE and r["review_period"] == "2026Q4"  # HOSE API had no Oct-2026 review notice by AS_OF
        if (r["announce_date"] > AS_OF or hose_pending) and r["action"] != "unknown":
            # result not published yet: the row is only a forecast, known to the market on its publication date
            r["note"] = (f"FORECAST - review not announced as of {AS_OF} (forecast {r['action']}, expected announce {r['announce_date']}); " + r["note"]).strip("; ")
            r["action"], r["announce_time"] = "unknown", ""
            r["announce_date"] = r["flow_pub_date"].split(" | ")[0]
        if o and r["estimated_etf_flow"]:  # broker flow estimate for an event HOSE already published -> attach to that row
            if o["estimated_etf_flow"]:
                o["estimated_etf_flow"] += " | "
                o["flow_pub_date"] += " | "
            o["estimated_etf_flow"] += r["estimated_etf_flow"]
            o["flow_pub_date"] += r["flow_pub_date"]
            o["note"] += f"; flow source: {r['source_url']}"
            continue
        if o:  # same event already covered by the official HOSE list
            continue
        if r["action"] == "weight_change" and not r["ticker"]:
            r["action"] = "no_change"  # research rows used an empty weight_change for "no Vietnamese ticker changed"
        if not r["announce_date"] and r["action"] != "unknown":
            # no official date: use the first public trace (estimate article, else the effective date when ETF trades reveal it)
            # the fund's daily portfolio file shows the new basket by the effective date at the latest
            r["announce_date"] = min(x for x in (r["flow_pub_date"].split(" | ")[0], r["effective_date"]) if x) if (r["flow_pub_date"] or r["effective_date"]) else ""
            r["note"] = (r["note"] + "; no official announce date - announce_date = "
                         + ("estimate publication date" if r["announce_date"] == r["flow_pub_date"].split(" | ")[0] else "effective date (new basket visible in ETF portfolio files)")).strip("; ")
        rows.append(r)

# coverage skeleton: every required index x period gets a row; missing ones become 'unknown'
QS = [f"{y}Q{q}" for y in range(2020, 2027) for q in range(1, 5)]
EXPECTED = {"VN30": [f"{y}H{h}" for y in range(2020, 2027) for h in (1, 2)]}
EXPECTED.update({i: QS for i in ("VNDiamond", "VNFinLead", "VNFinSelect")})  # 2026Q4 = Oct-2026 cycle, not published yet
EXPECTED.update({i: QS[:-1] for i in ("FTSE Vietnam", "FTSE Vietnam 30", "MarketVector Vietnam Local")})  # Dec-2026 is in the future
RESULT = ("add", "delete", "no_change")  # flow-only weight_change / reserve rows do not count as a found review result
present = {(r["index"], r["review_period"]) for r in rows if r["action"] in RESULT or (r["action"] == "unknown" and not r["ticker"])}
for i, periods in EXPECTED.items():
    for p in periods:
        if (i, p) not in present:
            rows.append(norm({"index": i, "review_period": p, "action": "unknown", "source_type": "news", "verified": "no",
                              "note": "no result found in HOSE API or web search as of 2026-10-26"
                              + ("; Oct-2026 HOSE review not published yet (HOSE reorganised index rules 29/09/2026)" if p == "2026Q4" else "")}))

# an 'unknown' placeholder is dropped when real rows exist for the same index x period
have = {(r["index"], r["review_period"]) for r in rows if r["action"] in RESULT}
rows = [r for r in rows if r["action"] != "unknown" or r["ticker"] or (r["index"], r["review_period"]) not in have]
seen, uniq = set(), []
for r in rows:
    r["in_universe"] = "yes" if r["ticker"] in UNIVERSE else "no"
    r["first_usable_date"] = first_usable(r["announce_date"], r["announce_time"])
    if r["flow_pub_date"] and not r["estimated_etf_flow"]:  # research rows sometimes used it for the article date
        r["note"] = (r["note"] + f"; source article date {r['flow_pub_date']}").strip("; ")
        r["flow_pub_date"] = ""
    if r["flow_pub_date"].count("|") != r["estimated_etf_flow"].count("|"):
        r["flow_pub_date"] = ""
    k = (r["index"], r["review_period"], r["ticker"], r["action"], r["announce_date"], r["source_type"], r["estimated_etf_flow"])
    if k not in seen:
        seen.add(k)
        uniq.append(r)
uniq.sort(key=lambda r: (r["announce_date"] or "9999", r["announce_time"], r["index"], r["action"], r["ticker"]))
with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(uniq)
print(f"wrote {len(uniq)} rows -> {OUT}")
