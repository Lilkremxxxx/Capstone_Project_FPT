"""Pack the per-batch layer-2 JSON files (one file per 10-sample call, needed by the resumable runner) into two tables.

    python 14_l2_pack.py
Output (data/work/l2_full/):
  l2_requests.parquet  one row per sample: sample_id, ma, phien, kich_ban, nguoc_kich_ban, du_kien_json
  l2_outputs.parquet   one row per LLM answer: sample_id, giai_thich, src_dir (out / out_p = first attempt,
                       out_fix = rerun of the samples that failed the audit), src_file
  runs_out.tsv, runs_out_p.tsv  call logs of the two runs
The batch folders stay on the working machine (the runner resumes from them); the hand-off copy keeps only these.
"""
import glob
import json
import os
import shutil

import pandas as pd

from common import WORK

L2 = os.path.join(WORK, "l2_full")


def read_batches(d):
    for f in sorted(glob.glob(os.path.join(L2, d, "batch_*.json"))):
        for it in json.load(open(f, encoding="utf-8")):
            yield os.path.basename(f), it


def main():
    req = {}
    for d in ("requests", "requests_p"):  # requests_p is the live set; it wins for a sample present in both
        for _, r in read_batches(d):
            req[r["sample_id"]] = {"sample_id": r["sample_id"], "ma": r["ma"], "phien": r["phien"],
                                   "kich_ban": r["kich_ban"], "nguoc_kich_ban": bool(r["nguoc_kich_ban"]),
                                   "du_kien_json": json.dumps(r["du_kien"], ensure_ascii=False)}
    rq = pd.DataFrame(list(req.values()))
    rows = [{"sample_id": it["sample_id"], "giai_thich": it["giai_thich"], "src_dir": d, "src_file": f}
            for d in ("out", "out_p", "out_fix") for f, it in read_batches(d)]
    out = pd.DataFrame(rows)
    first = out[out.src_dir != "out_fix"]
    n_dup = int(first.duplicated("sample_id").sum())
    out = out.drop_duplicates(["sample_id", "src_dir"], keep="last")
    assert out["sample_id"].isin(rq["sample_id"]).all(), "output without a request"
    rq.to_parquet(os.path.join(L2, "l2_requests.parquet"), index=False)
    out.to_parquet(os.path.join(L2, "l2_outputs.parquet"), index=False)
    for d in ("out", "out_p", "out_fix"):
        src = os.path.join(L2, d, "runs.tsv")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(L2, f"runs_{d}.tsv"))
    print(f"requests {len(rq)}, answers {len(out)} (first attempt {first.sample_id.nunique()}, duplicates {n_dup}; "
          f"reruns {int((out.src_dir == 'out_fix').sum())}), samples without answer {len(rq) - out.sample_id.nunique()}")


if __name__ == "__main__":
    main()
