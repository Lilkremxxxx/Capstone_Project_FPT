"""Kiểm thử đơn vị + kiểm thử trên đầu ra thật (nếu đã chạy pipeline)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline_macro.asof import asof_join
from pipeline_macro.checks import calendar_test, leak_tests
from pipeline_macro.clean import clean_brent
from pipeline_macro.features import FEATURES, GROUPS, compute_features, lr_sessions
from pipeline_macro.join import sample_arrays
from pipeline_macro.scale import fit_scaler, transform

OUT = Path(__file__).resolve().parents[1] / "out_macro"
OHLCV_OUT = Path(__file__).resolve().parents[2] / "ohlcv" / "out"
MAX_AGE = {"fx": 10, "usd": 10, "brent": 10, "petrol": 45, "spx": 10, "vni": 0}


def _series(dates, seed, lag, level=100.0):
    rng = np.random.default_rng(seed)
    v = level * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates))))
    return pd.DataFrame({"obs_date": dates, "value": v, "avail_date": dates + pd.Timedelta(days=lag)})


@pytest.fixture(scope="module")
def synth():
    bdays = pd.bdate_range("2018-12-03", "2021-06-30")
    vn = bdays[bdays.dayofweek < 5]
    T = vn[vn >= "2020-01-02"]
    petrol_dates = pd.DatetimeIndex(pd.date_range("2019-01-03", "2021-06-30", freq="10D"))
    sbv = _series(vn.delete(slice(100, 110)), 1, 0, 23000)  # có lỗ hổng 10 ngày
    inp = {
        "usdvnd_sbv": sbv, "dxy": _series(bdays, 2, 1), "brent_yahoo": _series(bdays, 3, 1, 60),
        "brent_fred": _series(bdays, 4, 1, 60), "spx": _series(bdays, 5, 1, 3000), "vnindex": _series(vn, 6, 0, 1000),
        "e5ron92_retail": _series(petrol_dates, 7, 1, 20000), "_brent_thr": 0.05, "_vn_calendar": vn,
    }
    return inp, T


def test_asof_age_and_mask():
    T = pd.DatetimeIndex(["2020-01-06", "2020-01-07", "2020-01-30"])
    obs = pd.DataFrame({"obs_date": pd.to_datetime(["2020-01-03", "2020-01-06"]), "x": [1.0, 2.0]})
    obs["avail_date"] = obs["obs_date"] + pd.Timedelta(days=1)
    j = asof_join(T, obs, ["x"], 10)
    assert list(j["age_days"]) == [3.0, 1.0, 24.0]
    assert list(j["mask"]) == [0, 0, 1]
    assert np.isnan(j["x"].iloc[2]) and j["x"].iloc[1] == 2.0


def test_asof_prefers_latest_obs_on_tie():
    obs = pd.DataFrame({"obs_date": pd.to_datetime(["2020-01-02", "2020-01-03"]),
                        "avail_date": pd.to_datetime(["2020-01-03", "2020-01-03"]), "x": [1.0, 2.0]})
    j = asof_join(pd.DatetimeIndex(["2020-01-03"]), obs, ["x"], 10)
    assert j["x"].iloc[0] == 2.0


def test_no_lookahead_synthetic(synth):
    inp, T = synth
    full = compute_features(inp, T, MAX_AGE)
    res = leak_tests(inp, full, MAX_AGE, 40, 0)
    assert res["pass_trunc"], res["trunc_mismatch"][:3]
    assert res["pass_adv"], res["adv_mismatch"][:3]
    cal = calendar_test(full, 0)
    assert cal["pass"], cal


def test_us_and_petrol_lag(synth):
    inp, T = synth
    full = compute_features(inp, T, MAX_AGE)
    t = full.index.to_series()
    for g in ("usd", "brent", "spx", "petrol"):
        od = full[f"{g}_obs_date"]
        assert (od.dropna() < t[od.notna()]).all()
    assert (full["m_vni"] == 0).all() and (full["vni_age_days"] == 0).all()
    # petrol_age = age_days khi không mask
    ok = full["m_petrol"] == 0
    assert np.allclose(full.loc[ok, "petrol_age"], full.loc[ok, "petrol_age_days"])


def test_lr_sessions_gap_gives_nan(synth):
    inp, _ = synth
    d = inp["usdvnd_sbv"].reset_index(drop=True)
    r = lr_sessions(d, "value", 5, inp["_vn_calendar"])
    # bản ghi đầu tiên sau lỗ hổng: phiên thứ 5 trước đó nằm trong lỗ hổng -> NaN
    assert np.isnan(r.iloc[100])
    assert np.isfinite(r.iloc[200])
    assert np.isclose(r.iloc[200], np.log(d["value"].iloc[200] / d["value"].iloc[195]))


def test_brent_clean_replaces_only_mismatch():
    d = pd.bdate_range("2020-01-01", periods=30)
    y = pd.DataFrame({"obs_date": d, "value": 50.0 * np.exp(np.r_[0, np.cumsum(np.full(29, 0.001))])})
    f = y.copy()
    y.loc[15:, "value"] *= 1.10  # nhảy giả 10% ở Yahoo
    b, log = clean_brent(y, f, 0.05, rule="v1", replace=True)  # chế độ thay bằng FRED (tắt mặc định)
    assert len(log) == 1 and log["obs_date"].iloc[0] == d[15]
    assert np.allclose(np.log(b["B"] / b["B"].shift(1)).iloc[1:], 0.001)
    # Mặc định (phương án A): không thay, giữ lợi suất Yahoo nhảy 10%, gắn cờ đúng
    b0, log0 = clean_brent(y, f, 0.05, rule="v1")
    assert not b0["roll_replaced"].any() and b0["roll_suspect"].sum() == 1
    assert np.isclose(np.log(b0["B"].iloc[15] / b0["B"].iloc[14]), np.log(1.10) + 0.001)
    # Vòng 2: 22/01/2020 không phải ứng viên đổi hợp đồng → giữ Yahoo, gắn cờ spot_futures_gap
    b2, log2 = clean_brent(y, f, 0.05, replace=True)
    assert not log2["replaced"].any() and b2["spot_futures_gap"].sum() == 1
    assert np.isclose(np.log(b2["B"].iloc[15] / b2["B"].iloc[14]), np.log(1.10) + 0.001)


def test_brent_v2_replaces_at_month_end():
    d = pd.bdate_range("2020-01-02", periods=40)
    y = pd.DataFrame({"obs_date": d, "value": 50.0 * np.exp(np.r_[0, np.cumsum(np.full(39, 0.001))])})
    f = y.copy()
    k = int(np.flatnonzero(d == pd.Timestamp("2020-01-30"))[0])  # ngày làm việc áp chót tháng 1
    y.loc[k:, "value"] *= 1.10
    b, log = clean_brent(y, f, 0.05)
    assert log["replaced"].tolist() == [True] and b["roll_suspect"].sum() == 1


def test_roll_candidate_window():
    from pipeline_macro.clean import roll_candidate
    d = pd.Series(pd.to_datetime(["2020-04-27", "2020-04-28", "2020-04-29", "2020-04-30", "2020-05-01",
                                  "2020-05-04", "2020-05-05", "2020-04-21"]))
    assert roll_candidate(d).tolist() == [False, True, True, True, True, True, False, False]


def test_moit_parser_offline(tmp_path):
    from pipeline_macro.sources.moit_manual import parse_dirs
    (tmp_path / "2025-04-03.html").write_text(
        "<html><body>Thứ 5, 03/04/2025 | 14:39 <p>- Xăng E5RON92: không cao hơn 20.373 đồng/lít (tăng 341 đồng/lít so với giá "
        "cơ sở hiện hành); - Dầu điêzen 0.05S: không cao hơn 18.478 đồng/lít (giảm 1.261 đồng/lít so với giá cơ sở hiện hành)</p>"
        "Áp dụng từ 15 giờ 00’ ngày 03 tháng 4 năm 2025</body></html>", encoding="utf-8")
    df = parse_dirs(tmp_path)
    r = df.iloc[0]
    assert (r["e5ron92"], r["e5ron92_delta"], r["do005s"], r["do005s_delta"]) == (20373, 341, 18478, -1261)
    assert r["published_vn"] == pd.Timestamp("2025-04-03 14:39") and r["error"] == ""


def test_polite_cooldown_blocks(tmp_path):
    import json
    from datetime import datetime, timezone
    from pipeline_macro.fetch import RawCache, SourceBlocked, polite_user_agent
    cfg = {"min_interval_sec": 0, "retries": 0, "backoff_sec": 0, "timeout_sec": 1,
           "polite": {"sbv": {"min_interval_sec": 10, "max_requests_per_run": 200, "cooldown_hours": 6}}}
    c = RawCache(tmp_path, cfg)
    (tmp_path / "sbv").mkdir()
    (tmp_path / "sbv" / "_blocked.json").write_text(json.dumps(
        {"last_block_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}), encoding="utf-8")
    with pytest.raises(SourceBlocked):
        c.get("sbv", "k", "https://example.invalid/")  # bị chặn trước khi gửi yêu cầu
    assert c.n_requests.get("sbv", 0) == 0
    assert "@" not in polite_user_agent() or "contact:" in polite_user_agent()


def test_evaluator_selftest_synthetic():
    from pipeline_macro.evaluate import evaluator_selftest
    rng = np.random.default_rng(0)
    T = pd.bdate_range("2021-01-01", "2022-12-31")
    panel = pd.DataFrame({"date": np.repeat(T, 20), "y": rng.integers(0, 2, len(T) * 20)})
    folds = [{"name": "wf2022", "test_dates": T[T.year == 2022]}]
    r = evaluator_selftest(panel, folds, n_random=20)
    assert r["pass"]


def test_scaler_train_only_and_nan():
    idx = pd.bdate_range("2020-01-01", periods=100)
    X = pd.DataFrame({"a": np.r_[np.arange(50.0), np.full(50, 1e6)]}, index=idx)
    X.iloc[3, 0] = np.nan
    st = fit_scaler(X, idx[:50], ["a"])
    assert st["a"]["p99"] < 100  # dữ liệu sau train không ảnh hưởng
    Z = transform(X, st, ["a"])
    assert np.isnan(Z.iloc[3, 0])


def test_sample_arrays_order():
    idx = pd.DatetimeIndex(pd.bdate_range("2020-01-01", periods=5), name="date")
    raw = pd.DataFrame({f: np.arange(5, dtype="float32") for f in FEATURES}, index=idx)
    for g in GROUPS:
        raw[f"{g}_age_days"] = np.float32(1)
        raw[f"m_{g}"] = np.int8(0)
    raw.loc[idx[2], "m_fx"] = 1
    smp = pd.DataFrame({"sample_id": [0, 1, 2], "date": [idx[4], idx[0], idx[2]]})
    X, age, mask = sample_arrays(smp, raw, raw[FEATURES], FEATURES)
    assert X.shape == (3, 16) and list(X[:, 0]) == [4, 0, 2]
    assert mask[2, FEATURES.index("fx_ret5")] == 1 and mask[2, FEATURES.index("usd_ret5")] == 0


@pytest.mark.skipif(not (OUT / "macro_features_raw.parquet").exists(), reason="chưa chạy pipeline")
def test_real_outputs():
    raw = pd.read_parquet(OUT / "macro_features_raw.parquet").set_index("date")
    n_sessions = pd.read_parquet(OHLCV_OUT / "ohlcv_clean.parquet", columns=["date"])["date"].nunique()
    assert len(raw) == n_sessions  # một dòng macro cho mỗi phiên OHLCV (số phiên tăng theo dữ liệu mới)
    assert all(raw[f].dtype == np.float32 for f in FEATURES)
    for g in GROUPS:
        m = raw[f"m_{g}"] == 1
        assert raw.loc[m, [c for c in FEATURES if c.startswith(g) or (g == "petrol" and c.startswith("petrol"))]].isna().all().all()
        assert (raw[f"{g}_age_days"].dropna() >= 0).all()
    for g in ("usd", "brent", "spx"):
        assert (raw[f"{g}_age_days"].dropna() >= 1).all()
    tok = pd.read_parquet(OUT / "macro_tokens.parquet")
    assert len(tok) == len(raw) * 16


# ------------------------------------------------------------------------------------------- mô-đun phản ứng ngành
def test_forward_sum_closed_window():
    from pipeline_macro.sector.shocks import forward_sum
    y = np.arange(10.0)[:, None]
    f = forward_sum(y)
    assert f[0, 0] == 1 + 2 + 3 + 4 + 5 and np.isnan(f[5:]).all()  # cửa sổ chưa khép lại → NaN


def test_big_events_use_only_past_threshold():
    from pipeline_macro.sector.events import big_events
    idx = pd.bdate_range("2019-01-01", periods=400)
    x = pd.Series(np.random.default_rng(0).normal(0, 0.01, 400), index=idx)
    e1 = big_events(x)
    x2 = x.copy()
    x2.iloc[300:] *= 100  # tương lai thay đổi
    e2 = big_events(x2)
    assert e1[e1.index < idx[300]].equals(e2[e2.index < idx[300]])
    assert (e1.index >= idx[250]).all()  # cần ≥ 250 quan sát trước


def test_episodes_merge_within_5_sessions():
    from pipeline_macro.sector.events import episodes
    cal = pd.bdate_range("2020-01-01", periods=40)
    ev = pd.DataFrame({"date": cal[[1, 4, 9, 20, 22]], "x5": [0.1, 0.1, 0.1, -0.1, 0.1], "thr": 0.05,
                       "direction": ["up", "up", "up", "down", "up"]})
    E = episodes(ev, cal)
    up = E[E["direction"] == "up"]
    assert list(up["anchor"]) == [cal[1], cal[22]] and list(up["n_events"]) == [3, 1]


def test_ols_nw_matches_statsmodels():
    import statsmodels.api as sm
    from pipeline_macro.sector.sensitivity import ols_nw
    rng = np.random.default_rng(1)
    x = rng.normal(size=200)
    y = 0.4 * x + rng.normal(size=200)
    r = ols_nw(x, y, 5)
    f = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    assert abs(r["beta"] - f.params[1]) < 1e-10 and abs(r["se"] - f.bse[1]) < 1e-10


def test_regime_state_no_lookahead():
    from pipeline_macro.sector.regimes import regime_state
    d = pd.bdate_range("2018-01-01", periods=700)
    v = pd.DataFrame({"obs_date": d, "value": 1000 * np.exp(np.cumsum(np.random.default_rng(2).normal(0, 0.01, 700)))})
    T = d[400:]
    a = regime_state(v, T)
    v2 = v.copy()
    v2.loc[600:, "value"] *= 3
    b = regime_state(v2, T)
    assert a.loc[:d[599]].equals(b.loc[:d[599]])


def test_cards_causal_regex():
    from pipeline_macro.sector.cards import CAUSAL, _text
    t = _text("brent", "up", 0.05, "Ngân hàng", -0.01, 10, 0.7, "xu hướng tăng", "2020-02-01", "2026-09-30")
    assert not CAUSAL.search(t.replace("Đây là liên hệ lịch sử, không phải quan hệ nhân quả.", ""))
    assert CAUSAL.search("giảm do giá dầu") and not CAUSAL.search("dầu thô")


# ---------------------------------------------------------------------------------------------------------- vòng 3
def test_vcb_pit_rule_and_wrong_date():
    import json
    from pipeline_macro.clean import with_avail
    from pipeline_macro.sources.vcb import parse_day, to_series
    body = lambda d: json.dumps({"Count": 1, "Date": f"{d}T00:00:00", "UpdatedDate": f"{d}T23:00:00+07:00",
                                 "Data": [{"currencyCode": "USD", "cash": "25000", "transfer": "25030", "sell": "25300"}]}).encode()
    good = parse_day(body("2025-03-04"), pd.Timestamp("2025-03-04"))
    wrong = parse_day(body("2025-03-03"), pd.Timestamp("2025-03-04"))  # API trả ngày khác ngày đã hỏi
    empty = parse_day(json.dumps({"Count": 0, "Date": None, "UpdatedDate": None, "Data": []}).encode(), pd.Timestamp("2025-03-05"))
    assert good["ok"] and not wrong["ok"] and not empty["ok"]
    s = with_avail(to_series(pd.DataFrame([good, wrong, empty])), "usdvnd_vcb_sell", 1)
    assert len(s) == 1
    T = pd.DatetimeIndex(["2025-03-04", "2025-03-05"])
    j = asof_join(T, s, ["value"], 10)
    assert np.isnan(j.loc["2025-03-04", "value"]) and j.loc["2025-03-05", "value"] == 25300  # bản 23:00 ngày d chỉ dùng từ d+1
    # Phản hồi có byte thừa sau đối tượng JSON hoàn chỉnh (thấy ở 12/01 và 13/08/2026): đọc đối tượng đầu, ghi số byte thừa
    tail = parse_day(body("2025-03-04") + b'F55E48"}]}', pd.Timestamp("2025-03-04"))
    assert tail["ok"] and tail["trailing_bytes"] == 10 and tail["usd_sell"] == 25300
    assert good["trailing_bytes"] == 0 and not parse_day(b"<html>", pd.Timestamp("2025-03-04"))["ok"]


def test_no_cards_from_degraded_driver():
    from pipeline_macro.sector.cards import build_cards, check_cards
    T = pd.bdate_range("2024-01-01", periods=80)
    reg = pd.DataFrame({"trend": "up", "vol": "lo", "dd": "normal"}, index=T)
    eps = {d: pd.DataFrame({"anchor": [T[60]], "direction": ["up"], "n_events": [1], "x5_anchor": [0.05], "thr_anchor": [0.03]})
           for d in ("fx", "usd")}
    sh = {"usd": pd.DataFrame({"level": 100.0, "obs_date": T, "age": 1.0}, index=T)}
    rows = []
    for d in ("fx", "usd"):
        rows.append({"as_of_date": T[40], "entity": "Ngân hàng", "driver": d, "direction": "up", "basis": "excess", "regime": "all",
                     "window": "F5", "n_episodes": 20, "mean": 0.01, "median": 0.01, "share_pos": 0.7, "baseline": 0.0, "lift": 0.01,
                     "ci_lo": 0.002, "ci_hi": 0.02, "p": 0.01, "q_fdr": 0.05, "suppressed": 0, "strength": "strong",
                     "data_from": T[5]})
    tab = pd.DataFrame(rows)
    cards, st = build_cards(T, eps, {}, sh, reg, tab, None, allowed_drivers={"usd"}, placebo_ok=set(), placebo_as_of=T[79])
    facts = [f for c in cards for f in c["sector_facts"]]
    assert facts and all(f["driver"] == "usd" for f in facts)
    assert all(f["label"] == "weak" and not f["use_in_explanation"] for f in facts)  # strong chưa qua placebo → weak
    assert all(f["text_vi"].startswith("Dấu hiệu yếu, chưa vượt kiểm soát nhiễu:") for f in facts)
    assert check_cards(cards, tab, {"usd"})["pass"]


def test_policy_rate_effective_date_conflict(tmp_path):
    import json
    from pipeline_macro.sources.sbv_policy import read_policy
    item = {"id": 1, "title": "19-06-2023", "datePublished": "2025-10-26T18:37:00Z", "contentFields": [
        {"name": "ngayApDung", "contentFieldValue": {"data": "2023-03-18T17:00:00Z"}},
        {"name": "banglaiSuats", "nestedContentFields": [
            {"name": "loaiLaiSuat", "contentFieldValue": {"data": "Lãi suất tái cấp vốn"}},
            {"name": "giaTri", "contentFieldValue": {"data": "4,500%"}},
            {"name": "vanBanQuyetDinh", "contentFieldValue": {"data": "1123/QĐ-NHNN ngày 16/06/2023"}}]}]}
    (tmp_path / "policyrate_cs3450482_p1.json").write_text(json.dumps({"items": [item]}), encoding="utf-8")
    (tmp_path / "policyrate_cs3450482_p1.meta.json").write_text(json.dumps({"fetched_at": "x"}), encoding="utf-8")
    r = read_policy(tmp_path).iloc[0]
    assert r["value_pct"] == 4.5 and r["effective_date"] == pd.Timestamp("2023-06-19") and r["flag"] == "ngayApDung_truoc_ngay_ky"


# ------------------------------------------------------------------------------------------- ghép OHLCV (vòng 3 mục 5)


def test_load_splits_reads_ohlcv_nested_cfg(tmp_path):
    from pipeline_macro.splits import diff_vs_default, load_splits
    cfg = {"splits": {"train_end": "2024-12-31", "val_start": "2025-01-01", "val_end": "2025-06-30", "test_start": "2025-07-01",
                      "embargo_sessions": 5, "walk_forward_test_years": [2023, 2024, 2025, 2026]}}
    p = tmp_path / "splits.json"
    p.write_text('{"cfg": {"train_end": "2024-06-30", "val_start": "2025-01-01", "val_end": "2025-06-30", "test_start": "2025-07-01",'
                 ' "embargo_sessions": 7, "walk_forward": {"test_years": [2024, 2025], "train_label_end_before": "12-20"}}}', encoding="utf-8")
    s, origin = load_splits(p, cfg)
    assert s["train_end"] == "2024-06-30" and s["embargo_sessions"] == 7 and s["walk_forward_test_years"] == [2024, 2025]
    assert s["train_label_end_before"] == "12-20" and s["rule"] == "ohlcv" and origin == str(p)
    d = diff_vs_default(s, cfg)
    assert any("train_end" in x for x in d) and any("OHLCV" in x for x in d)


@pytest.mark.skipif(not (OHLCV_OUT / "samples_index.parquet").exists(), reason="chưa có ohlcv/out")
def test_splits_match_ohlcv_samples():
    """Nhãn split theo ngày và fold walk-forward của macro phải trùng đúng gán của pipeline OHLCV."""
    import json
    from pipeline_macro.splits import load_splits, main_split_labels, walk_forward_folds
    import yaml
    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "config.yaml").read_text(encoding="utf-8"))
    smp = pd.read_parquet(OHLCV_OUT / "samples_index.parquet")
    csv_dates = pd.read_parquet(OUT / "macro_features_raw.parquet", columns=["date"])["date"]
    T = pd.DatetimeIndex(csv_dates)
    s, _ = load_splits(OHLCV_OUT / "splits.json", cfg)
    lab = main_split_labels(T, s, 5).replace("embargo", "none")
    assert (lab.reindex(smp["date"]).to_numpy() == smp["split"].to_numpy()).all()
    wf = {w["test_year"]: w for w in json.loads((OHLCV_OUT / "splits.json").read_text(encoding="utf-8"))["walk_forward"]}
    for f in walk_forward_folds(T, s, 5):
        assert smp["date"].isin(f["test_dates"]).sum() == wf[f["test_year"]]["n_test"]
        assert smp["date"].isin(f["train_dates"]).sum() == wf[f["test_year"]]["n_train"]


def test_paired_delta_ci_zero_when_identical():
    from pipeline_macro.evaluate import _paired_delta_ci
    rng = np.random.default_rng(0)
    n = 2000
    y = rng.integers(0, 2, n)
    p = rng.random(n)
    months = np.repeat(np.arange(20).astype(str), n // 20)
    d = _paired_delta_ci(months, y, p, p, 0.5, 50, 0)
    assert d["d_auc"] == 0 and d["d_auc_ci"] == (0.0, 0.0) and not d["d_auc_ci_excludes_0"]
    d2 = _paired_delta_ci(months, y, y + 0.1 * p, p, 0.5, 50, 0)  # (c) hoàn hảo → Δ > 0 rõ ràng
    assert d2["d_auc"] > 0.4 and d2["d_auc_ci_excludes_0"]


def test_ohlcv_fold_z_matches_ohlcv_formula():
    from pipeline_macro.evaluate import ohlcv_fold_z
    raw = pd.DataFrame({"stock_id": ["A", "B", "C"], "date": pd.to_datetime(["2024-01-02"] * 3), "x": [-10.0, 1.0, np.nan]})
    z = ohlcv_fold_z(raw, {"x": {"clip_low": -1.0, "clip_high": 5.0, "median": 1.0, "scale": 2.0}})
    assert z["x"].iloc[0] == np.float32(-1.0) and z["x"].iloc[1] == 0 and np.isnan(z["x"].iloc[2])


@pytest.mark.skipif(not (OUT / "macro_X.npy").exists() or not (OHLCV_OUT / "samples_index.parquet").exists(),
                    reason="chưa ghép mẫu")
def test_real_join_outputs():
    smp = pd.read_parquet(OHLCV_OUT / "samples_index.parquet")
    X, mask = np.load(OUT / "macro_X.npy"), np.load(OUT / "macro_mask.npy")
    assert X.shape == (len(smp), 16) and X.dtype == np.float32 and mask.shape == X.shape
    assert not (np.isnan(X) & (mask == 0)).any()
    if (OUT / "macro_impact_X.npy").exists():
        assert np.load(OUT / "macro_impact_X.npy").shape == (len(smp), 12)


# ------------------------------------------------------------------------------------------- vòng 4: ngữ cảnh mô tả
@pytest.mark.skipif(not (OUT / "macro_context_text.parquet").exists() or not (OHLCV_OUT / "samples_index.parquet").exists(),
                    reason="chưa chạy round4")
def test_context_text_pit_and_numbers_match_macro_X():
    import json
    from pipeline_macro.round4 import CAUSAL, READY, context_text, parse_numbers, to_display
    raw = pd.read_parquet(OUT / "macro_features_raw.parquet").set_index("date")
    ctx = pd.read_parquet(OUT / "macro_context_text.parquet").set_index("date")
    assert len(ctx) == len(raw) and not ctx["text_vi"].str.contains(CAUSAL).any()
    assert not ctx["text_vi"].str.contains("fx|tỷ giá|xăng", case=False).any()
    rng = np.random.default_rng(4)
    for t in rng.choice(raw.index, 30, replace=False):  # cắt cụt: chỉ dữ liệu ≤ t cho cùng câu
        assert context_text(raw.loc[:t]).iloc[-1]["text_vi"] == ctx.loc[t, "text_vi"]
    # Số trong câu khớp macro_X sau khi đảo chuẩn hóa (bỏ ô bị winsorize)
    smp = pd.read_parquet(OHLCV_OUT / "samples_index.parquet")
    X = np.load(OUT / "macro_X.npy")
    st = json.loads((OUT / "macro_scaler.json").read_text(encoding="utf-8"))["main"]["stats"]
    names = json.loads((OUT / "macro_names.json").read_text(encoding="utf-8"))
    n_checked = 0
    for i in rng.choice(len(smp), 300, replace=False):
        nums = parse_numbers(ctx.loc[pd.Timestamp(smp["date"].iloc[i]), "text_vi"])
        for c, v in nums.items():
            k = names.index(c)
            x = float(X[i, k]) * st[c]["scale"] + st[c]["median"]
            eps = 1e-6 * max(1.0, abs(st[c]["scale"]))  # ô bị winsorize nằm đúng tại p01/p99 (sai số float32)
            if not (st[c]["p01"] + eps < x < st[c]["p99"] - eps):
                continue
            tol = 0.0005 if "vol" not in c else 0.00005
            assert abs(to_display(c, x) - v) <= tol + 1e-6, (i, c, v, x)
            n_checked += 1
    assert n_checked > 1000
