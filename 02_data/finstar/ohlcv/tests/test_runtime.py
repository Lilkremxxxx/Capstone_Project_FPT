"""Khóa mẫu ổn định và ghi thư mục nguyên tử (chạy hằng ngày)."""
import os

import numpy as np
import pandas as pd
import pytest

from pipeline.run import atomic_dir, stable_sample_id


def test_sample_id_stable_and_order_free():
    stock = ["FPT", "VCB", "FPT"]
    date = pd.to_datetime(["2024-01-02", "2024-01-02", "2024-01-03"])
    a = stable_sample_id(stock, date)
    assert len(set(a.tolist())) == 3
    # thêm phiên mới / đổi thứ tự hàng không đổi khóa của mẫu cũ
    b = stable_sample_id(["VCB", "FPT"], pd.to_datetime(["2024-01-02", "2024-01-02"]))
    assert b[0] == a[1] and b[1] == a[0]
    assert a.dtype == np.int64 and (a >= 0).all()


def test_atomic_dir_success_replaces_old(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "old.txt").write_text("cũ", encoding="utf-8")
    with atomic_dir(str(out)) as tmp:
        open(os.path.join(tmp, "new.txt"), "w", encoding="utf-8").write("mới")
    assert not (out / "old.txt").exists()
    assert (out / "new.txt").read_text(encoding="utf-8") == "mới"
    assert not (tmp_path / "out.tmp").exists() and not (tmp_path / "out.prev").exists()


def test_atomic_dir_failure_keeps_old(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "old.txt").write_text("cũ", encoding="utf-8")
    with pytest.raises(RuntimeError):
        with atomic_dir(str(out)) as tmp:
            open(os.path.join(tmp, "half.txt"), "w", encoding="utf-8").write("nửa vời")
            raise RuntimeError("lỗi giữa chừng")
    assert (out / "old.txt").read_text(encoding="utf-8") == "cũ"
    assert not (out / "half.txt").exists()
    assert not (tmp_path / "out.tmp").exists()
