"""Đặc trưng lịch sự kiện doanh nghiệp (NHAT_KY_LAPTOP.md §11) từ Seperate_task/data/vci_events/events.parquet.

Sự kiện có GDKHQ: cổ tức tiền (DIV), cổ tức bằng CP / CP thưởng, quyền mua (ISS). Biết ở phiên t khi publicDate < ngày t.
  ev.sess_to_ex       số phiên tới GDKHQ gần nhất đã biết (1–10), ngoài ra NaN
  ev.in5              cờ GDKHQ trong 1–5 phiên tới (nằm trong cửa sổ nhãn)
  ev.cash_yield5      tổng tiền/CP chia close t, sự kiện tiền có GDKHQ trong 1–5 phiên tới
  ev.stock_ratio5     tổng tỷ lệ cổ tức CP + thưởng trong 1–5 phiên tới
  ev.rights_ratio5    tổng tỷ lệ quyền mua trong 1–5 phiên tới
  ev.sess_since_ex    số phiên từ GDKHQ gần nhất đã qua (0–10), ngoài ra NaN
  ev.stock_ratio_last tỷ lệ CP + thưởng của các sự kiện ở đúng phiên GDKHQ đó

python ev_features.py   ->  kiểm PIT + in độ phủ
"""
from pathlib import Path

import numpy as np
import pandas as pd

EVENTS = Path(__file__).resolve().parent.parent / "data/vci_events/events.parquet"
AHEAD, BACK = 10, 10


def load_events():
    ev = pd.read_parquet(EVENTS)
    for c in ("publicDate", "exrightDate"):
        ev[c] = pd.to_datetime(ev[c].str[:10])
    t = ev["eventTitleVi"]
    ev["kind"] = np.select([ev["eventCode"] == "DIV", t.str.contains("Cổ tức bằng Cổ phiếu|Cổ phiếu thưởng"),
                            t.str.contains("Quyền mua")], ["cash", "stock", "rights"], "other")
    ev = ev[(ev["kind"] != "other") & ev["exrightDate"].notna()]
    ev = ev.drop_duplicates(["ticker", "kind", "exrightDate", "exerciseRatio", "valuePerShare"])
    return ev[["ticker", "kind", "publicDate", "exrightDate", "exerciseRatio", "valuePerShare"]].reset_index(drop=True)


def ev_block(raw, ev):
    """raw: ticker, date, raw_close (mọi dòng không test, index = dòng meta). Trả DataFrame ev.* cùng index."""
    cal = np.sort(raw["date"].unique())
    i_t = np.searchsorted(cal, raw["date"].to_numpy())
    ev = ev.assign(k=np.searchsorted(cal, ev["exrightDate"].to_numpy()),            # phiên đầu tiên >= ngày GDKHQ
                   pub=np.searchsorted(cal, ev["publicDate"].to_numpy()))          # phiên đầu tiên >= publicDate
    n = len(raw)
    out = {}
    for c in ("ev.sess_to_ex", "ev.sess_since_ex", "ev.stock_ratio_last"):
        out[c] = np.full(n, np.nan)
    for c in ("ev.in5", "ev.cash_yield5", "ev.stock_ratio5", "ev.rights_ratio5"):
        out[c] = np.zeros(n)
    close = raw["raw_close"].to_numpy()
    rows = pd.Series(np.arange(n)).groupby(raw["ticker"].to_numpy()).apply(np.asarray).to_dict()
    for tk, g in ev.groupby("ticker"):
        if tk not in rows:
            continue
        r = rows[tk]
        it = i_t[r]
        for e in g.itertuples():
            gap = e.k - it
            known = it > e.pub                     # publicDate < ngày t  <=>  phiên t sau phiên chứa publicDate
            if pd.Timestamp(cal[min(e.pub, len(cal) - 1)]) > e.publicDate:  # publicDate rơi vào ngày nghỉ
                known = it >= e.pub
            ahead = known & (gap >= 1) & (gap <= AHEAD)
            sel = r[ahead]
            cur = out["ev.sess_to_ex"][sel]
            out["ev.sess_to_ex"][sel] = np.fmin(cur, gap[ahead])
            win = known & (gap >= 1) & (gap <= 5)
            w = r[win]
            out["ev.in5"][w] = 1
            if e.kind == "cash" and pd.notna(e.valuePerShare):
                out["ev.cash_yield5"][w] += e.valuePerShare / close[w]
            elif e.kind == "stock":
                out["ev.stock_ratio5"][w] += e.exerciseRatio or 0
            elif e.kind == "rights":
                out["ev.rights_ratio5"][w] += e.exerciseRatio or 0
            past = known & (gap <= 0) & (-gap <= BACK)  # GDKHQ đã qua (gồm phiên t)
            p = r[past]
            out["ev.sess_since_ex"][p] = np.fmin(out["ev.sess_since_ex"][p], -gap[past])
        # tỷ lệ CP + thưởng của mọi sự kiện đã biết ở đúng phiên GDKHQ gần nhất đã qua
        has = ~np.isnan(out["ev.sess_since_ex"][r])
        since_ex = np.nan_to_num(out["ev.sess_since_ex"][r]).astype(int)
        last_k = it - since_ex
        ratio = np.zeros(len(r))
        for e in g[g["kind"] == "stock"].itertuples():
            last_session = len(cal) - 1
            pub_day = pd.Timestamp(cal[min(e.pub, last_session)])
            if pub_day <= e.publicDate:
                known = (it > e.pub)
            else:
                known = (it >= e.pub)
            ratio += np.where(known & has & (last_k == e.k), e.exerciseRatio or 0, 0)
        out["ev.stock_ratio_last"][r] = np.where(has, ratio, np.nan)
    return pd.DataFrame(out, index=raw.index)


def pit_check(raw, ev, n_dates=6, seed=0):
    """Bỏ mọi sự kiện có publicDate >= D, tính lại: phần 'phía trước' ở ngày D phải không đổi."""
    full = ev_block(raw, ev)
    days = np.sort(raw["date"].unique())
    for D in np.random.default_rng(seed).choice(days[20:], n_dates, replace=False):
        part = ev_block(raw, ev[ev["publicDate"] < D])
        at = (raw["date"] == D).to_numpy()
        a, b = part[at].to_numpy(), full[at].to_numpy()
        assert np.allclose(a, b, equal_nan=True), f"PIT lỗi ở {pd.Timestamp(D).date()}"
    print(f"PIT ok ({n_dates} ngày)")
    return full


if __name__ == "__main__":
    import run_xs as R
    meta, X, raw, sector, src = R.load_all("ob_lag1")
    ev = load_events()
    F = pit_check(raw, ev)
    print(ev.kind.value_counts().to_dict())
    print("độ phủ:", {c: round(float((F[c].fillna(0) != 0).mean()), 4) for c in F})
