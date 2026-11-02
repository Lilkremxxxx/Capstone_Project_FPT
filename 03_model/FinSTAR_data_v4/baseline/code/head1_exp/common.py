"""Shared helpers for the head-1 experiments: inner holdout split, per-date z target, thresholds + temperature mapping."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

D = Path.home() / "Workspace/CapstoneProject/Training_model"
sys.path.insert(0, str(D))
import metrics  # noqa: E402

import os
OUT = Path(os.environ.get("HEAD1_OUT", D / "results/head1"))
NO_TEST = [("split", "!=", "test")]


def load_meta():
    """sample_id, split, date, label_direction, excess_return_5d for non-test rows (same order as the train table)."""
    m = pd.read_parquet(D / "data/finstar_train_table_v2.parquet", filters=NO_TEST,
                        columns=["sample_id", "split", "date", "label_direction", "excess_return_5d"])
    m["date"] = pd.to_datetime(m["date"])
    return m.reset_index(drop=True)


def inner_split(meta, frac=0.1, purge=5):
    """-> (fit_idx, inner_idx, val_idx). inner = last 10% of train dates; the 5 train sessions just before inner are
    purged from fit (5-day labels overlap). Val is only predicted, never used for any choice."""
    split, dates = meta["split"].to_numpy(), meta["date"].to_numpy()
    tr_dates = np.sort(np.unique(dates[split == "train"]))
    k = int(len(tr_dates) * (1 - frac))
    inner_start, purge_start = tr_dates[k], tr_dates[k - purge]
    tr = split == "train"
    fit = np.where(tr & (dates < purge_start))[0]
    inner = np.where(tr & (dates >= inner_start))[0]
    val = np.where(split == "val")[0]
    return fit, inner, val


def z_target(meta, clip=3.0):
    """Per-date cross-sectional z-score of excess_return_5d, clipped to +-clip."""
    r = meta["excess_return_5d"].astype(float)
    g = r.groupby(meta["date"])
    z = (r - g.transform("mean")) / g.transform("std").replace(0, np.nan)
    return np.clip(z.fillna(0).to_numpy(np.float32), -clip, clip)


def daily_ic(dates, score, target):
    vals = []
    for _, idx in pd.Series(np.arange(len(dates))).groupby(dates).groups.items():
        idx = np.asarray(idx)
        if len(idx) >= 5 and np.ptp(score[idx]) > 0:
            vals.append(spearmanr(score[idx], target[idx]).statistic)
    return float(np.nanmean(vals)) if vals else np.nan


def mcc(y, yhat):
    return float(metrics._scores(metrics._confusion(y, yhat))["mcc"])


def classes_from_thresholds(s, t_lo, t_hi):
    """DOWN if s < t_lo, UP if s > t_hi, else FLAT (label codes -1 FLAT, 0 DOWN, 1 UP)."""
    return np.where(s < t_lo, 0, np.where(s > t_hi, 1, -1))


def fit_thresholds(s, y):
    """Grid over the 1..99% quantiles of the inner scores; returns (t_lo, t_hi, inner MCC) maximising MCC."""
    q = np.quantile(s, np.linspace(0.01, 0.99, 99))
    best = (-np.inf, None, None)
    for i in range(len(q)):
        for j in range(i, len(q)):
            m = mcc(y, classes_from_thresholds(s, q[i], q[j]))
            if m > best[0]:
                best = (m, q[i], q[j])
    return float(best[1]), float(best[2]), float(best[0])


def region_probs(s, t_lo, t_hi, T):
    """Softmax over minus the distance from s to each class region / T, order (FLAT, DOWN, UP). Argmax = the
    threshold class; rows sum to 1."""
    d_down = np.maximum(0, s - t_lo)
    d_up = np.maximum(0, t_hi - s)
    d_flat = np.maximum(0, np.maximum(t_lo - s, s - t_hi))
    L = -np.stack([d_flat, d_down, d_up], 1) / T
    L -= L.max(1, keepdims=True)
    P = np.exp(L)
    return P / P.sum(1, keepdims=True)


def fit_temperature(s, y, t_lo, t_hi):
    """Temperature minimising inner log-loss on a log grid scaled by the score's std."""
    yi = np.searchsorted(metrics.CLASSES, y)
    best = (np.inf, None)
    for T in np.std(s) * np.logspace(-2.5, 1, 71):
        P = region_probs(s, t_lo, t_hi, T)
        ll = -np.mean(np.log(np.clip(P[np.arange(len(yi)), yi], 1e-12, 1)))
        if ll < best[0]:
            best = (ll, T)
    return float(best[1]), float(best[0])


def score_to_preds(sample_ids_inner, s_inner, y_inner, sample_ids_val, s_val):
    """Fit thresholds + temperature on inner; -> (preds_inner, preds_val, info)."""
    t_lo, t_hi, m_in = fit_thresholds(s_inner, y_inner)
    T, ll = fit_temperature(s_inner, y_inner, t_lo, t_hi)
    out = []
    for sid, s in ((sample_ids_inner, s_inner), (sample_ids_val, s_val)):
        P = region_probs(s, t_lo, t_hi, T)
        out.append(pd.DataFrame({"sample_id": sid, "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2],
                                 "pred_excess": s}))
    return out[0], out[1], {"t_lo": t_lo, "t_hi": t_hi, "T": T, "inner_logloss": ll, "inner_mcc_thr": m_in}


_LABELS = None


def labels():
    """metrics.load_labels() but with test rows filtered out at read time."""
    global _LABELS
    if _LABELS is None:
        _LABELS = pd.read_parquet(metrics.TABLE, columns=metrics.LABEL_COLS, filters=NO_TEST)
        _LABELS["date"] = pd.to_datetime(_LABELS["date"])
    return _LABELS


def save(preds, tag, part):
    """Validate (against non-test labels only) and write preds_<tag>_<part>.parquet."""
    OUT.mkdir(parents=True, exist_ok=True)
    metrics.check_preds(preds, labels())
    keep = ["sample_id"] + metrics.PROB_COLS + ["pred_excess"]
    preds[keep].to_parquet(OUT / f"preds_{tag}_{part}.parquet", index=False)
