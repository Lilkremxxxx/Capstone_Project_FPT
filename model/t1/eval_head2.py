"""E1: chấm head 2 (lời giải thích) bằng đúng bộ kiểm C1–C7 đã dùng để dựng ground truth (12_l2_audit.py).

- gen: lời giải thích sinh theo **nhãn dự báo** (C2 so với pred, C7 tính từ chiều dữ kiện so với pred).
- ref: lời giải thích tham chiếu theo nhãn thật (kiểm bộ chấm: phải gần 100% vì head2_mask = audit_ok).
- C3 (mọi con số có trong fact sheet) chính là "số liệu bám đầu vào".
- ROUGE-L (tách từ theo khoảng trắng, giữ dấu tiếng Việt) giữa gen và ref, tách theo pred == y.
- E3 bộ kiểm chứng: `verify()` từ chối lời giải thích sai tiêu đề (C2), có số không có trong fact sheet (C3) hoặc nêu mã lạ (C4);
  báo độ phủ (tỷ lệ không bị từ chối) và tỷ lệ đạt C1–C7 trên phần được giữ.
- --emb: cosine bge-m3 gen vs ref qua Ollama (http://localhost:11434, đổi bằng FINSTAR_OLLAMA), bỏ qua nếu server không chạy.

python t1/eval_head2.py --run run1            ->  runs/t1/run1/head2_val.md, head2_val.parquet
python t1/eval_head2.py --run run1 --split test  ->  đọc gen_test.parquet, ghi head2_test.md / .parquet (chỉ ở D3, runs/FROZEN.md)
python t1/eval_head2.py --ref-all             ->  runs/t1/head2_ref_val.md (toàn bộ ref val có head2_mask)
"""
import argparse
import importlib
import json
import os
import sys

import numpy as np
import pandas as pd
from rouge_score import rouge_scorer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(os.path.dirname(ROOT), "data_pipeline", "ground_truth", "ground_truth_verify", "Data_GroundTruth_v7_bang", "scripts")]
from finstar_train import data  # noqa: E402

audit = importlib.import_module("12_l2_audit")
TO_DIR = {0: -1, 1: 0, 2: 1}  # lớp 0..2 -> label_direction của audit (−1 FLAT, 0 DOWN, 1 UP)


class _WS:
    def tokenize(self, s):
        return s.lower().split()


ROUGE = rouge_scorer.RougeScorer(["rougeL"], tokenizer=_WS())


def against(facts_json, label_dir):
    """Như 12_l2_audit.main: đa số dữ kiện có chiều ngược nhãn (chỉ áp cho UP / DOWN)."""
    facts = json.loads(facts_json)
    dirs = []
    for f in facts:
        dirs.append(f.get("direction"))
    return (label_dir == 1 and dirs.count("-") > dirs.count("+")) or (label_dir == 0 and dirs.count("+") > dirs.count("-"))


def check(texts, labels, meta, kb, tickers, flags=None):
    """labels: lớp 0..2 mà lời giải thích phải theo; flags: cờ ngược kịch bản có sẵn (ref) hoặc None (tính từ dữ kiện)."""
    rows = []
    for i, (t, c) in enumerate(zip(texts, labels)):
        m = meta.iloc[i]
        d = pd.Timestamp(m["date"])
        lab = TO_DIR[int(c)]
        r = audit.audit_one(t, m["fact_sheet_vi"], lab, m["ticker"], f"{d:%d/%m/%Y}", tickers, kb[int(c)])
        ag = bool(flags[i]) if flags is not None else against(m["selected_facts_json"], lab)
        audit.audit_honesty(r, t, ag)
        rows.append(r | {"against": ag})
    return pd.DataFrame(rows)


GROUNDING = ("C2_header", "C3_numbers", "C4_tickers")  # lỗi sai sự thật -> từ chối; lỗi văn phong (C1, C5–C7) chỉ đánh dấu
REFUSAL = "[KHÔNG ĐỦ BẰNG CHỨNG] Lời giải thích bị bộ kiểm chứng loại vì có nội dung không khớp dữ kiện đầu vào."


def verify(res):
    """res: DataFrame kết quả check(). Trả mảng bool: True = từ chối (thay bằng REFUSAL khi suy luận)."""
    return ~res[list(GROUNDING)].all(axis=1).to_numpy()


def summary(res, name):
    cs = [c for c in res.columns if c.startswith("C")]
    rates = []
    for c in cs:
        rates.append(f"{res[c].mean():.1%}")
    out = [f"| {name} | {len(res)} | **{res['ok'].mean():.1%}** | " + " | ".join(rates) +
           f" | {int(res['n_words'].median())} |"]
    return cs, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run")
    ap.add_argument("--ref-all", action="store_true")
    ap.add_argument("--emb", action="store_true")
    ap.add_argument("--split", default="val", choices=["val", "test"])
    a = ap.parse_args()
    full = data.load(["kich_ban", "head2_mask", "nguoc_kich_ban", "fact_sheet_vi", "explanation_vi", "selected_facts_json"])
    tickers = sorted(full["ticker"].unique())
    kb = data.kich_ban_by_class(full)

    if a.ref_all:
        v = full[(full["split"] == "val") & full["head2_mask"]].reset_index(drop=True)
        res = check(v["explanation_vi"], v["y"], v, kb, tickers, v["nguoc_kich_ban"].to_numpy())
        computed_against = []
        for s, c in zip(v["selected_facts_json"], v["y"]):
            computed_against.append(against(s, TO_DIR[int(c)]))
        res["computed_against"] = computed_against
        cs, line = summary(res, "ref val (head2_mask)")
        match_rate = (res['computed_against'] == v['nguoc_kich_ban']).mean()
        md = ["# Kiểm bộ chấm head 2 trên lời giải thích tham chiếu (val, head2_mask)", "",
              "| Tập | n | Đạt tất cả | " + " | ".join(cs) + " | Số từ (trung vị) |", "|---" * (len(cs) + 4) + "|", *line, "",
              f"Cờ ngược kịch bản tính lại từ dữ kiện khớp `nguoc_kich_ban`: {match_rate:.1%}",
              "", "Trượt nhiều nhất:", ""]
        for c in cs:
            if (~res[c]).any():
                n_fail = int((~res[c]).sum())
                md.append(f"- {c}: {n_fail} mẫu")
        extra = res.loc[~res["C3_numbers"], "extra_numbers"]
        extra_counts = extra.str.split(",").explode().value_counts().head(10)
        top_extra = []
        for k, n in extra_counts.items():
            top_extra.append(f"`{k}` ({n})")
        md += ["", "Số lạ (C3) hay gặp: " + ", ".join(top_extra)]
        path = os.path.join(data.RUNS, "t1", "head2_ref_val.md")
        md_text = "\n".join(md) + "\n"
        open(path, "w", encoding="utf-8").write(md_text)
        print("\n".join(md))
        return

    run_dir = os.path.join(data.RUNS, "t1", a.run)
    g = pd.read_parquet(os.path.join(run_dir, f"gen_{a.split}.parquet"))
    meta = full.set_index("sample_id").loc[g["sample_id"]].reset_index()
    if "fact_sheet_vi" in g:  # chấm theo đúng fact sheet đã đưa vào model (phương án A thêm dòng)
        meta["fact_sheet_vi"] = g["fact_sheet_vi"].to_numpy()
    gen = check(g["explanation_gen"], g["pred"], meta, kb, tickers)
    ref = check(g["explanation_ref"], g["y"], meta, kb, tickers, g["nguoc_kich_ban"].to_numpy())
    same = (g["pred"] == g["y"]).to_numpy()
    rouge_f = []
    for r, h in zip(g["explanation_ref"], g["explanation_gen"]):
        rouge_f.append(ROUGE.score(r, h)["rougeL"].fmeasure)
    rl = np.array(rouge_f)
    refuse = verify(gen)
    per = g[["sample_id", "y", "pred"]].assign(rougeL=rl, refuse=refuse, **{f"gen_{c}": gen[c] for c in gen.columns})
    emb_line = "bge-m3: không chạy (thêm --emb, cần Ollama đang chạy)"
    if a.emb:
        cos = bge_cos(g["explanation_gen"].tolist(), g["explanation_ref"].tolist())
        if cos is not None:
            per["bge_cos"] = cos
            emb_line = f"bge-m3 cosine gen vs ref: tất cả {cos.mean():.3f}; pred = y {cos[same].mean():.3f}; pred ≠ y {cos[~same].mean():.3f}"
        else:
            emb_line = "bge-m3: Ollama không phản hồi, bỏ qua"
    per.to_parquet(os.path.join(run_dir, f"head2_{a.split}.parquet"), index=False)

    cs, l_gen = summary(gen, f"gen `{a.run}` (theo nhãn dự báo)")
    _, l_ref = summary(ref, "ref cùng mẫu (theo nhãn thật)")
    if gen['against'].any():
        c7_rate = gen.loc[gen['against'], 'C7_honesty'].mean()
    else:
        c7_rate = float('nan')
    extra = gen.loc[~gen["C3_numbers"], "extra_numbers"]
    extra_counts = extra.str.split(",").explode().value_counts().head(10)
    top_extra = []
    for k, n in extra_counts.items():
        top_extra.append(f"`{k}` ({n})")
    md = [f"# Head 2 `{a.run}` trên {a.split} ({len(g)} mẫu head2_mask)", "",
          "Bộ kiểm C1–C7 của `ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py`. "
          "C3 = mọi con số có trong fact sheet (hoặc ngày phiên / kịch bản). Gen chấm theo nhãn dự báo, ref theo nhãn thật.", "",
          "| Tập | n | Đạt tất cả | " + " | ".join(cs) + " | Số từ (trung vị) |", "|---" * (len(cs) + 4) + "|", *l_gen, *l_ref, "",
          f"- title_ok (predict_t1): {g['title_ok'].mean():.1%}",
          f"- **Bộ kiểm chứng (E3):** từ chối {refuse.mean():.1%} (ref: {verify(ref).mean():.1%}); độ phủ {1 - refuse.mean():.1%}; "
          f"trên phần được giữ, đạt tất cả C1–C7 {gen.loc[~refuse, 'ok'].mean():.1%}",
          f"- ROUGE-L F gen vs ref: tất cả {rl.mean():.3f}; pred = y ({same.sum()} mẫu) {rl[same].mean():.3f}; pred ≠ y {rl[~same].mean():.3f}",
          f"- {emb_line}",
          f"- Mẫu gen bị coi là ngược kịch bản (C7 áp dụng): {gen['against'].mean():.1%}; trong đó đạt C7: "
          f"{c7_rate:.1%}", "",
          "Số lạ (C3) hay gặp trong gen: " + (", ".join(top_extra) or "không có")]
    path = os.path.join(run_dir, f"head2_{a.split}.md")
    md_text = "\n".join(md) + "\n"
    open(path, "w", encoding="utf-8").write(md_text)
    print("\n".join(md))


def bge_cos(a, b):
    import urllib.request
    try:
        def emb(xs):  # lô 100: gửi cả 1.000 câu một lần thì Ollama lỗi (test D3, 27/10)
            out = []
            for i in range(0, len(xs), 100):
                url = os.environ.get("FINSTAR_OLLAMA", "http://localhost:11434") + "/api/embed"
                body = json.dumps({"model": "bge-m3", "input": xs[i:i + 100]}).encode()
                req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
                resp = urllib.request.urlopen(req, timeout=600)
                vectors = json.load(resp)["embeddings"]
                out.append(np.asarray(vectors, dtype=np.float32))
            return np.concatenate(out)
        ea, eb = emb(a), emb(b)
    except OSError as e:
        print("bge-m3 lỗi:", e, flush=True)
        return None
    ea /= np.linalg.norm(ea, axis=1, keepdims=True)
    eb /= np.linalg.norm(eb, axis=1, keepdims=True)
    return (ea * eb).sum(1)


if __name__ == "__main__":
    main()
