"""Acceptance: the rebuilt chain must reproduce the training table on the 79,676 old samples.

    GT_WORK=work_ext python acceptance.py [--quick]

Compares <GT_WORK> with New_method_training/ready_to_train_v4_4.parquet stage by stage (JSON compared parsed):
facts_all_json (layer 1 after the v11/v12 patches), selected_facts_json, l2_input_json, fact_sheet_vi (exact string).
Rates overall, by split and for 2026-08-01..2026-09-16; a few diffs. Without --quick also per-module feat_* vs the
historical work dir (Data_GroundTruth/data/work_news_v2_3) to name the module behind a mismatch.
Writes <GT_WORK>/acceptance.json; exit code 1 when fact_sheet_vi is not 100 % equal.
"""
import json
import os
import sys

import pandas as pd

from common import WORK, work

V44 = os.path.expanduser("~/FPT_Capstone/New_method_training/ready_to_train_v4_4.parquet")
HIST = os.path.expanduser("~/FPT_Capstone/Data_Folder/Data_GroundTruth/data/work_news_v2_3")


def main():
    t = pd.read_parquet(V44, columns=["sample_id", "split", "date", "facts_all_json", "selected_facts_json",
                                      "l2_input_json", "fact_sheet_vi"]).set_index("sample_id")
    fs = work("fact_sheets").set_index("sample_id")
    l1 = work("gt_layer1").set_index("sample_id")["facts_all_json"]
    ids = t.index
    assert ids.isin(fs.index).all(), "old samples missing from the rebuild"
    eq = pd.DataFrame(index=ids)
    eq["facts_all_json"] = [json.loads(a) == json.loads(b) for a, b in zip(t.facts_all_json, l1.loc[ids])]
    eq["selected_facts_json"] = [json.loads(a) == json.loads(b) for a, b in zip(t.selected_facts_json, fs.loc[ids, "selected_facts_json"])]
    eq["l2_input_json"] = [json.loads(a) == json.loads(b) for a, b in zip(t.l2_input_json, fs.loc[ids, "l2_input_json"])]
    eq["fact_sheet_vi"] = (t.fact_sheet_vi.values == fs.loc[ids, "fact_sheet_vi"].values)
    d = pd.to_datetime(t["date"])
    groups = {"all": slice(None), **{s: (t.split == s).values for s in ["train", "val", "test", "embargo_1", "embargo_2"]},
              "2026-08-01..2026-09-16": ((d >= "2026-08-01") & (d <= "2026-09-16")).values}
    rep = {g: {"n": int(eq[m].shape[0]), **{c: round(float(eq[m][c].mean()), 6) for c in eq.columns}} for g, m in groups.items()}
    print(pd.DataFrame(rep).T.to_string())
    bad = eq.index[~eq.fact_sheet_vi]
    rep["n_fact_sheet_mismatch"] = int(len(bad))
    rep["mismatch_by_year"] = d[~eq.fact_sheet_vi.values].dt.year.value_counts().sort_index().to_dict()
    for sid in bad[:4]:
        print("\n---", sid, "\nV4_4:\n" + t.at[sid, "fact_sheet_vi"], "\nREBUILT:\n" + fs.at[sid, "fact_sheet_vi"])
    if "--quick" not in sys.argv and len(bad):
        # which layer-1 module differs from the historical run (work_news_v2_3, pre-patch facts)
        for m in ["ohlcv", "market", "news", "bctc", "sector", "esg", "memory"]:
            h = pd.read_parquet(os.path.join(HIST, f"feat_{m}.parquet"), columns=["sample_id", f"facts_{m}"]).set_index("sample_id")
            n = work(f"feat_{m}").set_index("sample_id").loc[h.index, f"facts_{m}"]
            same = []
            for a, b in zip(h[f"facts_{m}"], n):
                if isinstance(a, str) and isinstance(b, str):
                    same.append(json.loads(a) == json.loads(b))
                else:
                    same.append(a == b)
            rep[f"feat_{m}_equal_hist"] = round(sum(same) / len(same), 6)
            print(f"feat_{m} vs historical work_news_v2_3: {rep[f'feat_{m}_equal_hist']:.6f}")
    rep["mismatch_ids"] = list(bad)
    json.dump(rep, open(os.path.join(WORK, "acceptance.json"), "w"), indent=1, default=str)
    sys.exit(0 if len(bad) == 0 else 1)


if __name__ == "__main__":
    main()
