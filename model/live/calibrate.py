"""T-028: điểm hạng MHQc_live → xác suất 3 lớp (luật chốt trước: 26_10_2026_Data_method/eval_mhqc/RESULTS.md).

  python calibrate.py   ->  b2/calib_report.csv, models/MHQc_live/calib.json (fit trên điểm ngoài mẫu cả 3 fold dev; không test)
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = Path(__file__).resolve().parent
# Inputs: eval_mhqc/preds/MHQc_live_{F2023,F2024,Fval}.parquet (out-of-sample scores written by run_mhqc_ext.py, not in the
# repository) and the training table. The frozen calibration is model/weights/MHQc_live/calib.json; refitting writes elsewhere
# (FINSTAR_CALIB_OUT, default runs/MHQc_live_calib.json) so it can never overwrite the released file.
EVAL = HERE.parent / "experiments" / "26_10_2026_Data_method" / "eval_mhqc"
TABLE = Path(os.environ.get("FINSTAR_PARQUET", "ready_to_train_v4_4.parquet"))
OUT = Path(os.environ.get("FINSTAR_CALIB_OUT", HERE.parent / "runs" / "MHQc_live_calib.json"))
CLASSES = ["p_flat", "p_down", "p_up"]  # lớp 0/1/2 = label_direction + 1 = FLAT / DOWN / UP (data.LABEL_MAP). Trước 27/10 ghi nhầm p_down/p_flat


def check(m):
    """Điểm hạng thấp nhất thì DOWN phải có xác suất cao nhất: bắt lỗi đặt nhầm tên lớp."""
    zero_features = Z([0.0])
    zero_probs = m.predict_proba(zero_features)[0]
    assert CLASSES[zero_probs.argmax()] == "p_down", "tên lớp sai thứ tự"


def Z(s):
    s = np.asarray(s, float)
    s_squared = s ** 2
    s_centered = s - 0.5
    s_signed_sq = s_centered * np.abs(s_centered)
    return np.column_stack([s, s_squared, s_signed_sq])


def load(fold, model="MHQc_live"):
    src = EVAL / f"preds/{model}_{fold}.parquet"
    if not src.exists() or not TABLE.exists():
        raise SystemExit(f"need {src} (run experiments/26_10_2026_Data_method/eval_mhqc/run_mhqc_ext.py) and the training "
                         f"table via FINSTAR_PARQUET (now {TABLE})")
    p = pd.read_parquet(src)
    y = pd.read_parquet(TABLE, columns=["sample_id", "label_direction", "date"]).set_index("sample_id").loc[p.sample_id]
    scores = p.score.to_numpy()
    labels = y.label_direction.to_numpy() + 1
    dates = pd.to_datetime(y.date).to_numpy()
    return scores, labels, dates


def report(P, y, name):
    logloss = -np.log(np.clip(P[np.arange(len(y)), y], 1e-12, 1)).mean()
    onehot = np.eye(3)[y]
    sq_err = (P - onehot) ** 2
    brier = sq_err.sum(1).mean()
    conf, hit = P.max(1), P.argmax(1) == y
    bins = np.minimum((conf * 10).astype(int), 9)
    ece = 0
    for b in np.unique(bins):
        in_bin = bins == b
        hit_rate = hit[in_bin].mean()
        mean_conf = conf[in_bin].mean()
        gap = abs(hit_rate - mean_conf)
        ece = ece + gap * in_bin.mean()
    pred_counts = np.bincount(P.argmax(1), minlength=3)
    pred_share = pred_counts / len(y)
    pred_share_text = "/".join(f"{x:.2f}" for x in pred_share)
    row = {"model": name, "logloss": logloss, "brier": brier, "ece": ece, "acc": hit.mean(),
           "pred_share_down/flat/up": pred_share_text}
    for k in (0.1, 0.2, 0.5):
        keep = conf >= np.quantile(conf, 1 - k)
        row[f"acc_top{int(k * 100)}%"] = hit[keep].mean()
    return row


def fit(s, y):
    return LogisticRegression(C=1.0, max_iter=1000).fit(Z(s), y)


def main():
    d = {}
    for f in ("F2023", "F2024", "Fval"):
        d[f] = load(f)
    s_fit = np.concatenate([d[f][0] for f in ("F2023", "F2024")])
    y_fit = np.concatenate([d[f][1] for f in ("F2023", "F2024")])
    s_ev, y_ev, _ = d["Fval"]
    m = fit(s_fit, y_fit)
    class_counts = np.bincount(y_fit, minlength=3)
    class_share = class_counts / len(y_fit)
    base = np.tile(class_share, (len(y_ev), 1))
    rows = [report(base, y_ev, "tỷ lệ lớp (mốc)"), report(m.predict_proba(Z(s_ev)), y_ev, "MHQc_live + hiệu chỉnh")]
    r = pd.DataFrame(rows)
    r.to_csv(HERE / "calib_report.csv", index=False)
    print("fit F2023+F2024, chấm Fval\n", r.round(4).to_string(index=False))
    s_all = np.concatenate([d[f][0] for f in d])
    y_all = np.concatenate([d[f][1] for f in d])
    m = fit(s_all, y_all)
    assert list(m.classes_) == [0, 1, 2]
    check(m)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"classes": CLASSES, "features": "[s, s^2, (s-0.5)|s-0.5|]", "C": 1.0,
                               "fit": "điểm ngoài mẫu MHQc_live F2023 + F2024 + Fval (eval_mhqc/preds)", "n": int(len(y_all)),
                               "coef": m.coef_.tolist(), "intercept": m.intercept_.tolist()}, indent=1), encoding="utf-8")
    grid = np.linspace(0, 1, 5)
    print(f"calib.json; {CLASSES} tại s =", grid.tolist(), "\n", np.round(m.predict_proba(Z(grid)), 3))


if __name__ == "__main__":
    main()
