import psycopg2
from pathlib import Path

env_vars = {}
for line in Path(".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env_vars[k.strip()] = v.strip()

conn = psycopg2.connect(
    host=env_vars["PG_HOST"],
    port=int(env_vars.get("PG_PORT", 5432)),
    user=env_vars["PG_USER"],
    password=env_vars["PG_PASSWORD"],
    dbname=env_vars["PG_DATABASE"]
)
cur = conn.cursor()

cur.execute("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns
    WHERE table_schema = 'public' AND table_name = 'esg_metrics_yearly'
    ORDER BY ordinal_position;
""")
cols = cur.fetchall()
print("public.esg_metrics_yearly columns:")
for c in cols:
    print(f"  {c[0]:<25}: {c[1]} (nullable: {c[2]})")

cur.execute("SELECT * FROM public.esg_metrics_yearly LIMIT 5;")
sample_rows = cur.fetchall()
col_names = [desc[0] for desc in cur.description]
print(f"\nSample data from public.esg_metrics_yearly ({len(sample_rows)} rows):")
for r in sample_rows:
    row_dict = dict(zip(col_names, r))
    print(" ", row_dict)

# Check unique stocks and years currently in public.esg_metrics_yearly
cur.execute("SELECT MIN(year), MAX(year), COUNT(DISTINCT stock_id), COUNT(*) FROM public.esg_metrics_yearly;")
min_y, max_y, n_stocks, total_cnt = cur.fetchone()
print(f"\nCurrent stats: {total_cnt} rows, {n_stocks} stocks, years {min_y} - {max_y}")

conn.close()
