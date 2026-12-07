"""Kiểm kết quả trích v2. python KG/validate_v2.py <lô> <hậu tố>. Evidence nguyên văn (sau khi gộp khoảng trắng, NFC) và nhắc đủ hai bên."""
import json
import re
import sys
import unicodedata

import pandas as pd

from build_article_entity import OUT, alias_map, finder

norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s or ""))).strip()
U = sorted(pd.read_parquet(OUT / "article_entity.parquet", columns=["ticker", "in_universe"]).query("in_universe").ticker.unique())
AL = alias_map(U)
FIND = finder(U)
BY = {t: [a for a, x in AL.items() if x == t] + [t] for t in U}
TYPES = {"own", "co", "credit", "trade", "coop", "deal", "compete", "legal", "input", "other"}
COMPANY_WORDS = {"tập", "đoàn", "công", "ty", "cổ", "phần", "ngân", "hàng", "tmcp", "ctcp", "tnhh", "mtv", "quỹ", "nhóm", "ông", "bà"}


def named(x, ev):
    if x in BY:
        return x in FIND(ev) or any(re.search(r"(?<!\w)" + re.escape(a) + r"(?!\w)", ev) for a in BY[x])
    if norm(x).lower() in ev.lower():
        return True
    w = [t for t in re.findall(r"\w+", norm(x).lower()) if len(t) > 2 and t not in COMPANY_WORDS]
    return bool(w) and all(t in ev.lower() for t in w[:3])


def check(batch, suf):
    req = {str(r["id"]): r for r in json.loads((OUT / f"rel/req/{batch}.json").read_text())}
    out, err, n = json.loads((OUT / f"rel/out/{batch}.{suf}.json").read_text()), [], 0
    if [str(o["id"]) for o in out] != list(req):
        err.append("id thiếu / sai thứ tự")
    for o in out:
        q = req.get(str(o["id"]), {})
        src = norm(q.get("title")) + " " + norm(q.get("text"))
        home = str(o["id"]).split("_")[0] if re.match(r"^[A-Z0-9]{3}_\d{4}_\d+$", str(o["id"])) else None
        for r in o["rel"]:
            n += 1
            tag = f"{o['id']} {r.get('a')}|{r.get('b')}"
            if r["type"] not in TYPES or r["sign"] not in ("+", "-", "?") or r["status"] not in ("existing", "new", "ended", "planned"):
                err.append(tag + " sai giá trị")
            if r["a"] == r["b"] or not (r["a"] in BY or r["b"] in BY):
                err.append(tag + " hai bên trùng / không bên nào thuộc 48 mã")
            if not home and not (r["a"] in BY and r["b"] in BY) and r["type"] != "input":
                err.append(tag + " tin: cả hai bên phải thuộc 48 mã")
            ev = [norm(e) for e in r["ev"]]
            if not 1 <= len(ev) <= 2 or any(not 15 <= len(e) <= 300 or e not in src for e in ev):
                err.append(tag + " ev không nguyên văn / sai độ dài")
            e = " ".join(ev)
            for x in (r["a"], r["b"]):
                if x != home and not (r["type"] == "input" and x not in BY) and not named(x, e):
                    err.append(tag + f" ev không nhắc {x}")
    return len(out), n, err


if __name__ == "__main__":
    n, k, err = check(sys.argv[1], sys.argv[2])
    print(n, "mục,", k, "quan hệ,", len(err), "lỗi", *err[:40], sep="\n")
    sys.exit(bool(err))
