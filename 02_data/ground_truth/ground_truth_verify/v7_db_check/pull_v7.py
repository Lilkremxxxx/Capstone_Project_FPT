# Pull finstar_gt.ground_truth_v7 (read-only) into a local parquet; jsonb kept as its text.
import time, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from db import conn
OUT = "db_ground_truth_v7.parquet"
t0, w, n = time.time(), None, 0
with conn() as c:
    cur = c.cursor(name="v7")
    cur.itersize = 5000
    cur.execute("""select sample_id, ticker, date, split, label_direction, explanation_vi, explanation_source, audit_ok,
        audit_failed, n_words, nguoc_kich_ban, kich_ban, l2_input_json::text l2_input_json, l2_raw_vi,
        selected_facts_json::text selected_facts_json, lenses, has_counter, n_selected,
        gt_ohlcv_vi, n_facts_ohlcv, gt_market_vi, n_facts_market, gt_news_vi, n_facts_news, gt_bctc_vi, n_facts_bctc,
        gt_sector_vi, n_facts_sector, gt_esg_vi, n_facts_esg, gt_memory_vi, n_facts_memory, facts_all_json::text facts_all_json
        from finstar_gt.ground_truth_v7 order by sample_id""")
    cols = None
    while True:
        rows = cur.fetchmany(5000)
        if not rows: break
        cols = cols or [d[0] for d in cur.description]
        t = pa.Table.from_pandas(pd.DataFrame(rows, columns=cols), preserve_index=False)
        w = w or pq.ParquetWriter(OUT, t.schema)
        w.write_table(t.cast(w.schema)); n += len(rows)
        print(n, round(time.time() - t0), flush=True)
w.close(); print("done", n)
