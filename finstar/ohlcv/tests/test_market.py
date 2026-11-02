"""--market vnindex: r_mkt = ln(1 + ret VN-Index), không rò rỉ, thiếu phiên thì dừng."""
import os

import numpy as np
import pytest

from pipeline import clean, leak, market
from pipeline import io as pio
from pipeline.run import build_all


@pytest.fixture(scope="module")
def vni(cfg):
    if not os.path.exists(pio.path(cfg, "vni_returns")):
        pytest.skip("chưa có vni_returns.parquet của pipeline macro")
    return market.load_vnindex(cfg)


@pytest.fixture(scope="module")
def built_vni(raw, cfg, vni):
    return build_all(raw, cfg, vni)


def test_r_mkt_is_vnindex(built_vni, vni):
    c = built_vni["clean"]
    got = c.groupby("date")["r_mkt"].first()
    assert np.allclose(got.to_numpy(), vni.reindex(got.index).to_numpy(), rtol=0, atol=1e-15)


def test_default_unchanged(built, raw, cfg):
    c, _ = clean.clean(raw, cfg)
    ew = c.groupby("date")["r"].mean()
    assert np.allclose(c.groupby("date")["r_mkt"].first().to_numpy(), ew.to_numpy(), equal_nan=True)


def test_missing_session_raises(raw, cfg, vni):
    with pytest.raises(ValueError):
        clean.clean(raw, cfg, vni.iloc[:-1])


def test_no_leak_vnindex(raw, built_vni, cfg):
    r = leak.check(raw, built_vni, cfg, n=40)
    assert not r["fails"], r["fails"][:5]


def test_rs20_cross_section_rank_invariant(built, built_vni):
    """Trong một ngày Σr_mkt như nhau cho mọi mã → thứ hạng rs20 cắt ngang không đổi giữa hai bản."""
    a = built["feat"][["date", "rs20"]].dropna()
    b = built_vni["feat"].loc[a.index, "rs20"]
    ra = a.groupby("date")["rs20"].rank()
    rb = b.groupby(a["date"]).rank()
    assert (ra.to_numpy() == rb.to_numpy()).mean() > 0.999
