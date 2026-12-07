"""Ground truth layer 1: one short narrative per modality, built only from that modality's facts (no LLM).

Each kept fact is written as its phrase plus a rule-based interpretation clause (scripts/interpretations.py).
The news paragraph starts with what the news said (up to 2 event sentences + the mechanism of the first one) and
the BCTC paragraph ends with the management's MD&A quote, so the qualitative "why" is not lost.

For each sample and module: keep the most salient facts (max 4), drop a fact whose numbers are all already
stated by a kept fact (e.g. three BCTC facts repeating "-269,1%"), and join them into one paragraph.
Salience scales differ between modules, so every fact also gets `sal_pct`: its percentile among the
saliences of the same module on the TRAIN split (no val/test information), for the cross-modal selector.
ESG is left out until the teammate reloads esg_evidence_contexts_v32 (see GROUND_TRUTH_PLAN_V7.md).
Output: data/work/gt_layer1.parquet (sample_id, gt_<m>_vi, facts_all_json, n_facts_<m>)
"""
import json
import os
import re

import numpy as np
import pandas as pd

from common import WORK, fact, snap, to_json, work
from interpretations import interpret

MODULES = {  # module -> (heading, text when the module has no fact)
    "ohlcv": ("Diễn biến giá và kỹ thuật", "Không có tín hiệu kỹ thuật đáng chú ý."),
    "market": ("Thị trường, vĩ mô và dòng tiền", "Không có biến động thị trường hay vĩ mô đáng chú ý."),
    "news": ("Tin tức và truyền thông", "Không có tin doanh nghiệp đáng chú ý trong 5 phiên gần nhất."),
    "bctc": ("Kết quả kinh doanh (BCTC)", "Chưa có BCTC được công bố trước thời điểm dự báo."),
    "sector": ("Ngành và mặt bằng thị trường", "Không có diễn biến ngành hay độ rộng thị trường đáng chú ý."),
    "esg": ("Quản trị và ESG (BCTN)", "Chưa có báo cáo thường niên được xác minh ngày công bố tại thời điểm dự báo."),
    "memory": ("Bối cảnh lịch sử", None),  # no paragraph when nothing is worth recalling
}
MAX_FACTS = 4
MAX_EVENTS = 2  # news event sentences placed before the numeric news facts
NUM = re.compile(r"\d+(?:[.,]\d+)*")
DATE = re.compile(r"\b\d{2}/\d{2}/\d{4}\b|\b\d{2}/\d{4}\b|\bQ\d/\d{4}\b")


def key_numbers(phrase):
    """Numbers that carry the fact (dates and quarters removed)."""
    return set(NUM.findall(DATE.sub(" ", phrase))) - {"5", "20", "60", "252"}


def sentence(f, sample_id):
    clause = interpret(f, sample_id)
    phrase = f["phrase_vi"].rstrip(".")
    return f"{phrase}, {clause}" if clause else phrase


def text_extras(sk):
    """Qualitative text the numeric facts miss: what the news said (+ its mechanism) and the BCTC MD&A quote.

    News events come from the v6 selection (<= 3 articles, last 5 sessions, published <= 14:15 of t);
    the MD&A line is the BCTC team's audited quote from v5. Both already sit in the v6 prompt.
    """
    nb = work("news_by_sample").set_index("sample_id")["news_facts_json"]
    mech = snap("news_articles_input", ["article_id", "sum_transmission_vi"]).set_index("article_id")["sum_transmission_vi"]
    tb = work("tech_bctc_by_sample").set_index("sample_id")["bctc_pillar_vi"]
    news, mda, pseudo = {}, {}, {}
    gdir = {"positive": "+", "negative": "-"}
    for sid in sk["sample_id"]:
        arts = json.loads(nb.get(sid, "[]"))[:MAX_EVENTS]
        sents, seen, pf = [], set(), []
        for a in arts:  # skip an article whose figures were mostly already reported by the previous one
            nums = key_numbers(a["event_text"])
            if sents and nums and len(nums & seen) >= len(nums) / 2:
                continue
            seen |= nums
            sents.append(f"Tin ngày {pd.Timestamp(a['effective_trade_date']):%d/%m/%Y}: {a['event_text'].rstrip('.')}")
            pf.append(fact("news", "news_event", None, None, a["effective_trade_date"], f"news:{a['article_id']}",
                           sents[-1], None, gdir.get(a.get("growth_direction"))))
        if arts and isinstance(mech.get(arts[0]["article_id"]), str):
            sents.append("Cơ chế tác động theo phân tích tin tức: " + mech[arts[0]["article_id"]].strip().rstrip("."))
            pf[0]["phrase_vi"] += ". " + sents[-1]  # the mechanism travels with its article
        news[sid] = sents
        line = next((ln for ln in str(tb.get(sid, "")).split("\n") if "MD&A" in ln), None)
        mda[sid] = line.split(":", 1)[1].strip().rstrip(".") if line else None
        if mda[sid]:
            pf.append(fact("bctc", "bctc_mda", None, None, None, "bctc:v5_mda",
                           f"Giải trình của Ban Giám đốc (MD&A): {mda[sid]}", None, None))
        # text facts have no z-score: fixed percentiles put the first event near the top for the selector
        for f_, pct in zip(pf, ([0.95, 0.85] if pf and pf[0]["metric"] == "news_event" else []) + [0.6] * 3):
            f_.update(sal_pct=pct if f_["metric"] == "news_event" else 0.6, in_layer1=True)
        pseudo[sid] = pf
    return news, mda, pseudo


def shorten(q, limit=220):
    """Cut a quote at the last sentence end within `limit` characters (never mid-word)."""
    q = " ".join(q.split())
    if len(q) <= limit:
        return q.rstrip(".,;: ")
    cut = q.rfind(". ", 0, limit)
    return q[:cut] if cut > 60 else q[:limit].rsplit(" ", 1)[0].rstrip(".,;: ") + "…"


QUOTE_JUNK = re.compile(r"Chương \d|Ngày bổ nhiệm|Tỷ lệ sở hữu|Số lượng cổ phần|Mục lục|\(tiếp theo\)|Năm sinh|Trình độ chuyên môn", re.I)
TOC_RUN = re.compile(r"[a-zà-ỹ]\s+\d{1,3}\s+[A-ZÀ-Ỹ]")


DANGLING = {"là", "tăng", "giảm", "đạt", "của", "và", "với", "các", "những", "được", "cho", "tại", "theo", "từ", "như", "gồm"}


def junk_quote(q):
    """Leftover noise the ESG quality flags miss: table of contents ("…áp dụng 156 Phạm vi…"), board bios, number lists,
    and sentences cut at the source ("Tổng số nhân sự … là")."""
    words = q.split()
    if words and words[-1].lower().strip(".,;:") in DANGLING:
        return True
    digits = sum(w.strip(".,;:%()").isdigit() for w in words)
    return bool(QUOTE_JUNK.search(q)) or len(TOC_RUN.findall(q)) >= 2 or digits > 0.12 * max(len(words), 1)


def esg_extras(sk):
    """ESG paragraph text: governance snapshot of the as-of BCTN (v6, audited) + up to 2 clean BCTN quotes.

    Quotes come from esg_evidence_contexts_v32 (chunks pre-selected by the ESG module) but only chunks flagged
    `usable` by scripts/v7_esg_quality.py are kept (about 76% of BCTN quotes carry OCR noise), deduplicated.
    The as-of report is the v6 point-in-time mapping (verified publication date <= t).
    """
    eb = work("esg_by_sample").set_index("sample_id")[["esg_report_id", "esg_fiscal_year", "esg_pillar_vi"]]
    ctx = snap("esg_evidence_contexts_v32").set_index("report_id")["chunks_json"]
    clean = work("esg_evidence_clean").set_index("evidence_id")
    quotes = {}
    for rid, js in ctx.items():
        out, seen = [], set()
        for ch in (json.loads(js) if isinstance(js, str) else list(js or [])):
            if ch["evidence_id"] not in clean.index or not bool(clean.at[ch["evidence_id"], "usable"]):
                continue
            q = shorten(str(clean.at[ch["evidence_id"], "clean_quote"]))
            q = re.sub(r"\s+\S$", "", q).rstrip(".,;: ") if q and len(q.split()[-1]) == 1 else q  # dangling cut letter
            if q and not junk_quote(q) and q[:80].lower() not in seen:
                seen.add(q[:80].lower())
                out.append((int(ch["page"]), q))
            if len(out) == 2:
                break
        quotes[rid] = out
    lead, tail, pseudo = {}, {}, {}
    for sid in sk["sample_id"]:
        r = eb.loc[sid]
        lead[sid], tail[sid], pseudo[sid] = [], [], []
        if pd.isna(r["esg_report_id"]):
            continue
        fy = int(r["esg_fiscal_year"])
        lead[sid] = [re.sub(r"\s*\[SRC:[^\]]*\]", "", ln[2:]).rstrip(". ") for ln in r["esg_pillar_vi"].split("\n")
                     if ln.startswith("- ")]
        qs = quotes.get(r["esg_report_id"], [])
        tail[sid] = [f"Trích BCTN {fy} (tr. {pg}): «{q}»" for pg, q in qs]
        pf = [fact("esg", "esg_snapshot", None, None, f"FY{fy}", f"esg:{r['esg_report_id']}", ". ".join(lead[sid]), None, None)]
        pf += [fact("esg", "esg_quote", None, None, f"FY{fy}", f"esg:{r['esg_report_id']}:p{pg}", t, None, None)
               for (pg, _), t in zip(qs, tail[sid])]
        for f_ in pf:  # ESG rarely drives a 5-session move: low fixed percentiles for the selector
            f_.update(sal_pct=0.5 if f_["metric"] == "esg_snapshot" else 0.4, in_layer1=True)
        pseudo[sid] = pf
    return lead, tail, pseudo


def paragraph(facts, heading, empty, sample_id, lead=(), tail=()):
    """lead: text sentences placed first (news events, ESG snapshot); tail: quoted sentences placed last (MD&A, BCTN)."""
    kept, seen = [], set()
    for t in lead:
        seen |= key_numbers(t)  # a numeric fact repeating the event text is dropped below
    for f in sorted(facts, key=lambda x: -(x["salience"] or 0)):
        if lead and f["metric"] == "silent_move":
            continue  # "no company news" reads as a contradiction next to the event sentences of the same paragraph
        nums = key_numbers(f["phrase_vi"])
        if nums and nums <= seen:
            continue  # restates numbers already said
        kept.append(f)
        seen |= nums
        if len(kept) == MAX_FACTS:
            break
    parts = list(lead) + [sentence(f, sample_id) for f in kept] + list(tail)
    if not parts:
        return (f"{heading}: {empty}" if empty else None), kept
    return f"{heading}: " + ". ".join(parts) + ".", kept


def main():
    sk = work("skeleton")[["sample_id", "split"]]
    out = sk[["sample_id"]].copy()
    news_lead, mda_tail, text_facts = text_extras(sk)
    esg_lead, esg_tail, esg_facts = esg_extras(sk)
    all_facts = [[] for _ in range(len(sk))]
    for m, (heading, empty) in MODULES.items():
        f = work(f"feat_{m}")[["sample_id", f"facts_{m}"]]
        f = sk.merge(f, on="sample_id", how="left", validate="one_to_one")
        facts = []
        for s in f[f"facts_{m}"]:
            if isinstance(s, str):
                facts.append(json.loads(s))
            else:
                facts.append([])
        if m == "esg":  # BCTN quotes come from the cleaned contexts (esg_extras), not from the raw corpus
            facts = [[x for x in fs if not x["metric"].startswith("quote_")] for fs in facts]
        train_sal = np.sort([x["salience"] for fs, sp in zip(facts, f["split"]) if sp == "train"
                             for x in fs if x["salience"] is not None])
        texts, counts = [], []
        for i, fs in enumerate(facts):
            for x in fs:
                x["sal_pct"] = (None if x["salience"] is None
                                else round(float(np.searchsorted(train_sal, x["salience"], side="right")) / len(train_sal), 4))
            sid = f["sample_id"].iat[i]
            lead = news_lead[sid] if m == "news" else esg_lead[sid] if m == "esg" else ()
            tail = ([f"Giải trình của Ban Giám đốc (MD&A): {mda_tail[sid]}"] if m == "bctc" and mda_tail[sid]
                    else esg_tail[sid] if m == "esg" else ())
            text, kept = paragraph(fs, heading, empty, sid, lead=lead, tail=tail)
            texts.append(text)
            counts.append(len(kept))
            kept_ids = {id(x) for x in kept}
            all_facts[i].extend({**x, "in_layer1": id(x) in kept_ids} for x in fs)
        out[f"gt_{m}_vi"] = texts
        out[f"n_facts_{m}"] = counts
    for i, sid in enumerate(sk["sample_id"]):
        all_facts[i].extend(text_facts[sid] + esg_facts[sid])
    out["facts_all_json"] = [to_json(fs) for fs in all_facts]
    out.to_parquet(os.path.join(WORK, "gt_layer1.parquet"), index=False)
    print(len(out), "rows;", {m: int((out[f"n_facts_{m}"] > 0).sum()) for m in MODULES})


if __name__ == "__main__":
    main()
