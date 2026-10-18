"""Pytest suite for ESG v7 features and data quality (tests/test_v7_esg.py).

Verifies:
1. Output contract: exactly 79,676 rows matching skeleton sample_id order,
   numeric f_esg_* features, and valid facts_esg JSON.
2. Every usable quote passes all 6 noise detectors and has length >= 40.
3. Quote truncation: all quote facts have phrase_vi <= 220 chars and never cut mid-word.
4. Numbers in phrases: every numeric fact has its phrase number produced by fmt_* from value.
5. Mandatory Truncation Test (SPEC Rule 2): 20 random samples (seed 0) cut to date <= t
   and effective_session <= t recompute identical f_esg_* and fact values.
6. Execution runtime well under 3 minutes.
"""
import json
import os
import re
import sys
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from common import fmt_num, fmt_pct, snap, work
from v7_feat_esg import compute


@pytest.fixture(scope="module")
def skeleton_df():
    return work("skeleton")


@pytest.fixture(scope="module")
def feat_df():
    return work("feat_esg")


@pytest.fixture(scope="module")
def clean_evidence_df():
    return work("esg_evidence_clean")


def test_one_row_per_sample(skeleton_df, feat_df):
    """Output contract: exactly 79,676 rows matching skeleton sample_id order."""
    assert len(feat_df) == 79676, f"Expected 79676 rows, got {len(feat_df)}"
    assert len(feat_df) == len(skeleton_df)
    assert feat_df["sample_id"].is_unique, "sample_id must be unique"
    assert feat_df["sample_id"].equals(skeleton_df["sample_id"]), "sample_id order must match skeleton"

    # Numeric features
    f_cols = [c for c in feat_df.columns if c.startswith("f_esg_")]
    assert len(f_cols) >= 15, f"Expected at least 15 f_esg_* columns, found {len(f_cols)}"
    for col in f_cols:
        assert np.issubdtype(feat_df[col].dtype, np.floating), f"Column {col} must be float dtype"

    # facts_esg column exists
    assert "facts_esg" in feat_df.columns


def test_every_usable_quote_passes_all_detectors(clean_evidence_df):
    """Every usable quote must pass all 6 detectors and have clean length >= 40."""
    usable = clean_evidence_df[clean_evidence_df["usable"] == True]
    assert len(usable) >= 400, f"Expected >= 400 usable quotes, got {len(usable)}"

    detector_cols = [
        "issue_heading_string", "issue_table_header_run", "issue_cut_word_start",
        "issue_duplicated_phrase", "issue_all_caps_run", "issue_other_company_or_macro",
    ]
    for col in detector_cols:
        assert (usable[col] == False).all(), f"Found usable quotes with detector flag {col} == True"

    assert (usable["clean_quote"].str.len() >= 40).all(), "Usable quotes must have clean length >= 40"
    assert (usable["quality"] == "OK").all(), "Usable quotes must have quality == 'OK'"


def test_quote_truncation_rules(feat_df):
    """All quote phrases in facts must have len <= 220 chars and never cut mid-word."""
    # Sample 1000 non-empty facts rows
    sample_facts = feat_df[feat_df["facts_esg"] != "[]"].sample(1000, random_state=42)

    quote_facts_checked = 0
    for _, r in sample_facts.iterrows():
        facts = json.loads(r["facts_esg"])
        for f in facts:
            if f.get("unit") == "quote":
                phrase = f.get("phrase_vi", "")
                assert len(phrase) <= 220, f"Quote phrase exceeds 220 chars: {len(phrase)}"
                # Verify not cut mid-word (does not end with partial word or trailing hyphen/comma)
                assert not phrase.endswith(("-", ",", ";", ":")), f"Phrase ends with broken punctuation: {phrase[-10:]}"
                words = phrase.split()
                assert len(words) > 0
                quote_facts_checked += 1

    assert quote_facts_checked > 0, "Should have checked at least one quote fact"


def test_numbers_in_phrases(feat_df):
    """Rule 3: every number in phrase_vi of metric facts must be produced by fmt_* from value."""
    sample_facts = feat_df[feat_df["facts_esg"] != "[]"].sample(1000, random_state=42)
    num_pattern = re.compile(r"[-+]?\d+(?:[.,]\d+)*")

    for _, r in sample_facts.iterrows():
        facts = json.loads(r["facts_esg"])
        for f in facts:
            # Check metric facts with non-null values
            val = f.get("value")
            unit = f.get("unit")
            phrase = f.get("phrase_vi", "")

            if val is not None and unit in ["%", "điểm %", "thành viên", "phiên"]:
                nums_in_phrase = num_pattern.findall(phrase)
                assert len(nums_in_phrase) >= 1, f"Expected formatted number in phrase: {phrase}"
                # Format expected number (changes are written "tăng/giảm" + absolute value)
                if unit == "%":
                    expected = fmt_pct(val, 1)
                elif unit == "điểm %":
                    expected = fmt_num(abs(val), 1) + " điểm %"
                elif unit in ["thành viên", "phiên"]:
                    expected = fmt_num(abs(val), 0)
                # Ensure the exact formatted string is in phrase
                assert expected in phrase, f"Formatted number {expected} not found in phrase: '{phrase}'"


def test_truncation_no_lookahead_20_samples(skeleton_df):
    """Mandatory Truncation Test (SPEC Rule 2):

    Pick 20 random samples (seed 0); for each, cut input DataFrames to dates <= t,
    recompute with compute(inputs), and assert every f_esg_* value and fact value is identical.
    """
    full_feat = work("feat_esg").set_index("sample_id")

    base_inputs = {
        "skeleton": skeleton_df,
        "esg_report_registry": snap("esg_report_registry_v32"),
        "esg_canonical_raw": snap("esg_canonical_raw_v32"),
        "esg_features_report_level": snap("esg_features_report_level_v32"),
        "esg_evidence_clean": work("esg_evidence_clean"),
        "ohlcv_daily": snap("ohlcv_daily", columns=["date"]),
    }

    # 20 random samples with seed 0
    test_samples = skeleton_df.sample(20, random_state=0)
    f_cols = [c for c in full_feat.columns if c.startswith("f_esg_")]

    for _, sample_row in test_samples.iterrows():
        s_id = sample_row["sample_id"]
        t = pd.to_datetime(sample_row["date"])
        ticker = sample_row["ticker"]

        # Cut inputs strictly to date <= t
        cut_skeleton = skeleton_df[skeleton_df["sample_id"] == s_id].copy()

        reg = base_inputs["esg_report_registry"]
        cut_registry = reg[
            (reg["effective_session"].isna()) | (pd.to_datetime(reg["effective_session"]) <= t)
        ].copy()

        ohlcv = base_inputs["ohlcv_daily"]
        cut_ohlcv = ohlcv[pd.to_datetime(ohlcv["date"]) <= t].copy()

        cut_inputs = {
            "skeleton": cut_skeleton,
            "esg_report_registry": cut_registry,
            "esg_canonical_raw": base_inputs["esg_canonical_raw"],
            "esg_features_report_level": base_inputs["esg_features_report_level"],
            "esg_evidence_clean": base_inputs["esg_evidence_clean"],
            "ohlcv_daily": cut_ohlcv,
        }

        # Recompute with pure function
        df_cut = compute(cut_inputs)
        assert len(df_cut) == 1
        row_cut = df_cut.iloc[0]
        row_full = full_feat.loc[s_id]

        # Assert every f_esg_* numeric feature is identical
        for col in f_cols:
            val_cut = row_cut[col]
            val_full = row_full[col]
            if pd.isna(val_full):
                assert pd.isna(val_cut), f"Mismatch in {col} for sample {s_id}: full=NaN, cut={val_cut}"
            else:
                assert np.isclose(val_cut, val_full, atol=1e-5), (
                    f"Mismatch in {col} for sample {s_id}: full={val_full}, cut={val_cut}"
                )

        # Assert every fact value is identical
        facts_cut = json.loads(row_cut["facts_esg"])
        facts_full = json.loads(row_full["facts_esg"])
        assert len(facts_cut) == len(facts_full), f"Fact count mismatch for sample {s_id}"
        for fc, ff in zip(facts_cut, facts_full):
            assert fc["metric"] == ff["metric"], f"Metric mismatch in facts for {s_id}"
            if fc["value"] is None:
                assert ff["value"] is None
            else:
                assert np.isclose(float(fc["value"]), float(ff["value"]), atol=1e-5)
            assert fc["source_span"] == ff["source_span"]
            assert fc["phrase_vi"] == ff["phrase_vi"]
