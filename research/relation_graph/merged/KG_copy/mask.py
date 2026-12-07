"""§47c: che tên để kiểm LLM dùng ký ức. python KG/mask.py make | check <lô> <hậu tố>"""
import json
import random
import re
import sys

import make_requests as M
import validate_v2 as V
from build_article_entity import OUT, alias_map

U = V.U
rng = random.Random(47)
codes = [f"MÃ{i:02d}" for i in range(1, 49)]
rng.shuffle(codes)
CODE = dict(zip(U, codes))
A = {k: CODE[v] for k, v in alias_map(U).items() if v} | {"GAS": CODE["GAS"]}
for _n, _c in list(A.items()):
    _s = re.sub(r"^(Công ty Cổ phần|Công ty cổ phần|Tổng Công ty|Tổng công ty|Tập đoàn|Ngân hàng TMCP|CTCP|Cổ phần)\s+", "", _n)
    _s = re.sub(r"^(Cổ phần|Tập đoàn|Đầu tư)\s+", "", _s)
    if len(_s) > 8 and _s not in A:
        A[_s] = _c
for pre, names in (("NGƯỜI", M.PEOPLE), ("TỔCHỨC", M.ORGS)):
    A |= {x: f"{pre}{i}" for i, x in enumerate(names, 1)}
RX = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, sorted(A, key=len, reverse=True))) + r")(?!\w)")
LO = {k.lower(): v for k, v in A.items() if len(k) > 8}
RXI = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, sorted(LO, key=len, reverse=True))) + r")(?!\w)", re.I)
mask = lambda s: RXI.sub(lambda m: LO[m.group(0).lower()], RX.sub(lambda m: A[m.group(0)], s))
if sys.argv[1] == "make":
    for b in ("c_006", "c_016"):
        q = json.loads((OUT / f"rel/req/{b}.json").read_text())
        (OUT / f"rel/req/m{b}.json").write_text(json.dumps([{**r, "title": mask(r["title"]), "text": mask(r["text"])} for r in q], ensure_ascii=False, indent=0))
        print(b, "mã che:", sum(len(re.findall(r"MÃ\d\d", mask(r["title"] + r["text"]))) for r in q))
    p = (OUT.parent / "prompt_v2.md").read_text()
    (OUT.parent / "prompt_v2_mask.md").write_text(p[:p.index("## 48 mã")] + "## 48 mã (đã che tên)\n" + " · ".join(sorted(CODE.values())) + "\nMỗi mã che là một công ty; `a`, `b` viết đúng mã che (ví dụ MÃ07). NGƯỜIk, TỔCHỨCk là người và tổ chức đã che.\n")
    json.dump(CODE, open(OUT / "mask_key.json", "w"), ensure_ascii=False)
else:
    V.BY.clear()
    V.BY.update({c: [c] for c in CODE.values()})
    V.FIND = lambda t: set(re.findall(r"MÃ\d\d", t))
    n, k, err = V.check(sys.argv[2], sys.argv[3])
    print(n, "mục,", k, "quan hệ,", len(err), "lỗi", *err[:20], sep="\n")
    sys.exit(bool(err))
