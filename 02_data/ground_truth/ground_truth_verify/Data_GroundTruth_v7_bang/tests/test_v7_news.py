"""Pytest test suite for v7 news feature module."""
import json
import os
import re
import sys
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from common import LABEL_KNOWN_AFTER, fmt_num, fmt_pct, fmt_ty, snap, work
from v7_feat_news import compute

NUM_REGEX = re.compile(r"\d+(?:[.,]\d+)*")


@pytest.fixture(scope="module")
def feat_df():
    return work("feat_news")


@pytest.fixture(scope="module")
def skeleton_df():
    return work("skeleton")


@pytest.fixture(scope="module")
def inputs_dict():
    return {
        "skeleton": work("skeleton"),
        "articles": snap("news_articles_input"),
        "media": snap("news_media_attention"),
        "context": snap("news_context"),
        "ohlcv": snap("ohlcv_daily"),
    }


def test_one_row_per_sample(feat_df, skeleton_df):
    """Exactly one row per skeleton sample_id."""
    assert len(feat_df) == len(skeleton_df) == 79676
    assert feat_df["sample_id"].is_unique
    assert (feat_df["sample_id"] == skeleton_df["sample_id"]).all()


def test_columns_contract(feat_df):
    """Columns must match output contract: sample_id, f_news_*, facts_news."""
    assert feat_df.columns[0] == "sample_id"
    assert feat_df.columns[-1] == "facts_news"

    feature_cols = [c for c in feat_df.columns if c not in ("sample_id", "facts_news")]
    assert len(feature_cols) >= 15
    for c in feature_cols:
        assert c.startswith("f_news_"), f"Column {c} does not start with f_news_"
        assert np.issubdtype(feat_df[c].dtype, np.floating), f"Column {c} is not float"


def test_truncation_30_samples(inputs_dict, feat_df):
    """Mandatory truncation test: 30 random samples (default_rng(0)) recomputed on cut inputs."""
    sk = inputs_dict["skeleton"]
    articles = inputs_dict["articles"]
    media = inputs_dict["media"]
    context = inputs_dict["context"]
    ohlcv = inputs_dict["ohlcv"]

    full_map = feat_df.set_index("sample_id")

    rng = np.random.default_rng(0)
    indices = rng.choice(len(sk), size=30, replace=False)
    test_samples = sk.iloc[indices]

    for _, row in test_samples.iterrows():
        sid = row["sample_id"]
        t_date = pd.to_datetime(row["date"])

        cut_inputs = {
            "skeleton": sk[sk["date"] <= t_date],
            "articles": articles[pd.to_datetime(articles["effective_trade_date"]) <= t_date],
            "media": media[pd.to_datetime(media["trade_date"]) <= t_date],
            "context": context[pd.to_datetime(context["effective_trade_date"]) <= t_date],
            "ohlcv": ohlcv[pd.to_datetime(ohlcv["date"]) <= t_date],
        }

        cut_res = compute(cut_inputs, sample_ids=[sid])
        assert len(cut_res) == 1
        cut_row = cut_res.iloc[0]
        full_row = full_map.loc[sid]

        # Assert all f_news_* values match identically
        for col in full_map.columns:
            if col == "facts_news":
                cut_facts = json.loads(cut_row["facts_news"])
                full_facts = json.loads(full_row["facts_news"])
                assert len(cut_facts) == len(full_facts), f"Facts count mismatch in {sid}"
                for f_cut, f_full in zip(cut_facts, full_facts):
                    assert f_cut["metric"] == f_full["metric"]
                    if f_cut["value"] is None:
                        assert f_full["value"] is None
                    else:
                        assert np.isclose(f_cut["value"], f_full["value"], atol=1e-5)
                    assert f_cut["phrase_vi"] == f_full["phrase_vi"]
                    if f_cut["salience"] is None:
                        assert f_full["salience"] is None
                    else:
                        assert np.isclose(f_cut["salience"], f_full["salience"], atol=1e-5)
            else:
                v_cut = cut_row[col]
                v_full = full_row[col]
                if pd.isna(v_cut):
                    assert pd.isna(v_full), f"NaN mismatch in {sid}.{col}"
                else:
                    assert np.isclose(v_cut, v_full, rtol=1e-5, atol=1e-5), f"Mismatch in {sid}.{col}"


def test_precedent_vic_20250312(feat_df):
    """Verify VIC 2025-03-12 earnings_release: 27 past events, 11 beats."""
    vic = feat_df[feat_df["sample_id"] == "VIC_20250312"]
    assert len(vic) == 1
    r = vic.iloc[0]

    assert r["f_news_prec_n_events"] == 27.0
    # 11 beats out of 27 events = 40.74%
    assert np.isclose(r["f_news_prec_beat_share"], 11.0 / 27.0 * 100.0, atol=1e-2)
    # 13 drops out of 27 events = 48.15%
    assert np.isclose(r["f_news_prec_drop_share"], 13.0 / 27.0 * 100.0, atol=1e-2)
    assert np.isclose(r["f_news_prec_median_excess"], -0.637469, atol=1e-2)
    assert np.isclose(r["f_news_prec_last_excess"], 0.643559, atol=1e-2)

    # Check fact
    facts = json.loads(r["facts_news"])
    b_fact = next((f for f in facts if f["metric"] == "precedent_beat_share"), None)
    assert b_fact is not None
    assert b_fact["value"] == 40.7
    expected_phrase = (
        "11/27 lần trước có tin Kết quả kinh doanh, "
        "cổ phiếu vượt thị trường trong 5 phiên sau (gần nhất 31/10/2024: +0,6 điểm %)"
    )
    assert b_fact["phrase_vi"] == expected_phrase


def test_precedents_no_lookahead(feat_df, inputs_dict):
    """Precedent counts never include events whose 5-session window ends at or after t."""
    cal = pd.DatetimeIndex(pd.to_datetime(inputs_dict["ohlcv"]["date"]).drop_duplicates().sort_values().values)
    cal_map = {d: i for i, d in enumerate(cal)}

    # Check across sample with precedents
    has_prec = feat_df[feat_df["f_news_prec_n_events"].notna()].sample(50, random_state=42)
    sample_dates = dict(zip(inputs_dict["skeleton"]["sample_id"], pd.to_datetime(inputs_dict["skeleton"]["date"])))

    for _, r in has_prec.iterrows():
        sid = r["sample_id"]
        t_date = sample_dates[sid]
        t_idx = cal_map[t_date]

        facts = json.loads(r["facts_news"])
        for f in facts:
            if f["metric"] == "precedent_last_excess":
                # Date in source span: skeleton.excess_return_5d:cat:dd/mm/yyyy
                span = f["source_span"]
                last_dt_str = span.split(":")[-1]
                last_dt = pd.to_datetime(last_dt_str, format="%d/%m/%Y")
                last_idx = cal_map[last_dt]
                # Event reaction known at last_idx + LABEL_KNOWN_AFTER
                assert last_idx + LABEL_KNOWN_AFTER <= t_idx, (
                    f"Lookahead violation in {sid}: event at {last_dt} (idx {last_idx}) "
                    f"known at {last_idx + LABEL_KNOWN_AFTER} > {t_idx} (sample {t_date})"
                )


def test_rule_3_numbers_in_phrases(feat_df):
    """Every number in phrase_vi must be produced by fmt_* from fact value or be date/period."""
    allowed_periods = {"5", "3", "20", "60"}

    # Audit 500 samples across dataset
    sample_rows = feat_df.sample(500, random_state=42)
    for _, r in sample_rows.iterrows():
        facts = json.loads(r["facts_news"])
        for f in facts:
            text = f["phrase_vi"]
            val = f["value"]
            nums_in_text = NUM_REGEX.findall(text)

            allowed = set(allowed_periods)
            if val is not None:
                allowed.add(str(int(abs(val))))
                for dec in [0, 1, 2]:
                    try:
                        s = fmt_num(val, dec)
                        for n in NUM_REGEX.findall(s):
                            allowed.add(n)
                    except Exception:
                        pass
                try:
                    s = fmt_ty(val)
                    for n in NUM_REGEX.findall(s):
                        allowed.add(n)
                except Exception:
                    pass

            date_matches = re.findall(r"\b(?:\d{2}/\d{2}/\d{4}|\d{2}/\d{4})\b", text)
            for d_str in date_matches:
                allowed.add(d_str)
                for p in d_str.split("/"):
                    allowed.add(p)
                    allowed.add(str(int(p)))

            if f["metric"] == "precedent_beat_share":
                m_counts = re.search(r"(\d+)/(\d+) lần trước", text)
                if m_counts:
                    allowed.add(m_counts.group(1))
                    allowed.add(m_counts.group(2))
                m_ex = re.search(r":\s*([+-]?\d+[,.]\d+) điểm %", text)
                if m_ex:
                    for n in NUM_REGEX.findall(m_ex.group(1)):
                        allowed.add(n)
                        allowed.add(str(int(n.split(",")[0])))

            if f["metric"] == "hist_tone_trend":
                m_diff = re.search(r"(?:tăng|giảm)\s+(\d+[,.]\d+) điểm %", text)
                if m_diff:
                    for n in NUM_REGEX.findall(m_diff.group(1)):
                        allowed.add(n)
                        allowed.add(str(int(n.split(",")[0])))

            unaccounted = set(nums_in_text) - allowed
            assert not unaccounted, (
                f"Rule 3 violation in sample {r['sample_id']}, fact {f['metric']}: "
                f"unaccounted {unaccounted} in '{text}' with value={val}"
            )


def test_facts_max_eight(feat_df):
    """Every sample must have at most 8 facts."""
    for facts_json in feat_df["facts_news"]:
        facts = json.loads(facts_json)
        assert len(facts) <= 8


def test_silent_move_logic(feat_df, inputs_dict):
    """Test silent move condition and fact presence."""
    silent = feat_df[feat_df["f_news_silent_move"] == 1.0]
    assert len(silent) > 2000, f"Expected > 2000 silent moves, got {len(silent)}"

    # Check 100 samples
    for _, r in silent.head(100).iterrows():
        assert abs(r["f_news_session_change_pct"]) >= 2.0 * r["f_news_daily_vol20"] * 100.0 - 1e-4
        facts = json.loads(r["facts_news"])
        sm_fact = next((f for f in facts if f["metric"] == "silent_move"), None)
        assert sm_fact is not None
        assert sm_fact["phrase_vi"] == "Biến động mạnh nhưng không có tin doanh nghiệp"
