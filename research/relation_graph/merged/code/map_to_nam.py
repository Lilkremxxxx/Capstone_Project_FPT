"""Task 2: cạnh BCTC đã lọc -> schema edge_events của Nam (một dòng = một kỳ BCTC có tên đó; thêm dòng `ended`).

Vì active() của Nam bỏ cạnh có bằng chứng mới nhất cũ hơn 24 tháng, mỗi kỳ BCTC thấy cặp là một dòng `existing`.
`ended` chỉ phát ở cuối hợp các khoảng (x, y, type): đổi % hay đổi con -> liên kết không đóng cạnh.
python merged/code/map_to_nam.py  ->  merged/bctc_edge_events.parquet, merged/map_report.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
M = HERE.parent
sys.path.insert(0, str(M / "KG_copy"))
from agree import key  # noqa: E402  (chuẩn hoá tên ngoài sàn của Nam)
import validate_v2 as V  # noqa: E402

COLS = ["id", "batch", "a", "b", "type", "sign", "status", "mech", "ev", "valid_from", "src", "in_u", "ka", "kb", "x", "y"]
FAR = pd.Timestamp("2262-01-01")
LABEL = {"subsidiary_of": "công ty con", "associate_of": "công ty liên kết", "invests_in": "đầu tư dài hạn"}


def load():
    e = pd.read_parquet(M / "edges_clean.parquet")
    n = pd.read_parquet(M / "nodes_clean.parquet")
    o = pd.read_parquet(M.parent / "graph_build/out/_bctc_obs.parquet")
    return e, n, o


def plan(e):
    """Cạnh BCTC pit_safe -> (loại Nam, mẹ/bên báo cáo, thực thể, tập cls trong obs, nguồn)."""
    b = e[e.source.str.startswith("bctc") & e.pit_safe].copy()
    notes = b.source == "bctc_notes"
    b["reporter"] = b.dst.where(notes, b.src)
    b["eid"] = b.src.where(notes, b.dst)
    b["ntype"] = "own"
    b.loc[b.rel_type == "related_party_txn", "ntype"] = "other"   # bảng bên liên quan: chỉ có nhãn quan hệ, không có số tiền
    small = (b.rel_type == "invests_in") & ~(b.value >= 5)
    b["skip"] = ""
    b.loc[small & b.value.isna(), "skip"] = "invests_in không có %"
    b.loc[small & b.value.notna(), "skip"] = "invests_in < 5%"
    b["src_n"] = b.source.map({"bctc_notes": "bctc_notes", "bctc_related_party": "bctc_rpt"})
    cls_list = []
    for r, s in zip(b.rel_type, b.source):
        if s == "bctc_notes":
            cls_list.append({"subsidiary_of": ("sub",), "associate_of": ("assoc",), "invests_in": ("other", "assoc")}[r])
        elif r == "subsidiary_of":
            cls_list.append(("parent",))
        else:
            cls_list.append(("related",))
    b["cls"] = cls_list
    # chiều của Nam: own a = chủ sở hữu, b = công ty được sở hữu; other a = bên báo cáo
    b["A"] = b.dst.where(b.ntype == "own", b.src)
    b["B"] = b.src.where(b.ntype == "own", b.dst)
    return b


def main():
    e, n, o = load()
    U = set(V.U)
    assert U == set(n[n.in_universe].id), "48 mã của Nam khác 48 mã của tôi"
    name = dict(zip(n.id, n.name))
    b = plan(e)
    o = o[o.avail.notna()].copy()
    rows, spans = [], []
    for r in b.itertuples():
        nm = lambda x: x if x in U else name[x]
        a, bb = nm(r.A), nm(r.B)
        ka, kb = (a if a in U else key(a, None)), (bb if bb in U else key(bb, None))
        if ka == kb:
            continue
        x, y = min(ka, kb), max(ka, kb)
        vt = r.valid_to if pd.notna(r.valid_to) else FAR
        spans.append((x, y, r.ntype, r.valid_from, vt, r.reporter, r.skip))
        if r.skip:
            continue
        ob = o[(o.reporter == r.reporter) & (o.eid == r.eid) & o.cls.isin(r.cls) & (o.avail >= r.valid_from) & (o.avail < vt)]
        if r.rel_type == "related_party_txn":
            mech = "bên liên quan BCTC: " + (ob.label.dropna().iloc[-1] if ob.label.notna().any() else "?")
        elif r.source == "bctc_related_party":
            mech = "công ty mẹ (thuyết minh bên liên quan)"
        for q in ob.itertuples():
            if r.source == "bctc_notes":
                v = q.value if pd.notna(q.value) else r.value
                mech = f"{LABEL[r.rel_type]} {v:.2f}%"
            rows.append({"id": "bctc:" + q.filing_id, "batch": "bctc_pc1", "a": a, "b": bb, "type": r.ntype,
                         "sign": "+" if r.ntype == "own" else "?", "status": "existing", "mech": mech,
                         "ev": f"{q.file.replace('_full_text.md', '')} p.{q.page}", "valid_from": q.avail.strftime("%Y-%m-%d"),
                         "src": r.src_n, "in_u": int(a in U) + int(bb in U), "ka": ka, "kb": kb, "x": x, "y": y,
                         "_rule": (r.rel_type == "subsidiary_of") == (r.value >= 50) if pd.notna(r.value) else True})
    ev = pd.DataFrame(rows)
    # một dòng cho mỗi (x, y, type, ngày): hai biến thể tên OCR, hoặc cùng kỳ vừa "con" vừa "liên kết" -> giữ dòng hợp luật % (>=50 là con)
    ev = ev.sort_values("_rule", ascending=False).drop_duplicates(["x", "y", "type", "valid_from"]).drop(columns="_rule")

    # dòng ended ở cuối mỗi hợp khoảng (gồm cả khoảng invests_in không % để không đóng nhầm khi con -> đầu tư -> liên kết)
    sp = pd.DataFrame(spans, columns=["x", "y", "type", "vf", "vt", "reporter", "skip"]).sort_values(["x", "y", "type", "vf"])
    files = o.drop_duplicates(["reporter", "avail"]).set_index(["reporter", "avail"]).file
    ended = []
    for (x, y, t), g in sp.groupby(["x", "y", "type"]):
        if not ((ev.x == x) & (ev.y == y) & (ev.type == t)).any():
            continue
        cur_s, cur_e, rep = None, None, None
        for s in g.itertuples():
            if cur_e is not None and s.vf <= cur_e:
                if s.vt > cur_e:
                    cur_e, rep = s.vt, s.reporter
                continue
            if cur_e is not None and cur_e < FAR:
                ended.append((x, y, t, cur_e, rep))
            cur_s, cur_e, rep = s.vf, s.vt, s.reporter
        if cur_e is not None and cur_e < FAR:
            ended.append((x, y, t, cur_e, rep))
    last = ev.sort_values("valid_from").groupby(["x", "y", "type"]).tail(1).set_index(["x", "y", "type"])
    er = []
    for x, y, t, d, rep in ended:
        L = last.loc[(x, y, t)]
        f = files.get((rep, d), "?")
        er.append({**{c: L[c] for c in ("a", "b", "ka", "kb", "in_u", "src")}, "id": f"bctc:{rep}@{d.date()}", "batch": "bctc_pc1",
                   "type": t, "sign": L["sign"], "status": "ended", "mech": "không còn trong BCTC kỳ này",
                   "ev": f"{str(f).replace('_full_text.md', '')} (vắng tên)", "valid_from": d.strftime("%Y-%m-%d"), "x": x, "y": y})
    out = pd.concat([ev, pd.DataFrame(er)], ignore_index=True)[COLS].sort_values(["valid_from", "id", "x", "y"]).reset_index(drop=True)
    assert out.valid_from.str.match(r"^\d{4}-\d{2}-\d{2}$").all()
    assert not out.duplicated(["x", "y", "type", "valid_from", "status"]).any()
    out.to_parquet(M / "bctc_edge_events.parquet", index=False)
    rep = {"bctc_edges_pit_safe": int(len(b)), "edges_skipped": b.skip[b.skip != ""].value_counts().to_dict(),
           "edges_by_type": {"->".join(k): int(v) for k, v in b[b.skip == ""].groupby(["rel_type", "ntype"]).size().items()},
           "rows": int(len(out)), "rows_existing": int((out.status == "existing").sum()), "rows_ended": int((out.status == "ended").sum()),
           "rows_by_type_src": {"/".join(k): int(v) for k, v in out.groupby(["type", "src"]).size().items()},
           "rows_in_u2": int((out.in_u == 2).sum()), "pairs_48": sorted({f"{x}-{y}" for x, y in zip(out[out.in_u == 2].x, out[out.in_u == 2].y)}),
           "first": out.valid_from.min(), "last": out.valid_from.max()}
    (M / "map_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
