"""Layer-2 pilot: pick 300 samples (stratified label x split) and write LLM request batches of 10.

Each request carries only what the writer may use: ticker, session, the label scenario, and the facts chosen
by scripts/08_selector.py (phrase + interpretation clause, lens, direction). The label is given on purpose:
the explanation is the training target of the explanation head and must end with the labelled scenario,
but the facts were selected without it.
Output: data/work/l2_pilot/requests/batch_XX.json, data/work/l2_pilot/pilot_samples.parquet
With --all: every sample (79,676, all splits incl. embargo) -> data/work/l2_full/requests/batch_XXXX.json
"""
import json
import os
import sys

import pandas as pd

from common import WORK, work
from interpretations import interpret

N_PER_CELL, BATCH = 34, 10  # 3 labels x 3 splits x 34 = 306 -> first 300
SCENARIO = {1: "TĂNG GIÁ (vượt thị trường ≥ 1 điểm % trong 5 phiên tới)",
            0: "GIẢM GIÁ (kém thị trường ≥ 1 điểm % trong 5 phiên tới)",
            -1: "ĐI NGANG (chênh lệch với thị trường dưới 1 điểm % trong 5 phiên tới)"}
LENS_VI = {"now": "hiện tại", "past": "quá khứ", "around": "xung quanh"}
FULL = "--all" in sys.argv
OUT = os.path.join(WORK, "l2_full" if FULL else "l2_pilot")


def main():
    sk = work("skeleton")[["sample_id", "ticker", "date", "split", "label_direction"]]
    sel = work("gt_selected").set_index("sample_id")
    if FULL:
        # quota covers only part of the corpus per week: evaluation splits first, then train (shuffled within)
        done = set()
        for d in ("out", "out_p"):
            dd = os.path.join(OUT, d)
            for f in (os.listdir(dd) if os.path.isdir(dd) else []):
                if f.startswith("batch_") and f.endswith(".json"):
                    done |= {it["sample_id"] for it in json.load(open(os.path.join(dd, f), encoding="utf-8"))}
        prio = {"val": 0, "test": 1, "embargo_1": 2, "embargo_2": 2, "train": 3}
        picked = sk[~sk["sample_id"].isin(done)].sample(frac=1, random_state=42)
        picked = picked.assign(_p=picked["split"].map(prio)).sort_values("_p", kind="stable").drop(columns="_p")
        print("already done:", len(done))
    else:
        sk = sk[sk["split"].isin(["train", "val", "test"])]
        picked = (sk.groupby(["label_direction", "split"], group_keys=False)
                    .apply(lambda d: d.sample(N_PER_CELL, random_state=42))
                    .sample(frac=1, random_state=42).head(300))
    req_dir = os.path.join(OUT, "requests_p" if FULL else "requests")
    os.makedirs(req_dir, exist_ok=True)
    reqs = []
    for r in picked.itertuples():
        facts = json.loads(sel.loc[r.sample_id, "selected_facts_json"])
        items = []
        for f in facts:
            clause = interpret(f, r.sample_id) if f["metric"] not in ("news_event", "bctc_mda", "esg_snapshot", "esg_quote") else None
            items.append({"goc_nhin": LENS_VI[f["lens"]], "chieu": f["direction"] or "trung tính",
                          "du_kien": f["phrase_vi"].rstrip(".") + (f", {clause}" if clause else "")})
        dirs = [f["direction"] for f in facts if f["direction"]]
        against = ((r.label_direction == 1 and dirs.count("-") > dirs.count("+"))
                   or (r.label_direction == 0 and dirs.count("+") > dirs.count("-")))
        reqs.append({"sample_id": r.sample_id, "ma": r.ticker, "phien": f"{r.date:%d/%m/%Y}",
                     "kich_ban": SCENARIO[r.label_direction], "nguoc_kich_ban": bool(against), "du_kien": items})
    for i in range(0, len(reqs), BATCH):
        name = f"batch_{i // BATCH:04d}.json" if FULL else f"batch_{i // BATCH:02d}.json"
        json.dump(reqs[i:i + BATCH], open(os.path.join(req_dir, name), "w"),
                  ensure_ascii=False, indent=1)
    picked.to_parquet(os.path.join(OUT, "samples.parquet" if FULL else "pilot_samples.parquet"), index=False)
    print(len(reqs), "requests in", (len(reqs) + BATCH - 1) // BATCH, "batches;",
          picked.groupby(["label_direction", "split"]).size().to_dict())


if __name__ == "__main__":
    main()
