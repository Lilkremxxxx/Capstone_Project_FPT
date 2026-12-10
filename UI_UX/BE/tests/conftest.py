import os
import sys
from pathlib import Path

os.environ.setdefault("REQUIRE_MFA_FOR_ADMINS", "false")  # the 2FA tests switch it on explicitly
os.environ.setdefault("MLOPS_INGEST", "true")  # the MLOps flow tests push runs like the Tailscale instance does

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import subprocess  # noqa: E402

import pytest  # noqa: E402

from app.core.config import Settings  # noqa: E402

# Tests must never touch the real data: point them at the sibling `<db>_test` database (created once with
# `CREATE DATABASE finstar_app_test OWNER finstar_app`) before the app builds its engine.
_url = os.environ.get("TEST_DATABASE_URL") or Settings().database_url + "_test"
assert _url.rsplit("/", 1)[1].endswith("_test"), "refusing to run tests against a non-test database"
os.environ["DATABASE_URL"] = _url
from app.core.config import get_settings  # noqa: E402

get_settings.cache_clear()
subprocess.run(["alembic", "upgrade", "head"], cwd=PROJECT_ROOT, check=True, capture_output=True)

from app.core.rate_limit import _hits  # noqa: E402


@pytest.fixture(autouse=True)
def _ingest_flag_off_at_runtime(monkeypatch) -> None:
    """Writer routes are mounted at import (MLOPS_INGEST=true above); the passkey guard reads the flag per request."""
    monkeypatch.setattr(get_settings(), "mlops_ingest", False)


@pytest.fixture(autouse=True)
def _reset_rate_limits() -> None:
    """Tests share one fake client IP; start each with a clean counter."""
    _hits.clear()
