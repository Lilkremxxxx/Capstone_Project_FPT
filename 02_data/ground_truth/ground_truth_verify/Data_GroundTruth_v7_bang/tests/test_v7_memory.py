import json
import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import v7_memory as vm  # noqa: E402
from common import work  # noqa: E402


@pytest.fixture(scope="module")
def built():
    inputs = vm.load_inputs()
    out, ep = vm.compute(inputs)
    return inputs, out, ep


def test_one_row_per_sample(built):
    _, out, _ = built
    sk = work("skeleton")
    assert len(out) == len(sk) and out["sample_id"].is_unique


def test_known_cases(built):
    _, out, ep = built
    pnj = ep[(ep.ticker == "PNJ") & (ep.cat == "legal_penalty") & (ep.date == "2026-07-03")]
    assert len(pnj) == 1 and pnj.excess20.iloc[0] < -30  # diamond-smuggling arrest
    facts = json.loads(out.set_index("sample_id").loc["PNJ_20260915", "facts_memory"])
    assert any("pháp lý" in f["phrase_vi"] and "07/2026" in f["phrase_vi"] for f in facts)


def test_truncation(built):
    """Cut every input at t and recompute: memory facts at t must not change."""
    inputs, out, _ = built
    full = out.set_index("sample_id")
    rows = inputs["samples"].sample(4, random_state=0)
    for r in rows.itertuples():
        t = pd.Timestamp(r.date)
        cut = {"ohlcv": inputs["ohlcv"][pd.to_datetime(inputs["ohlcv"]["date"]) <= t],
               "news": inputs["news"][pd.to_datetime(inputs["news"]["effective_trade_date"]) <= t],
               "samples": inputs["samples"][inputs["samples"]["sample_id"] == r.sample_id]}
        o2, _ = vm.compute(cut)
        a, b = full.loc[r.sample_id], o2.set_index("sample_id").loc[r.sample_id]
        assert json.loads(a["facts_memory"]) == json.loads(b["facts_memory"]), r.sample_id
        for c in [c for c in o2.columns if c.startswith("f_memory_")]:
            assert (pd.isna(a[c]) and pd.isna(b[c])) or a[c] == b[c], (r.sample_id, c)
