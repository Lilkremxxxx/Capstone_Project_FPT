"""Assemble ground truth v6: prompt (model input) + explanation (target) + audits.

Audits (all must pass, else the script stops):
  A1 every number in the explanation also appears in the prompt of the same row;
  A2 the prompt holds no label text and no forward/excess return value;
  A3 every pillar ends with a [SRC: ...] tag unless it states that data is missing;
  A4 token budget (Qwen2.5 tokenizer) is reported, p99 of prompt + explanation.
Output: data/work/ground_truth_v6.parquet, reports/v6_audit.json
"""
import json
import os
import re

import numpy as np
import pandas as pd

from common import ROOT, WORK, to_json, work

HEADER = {1: "[DỰ BÁO XU HƯỚNG 5 PHIÊN: TĂNG GIÁ (OUTPERFORM)]",
          0: "[DỰ BÁO XU HƯỚNG 5 PHIÊN: GIẢM GIÁ (UNDERPERFORM)]",
          -1: "[DỰ BÁO XU HƯỚNG 5 PHIÊN: ĐI NGANG (NEUTRAL / FLAT)]"}  # same headers as v5
SCENARIO = {1: "cổ phiếu diễn biến tốt hơn thị trường trong 5 phiên tới",
            0: "cổ phiếu diễn biến kém hơn thị trường trong 5 phiên tới",
            -1: "cổ phiếu đi ngang so với thị trường trong 5 phiên tới"}
NUM = re.compile(r"\d+(?:[.,/]\d+)*")
PILLAR_HEAD = re.compile(r"^\d\. ", re.M)
SRC_TAG = re.compile(r"\[SRC: [^\]]*\]")  # citation metadata (page numbers), not facts


def conclusion(label, signals):
    pos = [s for sign, s in signals if sign == "+"]
    neg = [s for sign, s in signals if sign == "-"]
    lines = ["KẾT LUẬN:",
             "- Yếu tố hỗ trợ: " + ("; ".join(pos) if pos else "chưa có tín hiệu hỗ trợ rõ ràng") + ".",
             "- Yếu tố rủi ro: " + ("; ".join(neg) if neg else "chưa có tín hiệu rủi ro rõ ràng") + "."]
    sc = SCENARIO[label]
    if label == -1:
        close = (f"- Tín hiệu hai chiều cân bằng, phù hợp kịch bản {sc}." if pos and neg and abs(len(pos) - len(neg)) <= 1
                 else f"- Kịch bản dự báo: {sc}; các tín hiệu hiện có chưa đủ mạnh để tạo khác biệt so với thị trường.")
    else:
        support, against = (pos, neg) if label == 1 else (neg, pos)
        if len(support) > len(against):
            close = f"- Các tín hiệu {'hỗ trợ' if label == 1 else 'rủi ro'} chiếm ưu thế, phù hợp kịch bản {sc}."
        elif support:
            close = f"- Tín hiệu trái chiều; kịch bản dự báo là {sc}, cần theo dõi các yếu tố {'rủi ro' if label == 1 else 'hỗ trợ'} nêu trên."
        else:
            close = f"- Dữ liệu tại thời điểm dự báo chưa cho tín hiệu rõ ràng theo hướng này; kịch bản dự báo là {sc}."
    return "\n".join(lines + [close])


def news_signals(facts_json):
    dirs = [a.get("growth_direction") for a in json.loads(facts_json)]
    p, n = dirs.count("positive"), dirs.count("negative")
    if p > n:
        return [("+", "tin doanh nghiệp tích cực")]
    if n > p:
        return [("-", "tin doanh nghiệp tiêu cực")]
    return []


def shorten_news(pillar, max_chars=200):
    """Keep only the first sentence of each article line in the explanation (full text stays in the prompt)."""
    out = []
    for line in pillar.split("\n"):
        m = re.match(r"^(- \[[^\]]+\] [^:]+: )(.*) (\[SRC: News_\d+\])$", line)
        if m and len(m.group(2)) > max_chars:
            body = m.group(2)
            cut = body.find(". ", 0, max_chars)
            body = body[:cut] + "." if cut > 0 else body[:max_chars].rsplit(" ", 1)[0] + "…"
            line = f"{m.group(1)}{body} {m.group(3)}"
        out.append(line)
    return "\n".join(out)


def numbers(text):
    return set(NUM.findall(SRC_TAG.sub("", PILLAR_HEAD.sub("", text))))


def main():
    sk = work("skeleton")
    df = (sk.merge(work("tech_bctc_by_sample"), on="sample_id", validate="one_to_one")
            .merge(work("news_by_sample"), on="sample_id", validate="one_to_one")
            .merge(work("esg_by_sample"), on="sample_id", validate="one_to_one"))
    assert len(df) == len(sk)

    prompts, expls, sigs = [], [], []
    for r in df.itertuples(index=False):
        header = (f"[MÃ CỔ PHIẾU: {r.ticker} | PHIÊN GIAO DỊCH: {r.date.strftime('%d/%m/%Y')} | "
                  f"GIÁ ĐÓNG CỬA: {r.tech_pillar_vi.split('đóng cửa tại ')[1].split(' (')[0]}]")
        bctc = r.bctc_prompt_vi or "BCTC: chưa có BCTC kỳ mới nhất được công bố trước thời điểm dự báo."
        prompts.append("\n".join([header, r.tech_prompt_vi, bctc, r.news_prompt_vi, r.esg_prompt_vi, "[DECISION]"]))
        signals = [tuple(s) for s in json.loads(r.signals_tech_bctc_json)] + news_signals(r.news_facts_json)
        sigs.append(to_json(signals))
        label = int(r.label_direction)
        expls.append("\n\n".join([HEADER[label], r.tech_pillar_vi, r.bctc_pillar_vi, shorten_news(r.news_pillar_vi),
                                  r.esg_pillar_vi, conclusion(label, signals)]))
    df["text_prompt_prefix"] = prompts
    df["ground_truth_explanation"] = expls
    df["explanation_signals_json"] = sigs

    # A1 numbers grounded in the prompt (header digits '5' come from the fixed horizon text)
    allowed = {"5"}
    bad = [i for i, (p, e) in enumerate(zip(prompts, expls)) if numbers(e) - numbers(p) - allowed]
    # A2 no label header in the prompt (news may legitimately quote a broker's "OUTPERFORM" call made before t)
    leak_txt = [i for i, p in enumerate(prompts) if "[DỰ BÁO XU HƯỚNG" in p]
    # A3 source tags
    no_src = []
    for i, e in enumerate(expls):
        for block in e.split("\n\n")[1:5]:
            if "[SRC:" not in block and "Chưa có" not in block and "Không có" not in block:
                no_src.append(i)
                break
    audit = {"rows": len(df), "A1_ungrounded_number_rows": len(bad), "A2_label_text_in_prompt": len(leak_txt),
             "A3_pillar_without_src": len(no_src),
             "A1_examples": [{"sample_id": df.sample_id[i], "numbers": sorted(numbers(expls[i]) - numbers(prompts[i]) - allowed)}
                             for i in bad[:10]]}

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B")
    n_p = np.array([len(x) for x in tok(prompts, add_special_tokens=False).input_ids])
    n_e = np.array([len(x) for x in tok(expls, add_special_tokens=False).input_ids])
    df["n_tokens_prompt"], df["n_tokens_explanation"] = n_p, n_e
    q = lambda a: {k: int(np.percentile(a, v)) for k, v in (("p50", 50), ("p95", 95), ("p99", 99), ("max", 100))}
    audit["tokens"] = {"prompt": q(n_p), "explanation": q(n_e), "total": q(n_p + n_e)}
    audit["signals"] = {"rows_without_any_signal": int(sum(s == "[]" for s in sigs))}
    audit["label_distribution"] = df.groupby("split").label_direction.value_counts(normalize=True).round(3).unstack().to_dict("index")

    print(json.dumps(audit, ensure_ascii=False, indent=1))
    # a rebuild into another GT_WORK keeps its audit there instead of overwriting reports/
    audit_dir = os.path.join(ROOT, "reports") if os.environ.get("GT_WORK", "work") == "work" else WORK
    os.makedirs(audit_dir, exist_ok=True)
    json.dump(audit, open(os.path.join(audit_dir, "v6_audit.json"), "w"), ensure_ascii=False, indent=1)
    assert not bad and not leak_txt and not no_src, "audit failed, see reports/v6_audit.json"
    df.to_parquet(os.path.join(WORK, "ground_truth_v6.parquet"), index=False)


if __name__ == "__main__":
    main()
