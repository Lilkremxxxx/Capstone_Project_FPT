"""Điểm vào: python -m pipeline_macro.run --ohlcv <csv> --samples out/samples_index.parquet --out out_macro/"""
from __future__ import annotations

import argparse
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import checks, evaluate, report
from .asof import asof_join
from .data import clean_table, collect, load_ohlcv
from .features import FEATURE_GROUP, FEATURES, GROUPS, compute_features, feature_columns
from .fetch import RawCache, sha256_file
from .join import sample_arrays, tokens_long
from .scale import fit_scaler, transform
from .splits import diff_vs_default, load_splits, main_split_labels, walk_forward_folds


def _replace_atomic(path: Path, write):
    """Ghi file qua <tên>.tmp rồi os.replace: file luôn hoặc là bản cũ hoặc là bản mới, không nửa vời."""
    tmp = path.with_name(path.name + ".tmp")
    write(tmp)
    os.replace(tmp, path)


def _write_parquet(df: pd.DataFrame, path: Path):
    _replace_atomic(path, lambda t: df.to_parquet(t, index=False, engine="pyarrow", compression="zstd"))


def _write_text(path: Path, s: str):
    _replace_atomic(path, lambda t: t.write_text(s.rstrip() + "\n", encoding="utf-8", newline="\n"))


def _save_npy(path: Path, arr):
    # ghi qua file object: np.save tự thêm đuôi .npy nếu tên không có, làm hỏng tên <tên>.npy.tmp
    def write(t):
        with open(t, "wb") as fh:
            np.save(fh, arr)
    _replace_atomic(path, write)


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if np.isnan(o) else float(o)
    if isinstance(o, (pd.Timestamp,)):
        return str(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def build_explain(series: dict, T: pd.DatetimeIndex, cfg: dict) -> pd.DataFrame:
    ma = cfg["mask_max_age_days"]
    spec = [("fx_level", "usdvnd_sbv", ma["fx"]), ("usd_level", "dxy", ma["usd"]), ("brent_level", "brent_yahoo", ma["brent"]),
            ("spx_level", "spx", ma["spx"]), ("vni_level", "vnindex", ma["vni"]),
            ("e5ron92_price", "e5ron92_retail", ma["petrol"]), ("do005s_price", "do005s_retail", ma["petrol"])]
    out = pd.DataFrame(index=T)
    for name, key, age in spec:
        d = series.get(key)
        j = asof_join(T, None if d is None else d.rename(columns={"value": name}), [name], age)
        out[name] = j[name].astype("float64")
        out[f"{name}_age_days"] = j["age_days"].astype("float32")
    # Lãi suất tái cấp vốn từ API cổng SBV (content-structure 3450482). Cổng chỉ lưu quyết định hiện hành: giá trị có từ ngày
    # áp dụng của quyết định đó; các phiên trước để NaN (không điền từ trí nhớ). Mức lãi suất giữ tới khi có quyết định mới
    # nên không áp ngưỡng tuổi.
    from .sources.sbv_policy import read_policy
    pol = series.get("_policy")
    if pol is None:
        pol = read_policy(Path(cfg.get("_raw_dir", "out_macro/raw")) / "sbv")
    refi = pol[pol["name"] == "Lãi suất tái cấp vốn"].sort_values("effective_date") if len(pol) else pol
    out["policy_rate_refi"] = np.nan
    out["policy_rate_refi_age_days"] = np.float32(np.nan)
    out["policy_last_change_date"] = pd.NaT
    for r in refi.itertuples() if len(refi) else []:
        m = T >= r.effective_date
        out.loc[m, "policy_rate_refi"] = r.value_pct
        out.loc[m, "policy_rate_refi_age_days"] = (T[m] - r.effective_date).days.astype("float32")
        out.loc[m, "policy_last_change_date"] = r.effective_date
    out.index.name = "date"
    return out.reset_index()


def build_events(series: dict, T: pd.DatetimeIndex) -> pd.DataFrame:
    rows = []
    for key, name in (("e5ron92_retail", "Giá bán lẻ xăng E5RON92"), ("do005s_retail", "Giá bán lẻ dầu DO 0,05S")):
        d = series.get(key)
        if d is None or len(d) == 0:
            continue
        d = d.sort_values("obs_date").reset_index(drop=True)
        prev = d["value"].shift(1)
        if "delta_stated" in d:  # giá kỳ trước theo chính thông báo gốc (đúng kể cả khi chuỗi thiếu kỳ)
            prev = (d["value"] - d["delta_stated"]).where(d["delta_stated"].notna(), prev)
        for i, r in d.iterrows():
            pos = T.searchsorted(r["avail_date"], side="left")
            rows.append({"event_date": r["obs_date"], "type": "fuel_price", "name": name, "value": float(r["value"]),
                         "prev_value": float(prev[i]) if pd.notna(prev[i]) else np.nan,
                         "change_pct": float(r["value"] / prev[i] - 1) if pd.notna(prev[i]) else np.nan,
                         "source": r["source"], "source_url": r["source_url"],
                         "effective_session": T[pos] if pos < len(T) else pd.NaT})
    pol = series.get("_policy")
    if pol is not None and len(pol):
        for r in pol.itertuples():  # cổng chỉ lưu quyết định hiện hành nên không có giá trị trước đó (prev_value NaN)
            pos = T.searchsorted(r.effective_date, side="left")
            rows.append({"event_date": r.effective_date, "type": "policy_rate", "name": r.name, "value": r.value_pct,
                         "prev_value": np.nan, "change_pct": np.nan, "source": f"SBV:{r.decision}" + (f" ({r.flag})" if r.flag else ""),
                         "source_url": r.source_url, "effective_session": T[pos] if pos < len(T) else pd.NaT})
    cols = ["event_date", "type", "name", "value", "prev_value", "change_pct", "source", "source_url", "effective_session"]
    ev = pd.DataFrame(rows, columns=cols)
    ev["event_date"] = pd.to_datetime(ev["event_date"])
    ev["effective_session"] = pd.to_datetime(ev["effective_session"])
    return ev.sort_values(["event_date", "type", "name"]).reset_index(drop=True)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--ohlcv", required=True)
    ap.add_argument("--samples", default="out/samples_index.parquet")
    ap.add_argument("--splits", default=None, help="mặc định: cùng thư mục với --samples / splits.json")
    ap.add_argument("--out", default="out_macro/")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--refresh", action="store_true", help="kéo lại dữ liệu dù đã có cache")
    ap.add_argument("--skip-eval", action="store_true")
    ap.add_argument("--skip-sector", action="store_true", help="bỏ qua mô-đun phản ứng ngành (mục 7)")
    ap.add_argument("--round1-dir", default="out_macro_round1_snapshot", help="bản lưu kết quả vòng 1 để so trước/sau")
    args = ap.parse_args(argv)

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seed = int(cfg["seed"])
    ev_cfg = cfg["evaluation"]
    H = int(ev_cfg["horizon"])
    ext = bool(cfg["extended"]["enabled"])

    print("[1] Lịch phiên OHLCV")
    ohlcv = load_ohlcv(args.ohlcv)
    T = pd.DatetimeIndex(sorted(ohlcv["date"].unique()))
    end = cfg["end_date"] or str(T[-1].date())
    print(f"    {len(T)} phiên {T[0].date()} → {T[-1].date()}; dữ liệu vĩ mô {cfg['start_date']} → {end}")

    print("[2] Thu thập nguồn (cache: raw/)")
    cache = RawCache(out / "raw", cfg["http"], refresh=args.refresh)
    col = collect(cfg, cache, cfg["start_date"], end)
    series, audit = col["series"], col["audit"]
    # Trạng thái nguồn: nguồn nào dùng bản cache cũ (stale) hoặc lỗi thì ghi ra để daily/người xem thấy, không im lặng
    _write_text(out / "source_status.json", json.dumps({
        "run_end": end, "stale": cache.status_report(), "series_errors": audit.get("source_errors", []),
        "ok": not cache.status_report() and not audit.get("source_errors")},
        ensure_ascii=False, indent=1, default=_json_default))
    if cache.status_report() or audit.get("source_errors"):
        print(f"    CẢNH BÁO nguồn: {len(cache.status_report())} nguồn dùng cache cũ, {len(audit.get('source_errors', []))} chuỗi lỗi (xem source_status.json)")
    # Lịch phiên VN (biết trước): phiên OHLCV + phiên VN-Index trước 2020 (đệm khởi động)
    series["_vn_calendar"] = pd.DatetimeIndex(sorted(set(T) | set(series["vnindex"]["obs_date"])))
    if cfg.get("petrol_require_verified") and series.get("e5ron92_retail") is not None \
            and series["e5ron92_retail"]["verified"].sum() == 0:
        series["e5ron92_retail"] = None
        audit["petrol_dropped_unverified"] = True

    # Vòng 3: chọn nguồn fx (VCB chỉ khi đạt lịch sử ≥ 2 năm, tương quan return ≥ 0,8, không đứng yên kéo dài, phủ ≥ 98%)
    vcb_chk = checks.vcb_consistency(series, T, audit)
    audit["vcb_check"] = vcb_chk
    fx_src = "vcb" if cfg.get("fx_source", "auto") == "auto" and vcb_chk.get("use_vcb_primary") else "sbv"
    series["_fx_key"] = "usdvnd_vcb_sell" if fx_src == "vcb" else "usdvnd_sbv"
    audit["fx_src"] = fx_src
    print(f"    nguồn fx: {fx_src} (VCB: {vcb_chk.get('n_ok')} ngày, phủ {vcb_chk.get('by_col', {}).get('sell', {}).get('coverage_exact_day_pct')}%, "
          f"tương quan return {vcb_chk.get('by_col', {}).get('sell', {}).get('corr_daily_logret')})")

    print("[3] Bảng chuỗi sạch")
    clean = clean_table(series)
    _write_parquet(clean, out / "macro_series_clean.parquet")

    print("[4] Feature (tính trên lịch chuỗi, as-of join vào lịch VN)")
    ma = cfg["mask_max_age_days"]
    full = compute_features(series, T, ma, ext)
    fcols = feature_columns(ext)
    raw_cols = fcols + [f"{g}_age_days" for g in GROUPS] + [f"m_{g}" for g in GROUPS]
    if ext:
        raw_cols += [f"{g}_age_days" for g in ("vix", "us10y")] + [f"m_{g}" for g in ("vix", "us10y")]
    raw = full[raw_cols]
    if fx_src == "vcb":  # biến mở rộng fx_sbv_* (SBV), không thuộc 16 feature lõi
        from .features import lr_sessions as _lrs
        sb = series["usdvnd_sbv"].sort_values("obs_date").reset_index(drop=True)
        sb = sb.assign(fx_sbv_ret5=_lrs(sb, "value", 5, series["_vn_calendar"]), fx_sbv_ret20=_lrs(sb, "value", 20, series["_vn_calendar"]))
        j = asof_join(T, sb, ["fx_sbv_ret5", "fx_sbv_ret20"], ma["fx"])
        raw = raw.assign(fx_sbv_ret5=j["fx_sbv_ret5"].astype("float32").values, fx_sbv_ret20=j["fx_sbv_ret20"].astype("float32").values)
    _write_parquet(raw.reset_index(), out / "macro_features_raw.parquet")
    # Văn bản ngữ cảnh luôn sinh cùng lần chạy (trước đây tách ở round4 nên file lệch dữ liệu mới)
    from .round4 import CAUSAL, context_text
    ctx_txt = context_text(raw)
    if int(ctx_txt["text_vi"].str.contains(CAUSAL).sum()):
        raise RuntimeError("macro_context_text chứa câu nhân quả: không ghi file")
    _write_parquet(ctx_txt, out / "macro_context_text.parquet")

    print("[5] Chia tập + chuẩn hóa (chỉ fit trên train)")
    samples_path = Path(args.samples)
    splits_path = Path(args.splits) if args.splits else samples_path.parent / "splits.json"
    splits, split_origin = load_splits(splits_path, cfg)
    split_diff = diff_vs_default(splits, cfg)
    lab = main_split_labels(T, splits, H)
    scaler = {"method": "winsorize p1/p99 → (x − median) / (1.4826·MAD), fit trên ngày duy nhất của train",
              "split_origin": split_origin, "main": {"train_dates": [str(T[lab == "train"][0].date()), str(T[lab == "train"][-1].date())],
                                                       "n_train_dates": int((lab == "train").sum()),
                                                       "stats": fit_scaler(raw, T[lab == "train"], fcols)}, "folds": {}}
    for f in walk_forward_folds(T, splits, H):
        scaler["folds"][f["name"]] = {"train_dates": [str(f["train_dates"][0].date()), str(f["train_dates"][-1].date())],
                                      "test_year": f["test_year"], "stats": fit_scaler(raw, f["train_dates"], fcols)}
    _write_text(out / "macro_scaler.json", json.dumps(scaler, ensure_ascii=False, indent=1, default=_json_default))
    Z = transform(raw, scaler["main"]["stats"], fcols)
    zdf = Z.copy()
    for g in GROUPS:
        zdf[f"{g}_age_log"] = np.log1p(raw[f"{g}_age_days"].astype("float64")).astype("float32")
        zdf[f"m_{g}"] = raw[f"m_{g}"]
    zdf["split"] = lab.values
    _write_parquet(zdf.reset_index(), out / "macro_features_z.parquet")
    _write_parquet(tokens_long(raw, Z, fcols), out / "macro_tokens.parquet")
    _write_text(out / "macro_names.json", json.dumps(fcols, ensure_ascii=False, indent=1))

    samples_note = ""
    smp = None
    if samples_path.exists():
        smp = pd.read_parquet(samples_path)
        X, age, mask = sample_arrays(smp, raw, Z, fcols)
        _save_npy(out / "macro_X.npy", X)
        _save_npy(out / "macro_age.npy", age)
        _save_npy(out / "macro_mask.npy", mask)
        samples_note = f"Đã ghép {len(smp)} mẫu từ `{samples_path.parent.parent.name}/{samples_path.parent.name}/{samples_path.name}`."
    else:
        samples_note = (f"HOÃN: chưa có {samples_path} nên chưa tạo macro_X.npy / macro_age.npy / macro_mask.npy. "
                        "Chạy lại với --samples khi pipeline OHLCV đã sinh file.")
    print("    " + samples_note)

    print("[6] Lớp giải thích, lịch sự kiện, VN-Index")
    from .sources.sbv_policy import read_policy
    series["_policy"] = read_policy(out / "raw" / "sbv")
    audit["policy"] = series["_policy"]
    _write_parquet(build_explain(series, T, cfg), out / "macro_explain.parquet")
    _write_parquet(build_events(series, T), out / "macro_events.parquet")
    v = series["vnindex"].sort_values("obs_date")
    vr = pd.DataFrame({"date": v["obs_date"].values, "close": v["value"].values})
    vr["ret"] = vr["close"].pct_change()
    vr = vr[(vr["date"] >= T[0]) & (vr["date"] <= T[-1])].reset_index(drop=True)
    _write_parquet(vr, out / "vni_returns.parquet")

    print("[7] Kiểm thử nghiệm thu")
    r_ew = evaluate.market_returns(ohlcv)
    s_sbv = series["usdvnd_sbv"].sort_values("obs_date")
    gaps = s_sbv["obs_date"].diff().dt.days.dropna().astype(int)
    gap_tbl = gaps.pipe(lambda g: pd.cut(g, [0, 1, 3, 4, 6, 9, 14, 30, 10000],
                                         labels=["1", "2-3", "4", "5-6", "7-9", "10-14", "15-30", ">30"])).value_counts().sort_index()
    ctx = {
        "audit": audit, "series": series, "seed": seed,
        "leak": checks.leak_tests(series, full, ma, int(ev_cfg["leak_test_sessions"]), seed),
        "calendar": checks.calendar_test(full, cfg["fx_lag_sessions"]),
        "coverage": checks.coverage(series, full, T),
        "cross": checks.crosscheck(series, audit, r_ew, T),
        "refs": checks.reference_values(series, T),
        "lagdiag": checks.lag_diagnostic(full, series, r_ew),
        "sbv_gaps": pd.DataFrame({"khoảng (ngày)": gap_tbl.index.astype(str), "số lần": gap_tbl.values}),
        "brent_0421": float(series["brent_yahoo"].set_index("obs_date")["value"].get(pd.Timestamp("2020-04-21"), np.nan)),
    }
    print(f"    rò rỉ cắt cụt: {ok(ctx['leak']['pass_trunc'])}; đối kháng: {ok(ctx['leak']['pass_adv'])}; "
          f"căn lịch: {ok(ctx['calendar']['pass'])}")

    # Vòng 2: độ phủ fx theo năm, so quy tắc Brent, chẩn đoán qua đêm (chỉ báo cáo), trạng thái feature
    ctx["fx_cov"] = checks.fx_coverage(series, full, series["_vn_calendar"])
    # Vòng 3 mục 2: chẩn đoán xăng
    from .sources.moit_manual import _text as _moit_text, classify_mismatches, coverage_by_year, missing_periods
    ps = audit.get("moit_table_e5ron92_retail")
    if ps is not None and len(ps):
        fl = out / "raw" / "moit" / "_fill_log.jsonl"
        fill_log = {}
        if fl.exists():
            for line in fl.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                fill_log[r["period"]] = r  # bản ghi sau cùng cho mỗi kỳ
        mp = missing_periods(ps, list(fill_log.values()), T[-1])
        mp.to_csv(out / "petrol_missing_periods.csv", index=False, lineterminator="\n")
        ctx["petrol_missing"] = mp
        ctx["petrol_cov_year"] = coverage_by_year(ps, full["petrol_chg_last"])
        ctx["petrol_mismatch"] = classify_mismatches(ps)
        w = ps[(ps["obs_date"] >= "2022-01-21") & (ps["obs_date"] <= "2026-09-17")]
        lo = w.loc[w["value"].idxmin()] if len(w) else None
        snippet = None
        if lo is not None:
            import hashlib
            url = str(lo["source_url"])
            f = out / "raw" / "moit" / f"art_{hashlib.sha1(url.encode('utf-8')).hexdigest()[:12]}.html"
            if f.exists():
                t = _moit_text(f)
                i = t.find(f"{int(lo['value']):,}".replace(",", "."))
                snippet = t[max(0, i - 120): i + 60] if i >= 0 else None
        ctx["petrol_range"] = {"n_window": int(len(w)), "min": float(w["value"].min()) if len(w) else None,
                               "max": float(w["value"].max()) if len(w) else None,
                               "min_period": str(lo["obs_date"].date()) if lo is not None else None,
                               "min_url": str(lo["source_url"]) if lo is not None else None, "min_snippet": snippet}
    ctx["brent_cmp"] = checks.brent_rule_compare(series, cfg["brent_roll_threshold"], T, ma["brent"])
    ctx["overnight"] = checks.overnight_diagnostic(series, int(ev_cfg["bootstrap_reps"]), seed)
    status = checks.feature_status(full, ctx)
    ctx["feature_status"] = status
    uim = checks.use_in_model(status, cfg)
    for f, v in status["features"].items():
        v["use_in_model"] = uim["features"][f]
    _write_text(out / "feature_status.json", json.dumps(status, ensure_ascii=False, indent=1, default=_json_default))
    _write_text(out / "macro_use_in_model.json", json.dumps(uim, ensure_ascii=False, indent=1))
    ctx["use_in_model"] = uim
    ohlcv_dir = samples_path.parent
    ctx["ohlcv_contract"] = {n: (ohlcv_dir / n).exists() for n in ("samples_index.parquet", "splits.json", "features_z.parquet")}
    print(f"    fx: phủ đúng ngày {ctx['fx_cov']['total']['exact_day']}%; fx_ret20 {ctx['fx_cov']['total']['fx_ret20']}%; "
          f"Brent thay: v1 {ctx['brent_cmp']['n_replaced_v1']} → v2 {ctx['brent_cmp']['n_replaced_v2']}; "
          f"OHLCV contract: {ctx['ohlcv_contract']}")

    if ev_cfg["enabled"] and not args.skip_eval:
        print("[8] Đo giá trị thực (kiểm thử bộ đánh giá → walk-forward theo fold, placebo, mặt nạ)")
        reps = int(ev_cfg["bootstrap_reps"])
        panel = evaluate.label_panel(ohlcv, T, H)
        if smp is not None:
            # Có samples_index: dùng đúng tập mẫu và nhãn của pipeline OHLCV (y_5d, fwd_ret_5d); đối chiếu với nhãn tự tính
            sp_ = smp.rename(columns={"y_5d": "y", "fwd_ret_5d": "fwd"})[["date", "stock_id", "fwd", "y", "label_end_date"]].copy()
            sp_["date"] = pd.to_datetime(sp_["date"]).dt.normalize()
            chk = sp_.merge(panel[["date", "stock_id", "y"]], on=["date", "stock_id"], how="left", suffixes=("", "_csv"))
            chk["is_flat"] = smp["is_flat"].values if "is_flat" in smp else 0
            ctx["panel_cmp"] = {"n_samples": int(len(sp_)), "n_panel_csv": int(len(panel)),
                                "n_samples_without_csv_label": int(chk["y_csv"].isna().sum()),
                                "n_label_mismatch": int((chk["y_csv"].notna() & (chk["y_csv"] != chk["y"])).sum()),
                                "n_label_mismatch_flat": int((chk["y_csv"].notna() & (chk["y_csv"] != chk["y"]) & (chk["is_flat"] == 1)).sum())}
            panel = sp_.sort_values(["date", "stock_id"]).reset_index(drop=True)
        folds = walk_forward_folds(T, splits, H)
        st = evaluate.evaluator_selftest(panel, folds, int(ev_cfg.get("selftest_random_runs", 100)))
        print(f"    kiểm thử bộ đánh giá: {ok(st['pass'])} (ngẫu nhiên {st['random_auc_mean_by_fold']}, gộp {st['random_auc_pooled_mean']:.4f})")
        ev = {"selftest": st}
        if st["pass"]:
            sp = evaluate.ts_spearman(raw, FEATURES, r_ew, H, reps, seed)
            ohlcv_feats, ohlcv_sc = None, None
            if all(ctx["ohlcv_contract"].values()) and (ohlcv_dir / "features_raw.parquet").exists()                     and (ohlcv_dir / "scaler.json").exists():
                # 21 feature thật của OHLCV: features_raw + scaler.json (scaler theo từng fold). Đối chiếu: áp scaler
                # chính lên features_raw phải tái tạo đúng features_z.parquet.
                ohlcv_feats = pd.read_parquet(ohlcv_dir / "features_raw.parquet")
                ohlcv_sc = json.loads((ohlcv_dir / "scaler.json").read_text(encoding="utf-8"))
                fz = pd.read_parquet(ohlcv_dir / "features_z.parquet")
                zz = evaluate.ohlcv_fold_z(ohlcv_feats, ohlcv_sc["main"])
                oc_ = list(ohlcv_sc["main"])
                a_, b_ = zz[oc_].to_numpy("float32"), fz[oc_].to_numpy("float32")
                ctx["ohlcv_z_check"] = {"n_features": len(oc_), "same_keys": bool((zz[["stock_id", "date"]].values == fz[["stock_id", "date"]].values).all()),
                                        "n_value_mismatch": int((~((a_ == b_) | (np.isnan(a_) & np.isnan(b_)))).sum())}
                ohlcv_feats["date"] = pd.to_datetime(ohlcv_feats["date"]).dt.normalize()
                ohlcv_feats = ohlcv_feats[["stock_id", "date"] + oc_]
            gstat = {g: status["groups"][g]["status"] for g in GROUPS}
            wf = evaluate.walk_forward(panel, raw, FEATURES, T, splits, H, reps, int(ev_cfg["placebo_block"]), seed,
                                       int(ev_cfg.get("placebo_runs", 50)), gstat, ohlcv_feats, ohlcv_sc,
                                       inmodel_cols=[c for c, v in uim["features"].items() if v])
            ev.update(spearman=sp, wf=wf)
            ev["alarm_diag"] = [evaluate.alarm_diagnostic(panel, raw, FEATURES, T, splits, H, int(fr["name"][2:]), gstat)
                                for fr in wf["folds"] if fr["models"]["macro_all"]["auc"] > 0.58]
            print(f"    AUC macro_all theo fold: {[round(f['models']['macro_all']['auc'], 4) for f in wf['folds']]}; "
                  f"placebo TB {wf['placebo_mean_auc']:.4f}; mặt nạ TB {wf['mask_mean_auc']:.4f}")
        ctx["eval"] = ev
        _write_text(out / "eval_results.json", json.dumps(
            {"selftest": st, "spearman": ev["spearman"].to_dict(orient="records") if "spearman" in ev else None,
             "walk_forward": ev.get("wf"), "alarm_diagnostic": ev.get("alarm_diag"),
             "overnight_diagnostic_report_only": ctx["overnight"]},
            ensure_ascii=False, indent=1, default=_json_default))

    if not args.skip_sector:
        print("[8b] Mô-đun phản ứng ngành (mục 7) + kiểm thử nhóm C")
        from .sector import run_sector
        sec = run_sector.run(ohlcv, series, T, cfg, out, cache, seed, log=print,
                             group_status={g: v["status"] for g, v in status["groups"].items()})
        ctx["sector"] = sec
        smp_path = Path(args.samples)
        if smp_path.exists():
            smp = pd.read_parquet(smp_path)
            imp = sec["impact"].set_index(["stock_id", "date"])
            cols = [c for c in imp.columns if not c.startswith("m_")]
            key = pd.MultiIndex.from_arrays([smp["stock_id"], pd.to_datetime(smp["date"]).dt.normalize()])
            _save_npy(out / "macro_impact_X.npy", imp.reindex(key)[cols].to_numpy(dtype="float32"))
            ctx["impact_cols"] = cols
        _write_text(out / "macro_sector_report.md", report.sector_report(ctx))

    if smp is not None:
        print("[8c] Kiểm tra ghép mẫu (vòng 3 mục 5.2)")
        ip = out / "macro_impact_X.npy"
        ctx["join"] = checks.join_checks(smp, raw, Z, np.load(out / "macro_X.npy"), np.load(out / "macro_age.npy"),
                                         np.load(out / "macro_mask.npy"), fcols, series, ma, scaler["main"]["stats"], lab,
                                         splits["train_end"], int(ev_cfg["leak_test_sessions"]), seed,
                                         np.load(ip) if ip.exists() and not args.skip_sector else None)
        print(f"    ghép: {ok(ctx['join']['pass'])} (cắt cụt trên đầu ra cuối: {ctx['join']['trunc_n_samples']} mẫu, "
              f"{ctx['join']['trunc_n_mismatch']} lệch; NaN không có mặt nạ: {ctx['join']['n_nan_without_mask']})")

    print("[9] Báo cáo")
    from .sbv_backfill import cache_diagnosis
    ctx["sbv_diag"] = cache_diagnosis(out / "raw" / "sbv")
    ctx["sbv_block"] = cache.blocked_state("sbv")
    # Vòng 3: đếm yêu cầu tới vietdataverse.online trong mọi nhật ký cache (phải bằng 0)
    ctx["vdv_request_count"] = sum("vietdataverse" in p.read_text(encoding="utf-8", errors="replace").lower()
                                   for p in (out / "raw").rglob("*.meta.json"))
    r1p = Path(args.round1_dir) / "eval_results.json"
    if r1p.exists():
        ctx["round1_spearman"] = {r["feature"]: r for r in json.loads(r1p.read_text(encoding="utf-8"))["spearman"]}
    ctx.update(report.interpretation_notes(ctx))
    _write_text(out / "source_audit.md", report.source_audit(ctx))
    _write_text(out / "dq_report_macro.md", report.dq_report(raw, fcols))
    _write_text(out / "DATA_DICTIONARY_MACRO.md", report.data_dictionary(cfg))
    ctx["repro_note"] = ("Đầu ra chỉ phụ thuộc `raw/` (cache) và cấu hình; không ghi thời điểm chạy. "
                         "So sánh `outputs` trong manifest.json giữa hai lần chạy (xem kết quả trong báo cáo cuối/DECISIONS.md).")
    ctx["samples_note"] = samples_note
    ctx["split_origin"] = split_origin
    ctx["split_diff"] = split_diff
    pre = Path("out_macro_round3_pre_ohlcv_snapshot") / "eval_results.json"  # bản chụp trước khi ghép OHLCV (so trước/sau)
    if pre.exists():
        ctx["pre_ohlcv_wf"] = json.loads(pre.read_text(encoding="utf-8"))["walk_forward"]
    mcp = samples_path.parent.parent / "out_vnindex" / "market_compare.json"  # sinh bởi ohlcv: python -m pipeline.run --market vnindex
    if mcp.exists():
        ctx["market_cmp"] = json.loads(mcp.read_text(encoding="utf-8")) | {"_path": "ohlcv/out_vnindex/market_compare.json"}
    ctx["T0"], ctx["T1"] = str(T[0].date()), str(T[-1].date())
    clog = out / "raw" / "moit" / "_crawl_log.jsonl"
    ctx["moit_crawl_log"] = [json.loads(x) for x in clog.read_text(encoding="utf-8").splitlines()] if clog.exists() else []
    ctx["cfg"] = cfg
    _write_text(out / "acceptance_report.md", report.acceptance(ctx))
    _write_text(out / "DECISIONS.md", report.decisions(ctx, cfg))
    _write_text(out / "README_macro.md", report.readme(ctx))

    print("[10] manifest.json")
    libs = {}
    for p in ("pandas", "numpy", "pyarrow", "requests", "yfinance", "vnstock", "scikit-learn", "scipy", "PyYAML"):
        try:
            libs[p] = version(p)
        except Exception:
            libs[p] = None
    raw_files = sorted(p for p in (out / "raw").rglob("*") if p.is_file())
    outputs = sorted(p for p in out.iterdir() if p.is_file() and p.name != "manifest.json")
    manifest = {
        "seed": seed, "python": sys.version.split()[0], "libraries": libs, "config_sha256": sha256_file(Path(args.config)),
        "inputs": {"ohlcv": {"path": str(Path(args.ohlcv).name), "sha256": sha256_file(Path(args.ohlcv))},
                   "samples_index": str(samples_path) if samples_path.exists() else None,
                   "splits": split_origin},
        "raw": {str(p.relative_to(out)).replace("\\", "/"): sha256_file(p) for p in raw_files},
        "outputs": {p.name: sha256_file(p) for p in outputs},
    }
    _write_text(out / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True))
    # Kiểm tra PIT/rò rỉ thất bại: báo cáo đã ghi, nhưng run phải thoát 1 để daily.py không xuất DB từ đầu ra lỗi
    gate_fail = [k for k, good in {
        "rò_rỉ_cắt_cụt": ctx["leak"]["pass_trunc"], "đối_kháng": ctx["leak"]["pass_adv"],
        "căn_lịch": ctx["calendar"]["pass"], **({"ghép_mẫu": ctx["join"]["pass"]} if "join" in ctx else {}),
    }.items() if not good]
    if gate_fail:
        print("Xong nhưng KIỂM TRA PIT THẤT BẠI:", gate_fail)
        sys.exit(1)
    print("Xong.")


def ok(b):
    return "ĐẠT" if b else "KHÔNG ĐẠT"


if __name__ == "__main__":
    main()
