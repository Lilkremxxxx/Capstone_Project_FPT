"""Test suite for v7 market explanation features module."""
import json
import os
import re
import sys
import time
import numpy as np
import pandas as pd
import pytest

# Support importing from scripts
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

from common import fmt_num, fmt_pct, snap, work
from v7_feat_market import compute

NUM = re.compile(r"\d+(?:[.,/]\d+)*")


@pytest.fixture(scope="module")
def datasets():
    sk = work("skeleton")
    feat_market = work("feat_market")
    md = snap("macro_daily")
    fd = snap("features_daily")
    od = snap("ohlcv_daily", [
        "stock_id", "date", "adj_close_pit", "foreign_buy_val",
        "foreign_sell_val", "matched_value", "foreign_owned_pct",
        "foreign_current_room", "foreign_total_room"
    ])
    esg = snap("esg_canonical_raw_v32", ["stock_id", "sector", "sector_group"]).drop_duplicates()

    inputs = {
        "policy_events": work("sbv_policy_rate_events"),
        "skeleton": sk,
        "macro_daily": md,
        "features_daily": fd,
        "ohlcv_daily": od,
        "esg": esg
    }
    return sk, feat_market, inputs


def test_one_row_per_sample(datasets):
    """Exactly one row per skeleton sample_id with matching order."""
    sk, feat_market, _ = datasets
    assert len(feat_market) == 79676, f"Expected 79676 rows, got {len(feat_market)}"
    assert len(feat_market) == len(sk)
    assert feat_market["sample_id"].is_unique, "sample_id is not unique"
    assert feat_market["sample_id"].equals(sk["sample_id"]), "sample_id does not match skeleton"


def test_feature_columns_and_facts_contract(datasets):
    """Check feature types, JSON integrity, and fact schema contract."""
    _, feat_market, _ = datasets
    feat_cols = [c for c in feat_market.columns if c.startswith("f_market_")]
    assert len(feat_cols) == 29, f"Expected 29 f_market_* features, got {len(feat_cols)}"

    for c in feat_cols:
        assert np.issubdtype(feat_market[c].dtype, np.floating), f"Column {c} is not float"

    allowed_periods = {
        "5 phiên", "20 phiên", "60 phiên", "252 phiên", "1 năm",
        "kỳ gần nhất", "phiên t", "chu kỳ hiện tại", "các đợt trước"
    }

    # Sample check 500 rows for JSON structure and constraints
    for facts_str in feat_market["facts_market"].iloc[::150]:
        facts = json.loads(facts_str)
        assert len(facts) <= 8, f"More than 8 facts found in sample: {len(facts)}"
        for f in facts:
            assert f["modality"] == "market"
            assert isinstance(f["metric"], str)
            assert f["period"] in allowed_periods or re.match(r"^(\d{2}/)?\d{2}/\d{4}$", f["period"]), f"Unexpected period: {f['period']}"
            assert f["source_span"].startswith(("macro_daily.", "features_daily.", "ohlcv_daily.", "finstar_gt.sbv_policy_rate_events"))
            assert isinstance(f["phrase_vi"], str)
            assert f["phrase_vi"][0].isupper(), f"Phrase must start with a capital letter: '{f['phrase_vi']}'"
            assert f["salience"] is None or f["salience"] >= 0
            assert f["direction"] in ["+", "-", None]


def test_market_facts_identical_for_two_tickers_on_the_same_date(datasets):
    """Market-level facts (from macro_daily) must be strictly identical for any two tickers on the same date."""
    sk, feat_market, _ = datasets
    df = feat_market.copy()
    df["date"] = pd.to_datetime(sk["date"])
    df["ticker"] = sk["ticker"]

    # Test across 20 distinct multi-ticker dates
    date_counts = df.groupby("date")["ticker"].nunique()
    test_dates = date_counts[date_counts >= 10].sample(20, random_state=42).index

    for d in test_dates:
        sub = df[df["date"] == d]
        first_market_facts = None
        for _, row in sub.head(5).iterrows():
            facts = json.loads(row["facts_market"])
            # Filter market-level facts
            macro_facts = [
                (f["metric"], f["value"], f["unit"], f["period"], f["phrase_vi"], f["salience"], f["direction"])
                for f in facts if f["source_span"].startswith("macro_daily.")
            ]
            if first_market_facts is None:
                first_market_facts = macro_facts
            else:
                assert macro_facts == first_market_facts, f"Market facts differ on date {d} for ticker {row['ticker']}"


def test_numbers_grounded_in_facts_and_periods(datasets):
    """Every number in phrase_vi must be produced by fmt_* from fact's value or be a period/date."""
    _, feat_market, _ = datasets
    # Check 1,000 distinct fact JSON strings
    sample_jsons = feat_market["facts_market"].drop_duplicates().sample(
        min(1000, feat_market["facts_market"].nunique()), random_state=42
    )

    ALLOWED_CONSTANTS = {"1", "5", "20", "60", "252"}

    for facts_str in sample_jsons:
        facts = json.loads(facts_str)
        for f in facts:
            phrase = f["phrase_vi"]
            val = f["value"]
            period = f["period"]
            allowed = set(NUM.findall(period)) | ALLOWED_CONSTANTS
            if val is not None:
                for dec in [0, 1, 2]:
                    allowed.update(NUM.findall(fmt_num(val, dec)))
                    allowed.update(NUM.findall(fmt_pct(val, dec, signed=True)))
                    allowed.update(NUM.findall(fmt_pct(val, dec, signed=False)))

            nums_in_phrase = set(NUM.findall(phrase))
            unaccounted = nums_in_phrase - allowed
            assert not unaccounted, f"Unaccounted numbers {unaccounted} in phrase '{phrase}' (allowed: {allowed})"


def test_mandatory_truncation_30_samples(datasets):
    """Truncation test: cutting inputs to date <= t reproduces identical features, phrases and salience."""
    sk, feat_market, inputs = datasets

    rng = np.random.default_rng(0)
    sample_indices = rng.choice(len(sk), size=30, replace=False)

    for idx in sample_indices:
        s_row = sk.iloc[idx]
        s_id = s_row["sample_id"]
        s_date = pd.to_datetime(s_row["date"])

        # Truncate all input DataFrames strictly to date <= s_date
        inputs_trunc = {
            "skeleton": sk[pd.to_datetime(sk["date"]) <= s_date].copy(),
            "macro_daily": inputs["macro_daily"][pd.to_datetime(inputs["macro_daily"]["date"]) <= s_date].copy(),
            "features_daily": inputs["features_daily"][pd.to_datetime(inputs["features_daily"]["date"]) <= s_date].copy(),
            "ohlcv_daily": inputs["ohlcv_daily"][pd.to_datetime(inputs["ohlcv_daily"]["date"]) <= s_date].copy(),
            "esg": inputs["esg"].copy(),
            "policy_events": inputs["policy_events"][pd.to_datetime(inputs["policy_events"]["effective_date"]) <= s_date].copy(),
        }

        trunc_res = compute(inputs_trunc)

        full_sample = feat_market[feat_market["sample_id"] == s_id].iloc[0]
        trunc_sample = trunc_res[trunc_res["sample_id"] == s_id].iloc[0]

        # Verify all numerical features
        for col in feat_market.columns:
            if col.startswith("f_market_"):
                v1 = full_sample[col]
                v2 = trunc_sample[col]
                assert np.isclose(v1, v2, equal_nan=True), f"Sample {s_id} {col} mismatch: full={v1}, trunc={v2}"

        # Verify facts (metric, value, phrase, salience, direction)
        f1 = json.loads(full_sample["facts_market"])
        f2 = json.loads(trunc_sample["facts_market"])
        assert len(f1) == len(f2), f"Sample {s_id} fact count mismatch: {len(f1)} vs {len(f2)}"
        for item1, item2 in zip(f1, f2):
            assert item1["metric"] == item2["metric"], f"Sample {s_id} metric mismatch"
            assert np.isclose(item1["value"], item2["value"], equal_nan=True), f"Sample {s_id} value mismatch"
            assert item1["phrase_vi"] == item2["phrase_vi"], f"Sample {s_id} phrase mismatch: {item1['phrase_vi']} != {item2['phrase_vi']}"
            assert np.isclose(item1["salience"], item2["salience"], equal_nan=True), f"Sample {s_id} salience mismatch"
            assert item1["direction"] == item2["direction"], f"Sample {s_id} direction mismatch"


def test_vic_20250312_and_phrase_fixes(datasets):
    """Verify phrase fixes and history features on key samples including VIC_20250312."""
    sk, feat_market, _ = datasets
    vic_row = feat_market[feat_market["sample_id"] == "VIC_20250312"].iloc[0]
    facts = json.loads(vic_row["facts_market"])
    metrics = {f["metric"]: f for f in facts}

    assert "usd_ret20" in metrics
    assert metrics["usd_ret20"]["phrase_vi"] == "Chỉ số DXY giảm 4,5% trong 20 phiên"

    assert "spx_ret5" in metrics
    assert metrics["spx_ret5"]["phrase_vi"] == "Chỉ số SPX giảm 3,6% trong 5 phiên"

    assert "vni_dd252" in metrics
    assert metrics["vni_dd252"]["phrase_vi"] == "VN-Index đang ở vùng đỉnh 1 năm"

    assert "foreign_ownership_chg20_pct" in metrics
    assert metrics["foreign_ownership_chg20_pct"]["unit"] == "điểm %"
    assert "điểm %" in metrics["foreign_ownership_chg20_pct"]["phrase_vi"]
    assert metrics["foreign_ownership_chg20_pct"]["phrase_vi"] == "Tỷ lệ sở hữu nước ngoài tăng 0,21 điểm % trong 20 phiên"

    assert vic_row["f_market_hist_policy_sessions"] == 432.0
    assert vic_row["f_market_hist_policy_direction"] == 1.0


def test_runtime_under_3_minutes(datasets):
    """Vectorized pipeline execution must complete in well under 3 minutes."""
    _, _, inputs = datasets
    t0 = time.time()
    res = compute(inputs)
    elapsed = time.time() - t0
    assert len(res) == 79676
    assert elapsed < 180.0, f"Execution took {elapsed:.2f}s, exceeding 180s"
