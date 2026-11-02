"""Fold protocol for head-1 v2 experiments (results/head1_v2/<fold>/). Reuses head1_exp/common.py helpers.

Folds (only rows with split train/val are ever loaded; test never):
  Fval  : fit = train minus (last 10% train dates + 5-session purge), inner = last 10% train dates, eval = val split
  F2023 : base = train dates <= 2022; inner = last 10% of base, fit = base before inner minus 5-session purge;
          eval = 2023 train dates minus the first 5 sessions (purge after the last inner date)
  F2024 : same with base <= 2023, eval = 2024
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "head1_exp"))
import common as C  # noqa: E402

metrics = C.metrics
ROOT = C.D / "results/head1_v2"
FOLDS = ["F2023", "F2024", "Fval"]


def fold_split(meta, fold, frac=0.1, purge=5):
    if fold == "Fval":
        return C.inner_split(meta, frac, purge)
    year = int(fold[1:])
    split, dates = meta["split"].to_numpy(), meta["date"].to_numpy()
    yr = meta["date"].dt.year.to_numpy()
    tr = split == "train"
    base = np.sort(np.unique(dates[tr & (yr < year)]))
    k = int(len(base) * (1 - frac))
    inner_start, purge_start = base[k], base[k - purge]
    fit = np.where(tr & (dates < purge_start))[0]
    inner = np.where(tr & (dates >= inner_start) & (yr < year))[0]
    ev_dates = np.sort(np.unique(dates[tr & (yr == year)]))
    ev = np.where(tr & (dates >= ev_dates[purge]) & (yr == year))[0]
    return fit, inner, ev


def fold_labels(meta, idx):
    """Non-test labels with split relabelled: fit rows 'train', eval rows 'eval', others 'other'."""
    fit, _, ev = idx
    lab = C.labels().copy()
    assert (lab["sample_id"].to_numpy() == meta["sample_id"].to_numpy()).all()
    s = np.full(len(lab), "other", dtype=object)
    s[fit], s[ev] = "train", "eval"
    lab["split"] = s
    return lab


def out_dir(fold):
    d = ROOT / fold
    d.mkdir(parents=True, exist_ok=True)
    return d


def save(preds, fold, tag, part):
    metrics.check_preds(preds, C.labels())
    keep = ["sample_id"] + metrics.PROB_COLS + ["pred_excess"]
    preds[keep].to_parquet(out_dir(fold) / f"preds_{tag}_{part}.parquet", index=False)


def describe(meta, idx, fold):
    d = meta["date"]
    parts = []
    for n, ix in zip(("fit", "inner", "eval"), idx):
        parts.append(f"{n} {len(ix)} rows/{d.iloc[ix].nunique()} dates {d.iloc[ix].min().date()}..{d.iloc[ix].max().date()}")
    return f"[{fold}] " + "; ".join(parts)


def mcc_A1(s, y):
    return C.mcc(y, C.classes_from_thresholds(s, -1.0, 1.0))


def preds_A1(sid_in, s_in, y_in, sid_ev, s_ev):
    """Fixed thresholds +-1 pp (label definition); temperature fit on inner."""
    T, ll = C.fit_temperature(s_in, y_in, -1.0, 1.0)
    out = []
    for sid, s in ((sid_in, s_in), (sid_ev, s_ev)):
        P = C.region_probs(s, -1.0, 1.0, T)
        out.append(pd.DataFrame({"sample_id": sid, "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2],
                                 "pred_excess": s}))
    return out[0], out[1], {"t_lo": -1.0, "t_hi": 1.0, "T": T, "inner_logloss": ll}


def fit_thresholds_fast(s, y):
    """Same grid, same result as common.fit_thresholds (first maximum in (i, j) row-major order), vectorised with
    cumulative class counts instead of 4,950 confusion matrices."""
    q = np.quantile(s, np.linspace(0.01, 0.99, 99))
    ss = np.sort(s)
    yi = np.searchsorted(metrics.CLASSES, y)  # true index 0 FLAT, 1 DOWN, 2 UP
    oh = np.zeros((len(s), 3))
    oh[np.arange(len(s)), yi[np.argsort(s, kind="stable")]] = 1
    cum = np.vstack([np.zeros(3), np.cumsum(oh, 0)])  # cum[k] = class counts among the k smallest scores
    lo = cum[np.searchsorted(ss, q, "left")]  # counts with s < q_i   -> predicted DOWN
    le = cum[np.searchsorted(ss, q, "right")]  # counts with s <= q_j -> not UP
    tot = cum[-1]
    i, j = np.triu_indices(len(q))
    down, up = lo[i], tot - le[j]
    flat = tot - down - up
    cm = np.stack([flat, down, up], 2)  # [pairs, true class, pred class]
    n = tot.sum()
    t = tot
    p = cm.sum(1)
    tr = cm[:, 0, 0] + cm[:, 1, 1] + cm[:, 2, 2]
    num = tr * n - p @ t
    den = np.sqrt(n ** 2 - (p * p).sum(1)) * np.sqrt(n ** 2 - t @ t)
    m = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
    k = int(np.argmax(m))
    return float(q[i[k]]), float(q[j[k]]), float(m[k])


C.fit_thresholds = fit_thresholds_fast  # used by C.score_to_preds and by the scripts below
