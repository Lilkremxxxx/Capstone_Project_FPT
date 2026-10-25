"""Tin rất xấu / rất tốt hôm nay: giá phản ứng trong ngày và 5 phiên sau (chẩn đoán, chỉ train; NHAT_KY_LAPTOP.md §20d)."""
import numpy as np
import pandas as pd

import run_mh_ext as MX
import run_tone as T
import run_xs as R

meta, X = R.build("A_ob")
raw = R.load_all("ob_lag1")[2]
d = MX.daily(meta, raw).loc[meta.index]
tb = T.tone_block(meta, raw)
x = pd.DataFrame({"today": tb["tone.today"], "r0": 100 * (d["r"] - d.groupby("date")["r"].transform("median")),
                  "y": meta["label_direction"], "exc": meta["excess_return_5d"],
                  "ok": (meta["head1_mask"] == 1) & (meta["split"] == "train"), "yr": meta["date"].dt.year})
x = x[x.ok]
x["g"] = np.select([x.today.isna(), x.today <= -2, x.today < 0, x.today >= 2], ["không tin hôm nay", "tin rất xấu (−2)", "tin xấu (−1)", "tin rất tốt (+2)"], "tin trung tính / +1")
t = x.groupby("g").agg(n=("y", "size"), r_hom_nay=("r0", "mean"), UP=("y", lambda v: (v == 1).mean()), DOWN=("y", lambda v: (v == 0).mean()),
                       FLAT=("y", lambda v: (v == -1).mean()), exc5=("exc", "median"), abs_exc5=("exc", lambda v: v.abs().mean()))
print(t.round(3).to_string())
print(x[x.g == "tin rất xấu (−2)"].groupby("yr").agg(n=("y", "size"), r0=("r0", "mean"), DOWN=("y", lambda v: (v == 0).mean()),
                                                      UP=("y", lambda v: (v == 1).mean())).round(3).to_string())
