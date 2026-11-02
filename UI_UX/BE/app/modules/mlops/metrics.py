"""Scoring for `preds_<name>.parquet` (WORK_SPLIT_V2 §5). Worker/test only: numpy, scikit-learn and scipy live in the
`worker` dependency group, the API never imports this module.

Class mapping (ground_truth_final.label_direction): -1 = FLAT -> p_flat, 0 = DOWN -> p_down, 1 = UP -> p_up.
Prediction = argmax(p_flat, p_down, p_up) mapped back to {-1, 0, 1}.
MCC = sklearn matthews_corrcoef; macro-F1 = sklearn f1_score(average="macro") over the three classes;
IC = Spearman rank correlation between pred_excess and excess_return_5d.
CI = block bootstrap: resample the distinct dates with replacement (1000 reps, seed 0), recompute each metric on the
rows of the drawn dates, report the 2.5th and 97.5th percentiles.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import confusion_matrix, f1_score, matthews_corrcoef

LABELS = [-1, 0, 1]
ARGMAX_TO_LABEL = np.array([-1, 0, 1])  # column order p_flat, p_down, p_up
REQUIRED = ("sample_id", "p_flat", "p_down", "p_up", "pred_excess", "explanation")


def pred_labels(p_flat, p_down, p_up) -> np.ndarray:
    probs = np.column_stack([p_flat, p_down, p_up]).astype(float)
    return ARGMAX_TO_LABEL[np.argmax(probs, axis=1)]


def ic(pred_excess, excess) -> float | None:
    a, b = np.asarray(pred_excess, float), np.asarray(excess, float)
    ok = ~(np.isnan(a) | np.isnan(b))
    if ok.sum() < 3 or np.std(a[ok]) == 0 or np.std(b[ok]) == 0:
        return None
    return float(spearmanr(a[ok], b[ok]).statistic)


def score(y_true, y_pred, pred_excess, excess) -> dict[str, float | None]:
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    return {
        "mcc": float(matthews_corrcoef(y_true, y_pred)) if len(y_true) else None,
        "macro_f1": float(f1_score(y_true, y_pred, labels=LABELS, average="macro", zero_division=0))
        if len(y_true)
        else None,
        "ic": ic(pred_excess, excess),
    }


def block_bootstrap(
    dates, y_true, y_pred, pred_excess, excess, reps: int = 1000, seed: int = 0
) -> dict[str, list[float]]:
    dates = np.asarray(dates)
    uniq = np.unique(dates)
    idx_by_date = {d: np.flatnonzero(dates == d) for d in uniq}
    rng = np.random.default_rng(seed)
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    pe, ex = np.asarray(pred_excess, float), np.asarray(excess, float)
    draws: dict[str, list[float]] = {"mcc": [], "macro_f1": [], "ic": []}
    for _ in range(reps):
        rows = np.concatenate([idx_by_date[d] for d in rng.choice(uniq, size=len(uniq), replace=True)])
        s = score(y_true[rows], y_pred[rows], pe[rows], ex[rows])
        for k, v in s.items():
            if v is not None:
                draws[k].append(v)
    return {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in draws.items() if v}


def confusion(y_true, y_pred) -> dict[str, list[int] | list[list[int]]]:
    return {"labels": LABELS, "matrix": confusion_matrix(y_true, y_pred, labels=LABELS).tolist()}
