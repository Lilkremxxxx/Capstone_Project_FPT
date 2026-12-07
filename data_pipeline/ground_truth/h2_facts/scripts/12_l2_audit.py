"""Audit layer-2 explanations written by the LLM (pilot) and report pass rates + examples.

Checks per explanation (all must pass, else the sample falls back to layer 1):
  C1 structure: header + the five labelled parts, in order;
  C2 header scenario equals the label;
  C3 numbers: every number token is in that sample's facts (or the session date / the "5" of the header);
  C4 no other ticker of the universe unless it appears in the facts;
  C5 no forbidden wording (future certainty, "do tin" causality);
  C6 length 100-280 words.
Output: data/work/l2_pilot/audited.parquet, reports/L2_PILOT.md, VI_DU_TANG2.md
usage: python 12_l2_audit.py [out_dir ...] [--req req_dir ...] [--tag NAME]
       (default: pilot out dir and pilot requests; --tag FULL writes reports/L2_FULL.md, VI_DU_TANG2_FULL.md)
"""
import glob
import json
import os
import re
import sys

import pandas as pd

from common import ROOT, WORK, work

P = os.path.join(WORK, "l2_pilot")
NUM = re.compile(r"\d+(?:[.,/]\d+)*")
PARTS = ["Luận điểm chính:", "Bằng chứng:", "Bối cảnh:", "Yếu tố ngược chiều:", "Kết luận:"]
HEAD = {1: "TĂNG GIÁ", 0: "GIẢM GIÁ", -1: "ĐI NGANG"}
FORBIDDEN = ["sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo", "do tin"]


def load_outputs(out_dir):
    rows = []
    for f in sorted(glob.glob(os.path.join(out_dir, "batch_*.json"))):
        try:
            items = json.load(open(f, encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            rows.append({"batch": os.path.basename(f), "parse_error": repr(e)[:120]})
            continue
        for it in items:
            rows.append({"batch": os.path.basename(f), "sample_id": it.get("sample_id"), "giai_thich": it.get("giai_thich", "")})
    return pd.DataFrame(rows)


def audit_one(text, facts_text, label, ticker, session, tickers, scenario=""):
    t = text or ""
    res = {}
    pos = [t.find(p) for p in PARTS]
    res["C1_structure"] = t.lstrip().startswith("[DỰ BÁO 5 PHIÊN:") and all(p >= 0 for p in pos) and pos == sorted(pos)
    res["C2_header"] = f"[DỰ BÁO 5 PHIÊN: {HEAD[label]}" in t
    allowed = set(NUM.findall(facts_text)) | set(NUM.findall(session)) | set(NUM.findall(scenario)) | {"5"}
    extra = sorted(set(NUM.findall(t)) - allowed)
    res["C3_numbers"], res["extra_numbers"] = not extra, ",".join(extra)
    others = [x for x in tickers if x != ticker and re.search(rf"\b{x}\b", t) and not re.search(rf"\b{x}\b", facts_text)]
    res["C4_tickers"], res["other_tickers"] = not others, ",".join(others)
    bad = [w for w in FORBIDDEN if w in t.lower()]
    res["C5_wording"], res["bad_words"] = not bad, ",".join(bad)
    n_words = len(t.split())
    res["C6_length"], res["n_words"] = 100 <= n_words <= 280, n_words
    res["ok"] = all(res[k] for k in res if k.startswith("C"))
    return res


def audit_honesty(res, text, against):
    """C7: when most facts oppose the scenario the conclusion must open with the fixed admission."""
    concl = (text or "").split("Kết luận:")[-1].strip()
    res["C7_honesty"] = (not against) or concl.startswith("Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này")
    res["ok"] = res["ok"] and res["C7_honesty"]
    return res


def main(out_dirs, req_dirs, tag):
    reqs = {r["sample_id"]: r for d in req_dirs for f in glob.glob(os.path.join(d, "batch_*.json"))
            for r in json.load(open(f, encoding="utf-8"))}
    sk = work("skeleton").set_index("sample_id")
    tickers = sorted(sk["ticker"].unique())
    df = pd.concat([load_outputs(d) for d in out_dirs], ignore_index=True)
    df = df[df["sample_id"].notna()] if "sample_id" in df else df
    rows = []
    for r in df.itertuples():
        q = reqs.get(r.sample_id)
        if q is None:
            continue
        facts_text = " ".join(f["du_kien"] for f in q["du_kien"])
        a = audit_one(r.giai_thich, facts_text, int(sk.at[r.sample_id, "label_direction"]), q["ma"], q["phien"], tickers, q["kich_ban"])
        dirs = [f["chieu"] for f in q["du_kien"] if f["chieu"] in "+-"]
        lab = int(sk.at[r.sample_id, "label_direction"])
        against = (lab == 1 and dirs.count("-") > dirs.count("+")) or (lab == 0 and dirs.count("+") > dirs.count("-"))
        audit_honesty(a, r.giai_thich, q.get("nguoc_kich_ban", against))
        rows.append({"sample_id": r.sample_id, "label": lab, "facts_against_label": against, **a, "giai_thich": r.giai_thich})
    out = pd.DataFrame(rows)
    if out.empty:
        print("no outputs yet")
        return
    out.to_parquet(os.path.join(P if tag == "PILOT" else os.path.join(WORK, "l2_full"), "audited.parquet"), index=False)
    checks = [c for c in out.columns if c.startswith("C")]
    honest = out[out.facts_against_label].giai_thich.str.contains("trái chiều|chưa cho tín hiệu rõ ràng|không ủng hộ|phần lớn ngược với kịch bản", regex=True)
    lines = ["# Tầng 2 (LLM qua agy): kết quả kiểm duyệt", "",
             f"- Số lời giải thích nhận được: **{len(out)}** / {len(reqs)} yêu cầu",
             f"- **Đạt toàn bộ kiểm tra: {out['ok'].mean():.1%}**", ""]
    lines += ["| Kiểm tra | Tỷ lệ đạt |", "|---|---|"] + [f"| {c} | {out[c].mean():.1%} |" for c in checks] + [""]
    lines += [f"- Số từ: trung vị {int(out.n_words.median())}, min {out.n_words.min()}, max {out.n_words.max()}",
              f"- Mẫu có đa số dữ kiện **ngược nhãn**: {int(out.facts_against_label.sum())}; trong đó lời giải thích có thừa nhận tín hiệu trái chiều: {honest.mean() if len(honest) else float('nan'):.1%}",
              "", "## Số lạ thường gặp (C3)", ""]
    ex = out[~out.C3_numbers].extra_numbers.str.split(",").explode().value_counts().head(15)
    lines += [f"- `{k}`: {v}" for k, v in ex.items()] or ["- (không có)"]
    open(os.path.join(ROOT, "reports", f"L2_{tag}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    # examples for human review: 4 passing (incl. facts-against-label cases) + 2 failing
    pick = pd.concat([out[out["ok"] & out.facts_against_label].head(2), out[out["ok"] & ~out.facts_against_label].head(2),
                      out[~out["ok"]].head(2)])
    ex_lines = ["# Ví dụ lời giải thích tầng 2 (chạy thử)", "", "Mỗi ví dụ: 6 ý đầu vào (do bộ chọn chọn) → lời giải thích LLM viết → kết quả kiểm duyệt.", ""]
    for r in pick.itertuples():
        q = reqs[r.sample_id]
        if r.ok:
            verdict = '**ĐẠT**'
        else:
            failed_checks = []
            for c in checks:
                if not getattr(r, c):
                    failed_checks.append(c)
            verdict = '**TRƯỢT** (' + ', '.join(failed_checks) + (f'; số lạ: {r.extra_numbers}' if r.extra_numbers else '') + ')'
        ex_lines += [f"## {q['ma']}, phiên {q['phien']}: kịch bản {q['kich_ban']}", "",
                     f"Kiểm duyệt: {verdict}"
                     + (" · đa số dữ kiện ngược nhãn" if r.facts_against_label else ""), "", "**Đầu vào:**", ""]
        ex_lines += [f"- [{f['goc_nhin']}, {f['chieu']}] {f['du_kien']}" for f in q["du_kien"]]
        ex_lines += ["", "**Lời giải thích:**", "", "> " + r.giai_thich.replace("\n", "\n> "), ""]
    open(os.path.join(ROOT, "VI_DU_TANG2.md" if tag == "PILOT" else f"VI_DU_TANG2_{tag}.md"), "w",
         encoding="utf-8").write("\n".join(ex_lines) + "\n")
    print(f"{len(out)} audited, pass {out['ok'].mean():.1%}", {c: round(out[c].mean(), 3) for c in checks})


if __name__ == "__main__":
    args, outs, reqd, tag, mode = sys.argv[1:], [], [], "PILOT", "out"
    for x in args:
        if x in ("--req", "--tag"):
            mode = x
        elif mode == "--req":
            reqd.append(x)
        elif mode == "--tag":
            tag, mode = x, "out"
        else:
            outs.append(x)
    main(outs or [os.path.join(P, "out")], reqd or [os.path.join(P, "requests")], tag)
