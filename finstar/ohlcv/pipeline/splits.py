"""Chia tập theo thời gian, embargo, walk-forward."""
import numpy as np
import pandas as pd


def _session_index(calendar):
    return pd.Series(np.arange(len(calendar)), index=pd.DatetimeIndex(calendar))


def assign(samples, calendar, cfg):
    """Gán cột split ∈ {train, val, test, none}. Mẫu thuộc tập khi cả t và label_end_date nằm trong tập;
    val/test loại thêm mẫu có t cách phiên đầu của tập < embargo phiên."""
    s = cfg["splits"]
    emb = s["embargo_sessions"]
    idx = _session_index(calendar)
    t, e = samples["date"], samples["label_end_date"]
    ranges = {
        "train": (calendar[0], pd.Timestamp(s["train_end"])),
        "val": (pd.Timestamp(s["val_start"]), pd.Timestamp(s["val_end"])),
        "test": (pd.Timestamp(s["test_start"]), calendar[-1]),
    }
    split = pd.Series("none", index=samples.index, dtype=object)
    bounds = {}
    for name, (lo, hi) in ranges.items():
        inside = (t >= lo) & (t <= hi) & (e >= lo) & (e <= hi)
        if name != "train":
            first = calendar[calendar >= lo][0]
            min_t = calendar[idx[first] + emb]
            inside &= t >= min_t
            bounds[name] = {"start": lo.date(), "end": hi.date() if name != "test" else None,
                            "first_session": first.date(), "embargo_first_t": min_t.date()}
        else:
            bounds[name] = {"start": None, "end": hi.date()}
        split[inside] = name
    samples["split"] = split.values
    return samples, bounds


def walk_forward_years(samples, cfg):
    """Năm test: từ test_from_year đến năm của mẫu cuối (tự thêm năm mới khi có dữ liệu)."""
    return list(range(cfg["splits"]["walk_forward"]["test_from_year"], int(samples["date"].dt.year.max()) + 1))


def walk_forward(samples, cfg):
    """Fold theo năm: test = mẫu có t và label_end_date trong năm Y;
    train = mẫu có label_end_date < MM-DD của năm Y−1."""
    wf = cfg["splits"]["walk_forward"]
    folds = []
    for y in walk_forward_years(samples, cfg):
        cut = pd.Timestamp(f"{y - 1}-{wf['train_label_end_before']}")
        tr = samples["label_end_date"] < cut
        te = (samples["date"].dt.year == y) & (samples["label_end_date"].dt.year == y)
        folds.append({"test_year": y, "train_label_end_before": cut.date(),
                      "n_train": int(tr.sum()), "n_test": int(te.sum()),
                      "train_mask": tr.to_numpy(), "test_mask": te.to_numpy()})
    return folds
