"""Ensemble LightGBM + PatchTST (+ GRU) bằng trung bình hạng trong ngày (NHAT_KY_LAPTOP.md §13).

python ensemble.py  ->  results/laptop/head1_xs/ensemble.csv + preds/ENS{2,3}_<fold>.parquet
"""
import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, matthews_corrcoef, roc_auc_score

import run_xs as R

H = R.TASK / "results/laptop/head1"
COMP = {"lgbm": lambda f: [R.OUT / "preds" / f"A_ob_{f}.parquet"],
        "patchtst": lambda f: [H / f"preds_cls_patchtst_ob_lag1_s{s}_{f}.parquet" for s in range(5)],
        "gru": lambda f: [H / f"preds_cls_gru_ob_lag1_s{s}_{f}.parquet" for s in range(3)]}
ENS = {"ENS2": ["lgbm", "patchtst"], "ENS3": ["lgbm", "patchtst", "gru"]}
PC = ["p_flat", "p_down", "p_up"]


def load(name, fold, ids):
    ps = [pd.read_parquet(p).set_index("sample_id").loc[ids, PC].to_numpy() for p in COMP[name](fold)]
    return np.mean(ps, axis=0)


def main():
    meta = R.load_all("ob_lag1")[0]
    lab = meta.set_index("sample_id")
    rows = []
    for fold in R.B.FOLDS:
        base = pd.read_parquet(R.OUT / "preds" / f"A_ob_{fold}.parquet")
        ids = base["sample_id"].to_numpy()
        y, dates = lab.loc[ids, "label_direction"].to_numpy(), lab.loc[ids, "date"].to_numpy()
        P = {k: load(k, fold, ids) for k in COMP}
        rank = {k: pd.Series(v[:, 2] - v[:, 1]).groupby(dates).rank(pct=True).to_numpy() for k, v in P.items()}
        ud = y != -1
        sa = P["lgbm"][:, 2] - P["lgbm"][:, 1]
        for e, parts in ENS.items():
            s = np.mean([rank[k] for k in parts], axis=0)
            Pm = np.mean([P[k] for k in parts], axis=0)
            R.B.write_preds(meta.set_index("sample_id").loc[ids].reset_index(), np.arange(len(ids)), Pm, s, R.OUT / "preds" / f"{e}_{fold}.parquet")
            auc = roc_auc_score(y[ud] == 1, s[ud])
            lo, hi = R.paired_boot(y, dates, s, sa)
            rows.append({"variant": e, "fold": fold, "auc": round(auc, 5), "auc_lgbm": round(roc_auc_score(y[ud] == 1, sa[ud]), 5),
                         **{f"auc_{k}": round(roc_auc_score(y[ud] == 1, (P[k][:, 2] - P[k][:, 1])[ud]), 5) for k in parts if k != "lgbm"},
                         "d_auc": round(auc - roc_auc_score(y[ud] == 1, sa[ud]), 5), "ci": f"[{lo:+.4f}; {hi:+.4f}]",
                         "ic": round(R.B.daily_ic(dates, s, lab.loc[ids, "excess_return_5d"].to_numpy()), 4),
                         "mcc": round(matthews_corrcoef(y, R.B.CLASSES[Pm.argmax(1)]), 4),
                         "logloss": round(log_loss(np.searchsorted(R.B.CLASSES, y), Pm, labels=[0, 1, 2]), 4)})
            print(rows[-1], flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(R.OUT / "ensemble.csv", index=False)
    print(out.groupby("variant")[["d_auc"]].agg(["mean", lambda x: (x > 0).sum()]))


if __name__ == "__main__":
    main()
