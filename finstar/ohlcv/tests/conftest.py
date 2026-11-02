import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipeline import io as pio  # noqa: E402
from pipeline.run import build_all  # noqa: E402


@pytest.fixture(scope="session")
def cfg():
    return pio.load_config()


@pytest.fixture(scope="session")
def raw(cfg):
    return pio.read_input(os.environ.get("FINSTAR_INPUT") or pio.path(cfg, "final_csv"))


@pytest.fixture(scope="session")
def built(raw, cfg):
    return build_all(raw, cfg)
