"""Work dir for ground truth v9 = GT v8 (News V2.3) with the head-1 labels v4 of the team (New_method_training).

    python 18_labels_v4_work.py
Makes data/work_labels_v4/: every v8 work file as a symlink to data/work_news_v2_3/, except skeleton.parquet and
ground_truth_v6.parquet, whose label_direction / excess_return_5d / forward_return_5d come from ready_to_train_v4
(rows with head1_mask = 0 keep their v3 values there, so they keep them here too). The selected facts do not depend on
the label, so only the scenario (kich_ban, nguoc_kich_ban) of the layer-2 request changes. Then:
    GT_WORK=work_labels_v4 GT_L2_BASE=data/work_news_v2_3/l2_v8_packed python 16_l2_rerun_prep.py
"""
import os

import pandas as pd

from common import ROOT

SRC = os.path.join(ROOT, "data", "work_news_v2_3")
DST = os.path.join(ROOT, "data", "work_labels_v4")
V4 = os.path.join(os.path.dirname(ROOT), "New_method_training", "ready_to_train_v4.parquet")
LABEL_COLS = ["label_direction", "excess_return_5d", "forward_return_5d"]
PATCHED = ["skeleton.parquet", "ground_truth_v6.parquet"]


def main():
    os.makedirs(DST, exist_ok=True)
    for f in sorted(os.listdir(SRC)):
        if f.endswith(".parquet") and f not in PATCHED and not os.path.exists(os.path.join(DST, f)):
            os.symlink(os.path.join(SRC, f), os.path.join(DST, f))
    v4 = pd.read_parquet(V4, columns=["sample_id", "label_v3_old"] + LABEL_COLS).set_index("sample_id")
    for f in PATCHED:
        df = pd.read_parquet(os.path.join(SRC, f))
        assert (df.label_direction.values == v4.loc[df.sample_id, "label_v3_old"].values).all(), f"{f}: not the v3 labels"
        for c in LABEL_COLS:
            df[c] = v4.loc[df.sample_id, c].values.astype(df[c].dtype)
        df.to_parquet(os.path.join(DST, f), index=False)
        print(f, len(df), "label changed:", int((df.label_direction.values != v4.loc[df.sample_id, "label_v3_old"].values).sum()))


if __name__ == "__main__":
    main()
