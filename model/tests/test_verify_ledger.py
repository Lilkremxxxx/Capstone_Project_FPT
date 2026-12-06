"""tools/verify_ledger.py on the sealed benchmark and on tampered copies."""
import json
import os
import shutil
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import verify_ledger as V  # noqa: E402

UNI = json.load(open(os.path.join(V.LB, "universe.json"), encoding="utf-8"))["tickers"]


def test_sealed_benchmark_has_no_hard_failure():
    sessions, issues = V.verify()
    assert len(sessions) == 30
    assert [i for i in issues if i[0] == "fail"] == []
    late = {(s, m.split(":")[0].split()[0]) for sev, s, m in issues if sev == "late"}
    # the documented back-fills (first sessions, PROTOCOL §4/§8) are reported, not hidden
    assert ("2026-10-22", "team.json") in late and ("2026-10-23", "team.json") in late


def test_tampered_file_fails(tmp_path):
    lb = tmp_path / "lb"
    shutil.copytree(V.LB, lb, ignore=shutil.ignore_patterns("*.py", "*.sh", "prompts", "docs", "scores"))
    p = lb / "predictions" / "2026-10-30" / "team.json"
    p.write_bytes(p.read_bytes().replace(b'"ACB"', b'"ACB" ', 1))
    _, issues = V.verify(str(lb))
    assert ("fail", "2026-10-30", "team.json sha256 differs from the ledger") in issues


def _doc(preds, session="2026-10-30"):
    return {"session": session, "predictions": preds}


def _row(t, pf=0.3, pd=0.3, pu=0.4, label="UP"):
    return {"ticker": t, "label": label, "p_flat": pf, "p_down": pd, "p_up": pu}


def test_schema_ok_for_complete_session():
    assert V.check_schema(_doc([_row(t) for t in UNI]), "2026-10-30", UNI) == []


@pytest.mark.parametrize("doc, needle", [
    (_doc([_row("ACB"), _row("ACB")]), "duplicate"),
    (_doc([_row("ACB", 0.5, 0.5, 0.5)]), "probabilities"),
    (_doc([_row("ACB", -0.1, 0.6, 0.5)]), "probabilities"),
    (_doc([_row("ACB", float("nan"), 0.5, 0.5)]), "probabilities"),
    (_doc([_row("ACB", label="BUY")]), "label"),
    (_doc([_row("ZZZ")]), "outside the universe"),
    (_doc([_row("ACB")], session="2026-10-29"), "session field"),
])
def test_schema_failures(doc, needle):
    problems = V.check_schema(doc, "2026-10-30", UNI)
    assert any(sev == "fail" and needle in m for sev, m in problems), problems


def test_missing_tickers_are_a_warning():
    problems = V.check_schema(_doc([_row("ACB")]), "2026-10-30", UNI)
    assert problems == [("warn", f"{len(UNI) - 1}/{len(UNI)} tickers missing")]


def test_deadline_skips_weekend():
    assert V.deadline("2026-10-30").strftime("%Y-%m-%d %H:%M") == "2026-11-02 09:00"  # Friday -> Monday
