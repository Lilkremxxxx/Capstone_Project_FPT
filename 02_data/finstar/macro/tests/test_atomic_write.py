"""Ghi file macro nguyên tử: không để lại .tmp, và np.save không đổi tên file tạm."""
import numpy as np
from pathlib import Path

from pipeline_macro.run import _save_npy, _write_parquet, _write_text

import pandas as pd


def test_save_npy_atomic_no_leftover(tmp_path):
    p = tmp_path / "macro_X.npy"
    _save_npy(p, np.arange(6, dtype="float32").reshape(2, 3))
    assert np.load(p).shape == (2, 3)
    assert sorted(x.name for x in tmp_path.iterdir()) == ["macro_X.npy"]


def test_text_and_parquet_atomic(tmp_path):
    _write_text(tmp_path / "a.json", '{"k": 1}')
    _write_parquet(pd.DataFrame({"x": [1.0]}), tmp_path / "b.parquet")
    assert (tmp_path / "a.json").read_text(encoding="utf-8").strip() == '{"k": 1}'
    assert sorted(x.name for x in tmp_path.iterdir()) == ["a.json", "b.parquet"]
