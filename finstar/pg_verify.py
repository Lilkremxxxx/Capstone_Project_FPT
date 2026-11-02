import sqlite3
import sys

from pg_common import EXPORT, connect

con = connect(readonly=True); cur = con.cursor(); lite = sqlite3.connect(EXPORT / "finstar.sqlite")
def q(sql): cur.execute(sql); return cur.fetchall()
for t in ["dim_stock","ohlcv_daily","features_daily","features_explain","labels","annual_summary","macro_daily","macro_events","macro_series"]:
    a = q(f"select count(*) from finstar.{t}")[0][0]; b = lite.execute(f"select count(*) from {t}").fetchone()[0]
    print(f"{t:17s} pg={a:>7,} sqlite={b:>7,} {'OK' if a==b else 'LỆCH'}")
    if a != b:
        sys.exit(1)  # daily.py dừng: không báo thành công khi số dòng lệch
print("FK:", q("select conname from pg_constraint where connamespace='finstar'::regnamespace and contype='f'"))
print("no_trade có giá:", q("select count(*) from finstar.ohlcv_daily where flag_no_trade=1 and close is not null")[0][0])
print("labels mồ côi:", q("select count(*) from finstar.labels l left join finstar.ohlcv_daily o using(stock_id,date) where o.stock_id is null")[0][0])
print("khoảng ngày:", q("select min(date),max(date) from finstar.ohlcv_daily")[0])
# so tổng checksum vài cột giữa pg và sqlite
for col in ["close","volume","market_cap","return"]:
    p = q(f"select round(sum({col})::numeric,2) from finstar.ohlcv_daily")[0][0]; s = lite.execute(f"select round(sum({col}),2) from ohlcv_daily").fetchone()[0]
    print(f"sum({col}) pg={p} sqlite={s}", "OK" if abs(float(p)-s)<=1e-6*abs(s)+0.05 else "LỆCH")
# bảng public.* cũ (nếu còn trên database): chỉ báo cáo số dòng, không bắt buộc tồn tại
for t in ["stock_ohlc", "vnindex_ohlc", "macro_indicators"]:
    if q(f"select to_regclass('public.{t}') is not null")[0][0]:
        print(f"public.{t}:", q(f"select count(*) from public.{t}")[0][0])
