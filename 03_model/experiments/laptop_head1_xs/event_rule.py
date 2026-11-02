"""Luật sự kiện v1 (NHAT_KY_LAPTOP.md §12, đóng băng 23/10/2026) phủ lên dự báo của một model head 1.

python event_rule.py A_ob   ->  results/laptop/head1_xs/event_rule_v1.csv + preds/<base>+rule_<fold>.parquet
"""
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import matthews_corrcoef, roc_auc_score

import ev_features as E
import run_xs as R

CLS = np.array([-1, 0, 1])
P_UP, P_DOWN = (0.2, 0.2, 0.6), (0.2, 0.6, 0.2)  # (flat, down, up)


def apply_rule(p, ev):
    """p: preds (sample_id, p_flat, p_down, p_up); ev: ev.* theo sample_id. Trả preds mới + mặt nạ (a), (b)."""
    d = p.merge(ev, on="sample_id", how="left")
    a = (d["ev.stock_ratio5"] > 0).to_numpy()
    b = (d["ev.sess_since_ex"] <= 3).to_numpy() & ~a
    P = d[["p_flat", "p_down", "p_up"]].to_numpy().copy()
    P[a], P[b] = P_UP, P_DOWN
    out = p.copy()
    out[["p_flat", "p_down", "p_up"]] = P
    out["pred_excess"] = P[:, 2] - P[:, 1]
    return out, a, b


def boot_acc_diff(y, p0, p1, dates, n=1000, seed=0):
    days = np.sort(np.unique(dates))
    blk = np.searchsorted(days, dates) // 5
    idx = [np.flatnonzero(blk == k) for k in range(blk.max() + 1)]
    rng, v = np.random.default_rng(seed), []
    for _ in range(n):
        ii = np.concatenate([idx[k] for k in rng.integers(0, len(idx), len(idx))])
        v.append((p1[ii] == y[ii]).mean() - (p0[ii] == y[ii]).mean())
    return np.quantile(v, [0.025, 0.975])


def main(base):
    meta, X, raw, sector, src = R.load_all("ob_lag1")
    ev = E.ev_block(raw, E.load_events()).assign(sample_id=meta["sample_id"].to_numpy())
    lab = meta[["sample_id", "label_direction", "date"]]
    rows = []
    for fold in R.B.FOLDS:
        p = pd.read_parquet(R.OUT / "preds" / f"{base}_{fold}.parquet")
        q, a, b = apply_rule(p, ev)
        q.to_parquet(R.OUT / "preds" / f"{base}+rule_{fold}.parquet", index=False)
        m = p[["sample_id"]].merge(lab, on="sample_id")
        y, dates = m["label_direction"].to_numpy(), m["date"].to_numpy()
        c0 = CLS[p[["p_flat", "p_down", "p_up"]].to_numpy().argmax(1)]
        c1 = CLS[q[["p_flat", "p_down", "p_up"]].to_numpy().argmax(1)]
        ud = y != -1
        auc = lambda s: roc_auc_score(y[ud] == 1, s[ud])  # noqa: E731
        lo, hi = boot_acc_diff(y, c0, c1, dates)
        rows.append({"base": base, "fold": fold, "n": len(y), "acc": round((c0 == y).mean(), 4), "acc_rule": round((c1 == y).mean(), 4),
                     "d_acc_ci": f"[{lo:+.4f}; {hi:+.4f}]", "mcc": round(matthews_corrcoef(y, c0), 4),
                     "mcc_rule": round(matthews_corrcoef(y, c1), 4), "auc": round(auc(p["pred_excess"].to_numpy()), 4),
                     "auc_rule": round(auc(q["pred_excess"].to_numpy()), 4),
                     "n_a": int(a.sum()), "acc_a": round((c0[a] == y[a]).mean(), 3), "acc_a_rule": round((c1[a] == y[a]).mean(), 3),
                     "n_b": int(b.sum()), "acc_b": round((c0[b] == y[b]).mean(), 3), "acc_b_rule": round((c1[b] == y[b]).mean(), 3)})
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / "event_rule_v1.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "A_ob")
