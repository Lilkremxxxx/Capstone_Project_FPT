"""Build HOSE official index events (2022-01 .. 2026-10) from HOSE API dumps in ../raw_hose/."""
import json, re, html, sys, glob, csv, datetime, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_pdf import parse, RAW
import os
TS = lambda d: datetime.datetime.fromtimestamp(d, datetime.timezone.utc)  # postedDate = VN wall clock stored as UTC
det = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8"))["data"] for f in glob.glob(RAW + "/detail/*.json")}
files = {}
for line in open(RAW + "/files.tsv", encoding="utf-8"):
    i, u = line.rstrip("\n").split("\t"); files.setdefault(i, u.replace(" ", "%20"))
def src(i): return files.get(str(i), f"https://api.hsx.vn/n/api/v1/1/news/{i}")
def clean(c): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
def dmy(s):
    d, m, y = map(int, s.split("/")); return datetime.date(y, m, d).isoformat()
FALLBACK_EFF = {"2024-04": "2024-05-06", "2024-07": "2024-08-05"}  # from follow-up "áp dụng từ ngày" notices 1688110/1719869
SKIP = {"2391309", "2500742", "2500744"}  # methodology docs, not composition lists
IDX = {"VN30": "VN30", "VN100": "VN100", "VNX50": "VNX50", "VNDIAMOND": "VNDiamond", "VNFINLEAD": "VNFinLead", "VNFINSELECT": "VNFinSelect"}

# 1) review lists
lists = {}  # (index, 'YYYY-MM') -> dict
for f in sorted(glob.glob(RAW + "/txt/*.txt")):
    nid = os.path.basename(f).split("_")[0]
    if nid in SKIP: continue
    d = det[nid]; t = TS(d["postedDate"])
    for sec, tick in parse(f).items():
        base = sec.replace("_RESERVE", "")
        if base not in IDX or not tick: continue
        key = (IDX[base], t.strftime("%Y-%m"))
        cur = lists.get(key)
        if cur and cur["nid"] != nid and cur["t"] <= t: continue  # keep earliest notice of the cycle
        if cur is None or cur["nid"] != nid: cur = lists[key] = {"nid": nid, "t": t, "main": [], "res": []}
        cur["res" if sec.endswith("_RESERVE") else "main"] += tick
def eff_of(nid, ym):
    m = re.findall(r"(?i)(?:hiệu lực|áp dụng)[^0-9]{0,40}(\d{1,2}/\d{1,2}/\d{4})", clean(det[nid]["summary"] or ""))
    return dmy(m[0]) if m else FALLBACK_EFF.get(ym, "")

# 2) ad-hoc changes from notice tables
TGT = re.compile(r"(?i)^(VN30|VN100|VNX ?50|VN ?DIAMOND|VNFIN ?LEAD|VNFIN ?SELECT)$")
adhoc = []
for nid, d in det.items():
    if not re.search(r"(?i)loại|thay thế|thay đổi thành phần|bổ sung", d["title"]): continue
    t = TS(d["postedDate"])
    for tb in re.findall(r"(?is)<table.*?</table>", d["summary"] or ""):
        rows = [[clean(c) for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", tr)] for tr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", tb)]
        rows = [r for r in rows if any(r)]
        if not rows: continue
        hdr = rows[0]; n = len(hdr); role = {}
        for i, h in enumerate(hdr):
            hl = h.lower()
            if "loại bỏ" in hl: role["del"] = i
            elif "thêm" in hl or "thay thế" in hl: role["add"] = i
            elif "hiệu lực" in hl: role["eff"] = i
            elif "trước" in hl: role["wb"] = i
            elif "mới" in hl or "sau" in hl or "giới hạn" in hl: role["wa"] = i
            elif "mã" in hl or hl == "cổ phiếu": role["tk"] = i
            elif "rổ" in hl or "chỉ số" in hl: role["idx"] = i
        prev = [""] * n
        for r in rows[1:]:
            r = prev[:n - len(r)] + r if len(r) < n else r[:n]
            prev = r
            for ix in [x.strip() for x in re.split(r",", r[role.get("idx", 0)]) if x.strip()]:
                ix = re.sub(r"\s+(VN)", r",\1", ix).split(",")[0]
                if not TGT.match(ix): continue
                name = IDX[re.sub(r"\s", "", ix.upper())]
                eff = dmy(re.search(r"\d{1,2}/\d{1,2}/\d{4}", r[role["eff"]]).group()) if "eff" in role and re.search(r"\d{1,2}/\d{1,2}/\d{4}", r[role["eff"]]) else ""
                if "del" in role or "add" in role:
                    for act in ("del", "add"):
                        if act in role:
                            for tk in re.findall(r"\b([A-Z][A-Z0-9]{2})\s*\(", r[role[act]]):
                                adhoc.append(dict(index=name, t=t, nid=nid, eff=eff, ticker=tk, action="delete" if act == "del" else "add", note="ad-hoc replacement: " + d["title"][:90]))
                elif "wb" in role and "wa" in role and re.fullmatch(r"[A-Z][A-Z0-9]{2}", r[role.get("tk", 1)] or ""):
                    adhoc.append(dict(index=name, t=t, nid=nid, eff="", ticker=r[role.get("tk", 1)], action="weight_change", note=f"cap limit {r[role['wb']] or 'n/a'} -> {r[role['wa']]} after ad-hoc change"))
# weight rows inherit effective date of the same notice
for a in adhoc:
    if not a["eff"]:
        a["eff"] = next((b["eff"] for b in adhoc if b["nid"] == a["nid"] and b["eff"]), "")

# 3) diff consecutive reviews
def period(name, ym):
    y, m = ym.split("-"); q = (int(m) - 1) // 3 + 1
    if name in ("VN30", "VN100") and m in ("01", "07"): return f"{y}H{1 if m == '01' else 2}"
    return f"{y}Q{q}"
rows = []
def row(name, per, t, eff, tk, act, nid, note, verified="yes"):
    rows.append(dict(index=name, review_period=per, announce_date=t.date().isoformat(), announce_time=t.strftime("%H:%M"),
                     effective_date=eff, ticker=tk, action=act, estimated_etf_flow="", flow_pub_date="",
                     source_url=src(nid), source_type="official", verified=verified, note=note))
for name in IDX.values():
    keys = sorted(k for k in lists if k[0] == name)
    prev = None
    for k in keys:
        L = lists[k]; ym = k[1]; eff = eff_of(L["nid"], ym); per = period(name, ym)
        assert len(set(L["main"])) == len(L["main"]), (k, L["main"])
        if prev is None:
            row(name, per, L["t"], eff, "", "unknown", L["nid"], "first list in HOSE API; no earlier list to diff against (see news rows)", "no")
        else:
            base = set(prev["main"])
            for a in adhoc:
                if a["index"] == name and prev["t"] < a["t"] < L["t"]:
                    if a["action"] == "add": base.add(a["ticker"])
                    if a["action"] == "delete": base.discard(a["ticker"])
            cur = set(L["main"])
            gap = name not in ("VN30", "VN100") and (L["t"] - prev["t"]).days > 120  # a quarterly list is missing from the HOSE API (e.g. VNFinSelect Apr-2025)
            gapnote = "; previous quarterly list missing in HOSE API, change may belong to the skipped review - dated at this later list (conservative for leakage)" if gap else ""
            for tk in sorted(cur - base): row(name, per, L["t"], eff, tk, "add", L["nid"], f"diff of HOSE lists {prev['t']:%Y-%m} -> {ym}" + gapnote)
            for tk in sorted(base - cur): row(name, per, L["t"], eff, tk, "delete", L["nid"], f"diff of HOSE lists {prev['t']:%Y-%m} -> {ym}" + gapnote)
            if not (cur - base) and not (base - cur):
                row(name, per, L["t"], eff, "", "no_change", L["nid"], f"composition unchanged vs {prev['t']:%Y-%m} list")
        if name == "VN30":
            for i, tk in enumerate(L["res"], 1): row(name, per, L["t"], eff, tk, "reserve", L["nid"], f"VN30 reserve list rank {i}")
        prev = L
for a in adhoc:
    row(a["index"], "adhoc-" + a["t"].strftime("%Y-%m"), a["t"], a["eff"], a["ticker"], a["action"], a["nid"], a["note"])
w = csv.DictWriter(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hose_rows.csv"), "w", encoding="utf-8", newline=""), fieldnames=list(rows[0]))
w.writeheader(); w.writerows(rows)
import collections
print(len(rows), collections.Counter((r["index"], r["action"]) for r in rows))
for k in sorted(lists): print(k, lists[k]["nid"], len(lists[k]["main"]), len(lists[k]["res"]), eff_of(lists[k]["nid"], k[1]))
