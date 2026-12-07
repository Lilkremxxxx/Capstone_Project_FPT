"""Assemble ground truth v7: one final Vietnamese explanation per sample + layer 1 + selected facts.

    python 15_finalize.py                 # writes data/ground_truth_v7.parquet, reports/GT_V7_FINAL.md
    python 15_finalize.py --fix-requests  # only writes data/work/l2_full/requests_fix/ (samples failing the audit)

Source of `explanation_vi` per sample, first one that passes every audit check (C1-C7 of 12_l2_audit.py):
  l2        the LLM explanation (out/, out_p/);
  l2_retry  the rerun of a failing sample (out_fix/, written by 13_l2_run_fast.py on requests_fix/);
  l2_honest the LLM text whose only failure is C7, with the fixed admission inserted at the start of "Kết luận";
  template  deterministic text in the same five-part format built from the six selected facts (numbers come from
            the facts only, so it passes C3 by construction). Used when the LLM text still fails.
"""
import glob
import importlib.util
import json
import math
import os
import sys

import pandas as pd

from common import ROOT, WORK, work

L2 = os.path.join(WORK, "l2_full")
VERSION = os.environ.get("GT_VERSION", "v7")  # v8 = rebuild on News V2.3 (GT_WORK=work_news_v2_3)
_spec = importlib.util.spec_from_file_location("l2_audit", os.path.join(ROOT, "scripts", "12_l2_audit.py"))
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)
ADMIT = "Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này;"
HEAD = {1: "TĂNG GIÁ", 0: "GIẢM GIÁ", -1: "ĐI NGANG"}
SUPPORT = {1: "+", 0: "-"}


def strict_json(text):
    """JSON text with NaN / Infinity values (allowed by Python, rejected by Postgres jsonb) written as null."""
    def clean(x):
        if isinstance(x, float) and not math.isfinite(x):
            return None
        if isinstance(x, dict):
            return {k: clean(v) for k, v in x.items()}
        if isinstance(x, list):
            return [clean(v) for v in x]
        return x
    return json.dumps(clean(json.loads(text)), ensure_ascii=False, allow_nan=False)


def outputs(dirs):
    rows = {}
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(L2, d, "batch_*.json"))):
            for it in json.load(open(f, encoding="utf-8")):
                rows[it["sample_id"]] = it["giai_thich"]
    return rows


def check(text, q, label, tickers):
    facts_text = " ".join(f["du_kien"] for f in q["du_kien"])
    a = audit.audit_one(text, facts_text, label, q["ma"], q["phien"], tickers, q["kich_ban"])
    return audit.audit_honesty(a, text, q["nguoc_kich_ban"])


def add_admission(text):
    head, sep, concl = text.partition("Kết luận:")
    if not sep or concl.strip().startswith(ADMIT[:-1]):
        return text
    concl = concl.strip()
    return f"{head}Kết luận: {ADMIT} {concl[:1].lower()}{concl[1:]}"


def sentence(f):
    s = f["du_kien"].strip().rstrip(".")
    return s[:1].upper() + s[1:] + "."


def template(q, label):
    """Same five labelled parts as the LLM text, from the selected facts in selector order."""
    facts = q["du_kien"]
    sup = SUPPORT.get(label)
    if sup:
        pro = [f for f in facts if f["chieu"] == sup]
        con = [f for f in facts if f["chieu"] in "+-" and f["chieu"] != sup]
    else:  # flat scenario: neutral facts and one fact of each sign (offsetting) support it; the rest of the
        # majority sign points to a move
        pos, neg = [f for f in facts if f["chieu"] == "+"], [f for f in facts if f["chieu"] == "-"]
        pro = [f for f in facts if f["chieu"] not in "+-"] + pos[:1] + neg[:1]
        con = (pos[1:] if len(pos) >= len(neg) else neg[1:])
    rest = [f for f in facts if f not in pro and f not in con]
    main = (pro or rest or facts)[:1]
    used = {id(f) for f in main}
    evidence = [f for f in pro + rest if id(f) not in used and f["goc_nhin"] == "hiện tại"]
    used |= {id(f) for f in evidence}
    context = [f for f in pro + rest if id(f) not in used]
    if not evidence and context:
        evidence, context = context[:1], context[1:]
    scen = HEAD[label].lower()
    parts = [f"[DỰ BÁO 5 PHIÊN: {HEAD[label]}]",
             "Luận điểm chính: " + " ".join(sentence(f) for f in main),
             "Bằng chứng: " + (" ".join(sentence(f) for f in evidence) or "Các tín hiệu hiện tại còn ít và chưa rõ nét."),
             "Bối cảnh: " + (" ".join(sentence(f) for f in context) or "Bối cảnh thị trường và ngành chưa cho thêm tín hiệu nổi bật."),
             "Yếu tố ngược chiều: " + (" ".join(sentence(f) for f in con)
                                       or "Rủi ro chính đến từ diễn biến chung của thị trường trong các phiên tới.")]
    if q["nguoc_kich_ban"]:
        concl = f"{ADMIT} dữ liệu chưa cho tín hiệu rõ ràng ủng hộ kịch bản {scen}."
    else:
        concl = f"Cân nhắc hai phía, kịch bản {scen} được ưu tiên cho 5 phiên tới, kèm rủi ro từ các yếu tố ngược chiều nêu trên."
    return "\n".join(parts + ["Kết luận: " + concl])


def main():
    req = pd.read_parquet(os.path.join(L2, "l2_requests.parquet"))
    req["du_kien"] = req["du_kien_json"].map(json.loads)
    reqs = req.set_index("sample_id").to_dict("index")
    sk = work("skeleton")[["sample_id", "ticker", "date", "split", "label_direction"]]
    lab = dict(zip(sk.sample_id, sk.label_direction.astype(int)))
    tickers = sorted(sk["ticker"].unique())
    first, retry = outputs(["out", "out_p"]), outputs(["out_fix"])

    if "--fix-requests" in sys.argv:
        bad = [s for s, t in first.items() if not check(t, reqs[s], lab[s], tickers)["ok"]]
        bad += [s for s in reqs if s not in first]
        ch = os.path.join(L2, "changed.parquet")  # rebuild (16_l2_rerun_prep.py): unchanged samples keep the old retry
        if os.path.exists(ch):
            keep = set(pd.read_parquet(ch)["sample_id"])
            bad = [s for s in bad if s in keep]
        d = os.path.join(L2, "requests_fix")
        os.makedirs(d, exist_ok=True)
        cols = ["sample_id", "ma", "phien", "kich_ban", "nguoc_kich_ban", "du_kien"]
        for i in range(0, len(bad), 10):
            batch = []
            for s in bad[i:i + 10]:
                item = {}
                for c in cols:
                    if c != "sample_id":
                        item[c] = reqs[s][c]
                    else:
                        item[c] = s
                batch.append(item)
            json.dump(batch,
                      open(os.path.join(d, f"batch_{i // 10:04d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{len(bad)} samples to rerun ({sum(s not in first for s in reqs)} never written) -> {d}")
        return

    rows = []
    for s, q in reqs.items():
        label, pick = lab[s], None
        cands = [("l2", first.get(s)), ("l2_retry", retry.get(s))]
        for src, t in cands:
            if t and check(t, q, label, tickers)["ok"]:
                pick = (src, t)
                break
        if pick is None:
            for _, t in cands:
                if not t:
                    continue
                a = check(t, q, label, tickers)
                if not a["C7_honesty"] and all(a[c] for c in a if c.startswith("C") and c != "C7_honesty"):
                    t2 = add_admission(t)
                    if check(t2, q, label, tickers)["ok"]:
                        pick = ("l2_honest", t2)
                        break
        if pick is None:
            pick = ("template", template(q, label))
        a = check(pick[1], q, label, tickers)
        rows.append({"sample_id": s, "explanation_vi": pick[1], "explanation_source": pick[0],
                     "audit_ok": bool(a["ok"]), "audit_failed": ",".join(c for c in a if c.startswith("C") and not a[c]),
                     "n_words": a["n_words"], "nguoc_kich_ban": bool(q["nguoc_kich_ban"]), "kich_ban": q["kich_ban"],
                     "l2_input_json": q["du_kien_json"], "l2_raw_vi": first.get(s) or retry.get(s)})
    ex = pd.DataFrame(rows)
    l1, sel = work("gt_layer1"), work("gt_selected")
    gt = sk.merge(ex, on="sample_id").merge(sel, on="sample_id").merge(l1, on="sample_id")
    assert len(gt) == len(sk) == gt.sample_id.nunique(), "one row per sample"
    for c in ("l2_input_json", "selected_facts_json", "facts_all_json"):
        gt[c] = gt[c].map(strict_json)
    gt.to_parquet(os.path.join(ROOT, "data", f"ground_truth_{VERSION}.parquet"), index=False, row_group_size=5000)  # small groups: the DB loader streams them

    src = gt.explanation_source.value_counts()
    by_split = pd.crosstab(gt.split, gt.explanation_source)
    tmpl = gt[gt.explanation_source == "template"]
    lines = [f"# Ground truth {VERSION}: tổng hợp cuối", "",
             f"- Số mẫu: **{len(gt)}** (mỗi mẫu một dòng, khớp `skeleton`)",
             f"- Lời giải thích đạt toàn bộ kiểm duyệt C1–C7: **{gt.audit_ok.mean():.1%}**"
             + (f" (mẫu dùng khuôn mà chưa đạt thường do C6 độ dài: {int((~tmpl.audit_ok).sum())})" if len(tmpl) else ""),
             f"- Số từ: trung vị {int(gt.n_words.median())}, p5 {int(gt.n_words.quantile(.05))}, p95 {int(gt.n_words.quantile(.95))}",
             "", "## Nguồn của lời giải thích", "", "| Nguồn | Số mẫu | Tỷ lệ |", "|---|---|---|"]
    lines += [f"| `{k}` | {v} | {v / len(gt):.2%} |" for k, v in src.items()]
    lines += ["", "`l2`: LLM viết đạt ngay; `l2_retry`: đạt sau khi chạy lại; `l2_honest`: chỉ thiếu câu thừa nhận, đã chèn; "
              "`template`: khuôn cố định từ 6 ý của bộ chọn.", "", "## Theo split", "",
              "| split | " + " | ".join(by_split.columns) + " |", "|---" * (len(by_split.columns) + 1) + "|"]
    lines += [f"| {i} | " + " | ".join(str(v) for v in r) + " |" for i, r in by_split.iterrows()]
    if len(tmpl):
        lines += ["", "## Ví dụ lời giải thích theo khuôn", "", "> " + tmpl.explanation_vi.iloc[0].replace("\n", "\n> ")]
    open(os.path.join(ROOT, "reports", f"GT_{VERSION.upper()}_FINAL.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(src.to_dict(), f"audit ok {gt.audit_ok.mean():.1%}", gt.shape)


if __name__ == "__main__":
    main()
