"""Hợp đồng dữ liệu chung: split, ánh xạ nhãn, mảng số, kịch bản theo nhãn, định dạng preds."""
import json
import os

import numpy as np
import pandas as pd
import pytest

from finstar_train import data


@pytest.fixture(scope="module")
def df():
    if not os.path.exists(data.PARQUET):
        pytest.skip("thiếu finstar_train_table_v4_1.parquet")
    return data.load(["kich_ban", "head2_mask", "ohlcv_window", "tabular_safe_vector", "tabular_safe_mask"])


def test_parquet_matches_manifest():
    if not os.path.exists(data.PARQUET):
        pytest.skip("thiếu parquet")
    data.verify_parquet()


def test_split_sizes_and_no_embargo(df):
    assert df["split"].value_counts().to_dict() == {"train": 58894, "test": 13959, "val": 5358}  # v4: 59.889 − 995 head1_mask = 0
    assert df["sample_id"].is_unique
    assert df.groupby("split")["head2_mask"].sum().to_dict() == {"train": 58626, "val": 5303, "test": 13930}  # v4_1: head2_mask 79.322 − head1_mask = 0 − embargo, trừ 3 tiêu đề kép


def test_splits_are_time_ordered(df):
    g = df.groupby("split")["date"].agg(["min", "max"])
    assert g.loc["train", "max"] < g.loc["val", "min"] and g.loc["val", "max"] < g.loc["test", "min"]


def test_label_map(df):
    assert set(df["y"]) == {0, 1, 2}
    assert (df.loc[df["label_direction"] == 1, "y"] == 2).all()  # UP -> cột p_up
    assert (df.loc[df["label_direction"] == -1, "y"] == 0).all()  # FLAT -> cột p_flat


def test_kich_ban_one_per_class(df):
    kb = data.kich_ban_by_class(df)
    assert kb[2].startswith("TĂNG") and kb[1].startswith("GIẢM") and kb[0].startswith("ĐI NGANG")


def test_arrays_shape(df):
    s = df.head(64)
    for col in ("ohlcv_window", "tabular_safe_vector", "tabular_safe_mask"):
        assert data.array(s, col).shape == (64, *data.ARRAY_SHAPES[col])


def test_fit_inner_match_lightgbm_v2_protocol():
    """Cùng cách tách với baseline LightGBM v2 (BASELINE_README.md, 02_... mục 5.5)."""
    if not os.path.exists(data.PARQUET):
        pytest.skip("thiếu parquet")
    fit, inner = data.select_rows("fit"), data.select_rows("inner")
    assert (len(fit), len(inner)) == (52728, 5926)  # v4: fit 53.723 − 995 head1_mask = 0, mốc ngày giữ nguyên
    assert str(fit["date"].max())[:10] == "2024-06-28" and str(inner["date"].min())[:10] == "2024-07-08"
    f23, i23, e23 = (data.select_rows(p, fold=2023) for p in ("fit", "inner", "val"))
    assert len(f23) == 31128 and i23["date"].nunique() == 76 and len(e23) == 11712
    assert not set(fit.sample_id) & set(inner.sample_id)


def test_tokens_join_by_sample_id_and_masked_zero(df):
    s = df.sample(500, random_state=0)
    t = data.tokens(s, ("macro", "tech", "trade"))
    assert t["macro"].shape == (500, 23) and t["tech"].shape == (500, 22) and t["trade"].shape == (500, 6)
    for g in ("macro", "tech", "trade"):
        assert (t[g][t[f"{g}_mask"] == 0] == 0).all()
    tick = data.json.load(open(data.TOKENS.replace("token_features.parquet", "token_spec.json"), encoding="utf-8"))["vocab"]["ticker"]
    assert [tick[i] for i in t["ids"][:, 0]] == s["ticker"].tolist()  # ghép đúng theo sample_id, không theo thứ tự dòng


def test_check_preds_rejects_bad_probs(df):
    s = df.head(4)
    P = np.full((4, 3), 1 / 3)
    data.check_preds(pd.DataFrame({"sample_id": s.sample_id, "split": s.split, "p_flat": P[:, 0], "p_down": P[:, 1],
                                   "p_up": P[:, 2], "pred_excess": 0.0, "explanation": None}))
    with pytest.raises(AssertionError):
        data.check_preds(pd.DataFrame({"sample_id": s.sample_id, "split": s.split, "p_flat": 0.5, "p_down": 0.5,
                                       "p_up": 0.5, "pred_excess": 0.0, "explanation": None}))
