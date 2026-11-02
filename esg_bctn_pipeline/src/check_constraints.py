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

# Check constraints on public.esg_metrics_yearly
cur.execute("""
    SELECT tc.constraint_name, tc.constraint_type, kcu.column_name,
           ccu.table_name AS foreign_table_name,
           ccu.column_name AS foreign_column_name 
    FROM information_schema.table_constraints AS tc 
    JOIN information_schema.key_column_usage AS kcu
      ON tc.constraint_name = kcu.constraint_name
      AND tc.table_schema = kcu.table_schema
    LEFT JOIN information_schema.constraint_column_usage AS ccu
      ON ccu.constraint_name = tc.constraint_name
      AND ccu.table_schema = tc.table_schema
    WHERE tc.table_schema = 'public' AND tc.table_name = 'esg_metrics_yearly';
""")
constraints = cur.fetchall()
print("Constraints on public.esg_metrics_yearly:")
for c in constraints:
    print(" ", c)

# Check all tables in finstar schema
cur.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'finstar';
""")
print("\nTables in finstar schema:")
for t in cur.fetchall():
    print(" ", t[0])

conn.close()
