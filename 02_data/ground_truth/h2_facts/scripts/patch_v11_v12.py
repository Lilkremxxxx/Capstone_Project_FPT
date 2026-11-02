"""Layer-1 fixes of GT v11 and v12, applied to <GT_WORK>/gt_layer1.parquet the way they were applied to the training data.

    GT_WORK=work_ext python patch_v11_v12.py

GT v11/v12 did not rerun layer 1: 23_gt_v11_work.py and 27_gt_v12_work.py patched facts_all_json of the existing
gt_layer1 (sal_pct untouched). The module-level fixes in code_v4/gt_v11/v7_feat_market.py and gt_v12/{06_layer1,
v7_feat_sector}.py would change the train salience pools, so this chain runs the pre-fix modules and these patches:
  v11  foreign_room_pct facts: direction None (23_gt_v11_work.main.fix)
  v12  drop bctc_mda facts matching common.BOILERPLATE_MDA and breadth_* facts contradicting their count (27.keep)
Rewrites gt_layer1.parquet in GT_WORK (idempotent).
"""
import importlib.util
import json
import os

import pandas as pd

from common import WORK, to_json

_spec = importlib.util.spec_from_file_location(
    "gt12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "orig_v11_v12", "27_gt_v12_work.py"))
gt12 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gt12)


def fix(js, n):
    out = []
    for f in json.loads(js):
        if f["metric"] == "foreign_room_pct" and f["direction"] is not None:
            f["direction"] = None
            n["room"] += 1
        if gt12.keep(f):
            out.append(f)
        else:
            n["mda" if f["metric"] == "bctc_mda" else "breadth"] += 1
    return to_json(out)


def main():
    p = os.path.join(WORK, "gt_layer1.parquet")
    g = pd.read_parquet(p)
    n = {"room": 0, "mda": 0, "breadth": 0}
    g["facts_all_json"] = [fix(js, n) for js in g["facts_all_json"]]
    g.to_parquet(p, index=False)
    print("gt_layer1:", len(g), "rows; patched:", n)


if __name__ == "__main__":
    main()
