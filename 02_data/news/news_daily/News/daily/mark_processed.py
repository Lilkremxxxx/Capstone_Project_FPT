"""Minipc, after stage B ran on PC1: article ids on stdin -> stage_status llm_done becomes processed in state/stage.parquet.

If this step fails, the rows stay llm_done and PC1 processes them again next run; the DB upserts by article_id.
Pandas only (no coerce): this venv must not depend on stage A's schema code to flip one column.
"""
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import portable_lock  # noqa: E402

STATE = Path(os.environ.get("NEWS_DAILY_STATE", HERE / "state"))


def main():
    ids = {int(x) for x in sys.stdin.read().split()}
    with open(STATE / "stage_a.lock", "a") as fh:  # same lock as stage A: never between its read and its write
        portable_lock.lock(fh)
        df = pd.read_parquet(STATE / "stage.parquet")
        m = df["article_id"].isin(ids) & (df["stage_status"] == "llm_done")
        df.loc[m, "stage_status"] = "processed"
        tmp = STATE / "stage.parquet.tmp"
        df.to_parquet(tmp, index=False)
        tmp.replace(STATE / "stage.parquet")
        portable_lock.unlock(fh)
    print(f"marked {int(m.sum())} rows processed")


if __name__ == "__main__":
    main()
