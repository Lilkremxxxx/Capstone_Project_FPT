"""Assert-based sanity check for index_events.csv. Run: python check_events.py"""
import csv, datetime, json, pathlib

HERE = pathlib.Path(__file__).parent
UNIVERSE = set(json.load(open(HERE.parents[2] / "Stock_universe.json", encoding="utf-8"))["symbols_list"])
ACTIONS = {"add", "delete", "weight_change", "reserve", "no_change", "unknown"}
COLS = ["index", "review_period", "announce_date", "announce_time", "first_usable_date", "effective_date", "ticker",
        "in_universe", "action", "estimated_etf_flow", "flow_pub_date", "source_url", "source_type", "verified", "note"]

def day(s):
    return datetime.date.fromisoformat(s) if s else None

rows = list(csv.DictReader(open(HERE / "index_events.csv", encoding="utf-8")))
assert rows and list(rows[0]) == COLS, list(rows[0])
seen, last = set(), None
for i, r in enumerate(rows, 2):  # line number in file
    a, e, f, p = day(r["announce_date"]), day(r["effective_date"]), day(r["first_usable_date"]), [day(x.strip()) for x in r["flow_pub_date"].split("|") if x.strip()]
    assert r["action"] in ACTIONS, (i, r["action"])
    assert r["source_type"] in {"official", "news", "broker"}, (i, r["source_type"])
    assert r["verified"] in {"yes", "no"}, (i, r["verified"])
    assert r["verified"] == "no" or r["source_type"] == "official", (i, "verified=yes needs an official source")
    assert a or r["action"] == "unknown", (i, "announce_date required unless action=unknown")
    assert r["action"] in ("unknown", "no_change") or r["ticker"], (i, "ticker required")
    assert not (a and e) or e >= a, (i, "effective_date before announce_date", a, e)
    assert not a or (f and f >= a), (i, "first_usable_date missing or before announce_date")
    if r["announce_time"]:
        datetime.time.fromisoformat(r["announce_time"])
        if r["announce_time"] < "14:45":
            assert f == a, (i, "announced before 14:45 should be usable the same day")
    if f and a and f > a:
        assert f.weekday() < 5, (i, "first_usable_date on a weekend")
    if p:  # one publication date per estimate, joined with " | " when several estimates exist
        assert r["estimated_etf_flow"], (i, "flow_pub_date without a flow")
    assert r["in_universe"] == ("yes" if r["ticker"] in UNIVERSE else "no"), (i, r["ticker"], r["in_universe"])
    assert r["source_url"].startswith("http") or r["action"] == "unknown", (i, r["source_url"])
    key = (r["index"], r["review_period"], r["ticker"], r["action"], r["announce_date"], r["source_type"], r["estimated_etf_flow"])
    assert key not in seen, (i, "duplicate row", key)
    seen.add(key)
    if a:  # sorted by announce_date, rows without a date at the end
        assert last is None or a >= last, (i, "not sorted by announce_date")
        last = a
    else:
        last = datetime.date.max

# coverage: every required index x period has a result row (add/delete/no_change) or an 'unknown' row without ticker
QS = [f"{y}Q{q}" for y in range(2020, 2027) for q in range(1, 5)]
EXPECTED = {"VN30": [f"{y}H{h}" for y in range(2020, 2027) for h in (1, 2)],
            **{i: QS for i in ("VNDiamond", "VNFinLead", "VNFinSelect")},
            **{i: QS[:-1] for i in ("FTSE Vietnam", "FTSE Vietnam 30", "MarketVector Vietnam Local")}}
covered = {(r["index"], r["review_period"]) for r in rows
           if r["action"] in ("add", "delete", "no_change") or (r["action"] == "unknown" and not r["ticker"])}
missing = [(i, p) for i, ps in EXPECTED.items() for p in ps if (i, p) not in covered]
assert not missing, ("index x period without result or unknown row", missing)

print(f"OK: {len(rows)} rows, {sum(r['in_universe'] == 'yes' for r in rows)} touch the universe, "
      f"{sum(r['action'] == 'unknown' for r in rows)} unknown, {sum(r['verified'] == 'no' for r in rows)} unverified")
