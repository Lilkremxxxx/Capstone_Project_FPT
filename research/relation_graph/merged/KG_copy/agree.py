"""Đồng thuận hai người chấm (LLM) trên cùng các lô. python KG/agree.py dev A B
Thực thể: theo (id, mã 48). Quan hệ: theo (id, cặp không thứ tự), tên quy về mã nếu có, còn lại chuẩn hoá chữ."""
import json
import re
import sys
import unicodedata

from build_article_entity import OUT

from validate_rel import check


def key(name, tick):
    if tick:
        return tick
    s = unicodedata.normalize("NFC", name).lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"\b(tập đoàn|công ty|ctcp|cổ phần|tnhh|ngân hàng|tmcp|ông|bà|group|quỹ)\b", " ", s)
    return re.sub(r"\W+", " ", s).strip()


def load(kind, suf):
    ent, rel = {}, {}
    for f in sorted((OUT / "rel/out").glob(f"{kind}_*.{suf}.json")):
        n, k, err = check(f.name.split(".")[0], suf)
        assert not err, (f.name, err[:5])
        for o in json.loads(f.read_text()):
            t = {e["name"]: e["ticker"] for e in o["entities"]}
            for e in o["entities"]:
                if e["ticker"]:
                    ent[(o["id"], e["ticker"])] = e["role"]
            for r in o["relations"]:
                a, b = key(r["a"], t[r["a"]]), key(r["b"], t[r["b"]])
                if a != b:
                    rel.setdefault((o["id"], *sorted((a, b))), []).append((r, t[r["a"]] and t[r["b"]], a < b))
    return ent, rel


def f1(x, y):
    return 2 * len(x & y) / max(1, len(x) + len(y))


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ls = {a for a, _ in pairs} | {b for _, b in pairs}
    pe = sum((sum(a == l for a, _ in pairs) / n) * (sum(b == l for _, b in pairs) / n) for l in ls)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main(kind, s1, s2):
    (e1, r1), (e2, r2) = load(kind, s1), load(kind, s2)
    print("thực thể 48 mã:", len(e1), len(e2), "F1", round(f1(set(e1), set(e2)), 3))
    c = [(e1[k], e2[k]) for k in e1.keys() & e2.keys()]
    print("vai trò (khớp thực thể): %d, trùng %.3f, kappa %.3f" % (len(c), *kappa(c)))
    print("quan hệ mọi loại:", len(r1), len(r2), "F1", round(f1(set(r1), set(r2)), 3))
    u1, u2 = {k for k, v in r1.items() if any(x[1] for x in v)}, {k for k, v in r2.items() if any(x[1] for x in v)}
    print("quan hệ trong 48 mã:", len(u1), len(u2), "chung", len(u1 & u2), "F1", round(f1(u1, u2), 3))
    m = r1.keys() & r2.keys()
    for f in ("sign", "status"):
        p = [(r1[k][0][0][f], r2[k][0][0][f]) for k in m]
        print(f, "trên", len(p), "cặp chung: trùng %.3f kappa %.3f" % kappa(p))
    flip = {"a->b": "b->a", "b->a": "a->b", "both": "both"}
    d = []
    for k in m:
        dirs = []
        for x in (r1[k][0], r2[k][0]):
            if x[2]:
                dirs.append(x[0]["direction"])
            else:
                dirs.append(flip[x[0]["direction"]])
        d.append(tuple(dirs))
    print("direction trên", len(d), "trùng %.3f kappa %.3f" % kappa(d))
    for tag, r, s in ((s1, r1, set(r1) - set(r2)), (s2, r2, set(r2) - set(r1))):
        print("--- chỉ", tag, len(s))
        for k in sorted(s, key=str)[:25]:
            print("  ", k, "|", r[k][0][0]["mechanism"], "|", r[k][0][0]["sign"])
    print("--- trong 48 mã (hợp)")
    for k in sorted(u1 | u2, key=str):
        print("  ", k, s1 if k in u1 else "-", s2 if k in u2 else "-", "|", (r1.get(k) or r2[k])[0][0]["mechanism"], "|", (r1.get(k) or r2[k])[0][0]["sign"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
