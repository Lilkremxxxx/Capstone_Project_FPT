"""CH1-b (T-043): mốc động lượng 5 phiên trên dev, cùng dòng chấm với MHQc. Test không đọc.
Điểm = hạng trong ngày của tech.ret5 (đã có trước phiên dự báo). python momentum_dev.py
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DM = HERE.parent
os.environ.setdefault("FINSTAR_PARQUET", str(DM / "base" / "ready_to_train_v4_4.parquet"))
sys.path.insert(0, str(DM.parent / "Seperate_task" / "laptop_head1_xs"))

import pandas as pd  # noqa: E402

import run_xs as R  # noqa: E402

meta, X = R.build("A_ob")
aucs = {}
for fold in R.B.FOLDS:
    ev = R.B.fold_split(meta, fold)[2]
    p = pd.read_parquet(HERE / "preds" / f"MHQc_{fold}.parquet")
    assert p["sample_id"].tolist() == meta["sample_id"].to_numpy()[ev].tolist(), fold  # cùng dòng chấm với MHQc
    s = pd.Series(X["tech.ret5"].to_numpy()[ev]).groupby(meta["date"].to_numpy()[ev]).rank(pct=True).fillna(0.5).to_numpy()
    aucs[fold] = R.auc_s(meta["label_direction"].to_numpy()[ev], s)
print({k: round(v, 4) for k, v in aucs.items()}, "TB", round(sum(aucs.values()) / 3, 4))
