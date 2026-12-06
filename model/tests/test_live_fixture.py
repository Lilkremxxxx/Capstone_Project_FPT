"""Offline demo fixture (model/demo) and actual MHQc_live inference on it: complete cross-section, valid probabilities,
same result as the sealed forecast. CPU only, no database, no network."""
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

MODEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(MODEL, "live")
DEMO = os.path.join(MODEL, "demo")
SEALED = os.path.join(MODEL, "live_benchmark", "predictions")
UNI = json.load(open(os.path.join(LIVE, "lb_universe.json"), encoding="utf-8"))["tickers"]
SESSION = "2026-10-30"


def test_universe_is_47_without_ita():
    assert len(UNI) == len(set(UNI)) == 47 and "ITA" not in UNI


def test_fixture_is_a_complete_cross_section():
    f = pd.read_parquet(os.path.join(DEMO, "live_feats.parquet"), columns=["ticker", "date"])
    day = f[pd.to_datetime(f["date"]).dt.strftime("%Y-%m-%d") == SESSION]
    assert not day["ticker"].duplicated().any()
    # the features cover the 48-stock research universe; predict_live.py drops ITA and ranks within the 47 live stocks
    assert set(day["ticker"]) == set(UNI) | {"ITA"}


@pytest.fixture(scope="module")
def predicted(tmp_path_factory):
    pytest.importorskip("lightgbm")
    out = tmp_path_factory.mktemp("pred")
    subprocess.run([sys.executable, os.path.join(LIVE, "predict_live.py"), "--feats", os.path.join(DEMO, "live_feats.parquet"),
                    "--universe", os.path.join(LIVE, "lb_universe.json"), "--out", str(out), "--sessions", SESSION],
                   cwd=LIVE, check=True, capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return json.load(open(out / SESSION / "team.json", encoding="utf-8"))


def test_inference_output_is_valid(predicted):
    p = pd.DataFrame(predicted["predictions"])
    assert sorted(p["ticker"]) == sorted(UNI) and not p["ticker"].duplicated().any()
    P = p[["p_flat", "p_down", "p_up"]].to_numpy(float)  # class order FLAT, DOWN, UP (finstar_train.data.CLASSES)
    assert np.isfinite(P).all() and (P >= 0).all() and np.allclose(P.sum(1), 1, atol=1e-3)
    assert set(p["label"]) <= {"UP", "DOWN", "FLAT"}


def test_inference_matches_sealed_forecast(predicted):
    sealed = {r["ticker"]: r for r in json.load(open(os.path.join(SEALED, SESSION, "team.json"), encoding="utf-8"))["predictions"]}
    for r in predicted["predictions"]:
        s = sealed[r["ticker"]]
        assert r["label"] == s["label"]
        assert abs(r["p_up"] - s["p_up"]) <= 1e-3 and abs(r["p_down"] - s["p_down"]) <= 1e-3
