"""Source 6 (snapshot-only, pit_safe=false): Vietcap company profile (shareholders, subsidiaries) and Wikidata.

These only describe 'today', so they are for display and cross-checks, never for a historical snapshot. valid_from is
the fetch date. Responses are cached in raw/ so reruns are offline. Stops on HTTP 403/429.
"""
import datetime as dt
import json
import time

import requests

from common import RAW, TICKERS, entity_id

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
# The GraphQL profile endpoint (trading.vietcap.com.vn/data-mt/graphql) answered {} on 01/12/2026 and the IQ
# subsidiary/affiliate paths 404; only the IQ shareholder path works, so subsidiaries come from BCTC + Wikidata only.
VC_URL = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/{t}/shareholder"
WD_URL = "https://query.wikidata.org/sparql"
WD_NAMES = {"VIC": "Vingroup", "VHM": "Vinhomes", "VRE": "Vincom Retail", "MSN": "Masan Group", "HPG": "Hòa Phát Group",
            "FPT": "FPT Corporation", "VNM": "Vinamilk", "VJC": "VietJet Air", "GAS": "PetroVietnam Gas",
            "PLX": "Petrolimex", "SAB": "Sabeco", "VCB": "Vietcombank", "BID": "BIDV", "CTG": "VietinBank",
            "TCB": "Techcombank", "MBB": "Military Commercial Joint Stock Bank", "VPB": "VPBank", "ACB": "Asia Commercial Bank",
            "STB": "Sacombank", "HDB": "HDBank", "MWG": "Mobile World Investment Corporation", "NVL": "Novaland",
            "PNJ": "Phu Nhuan Jewelry", "SSI": "SSI Securities Corporation", "BVH": "Bao Viet Holdings", "GMD": "Gemadept",
            "HAG": "Hoang Anh Gia Lai", "POW": "PV Power", "PVD": "PV Drilling", "DPM": "PetroVietnam Fertilizer and Chemicals"}


def _get(session, method, url, cache, **kw):
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    r = session.request(method, url, timeout=30, **kw)
    if r.status_code in (403, 429):
        raise PermissionError(f"HTTP {r.status_code} from {url}: stopping")
    r.raise_for_status()
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(r.text, encoding="utf-8")
    time.sleep(1.0)
    return r.json()


def vietcap(today):
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json",
                      "Origin": "https://trading.vietcap.com.vn", "Referer": "https://trading.vietcap.com.vn/"})
    rows, ok = [], 0
    for t in TICKERS:
        url = VC_URL.format(t=t)
        data = _get(s, "GET", url, RAW / "vietcap" / f"{t}_shareholder.json").get("data") or []
        ok += bool(data)
        for sh in data:
            name, pct = sh.get("ownerName"), sh.get("percentage")
            if not name or not pct or pct < 0.05:          # major shareholder = holds >= 5%
                continue
            sid = ("person:" + entity_id(name)[3:]) if sh.get("ownerType") == "INDIVIDUAL" else entity_id(name)
            rows.append(dict(src=sid, dst=t, rel_type="major_shareholder_of", source="vietcap_profile_snapshot",
                             evidence=f"{name} {pct*100:.2f}% ({sh.get('ownerType')}, provider publicDate "
                                      f"{sh.get('publicDate')}); {url} fetched {today}",
                             valid_from=today, valid_to=None, value=round(pct * 100, 2), confidence="extracted",
                             pit_safe=False, _name=name))
    return rows, f"vietcap shareholder endpoint: {ok}/{len(TICKERS)} tickers returned data, {len(rows)} holders >= 5%"


def wikidata(today):
    vals = " ".join(f'"{n}"@en' for n in WD_NAMES.values())
    q = f"""SELECT ?name ?item ?rel ?other ?otherLabel WHERE {{
      VALUES ?name {{ {vals} }} ?item rdfs:label ?name .
      {{ ?item wdt:P355 ?other . BIND("P355" AS ?rel) }} UNION {{ ?item wdt:P749 ?other . BIND("P749" AS ?rel) }}
      UNION {{ ?item wdt:P127 ?other . BIND("P127" AS ?rel) }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "vi,en". }} }}"""
    s = requests.Session()
    s.headers.update({"User-Agent": "FinSTAR-capstone-research/0.1 (student project; polite single query)",
                      "Accept": "application/sparql-results+json"})
    res = _get(s, "GET", WD_URL, RAW / "wikidata" / "query.json", params={"query": q})
    by_name = {v: k for k, v in WD_NAMES.items()}
    rows = []
    for b in res["results"]["bindings"]:
        t, rel = by_name[b["name"]["value"]], b["rel"]["value"]
        other, qid = b.get("otherLabel", {}).get("value"), b["other"]["value"].rsplit("/", 1)[-1]
        oid = entity_id(other) if other and not other.startswith("Q") else f"wd:{qid}"
        ev = f"Wikidata {b['item']['value'].rsplit('/', 1)[-1]} {rel} {qid} '{other}' (query {today}, no start date)"
        src, dst, r = {"P355": (oid, t, "subsidiary_of"), "P749": (t, oid, "subsidiary_of"),
                       "P127": (oid, t, "major_shareholder_of")}[rel]
        rows.append(dict(src=src, dst=dst, rel_type=r, source="wikidata_snapshot", evidence=ev, valid_from=today,
                         valid_to=None, value=None, confidence="extracted", pit_safe=False, _name=other))
    return rows, f"wikidata: {len(rows)} edges from {len({b['item']['value'] for b in res['results']['bindings']})} items"


def build():
    today = dt.date.today().isoformat()
    rows, notes = [], []
    for fn in (vietcap, wikidata):
        try:
            r, n = fn(today)
            rows += r
            notes.append(n)
        except Exception as e:                       # report and move on; these are display-only sources
            notes.append(f"{fn.__name__}: FAILED ({type(e).__name__}: {str(e)[:160]})")
    return rows, notes
