"""Task 4: gộp edge_events đóng băng của Nam với dòng BCTC của tôi, chạy lại phần báo cáo của build_graph (edges48), đóng băng.

Không gọi build_graph.__main__ (nó ghi đè KG_copy/data/edge_events.parquet). frozen_2026-12-02 giữ nguyên.
python merged/code/merge_freeze.py -> KG_copy/data/frozen_merged_2026-12-02/{edge_events.parquet, SHA256.txt}, merged/graph_report_merged.json
"""
import collections
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
M = HERE.parent
sys.path.insert(0, str(M / "KG_copy"))
import build_graph as G  # noqa: E402

DATES = ("2021-06-30", "2022-06-30", "2023-06-30", "2024-06-30", "2025-06-30")
FZ = M / "KG_copy/data/frozen_2026-12-02"
OUT = M / "KG_copy/data/frozen_merged_2026-12-02"


def report(e, nam_rep=None):
    rep = {}
    for t in DATES:
        g, g0 = G.edges48(e, t), G.edges48(e, t, bridge=False)
        rep[f"edges@{t}"] = {"pairs": len(g), "no_bridge": len(g0), "nodes": len({n for p in g for n in p}),
                             "types": dict(collections.Counter(x[0] for v in g0.values() for x in v))}
        assert G.edges48(e[e.valid_from <= t], t) == g, t   # PIT: cắt dữ liệu sau t rồi dựng lại phải y hệt
    return rep


def main():
    sha = hashlib.sha256((FZ / "edge_events.parquet").read_bytes()).hexdigest()
    assert sha == (FZ / "SHA256.txt").read_text().split()[0]
    nam = pd.read_parquet(FZ / "edge_events.parquet")
    me = pd.read_parquet(M / "bctc_edge_events.parquet")
    assert list(nam.columns) == list(me.columns), (list(nam.columns), list(me.columns))
    me = me.astype({c: nam[c].dtype for c in nam.columns})
    # luật ưu tiên: dòng `ended` của tôi (suy từ VẮNG tên trong BCTC, dễ sai do OCR) bị bỏ nếu Nam đã có bằng chứng
    # cho cùng (x, y, type) với ngày <= ngày ended đó (chỉ nhìn quá khứ). Không có luật này, OCR sót TCB trong BCTC MSN
    # đóng nhầm cạnh own MSN-TCB của Nam 3 lần và 10 cạnh mã-thực thể của Nam.
    first_nam = nam.groupby(["x", "y", "type"]).valid_from.min()
    k = [first_nam.get((x, y, t)) for x, y, t in zip(me.x, me.y, me.type)]
    drop = (me.status == "ended").to_numpy() & pd.Series([f is not None and f <= d for f, d in zip(k, me.valid_from)]).to_numpy()
    dropped = me[drop]
    me = me[~drop]
    ev = pd.concat([nam, me], ignore_index=True)

    # Nam-only phải ra đúng graph_report.json của Nam
    nam_rep = json.loads((FZ / "graph_report.json").read_text(encoding="utf-8"))
    r0 = report(nam)
    for t in DATES:
        k = f"edges@{t}"
        assert (r0[k]["pairs"], r0[k]["no_bridge"], r0[k]["nodes"]) == (nam_rep[k]["pairs"], nam_rep[k]["no_bridge"], nam_rep[k]["nodes"]), k
    rep = {"events_nam": len(nam), "events_mine": len(me), "events_merged": len(ev),
           "by_src": ev.src.value_counts().to_dict(), "by_type_48": ev[ev.in_u == 2].type.value_counts().to_dict(),
           "pairs_48_any_time": int(ev[ev.in_u == 2][["x", "y"]].drop_duplicates().shape[0]),
           "pairs_48_any_time_nam": int(nam[nam.in_u == 2][["x", "y"]].drop_duplicates().shape[0]),
           "nam_report_reproduced": True, "bctc_ended_dropped_by_precedence": int(len(dropped)),
           "bctc_ended_dropped_list": sorted({f"{x} | {y} | {t}" for x, y, t in zip(dropped.x, dropped.y, dropped.type)})}
    rep |= report(ev)
    diff = {}
    for t in DATES:
        for br in (False, True):
            gn, gm = G.edges48(nam, t, bridge=br), G.edges48(ev, t, bridge=br)
            new = {}
            for a, b in sorted(set(gm) - set(gn)):
                kinds = set()
                for x in gm[(a, b)]:
                    if x[2] < 1:
                        suffix = "(cầu nối)"
                    else:
                        suffix = ""
                    kinds.add(f"{x[0]}{suffix}")
                new[f"{a}-{b}"] = sorted(kinds)
            lost = {f"{a}-{b}": sorted({x[0] for x in gn[(a, b)]}) for a, b in sorted(set(gn) - set(gm))}
            # cặp vẫn còn nhưng mất một loại cạnh của Nam (ví dụ own bị dòng ended của tôi đóng)
            lost_t = {f"{a}-{b}": sorted({x[0] for x in gn[(a, b)]} - {x[0] for x in gm[(a, b)]})
                      for a, b in sorted(set(gn) & set(gm)) if {x[0] for x in gn[(a, b)]} - {x[0] for x in gm[(a, b)]}}
            diff[f"{t}{'' if br else '_no_bridge'}"] = {"new_pairs": new, "lost_pairs": lost, "lost_types_on_kept_pairs": lost_t}
    rep["vs_nam"] = diff
    OUT.mkdir(exist_ok=True)
    ev.to_parquet(OUT / "edge_events.parquet", index=False)
    h = hashlib.sha256((OUT / "edge_events.parquet").read_bytes()).hexdigest()
    (OUT / "SHA256.txt").write_text(f"{h}  edge_events.parquet\nbase_nam {sha}  frozen_2026-12-02/edge_events.parquet\n"
                                    f"bctc_rows {hashlib.sha256((M / 'bctc_edge_events.parquet').read_bytes()).hexdigest()}  merged/bctc_edge_events.parquet\n")
    (M / "graph_report_merged.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "vs_nam"}, indent=1, ensure_ascii=False))
    for k, v in diff.items():
        print(k, "| mới:", v["new_pairs"], "| mất cặp:", v["lost_pairs"], "| mất loại:", v["lost_types_on_kept_pairs"])


if __name__ == "__main__":
    main()
