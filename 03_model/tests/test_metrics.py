"""Thước đo head 1 trên dữ liệu giả: khớp sklearn, dự đoán đúng hết = 1, ngẫu nhiên thì CI chứa 0."""
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, matthews_corrcoef

from finstar_train import metrics


def _fake(n_days=120, per_day=40, perfect=False, seed=0):
    rng = np.random.default_rng(seed)
    n = n_days * per_day
    y = rng.integers(0, 3, n)
    ex = rng.normal(0, 4, n)
    P = np.eye(3)[y] if perfect else rng.dirichlet([1, 1, 1], n)
    return pd.DataFrame({"sample_id": [f"s{i}" for i in range(n)], "date": np.repeat(np.arange(n_days), per_day),
                         "ticker": np.tile(np.arange(per_day), n_days), "y": y, "excess_return_5d": ex,
                         "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2],
                         "pred_excess": ex if perfect else rng.normal(0, 1, n)})


def test_confusion_metrics_match_sklearn():
    rng = np.random.default_rng(1)
    y, yhat = rng.integers(0, 3, 5000), rng.integers(0, 3, 5000)
    yhat[:2000] = y[:2000]
    cm = metrics._cm(y, yhat)
    assert np.isclose(metrics.mcc(cm), matthews_corrcoef(y, yhat))
    assert np.isclose(metrics.macro_f1(cm), f1_score(y, yhat, average="macro"))


def test_perfect_predictions():
    pt = metrics.point(_fake(perfect=True))
    assert pt["mcc"] == 1 and pt["macro_f1"] == 1 and np.isclose(pt["rank_ic"], 1)
    assert pt["ls_gross"] > 0


def test_random_predictions_ci_contains_zero():
    ci = metrics.bootstrap(_fake(), n=300)
    assert ci["mcc"][0] < 0 < ci["mcc"][1]
    assert ci["rank_ic"][0] < 0 < ci["rank_ic"][1]


def test_paired_bootstrap_with_itself_is_zero():
    d = _fake()
    ci = metrics.bootstrap(d, d.copy(), n=50)
    assert all(lo == hi == 0 for lo, hi in ci.values())


def test_block_1_is_plain_day_bootstrap():
    """block = 1 phải trùng cách lấy mẫu lại theo từng ngày (trước khi có bootstrap theo khối)."""
    d = metrics.frame(_fake().drop(columns=["date", "ticker", "y", "excess_return_5d"]).assign(split="val"),
                      _fake().assign(split="val"))
    codes, dates = pd.factorize(d["date"])
    rng, y, yhat, ref = np.random.default_rng(0), d["y"].to_numpy(), d[metrics.PCOLS].to_numpy().argmax(1), []
    for _ in range(50):
        idx = np.concatenate([np.flatnonzero(codes == i) for i in rng.integers(0, len(dates), len(dates))])
        ref.append(metrics.mcc(metrics._cm(y[idx], yhat[idx])))
    assert np.allclose(metrics.bootstrap(d, n=50, block=1)["mcc"], np.nanpercentile(ref, [2.5, 97.5]))


def test_block_bootstrap_is_wider_when_days_are_correlated():
    d = _fake(n_days=200, per_day=20)
    good = np.repeat(np.random.default_rng(3).random(40) < 0.5, 5 * 20)  # cụm 5 ngày: đoán đúng hết hoặc ngẫu nhiên
    d.loc[good, metrics.PCOLS] = np.eye(3)[d.loc[good, "y"]]
    w1, w5 = (np.diff(metrics.bootstrap(d, n=300, block=b)["mcc"])[0] for b in (1, 5))
    assert w5 > 1.3 * w1


def test_long_short_skips_limit_locked_rows():
    """v4: mã đóng cửa ở trần/sàn ngày t không vào long-short; IC vẫn tính trên mọi mã."""
    d = _fake(n_days=20, per_day=40, perfect=True)
    d["limit_lock_t"] = (d["ticker"] < 5).astype("int8")
    d.loc[d["limit_lock_t"] == 1, ["pred_excess", "excess_return_5d"]] = [100.0, -100.0]  # lọt vào top quintile thì L-S sụp, và IC phải khác
    free = d[d["limit_lock_t"] == 0].drop(columns="limit_lock_t")
    assert np.allclose(metrics.daily(d)["ls"], metrics.daily(free)["ls"])
    assert not np.allclose(metrics.daily(d)["ic"], metrics.daily(free)["ic"])
