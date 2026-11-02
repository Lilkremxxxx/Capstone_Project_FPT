"""Kiểm độ khớp của build_ext.py (NHAT_KY_LAPTOP.md §15): dựng lại vài mã trong 48 mã gốc từ Vietcap rồi so với
token ob_lag1 + nhãn v4 hiện có trên cùng sample_id (dòng không test).

python validate_ext.py  ->  in % khớp từng cột (|lệch| < 0,01 sau chuẩn hoá) và % khớp nhãn
"""
import json

import numpy as np
import pandas as pd

import build_ext as BE

RAW48 = BE.TASK / "data/ext_hose/raw48"


def main():
    b = BE.base48()
    spec = json.load(open(BE.SPEC))["groups"]
    tok = pd.read_parquet(BE.TASK / "data/token_features_v3_oblag1/token_features.parquet",
                          columns=["sample_id", "tech", "tech_mask", "trade", "trade_mask"], filters=[("split", "!=", "test")])
    lab = pd.read_parquet(BE.TABLE, columns=["sample_id", "label_direction", "head1_mask", "excess_return_5d"],
                          filters=[("split", "!=", "test")])
    rows = []
    for p in sorted(RAW48.glob("*.json")):
        d, why = BE.build_one(p, b, spec)
        assert d is not None, (p.stem, why)
        m = d.merge(tok, on="sample_id", suffixes=("", "_ref")).merge(lab, on="sample_id", suffixes=("", "_ref"))
        r = {"ticker": p.stem, "n": len(m), "n_new": len(d)}
        for g in ("tech", "trade"):
            v, vr = np.stack(m[g]), np.stack(m[f"{g}_ref"])
            mk, mr = np.stack(m[f"{g}_mask"]), np.stack(m[f"{g}_mask_ref"])
            for j, c in enumerate(spec[g]["columns"]):
                both = (mk[:, j] > 0) & (mr[:, j] > 0)
                r[f"{g}.{c}"] = round(float(((np.abs(v[:, j] - vr[:, j]) < 0.01) & both | (mk[:, j] == mr[:, j]) & (mk[:, j] == 0)).mean()), 3)
        ok = (m["head1_mask"] == 1) & (m["head1_mask_ref"] == 1)
        r["head1_mask_same"] = round(float((m["head1_mask"] == m["head1_mask_ref"]).mean()), 3)
        r["label_same"] = round(float((m.loc[ok, "label_direction"] == m.loc[ok, "label_direction_ref"]).mean()), 3)
        r["excess_absdiff_med"] = round(float((m.loc[ok, "excess_return_5d"] - m.loc[ok, "excess_return_5d_ref"]).abs().median()), 4)
        rows.append(r)
    out = pd.DataFrame(rows).set_index("ticker")
    pd.set_option("display.width", 250)
    print(out.T.to_string())
    out.to_csv(BE.TASK / "results/laptop/head1_xs/validate_ext.csv")


if __name__ == "__main__":
    main()
