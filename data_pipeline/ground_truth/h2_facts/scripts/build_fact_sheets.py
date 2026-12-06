"""Head-2 input text (fact_sheet_vi) of every sample, from <GT_WORK>/gt_selected.parquet. No LLM.

    GT_WORK=work_ext python build_fact_sheets.py [--seal 2026-10-27 [--seal-from 2026-10-22]]

Items = the layer-2 request of 16_l2_rerun_prep.request (goc_nhin, chieu, du_kien = phrase + interpretation clause),
text = 17_build_final.fact_sheet. The label is not needed (it only sets kich_ban / nguoc_kich_ban).
Writes <GT_WORK>/fact_sheets.parquet (all samples). With --seal D: live/fact_sheets_D.parquet (ticker, date, sample_id,
fact_sheet_vi; rewritten), plus every live session in [--seal-from, D) without a file yet (never rewritten), then
live_fact_sheets.parquet = all sealed days.
"""
import argparse
import importlib.util
import json
import os

import pandas as pd

from common import ROOT, WORK, work
from interpretations import interpret


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace(".", "_"), os.path.join(ROOT, "scripts", name))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


l2req, final = load("10_l2_requests.py"), load("17_build_final.py")
LIVE = os.path.join(ROOT, "live")
NO_CLAUSE = ("news_event", "bctc_mda", "esg_snapshot", "esg_quote")


def item(f, sid):
    clause = interpret(f, sid) if f["metric"] not in NO_CLAUSE else None  # sample_id only seeds the wording
    return {"goc_nhin": l2req.LENS_VI[f["lens"]], "chieu": f["direction"] or "trung tính",
            "du_kien": f["phrase_vi"].rstrip(".") + (f", {clause}" if clause else "")}


def items(facts, sid):
    return [item(f, sid) for f in facts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seal", help="session D: write live/fact_sheets_D.parquet")
    ap.add_argument("--seal-from", help="also seal earlier live sessions from this date that have no file yet")
    a = ap.parse_args()
    sk = work("skeleton")[["sample_id", "ticker", "date", "split"]]
    sel = work("gt_selected").set_index("sample_id")["selected_facts_json"]
    sk["l2_input_json"] = [json.dumps(items(json.loads(sel[s]), s), ensure_ascii=False) for s in sk.sample_id]
    sk["fact_sheet_vi"] = [final.fact_sheet(r) for r in sk.itertuples()]
    sk["selected_facts_json"] = sk.sample_id.map(sel)
    sk.to_parquet(os.path.join(WORK, "fact_sheets.parquet"), index=False)
    print(len(sk), "fact sheets ->", os.path.join(WORK, "fact_sheets.parquet"))
    if a.seal:
        until = pd.Timestamp(a.seal)
        lo = pd.Timestamp(a.seal_from or a.seal)
        live = sk[(sk.split == "live") & (sk.date >= lo) & (sk.date <= until)][["ticker", "date", "sample_id", "fact_sheet_vi", "selected_facts_json"]]
        assert (live.date == until).sum() >= 47, f"fewer than 47 live samples on {until:%Y-%m-%d}"
        os.makedirs(LIVE, exist_ok=True)
        for d, g in live.groupby("date"):
            p = os.path.join(LIVE, f"fact_sheets_{d:%Y%m%d}.parquet")
            if d == until or not os.path.exists(p):  # earlier sealed days stay as they were used
                g.sort_values("ticker").reset_index(drop=True).to_parquet(p, index=False)
                print("sealed", len(g), "->", p)
        allp = sorted(f for f in os.listdir(LIVE) if f.startswith("fact_sheets_") and f.endswith(".parquet"))
        out = pd.concat([pd.read_parquet(os.path.join(LIVE, f)) for f in allp], ignore_index=True)
        out.to_parquet(os.path.join(ROOT, "live_fact_sheets.parquet"), index=False)
        print(len(out), "rows in live_fact_sheets.parquet:", out.groupby("date").size().to_dict())


if __name__ == "__main__":
    main()
