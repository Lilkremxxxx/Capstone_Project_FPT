"""Tầng tải dữ liệu: gộp phiên mới, phát hiện sửa số / sự kiện quyền, HTTP, ghi nguyên tử, mã bị trễ.
Chạy nhanh trên dữ liệu tổng hợp nhỏ, không gọi mạng."""
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

import pandas as pd
import pytest
import requests

from datafetch import common, incremental, reconcile

CFG = {"fetch": {"http": {"retries": 3, "timeout": 5}, "session_cutoff_hour": 17}}


class FakeSession:
    """Trả lần lượt các status đã cho; ghi số lần gọi để kiểm tra không thử lại khi 403."""

    def __init__(self, statuses):
        self.statuses = list(statuses)
        self.calls = 0

    def get(self, url, params=None, timeout=None):
        self.calls += 1
        code = self.statuses.pop(0)
        return SimpleNamespace(status_code=code, url=url, content=b"{}", json=lambda: {})


def _write_csv(path, df):
    df.to_csv(path, index=False)
    return str(path)


def test_merge_recent_appends_only_new_sessions(tmp_path):
    cp = _write_csv(tmp_path / "ACB.csv", pd.DataFrame({
        "tradingDate": ["2026-10-01T00:00:00", "2026-10-02T00:00:00"], "closePrice": [10.0, 11.0],
        "closePriceAdjusted": [9.0, 10.0]}))
    new = pd.DataFrame({"tradingDate": ["2026-10-02T00:00:00", "2026-10-05T00:00:00"],
                        "closePrice": [11.0, 12.0], "closePriceAdjusted": [10.0, 11.0]})
    rev = tmp_path / "revisions.jsonl"
    added, n_rev = incremental.merge_recent(cp, new, "vietcap", "mixed", incremental.VIETCAP_OUT, "ACB",
                                            date(2026, 10, 6), str(rev), apply_revisions=False)
    out = pd.read_csv(cp)
    assert (added, n_rev) == (1, 0)
    assert out["tradingDate"].tolist() == ["2026-10-01T00:00:00", "2026-10-02T00:00:00", "2026-10-05T00:00:00"]
    assert not rev.exists()


def test_merge_recent_logs_price_revision_and_keeps_old_value(tmp_path):
    cp = _write_csv(tmp_path / "ACB.csv", pd.DataFrame({
        "tradingDate": ["2026-10-01T00:00:00"], "closePrice": [10.0], "closePriceAdjusted": [9.0]}))
    new = pd.DataFrame({"tradingDate": ["2026-10-01T00:00:00"], "closePrice": [10.5], "closePriceAdjusted": [9.0]})
    rev = tmp_path / "revisions.jsonl"
    added, n_rev = incremental.merge_recent(cp, new, "vietcap", "mixed", incremental.VIETCAP_OUT, "ACB",
                                            date(2026, 10, 6), str(rev), apply_revisions=False)
    assert (added, n_rev) == (0, 1)
    assert pd.read_csv(cp)["closePrice"].tolist() == [10.0]  # không ghi đè khi thiếu --apply-revisions
    assert '"field": "closePrice"' in rev.read_text(encoding="utf-8")


def test_merge_recent_fills_blank_cell_of_newest_session_only(tmp_path):
    cp = _write_csv(tmp_path / "DCM.csv", pd.DataFrame({
        "tradingDate": ["30/10/2026", "02/11/2026"], "foreignBuyVolTotal": [None, None], "closePrice": [33300.0, 32200.0]}))
    new = pd.DataFrame({"tradingDate": ["30/10/2026", "02/11/2026"], "foreignBuyVolTotal": [38011.0, 764700.0],
                        "closePrice": [33300.0, 32200.0]})
    rev = tmp_path / "revisions.jsonl"
    added, n_rev = incremental.merge_recent(cp, new, "ssi", incremental.SSI_OUT, incremental.SSI_OUT, "DCM",
                                            date(2026, 11, 2), str(rev), apply_revisions=False)
    out = pd.read_csv(cp)
    assert (added, n_rev) == (0, 0) and not rev.exists()
    assert pd.isna(out["foreignBuyVolTotal"].iloc[0]) and out["foreignBuyVolTotal"].iloc[1] == 764700.0
    assert out["tradingDate"].tolist() == ["30/10/2026", "02/11/2026"]


def test_merge_recent_adjusted_change_requests_full_refetch(tmp_path):
    cp = _write_csv(tmp_path / "ACB.csv", pd.DataFrame({
        "tradingDate": ["2026-10-01T00:00:00"], "closePrice": [10.0], "closePriceAdjusted": [9.0]}))
    before = open(cp, encoding="utf-8").read()
    new = pd.DataFrame({"tradingDate": ["2026-10-01T00:00:00"], "closePrice": [10.0], "closePriceAdjusted": [8.0]})
    res = incremental.merge_recent(cp, new, "vietcap", "mixed", incremental.VIETCAP_OUT, "ACB",
                                   date(2026, 10, 6), str(tmp_path / "rev.jsonl"), apply_revisions=False)
    assert res is None
    assert open(cp, encoding="utf-8").read() == before  # cache không bị ghi khi cần tải lại


def test_merge_recent_keeps_ssi_date_format(tmp_path):
    cp = _write_csv(tmp_path / "ACB.csv", pd.DataFrame({
        "tradingDate": ["01/10/2026"], "closePrice": [10.0]}))
    new = pd.DataFrame({"tradingDate": ["05/10/2026"], "closePrice": [12.0]})
    added, _ = incremental.merge_recent(cp, new, "ssi", incremental.SSI_OUT, incremental.SSI_OUT, "ACB",
                                        date(2026, 10, 6), str(tmp_path / "rev.jsonl"), apply_revisions=False)
    out = pd.read_csv(cp)
    assert added == 1 and out["tradingDate"].tolist() == ["01/10/2026", "05/10/2026"]
    # reconcile đọc SSI bằng đúng định dạng dd/mm/yyyy
    pd.to_datetime(out["tradingDate"], format="%d/%m/%Y")


def test_get_response_stops_at_403_without_retry():
    sess = FakeSession([403, 200])
    with pytest.raises(PermissionError):
        common.get_response(sess, "http://x", {}, CFG)
    assert sess.calls == 1


def test_get_response_retries_5xx_then_succeeds(monkeypatch):
    monkeypatch.setattr(common.time, "sleep", lambda s: None)
    sess = FakeSession([503, 200])
    r = common.get_response(sess, "http://x", {}, CFG)
    assert r is not None and sess.calls == 2


def test_get_response_returns_none_for_missing_symbol():
    assert common.get_response(FakeSession([404]), "http://x", {}, CFG) is None


def test_get_response_gives_up_after_retries(monkeypatch):
    monkeypatch.setattr(common.time, "sleep", lambda s: None)
    sess = FakeSession([500, 500, 500])
    with pytest.raises(RuntimeError):
        common.get_response(sess, "http://x", {}, CFG)
    assert sess.calls == 3


def test_write_atomic_leaves_no_tmp_file(tmp_path):
    p = tmp_path / "sub" / "x.csv"
    common.write_atomic(str(p), lambda tmp: open(tmp, "w", encoding="utf-8").write("a,b\n1,2\n"))
    assert p.read_text(encoding="utf-8") == "a,b\n1,2\n"
    assert not (tmp_path / "sub" / "x.csv.tmp").exists()


def test_last_completed_session_respects_cutoff():
    vn = timezone(timedelta(hours=7))
    before_close = datetime(2026, 10, 14, 16, 30, tzinfo=vn)
    after_close = datetime(2026, 10, 14, 17, 5, tzinfo=vn)
    assert common.last_completed_session(CFG, before_close) == date(2026, 10, 13)
    assert common.last_completed_session(CFG, after_close) == date(2026, 10, 14)


def test_stale_tickers_flags_only_lagging_symbols():
    cal = pd.DatetimeIndex(pd.bdate_range("2026-10-01", "2026-10-07"))
    m = pd.DataFrame({
        "stock_id": ["ACB", "ACB", "VCB", "VCB", "ITA"],
        "Ngay": [pd.Timestamp("2026-10-01"), pd.Timestamp("2026-10-07"),
                 pd.Timestamp("2026-10-06"), pd.Timestamp("2026-10-07"), pd.Timestamp("2026-10-01")],
        "_in_vc": [True, True, True, True, True], "_in_ssi": [True, True, False, True, True]})
    stale = reconcile.stale_tickers(m, cal, max_lag=2)
    assert stale.to_dict() == {"ITA": 4}  # ACB đủ phiên mới nhất; ITA thiếu 4 phiên so với 07/10
    assert len(reconcile.stale_tickers(m, cal, max_lag=10)) == 0
