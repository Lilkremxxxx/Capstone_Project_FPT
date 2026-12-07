"""Chấm test MỘT LẦN cho T1 head 1 (HANDOFF_T1_TEST_20261120; cách chấm ghi ở runs/FROZEN.md, mục bổ sung 20/11).
python t1/score_t1_test_once.py --runs v4_run1 v4_run1_s1 v4_run1_s2   -> runs/t1/T1_TEST_ONCE.{md,csv}
Dùng lại auc_s + paired_boot của run_xs.py (laptop_head1_xs). Điểm xếp hạng = p_up - p_down.
"""
import argparse, os, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import matthews_corrcoef

ROOT = Path(__file__).resolve().parents[1]
XS = ROOT / "experiments" / "laptop_head1_xs"
if os.environ.get("FINSTAR_D3") != "1":  # frozen protocol: the test split is scored once (runs/FROZEN.md)
    raise SystemExit("this scores the TEST split once: set FINSTAR_D3=1 only for that run")
for v in ("FINSTAR_PARQUET", "FINSTAR_LABEL_TABLE", "FINSTAR_MHQC_FTEST"):
    if not os.environ.get(v):
        raise SystemExit(f"set {v}: FINSTAR_PARQUET = ready_to_train_v4_4.parquet, FINSTAR_LABEL_TABLE = "
                         "finstar_train_table_v4.parquet, FINSTAR_MHQC_FTEST = MHQc_Ftest.parquet (see REPRODUCIBILITY.md)")
sys.path[:0] = [str(XS), str(XS.parent / "laptop_head1")]
import run_xs as R  # noqa: E402

MHQC = Path(os.environ["FINSTAR_MHQC_FTEST"])  # historical walk-forward MHQc test predictions
LAB = pd.read_parquet(os.environ["FINSTAR_LABEL_TABLE"],
                      columns=["sample_id", "split", "date", "label_direction"]).drop_duplicates("sample_id").set_index("sample_id")


def scores(p, split):
    d = pd.read_parquet(p)
    d = d[d["sample_id"].isin(LAB.index[LAB["split"] == split])].set_index("sample_id")
    return d["p_up"] - d["p_down"], d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--tag", default="", help="hậu tố file ra, vd _s3 (không ghi đè số chính)")
    args = ap.parse_args(); runs = args.runs
    mhqc = pd.read_parquet(MHQC)
    mh = mhqc.set_index("sample_id")["score"]
    rows, prows, S = [], [], {}
    for split in ("val", "test"):
        for r in runs:
            s, d = scores(ROOT / "runs" / f"preds_t1_{r}.parquet", split)
            S[split, r] = s
        ranks = []
        for run_name in runs:
            first_score = S[split, run_name].groupby(level=0).first()  # một dòng mỗi sample_id
            ranks.append(first_score.rank(pct=True))
        S[split, "mean_seeds"] = pd.concat(ranks, axis=1).mean(1)
    for split in ("val", "test"):
        ids = S[split, runs[0]].index
        if split == "test":
            assert set(ids) == set(mh.index) and len(ids) == 13959, (len(ids), len(mh))
        y = LAB.loc[ids, "label_direction"].to_numpy(); dt = pd.to_datetime(LAB.loc[ids, "date"]).to_numpy()
        for k in [*runs, "mean_seeds"]:
            v = S[split, k].loc[ids].to_numpy()
            lo, hi = R.paired_boot(y, dt, v, np.zeros(len(v)))
            row = {"split": split, "model": k, "AUC": round(R.auc_s(y, v), 5), "ci_lo": round(.5 + lo, 5), "ci_hi": round(.5 + hi, 5), "n": len(ids)}
            if k != "mean_seeds":
                _, d = scores(ROOT / "runs" / f"preds_t1_{k}.parquet", split)
                pc = d.loc[ids, ["p_flat", "p_down", "p_up"]].to_numpy()
                row["MCC3"] = round(float(matthews_corrcoef(np.searchsorted([-1, 0, 1], y), pc.argmax(1))), 5)
            rows.append(row)
            if split == "test":
                m = mh.loc[ids].to_numpy(); lo, hi = R.paired_boot(y, dt, v, m)
                d_auc = R.auc_s(y, v) - R.auc_s(y, m)
                prows.append({"model": k, "vs": "MHQc", "d_auc": round(d_auc, 5), "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
        if split == "test":
            m = mh.loc[ids].to_numpy(); lo, hi = R.paired_boot(y, dt, m, np.zeros(len(m)))
            rows.append({"split": "test", "model": "MHQc", "AUC": round(R.auc_s(y, m), 5), "ci_lo": round(.5 + lo, 5), "ci_hi": round(.5 + hi, 5), "n": len(ids)})
    a, b = pd.DataFrame(rows), pd.DataFrame(prows)
    out = ROOT / "runs" / "t1"
    pd.concat([a.assign(table="auc"), b.assign(table="paired")]).to_csv(out / f"T1_TEST_ONCE{args.tag}.csv", index=False)
    auc_table = a.to_markdown(index=False)
    paired_table = b.to_markdown(index=False)
    md_text = ("# T1 head 1: chấm test một lần (20/11/2026)\n\nAUC UP/DOWN (bỏ FLAT), CI bootstrap khối 5 phiên. Điểm = p_up − p_down.\n\n"
               + auc_table + "\n\nSo cặp với MHQc (test, d_auc = T1 − MHQc):\n\n" + paired_table + "\n")
    (out / f"T1_TEST_ONCE{args.tag}.md").write_text(md_text, encoding="utf-8")
    print(a.to_string(), b.to_string(), sep="\n")


if __name__ == "__main__":
    main()
