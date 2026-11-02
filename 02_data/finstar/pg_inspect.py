from pg_common import connect

con = connect(readonly=True)
cur = con.cursor()
cur.execute("select version(), current_user, current_database()"); print(cur.fetchone())
cur.execute("select has_database_privilege(current_database(),'CREATE'), has_schema_privilege('public','CREATE')"); print("quyền CREATE db/public:", cur.fetchone())
cur.execute("select table_schema, table_name, table_type from information_schema.tables where table_schema not in ('pg_catalog','information_schema') order by 1,2")
rows = cur.fetchall(); print(len(rows), "bảng/view:")
for s, t, ty in rows:
    cur.execute(f'select count(*) from "{s}"."{t}"'); print(f"  {s}.{t} ({ty}) {cur.fetchone()[0]:,} dòng")
cur.execute("select nspname from pg_namespace where nspname not like 'pg_%' and nspname<>'information_schema'"); print("schemas:", [r[0] for r in cur.fetchall()])
