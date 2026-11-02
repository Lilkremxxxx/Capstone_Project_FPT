"""Chẩn đoán: vì sao volume/open/shares_outstanding của Vietcap và SSI lệch nhau. Chỉ đọc cache thô.
python diag_volume.py   -> in bảng + ghi data/diag_volume.json"""
import glob, json, os
import numpy as np
import pandas as pd
from pipeline import io as pio

cfg = pio.load_config()
vc = pd.concat([pd.read_csv(p) for p in glob.glob(os.path.join(pio.path(cfg, "raw_vietcap"), "*.csv")) if os.path.getsize(p) > 5])
ss = pd.concat([pd.read_csv(p) for p in glob.glob(os.path.join(pio.path(cfg, "raw_ssi"), "*.csv")) if os.path.getsize(p) > 5])
vc["d"] = pd.to_datetime(vc["tradingDate"]); ss["d"] = pd.to_datetime(ss["tradingDate"], format="%d/%m/%Y")
vc = vc.rename(columns={"ticker": "s"}); ss = ss.rename(columns={"symbol": "s"})
m = vc.merge(ss, on=["s", "d"], suffixes=("_v", "_s"))
out = {"n_pairs": int(len(m)), "ssi_cols": sorted(ss.columns.tolist()), "vc_cols": sorted(vc.columns.tolist())}

# Các ứng viên định nghĩa volume
V = m["totalMatchVolume"]; S = m["totalMatchVol"]
cands = {
    "vc.match vs ssi.match": (V, S),
    "vc.total(match+deal) vs ssi.match": (m.get("totalVolume"), S),
    "vc.match vs ssi.match+deal": (V, S + m.get("totalDealVol", 0)),
    "vc.total vs ssi.match+deal": (m.get("totalVolume"), S + m.get("totalDealVol", 0)),
}
out["volume_match_rate"] = {}
for k, (a, b) in cands.items():
    if a is None: continue
    ok = np.isclose(a, b, rtol=1e-6, atol=0.5)
    out["volume_match_rate"][k] = round(float(ok.mean()), 4)
# lệch volume: tỷ lệ
r = (S / V).replace([np.inf, -np.inf], np.nan).dropna()
out["ssi_over_vc_ratio_quantiles"] = {str(q): round(float(r.quantile(q)), 4) for q in (.01, .05, .25, .5, .75, .95, .99)}
# lệch theo năm
m["yr"] = m["d"].dt.year
out["match_by_year"] = {int(y): round(float(np.isclose(g["totalMatchVolume"], g["totalMatchVol"], rtol=1e-6, atol=.5).mean()), 4) for y, g in m.groupby("yr")}
# phần lệch có phải bội số 100 / <100 (lô lẻ)?
diff = (V - S).abs()
out["abs_diff_volume_share_multiple_of_100"] = round(float((diff[diff > 0] % 100 == 0).mean()), 4)
out["abs_diff_volume_median"] = float(diff[diff > 0].median())
# open
o = ~np.isclose(m["openPrice"], m["openRaw"], atol=.5)
out["open_mismatch_n"] = int(o.sum())
mm = m[o]
out["open_mismatch_vc_open_equals_ssi_ref"] = round(float(np.isclose(mm["openPrice"], mm["refPrice"], atol=.5).mean()), 4) if len(mm) else None
out["open_mismatch_ssi_open_equals_ssi_ref"] = round(float(np.isclose(mm["openRaw"], mm["refPrice"], atol=.5).mean()), 4) if len(mm) else None
out["open_mismatch_by_year"] = {int(y): int(c) for y, c in mm["yr"].value_counts().sort_index().items()}
# shares_outstanding có đổi theo thời gian không (nhìn trước tương lai?)
sh = vc.sort_values(["s", "d"]).groupby("s")["totalShares"]
out["shares_n_changes_per_stock_median"] = float(sh.apply(lambda x: (x.diff().fillna(0) != 0).sum()).median())
out["shares_stocks_constant_whole_history"] = int((sh.nunique() == 1).sum())
out["shares_stocks_total"] = int(sh.ngroups)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open("data/diag_volume.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
