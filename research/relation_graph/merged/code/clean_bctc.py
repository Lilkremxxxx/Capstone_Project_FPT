"""Task 1: lọc tên rác OCR trong đồ thị BCTC (graph_build/out) -> merged/edges_clean.parquet, nodes_clean.parquet.

Không ghi đè graph_build/out. Chỉ đụng cạnh nguồn bctc_*; các nguồn khác giữ nguyên.
python merged/code/clean_bctc.py
"""
import itertools
import json
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
M = HERE.parent
GB = M.parent / "graph_build" / "out"

ENUM = re.compile(r"^\s*(\(\s*[0-9]{1,3}\s*\)|\(\s*[a-zđ]\s*\)|[0-9]{1,2}\.|[+\-•*])\s*", re.I)
TAIL = re.compile(r"\s*(\(\s*\)|\(thuyết minh \d+\))\s*$", re.I)
GROUP_TAIL = re.compile(r"\s+và (các )?công ty con( trong tập đoàn)?\s*$", re.I)
JUNK_EXACT = {"công ty con", "công ty con trực tiếp", "công ty liên kết", "công ty liên doanh", "công ty mẹ", "tập đoàn",
              "công ty", "tổng cộng", "cộng", "cổ phiếu quỹ", "bên liên quan"}
JUNK_PREFIX = re.compile(
    r"^(chứng khoán|từ chứng khoán|cổ phiếu quỹ|đầu tư (vào|gián tiếp)|dự phòng|chi phí|chi nộp|cổ tức|phải (trả|thu)|tiền |"
    r"số dư|trái phiếu|nợ |lợi nhuận|phần vốn góp|phản |ảnh hưởng|kinh doanh và đầu tư|góp vốn|tổng cộng|"
    r"bảo hiểm (xã hội|y tế|thất nghiệp)|công ty (con|liên kết|liên doanh)\s+(trực tiếp|gián tiếp|sở hữu|đầu tư))", re.I)
CO = re.compile(r"(công ty|cong ty|ctcp|cty|tnhh|tập đoàn|ngân hàng|bank|quỹ|fund|corp|co\.|ltd|limited|jsc|pte|gmbh|"
                r"\binc\b|llc|plc|group|holding|s\.a\.|b\.v|sdn|bhd|company|hợp tác xã|liên doanh|\bag\b|n\.v|ventures|"
                r"partners|capital|investment|bệnh viện|trường)", re.I)
KEEP_NO_KEYWORD = {"bảo hiểm bảo việt"}  # Tổng Công ty Bảo hiểm Bảo Việt, viết tắt trong bảng
OCR_MERGE = re.compile(r"^tập đoàn vingroup\s*-\s*công ty cp\s+\S", re.I)  # "Tập đoàn Vingroup - Công ty CP Vefac": 2 dòng OCR dính nhau
STATE_PARENTS = {"tập đoàn dầu khí việt nam", "tập đoàn công nghiệp - năng lượng quốc gia việt nam"}


def clean_name(name):
    """-> (tên sạch | None, lý do)."""
    s = str(name)
    if "<br>" in s:  # "Công ty liên kết<br><strong>1. Công ty CP X</strong>": tiêu đề dính tên -> lấy phần tên
        s = re.sub(r"</?strong>", "", s.split("<br>")[-1])
    s = re.sub(r"\s+", " ", ENUM.sub("", s)).strip()
    s = TAIL.sub("", re.split(r",\s*tên gọi trước đây", s)[0]).strip()
    low = s.lower()
    if len(re.findall(r"\b(công ty|ctcp)\b", low)) >= 3 or "các bên liên quan khác" in low:
        return None, "nhiều tên dính nhau"
    if low in JUNK_EXACT:
        return None, "nhãn bảng"
    if JUNK_PREFIX.match(low):
        return None, "tiêu đề/khoản mục bảng"
    if len(s) > 160 and not CO.match(low):
        return None, "quá dài (đoạn văn)"
    if OCR_MERGE.match(low):
        return None, "OCR dính 2 dòng"
    if not CO.search(low) and low not in KEEP_NO_KEYWORD:
        return None, "không giống tên tổ chức"
    return GROUP_TAIL.sub("", s).strip(), "ok"


def bridges(e, U):
    """Cặp mã có chung ít nhất một thực thể ngoài 48 mã qua cạnh BCTC -> {cặp: {thực thể}}."""
    b = e[e.source.str.startswith("bctc")]
    nb = {}
    for s, d in zip(b.src, b.dst):
        if (s in U) != (d in U):
            ent, t = (d, s) if s in U else (s, d)
            nb.setdefault(ent, set()).add(t)
    out = {}
    for ent, ts in nb.items():
        for p in itertools.combinations(sorted(ts), 2):
            out.setdefault(p, set()).add(ent)
    return out


def main():
    e = pd.read_parquet(GB / "edges.parquet")
    n = pd.read_parquet(GB / "nodes.parquet")
    U = set(n[n.in_universe].id)
    name = dict(zip(n.id, n.name))
    bc = e.source.str.startswith("bctc")
    ents = sorted({x for x in set(e[bc].src) | set(e[bc].dst) if x not in U})
    verdict = {x: clean_name(name[x]) for x in ents}
    junk = {x for x, (c, _) in verdict.items() if c is None}

    drop = pd.Series("", index=e.index)
    drop[bc & (e.src.isin(junk) | e.dst.isin(junk))] = "tên rác"
    # cạnh "X là công ty mẹ" (bên liên quan): chỉ giữ khi mẹ là mã trong 48 mã hoặc tập đoàn nhà nước (PVN)
    rp = bc & (e.source == "bctc_related_party") & (e.rel_type == "subsidiary_of") & (drop == "")
    ok_parent = e.dst.isin(U) | e.dst.map(lambda x: (verdict.get(x, ("", ""))[0] or "").lower() in STATE_PARENTS)
    drop[rp & ~ok_parent] = "công ty mẹ (bên liên quan) không kiểm được"
    # FRT: đoạn subsidiary_of FPT Q3/2020-Q4/2020 sai; văn bản gốc đặt FRT trong bảng "Tên công ty liên kết" 46,53%
    frt = bc & (e.src == "FRT") & (e.dst == "FPT") & (e.rel_type == "subsidiary_of") & (e.source == "bctc_notes")
    assert frt.sum() == 1
    drop[frt] = "FRT là công ty liên kết của FPT (kiểm văn bản Q3, Q4/2020)"

    # kiểm: cặp vừa subsidiary_of vừa associate_of trùng thời gian (lỗi tiêu đề bảng giống FRT)
    sa = e[bc & (e.source == "bctc_notes") & e.rel_type.isin(["subsidiary_of", "associate_of"]) & (drop == "")]
    far = pd.Timestamp("2100-01-01")
    over = []
    for (s, d), g in sa.groupby(["src", "dst"]):
        su, asc = g[g.rel_type == "subsidiary_of"], g[g.rel_type == "associate_of"]
        for a in su.itertuples():
            for b in asc.itertuples():
                if a.valid_from < (b.valid_to if pd.notna(b.valid_to) else far) and b.valid_from < (a.valid_to if pd.notna(a.valid_to) else far):
                    over.append({"child": s, "child_name": name.get(s), "parent": d, "sub_from": a.valid_from.date(), "sub_to": a.valid_to,
                                 "sub_value": a.value, "assoc_from": b.valid_from.date(), "assoc_to": b.valid_to, "assoc_value": b.value})
    over = pd.DataFrame(over)

    before, = [bridges(e[bc], U)]
    ec = e[drop == ""].copy()
    after = bridges(ec[ec.source.str.startswith("bctc")], U)
    lost = {p: sorted(name.get(x, x) for x in v) for p, v in before.items() if p not in after}

    nc = n.copy()
    nc["name_raw"] = nc.name
    name_list = []
    for i, nm in zip(nc.id, nc.name):
        if i in verdict and verdict[i][0]:
            name_list.append(verdict[i][0])
        else:
            name_list.append(nm)
    nc["name"] = name_list
    nc = nc[~nc.id.isin(junk)]
    ec.to_parquet(M / "edges_clean.parquet", index=False)
    nc.to_parquet(M / "nodes_clean.parquet", index=False)
    rem = e[drop != ""].assign(reason=drop[drop != ""])
    rj = pd.DataFrame([{"id": x, "name": name[x], "reason": verdict[x][1], "n_edges": int(((e.src == x) | (e.dst == x)).sum())} for x in sorted(junk)])
    rj.to_csv(M / "removed_names.csv", index=False, encoding="utf-8-sig")
    rem.to_csv(M / "removed_edges.csv", index=False, encoding="utf-8-sig")
    over.to_csv(M / "sub_assoc_overlap_check.csv", index=False, encoding="utf-8-sig")
    renamed = sum(1 for x, (c, _) in verdict.items() if c and c != name[x])
    rep = {"bctc_edges_before": int(bc.sum()), "bctc_edges_after": int(ec.source.str.startswith("bctc").sum()),
           "edges_removed": int((drop != "").sum()), "removed_by_reason": rem.reason.value_counts().to_dict(),
           "junk_names": len(junk), "junk_by_reason": rj.reason.value_counts().to_dict(), "names_renamed_kept": renamed,
           "nodes_before": len(n), "nodes_after": len(nc),
           "bctc_bridge_pairs_before": len(before), "bctc_bridge_pairs_after": len(after),
           "bridge_pairs_lost": {"-".join(p): v for p, v in sorted(lost.items())},
           "named_false_bridges_gone": {k: tuple(k.split("-")) not in after for k in ("HSG-ITA", "PVD-VND", "HDB-VIB")},
           "sub_assoc_overlap_after_FRT_fix": len(over)}
    (M / "clean_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False, default=str))
    assert all(rep["named_false_bridges_gone"].values())


if __name__ == "__main__":
    main()
