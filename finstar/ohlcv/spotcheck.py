"""Kiểm tra mẫu với số liệu sàn.
  python spotcheck.py make      -> tạo data/spotcheck_template.csv (cột *_exch để trống, bạn điền từ hsx.vn / hnx.vn)
  python spotcheck.py report    -> đọc data/spotcheck_filled.csv, in tỷ lệ khớp theo nhóm mẫu và theo trường
Các nhóm mẫu: dòng nghi ngờ (ngày band tính lại, mở cửa lệch, close lệch, ref sửa, ITA, ngoại bất đồng, chuyển sàn)
và nhóm đối chứng (ngẫu nhiên bình thường, seed cố định)."""
import sys
import numpy as np
import pandas as pd

SRC = "data/ohlcv_vn_2020_now_final.csv"
FIELDS = ["open", "high", "low", "close", "ref_price", "ceiling_price", "floor_price", "volume", "foreign_buy_vol", "foreign_sell_vol"]
TOL = {"volume": 0.005}  # volume cho phép lệch 0,5% (lô lẻ); các trường giá phải khớp tuyệt đối

def make():
    df = pd.read_csv(SRC, sep=";", encoding="utf-8-sig")
    df = df[df.exchange_current.eq("HOSE") | df.board_inferred.eq("HOSE")]  # sàn đang đọc được
    t = df[df.flag_no_trade == 0]
    rng = np.random.default_rng(20241008)
    pick = []
    def add(mask, n, grp):
        s = t[mask]
        if len(s): pick.append(s.sample(min(n, len(s)), random_state=int(rng.integers(1e9))).assign(nhom=grp))
    add(t.flag_band_computed == 1, 5, "band_tinh_lai")
    add(t.flag_ref_fixed == 1, 4, "ref_sua")
    add(t.flag_px_disagree == 1, 8, "gia_2_nguon_lech")
    add((t.flag_foreign_disagree == 1), 6, "ngoai_bat_dong")
    add(t.Ngay.eq("2021-04-12"), 3, "ngay_12_04_2021")
    add(t.stock_id.eq("ITA"), 3, "ITA")
    add(t.flag_no_trade == 0, 20, "doi_chung")
    nt = df[df.flag_no_trade == 1]
    if len(nt): pick.append(nt.sample(min(4, len(nt)), random_state=1).assign(nhom="phien_khong_GD"))
    s = pd.concat(pick).drop_duplicates(["stock_id", "Ngay"])
    out = s[["nhom", "stock_id", "Ngay"] + FIELDS].copy()
    for f in FIELDS: out[f + "_exch"] = ""
    out["ghi_chu"] = ""
    out.sort_values(["nhom", "stock_id", "Ngay"]).to_csv("data/spotcheck_template.csv", index=False, encoding="utf-8-sig")
    print(len(out), "dòng ->", "data/spotcheck_template.csv"); print(out.nhom.value_counts().to_string())

def report():
    d = pd.read_csv("data/spotcheck_filled.csv", encoding="utf-8-sig")
    rows = []
    for f in FIELDS:
        e = pd.to_numeric(d[f + "_exch"], errors="coerce"); v = d[f]
        ok = (e - v).abs() <= TOL.get(f, 0) * v.abs() + 1e-9
        r = pd.DataFrame({"nhom": d.nhom, "field": f, "ok": ok, "has": e.notna()}); rows.append(r[r.has])
    r = pd.concat(rows)
    print("Theo trường:\n", r.groupby("field").ok.agg(["mean", "size"]).round(4).to_string())
    print("\nTheo nhóm:\n", r.groupby("nhom").ok.agg(["mean", "size"]).round(4).to_string())
    bad = d.loc[[i for i in d.index if any(pd.notna(pd.to_numeric(d.at[i, f+"_exch"], errors="coerce")) and abs(pd.to_numeric(d.at[i, f+"_exch"]) - d.at[i, f]) > TOL.get(f,0)*abs(d.at[i, f]) + 1e-9 for f in FIELDS)]]
    print("\nDòng có ô lệch:", len(bad)); print(bad[["nhom", "stock_id", "Ngay"]].to_string(index=False))

if __name__ == "__main__":
    {"make": make, "report": report}[sys.argv[1]]()
