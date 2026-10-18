# Read-only DB helper: python db.py "<sql>"  (loads creds from BCTC_Crawler/.env, never prints them)
import sys, psycopg2, json
env = {}
for l in open(r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\.env", encoding="utf-8"):
    l = l.strip()
    if l and not l.startswith("#") and "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
def conn():
    c = psycopg2.connect(host=env["PG_HOST"], port=env["PG_PORT"], user=env["PG_USER"], password=env["PG_PASSWORD"], dbname=env["PG_DATABASE"], connect_timeout=15, options="-c default_transaction_read_only=on")
    c.set_session(readonly=True); return c
if __name__ == "__main__":
    with conn() as c, c.cursor() as cur:
        for q in sys.argv[1:]:
            cur.execute(q); cols = [d[0] for d in cur.description]
            print(" | ".join(cols))
            for r in cur.fetchall(): print(" | ".join(str(x)[:300] for x in r))
            print("---")
