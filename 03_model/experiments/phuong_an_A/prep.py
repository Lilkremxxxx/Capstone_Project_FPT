"""Phương án A, bước A0 (luật: RESULTS.md): preds MHQc_live trên val (hiệu chỉnh fit F2023+F2024) + 2 dòng dữ kiện thêm.

python prep.py  ->  preds_mhqc_live_val.parquet (sample_id, p_flat, p_down, p_up), extra_val.parquet (sample_id, extra)
Cần exp/EXP_<nguồn>_Fval.parquet (chép từ minipc results/laptop/head1_xs/preds/).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "b2"))
import calibrate as C  # noqa: E402

SRC = {"PRICE": "giá–kỹ thuật", "FLOW": "dòng tiền", "NEWS": "tin tức", "EVENT": "sự kiện", "MKT": "vĩ mô"}


def lean(s):
    return "nghiêng tăng" if s > 0.6 else "nghiêng giảm" if s < 0.4 else "trung tính"


def pct(x):
    return f"{100 * x:.0f}%"


def main():
    d = {f: C.load(f) for f in ("F2023", "F2024", "Fval")}
    s_fit = np.concatenate([d[f][0] for f in ("F2023", "F2024")])
    y_fit = np.concatenate([d[f][1] for f in ("F2023", "F2024")])
    m = C.fit(s_fit, y_fit)  # không thấy Fval
    lo, hi = np.quantile(m.predict_proba(C.Z(s_fit)).max(1), [1 / 3, 2 / 3])
    ids = pd.read_parquet(C.EVAL / "preds/MHQc_live_Fval.parquet")["sample_id"].to_numpy()
    C.check(m)
    P = m.predict_proba(C.Z(d["Fval"][0]))  # cột = C.CLASSES (FLAT, DOWN, UP); bản chạy A0 ngày 26/10 đặt nhầm cột 0/1 là down/flat
    preds = pd.DataFrame({"sample_id": ids, **dict(zip(C.CLASSES, P.T))})
    preds.to_parquet(HERE / "preds_mhqc_live_val.parquet", index=False)
    exp = {k: pd.read_parquet(HERE / f"exp/EXP_{k}_Fval.parquet").set_index("sample_id")["score"] for k in SRC}
    rows = []
    for r in preds.itertuples():
        mp = max(r.p_down, r.p_flat, r.p_up)
        conf = "thấp" if mp < lo else "cao" if mp >= hi else "trung bình"
        chieu = "+" if r.p_up > r.p_down + 0.03 else "-" if r.p_down > r.p_up + 0.03 else "trung tính"
        l1 = (f"- (hiện tại; {chieu}) Mô hình dự báo: xác suất tăng {pct(r.p_up)}, đi ngang {pct(r.p_flat)}, "
              f"giảm {pct(r.p_down)}, độ chắc {conf}")
        l2 = "- (hiện tại; trung tính) Tín hiệu theo nguồn: " + "; ".join(
            f"{v} {lean(exp[k].get(r.sample_id, 0.5))}" for k, v in SRC.items())
        rows.append({"sample_id": r.sample_id, "extra": l1 + "\n" + l2, "conf": conf})
    ex = pd.DataFrame(rows)
    ex.to_parquet(HERE / "extra_val.parquet", index=False)
    cover = {k: float(pd.Index(ids).isin(v.index).mean()) for k, v in exp.items()}
    print("ngưỡng độ chắc", round(lo, 4), round(hi, 4), "| độ phủ EXP", cover, "| độ chắc", ex.conf.value_counts().to_dict())
    print(ex.extra.iloc[0])


if __name__ == "__main__":
    main()
