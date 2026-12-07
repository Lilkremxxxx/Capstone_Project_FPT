"""Source 1: financial-statement notes (OCR markdown) -> subsidiary / associate / other-investment / related-party edges.

Per filing we parse markdown tables:
  * ownership tables (header has tỷ lệ / lợi ích / biểu quyết / góp vốn) under a 'công ty con' or 'liên kết/liên doanh'
    heading -> one observation (reporter, company, class, interest %, voting %, page)
  * 'đầu tư góp vốn vào đơn vị khác' tables -> invests_in observations (carrying amount)
  * related-party tables (a cell like 'Công ty mẹ', 'Công ty liên kết', 'Cùng tập đoàn') -> related_party observations
  * sentence 'X là công ty mẹ của Công ty' -> parent observation
Observations are then folded into PIT edges: one row per contiguous run of filings (value split when interest moves
> 1pp); valid_from = available_at of the first filing in the run, valid_to = available_at of the first later filing
of that reporter in which the class was parsed but the pair was absent (or its value changed).
"""
import re
from collections import defaultdict

import pandas as pd

from common import FILINGS, FULL_TEXT, core_name, entity_id

PCT = re.compile(r"^\(?(\d{1,3}(?:,\d+)?|\d{1,3}\.\d{1,2})\s*%?\)?$")
PCT_DOT = re.compile(r"^(\d{1,3}\.\d+)\s*%$")
OWN_HDR = re.compile(r"tỷ lệ (lợi ích|biểu quyết|sở hữu|góp vốn|nắm giữ|vốn)|lợi ích kinh tế|lợi ích của tập đoàn|biểu quyết|góp vốn|sở hữu \(%\)|% sở hữu|quyền sở hữu", re.I)
NUM_HEAD = re.compile(r"^#*\s*(\d+(\.\d+)*\.?|[IVX]+\.|[A-Z]\.)\s+\S")
COMPANY_HINT = re.compile(r"công ty|ctcp|ngân hàng|tập đoàn|tổng công ty|ltd|limited|holdings|inc\b|jsc|corporation|pte|"
                          r"company|quỹ|bảo hiểm|chứng khoán|group|gmbh|llc", re.I)
REL_LABEL = re.compile(r"^(công ty mẹ|công ty liên (kết|doanh)|công ty con|cùng tập đoàn|công ty cùng tập đoàn|"
                       r"cùng chủ sở hữu|cổ đông lớn|cổ đông|bên liên quan|công ty trong cùng tập đoàn|"
                       r"công ty có cùng|công ty thuộc tập đoàn|đơn vị trong tập đoàn|công ty con của công ty mẹ)", re.I)
CO_NAME = re.compile(r"^(công ty|cty|ctcp|tổng công ty|tập đoàn|ngân hàng tmcp|ngân hàng thương mại)|"
                     r"(ltd\.?|limited|holdings?|inc\.?|jsc|corporation|corp\.?|pte\.? ltd\.?|gmbh|llc|group)$", re.I)
TOTAL = re.compile(r"^(tổng|cộng|các công ty|các khoản|khác|số dư|giá trị)", re.I)
PAGE = re.compile(r"^##\s*TRANG\s+(\d+)")
N_SUBS = re.compile(r"(\d{1,4})\s+công ty con", re.I)


def classify(line):
    """Return 'sub' | 'assoc' | 'other' | None for a heading / text line; None means 'no information'."""
    l = line.lower()
    if re.search(r"(đầu tư|góp vốn) (góp vốn )?vào (các )?đơn vị khác|đầu tư dài hạn khác", l):
        return "other"
    if "và các công ty con" in l and len(l) < 160:      # page header boilerplate: '<Company> VÀ CÁC CÔNG TY CON'
        return None
    hits = [(m.start(), "assoc") for m in re.finditer(r"liên kết|liên doanh", l)]
    hits += [(m.start(), "sub") for m in re.finditer(r"công ty con", l) if "thanh lý công ty con" not in l]
    return max(hits)[1] if hits else None


def pct_val(cell):
    c = cell.replace("*", "").strip()
    m = PCT.match(c) or PCT_DOT.match(c)
    if not m:
        return None
    v = float(m.group(1).replace(",", "."))
    return v if 0 < v <= 100 else None


def amount_val(cell):
    c = cell.replace("*", "").strip()
    if not re.match(r"^\(?\d{1,3}(\.\d{3})+\)?$|^\d+$", c):
        return None
    return float(c.strip("()").replace(".", ""))


def row_pcts(r):
    """Percent values of a row, ignoring an STT counter in the first cell."""
    return [pct_val(c) for k, c in enumerate(r)
            if pct_val(c) is not None and not (k == 0 and re.fullmatch(r"\d+", c.strip()))]


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def name_of(row):
    for c in row:
        c2 = re.sub(r"^[-–•*\s]+|\*+", "", c).strip()
        if len(c2) >= 4 and re.search(r"[A-Za-zÀ-ỹ]{3}", c2) and pct_val(c2) is None and not re.match(r"^\d", c2):
            return c2
    return None


def parse_file(path):
    """Yield observation dicts from one OCR markdown file."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    ctx, ctx_line, page, i, obs, last_own = None, 0, None, 0, [], None
    n_subs_stated = None
    while i < len(lines):
        ln = lines[i]
        m = PAGE.match(ln.strip())
        if m:
            page = int(m.group(1))
        if not ln.lstrip().startswith("|"):
            s = ln.strip()
            if s and n_subs_stated is None:
                m2 = N_SUBS.search(s)
                if m2 and re.search(r"tại ngày|có \d+ công ty con|^- ?\**\d+ công ty con", s, re.I):
                    n_subs_stated = int(m2.group(1))
            pm = re.match(r"^\**(.{4,120}?)\s+là công ty mẹ (của|trực tiếp của)", s, re.I)
            if pm:
                obs.append(dict(cls="parent", name=pm.group(1), page=page, quote=s[:160]))
            c = classify(s) if s and len(s) < 150 else None       # headings / labels only, not paragraphs
            heading = s.startswith("#") and NUM_HEAD.match(s.lstrip("#").strip()) or NUM_HEAD.match(s)
            if c:
                ctx, ctx_line = c, i
            elif heading:
                ctx = "invest" if re.search(r"đầu tư tài chính|đầu tư dài hạn", s, re.I) else None
            i += 1
            continue
        # ---- a markdown table block
        block = []
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            block.append(cells(lines[i]))
            i += 1
        header = block[0]
        body = [r for r in block[1:] if not all(re.match(r"^:?-+:?$|^$", c) for c in r)]
        hdr_txt = " ".join(header).lower()
        # related-party table
        if re.search(r"mối quan hệ|quan hệ", hdr_txt) or sum(any(REL_LABEL.match(c) for c in r) for r in body) >= 2:
            for r in body:
                for k, c in enumerate(r):
                    if REL_LABEL.match(c) and k > 0:
                        nm = next((x for x in reversed(r[:k]) if x and pct_val(x) is None and amount_val(x) is None
                                   and re.search(r"[A-Za-zÀ-ỹ]{3}", x)), None)
                        if nm and CO_NAME.search(nm.strip("*- ")):
                            obs.append(dict(cls="related", name=nm.strip("*- "), label=c, page=page))
                        break
            continue
        own_hdr = bool(OWN_HDR.search(hdr_txt))
        if ctx == "other" and not own_hdr:            # e.g. VIC 16.2: name + carrying amount, no %
            if i - ctx_line > 80:                       # only the table(s) right under that heading
                continue
            for r in body:
                nm = name_of(r)
                amt = next((amount_val(c) for c in r if amount_val(c) is not None), None)
                known = nm and not (entity_id(nm) or "co:").startswith("co:") or entity_id(nm or "x") == "co:vinspeed"
                if nm and (CO_NAME.search(nm.strip("*- ")) or known) and amt:     # short names: tickers/VinSpeed
                    obs.append(dict(cls="other", name=nm, value=None, amount=amt, page=page))
            continue
        rows_with_pct = [r for r in body if row_pcts(r)]
        cont = (not own_hdr and last_own is not None and ctx in ("sub", "assoc") and body
                and len(rows_with_pct) >= max(1, len(body) // 2))
        near = last_own is not None and i - last_own[2] < 200
        if not (own_hdr or cont):
            continue
        # class of the table: the heading above it; with no heading in reach, continue a nearby ownership table,
        # treat cost/share-count tables as investments (split by %), else it is the subsidiary appendix
        # ('Phụ lục 1' page whose title OCR lost).
        if ctx in ("sub", "assoc", "other", "invest"):
            cls = ctx
        elif near:
            cls = last_own[0]
        elif re.search(r"giá gốc|số lượng cổ phiếu|giá trị", hdr_txt):
            cls = "invest"
        else:
            cls = "sub"
        if cont:
            labels = last_own[1]
        else:
            labels = []
            for h in header:
                if OWN_HDR.search(h):
                    labels.append(h.lower())
        last_own = (cls, labels, i)
        pending, prev_named = None, None      # OCR row-shift repair: an unnamed row's % belong to the next named row
        for r in body:
            vals = row_pcts(r)
            sec = classify(" ".join(r)) if not vals else None
            if sec in ("sub", "assoc"):
                cls = sec
                continue
            k0 = next((k for k, c in enumerate(r) if k > 0 and pct_val(c) is not None), len(r))
            nm = name_of(r[:k0])                 # the name sits left of the first % cell
            if vals and not nm:
                if prev_named:                 # name wrapped onto its own row just above: attach there
                    nm, prev_named = prev_named, None
                else:
                    pending = vals
                    continue
            elif nm and not vals:
                prev_named = nm if COMPANY_HINT.search(nm) else None
                continue
            if not nm or not vals or TOTAL.match(nm) or not COMPANY_HINT.search(nm):
                continue
            prev_named = None
            shifted = pending is not None
            if shifted:
                vals, pending = pending, vals
            lab = labels + [""] * (len(vals) - len(labels))
            interest = next((v for v, l in zip(vals, lab) if "lợi ích" in l), vals[0])
            voting = next((v for v, l in zip(vals, lab) if "biểu quyết" in l and "lợi ích" not in l), None)
            c2 = cls if cls != "invest" else ("assoc" if interest >= 20 else "other")
            if c2 == "assoc" and interest < 10:  # hand-check: <10% 'associates' were other investments (lost heading)
                c2 = "other"
            obs.append(dict(cls=c2, name=nm, value=interest, voting=voting, page=page, shifted=shifted))
    return obs, n_subs_stated


def filings_table():
    f = pd.read_parquet(FILINGS)
    f["avail"] = f.available_at.dt.tz_convert("Asia/Ho_Chi_Minh").dt.tz_localize(None).dt.normalize()
    f["period_end"] = pd.to_datetime(f.period_end_date)
    return f[["ticker", "year", "quarter", "filing_id", "period_end", "avail", "publication_status"]]


def collect(tickers=None):
    """All observations, one row per (filing, entity, class)."""
    fil = filings_table()
    rows, recall = [], []
    for _, f in fil.iterrows():
        if tickers and f.ticker not in tickers:
            continue
        p = FULL_TEXT / f.ticker / f"{f.ticker}_output/full_text/{f.ticker.lower()}_{f.quarter.lower()}_{f.year}_full_text.md"
        if not p.exists():
            continue
        obs, n_stated = parse_file(p)
        n_sub = len({entity_id(o["name"]) for o in obs if o["cls"] == "sub"})
        recall.append(dict(filing_id=f.filing_id, ticker=f.ticker, n_subs_stated=n_stated, n_subs_parsed=n_sub))
        for o in obs:
            eid = entity_id(o["name"])
            if not eid or eid == f.ticker:
                continue
            rows.append(dict(reporter=f.ticker, filing_id=f.filing_id, period_end=f.period_end, avail=f.avail,
                             file=p.name, eid=eid, raw_name=o["name"], **{k: v for k, v in o.items() if k != "name"}))
    obs = pd.DataFrame(rows)
    # a related-party row labelled 'Công ty mẹ' is also a parent statement
    par = obs[(obs.cls == "related") & obs.label.fillna("").str.match(r"(?i)công ty mẹ$")]
    obs = pd.concat([obs, par.assign(cls="parent", quote=par.label)], ignore_index=True)
    # one row per (filing, entity, class): keep the first table occurrence
    obs = obs.drop_duplicates(["filing_id", "eid", "cls"], keep="first")
    return obs, pd.DataFrame(recall), fil


REL = {"sub": "subsidiary_of", "assoc": "associate_of", "other": "invests_in", "related": "related_party_txn",
       "parent": "subsidiary_of"}


def completeness(g, seq, stated):
    """filing -> True when its parsed list looks complete: >= 90% of the subsidiary count stated in that same filing,
    else of the previous filing's parsed count (never a later filing, so the flag is known at publication). Only
    complete filings can prove that a name has dropped out; OCR-failed pages ('(Lỗi OCR)') otherwise end dozens of
    true relations at once."""
    cnt = g.groupby("filing_id").eid.nunique().reindex(seq).fillna(0)
    out = {}
    for k, f in enumerate(seq):
        ref = stated.get(f)
        if not ref or ref >= 500:
            ref = cnt.iloc[k - 1] if k > 0 else 0
        out[f] = cnt.iloc[k] >= 0.9 * ref
    return out


def to_edges(obs, fil, recall=None):
    """Fold per-filing observations into PIT interval edges."""
    edges = []
    stated = {} if recall is None else recall.set_index("filing_id").n_subs_stated.dropna().to_dict()
    periods = {t: g.sort_values("period_end").filing_id.tolist() for t, g in fil.groupby("ticker")}
    meta = fil.set_index("filing_id")
    for (rep, cls), g in obs.groupby(["reporter", "cls"]):
        # filings where this class was parsed at all; a parent sentence sits in the always-present 'general info'
        # section, so for it every parsed filing of the reporter counts (its absence ends the relation)
        base = set(obs.filing_id[obs.reporter == rep]) if cls == "parent" else set(g.filing_id)
        seen = [fid for fid in periods[rep] if fid in base]
        complete = completeness(g, seen, stated if cls == "sub" else {})
        if cls == "parent":
            complete = dict.fromkeys(seen, True)
        for eid, ge in g.groupby("eid"):
            byf = ge.set_index("filing_id")
            run = []

            def flush(end_idx):
                if not run:
                    return
                first = byf.loc[run[0]]
                vf, st = meta.loc[run[0], "avail"], meta.loc[run[0], "publication_status"]
                vt = meta.loc[seen[end_idx], "avail"] if end_idx is not None and end_idx < len(seen) else pd.NaT
                vals = [byf.loc[x].get("value") for x in run]
                last = byf.loc[run[-1]]
                val = first.get("value")
                ev = (f"{first.file} p.{first.page}" + (f" ... {last.file} p.{last.page}" if len(run) > 1 else "")
                      + f" | '{first.raw_name}'")
                if cls in ("sub", "assoc") and pd.notna(first.get("voting")):
                    ev += f" | voting {first.voting}%"
                if cls == "related":
                    ev += f" | label '{first.label}'"
                if cls == "parent":
                    ev += f" | quote '{first.quote}'"
                if cls == "other" and pd.notna(first.get("amount")):
                    ev += f" | carrying amount {first.amount:,.0f} (table unit, usually VND m)"
                if any(byf.loc[x].get("shifted") == True for x in run):
                    ev += " | OCR row-shift repaired"
                if len(run) > 1 and cls in ("sub", "assoc"):
                    ev += f" | range {min(vals)}-{max(vals)}% over {len(run)} filings"
                pit = pd.notna(vf)
                if not pit:
                    vf = first.period_end
                    ev += " | NO publication date: valid_from = period_end placeholder"
                src, dst = (eid, rep) if cls in ("sub", "assoc") else (rep, eid)    # parent: reporter -> its parent
                edges.append(dict(src=src, dst=dst, rel_type=REL[cls],
                                  source="bctc_related_party" if cls in ("related", "parent") else "bctc_notes",
                                  evidence=ev, valid_from=vf, valid_to=vt,
                                  value=val if cls in ("sub", "assoc", "other") else None,
                                  confidence="extracted", pit_safe=bool(pit)))
                run.clear()

            # PIT ending: a name absent from a complete filing ends at that filing's publication; absent from
            # incomplete ones (OCR-failed pages) it ends at the publication of the 3rd such filing in a row.
            # No look-ahead: neither rule needs a later filing.
            miss = 0
            for k, fid in enumerate(seen):
                if fid in byf.index:
                    v = byf.loc[fid].get("value")
                    if run and cls in ("sub", "assoc") and abs((v or 0) - (byf.loc[run[0]].get("value") or 0)) > 1.0:
                        flush(k)
                    run.append(fid)
                    miss = 0
                elif run:
                    miss += 1
                    if complete[fid] or miss >= 3:
                        flush(k)
                        miss = 0
            if run:
                flush(None)
    return pd.DataFrame(edges)


def names(obs):
    """Entity id -> most frequent raw name + aliases."""
    out = {}
    for eid, g in obs.groupby("eid"):
        vc = g.raw_name.value_counts()
        out[eid] = (vc.index[0], sorted(set(vc.index[:8])))
    return out


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    o, rec, fil = collect(sys.argv[1:] or None)
    print(o.groupby(["reporter", "cls"]).size().unstack(fill_value=0))
    e = to_edges(o, fil)
    print(e.rel_type.value_counts())
    print(rec.head(30).to_string())
