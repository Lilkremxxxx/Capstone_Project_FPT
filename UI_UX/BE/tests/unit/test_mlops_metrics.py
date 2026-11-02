import numpy as np
from sklearn.metrics import f1_score, matthews_corrcoef

from app.modules.mlops.auth import PREFIX, hash_token, new_token
from app.modules.mlops.metrics import block_bootstrap, pred_labels, score


def test_argmax_maps_to_flat_down_up() -> None:
    assert pred_labels([0.6, 0.1, 0.2], [0.2, 0.7, 0.3], [0.2, 0.2, 0.5]).tolist() == [-1, 0, 1]


def test_score_matches_sklearn_and_bootstrap_brackets_point_estimate() -> None:
    rng = np.random.default_rng(1)
    y = rng.choice([-1, 0, 1], 600)
    yp = np.where(rng.random(600) < 0.6, y, rng.choice([-1, 0, 1], 600))
    ex = rng.normal(size=600)
    pe = ex * 0.5 + rng.normal(size=600)
    s = score(y, yp, pe, ex)
    assert s["mcc"] == matthews_corrcoef(y, yp)
    assert s["macro_f1"] == f1_score(y, yp, average="macro")
    assert 0.2 < s["ic"] < 0.7
    ci = block_bootstrap(np.repeat(np.arange(30), 20), y, yp, pe, ex, reps=200)
    for k in ("mcc", "macro_f1", "ic"):
        assert ci[k][0] <= s[k] <= ci[k][1]


def test_tokens_are_prefixed_and_only_hashes_compare() -> None:
    t = new_token()
    assert t.startswith(PREFIX) and len(t) > 40
    assert hash_token(t) != t and len(hash_token(t)) == 64 and hash_token(t) == hash_token(t)
