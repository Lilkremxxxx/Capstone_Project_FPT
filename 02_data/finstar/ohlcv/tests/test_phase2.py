import gzip
import json
import os
import tempfile

import numpy as np
import pandas as pd
import pytest

from pipeline import phase2
from pipeline.calendar import SessionCalendar
from pipeline.event_study import EventStudy


@pytest.fixture(scope="module")
def cal(built, cfg):
    return SessionCalendar.from_frame(built["clean"], cfg)


def test_map_to_session(cal, cfg):
    s = cal.sessions
    d = s[100]
    cut = pd.Timestamp(cfg["phase2"]["session_cutoff"])
    before = d + pd.Timedelta(hours=cut.hour, minutes=cut.minute)
    after = before + pd.Timedelta(minutes=1)
    assert cal.map_to_session(before) == d                      # đúng giờ cắt -> phiên đó
    assert cal.map_to_session(after) == s[101]                  # sau giờ cắt -> phiên sau
    assert cal.map_to_session(d.strftime("%Y-%m-%d")) == d       # chỉ có ngày
    gap = next(i for i in range(len(s) - 1) if (s[i + 1] - s[i]).days > 1)
    holiday = s[gap] + pd.Timedelta(days=1)
    assert cal.map_to_session(holiday + pd.Timedelta(hours=9)) == s[gap + 1]   # ngày nghỉ -> phiên kế
    utc = (before.tz_localize(cfg["phase2"]["timezone"])).tz_convert("UTC")
    assert cal.map_to_session(utc) == d                          # có múi giờ
    assert pd.isna(cal.map_to_session(s[-1] + pd.Timedelta(days=30)))


def test_car_and_abn_vol(built, cfg):
    c = built["clean"]
    es = EventStudy(c, cfg)
    sym, date = cfg["checks"]["formula_cases"][0]
    g = c[c.stock_id == sym].reset_index(drop=True)
    i = int(np.flatnonzero(g.date == pd.Timestamp(date))[0])
    ev = g.date[i]
    res = es.car(sym, ev, (-1, 3))
    expect = sum(g.r[k] - g.r_mkt[k] for k in range(i - 1, i + 4))
    assert res["n_sessions"] == 5 and res["n_missing"] == 0
    assert np.isclose(res["car"], expect)
    w = cfg["phase2"]["abn_vol_window"]
    assert np.isclose(es.abn_vol(sym, ev), np.log(g.volume[i] / np.median(g.volume[i - w: i])))


def test_phase2_outputs(built, cfg):
    c = built["clean"]
    v = phase2.valuation_inputs(c, cfg)
    n = cfg["phase2"]["adv_window"]
    assert list(v.columns) == ["stock_id", "date", "close", "shares_outstanding", "market_cap", f"adv{n}"]
    a = phase2.annual_summary(c, cfg)
    assert not a.duplicated(["stock_id", "year"]).any()
    sym, date = cfg["checks"]["formula_cases"][0]
    y = pd.Timestamp(date).year
    row = a[(a.stock_id == sym) & (a.year == y)].iloc[0]
    g = c[(c.stock_id == sym) & (c.date.dt.year == y)]
    assert np.isclose(row.annual_return, np.exp(g.r.sum()) - 1)
    # evidence cards: mọi value truy ngược được về bảng/cột/ngày gốc
    s = built["samples"].iloc[:50]
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, phase2.evidence_name(cfg))
        phase2.evidence_cards(c, built["feat"], built["explain"], s, cfg, p)
        opener = gzip.open if p.endswith(".gz") else open
        with opener(p, "rt", encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    assert len(lines) == len(s)
    tables = {"features_raw": built["feat"], "features_explain": built["explain"], "ohlcv_clean": c}
    for line in lines[:10]:
        card = json.loads(line)
        for f in card["facts"]:
            tbl, col = f["source"].split(".")
            t = tables[tbl]
            val = t.loc[(t.stock_id == card["stock_id"]) & (t.date == pd.Timestamp(card["date"])), col]
            assert float(val.iloc[0]) == f["value"] and col == f["field"]
            assert f["as_of"] == card["date"]
