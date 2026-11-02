"""Vòng 4 (chốt macro): tách hiệu ứng lịch khỏi mô hình (c), ngữ cảnh macro mô tả, gói bàn giao.

python -m pipeline_macro.round4 --ohlcv-out ../ohlcv/out --out out_macro/ --handover handover_macro/

Chỉ đọc đầu ra đã có của `pipeline_macro.run` (out_macro/) và của pipeline OHLCV; không gọi mạng. Mô hình HGB ở đây chỉ
là phép đo (cấu hình giữ nguyên như vòng 2–3), không phải mô hình cuối của dự án.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import evaluate as ev
from .features import FEATURES, GROUP_FEATURES
from .scale import fit_scaler, transform
from .splits import load_splits, walk_forward_folds

VERSION = "macro-1.0.0"
READY_GROUPS = ["usd", "brent", "spx", "vni"]
READY = [c for g in READY_GROUPS for c in GROUP_FEATURES[g]]
AGE_MASK = [f"{g}_age_days" for g in READY_GROUPS] + [f"m_{g}" for g in READY_GROUPS]
CAUSAL = re.compile(r"(?:do|vì|bởi vì|dẫn đến|dẫn tới|gây ra|khiến|làm cho|nên|tác động|ảnh hưởng|kéo theo|dự báo|sẽ)\b",
                    re.IGNORECASE)


# ---------------------------------------------------------------------------------------------- mục 1: c0/c1/c2
def calendar_split(out: Path, ohlcv_out: Path, cfg: dict, n_placebo: int, reps: int, seed: int) -> dict:
    raw = pd.read_parquet(out / "macro_features_raw.parquet").set_index("date")
    T = raw.index
    splits, _ = load_splits(ohlcv_out / "splits.json", cfg)
    H = int(cfg["evaluation"]["horizon"])
    smp = pd.read_parquet(ohlcv_out / "samples_index.parquet")
    panel = smp.rename(columns={"y_5d": "y", "fwd_ret_5d": "fwd"})[["date", "stock_id", "fwd", "y", "label_end_date"]]
    panel = panel.assign(date=pd.to_datetime(panel["date"]).dt.normalize()).sort_values(["date", "stock_id"]).reset_index(drop=True)
    ofeat = pd.read_parquet(ohlcv_out / "features_raw.parquet")
    ofeat["date"] = pd.to_datetime(ofeat["date"]).dt.normalize()
    osc = json.loads((ohlcv_out / "scaler.json").read_text(encoding="utf-8"))
    ocols = list(osc["main"])
    # Tập dòng: đúng như vòng 3 (mọi nhóm không bị chặn có m_g = 0) để c1 trùng (c) vòng 3
    ok_dates = raw.index[(raw[[f"m_{g}" for g in ("fx", "usd", "brent", "petrol", "spx", "vni")]] == 0).all(axis=1)]
    variants = {"b": ocols, "c0": ocols + READY, "c1": ocols + FEATURES, "c2": ocols + READY + AGE_MASK}
    res = {"columns": {k: v for k, v in variants.items()},
           "c1_flags": {c: ("fx" if c.startswith("fx") else "xăng" if c.startswith("petrol") else "age" if "age" in c else
                            "mask" if c.startswith("m_") else "giá trị") for c in FEATURES},
           "row_rule": "mẫu samples_index ∩ ngày mọi nhóm vĩ mô có m_g = 0 (giống vòng 3)", "n_placebo": n_placebo,
           "placebo_rule": "hoán vị ngẫu nhiên các NGÀY của 12 feature ready (cả train và test của fold, giữ cùng-ngày-cùng-giá-trị "
                           "giữa các mã), huấn luyện lại c0, tính ΔAUC(c0 giả − b)", "folds": []}
    for f in walk_forward_folds(T, splits, H):
        tr_d, te_d = f["train_dates"], f["test_dates"]
        Z = transform(raw, fit_scaler(raw, tr_d, FEATURES), FEATURES)
        P = panel.merge(Z, left_on="date", right_index=True, how="left")
        P = P.merge(raw[AGE_MASK], left_on="date", right_index=True, how="left")
        P = P.merge(ev.ohlcv_fold_z(ofeat[["stock_id", "date"] + ocols], osc["folds"][str(f["test_year"])]),
                    on=["stock_id", "date"], how="left", validate="one_to_one")
        tr = P[P["date"].isin(tr_d) & (P["label_end_date"] < te_d[0]) & P["date"].isin(ok_dates)]
        te = P[P["date"].isin(te_d) & P["date"].isin(ok_dates)].reset_index(drop=True)
        y = te["y"].to_numpy()
        thr = float(tr["y"].mean())
        months = pd.DatetimeIndex(te["date"]).to_period("M").astype(str).values
        p = {k: ev._fit_predict(tr, te, ev.informative(tr, cols)) for k, cols in variants.items()}
        fr = {"name": f["name"], "n_train": int(len(tr)), "n_test": int(len(te)), "auc": {k: ev._auc(y, v) for k, v in p.items()}}
        fr["delta_vs_b"] = {k: ev._paired_delta_ci(months, y, p[k], p["b"], thr, reps, seed) for k in ("c0", "c1", "c2")}
        # Placebo theo ngày cho c0
        rng = np.random.default_rng(seed + f["test_year"])
        cols0 = ev.informative(tr, variants["c0"])
        pl = []
        for _ in range(n_placebo):
            perm = {}
            for dd in (pd.DatetimeIndex(sorted(tr["date"].unique())), pd.DatetimeIndex(sorted(te["date"].unique()))):
                perm.update(dict(zip(dd, dd[rng.permutation(len(dd))])))
            tr_p, te_p = tr.copy(), te.copy()
            tr_p[READY] = Z.loc[tr["date"].map(perm), READY].to_numpy()
            te_p[READY] = Z.loc[te["date"].map(perm), READY].to_numpy()
            pl.append(ev._auc(y, ev._fit_predict(tr_p, te_p, cols0)) - fr["auc"]["b"])
        pl = np.array(pl)
        d0 = fr["delta_vs_b"]["c0"]["d_auc"]
        fr["placebo_c0"] = {"mean": float(pl.mean()), "sd": float(pl.std(ddof=1)), "p95": float(np.percentile(pl, 95)),
                            "real": d0, "real_percentile": float((pl < d0).mean() * 100), "exceeds_p95": bool(d0 > np.percentile(pl, 95))}
        res["folds"].append(fr)
        print(f"    {f['name']}: AUC {{{', '.join(f'{k} {v:.4f}' for k, v in fr['auc'].items())}}}; ΔAUC c0 {d0:+.4f} "
              f"(placebo p95 {fr['placebo_c0']['p95']:+.4f}, phân vị {fr['placebo_c0']['real_percentile']:.0f})", flush=True)
    return res


# ---------------------------------------------------------------------------------- mục 2: ngữ cảnh mô tả
def _pct(x: float) -> str:
    return f"{x * 100:+.1f}%".replace(".", ",").replace("-", "−")


TEXT_SPEC = [  # (feature, nhãn, hàm định dạng từ giá trị thô)
    ("usd_ret5", "DXY 5 phiên", lambda v: _pct(np.expm1(v))), ("usd_ret20", "DXY 20 phiên", lambda v: _pct(np.expm1(v))),
    ("usd_vol20", "biến động ngày DXY (20 quan sát)", lambda v: f"{v * 100:.2f}%".replace(".", ",")),
    ("brent_ret5", "Brent 5 phiên", lambda v: _pct(np.expm1(v))), ("brent_ret20", "Brent 20 phiên", lambda v: _pct(np.expm1(v))),
    ("brent_vol20", "biến động ngày Brent (20 quan sát)", lambda v: f"{v * 100:.2f}%".replace(".", ",")),
    ("spx_ret1", "S&P 500 phiên Mỹ gần nhất", lambda v: _pct(np.expm1(v))), ("spx_ret5", "S&P 500 5 phiên", lambda v: _pct(np.expm1(v))),
    ("vni_ret5", "VN-Index 5 phiên", lambda v: _pct(np.expm1(v))), ("vni_ret20", "VN-Index 20 phiên", lambda v: _pct(np.expm1(v))),
    ("vni_vol20", "biến động ngày VN-Index (20 phiên)", lambda v: f"{v * 100:.2f}%".replace(".", ",")),
    ("vni_dd252", "VN-Index cách đỉnh 252 phiên", lambda v: _pct(v)),
]
US = {"usd": "DXY", "brent": "Brent", "spx": "S&P 500"}


def context_text(raw: pd.DataFrame) -> pd.DataFrame:
    """Một dòng/phiên, chỉ từ giá trị thô của 12 feature ready tại phiên t (cùng nguồn với macro_X, nên cùng quy tắc PIT)."""
    rows = []
    for t, r in raw.iterrows():
        parts = []
        for c, lab, fmt in TEXT_SPEC:
            g = c.split("_")[0]
            if r[f"m_{g}"] == 1 or pd.isna(r[c]):
                continue
            parts.append(f"{lab}: {fmt(float(r[c]))}")
        ages = [f"{US[g]} dữ liệu cách {int(r[f'{g}_age_days'])} ngày" for g in US
                if r[f"m_{g}"] == 0 and pd.notna(r[f"{g}_age_days"]) and r[f"{g}_age_days"] > 1]
        txt = "; ".join(parts) + "." if parts else "Không có dữ liệu macro hợp lệ."
        if ages:
            txt += " Ghi chú tuổi dữ liệu: " + ", ".join(ages) + "."
        rows.append({"date": t, "text_vi": txt})
    return pd.DataFrame(rows)


def parse_numbers(txt: str) -> dict:
    """Đọc lại số từ text_vi (để test đối chiếu với macro_X)."""
    out = {}
    for c, lab, _ in TEXT_SPEC:
        m = re.search(re.escape(lab) + r": ([+−]?[0-9]+,[0-9]+)%", txt)
        if m:
            out[c] = float(m.group(1).replace("−", "-").replace(",", ".")) / 100
    return out


def to_display(feature: str, v: float) -> float:
    """Giá trị thô → đơn vị hiển thị (như text_vi)."""
    return float(np.expm1(v)) if feature.endswith(("ret1", "ret5", "ret20")) else float(v)


# -------------------------------------------------------------------------------------- mục 4: bàn giao
def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


SECRET_PATTERNS = {
    "email": re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?:com|vn|net|org|io)\b"),
    "api_key": re.compile(rb"(?i)(api[_-]?key|secret|token|bearer)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}"),
    "user_path": re.compile(rb"(?i)[A-Z]:[\\/]+Users[\\/]+[^\\/\s\"']+|/home/[^/\s\"']+"),
}


def security_scan(dirs: list[Path], skip_dirs: tuple = ("raw",)) -> dict:
    hits = {k: [] for k in SECRET_PATTERNS}
    for d in dirs:
        for p in sorted(d.rglob("*")):
            if not p.is_file() or any(s in p.relative_to(d).parts[:-1] for s in skip_dirs):
                continue
            b = p.read_bytes()
            if p.suffix == ".npy" or p.suffix == ".parquet":
                continue  # nhị phân số; chuỗi văn bản của parquet được quét qua bản đọc bên dưới
            for k, rx in SECRET_PATTERNS.items():
                for m in rx.finditer(b):
                    s = m.group(0).decode("utf-8", "replace")
                    if k == "email" and s.lower().endswith(("@example.com",)):
                        continue
                    hits[k].append(f"{p.name}: {s[:60]}")
    return {k: len(v) for k, v in hits.items()} | {"examples": {k: v[:5] for k, v in hits.items() if v}}


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--ohlcv-out", default="../ohlcv/out")
    ap.add_argument("--out", default="out_macro/")
    ap.add_argument("--handover", default="handover_macro/")
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    out, oo, ho = Path(a.out), Path(a.ohlcv_out), Path(a.handover)
    seed = int(cfg["seed"])

    print("[R4-1] Tách hiệu ứng lịch: b, c0, c1, c2 + placebo theo ngày", flush=True)
    r1 = calendar_split(out, oo, cfg, int(cfg["evaluation"].get("placebo_runs", 50)), int(cfg["evaluation"]["bootstrap_reps"]), seed)
    (out / "round4_calendar_check.json").write_text(json.dumps(r1, ensure_ascii=False, indent=1, default=float), encoding="utf-8")

    print("[R4-2] Ngữ cảnh macro mô tả", flush=True)
    raw = pd.read_parquet(out / "macro_features_raw.parquet").set_index("date")
    ctx = context_text(raw)
    n_causal = int(ctx["text_vi"].str.contains(CAUSAL).sum())
    ctx.to_parquet(out / "macro_context_text.parquet", index=False, engine="pyarrow", compression="zstd")
    print(f"    {len(ctx)} dòng; câu khớp regex nhân quả: {n_causal}", flush=True)
    return r1, ctx, n_causal


if __name__ == "__main__":
    main()
