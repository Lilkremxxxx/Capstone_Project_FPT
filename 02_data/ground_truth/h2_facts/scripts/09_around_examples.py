"""Write the examples section of GOC_NHIN_XUNG_QUANH.md: the "around" view of a few samples.

For each sample: the two layer-1 paragraphs that look around (market/macro, sector/breadth) and the
"around" facts the selector kept for the final explanation. Text between the two markers is replaced.
"""
import json
import os

from common import ROOT, work

SAMPLES = ["VCB_20200323", "NVL_20221115", "KDH_20221007", "ACB_20250114", "VIC_20250312", "PNJ_20260915"]
CONTEXT = {
    "VCB_20200323": "đáy thị trường mùa Covid",
    "NVL_20221115": "khủng hoảng trái phiếu bất động sản",
    "KDH_20221007": "doanh nghiệp cùng ngành dính tin pháp lý",
    "ACB_20250114": "ngân hàng, thị trường suy yếu diện rộng",
    "VIC_20250312": "ngành bất động sản dẫn dắt dòng tiền",
    "PNJ_20260915": "sau bê bối của chính doanh nghiệp",
}
LABEL = {1: "UP", 0: "DOWN", -1: "FLAT"}
START, END = "<!-- VI_DU_START -->", "<!-- VI_DU_END -->"


def main():
    sk = work("skeleton").set_index("sample_id")
    g = work("gt_layer1").set_index("sample_id")
    sel = work("gt_selected").set_index("sample_id")
    lines = []
    for sid in SAMPLES:
        if sid not in g.index:
            continue
        r = sk.loc[sid]
        lines += [f"### {r.ticker}, phiên {r.date:%d/%m/%Y}: {CONTEXT.get(sid, '')}", "",
                  f"*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): {LABEL[r.label_direction]}, "
                  f"excess {r.excess_return_5d:+.2f} điểm %*", ""]
        for col in ("gt_market_vi", "gt_sector_vi"):
            if isinstance(g.loc[sid, col], str):
                lines += [f"> {g.loc[sid, col]}", ">"]
        lines[-1] = ""
        around = [f for f in json.loads(sel.loc[sid, "selected_facts_json"]) if f["lens"] == "around"]
        lines.append("**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** "
                     + ("; ".join(f["phrase_vi"] for f in around) if around else "không có") + ".")
        lines.append("")
    path = os.path.join(ROOT, "GOC_NHIN_XUNG_QUANH.md")
    doc = open(path, encoding="utf-8").read()
    head, _, rest = doc.partition(START)
    _, _, tail = rest.partition(END)
    open(path, "w", encoding="utf-8").write(head + START + "\n\n" + "\n".join(lines) + "\n" + END + tail)
    print("examples written:", path)


if __name__ == "__main__":
    main()
