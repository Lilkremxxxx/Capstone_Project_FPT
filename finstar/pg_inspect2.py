from pg_common import connect

con = connect(readonly=True); cur = con.cursor()
for t in ["stock_ohlc", "stock_prices_vnstock", "stocks", "macro_indicators", "vnindex_ohlc"]:
    cur.execute("select column_name,data_type from information_schema.columns where table_name=%s order by ordinal_position", (t,))
    print("##", t, [f"{c}:{d}" for c, d in cur.fetchall()])
    cur.execute("select indexname from pg_indexes where tablename=%s", (t,)); print("   idx:", [r[0] for r in cur.fetchall()])
