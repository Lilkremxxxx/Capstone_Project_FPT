"""Phần dự báo của train_final.py (model/experiments/laptop_head1_xs), tách riêng vì import file đó bật FINSTAR_ALLOW_TEST."""
import hashlib
import json

import lightgbm as lgb
import numpy as np
import pandas as pd


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def predict(F, dates, root):
    """F: DataFrame cột manifest["features"], sector là Categorical cùng danh mục. -> điểm MHQc (TB hạng trong ngày)."""
    man = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert list(F.columns) == man["features"]
    assert list(F["sector"].cat.categories) == man["sector_categories"]
    ranks = []
    for h in man["horizons"]:
        P = 0
        for s in man["seeds"]:
            f = root / f"h{h}_s{s}.txt"
            assert sha(f) == man["sha256"][f.name], f"sha256 {f.name} khác manifest"
            booster = lgb.Booster(model_file=str(f))
            seed_pred = booster.predict(F)
            P = P + seed_pred / len(man["seeds"])
        ranks.append(pd.Series(P[:, 2] - P[:, 1]).groupby(np.asarray(dates)).rank(pct=True).to_numpy())
    return np.mean(ranks, 0)
