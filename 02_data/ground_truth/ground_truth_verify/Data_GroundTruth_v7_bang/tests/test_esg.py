"""Tests for ESG pillar ground truth v6."""
import json
import os
import re
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from common import fmt_num, snap, work

NUM = re.compile(r"\d+(?:[.,/]\d+)*")


@pytest.fixture(scope="module")
def datasets():
    sk = work("skeleton")
    esg = work("esg_by_sample")
    strict = snap("esg_daily_asof_strict_v32")
    return sk, esg, strict


def test_one_row_per_sample(datasets):
    sk, esg, _ = datasets
    assert len(esg) == 79676, f"Expected 79676 rows, got {len(esg)}"
    assert len(esg) == len(sk)
    assert esg["sample_id"].is_unique, "sample_id is not unique"
    assert esg["sample_id"].equals(sk["sample_id"]), "sample_id order does not match skeleton"


def test_effective_session_le_date_for_available_samples(datasets):
    sk, esg, _ = datasets
    avail = esg["esg_report_available"] == 1
    assert avail.sum() == 62717

    eff_dt = pd.to_datetime(esg.loc[avail, "esg_effective_session"])
    sample_dt = pd.to_datetime(sk.loc[avail, "date"])

    le = eff_dt <= sample_dt
    assert le.all(), f"Found {(~le).sum()} samples where effective_session > sample date"


def test_strict_table_equality_on_overlap(datasets):
    sk, esg, strict = datasets

    esg_with_keys = esg.copy()
    esg_with_keys["ticker"] = sk["ticker"]
    esg_with_keys["date_str"] = pd.to_datetime(sk["date"]).dt.strftime("%Y-%m-%d")

    strict_work = strict.copy()
    strict_work["date_str"] = pd.to_datetime(strict_work["prediction_date"]).dt.strftime("%Y-%m-%d")

    cmp = esg_with_keys.merge(strict_work, left_on=["ticker", "date_str"], right_on=["stock_id", "date_str"], suffixes=("_m", "_s"))
    assert len(cmp) == 75296, f"Expected 75296 overlap rows, got {len(cmp)}"

    # Metadata columns
    assert ((cmp["esg_report_id"] == cmp["report_id"]) | (cmp["esg_report_id"].isna() & cmp["report_id"].isna())).all()
    assert ((cmp["esg_fiscal_year"] == cmp["fiscal_year"]) | (cmp["esg_fiscal_year"].isna() & cmp["fiscal_year"].isna())).all()
    assert ((cmp["esg_effective_session"] == cmp["effective_session"]) | (cmp["esg_effective_session"].isna() & cmp["effective_session"].isna())).all()

    # All model feature columns
    feature_cols = [c for c in strict.columns if any(c.startswith(p) for p in ["state_", "mask_", "norm_", "log_", "delta_"])]
    check_cols = ["report_available", "report_age_days", "report_age_years"] + feature_cols

    for c in check_cols:
        m_val = cmp[f"esg_{c}"]
        s_val = cmp[c]
        if np.issubdtype(m_val.dtype, np.floating):
            diff = np.abs(m_val - s_val)
            assert (m_val.isna() == s_val.isna()).all(), f"NaN mismatch in {c}"
            max_diff = diff.dropna().max() if len(diff.dropna()) > 0 else 0.0
            assert max_diff < 1e-9, f"Max diff >= 1e-9 in {c}: {max_diff}"
        else:
            assert (m_val == s_val).all(), f"Int mismatch in {c}"


def test_unavailable_samples_have_chua_co(datasets):
    _, esg, _ = datasets
    unavail = esg[esg["esg_report_available"] == 0]
    assert len(unavail) == 16959

    assert unavail["esg_pillar_vi"].str.contains("Chưa có").all(), "Missing 'Chưa có' in pillar text"
    assert unavail["esg_prompt_vi"].str.contains("chưa có").all(), "Missing 'chưa có' in prompt text"
    assert (unavail["esg_facts_json"] == "[]").all(), "Unavailable samples must have empty facts JSON"
    assert unavail["esg_report_id"].isna().all()
    assert unavail["esg_fiscal_year"].isna().all()
    assert unavail["esg_effective_session"].isna().all()


def test_numbers_grounded_in_facts_or_metadata(datasets):
    _, esg, _ = datasets

    unique_patterns = esg.drop_duplicates(subset=["esg_pillar_vi", "esg_facts_json"]).copy()

    for _, r in unique_patterns.iterrows():
        text = r["esg_pillar_vi"]
        avail = r["esg_report_available"]

        if avail == 0:
            assert "Chưa có" in text
            continue

        fy = str(int(r["esg_fiscal_year"]))
        eff = pd.to_datetime(r["esg_effective_session"]).strftime("%d/%m/%Y")

        allowed = {"4", fy, eff}
        for part in eff.split("/"):
            allowed.add(part)
            allowed.add(str(int(part)))

        facts = json.loads(r["esg_facts_json"])
        for f in facts:
            val = f["value"]
            if isinstance(val, (int, float)):
                v_str = fmt_num(val, 1 if f["unit"] == "%" else 0)
                allowed.add(v_str)
                for m in NUM.findall(v_str):
                    allowed.add(m)
            if "source_span" in f and ":p" in f["source_span"]:
                pg = f["source_span"].split(":p")[1]
                allowed.add(pg)

        nums_in_text = set(NUM.findall(text))
        unaccounted = nums_in_text - allowed
        assert not unaccounted, f"Sample with report {r['esg_report_id']} has unaccounted numbers: {unaccounted} in text:\n{text}"
