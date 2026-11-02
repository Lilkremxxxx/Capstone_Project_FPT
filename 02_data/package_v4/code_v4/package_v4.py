"""Gói FinSTAR_data_v4 = gói v3 của nhóm + nhãn head 1 v4 (data_v4/labels_v4.parquet).

- Bảng: thay label_direction / excess_return_5d / forward_return_5d bằng bản v4, thêm cột nhãn mới;
  head2_mask &= (nhãn v4 == nhãn cũ) vì lời giải thích v3 có tiêu đề theo nhãn cũ.
- token_features_v3, metrics.py, finstar_tokens.py, encoders/, baseline/ chép nguyên.

Chạy sau build_labels_v4.py: python data_v4/package_v4.py  (từ Training_model/, env finstar)
"""
import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "FinSTAR_data_v3_2026-10-21"
DST = ROOT / "FinSTAR_data_v4"
LABELS = ROOT / "data_v4/labels_v4.parquet"
NEW_COLS = ["label_v3_old", "excess_return_5d_clip", "sigma_idio60", "head1_mask", "limit_lock_t", "label_abs_5d",
            "label_end_date"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    lab_man = json.loads((ROOT / "data_v4/labels_v4.manifest.json").read_text(encoding="utf-8"))
    assert sha256(LABELS) == lab_man["sha256"], "labels_v4.parquet khác manifest: chạy lại build_labels_v4.py"
    src_man = json.loads((SRC / "data/finstar_train_table_v3.manifest.json").read_text(encoding="utf-8"))
    assert sha256(SRC / "data/finstar_train_table_v3.parquet") == src_man["sha256"]

    if DST.exists():
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("finstar_train_table_v3.*", "__pycache__"))
    # metrics.py của gói: đọc bảng v4 và chỉ chấm các mẫu head1_mask = 1
    mp = DST / "metrics.py"
    s = mp.read_text(encoding="utf-8")
    patch = [('data/finstar_train_table_v3.parquet', 'data/finstar_train_table_v4.parquet'),
             ('              "news_n_articles_5s"]', '              "news_n_articles_5s", "head1_mask"]'),
             ('    df["date"] = pd.to_datetime(df["date"])\n    return df',
              '    df["date"] = pd.to_datetime(df["date"])\n'
              '    return df[df["head1_mask"] == 1].reset_index(drop=True)  # v4: bỏ mẫu không có nhãn hợp lệ')]
    for a, b in patch:
        assert s.count(a) == 1, f"metrics.py v3 đã đổi, không vá được: {a!r}"
        s = s.replace(a, b)
    mp.write_text(s, encoding="utf-8")
    shutil.copy(ROOT / "data_v4/01_THAY_DOI_DU_LIEU_V4.md", DST / "01_THAY_DOI_DU_LIEU_V4.md")

    t = pd.read_parquet(SRC / "data/finstar_train_table_v3.parquet")
    lab = pd.read_parquet(LABELS).set_index("sample_id").loc[t["sample_id"]].reset_index()
    assert (lab["sample_id"].to_numpy() == t["sample_id"].to_numpy()).all()
    assert (lab["label_v3_old"].to_numpy() == t["label_direction"].to_numpy()).all()
    for c in ["label_direction", "excess_return_5d", "forward_return_5d"]:
        t[c] = lab[c].to_numpy().astype(t[c].dtype)
    for c in NEW_COLS:
        t[c] = lab[c].to_numpy()
    # kich_ban là câu kịch bản theo nhãn (mỗi nhãn đúng một câu): gán lại theo nhãn mới
    kb = t.groupby("label_v3_old")["kich_ban"].unique()
    assert all(len(v) == 1 for v in kb), "mỗi nhãn cũ phải có đúng một kich_ban"
    t["kich_ban"] = t["label_direction"].map({k: v[0] for k, v in kb.items()})
    same = (t["label_direction"] == t["label_v3_old"]).to_numpy()
    n_h2_before = int(t["head2_mask"].sum())
    t["head2_mask"] = t["head2_mask"].to_numpy() & same

    out = DST / "data/finstar_train_table_v4.parquet"
    t.to_parquet(out, index=False)
    man = {
        "version": "finstar_train_table_v4", "rows": len(t), "cols": t.shape[1], "sha256": sha256(out),
        "built_from": {"table_v3": src_man["sha256"], "labels_v4": lab_man["sha256"]},
        "labels": {k: lab_man[k] for k in ["k", "horizon_sessions", "sigma_window", "clip_pct", "excess_scale_train",
                                           "head1_mask_0", "label_changed_share_masked1", "encoding", "units"]},
        "splits": t["split"].value_counts().to_dict(),
        "head2_mask": {"v3": n_h2_before, "v4": int(t["head2_mask"].sum()),
                       "rule": "v3 head2_mask & (label_direction == label_v3_old)"},
        "new_cols": NEW_COLS,
    }
    (DST / "data/finstar_train_table_v4.manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1),
                                                                    encoding="utf-8")
    print(json.dumps(man, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
