"""b2: dự báo head 1 (MHQc_live) cho phiên mới → predictions/<ngày>/team.json. Chạy trên PC1 (model local chạy ở PC1).

  python predict_live.py --feats live_feats.parquet --out <thư mục predictions> [--sessions 2026-10-22 2026-10-23]

- live_feats.parquet: từ build_live_features.py (minipc).
- Model: weights/MHQc_live (sha256 kiểm trong head1_model.predict). Ngành và 2 cột chính sách: demo/frozen_context.json.
- Xác suất: weights/MHQc_live/calib.json (calibrate.py), nhãn = lớp có xác suất cao nhất (eval_mhqc/RESULTS.md).
- Hạng trong ngày trên 47 mã của live benchmark (universe.json, bỏ ITA).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

TASK = Path(__file__).resolve().parents[1]
MODEL = TASK / "weights/MHQc_live"
CONTEXT = TASK / "demo/frozen_context.json"
CLASSES = ("p_flat", "p_down", "p_up")  # thứ tự lớp của calib.json = FLAT / DOWN / UP (data.LABEL_MAP). Trước 27/10 ghi nhầm p_down/p_flat (PROTOCOL §8)
LABEL = {"p_down": "DOWN", "p_flat": "FLAT", "p_up": "UP"}


def frozen_context():
    """ticker -> sector_id và 2 cột chính sách (không có trong macro_daily) lấy từ phiên train cuối."""
    ctx = json.loads(CONTEXT.read_text(encoding="utf-8"))
    policy = {}
    for k, v in ctx["policy"].items():
        if v is None:
            policy[k] = np.nan
        else:
            policy[k] = v
    return ctx["sector"], policy


def probs(score, calib):
    s = np.asarray(score, float)
    s_squared = s ** 2
    s_centered = s - 0.5
    s_signed_sq = s_centered * np.abs(s_centered)
    Z = np.column_stack([s, s_squared, s_signed_sq])
    coef = np.asarray(calib["coef"])
    intercept = np.asarray(calib["intercept"])
    logit = Z @ coef.T + intercept
    row_max = logit.max(1, keepdims=True)
    p = np.exp(logit - row_max)
    return p / p.sum(1, keepdims=True)


def main():
    import head1_model as TF
    started_at = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").isoformat(timespec="seconds")  # same field as gemini.json; the web shows it
    ap = argparse.ArgumentParser()
    ap.add_argument("--feats", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--universe", required=True)
    ap.add_argument("--sessions", nargs="*")
    a = ap.parse_args()
    man = json.loads((MODEL / "manifest.json").read_text(encoding="utf-8"))
    calib = json.loads((MODEL / "calib.json").read_text(encoding="utf-8"))
    assert calib["classes"] == list(CLASSES)
    zero_probs = probs([0.0], calib)[0]
    assert CLASSES[zero_probs.argmax()] == "p_down", "tên lớp sai thứ tự"  # điểm thấp nhất → DOWN cao nhất
    universe_json = json.load(open(a.universe, encoding="utf-8"))
    uni = universe_json["tickers"]
    sector, pol = frozen_context()
    X = pd.read_parquet(a.feats)
    X = X[X.ticker.isin(uni)].copy()
    if a.sessions:
        X = X[X.date.isin(pd.to_datetime(a.sessions))]
    for c, v in pol.items():
        X[c] = v
    X["sector"] = pd.Categorical(X.ticker.map(sector), categories=man["sector_categories"])
    assert X["sector"].notna().all(), "mã không có ngành"
    missing = [c for c in man["features"] if c not in X]
    assert not missing, missing
    X = X.sort_values(["date", "ticker"]).reset_index(drop=True)
    X["score"] = TF.predict(X[man["features"]], X["date"].to_numpy(), root=MODEL)
    P = probs(X["score"], calib)
    for j, c in enumerate(CLASSES):
        X[c] = P[:, j]
    for d, g in X.groupby("date"):
        day = str(d.date())
        assert len(g) == len(uni), f"{day}: {len(g)}/{len(uni)} mã"
        preds = []
        for r in g.itertuples():
            best_class = max(CLASSES, key=lambda c: getattr(r, c))
            preds.append({"ticker": r.ticker, "label": LABEL[best_class],
                          "p_flat": round(r.p_flat, 4), "p_down": round(r.p_down, 4), "p_up": round(r.p_up, 4),
                          "score": round(r.score, 4), "explanation": None})
        out = Path(a.out) / day / "team.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"system": "team (MHQc_live, head 1)", "session": day, "n_expected": len(uni),
                                   "model_manifest_sha256": TF.sha(MODEL / "manifest.json"),
                                   "calib_sha256": TF.sha(MODEL / "calib.json"),
                                   "news_cutoff": "14:15 (bản phụ, media intraday_atc)", "started_at": started_at,
                                   "predictions": preds},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(day, out, pd.Series([p["label"] for p in preds]).value_counts().to_dict())


if __name__ == "__main__":
    main()
