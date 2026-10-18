"""Tests for quarterly fundamentals (BCTC) explanation feature module - v7."""
import json
import os
import re
import sys
import time
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from common import calendar, fmt_num, fmt_pct, work
from v7_feat_bctc import FEATURE_COLS, compute, vn_float

NUM = re.compile(r"\d+(?:[.,]\d+)*")


@pytest.fixture(scope="module")
def skeleton_df():
    return work("skeleton")


@pytest.fixture(scope="module")
def feat_bctc_df():
    return work("feat_bctc")


@pytest.fixture(scope="module")
def filings_df():
    return work("bctc_filings_v7")


def test_one_row_per_sample(feat_bctc_df, skeleton_df):
    """Exactly one row per skeleton sample_id."""
    assert len(feat_bctc_df) == 79676
    assert len(feat_bctc_df) == len(skeleton_df)
    assert feat_bctc_df["sample_id"].is_unique
    assert feat_bctc_df["sample_id"].equals(skeleton_df["sample_id"])

    # Check required columns
    expected_cols = {"sample_id", "facts_bctc"} | set(FEATURE_COLS)
    assert set(feat_bctc_df.columns) == expected_cols

    # Check numeric types
    for c in FEATURE_COLS:
        assert np.issubdtype(feat_bctc_df[c].dtype, np.floating), f"{c} is not float"

    # Check unavailable samples
    unavail_mask = skeleton_df["bctc_filing_id"].isna()
    assert unavail_mask.sum() == 4241
    unavail_feats = feat_bctc_df.loc[unavail_mask]
    for c in FEATURE_COLS:
        assert unavail_feats[c].isna().all(), f"{c} should be NaN for unavailable samples"
    assert (unavail_feats["facts_bctc"] == "[]").all(), "Unavailable samples must have empty facts JSON"


def test_truncation_no_lookahead(skeleton_df):
    """Mandatory truncation test on 30 random samples (seed 0)."""
    cal = calendar()
    rng = np.random.default_rng(0)
    sample_indices = rng.choice(len(skeleton_df), size=30, replace=False)

    full_res = compute({"skeleton": skeleton_df, "calendar": cal})

    for idx in sample_indices:
        sample_row = skeleton_df.iloc[idx]
        t = sample_row["date"]
        sk_cut = skeleton_df[skeleton_df["date"] <= t].copy()
        cal_cut = cal[cal <= t]

        cut_res = compute({"skeleton": sk_cut, "calendar": cal_cut})

        row_full = full_res.loc[idx]
        row_cut = cut_res.loc[idx]

        for c in FEATURE_COLS:
            v_full = row_full[c]
            v_cut = row_cut[c]
            assert np.isclose(v_full, v_cut, equal_nan=True), (
                f"Mismatch in {c} for sample {sample_row['sample_id']}: full={v_full}, cut={v_cut}"
            )

        facts_full = json.loads(row_full["facts_bctc"])
        facts_cut = json.loads(row_cut["facts_bctc"])
        assert len(facts_full) == len(facts_cut), f"Facts count mismatch for {sample_row['sample_id']}"
        for ff, fc in zip(facts_full, facts_cut):
            assert ff["metric"] == fc["metric"]
            assert np.isclose(ff["value"], fc["value"], equal_nan=True)
            assert ff["phrase_vi"] == fc["phrase_vi"]
            assert np.isclose(ff["salience"], fc["salience"])
            assert ff["direction"] == fc["direction"]


def test_roundtrip_parsed_values(filings_df, skeleton_df):
    """A parsed value round-trips to the exact text for 50 random filings."""
    unique_fids = filings_df["filing_id"].drop_duplicates()
    rng = np.random.default_rng(42)
    sample_fids = rng.choice(unique_fids.values, size=50, replace=False)

    bctc_lines = {}
    sample_fids_set = set(sample_fids)
    sub_sk = skeleton_df[skeleton_df["bctc_filing_id"].isin(sample_fids_set)][["bctc_filing_id", "v5_text_prompt_prefix"]].drop_duplicates("bctc_filing_id")
    for r in sub_sk.itertuples(index=False):
        fid = r.bctc_filing_id
        for ln in r.v5_text_prompt_prefix.split("\n"):
            if ln.startswith("BCTC "):
                bctc_lines[fid] = ln
                break

    for fid in sample_fids:
        raw_text = bctc_lines[fid]
        filing_rows = filings_df[filings_df["filing_id"] == fid]
        for _, metric_row in filing_rows.iterrows():
            name = metric_row["name"]
            val = metric_row["value"]
            yoy = metric_row["yoy"]

            assert name in raw_text, f"{name} not found in text for filing {fid}"

            # Verify that the value parsed from text equals metric_row['value']
            # Find the segment in raw_text corresponding to name
            pattern = re.escape(name) + r"\s+([-+]?[\d.,]+)"
            m_val = re.search(pattern, raw_text)
            assert m_val is not None, f"Could not find numeric value for {name} in {fid}"
            parsed_val = vn_float(m_val.group(1))
            assert np.isclose(parsed_val, val), f"Value roundtrip mismatch for {name} in {fid}: {parsed_val} != {val}"

            if pd.notna(yoy):
                pattern_yoy = re.escape(name) + r"[^;)]*?\(([+-]?[\d.,]+)% YoY\)"
                m_yoy = re.search(pattern_yoy, raw_text)
                assert m_yoy is not None, f"Could not find YoY for {name} in {fid}"
                parsed_yoy = vn_float(m_yoy.group(1))
                assert np.isclose(parsed_yoy, yoy), f"YoY roundtrip mismatch for {name} in {fid}: {parsed_yoy} != {yoy}"


def test_facts_contract_and_numbers(feat_bctc_df):
    """Verify fact schema, salience rules, direction, and number grounding."""
    avail_feats = feat_bctc_df[feat_bctc_df["f_bctc_sessions_since_available"].notna()]

    for _, r in avail_feats.iloc[:300].iterrows():
        facts = json.loads(r["facts_bctc"])
        assert len(facts) <= 8, f"Too many facts ({len(facts)}) in {r['sample_id']}"

        for f in facts:
            assert f["modality"] == "bctc"
            assert f["metric"] in {
                "npat_yoy", "revenue_yoy", "npat_streak", "gross_margin_change",
                "gross_margin", "ocf_profit_divergence", "ocf",
                "credit_growth", "credit_growth_change", "npl_ratio",
                "npl_ratio_change", "casa", "casa_change",
                "hist_record_npat", "hist_record_revenue", "hist_turning_point",
                "hist_turning_point_yoy", "hist_npat_yoy_vs_range",
                "hist_reaction_precedent", "hist_reaction_recent",
                "hist_reaction_median"
            }
            assert f["salience"] is not None and f["salience"] >= 0
            # No trivial facts (salience < 0.5) unless the sample would otherwise have no BCTC fact
            assert f["salience"] >= 0.5 or len(facts) == 1, (
                f"Trivial fact ({f['metric']}, salience={f['salience']}) emitted in sample with {len(facts)} facts"
            )
            assert f["direction"] in {"+", "-", None}

            phrase = f["phrase_vi"]
            # Start phrase with capital letter
            assert phrase[0].isupper(), f"Phrase does not start with a capital letter: '{phrase}'"

            # Every number in phrase must be grounded in the fact's value or date/period components
            nums_in_phrase = NUM.findall(phrase)
            val = f["value"]
            allowed = {"4", "5", "8"}
            # Allow dates (years 2020..2026, months 01..12, quarters 1..4) and period counts (1..35)
            for yr in range(2020, 2027):
                allowed.add(str(yr))
            for m in range(1, 13):
                allowed.add(f"{m:02d}")
                allowed.add(str(m))
            for q in range(1, 5):
                allowed.add(str(q))
            for k in range(1, 35):
                allowed.add(str(k))

            if isinstance(val, (int, float)) and not np.isnan(val):
                for dec in [0, 1, 2]:
                    v_str = fmt_num(val, dec)
                    allowed.add(v_str)
                    for n in NUM.findall(v_str):
                        allowed.add(n)
                # Also abs value for streak/negative numbers
                v_abs = abs(val)
                for dec in [0, 1, 2]:
                    v_str = fmt_num(v_abs, dec)
                    allowed.add(v_str)
                    for n in NUM.findall(v_str):
                        allowed.add(n)

            for n in nums_in_phrase:
                assert n in allowed, f"Unaccounted number {n} in phrase: '{phrase}' with value={val}"


def test_freshness_and_staleness_logic(feat_bctc_df):
    """Verify fresh window (<= 10 sessions) and staleness (> 120 days) flags."""
    avail = feat_bctc_df.dropna(subset=["f_bctc_sessions_since_available"])
    assert len(avail) == 75435

    fresh = avail["f_bctc_is_fresh"] == 1.0
    expected_fresh = avail["f_bctc_sessions_since_available"] <= 10.0
    assert (fresh == expected_fresh).all(), "Fresh flag does not match <= 10 sessions"

    stale = avail["f_bctc_is_stale"] == 1.0
    expected_stale = avail["f_bctc_age_days"] > 120.0
    assert (stale == expected_stale).all(), "Stale flag does not match > 120 days"


def test_runtime_under_3min(skeleton_df):
    """Full compute pipeline must run in under 3 minutes."""
    cal = calendar()
    t0 = time.time()
    res = compute({"skeleton": skeleton_df, "calendar": cal})
    elapsed = time.time() - t0
    assert len(res) == 79676
    assert elapsed < 180.0, f"Runtime too slow: {elapsed:.2f}s >= 180s"
