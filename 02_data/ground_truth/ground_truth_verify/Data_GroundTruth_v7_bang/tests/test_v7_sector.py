"""Test suite for v7 sector explanation features module."""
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
from v7_feat_sector import compute, load_inputs

# Match numbers with decimal/thousands separators: e.g. 11,6 or 38,9 or 48
NUM = re.compile(r"\d+(?:[.,]\d+)*")


@pytest.fixture(scope="module")
def datasets():
    inputs = load_inputs()
    feat_sector = work("feat_sector")
    sk = inputs["skeleton"]
    return sk, feat_sector, inputs


def test_one_row_per_sample(datasets):
    """Exactly one row per skeleton sample_id with matching order."""
    sk, feat_sector, _ = datasets
    assert len(feat_sector) == 79676, f"Expected 79676 rows, got {len(feat_sector)}"
    assert len(feat_sector) == len(sk)
    assert feat_sector["sample_id"].is_unique, "sample_id is not unique"
    assert feat_sector["sample_id"].equals(sk["sample_id"]), "sample_id does not match skeleton"


def test_sector_map_has_48_stocks_and_no_duplicated_daily_rows(datasets):
    """The sector map has exactly 48 stocks and no duplicated daily rows after merge."""
    _, _, inputs = datasets
    esg_in = inputs["esg_canonical_raw_v32"].drop_duplicates("stock_id")
    assert len(esg_in) == 48, f"Expected 48 stocks, got {len(esg_in)}"
    assert esg_in["stock_id"].nunique() == 48

    od_in = inputs["ohlcv_daily"]
    n_rows = len(od_in)
    merged = od_in.merge(esg_in[["stock_id", "sector", "sector_group"]], on="stock_id", how="left")
    assert len(merged) == n_rows, "sector merge duplicated daily rows"


def test_feature_columns_and_facts_contract(datasets):
    """Check feature types, JSON integrity, and fact schema contract."""
    _, feat_sector, _ = datasets
    feat_cols = [c for c in feat_sector.columns if c.startswith("f_sector_")]
    assert len(feat_cols) == 27, f"Expected 27 f_sector_* features, got {len(feat_cols)}"

    for c in feat_cols:
        assert np.issubdtype(feat_sector[c].dtype, np.floating), f"Column {c} is not float"

    allowed_periods = {"5 phiên", "20 phiên", "phiên t", "kỳ gần nhất"}

    # Sample check rows for JSON structure and constraints
    for facts_str in feat_sector["facts_sector"].iloc[::100]:
        facts = json.loads(facts_str)
        assert len(facts) <= 8, f"More than 8 facts found in sample: {len(facts)}"
        for f in facts:
            assert f["modality"] == "sector"
            assert isinstance(f["metric"], str)
            assert f["period"] in allowed_periods or re.match(r"^(\d{2}/)?\d{2}/\d{4}$", f["period"]), f"Unexpected period: {f['period']}"
            assert f["source_span"].startswith(("ohlcv_daily.", "features_daily.", "bctc_filings_v7.", "news_articles_input."))
            assert isinstance(f["phrase_vi"], str)
            assert not f["phrase_vi"][0].islower(), f"Phrase must start with capital letter: '{f['phrase_vi']}'"
            assert f["salience"] is None or f["salience"] >= 0
            assert f["direction"] in ["+", "-", None]


def test_breadth_facts_identical_for_two_tickers_on_the_same_date(datasets):
    """Market breadth facts must be strictly identical for any two tickers on the same date."""
    sk, feat_sector, _ = datasets
    df = feat_sector.copy()
    df["date"] = pd.to_datetime(sk["date"])
    df["ticker"] = sk["ticker"]

    # Test across 20 distinct multi-ticker dates
    date_counts = df.groupby("date")["ticker"].nunique()
    test_dates = date_counts[date_counts >= 10].sample(20, random_state=42).index

    for d in test_dates:
        sub = df[df["date"] == d]
        first_breadth_facts = None
        for _, row in sub.head(5).iterrows():
            facts = json.loads(row["facts_sector"])
            # Filter breadth facts
            breadth_facts = [
                (f["metric"], f["value"], f["unit"], f["period"], f["phrase_vi"], f["salience"], f["direction"])
                for f in facts if f["metric"].startswith("breadth_")
            ]
            if first_breadth_facts is None:
                first_breadth_facts = breadth_facts
            else:
                assert breadth_facts == first_breadth_facts, f"Breadth facts differ on date {d} for ticker {row['ticker']}"


def test_numbers_grounded_in_facts_and_periods(datasets):
    """Every number in phrase_vi must be produced by fmt_* from fact's value or be a period/date/rank/count."""
    _, feat_sector, _ = datasets
    sample_jsons = feat_sector["facts_sector"].drop_duplicates().sample(
        min(1000, feat_sector["facts_sector"].nunique()), random_state=42
    )

    # Allowed constant counts / ranks stated in period or phrase rules:
    # 7: total sectors in market
    # 48: total tickers in market
    # 4, 5, 9, 10, 12: ticker counts per effective sector
    # 1 to 12: rank or peer filing count
    ALLOWED_CONSTANTS = {"1", "5", "7", "20", "48"} | {str(i) for i in range(1, 13)}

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
    sk, feat_sector, inputs = datasets

    rng = np.random.default_rng(0)
    sample_indices = rng.choice(len(sk), size=30, replace=False)

    for idx in sample_indices:
        s_row = sk.iloc[idx]
        s_id = s_row["sample_id"]
        s_date = pd.to_datetime(s_row["date"])
        # Prediction time 14:45 local on date s_date
        s_date_utc = s_date.tz_localize("Asia/Ho_Chi_Minh").tz_convert("UTC") + pd.Timedelta(hours=14, minutes=45)

        # Truncate all input DataFrames strictly
        inputs_trunc = {
            "skeleton": sk[pd.to_datetime(sk["date"]) <= s_date].copy(),
            "ohlcv_daily": inputs["ohlcv_daily"][pd.to_datetime(inputs["ohlcv_daily"]["date"]) <= s_date].copy(),
            "features_daily": inputs["features_daily"][pd.to_datetime(inputs["features_daily"]["date"]) <= s_date].copy(),
            "esg_canonical_raw_v32": inputs["esg_canonical_raw_v32"].copy(),
            "news_articles_input": inputs["news_articles_input"][
                pd.to_datetime(inputs["news_articles_input"]["effective_trade_date"]) <= s_date
            ].copy(),
            "bctc_filings_v7": inputs["bctc_filings_v7"][
                inputs["bctc_filings_v7"]["available_at"] <= s_date_utc
            ].copy(),
        }

        trunc_res = compute(inputs_trunc)

        full_sample = feat_sector[feat_sector["sample_id"] == s_id].iloc[0]
        trunc_sample = trunc_res[trunc_res["sample_id"] == s_id].iloc[0]

        # Verify all numerical features
        for col in feat_sector.columns:
            if col.startswith("f_sector_"):
                v1 = full_sample[col]
                v2 = trunc_sample[col]
                assert np.isclose(v1, v2, equal_nan=True), f"Sample {s_id} {col} mismatch: full={v1}, trunc={v2}"

        # Verify facts (metric, value, phrase, salience, direction)
        f1 = json.loads(full_sample["facts_sector"])
        f2 = json.loads(trunc_sample["facts_sector"])
        assert len(f1) == len(f2), f"Sample {s_id} fact count mismatch: {len(f1)} vs {len(f2)}"
        for item1, item2 in zip(f1, f2):
            assert item1["metric"] == item2["metric"], f"Sample {s_id} metric mismatch"
            if item1["value"] is None:
                assert item2["value"] is None, f"Sample {s_id} metric {item1['metric']} value mismatch: None vs {item2['value']}"
            else:
                assert item2["value"] is not None, f"Sample {s_id} metric {item1['metric']} value mismatch: {item1['value']} vs None"
                assert np.isclose(item1["value"], item2["value"], equal_nan=True), f"Sample {s_id} value mismatch: {item1['value']} vs {item2['value']}"
            assert item1["phrase_vi"] == item2["phrase_vi"], f"Sample {s_id} phrase mismatch: '{item1['phrase_vi']}' != '{item2['phrase_vi']}'"
            assert np.isclose(item1["salience"], item2["salience"], equal_nan=True), f"Sample {s_id} salience mismatch"
            assert item1["direction"] == item2["direction"], f"Sample {s_id} direction mismatch"


def test_key_samples_and_phrase_validation(datasets):
    """Verify facts and features on key samples including VIC_20250312, ACB_20220512, and VIC_20230105."""
    sk, feat_sector, _ = datasets
    df = feat_sector.copy()
    df["date"] = pd.to_datetime(sk["date"])
    df["ticker"] = sk["ticker"]

    # 1. VIC on 2025-03-12
    vic_row = df[df["sample_id"] == "VIC_20250312"].iloc[0]
    facts_vic = json.loads(vic_row["facts_sector"])
    metrics_vic = {f["metric"]: f for f in facts_vic}

    assert "sec_momentum_rank" in metrics_vic
    assert metrics_vic["sec_momentum_rank"]["phrase_vi"] == "Nhóm bất động sản tăng 11,6% trong 20 phiên, mạnh nhất trong 7 nhóm ngành"
    assert "stock_sec_ret20_rank" in metrics_vic
    assert metrics_vic["stock_sec_ret20_rank"]["phrase_vi"] == "Đứng thứ 2/10 trong nhóm bất động sản về lợi suất 20 phiên"
    assert "sec_memory_last_drawdown" in metrics_vic
    assert "điểm %" in metrics_vic["sec_memory_last_drawdown"]["phrase_vi"]
    assert metrics_vic["sec_memory_last_drawdown"]["phrase_vi"] == "Trong đợt nhóm bất động sản giảm sâu 08/2024, cổ phiếu giảm ít hơn trung vị ngành 18,1 điểm %"

    # 2. ACB on 2022-05-12
    acb_row = df[df["sample_id"] == "ACB_20220512"].iloc[0]
    facts_acb = json.loads(acb_row["facts_sector"])
    metrics_acb = {f["metric"]: f for f in facts_acb}
    assert "stock_sec_ret20_rank" in metrics_acb
    assert metrics_acb["stock_sec_ret20_rank"]["phrase_vi"] == "Đứng thứ 2/12 trong nhóm ngân hàng về lợi suất 20 phiên"

    # 3. VIC on 2023-01-05 (11/2022 memory event)
    vic_mem_row = df[(df["ticker"] == "VIC") & (df["date"] == "2023-01-05")].iloc[0]
    facts_vic_mem = json.loads(vic_mem_row["facts_sector"])
    metrics_vic_mem = {f["metric"]: f for f in facts_vic_mem}
    assert "sec_memory_last_drawdown" in metrics_vic_mem
    assert metrics_vic_mem["sec_memory_last_drawdown"]["phrase_vi"] == "Trong đợt nhóm bất động sản giảm sâu 11/2022, cổ phiếu giảm ít hơn trung vị ngành 43,8 điểm %"


def test_runtime_under_3_minutes(datasets):
    """Vectorized pipeline execution must complete in well under 3 minutes."""
    _, _, inputs = datasets
    t0 = time.time()
    res = compute(inputs)
    elapsed = time.time() - t0
    assert len(res) == 79676
    assert elapsed < 180.0, f"Execution took {elapsed:.2f}s, exceeding 180s"
