"""Pytest test suite for v7 OHLCV explanation feature module."""
import json
import os
import re
import sys
import time
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from common import fmt_num, snap, work
from v7_feat_ohlcv import compute

NUM = re.compile(r"\d+(?:[.,/]\d+)*")
ALLOWED_CONSTANTS = {"1", "2", "3", "5", "14", "20", "30", "50", "52", "60", "70", "252", "756"}


@pytest.fixture(scope="module")
def skeleton_df():
    return work("skeleton")


@pytest.fixture(scope="module")
def feat_df():
    return work("feat_ohlcv")


@pytest.fixture(scope="module")
def raw_inputs():
    return {
        "ohlcv_daily": snap("ohlcv_daily"),
        "features_daily": snap("features_daily"),
        "features_explain": snap("features_explain"),
        "macro_daily": snap("macro_daily"),
        "skeleton": work("skeleton"),
    }


def test_one_row_per_sample(feat_df, skeleton_df):
    """Exactly one row per skeleton sample_id with matching order."""
    assert len(feat_df) == len(skeleton_df) == 79676
    assert feat_df["sample_id"].is_unique
    assert (feat_df["sample_id"] == skeleton_df["sample_id"]).all()


def test_vic_2025_03_12(feat_df):
    """Verify VIC 2025-03-12 values against ground truth requirements."""
    vic_rows = feat_df[feat_df["sample_id"] == "VIC_20250312"]
    assert len(vic_rows) == 1
    vic = vic_rows.iloc[0]

    # 1. 52-week high 48.500 on 10/04/2024
    assert vic["f_ohlcv_hi252_price"] == 48500.0
    assert np.isclose(vic["f_ohlcv_dist_hi252"], -0.8247, atol=0.01)

    # 2. 3-year drawdown -51,8% to trough 12/02/2025
    assert np.isclose(vic["f_ohlcv_dd_peak756"], -51.7533, atol=0.01)

    # 3. Rebound +20,6%
    assert np.isclose(vic["f_ohlcv_rebound_trough"], 20.5514, atol=0.01)
    assert vic["f_ohlcv_sessions_since_trough"] == 20.0

    facts = json.loads(vic["facts_ohlcv"])
    metrics = {f["metric"]: f for f in facts}

    # Verify fact phrases (Wave 2 phrase fix: relate to current price)
    assert "hi252" in metrics
    assert "48.500" in metrics["hi252"]["phrase_vi"]
    assert "10/04/2024" in metrics["hi252"]["phrase_vi"]
    assert "0,8%" in metrics["hi252"]["phrase_vi"]
    assert metrics["hi252"]["phrase_vi"] == "Giá cách đỉnh 52 tuần (48.500, 10/04/2024) 0,8%"

    assert "rebound_3y_trough" in metrics
    p_3y = metrics["rebound_3y_trough"]["phrase_vi"]
    assert "20,6%" in p_3y
    assert "12/02/2025" in p_3y
    assert "51,8%" in p_3y
    assert "04/2022" in p_3y
    assert p_3y == "Phục hồi 20,6% từ đáy 3 năm (12/02/2025) sau khi giảm 51,8% từ đỉnh 04/2022"

    # Verify Wave 2 history facts on VIC
    assert "hist_close_high_since" in metrics
    assert metrics["hist_close_high_since"]["phrase_vi"] == "Giá cao nhất kể từ 04/2024"
    assert "hist_ret20_high_since" in metrics
    assert metrics["hist_ret20_high_since"]["phrase_vi"] == "Lợi suất 20 phiên cao nhất kể từ 08/2023"


def test_truncation_no_lookahead(raw_inputs, feat_df):
    """Mandatory truncation test: 30 random samples (np.random.default_rng(0)).

    Cutting DataFrames to date <= t must yield identical feature values, fact phrases, and salience.
    """
    sk = raw_inputs["skeleton"]
    rng = np.random.default_rng(0)
    sample_indices = rng.choice(len(sk), size=30, replace=False)
    sample_rows = sk.iloc[sample_indices]

    feature_cols = [c for c in feat_df.columns if c.startswith("f_ohlcv_")]

    for _, row in sample_rows.iterrows():
        sid = row["sample_id"]
        t = pd.to_datetime(row["date"])

        trunc_inputs = {
            "ohlcv_daily": raw_inputs["ohlcv_daily"][pd.to_datetime(raw_inputs["ohlcv_daily"]["date"]) <= t].copy(),
            "features_daily": raw_inputs["features_daily"][pd.to_datetime(raw_inputs["features_daily"]["date"]) <= t].copy(),
            "features_explain": raw_inputs["features_explain"][pd.to_datetime(raw_inputs["features_explain"]["date"]) <= t].copy(),
            "macro_daily": raw_inputs["macro_daily"][pd.to_datetime(raw_inputs["macro_daily"]["date"]) <= t].copy(),
            "skeleton": raw_inputs["skeleton"][pd.to_datetime(raw_inputs["skeleton"]["date"]) <= t].copy(),
        }

        df_trunc = compute(trunc_inputs)
        row_full = feat_df[feat_df["sample_id"] == sid].iloc[0]
        row_trunc = df_trunc[df_trunc["sample_id"] == sid].iloc[0]

        # Verify numeric features
        for col in feature_cols:
            v_f = row_full[col]
            v_t = row_trunc[col]
            if np.isnan(v_f) and np.isnan(v_t):
                continue
            assert np.isclose(v_f, v_t, rtol=1e-5, atol=1e-5), f"Mismatch in {col} for {sid}: full={v_f}, trunc={v_t}"

        # Verify facts (values, phrases, salience, direction)
        f_full = json.loads(row_full["facts_ohlcv"])
        f_trunc = json.loads(row_trunc["facts_ohlcv"])
        assert len(f_full) == len(f_trunc), f"Fact count mismatch for {sid}: full={len(f_full)}, trunc={len(f_trunc)}"
        for ff, ft in zip(f_full, f_trunc):
            assert ff["metric"] == ft["metric"], f"Metric mismatch for {sid}"
            if ff["value"] is not None and ft["value"] is not None:
                assert np.isclose(ff["value"], ft["value"], rtol=1e-5, atol=1e-5), f"Value mismatch for {sid}"
            assert ff["phrase_vi"] == ft["phrase_vi"], f"Phrase mismatch for {sid}: full='{ff['phrase_vi']}', trunc='{ft['phrase_vi']}'"
            assert ff["salience"] == ft["salience"], f"Salience mismatch for {sid}: full={ff['salience']}, trunc={ft['salience']}"
            assert ff["direction"] == ft["direction"], f"Direction mismatch for {sid}: full={ff['direction']}, trunc={ft['direction']}"


def test_all_phrase_numbers_come_from_values(feat_df):
    """Verify that every number in phrase_vi is grounded in fact value, feature, or date/period."""
    sample_rows = feat_df.sample(1000, random_state=0)
    check_cols = [c for c in feat_df.columns if c.startswith("f_ohlcv_")]

    for _, r in sample_rows.iterrows():
        facts = json.loads(r["facts_ohlcv"])
        sid = r["sample_id"]

        allowed = set(ALLOWED_CONSTANTS)

        # Allow formatted versions of key features
        for c in check_cols:
            val = r[c]
            if pd.notna(val):
                for dec in [0, 1, 2]:
                    s = fmt_num(val, dec)
                    allowed.add(s)
                    for part in NUM.findall(s):
                        allowed.add(part)
                    s_abs = fmt_num(abs(val), dec)
                    allowed.add(s_abs)
                    for part in NUM.findall(s_abs):
                        allowed.add(part)

        for f in facts:
            phrase = f["phrase_vi"]
            nums = set(NUM.findall(phrase))

            fact_allowed = set(allowed)
            f_val = f["value"]
            if f_val is not None:
                for dec in [0, 1, 2]:
                    s = fmt_num(f_val, dec)
                    fact_allowed.add(s)
                    for part in NUM.findall(s):
                        fact_allowed.add(part)
                    s_abs = fmt_num(abs(f_val), dec)
                    fact_allowed.add(s_abs)
                    for part in NUM.findall(s_abs):
                        fact_allowed.add(part)

            for n in nums:
                # Allow dates (e.g. DD/MM/YYYY or MM/YYYY)
                if "/" in n and all(p.isdigit() for p in n.split("/")):
                    continue
                assert n in fact_allowed, f"Unaccounted number '{n}' in phrase '{phrase}' for sample {sid}"


def test_facts_contract_and_cap(feat_df):
    """Verify facts adhere to the contract schema and maximum 8 facts cap."""
    for facts_json in feat_df["facts_ohlcv"].iloc[:2000]:
        facts = json.loads(facts_json)
        assert len(facts) <= 8, f"Exceeded maximum 8 facts: {len(facts)}"
        for f in facts:
            assert f["modality"] == "ohlcv"
            assert isinstance(f["metric"], str)
            assert f["value"] is None or isinstance(f["value"], (int, float))
            assert f["unit"] is None or isinstance(f["unit"], str)
            assert isinstance(f["period"], str)
            assert isinstance(f["source_span"], str)
            assert isinstance(f["phrase_vi"], str)
            assert f["salience"] is None or (isinstance(f["salience"], (int, float)) and f["salience"] >= 0)
            assert f["direction"] in ("+", "-", None)
            # Wording rule: start with a capital letter (never lowercase)
            assert not f["phrase_vi"][0].islower(), f"Phrase must start with capital letter: {f['phrase_vi']}"


def test_history_facts_exist(feat_df):
    """Verify that Wave 2 history facts (prefix hist_) exist and adhere to wording rules."""
    hist_metrics = set()
    found_diem_pct = False
    for facts_json in feat_df["facts_ohlcv"].iloc[:10000]:
        facts = json.loads(facts_json)
        for f in facts:
            if f["metric"].startswith("hist_"):
                hist_metrics.add(f["metric"])
                if "điểm %" in f["phrase_vi"]:
                    found_diem_pct = True

    assert len(hist_metrics) >= 3, f"Expected multiple hist_ metric types, found: {hist_metrics}"
    assert found_diem_pct, "Expected 'điểm %' wording in percentage-point change facts"


def test_runtime(raw_inputs):
    """Verify computation completes well under 3 minutes (180 seconds)."""
    t0 = time.time()
    _ = compute(raw_inputs)
    elapsed = time.time() - t0
    assert elapsed < 180.0, f"Compute took too long: {elapsed:.2f}s"
