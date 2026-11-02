import pytest

from app.core.exceptions import AppError
from app.modules.data.explorer import console_sql, is_sensitive, valid_db
from app.modules.pipeline.service import parse_backup_log, parse_runs


def test_console_guard() -> None:
    assert console_sql("select 1;") == "SELECT * FROM (select 1) q LIMIT 500"
    assert console_sql("  WITH x AS (SELECT 1) SELECT * FROM x").startswith("SELECT * FROM (WITH x")
    for bad in ("DROP TABLE finstar.ohlcv_daily", "select 1; drop table x", "", "update t set a=1"):
        with pytest.raises(AppError):
            console_sql(bad)


def test_allowlist_and_masking() -> None:
    assert valid_db("fin_cap") == "fin_cap"
    for name in ("postgres", "EXE101", "knowledge_os", "template1", "fin_cap; drop"):
        with pytest.raises(AppError):
            valid_db(name)
    assert is_sensitive("password_hash") and is_sensitive("password_hash", is_owner=True)
    assert is_sensitive("token_hash") and is_sensitive("api_key") and not is_sensitive("api_key", is_owner=True)
    assert not is_sensitive("close")


def test_parse_runs_latest_first_with_totals() -> None:
    doc = [
        {"started": "a", "steps": [{"name": "s1", "ok": True, "rc": 0, "seconds": 1.5}], "ok": True},
        {
            "started": "b",
            "steps": [
                {"name": "s1", "ok": True, "rc": 0, "seconds": 2},
                {"name": "s2", "ok": False, "rc": 1, "seconds": 0.5},
            ],
            "ok": False,
            "failed_step": "s2",
        },
    ]
    runs = parse_runs(doc)
    assert [r["started"] for r in runs] == ["b", "a"]
    assert runs[0]["seconds"] == 2.5 and runs[0]["failed_step"] == "s2" and runs[0]["steps"][1]["ok"] is False
    assert parse_runs({"not": "a list"}) == []


def test_parse_backup_log_newest_first_and_failures() -> None:
    log = """2026-10-20 08:00:01 [START] fin_cap @ 100.82.138.69:5432
2026-10-20 08:02:00 [OK] fin_cap_20261020_0800.dump size=745M tables=39 duration=118s pruned=2
2026-10-20 12:00:01 [START] fin_cap @ 100.82.138.69:5432
2026-10-20 12:00:09 [FAIL] exit=1 pg_dump: error: connection refused
2026-10-20 16:00:00 [SKIP] đang có lần backup khác chạy
"""
    h = parse_backup_log(log)
    assert [x["status"] for x in h] == ["SKIP", "FAIL", "OK"]
    ok = h[2]
    assert (
        ok["name"] == "fin_cap_20261020_0800.dump" and ok["size"] == "745M" and ok["tables"] == 39 and ok["pruned"] == 2
    )
    assert ok["time"] == "2026-10-20T08:02:00+07:00" and "connection refused" in h[1]["message"]
