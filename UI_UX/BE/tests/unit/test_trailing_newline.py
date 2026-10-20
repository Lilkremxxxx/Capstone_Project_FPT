"""Audit L3: a validation regex anchored with `$` accepts a trailing newline; every one must use `\\Z`."""

import pytest

from app.modules.admin import policy
from app.modules.auth import mfa


@pytest.mark.parametrize(("pattern", "good"), [(policy._NAME, "folder/x"), (mfa._CODE_RE, "123456")])
def test_a_trailing_newline_never_passes(pattern, good) -> None:
    assert pattern.match(good)
    assert not pattern.match(good + "\n")
