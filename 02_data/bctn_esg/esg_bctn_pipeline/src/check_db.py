import os
import json
import psycopg2
from pathlib import Path

env_path = Path(".env")
env_vars = {}
for line in env_path.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env_vars[k.strip()] = v.strip()

host = env_vars.get("PG_HOST")
port = env_vars.get("PG_PORT", "5432")
user = env_vars.get("PG_USER")
password = env_vars.get("PG_PASSWORD")
dbname = env_vars.get("PG_DATABASE")

print(f"Connecting to {user}@{host}:{port}/{dbname}...")

try:
    conn = psycopg2.connect(
        host=host,
        port=int(port),
        user=user,
        password=password,
        dbname=dbname,
        connect_timeout=10
    )
    print("Connection successful!")
    cur = conn.cursor()
    cur.execute("""
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema NOT IN ('information_schema', 'pg_catalog')
        ORDER BY table_schema, table_name;
    """)
    tables = cur.fetchall()
    print(f"\nExisting tables in database ({len(tables)}):")
    for schema, tname in tables:
        cur.execute(f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = %s AND table_name = %s
            ORDER BY ordinal_position;
        """, (schema, tname))
        cols = cur.fetchall()
        cur.execute(f"SELECT COUNT(*) FROM \"{schema}\".\"{tname}\";")
        cnt = cur.fetchone()[0]
        col_str = ", ".join(f"{c[0]} ({c[1]})" for c in cols[:6])
        if len(cols) > 6:
            col_str += f"... (+{len(cols)-6} cols)"
        print(f"  - {schema}.{tname} [{cnt} rows]: {col_str}")

    conn.close()
except Exception as e:
    print("Database error:", e)
