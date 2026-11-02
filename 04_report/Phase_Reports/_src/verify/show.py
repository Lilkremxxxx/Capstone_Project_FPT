import json
d=json.load(open("refs48.json",encoding="utf8"))
for k,r in d.items():
    t=r.get("cr_title") or r.get("ax_title")
    a=r.get("cr_authors") or r.get("ax_authors") or []
    print(k,"|",t,"|",len(a),", ".join(a[:8]),"|",r.get("cr_year") or r.get("ax_pub"),"|",r.get("cr_container"),"|",r.get("cr_vol"),r.get("cr_issue"),r.get("cr_page"),r.get("cr_article"),"|",r.get("ax_comment"),"|",r.get("ax_ref"))
for k in ("8","31","42"):
    print(k, d[k].get("ax_abs"))
