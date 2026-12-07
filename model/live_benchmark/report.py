"""Cumulative, human-readable report of the live benchmark, rebuilt every night by night.sh before power-off.

    python report.py      # -> BAO_CAO_TONG_HOP.md (+ copy on the minipc)
Sections: status, one row per sealed session (time, coverage, label mix per system, outcome if known), the
scored summary (scores/SUMMARY.md from score.py), and three explanations of the latest session (random, seed = date).
"""
import glob
import json
import os
from datetime import datetime

import numpy as np
import pandas as pd

import lib

OUT = os.path.join(lib.HERE, "BAO_CAO_TONG_HOP.md")


def main():
    led = lib.ledger()
    per = pd.read_csv(os.path.join(lib.HERE, "scores", "per_session.csv")) if os.path.exists(
        os.path.join(lib.HERE, "scores", "per_session.csv")) else pd.DataFrame()
    L = [f"# Live benchmark: báo cáo tổng hợp (tự cập nhật mỗi đêm, lần cuối {datetime.now():%d/%m/%Y %H:%M})", "",
         "Giao thức: `PROTOCOL.md`. Hệ: Gemini 3.8 Flash High qua agy, có web (`gemini`); mốc luôn ĐI NGANG "
         "(`naive_flat`); mốc động lượng 5 phiên (`naive_momentum`). Hệ của nhóm (`team`) sẽ được chạy bù sau.", "",
         f"- Số phiên đã niêm phong: **{len(led)}**" + (f" ({led[0]['session']} → {led[-1]['session']})" if led else ""),
         f"- Số phiên đã có kết quả (đủ 5 phiên sau): **{per.session.nunique() if len(per) else 0}**. "
         "Dưới 40 phiên chỉ đọc mô tả (PROTOCOL.md mục 6).", "",
         "## Từng phiên", "",
         "| Phiên | Niêm phong lúc | Gemini: số mã hợp lệ / bắt đầu / thời gian | Gemini UP/DOWN/FLAT | Momentum UP/DOWN/FLAT | Độ chính xác (gemini / flat / momentum) |",
         "|---|---|---|---|---|---|"]
    for e in led:
        d = os.path.join(lib.HERE, "predictions", e["session"])
        mix, g = {}, {}
        for sysname in ("gemini", "naive_momentum"):
            f = os.path.join(d, f"{sysname}.json")
            if os.path.exists(f):
                js = json.load(open(f))
                c = pd.Series([x["label"] for x in js["predictions"]]).value_counts()
                counts = []
                for k in ("UP", "DOWN", "FLAT"):
                    counts.append(str(int(c.get(k, 0))))
                mix[sysname] = "/".join(counts)
                if sysname == "gemini":
                    g = js
        acc = ""
        if len(per):
            r = per[per.session == e["session"]].set_index("system")["acc"]
            if len(r):
                acc_parts = []
                for s in ("gemini", "naive_flat", "naive_momentum"):
                    acc_parts.append(f"{r.get(s, np.nan):.2f}")
                acc = " / ".join(acc_parts)
        if g:
            n_valid = len(g.get('predictions', []))
            start_hhmm = str(g.get('started_at', ''))[11:16]
            wall_min = round((g.get('wall_s') or 0) / 60)
            cov = f"{n_valid}/{g.get('n_expected', '?')} / {start_hhmm} / {wall_min} phút"
        else:
            cov = "không có"
        L.append(f"| {e['session']} | {e['sealed_at'][:16].replace('T', ' ')} | {cov} | {mix.get('gemini', '-')} | "
                 f"{mix.get('naive_momentum', '-')} | {acc or 'chờ kết quả'} |")
    L += ["", "## Kết quả cộng dồn", ""]
    sm = os.path.join(lib.HERE, "scores", "SUMMARY.md")
    if os.path.exists(sm):
        summary_text = open(sm, encoding="utf-8").read()
        L += summary_text.split("\n", 2)[2:]  # without the title line and the blank line after it
    else:
        L += ["Chưa có phiên nào đủ 5 phiên sau."]
    if led:
        last = led[-1]["session"]
        f = os.path.join(lib.HERE, "predictions", last, "gemini.json")
        if os.path.exists(f):
            last_js = json.load(open(f))
            preds = last_js["predictions"]
            rng = np.random.default_rng(int(last.replace("-", "")))
            L += ["", f"## Ví dụ lời giải thích của Gemini, phiên {last} (3 mã ngẫu nhiên)", ""]
            for i in rng.choice(len(preds), min(3, len(preds)), replace=False):
                x = preds[i]
                explanation = str(x.get("explanation") or "")
                quoted = "> " + explanation.replace("\n", "\n> ")
                L += [f"**{x['ticker']}**: {x['label']} (p_up {x['p_up']:.2f}, p_down {x['p_down']:.2f}, p_flat {x['p_flat']:.2f})", "",
                      quoted, ""]
    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print("report ->", OUT)


if __name__ == "__main__":
    main()
