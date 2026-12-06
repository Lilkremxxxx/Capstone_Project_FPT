"""Mốc chia tập: đọc out/splits.json của OHLCV nếu có, nếu không dùng mặc định trong config.yaml.

splits.json của pipeline OHLCV lồng tham số trong khóa "cfg" (train_end, val_start, ..., walk_forward.test_years,
walk_forward.train_label_end_before). Khi có file, macro dùng ĐÚNG quy tắc của OHLCV (pipeline/splits.py):
  - tập chính: mẫu thuộc tập khi cả t và label_end_date nằm trong tập; val/test bỏ thêm `embargo` phiên đầu tập;
  - fold walk-forward năm Y: test = t và label_end_date cùng thuộc năm Y; train = label_end_date < (Y−1)-MM-DD.
Không có file: giữ quy tắc theo vị trí của các vòng trước (cắt train cách phiên test đầu tiên embargo + horizon phiên).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def load_splits(path: Path | None, cfg: dict) -> tuple[dict, str]:
    s = dict(cfg["splits"])
    origin = "config.yaml (mặc định, chưa có splits.json)"
    if path is not None and Path(path).exists():
        j = json.loads(Path(path).read_text(encoding="utf-8"))
        src = j.get("cfg", j)  # OHLCV: tham số nằm trong "cfg"; định dạng phẳng cũ vẫn đọc được
        for k in ("train_end", "val_start", "val_end", "test_start", "embargo_sessions", "walk_forward_test_years"):
            if k in src:
                s[k] = src[k]
        wf = src.get("walk_forward")
        if isinstance(wf, dict):
            if "test_years" in wf:
                s["walk_forward_test_years"] = list(wf["test_years"])
            if "train_label_end_before" in wf:
                s["train_label_end_before"] = wf["train_label_end_before"]
        s["rule"] = "ohlcv"
        origin = f"{path}"
    return s, origin


def diff_vs_default(s: dict, cfg: dict) -> list[str]:
    """Khác biệt giữa mốc đang dùng và mốc mặc định trong config.yaml (để báo cáo)."""
    d = cfg["splits"]
    out = [f"{k}: {d.get(k)} → {s.get(k)}" for k in ("train_end", "val_start", "val_end", "test_start", "embargo_sessions",
                                                    "walk_forward_test_years") if d.get(k) != s.get(k)]
    if s.get("rule") == "ohlcv":
        out.append("quy tắc gán: theo vị trí (train < phiên đầu val − embargo − horizon; fold: train < phiên 01/01 − "
                   "embargo − horizon; test = mọi phiên trong năm) → theo OHLCV (t và label_end_date cùng trong tập; "
                   f"fold: train label_end_date < (Y−1)-{s.get('train_label_end_before')}; test = t và label_end_date "
                   "trong năm Y)")
    return out


def _pos(T: pd.DatetimeIndex, d) -> int:
    """Vị trí phiên đầu tiên >= d."""
    return int(T.searchsorted(pd.Timestamp(d), side="left"))


def _label_end(T: pd.DatetimeIndex, horizon: int) -> pd.DatetimeIndex:
    """label_end_date theo lịch phiên chung (NaT nếu vượt cuối lịch)."""
    p = np.arange(len(T)) + horizon
    return pd.DatetimeIndex(np.where(p < len(T), T.values[np.minimum(p, len(T) - 1)], np.datetime64("NaT")))


def train_cut_position(T: pd.DatetimeIndex, test_start, embargo: int, horizon: int) -> int:
    """Mẫu tại vị trí i thuộc train nếu nhãn kết thúc (i + horizon) còn cách phiên test đầu tiên > embargo phiên."""
    return _pos(T, test_start) - embargo - horizon


def main_split_labels(T: pd.DatetimeIndex, s: dict, horizon: int) -> pd.Series:
    """Nhãn split theo ngày cho tập chính: train / val / test / embargo."""
    lab = pd.Series("embargo", index=T)
    emb = int(s["embargo_sessions"])
    idx = np.arange(len(T))
    if s.get("rule") == "ohlcv":
        e = _label_end(T, horizon)
        ranges = {"train": (T[0], pd.Timestamp(s["train_end"])),
                  "val": (pd.Timestamp(s["val_start"]), pd.Timestamp(s["val_end"])),
                  "test": (pd.Timestamp(s["test_start"]), T[-1])}
        for name, (lo, hi) in ranges.items():
            inside = (T >= lo) & (T <= hi) & (e >= lo) & (e <= hi)
            if name != "train":
                inside &= idx >= _pos(T, lo) + emb
            lab[inside] = name
        return lab
    i_val = _pos(T, s["val_start"])
    i_test = _pos(T, s["test_start"])
    lab[(T <= pd.Timestamp(s["train_end"])) & (idx < i_val - emb - horizon)] = "train"
    lab[(idx >= i_val) & (T <= pd.Timestamp(s["val_end"])) & (idx < i_test - emb - horizon)] = "val"
    lab[idx >= i_test] = "test"
    return lab


def walk_forward_folds(T: pd.DatetimeIndex, s: dict, horizon: int) -> list[dict]:
    folds = []
    emb = int(s["embargo_sessions"])
    e = _label_end(T, horizon)
    for y in s["walk_forward_test_years"]:
        start, end = pd.Timestamp(f"{y}-01-01"), pd.Timestamp(f"{y}-12-31")
        if s.get("rule") == "ohlcv":
            test_mask = (T >= start) & (T <= end) & (e >= start) & (e <= end)
            train_mask = np.asarray(e < pd.Timestamp(f"{y - 1}-{s['train_label_end_before']}"))
        else:
            test_mask = (T >= start) & (T <= end)
            train_mask = np.arange(len(T)) < train_cut_position(T, start, emb, horizon)
        if not test_mask.any():
            continue
        folds.append({"name": f"wf{y}", "test_year": y, "train_dates": T[train_mask], "test_dates": T[test_mask]})
    return folds
