"""Kiểm file kết quả trích quan hệ: đúng id, đúng giá trị, evidence khớp nguyên văn. python KG/validate_rel.py <tên lô> <hậu tố>  (mã thoát 1 nếu lỗi)"""
import json
import re
import sys

from build_article_entity import OUT

norm = lambda s: re.sub(r"\s+", " ", s or "").strip()


def check(batch, suf):
    req = {r["id"]: r for r in json.loads((OUT / f"rel/req/{batch}.json").read_text())}
    out, err, nrel = json.loads((OUT / f"rel/out/{batch}.{suf}.json").read_text()), [], 0
    if [o["id"] for o in out] != list(req):
        err.append("id thiếu / sai thứ tự")
    for o in out:
        src = norm(req.get(o["id"], {}).get("title")) + " \n " + norm(req.get(o["id"], {}).get("text"))
        names = {e["name"] for e in o["entities"]}
        tick = {e["name"]: e["ticker"] for e in o["entities"]}
        for e in o["entities"]:
            if e["kind"] not in ("company", "person", "commodity", "regulator", "fund", "other") or e["role"] not in ("subject", "affected", "source", "mention"):
                err.append(f"{o['id']} entity sai giá trị: {e}")
        for r in o["relations"]:
            nrel += 1
            if not {r["a"], r["b"]} <= names or r["a"] == r["b"]:
                err.append(f"{o['id']} a/b không có trong entities: {r['a']} | {r['b']}")
            elif not (tick[r["a"]] or tick[r["b"]]):
                err.append(f"{o['id']} không bên nào thuộc 48 mã: {r['a']} | {r['b']}")
            if r["sign"] not in "+-?" or r["direction"] not in ("a->b", "b->a", "both") or r["status"] not in ("existing", "new", "ended", "planned"):
                err.append(f"{o['id']} quan hệ sai giá trị")
            if not 20 <= len(norm(r["evidence"])) <= 300 or norm(r["evidence"]) not in src:
                err.append(f"{o['id']} evidence không nguyên văn: {r['evidence'][:80]}")
    return len(out), nrel, err


if __name__ == "__main__":
    n, k, err = check(sys.argv[1], sys.argv[2])
    print(n, "mục,", k, "quan hệ,", len(err), "lỗi", *err[:40], sep="\n")
    sys.exit(bool(err))
