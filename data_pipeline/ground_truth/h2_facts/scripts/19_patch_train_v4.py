"""ready_to_train_v4_1 = the team's ready_to_train_v4 + the layer-2 explanations rewritten for the label-v4 changes.

    GT_WORK=work_labels_v4 python 19_patch_train_v4.py
Inputs: New_method_training/ready_to_train_v4.parquet (+ manifest) and data/ground_truth_final_v9.parquet
(17_build_final.py --version v9). Only the samples in l2_full/changed.parquet (label v4 != label v3) take the v9
explanation columns; head2_mask there = the 17_build_final rule (audit_ok, not a template, <= 960 tokens) instead of
v4's "label unchanged". Every other row must already equal v9 (checked), so the table differs from v4 only there.
Output: New_method_training/ready_to_train_v4_1.parquet + .manifest.json
"""
import hashlib
import json
import os

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from common import ROOT, WORK

DIR = os.path.join(os.path.dirname(ROOT), "New_method_training")
SRC = os.path.join(DIR, "ready_to_train_v4.parquet")
DST = os.path.join(DIR, "ready_to_train_v4_1.parquet")
GT = os.path.join(ROOT, "data", "ground_truth_final_v9.parquet")
COLS = ["explanation_vi", "explanation_source", "audit_ok", "audit_failed", "n_words", "nguoc_kich_ban", "kich_ban",
        "n_tokens_explanation", "extra_word_not_in_facts", "head2_mask"]
SAME = ["label_direction", "l2_input_json", "fact_sheet_vi", "n_tokens_fact_sheet"]  # must already agree everywhere


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    man = json.load(open(SRC.replace(".parquet", ".manifest.json"), encoding="utf-8"))
    assert sha256(SRC) == man["sha256"], "ready_to_train_v4.parquet differs from its manifest"
    t = pd.read_parquet(SRC)
    g = pd.read_parquet(GT, columns=["sample_id"] + COLS + SAME).set_index("sample_id").loc[t["sample_id"]]
    changed = set(pd.read_parquet(os.path.join(WORK, "l2_full", "changed.parquet"))["sample_id"])
    ch = t["sample_id"].isin(changed).to_numpy()
    assert ch.sum() == (t["label_direction"] != t["label_v3_old"]).sum() == len(changed)

    for c in SAME:
        assert (t[c].to_numpy() == g[c].to_numpy()).all(), f"{c}: v4 table and GT v9 disagree"
    for c in COLS:  # unchanged samples: v9 = v8 text; v4 already holds it (head2_mask there = v3 mask)
        assert (t.loc[~ch, c].to_numpy() == g.loc[~ch, c].to_numpy()).all(), f"{c}: unchanged rows differ"
        t.loc[ch, c] = g.loc[ch, c].to_numpy().astype(t[c].dtype)

    schema = pq.read_schema(SRC)  # keep the source's physical types (large_string), not this pandas' defaults
    pq.write_table(pa.Table.from_pandas(t, preserve_index=False).cast(schema), DST)
    h2 = t["head2_mask"].to_numpy()
    rw = t[ch]
    out = dict(man, version="finstar_train_table_v4_1", sha256=sha256(DST), cols=t.shape[1])
    out["built_from"] = dict(man["built_from"], table_v4=man["sha256"], ground_truth_final_v9=sha256(GT))
    out["head2_mask"] = {"v3": man["head2_mask"]["v3"], "v4": man["head2_mask"]["v4"], "v4_1": int(h2.sum()),
                         "rule": "label unchanged: v3 head2_mask; label changed (rewritten in GT v9): audit_ok & "
                                 "not template & fact_sheet + explanation tokens <= 960"}
    out["rewritten"] = {"n": int(ch.sum()), "by_split": rw["split"].value_counts().to_dict(),
                        "source": rw["explanation_source"].value_counts().to_dict(),
                        "audit_ok": round(float(rw["audit_ok"].mean()), 4),
                        "head2_mask": int(rw["head2_mask"].sum())}
    json.dump(out, open(DST.replace(".parquet", ".manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("sha256", "head2_mask", "rewritten")}, ensure_ascii=False, indent=1))
    print("head2_mask by split:", t[h2].split.value_counts().to_dict(), "| NaN-free:", not t[COLS].isna().any().any())


if __name__ == "__main__":
    main()
