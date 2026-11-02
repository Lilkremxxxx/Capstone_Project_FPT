import json, re, time, urllib.request, urllib.parse, sys
import xml.etree.ElementTree as ET
UA = {"User-Agent": "FinSTAR-report-refcheck/1.0"}
def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception as e:
            err = e; time.sleep(3 + 3 * i)
    return None
txt = open("dossier_phase1.md", encoding="utf8").read()
sec = txt[txt.index("### 2.2 Toàn bộ 48 dòng"):txt.index("## 3. Bản nháp data paper")]
rows = re.split(r"\n#### (\d+)\. ", sec)[1:]
out = {}
extra_arx = {8: "2511.08616", 19: "2602.20859", 20: "2211.14730", 21: "2310.01728", 29: "2306.06031", 30: "2505.21680", 31: "2403.12582", 32: "2401.06139", 37: "2604.19779", 43: "2402.03885"}
for i in range(0, len(rows), 2):
    n, body = int(rows[i]), rows[i + 1]
    chk = body[body.index("**Kiểm"):]
    dois = re.findall(r"10\.\d{4,9}/[^\s,;)]+", chk)
    dois = [d.rstrip(".") for d in dois]
    doi = next((d for d in dois if "ssrn" not in d), None)
    r = {"sheet_title": body.split("\n")[0], "doi": doi}
    if doi:
        b = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        if b:
            m = json.loads(b)["message"]
            r.update(cr_title=(m.get("title") or [""])[0], cr_authors=[(a.get("given", "") + " " + a.get("family", "")).strip() for a in m.get("author", [])],
                     cr_year=(m.get("issued", {}).get("date-parts", [[None]])[0][0]), cr_container=(m.get("container-title") or [""])[0], cr_page=m.get("page"), cr_vol=m.get("volume"), cr_issue=m.get("issue"), cr_article=m.get("article-number"))
        time.sleep(.3)
    if n in extra_arx:
        b = get("http://export.arxiv.org/api/query?id_list=" + extra_arx[n])
        if b:
            ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
            e = ET.fromstring(b).find("a:entry", ns)
            if e is not None:
                r.update(ax_title=" ".join(e.find("a:title", ns).text.split()), ax_authors=[x.find("a:name", ns).text for x in e.findall("a:author", ns)], ax_pub=e.find("a:published", ns).text[:10],
                         ax_comment=(e.find("x:comment", ns).text if e.find("x:comment", ns) is not None else None), ax_ref=(e.find("x:journal_ref", ns).text if e.find("x:journal_ref", ns) is not None else None),
                         ax_abs=" ".join(e.find("a:summary", ns).text.split())[:900])
        time.sleep(3.2)
    out[n] = r
    print(n, r.get("doi"), r.get("cr_title", "")[:50], "|", r.get("ax_title", "")[:50], flush=True)
json.dump(out, open("report/verify/refs48.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
