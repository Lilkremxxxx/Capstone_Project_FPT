"""DB copy of ready_to_train_v4_1 for 04_db_load.py (finstar_gt.train_table_v4_1).

    python 20_train_v4_1_db.py
04_db_load.pg_array turns a list or JSON text into a Postgres array, but not the nested numpy object arrays pandas
reads for ohlcv_window (60 x 5): that column is written as JSON text here. label_end_date -> date. Nothing else
changes. Output: data/train_table_v4_1_db.parquet (copy it to the minipc and load with
data/db_specs/finstar_gt_train_v4_1.json).
"""
import json
import os

import pyarrow as pa
import pyarrow.parquet as pq

from common import ROOT

SRC = os.path.join(os.path.dirname(ROOT), "New_method_training", "ready_to_train_v4_1.parquet")
DST = os.path.join(ROOT, "data", "train_table_v4_1_db.parquet")


def main():
    w = None
    for b in pq.ParquetFile(SRC).iter_batches(batch_size=5000):
        t = pa.Table.from_batches([b])
        i = t.schema.get_field_index("ohlcv_window")
        t = t.set_column(i, "ohlcv_window", pa.array([json.dumps(x) for x in t["ohlcv_window"].to_pylist()],
                                                      pa.large_string()))
        i = t.schema.get_field_index("label_end_date")
        t = t.set_column(i, "label_end_date", t["label_end_date"].cast(pa.date32()))
        w = w or pq.ParquetWriter(DST, t.schema)
        w.write_table(t)
    w.close()
    print(DST, pq.ParquetFile(DST).metadata.num_rows, "rows")


if __name__ == "__main__":
    main()
