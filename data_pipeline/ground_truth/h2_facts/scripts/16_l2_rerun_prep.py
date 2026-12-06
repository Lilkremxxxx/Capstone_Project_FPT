"""Layer 2 for a rebuild on another snapshot (e.g. News V2.3): rerun the LLM only where its input changed.

    GT_SNAPSHOT=snapshot_20261021_news_v2_3 GT_WORK=work_news_v2_3 python 16_l2_rerun_prep.py

Reads the new data/<GT_WORK>/gt_selected.parquet and the v7 layer-2 tables in data/work/l2_full/
(l2_requests.parquet, l2_outputs.parquet). Writes data/<GT_WORK>/l2_full/:
  requests/batch_*.json    the new request of every sample (same format as 10_l2_requests.py)
  requests_p/batch_*.json  only the samples whose request differs from v7 -> run 13_l2_run_fast.py on these
  out/, out_fix/           the v7 answers of the unchanged samples (same request => the v7 text stays valid)
  changed.parquet          sample_id, split of the samples to rerun
Then: 13_l2_run_fast.py --req .../requests_p --out .../out_p, 14_l2_pack.py, 15_finalize.py (GT_VERSION=v8).
"""
import json
import os

import pandas as pd

from common import ROOT, WORK, work
from interpretations import interpret

# GT_L2_BASE = the layer-2 version to diff against (dir with l2_requests/l2_outputs.parquet); default v7.
# GT v9 (labels v4): GT_WORK=work_labels_v4 GT_L2_BASE=data/work_news_v2_3/l2_v8_packed (14_l2_pack.py output of v8)
V7 = os.path.join(ROOT, os.environ.get("GT_L2_BASE", os.path.join("data", "work", "l2_full")))
L2 = os.path.join(WORK, "l2_full")
BATCH = 10
# identical to 10_l2_requests.py (kept in one place there; imported by value to avoid running its main)
_spec = __import__("importlib.util").util.spec_from_file_location("l2req", os.path.join(ROOT, "scripts", "10_l2_requests.py"))
l2req = __import__("importlib.util").util.module_from_spec(_spec)
_spec.loader.exec_module(l2req)


def request(r, facts):
    """One request, as in 10_l2_requests.main."""
    items = []
    for f in facts:
        clause = interpret(f, r.sample_id) if f["metric"] not in ("news_event", "bctc_mda", "esg_snapshot", "esg_quote") else None
        items.append({"goc_nhin": l2req.LENS_VI[f["lens"]], "chieu": f["direction"] or "trung tính",
                      "du_kien": f["phrase_vi"].rstrip(".") + (f", {clause}" if clause else "")})
    dirs = [f["direction"] for f in facts if f["direction"]]
    against = ((r.label_direction == 1 and dirs.count("-") > dirs.count("+"))
               or (r.label_direction == 0 and dirs.count("+") > dirs.count("-")))
    return {"sample_id": r.sample_id, "ma": r.ticker, "phien": f"{r.date:%d/%m/%Y}",
            "kich_ban": l2req.SCENARIO[r.label_direction], "nguoc_kich_ban": bool(against), "du_kien": items}


def dump(items, d, prefix="batch_"):
    os.makedirs(d, exist_ok=True)
    for i in range(0, len(items), BATCH):
        json.dump(items[i:i + BATCH], open(os.path.join(d, f"{prefix}{i // BATCH:04d}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)


def main():
    assert os.path.abspath(WORK) != os.path.abspath(os.path.join(ROOT, "data", "work")), "set GT_WORK (would overwrite v7)"
    sk = work("skeleton")[["sample_id", "ticker", "date", "split", "label_direction"]]
    sel = work("gt_selected").set_index("sample_id")
    reqs = [request(r, json.loads(sel.loc[r.sample_id, "selected_facts_json"])) for r in sk.itertuples()]

    old = pd.read_parquet(os.path.join(V7, "l2_requests.parquet")).set_index("sample_id")
    key = lambda q: (q["kich_ban"], bool(q["nguoc_kich_ban"]), json.dumps(q["du_kien"], ensure_ascii=False))
    changed = [q for q in reqs if key(q) != (old.loc[q["sample_id"], "kich_ban"], bool(old.loc[q["sample_id"], "nguoc_kich_ban"]),
                                             old.loc[q["sample_id"], "du_kien_json"])]
    ch_ids = {q["sample_id"] for q in changed}

    split_rank = {"val": 0, "test": 1, "embargo_1": 2, "embargo_2": 2, "train": 3}  # evaluation splits first
    sp = dict(zip(sk.sample_id, sk.split))
    changed.sort(key=lambda q: (split_rank[sp[q["sample_id"]]], q["sample_id"]))
    dump(reqs, os.path.join(L2, "requests"))
    dump(changed, os.path.join(L2, "requests_p"))

    outs = pd.read_parquet(os.path.join(V7, "l2_outputs.parquet"))
    keep = outs[~outs["sample_id"].isin(ch_ids)]
    for src, d in (("first", "out"), ("out_fix", "out_fix")):
        part = keep[(keep.src_dir == "out_fix") if src == "out_fix" else (keep.src_dir != "out_fix")]
        dump([{"sample_id": s, "giai_thich": t} for s, t in zip(part.sample_id, part.giai_thich)],
             os.path.join(L2, d), prefix="batch_v7_")
    pd.DataFrame({"sample_id": sorted(ch_ids)}).assign(split=lambda d: d.sample_id.map(sp)).to_parquet(
        os.path.join(L2, "changed.parquet"), index=False)
    print(f"requests {len(reqs)}; changed {len(ch_ids)} -> requests_p ({(len(changed) + BATCH - 1) // BATCH} batches); "
          f"v7 answers kept {len(keep)} for {keep.sample_id.nunique()} samples;",
          pd.Series([sp[s] for s in ch_ids]).value_counts().to_dict())


if __name__ == "__main__":
    main()
