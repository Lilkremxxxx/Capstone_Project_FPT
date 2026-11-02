"""T0: ba baseline head 1. Chọn cấu hình / dừng sớm trên val; test chỉ được ghi dự đoán, không chấm ở đây.

T0a: tỷ lệ lớp của train (lớp đa số UP).
T0b: LightGBM trên đúng đầu vào số mà T1 thấy (tabular + mask + macro + đặc trưng OHLCV).
T0c: logistic trên chiều (+/−) của 6 dữ kiện trong fact sheet.

python t0_baseline.py   ->  runs/preds_t0{a,b,c}.parquet, runs/t0/report_val.md
"""
import json
import os

import lightgbm as lgb
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_sample_weight

from finstar_train import data, features, metrics, report

SEED = 0


def main():
    data.verify_parquet()
    df = data.load(["selected_facts_json", "ohlcv_window", "tabular_feature_vector", "tabular_mask_vector", "macro_tabular"])
    tr, va = (df["split"] == "train").to_numpy(), (df["split"] == "val").to_numpy()
    y, ex = df["y"].to_numpy(), df["excess_return_5d"].to_numpy()
    out_dir = os.path.join(data.RUNS, "t0")
    os.makedirs(out_dir, exist_ok=True)
    info = {}

    # T0a
    prior = np.bincount(y[tr], minlength=3) / tr.sum()
    data.save_preds(df, np.tile(prior, (len(df), 1)), np.full(len(df), ex[tr].mean()), "t0a")
    info["t0a"] = {"prior": prior.round(4).tolist()}

    # T0b
    X = features.numeric_features(df)
    w = compute_sample_weight("balanced", y[tr])
    clf = lgb.LGBMClassifier(objective="multiclass", n_estimators=3000, learning_rate=0.02, num_leaves=31,
                             min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                             reg_lambda=1.0, random_state=SEED, verbose=-1)
    clf.fit(X[tr], y[tr], sample_weight=w, eval_set=[(X[va], y[va])],
            eval_sample_weight=[compute_sample_weight("balanced", y[va])],
            callbacks=[lgb.early_stopping(100, verbose=False)])
    reg = lgb.LGBMRegressor(objective="huber", alpha=4.6, n_estimators=3000, learning_rate=0.02, num_leaves=31,
                            min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                            random_state=SEED, verbose=-1)
    reg.fit(X[tr], ex[tr], eval_set=[(X[va], ex[va])], eval_metric="l1", callbacks=[lgb.early_stopping(100, verbose=False)])
    data.save_preds(df, clf.predict_proba(X), reg.predict(X), "t0b")
    imp = sorted(zip(X.columns, clf.booster_.feature_importance("gain")), key=lambda t: -t[1])[:15]
    info["t0b"] = {"n_features": X.shape[1], "clf_best_iter": clf.best_iteration_, "reg_best_iter": reg.best_iteration_,
                   "top_gain": [(c, round(float(g), 1)) for c, g in imp]}

    # T0c
    F = features.fact_features(df)
    best = None
    for C in (0.01, 0.1, 1.0):
        m = make_pipeline(StandardScaler(), LogisticRegression(C=C, class_weight="balanced", max_iter=2000))
        m.fit(F[tr], y[tr])
        score = metrics.mcc(metrics._cm(y[va], m.predict(F[va])))
        if best is None or score > best[0]:
            best = (score, C, m)
    ridge = make_pipeline(StandardScaler(), Ridge(alpha=10.0)).fit(F[tr], ex[tr])
    data.save_preds(df, best[2].predict_proba(F), ridge.predict(F), "t0c")
    info["t0c"] = {"C": best[1], "val_mcc_at_selection": round(best[0], 4), "features": list(F.columns)}

    md, pts = report.table(["t0a", "t0b", "t0c"], "val", base="t0a")
    hdr = "# T0 baseline trên val\n\nTest chưa được chấm (chỉ chạy một lần ở cuối).\n\n"
    open(os.path.join(out_dir, "report_val.md"), "w", encoding="utf-8").write(hdr + md + "\n")
    json.dump({"seed": SEED, "models": info, "val": pts}, open(os.path.join(out_dir, "t0_info.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=float)
    print(md)
    print(json.dumps(info, ensure_ascii=False, default=float)[:2000])


if __name__ == "__main__":
    main()
