import numpy as np
import pandas as pd

from pipeline import splits


def test_split_boundaries(built, cfg):
    s = built["samples"]
    sp = cfg["splits"]
    tr = s[s.split == "train"]
    assert (tr.date <= sp["train_end"]).all() and (tr.label_end_date <= sp["train_end"]).all()
    va = s[s.split == "val"]
    assert (va.date >= sp["val_start"]).all() and (va.label_end_date <= sp["val_end"]).all()
    te = s[s.split == "test"]
    assert (te.date >= sp["test_start"]).all()
    # embargo: t của val/test cách phiên đầu của tập >= 5 phiên
    cal = built["calendar"]
    for name, start in [("val", sp["val_start"]), ("test", sp["test_start"])]:
        first = np.searchsorted(cal, pd.Timestamp(start))
        pos = np.searchsorted(cal, s.loc[s.split == name, "date"])
        assert (pos - first >= cfg["splits"]["embargo_sessions"]).all()
    assert set(s.split) <= {"train", "val", "test", "none"}


def test_no_trade_never_touched(built, cfg):
    s, c = built["samples"], built["clean"]
    nt = c["flag_no_trade"].to_numpy()
    L, h = cfg["window"]["length"], cfg["horizon"]
    for t in s["row"].to_numpy():
        assert nt[t - L + 1: t + h + 1].sum() == 0
        assert c["stock_id"].iat[t - L + 1] == c["stock_id"].iat[t + h]
    assert np.isfinite(built["X"]).all()


def test_label_definition(built, cfg):
    s, c = built["samples"], built["clean"]
    A = c["adj_close_pit"].to_numpy()
    t = s["row"].to_numpy()
    h = cfg["horizon"]
    fwd = A[t + h] / A[t] - 1
    fwd[np.abs(fwd) < cfg["labels"]["flat_tol"]] = 0
    assert np.allclose(fwd, s.fwd_ret_5d, atol=1e-12)
    assert (s.y_5d == (s.fwd_ret_5d > 0)).all()
    assert (s.is_flat == (s.fwd_ret_5d == 0)).all()
    assert (s.label_end_date.to_numpy() == c["date"].to_numpy()[t + h]).all()
    med = s.groupby("date").fwd_ret_5d.transform("median")
    assert (s.y_5d_rel == (s.fwd_ret_5d > med)).all()


def test_walk_forward(built, cfg):
    s = built["samples"]
    for f in splits.walk_forward(s, cfg):
        tr, te = s[f["train_mask"]], s[f["test_mask"]]
        assert tr.label_end_date.max() < te.date.min()
        assert (te.date.dt.year == f["test_year"]).all()
