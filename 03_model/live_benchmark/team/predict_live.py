"""b2: dự báo head 1 (MHQc_live) cho phiên mới → predictions/<ngày>/team.json. Chạy trên PC1 (model local chạy ở PC1).

  python predict_live.py --feats live_feats.parquet --out <thư mục predictions> [--sessions 2026-10-22 2026-10-23]

- live_feats.parquet: từ build_live_features.py (minipc).
- Model: models/MHQc_live (train_final.py, MHQC_LIVE=1; sha256 kiểm trong train_final.predict).
- Xác suất: models/MHQc_live/calib.json (calibrate.py), nhãn = lớp có xác suất cao nhất (eval_mhqc/RESULTS.md).
- Hạng trong ngày trên 47 mã của live benchmark (universe.json, bỏ ITA).
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TASK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TASK / "laptop_head1_xs"))
MODEL = TASK / "models/MHQc_live"
TOK = TASK / "data/token_features_v3_oblag1/token_features.parquet"
TABLE = Path(os.environ.get("FINSTAR_PARQUET", TASK.parent / "26_10_2026_Data_method/base/ready_to_train_v4_4.parquet"))
CLASSES = ("p_flat", "p_down", "p_up")  # thứ tự lớp của calib.json = FLAT / DOWN / UP (data.LABEL_MAP). Trước 27/10 ghi nhầm p_down/p_flat (PROTOCOL §8)
LABEL = {"p_down": "DOWN", "p_flat": "FLAT", "p_up": "UP"}


def frozen_context():
    """ticker -> sector_id và 2 cột chính sách (không có trong macro_daily) lấy từ phiên train cuối."""
    tok = pd.read_parquet(TOK, columns=["sample_id", "sector_id", "macro", "macro_mask"])
    tab = pd.read_parquet(TABLE, columns=["sample_id", "ticker", "date"])
    tok = tok.merge(tab, on="sample_id").sort_values("date")
    spec = json.load(open(TOK.parent / "token_spec.json", encoding="utf-8"))["groups"]["macro"]["columns"]
    last = tok.iloc[-1]
    pol = {f"macro.{c}": (float(last["macro"][spec.index(c)]) if last["macro_mask"][spec.index(c)] > 0 else np.nan)
           for c in ("policy_last_change_pp", "policy_recent_change")}
    return tok.groupby("ticker")["sector_id"].last().to_dict(), pol


def probs(score, calib):
    s = np.asarray(score, float)
    Z = np.column_stack([s, s ** 2, (s - 0.5) * np.abs(s - 0.5)])
    logit = Z @ np.asarray(calib["coef"]).T + np.asarray(calib["intercept"])
    p = np.exp(logit - logit.max(1, keepdims=True))
    return p / p.sum(1, keepdims=True)


def main():
    import train_final as TF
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
    assert CLASSES[probs([0.0], calib)[0].argmax()] == "p_down", "tên lớp sai thứ tự"  # điểm thấp nhất → DOWN cao nhất
    uni = json.load(open(a.universe, encoding="utf-8"))["tickers"]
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
        preds = [{"ticker": r.ticker, "label": LABEL[max(CLASSES, key=lambda c: getattr(r, c))],
                  "p_flat": round(r.p_flat, 4), "p_down": round(r.p_down, 4), "p_up": round(r.p_up, 4),
                  "score": round(r.score, 4), "explanation": None} for r in g.itertuples()]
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
