"""Token features với sổ lệnh + khối ngoại lùi 1 phiên (phương án a, process_phases/14_de_xuat_nhan_v4.md §10).

obi5 / szr5 (thống kê đặt lệnh cả ngày) và khối ngoại là số chốt cuối ngày, lúc dự báo 14:45 chưa công bố. Bản này thay
giá trị ở phiên t bằng giá trị của phiên t−1 cùng mã (phiên liền trước trên lịch chung). Phiên trước không có dòng thì
giá trị 0 + mask 0 (= thiếu, như quy ước của gói). Scaler giữ nguyên: số t−1 có cùng phân phối với số t. Mọi cột khác
giữ nguyên từng byte giá trị.

python data_v4/lag_ob_v4.py <token_features_v3 dir> <out dir>    ->  <out dir>/token_features.parquet + token_spec.json
Dùng: FINSTAR_TOKENS=<out dir>/token_features.parquet (biến thể ob_lag1 trên Seperate_task/task.md)
"""
import hashlib
import json
import os
import shutil
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

LAG = {"tech": ["obi5", "szr5", "fnet5", "fown", "fown_chg20", "m_foreign"], "trade": ["foreign_net_share", "foreign_gross_share"]}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(src, out):
    spec = json.load(open(os.path.join(src, "token_spec.json"), encoding="utf-8"))
    path = os.path.join(src, "token_features.parquet")
    table = pq.read_table(path)
    t = table.to_pandas()
    date = pd.to_datetime(t["sample_id"].str[-8:], format="%Y%m%d")
    day = pd.Series(np.searchsorted(np.sort(date.unique()), date), index=t.index)  # chỉ số phiên trên lịch chung
    order = np.lexsort((day.to_numpy(), t["ticker_id"].to_numpy()))
    prev = np.full(len(t), -1)
    ticker_sorted = t["ticker_id"].to_numpy()[order]
    day_sorted = day.to_numpy()[order]
    same_ticker = ticker_sorted[1:] == ticker_sorted[:-1]
    next_session = day_sorted[1:] - day_sorted[:-1] == 1
    same = same_ticker & next_session
    prev[order[1:][same]] = order[:-1][same]  # dòng của phiên liền trước cùng mã, -1 nếu không có
    ok = prev >= 0
    stats = {}
    for g, cols in LAG.items():
        pos = []
        for c in cols:
            pos.append(spec["groups"][g]["columns"].index(c))
        V, M = np.stack(t[g]).astype(np.float32), np.stack(t[f"{g}_mask"])
        V0, M0 = V.copy(), M.copy()
        V[:, pos] = np.where(ok[:, None], V0[np.maximum(prev, 0)][:, pos], 0)
        M[:, pos] = np.where(ok[:, None], M0[np.maximum(prev, 0)][:, pos], 0)
        rest = [i for i in range(V.shape[1]) if i not in pos]
        assert (V[:, rest] == V0[:, rest]).all() and (M[:, rest] == M0[:, rest]).all(), f"{g}: cột không lùi bị đổi"
        ok_rows = np.flatnonzero(ok)
        step = max(1, ok.sum() // 500)
        i = ok_rows[::step]
        assert (V[i][:, pos] == V0[prev[i]][:, pos]).all(), f"{g}: giá trị t khác giá trị t−1"
        t[g], t[f"{g}_mask"] = list(V), list(M)
        stats[g] = {"lagged": cols, "mask_valid_before": M0[:, pos].mean(0).round(4).tolist(),
                    "mask_valid_after": M[:, pos].mean(0).round(4).tolist()}
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, "token_features.parquet")
    pq.write_table(pa.Table.from_pandas(t, preserve_index=False).cast(table.schema), dst)
    shutil.copy(os.path.join(src, "token_spec.json"), out)
    man = {"source": path, "source_sha256": sha256(path), "sha256": sha256(dst), "rows": len(t),
           "no_prev_session": int((~ok).sum()), "groups": stats}
    json.dump(man, open(os.path.join(out, "lag_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(man, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
