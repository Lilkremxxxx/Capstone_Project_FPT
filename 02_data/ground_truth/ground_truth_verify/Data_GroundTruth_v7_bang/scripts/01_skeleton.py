"""Skeleton for v6 = the 79,676 samples of v5 (labels, splits, model inputs kept as is).

Adds raw (unadjusted) session prices from ohlcv_daily, because v5 `close` is a
third-party back-adjusted price that leaks later corporate actions into the text.
Output: data/work/skeleton.parquet
"""
import os

import pandas as pd

from common import WORK, snap

V5_KEEP = ["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d", "forward_return_5d",
           "prediction_at", "ohlcv_window", "tabular_feature_vector", "tabular_mask_vector", "macro_tabular",
           "bctc_filing_id", "bctc_version_id", "bctc_published_at", "bctc_available_at", "bctc_published_precision",
           "bctc_publication_status", "bctc_pdf_sha256", "bctc_payload_sha256", "bctc_age_days",
           "text_prompt_prefix", "ground_truth_explanation", "close"]
RAW = ["open", "high", "low", "close", "ref_price", "volume", "matched_value", "flag_no_trade",
       "foreign_buy_val", "foreign_sell_val"]


def main():
    v5 = snap("BCTC_train_ready_v5", V5_KEEP).rename(columns={
        "text_prompt_prefix": "v5_text_prompt_prefix", "ground_truth_explanation": "v5_ground_truth_explanation",
        "close": "v5_close_backadj_k"})
    v5["date"] = pd.to_datetime(v5["date"])
    o = snap("ohlcv_daily", ["stock_id", "date"] + RAW).rename(columns={"stock_id": "ticker"})
    o["date"] = pd.to_datetime(o["date"])
    o = o.rename(columns={c: f"raw_{c}" for c in RAW})
    sk = v5.merge(o, on=["ticker", "date"], how="left", validate="one_to_one")
    assert len(sk) == len(v5) and sk["raw_close"].notna().all(), "every v5 sample must have a raw OHLCV row"
    assert sk["sample_id"].is_unique
    sk["prediction_at"] = pd.to_datetime(sk["prediction_at"], utc=True)
    os.makedirs(WORK, exist_ok=True)
    sk.to_parquet(os.path.join(WORK, "skeleton.parquet"), index=False)
    print(len(sk), "samples;", sk["raw_flag_no_trade"].sum(), "no-trade sessions;",
          sk["prediction_at"].dt.tz_convert("Asia/Ho_Chi_Minh").dt.strftime("%H:%M").value_counts().to_dict())


if __name__ == "__main__":
    main()
