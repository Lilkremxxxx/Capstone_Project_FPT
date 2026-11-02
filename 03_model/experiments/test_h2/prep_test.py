"""T-011 (D3): kịch bản head 1 cho mẫu test của head 2 (luật: Training_model/runs/FROZEN.md).

python prep_test.py  ->  preds_mhqc_test.parquet (sample_id, p_down, p_flat, p_up)
- Điểm MHQc 79 cột trên test: MHQc_Ftest.parquet, chép từ minipc results/laptop/head1_xs/preds/ (đã chấm một lần, §38b).
- Hiệu chỉnh như b2/calibrate.fit, fit trên điểm ngoài mẫu MHQc F2023 + F2024 + Fval (eval_mhqc/preds). Không thấy test.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "b2"))
import calibrate as C  # noqa: E402


def main():
    d = [C.load(f, "MHQc") for f in ("F2023", "F2024", "Fval")]
    m = C.fit(np.concatenate([x[0] for x in d]), np.concatenate([x[1] for x in d]))
    assert list(m.classes_) == [0, 1, 2]
    C.check(m)  # lần 1 (27/10 16:02) đặt nhầm cột 0/1 là down/flat; lớp thật = FLAT / DOWN / UP (FROZEN.md, đính chính)
    t = pd.read_parquet(HERE / "MHQc_Ftest.parquet")
    P = m.predict_proba(C.Z(t["score"]))
    out = pd.DataFrame({"sample_id": t["sample_id"], **dict(zip(C.CLASSES, P.T))})
    out.to_parquet(HERE / "preds_mhqc_test.parquet", index=False)
    print(len(out), "dòng test; tỷ lệ nhãn", dict(zip(C.CLASSES, np.round(np.bincount(P.argmax(1), minlength=3) / len(out), 3))))


if __name__ == "__main__":
    main()
