"""Đọc bảng train v4_1 (FinSTAR_data_v4 = v3 của nhóm + nhãn head 1 v4; v4_1 thêm lời giải thích viết lại cho mẫu đổi nhãn) + token features v3: split, ánh xạ nhãn,
mảng số, kịch bản theo nhãn, định dạng preds.

v4 (21/10): nhãn mới (process_phases/14_de_xuat_nhan_v4.md); dòng head1_mask = 0 (995 dòng train, không có nhãn hợp lệ)
bị bỏ khi đọc; hồi quy dùng excess_return_5d_clip. Bảng cũ (v2: FINSTAR_PARQUET=.../finstar_train_table_v2.parquet)
không có các cột này nên đọc như trước. Script T0 cũ (t0_*.py) đọc cột v1 `tabular_feature_vector`: chạy với
FINSTAR_PARQUET=ground_truth_final.parquet + FINSTAR_MANIFEST=GT_FINAL_MANIFEST.json.
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

TRAIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(TRAIN_DIR, "FinSTAR_data_v4", "data")
PARQUET = os.environ.get("FINSTAR_PARQUET", os.path.join(DATA_DIR, "finstar_train_table_v4_1.parquet"))  # v4_1 = v4 + lời giải thích GT v9 cho 5.656 mẫu đổi nhãn
MANIFEST = os.environ.get("FINSTAR_MANIFEST", PARQUET.replace(".parquet", ".manifest.json"))
TOKENS = os.environ.get("FINSTAR_TOKENS", os.path.join(os.path.dirname(PARQUET), "token_features_v3", "token_features.parquet"))  # máy khác: FINSTAR_PARQUET=<Seperate_task/data/ready_to_train_v4_1.parquet>
RUNS = os.path.join(TRAIN_DIR, "runs")

# Nguồn duy nhất cho ánh xạ nhãn: parquet -1 FLAT, 0 DOWN, 1 UP -> lớp 0..2 theo thứ tự cột p_flat, p_down, p_up.
LABEL_MAP = {-1: 0, 0: 1, 1: 2}
CLASSES = ("FLAT", "DOWN", "UP")
SPLITS = ("train", "val", "test")  # embargo_* không bao giờ được dùng
ARRAY_SHAPES = {"ohlcv_window": (60, 5), "tabular_safe_vector": (6,), "tabular_safe_mask": (6,),
                "tabular_feature_vector": (8,), "tabular_mask_vector": (8,), "macro_tabular": (12,)}
PRED_COLS = ["sample_id", "split", "p_flat", "p_down", "p_up", "pred_excess", "explanation"]
KEY_COLS = ["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d"]
# lời giải thích có 2 tiêu đề [DỰ BÁO ...] lọt qua audit C1 (REVIEW_GT_FINAL_AND_TRAINING.md): không dùng cho head 2
BAD_HEAD2 = {"GMD_20221013", "MSN_20240620", "SHB_20201027"}
INNER_FRAC, PURGE = 0.1, 5  # chọn checkpoint trên 10% ngày cuối phần train, bỏ 5 phiên trước đó (nhãn 5 phiên chồng nhau)


def verify_parquet(path=PARQUET):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    want = manifest["sha256"]
    if h.hexdigest() != want:
        raise ValueError(f"sha256 parquet {h.hexdigest()} khác manifest {want}")


def load(columns=(), splits=SPLITS, drop_masked=True):
    """Các dòng thuộc `splits`, có thêm cột `y` (0..2). Luôn kèm KEY_COLS. v4: bỏ dòng head1_mask = 0."""
    opt = [c for c in ("head1_mask", "excess_return_5d_clip", "limit_lock_t") if c in pq.read_schema(PARQUET).names]  # chỉ có từ v4
    wanted = KEY_COLS + opt + list(columns)
    cols = list(dict.fromkeys(wanted))  # bỏ cột trùng, giữ thứ tự
    df = pd.read_parquet(PARQUET, columns=cols)
    keep = df["split"].isin(splits)
    if drop_masked and "head1_mask" in df:
        keep &= df["head1_mask"] == 1
    df = df[keep].reset_index(drop=True)
    df["y"] = df["label_direction"].map(LABEL_MAP).astype(np.int64)
    if "head2_mask" in df:
        df["head2_mask"] &= ~df["sample_id"].isin(BAD_HEAD2)
    return df


def select_rows(part, columns=(), fold=None):
    """part: "fit" (train model), "inner" (chọn checkpoint), "val" (chấm một lần, qua predict_t1), "test".
    Không fold: gốc = split train, chấm = split val. fold = năm Y (C3): gốc = train trước Y, chấm = train năm Y bỏ 5 phiên đầu.
    Giống giao thức baseline LightGBM v2: inner = 10% ngày cuối của gốc, fit kết thúc 5 phiên trước inner."""
    if part in ("val", "test") and not fold:
        return load(columns, splits=(part,))
    # mốc ngày tính trên mọi dòng train (giống baseline v2), rồi mới bỏ dòng head1_mask = 0
    df = load(columns, splits=("train",), drop_masked=False)
    d = pd.to_datetime(df["date"])
    if part == "val":  # bỏ 5 phiên đầu năm Y (cách inner cuối ≥ 5 phiên)
        year = (d >= f"{fold}-01-01") & (d < f"{fold + 1}-01-01")
        year_days = np.sort(d[year].unique())
        keep = year & (d >= year_days[PURGE])
    else:
        base = (d < f"{fold}-01-01") if fold else pd.Series(True, index=d.index)
        days = np.sort(d[base].unique())
        n_in = int(np.ceil(INNER_FRAC * len(days)))
        keep = base & ((d >= days[-n_in]) if part == "inner" else (d < days[-n_in - PURGE]))
    if "head1_mask" in df:
        keep &= df["head1_mask"] == 1
    return df[keep.to_numpy()].reset_index(drop=True)


def array(df, col):
    """Giải mã cột mảng (chuỗi JSON ở v1, mảng numpy ở v2) thành np.float32 [N, *shape]."""
    rows = []
    for s in df[col]:
        if isinstance(s, str):
            rows.append(json.loads(s))
        else:
            rows.append(np.stack(s))
    out = np.asarray(rows, dtype=np.float32)
    assert out.shape[1:] == ARRAY_SHAPES[col], (col, out.shape)
    return np.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)


def tokens(df, groups):
    """Token features v2 ghép theo sample_id (không theo thứ tự dòng). Đã chuẩn hoá bằng thống kê train, thiếu = 0 và mask = 0.
    Trả {g: [N, k], g_mask: [N, k], "ids": [N, 2] (ticker_id, sector_id)}."""
    t = pd.read_parquet(TOKENS, columns=["sample_id", "ticker_id", "sector_id"] + [c for g in groups for c in (g, f"{g}_mask")])
    t = t.set_index("sample_id").loc[df["sample_id"]]
    out = {}
    for g in groups:
        for k in (g, f"{g}_mask"):
            out[k] = np.stack(t[k]).astype(np.float32)
    out["ids"] = t[["ticker_id", "sector_id"]].to_numpy(np.int64)
    return out


def kich_ban_by_class(df):
    """{lớp 0..2: chuỗi kich_ban}. Khi suy luận, kịch bản lấy theo lớp dự báo."""
    by_class = df.groupby("y")
    g = by_class["kich_ban"].unique()
    for v in g:
        assert len(v) == 1, "mỗi nhãn phải có đúng một kich_ban"
    kb = {}
    for k, v in g.items():
        kb[int(k)] = v[0]
    return kb


def check_preds(p):
    expected = set(PRED_COLS)
    present = set(p.columns)
    missing = expected - present
    assert not missing, f"thiếu cột {missing}"
    assert p["sample_id"].is_unique
    P = p[["p_flat", "p_down", "p_up"]].to_numpy()
    assert np.isfinite(P).all() and (P >= 0).all() and np.allclose(P.sum(1), 1, atol=1e-4), "xác suất sai"
    assert np.isfinite(p["pred_excess"].to_numpy(dtype=float)).all()
    assert set(p["split"]) <= set(SPLITS)


def save_preds(df, P, pred_excess, name, explanation=None):
    """Ghi runs/preds_<name>.parquet theo định dạng chung."""
    pred_excess_col = np.asarray(pred_excess, dtype=float)
    if explanation is not None:
        explanation_col = explanation
    else:
        explanation_col = pd.Series([None] * len(df), dtype=object)
    p = pd.DataFrame({"sample_id": df["sample_id"].to_numpy(), "split": df["split"].to_numpy(),
                      "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2],
                      "pred_excess": pred_excess_col,
                      "explanation": explanation_col})
    check_preds(p)
    os.makedirs(RUNS, exist_ok=True)
    path = os.path.join(RUNS, f"preds_{name}.parquet")
    p.to_parquet(path, index=False)
    return path
