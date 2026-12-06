"""Extended skeleton: the 79,676 rows the GT v8-v12 facts were built on + one row per (ticker, session) after 16/09/2026.

    GT_SNAPSHOT=snapshot_ext GT_WORK=work_ext python extend_skeleton.py --until 2026-10-26

Base rows: Data_GroundTruth/data/work_news_v2_3/skeleton.parquet, unchanged (v3 labels: the layer-1 facts of GT v8-v12
were computed on it; labels v4 only changed the scenario, 18_labels_v4_work.py).
New rows, every snapshot_ext session in (16/09/2026, until], for the 47 tickers whose base rows reach 16/09 (ITA stops
2024-09-18 in the base and stays out):
  sample_id TICKER_YYYYMMDD, split "live", prediction_at = session 14:45 Asia/Ho_Chi_Minh, label_direction NaN
  excess_return_5d / forward_return_5d   from finstar.labels when label_end_date <= until (fwd_ret_5d * 100, excess =
                                         minus the median of all tickers that day, the v5 definition; matches base rows
                                         to 0.02 pp median), else NaN. They feed only the past-precedent facts, which
                                         use an event at e from session e+6 on (common.LABEL_KNOWN_AFTER).
  bctc_* + v5_text_prompt_prefix + v5_ground_truth_explanation   carried from the ticker's last base row (BCTC v5 has
                                         no filing after 16/09/2026); bctc_age_days recomputed for the session
  raw_*                                  snapshot_ext ohlcv_daily of the session
  model arrays None, v5_close_backadj_k NaN.
"""
import argparse
import os
import re

import numpy as np
import pandas as pd

from common import WORK, snap
from extend_snapshot import q

BASE = os.path.expanduser("~/FPT_Capstone/Data_Folder/Data_GroundTruth/data/work_news_v2_3/skeleton.parquet")
RAW = ["open", "high", "low", "close", "ref_price", "volume", "matched_value", "flag_no_trade",
       "foreign_buy_val", "foreign_sell_val"]
CARRY = ["bctc_filing_id", "bctc_version_id", "bctc_published_at", "bctc_available_at", "bctc_published_precision",
         "bctc_publication_status", "bctc_pdf_sha256", "bctc_payload_sha256", "v5_text_prompt_prefix",
         "v5_ground_truth_explanation"]


def age_days(pred_at, avail):
    return np.floor((pred_at - avail) / pd.Timedelta(days=1))


PILLAR2 = re.compile(r"2\. NỀN TẢNG KINH DOANH & KẾT QUẢ TÀI CHÍNH:.*?(?=\n\n3\. )", re.S)


def apply_live_filings(new, filings, sessions):
    """Per live row, use the newest filing with available_at <= prediction_at that is newer than the carried one.
    available_at = first session (of the whole ohlcv calendar) strictly after published_date, 14:45
    (point_in_time.available_at, precision 'date').
    Replaces the 'BCTC ...' prompt line and the pillar-2 block; MD&A is absent (numbers only, like the 69 v5 filings without it)."""
    days = sorted(pd.Timestamp(d).date() for d in sessions)
    avail = {}
    for r in filings.itertuples():
        pub = pd.Timestamp(r.published_date).date()
        nxt = next((d for d in days if d > pub), None)
        if nxt:
            avail[r.filing_id] = pd.Timestamp(f"{nxt} 14:45", tz="Asia/Ho_Chi_Minh").tz_convert("UTC")
    def pidx(fid):  # "ACB_Q2_2026" -> 2026 * 4 + 2
        _, q, y = fid.split("_")
        return int(y) * 4 + int(q[1])

    f = filings[filings.filing_id.isin(avail)].assign(available_at=lambda d: d.filing_id.map(avail), pidx=lambda d: d.filing_id.map(pidx))
    f = f.sort_values(["available_at", "pidx"])
    new = new.copy()
    cur = new["bctc_filing_id"].map(pidx)  # period of the filing each row currently shows
    n = 0
    for r in f.itertuples():
        m = (new["ticker"] == r.ticker) & (new["prediction_at"] >= r.available_at) & (cur < r.pidx)
        if not m.any():
            continue
        n += int(m.sum())
        cur[m] = r.pidx
        new.loc[m, "v5_text_prompt_prefix"] = new.loc[m, "v5_text_prompt_prefix"].map(
            lambda p: "\n".join(r.bctc_line if ln.startswith("BCTC ") else ln for ln in p.split("\n")))
        new.loc[m, "v5_ground_truth_explanation"] = new.loc[m, "v5_ground_truth_explanation"].map(
            lambda e: PILLAR2.sub(lambda _: r.pillar2, e, count=1))
        new.loc[m, ["bctc_filing_id", "bctc_version_id", "bctc_published_at", "bctc_available_at", "bctc_published_precision",
                    "bctc_publication_status", "bctc_pdf_sha256", "bctc_payload_sha256"]] = [
            r.filing_id, r.payload_sha256, pd.Timestamp(f"{r.published_date} 17:00", tz="UTC"), r.available_at,
            r.published_precision, r.publication_status, None, r.payload_sha256]
    done = new["bctc_filing_id"].isin(f.filing_id)
    # the prompt line and the pillar must name the filing the metadata points to
    assert new.loc[done].apply(lambda x: f"[SRC: BCTC_{x.bctc_filing_id.split('_', 1)[1]}]" in x.v5_text_prompt_prefix
                               and f"[SRC: BCTC_{x.bctc_filing_id.split('_', 1)[1]}]" in x.v5_ground_truth_explanation, axis=1).all()
    assert (new["bctc_available_at"] <= new["prediction_at"]).all()
    print(f"BCTC_LIVE: {n} live rows moved to a newer filing; {int(done.sum())} rows now on {int(f.filing_id.isin(new.bctc_filing_id).sum())} live filings")
    return new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", required=True)
    until = pd.Timestamp(ap.parse_args().until)
    sk = pd.read_parquet(BASE)
    h = sk["bctc_available_at"].notna()
    assert (age_days(sk.loc[h, "prediction_at"], sk.loc[h, "bctc_available_at"]) == sk.loc[h, "bctc_age_days"]).all()
    last_day = sk["date"].max()
    last = sk.sort_values("date").groupby("ticker").tail(1)
    last = last[last["date"] == last_day].set_index("ticker")

    o = snap("ohlcv_daily", ["stock_id", "date"] + RAW).rename(columns={"stock_id": "ticker"})
    o["date"] = pd.to_datetime(o["date"])
    sessions = sorted(d for d in o["date"].unique() if last_day < d <= until)
    assert sessions and sessions[-1] == until, f"no ohlcv_daily row for {until:%Y-%m-%d} in snapshot_ext"
    new = pd.DataFrame([(t, d) for d in sessions for t in last.index], columns=["ticker", "date"])
    new["sample_id"] = new["ticker"] + "_" + new["date"].dt.strftime("%Y%m%d")
    new["split"] = "live"
    new["label_direction"] = np.nan
    new["prediction_at"] = (new["date"] + pd.Timedelta(hours=14, minutes=45)).dt.tz_localize("Asia/Ho_Chi_Minh").dt.tz_convert("UTC")
    for c in CARRY:
        new[c] = new["ticker"].map(last[c])
    if os.environ.get("BCTC_LIVE"):  # newer Vietcap-only filings (11_bctc_live_filings.py); off by default, PROTOCOL §8
        new = apply_live_filings(new, pd.read_parquet(os.environ["BCTC_LIVE"]), o["date"].unique())
    new["bctc_age_days"] = age_days(new["prediction_at"], new["bctc_available_at"])

    lab = q("select stock_id, date, fwd_ret_5d, label_end_date from finstar.labels where date > '2026-01-01'")
    lab["date"], lab["fwd_ret_5d"] = pd.to_datetime(lab["date"]), lab["fwd_ret_5d"].astype(float)
    lab["excess"] = (lab["fwd_ret_5d"] - lab.groupby("date")["fwd_ret_5d"].transform("median")) * 100
    lab = lab[pd.to_datetime(lab["label_end_date"]) <= until].rename(columns={"stock_id": "ticker"})
    new = new.merge(lab[["ticker", "date", "excess", "fwd_ret_5d"]], on=["ticker", "date"], how="left")
    new["excess_return_5d"], new["forward_return_5d"] = new.pop("excess"), new.pop("fwd_ret_5d") * 100

    raw = o.rename(columns={c: f"raw_{c}" for c in RAW})
    new = new.merge(raw, on=["ticker", "date"], how="left", validate="one_to_one")
    assert new["raw_close"].notna().all(), "every live sample must have a raw OHLCV row"
    for c in sk.columns:
        if c not in new:
            new[c] = None if sk[c].dtype == object else np.nan
    out = pd.concat([sk, new[sk.columns]], ignore_index=True)
    assert out["sample_id"].is_unique and out.iloc[:len(sk)]["sample_id"].equals(sk["sample_id"])
    os.makedirs(WORK, exist_ok=True)
    out.to_parquet(os.path.join(WORK, "skeleton.parquet"), index=False)
    print(len(sk), "base +", len(new), "live rows (", len(last), "tickers x", len(sessions), "sessions",
          f"{sessions[0]:%Y-%m-%d}..{sessions[-1]:%Y-%m-%d}); labels known:", int(new["excess_return_5d"].notna().sum()))


if __name__ == "__main__":
    main()
