"""Cross-modal fact selector: the 4-6 facts the final (layer 2) explanation should talk about.

Rules, applied per sample WITHOUT looking at the label:
  1. three lenses of an analyst: "now" (the company today), "past" (history / precedents / memory),
     "around" (sector, market, macro). Each lens gets its most salient fact if that fact is notable
     (sal_pct >= LENS_MIN);
  2. fill up to MAX_SELECT by sal_pct, at most MAX_PER_MODALITY per modality, skipping facts whose numbers
     were already said;
  3. counter-evidence: if every directional pick points the same way and an opposite fact exists
     (sal_pct >= COUNTER_MIN), it replaces the weakest pick that no lens depends on.
  0. (GT v10) risk priority, only when <GT_WORK>/risk_facts.parquet exists (scripts/21_risk_facts.py): "must"
     facts (legal-penalty press of any direction, HOSE court notices in the last 5 sessions) are always taken first;
     "should" facts (HOSE warning status, criminal case, bond / debt distress) next, while fewer than MAX_RISK risk
     facts are in. They ignore LENS_MIN / MAX_PER_MODALITY, and the counter-evidence rule never drops them. A legal
     article that layer 1 already has (any of its `alt_spans`) is taken as that fact, with the "-" direction of the risk fact.
     Each risk fact keeps `risk_kind` and its text starts with the risk tag ("[RỦI RO PHÁP LÝ] ...").
sal_pct = salience percentile within the module on the train split (scripts/06_layer1.py).
Output: data/work/gt_selected.parquet (sample_id, selected_facts_json, lenses, has_counter, n_selected, n_risk)
"""
import json
import os
import re

import pandas as pd

from common import WORK, to_json, work

MAX_SELECT, MAX_PER_MODALITY, LENS_MIN, COUNTER_MIN = 6, 2, 0.5, 0.3
MAX_RISK = 2  # "should" risk facts only fill up to this; "must" facts are always taken
PAST_METRICS = {"rebound_3y_trough", "dd_peak756", "hi252", "lo252", "new_hi252", "new_lo252", "npat_streak"}
NUM = re.compile(r"\d+(?:[.,]\d+)*")
DATE = re.compile(r"\b\d{2}/\d{2}/\d{4}\b|\b\d{2}/\d{4}\b|\bQ\d/\d{4}\b")


def lens(f):
    m, mod = f["metric"], f["modality"]
    if mod == "memory" or m.startswith(("hist_", "precedent")) or m in PAST_METRICS:
        return "past"
    if mod in ("market", "sector") and not m.startswith("foreign_") or m == "context_news_count":
        return "around"
    return "now"


def nums(f):
    return set(NUM.findall(DATE.sub(" ", f["phrase_vi"]))) - {"5", "20", "60", "252"}


def select(facts, risk=()):
    cands = sorted((f for f in facts if f.get("sal_pct") is not None), key=lambda f: -f["sal_pct"])
    picked, seen, per_mod, needed = [], set(), {}, set()

    def ok(f):
        n = nums(f)
        return f not in picked and per_mod.get(f["modality"], 0) < MAX_PER_MODALITY and not (n and n <= seen)

    def take(f):
        picked.append(f)
        seen.update(nums(f))
        per_mod[f["modality"]] = per_mod.get(f["modality"], 0) + 1

    by_span = {f["source_span"]: f for f in cands}
    for r in risk:                                                # rule 0
        if r["risk"] == "should" and len(picked) >= MAX_RISK:
            continue
        f = next((by_span[s] for s in r.get("alt_spans", [r["source_span"]]) if s in by_span), None)
        f = {**f, "direction": r["direction"]} if f else {**r, "sal_pct": 1.0, "in_layer1": False}
        cands = [c for c in cands if c["source_span"] != f["source_span"]]
        f = {k: v for k, v in f.items() if k not in ("risk", "risk_tag", "alt_spans")}
        f.update(risk_kind=r["risk_kind"], phrase_vi=f"{r['risk_tag']} {f['phrase_vi']}")
        take(f)
        needed.add(id(f))
    n_risk = len(picked)
    if n_risk:  # "moved without company news" would contradict the disclosure just taken
        cands = [c for c in cands if c["metric"] != "silent_move"]
    for ln in ("now", "past", "around"):                          # rule 1
        best = next((f for f in cands if lens(f) == ln and f["sal_pct"] >= LENS_MIN and ok(f)), None)
        if best:
            take(best)
            needed.add(id(best))
    for f in cands:                                               # rule 2
        if len(picked) >= MAX_SELECT:
            break
        if ok(f):
            take(f)
    dirs = {f["direction"] for f in picked if f["direction"]}      # rule 3
    has_counter = len(dirs) > 1
    if len(dirs) == 1:
        opposite = "-" if dirs == {"+"} else "+"
        counter = next((f for f in cands if f["direction"] == opposite and f["sal_pct"] >= COUNTER_MIN
                        and f not in picked and not (nums(f) and nums(f) <= seen)), None)
        if counter:
            if len(picked) >= MAX_SELECT:
                spare = [f for f in picked if id(f) not in needed]
                if spare:
                    picked.remove(min(spare, key=lambda f: f["sal_pct"]))
            if len(picked) < MAX_SELECT:
                picked.append(counter)
                has_counter = True
    order = {"now": 0, "around": 1, "past": 2}
    picked.sort(key=lambda f: (order[lens(f)], -f["sal_pct"]))
    return [{**f, "lens": lens(f)} for f in picked], has_counter, n_risk


def main():
    g = work("gt_layer1")[["sample_id", "facts_all_json"]]
    rp = os.path.join(WORK, "risk_facts.parquet")
    risk = pd.read_parquet(rp).set_index("sample_id")["risk_facts_json"].to_dict() if os.path.exists(rp) else {}
    rows = []
    for sid, js in zip(g["sample_id"], g["facts_all_json"]):
        sel, has_counter, n_risk = select(json.loads(js), json.loads(risk.get(sid, "[]")))
        rows.append({"sample_id": sid, "selected_facts_json": to_json(sel),
                     "lenses": ",".join(sorted({f["lens"] for f in sel})), "has_counter": has_counter,
                     "n_selected": len(sel), "n_risk": n_risk})
    out = pd.DataFrame(rows)
    out.to_parquet(os.path.join(WORK, "gt_selected.parquet"), index=False)
    print(len(out), "rows; mean selected", round(out.n_selected.mean(), 2), "; risk facts in", int((out.n_risk > 0).sum()),
          "samples (risk table", "found)" if risk else "absent)")


if __name__ == "__main__":
    main()
