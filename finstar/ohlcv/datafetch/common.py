"""HTTP, danh sách mã, khoảng ngày."""
import os
import random
import time
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import requests

from pipeline import io as pio

VN_TZ = timezone(timedelta(hours=7))


def last_completed_session(cfg, now=None):
    """Ngày của phiên đã chốt gần nhất (giờ VN). Trước giờ chốt thì lùi một ngày, để không lưu
    số liệu tạm của phiên đang chạy (khối lượng, khối ngoại chưa ổn định)."""
    now = now or datetime.now(VN_TZ)
    d = now.date()
    if now.hour < cfg["fetch"]["session_cutoff_hour"]:
        d -= timedelta(days=1)
    return d


def date_range(cfg):
    f = cfg["fetch"]
    start = pd.Timestamp(f["start"]).date()
    end = pd.Timestamp(f["end"]).date() if f["end"] else last_completed_session(cfg)
    return start, end


def session(cfg, source):
    h = cfg["fetch"]["http"]
    src = cfg["fetch"][source]
    s = requests.Session()
    s.headers.update({"User-Agent": h["user_agent"], "Origin": src["origin"], "Referer": src["referer"],
                      "Accept": "application/json"})
    return s


def get_response(sess, url, params, cfg):
    """GET có thử lại cho lỗi mạng, timeout, 5xx và JSON hỏng (lùi theo cấp số nhân).
    403/429 ném PermissionError NGAY, không thử lại (tiếp tục gọi là làm nặng thêm việc bị chặn).
    Trả về Response, hoặc None nếu mã không tồn tại (400/404)."""
    h = cfg["fetch"]["http"]
    err = None
    for attempt in range(h["retries"]):
        try:
            r = sess.get(url, params=params, timeout=h["timeout"])
            if r.status_code in (403, 429):
                raise PermissionError(f"HTTP {r.status_code} tại {r.url}")
            if r.status_code in (400, 404):
                return None
            if r.status_code == 200:
                r.json()  # JSON hỏng thì thử lại
                return r
            err = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            err = repr(e)
        except ValueError as e:
            err = f"JSON hỏng: {e!r}"
        time.sleep(min(2 ** attempt, 60) + random.random())
    raise RuntimeError(f"Lỗi tải {url} {params}: {err}")


def get_json(sess, url, params, cfg):
    r = get_response(sess, url, params, cfg)
    return None if r is None else r.json()


def write_atomic(path, write):
    """Ghi qua file tạm rồi đổi tên: lỗi giữa chừng không để lại file dở dang trong cache."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = f"{path}.tmp"
    write(tmp)
    os.replace(tmp, path)


def symbols(cfg, refresh=False):
    """Danh sách mã kèm sàn hiện tại. Dùng cache data/raw/symbols.csv nếu có (tái lập offline)."""
    p = pio.path(cfg, "symbols")
    tickers = cfg["fetch"]["tickers"]
    if os.path.exists(p) and not refresh:
        df = pd.read_csv(p, encoding="utf-8-sig")
        if not tickers or set(tickers) <= set(df["symbol"]):
            return df[df["symbol"].isin(tickers)] if tickers else df
    from vnstock.api.listing import Listing
    lc = cfg["fetch"]["listing"]
    df = Listing(source=lc["source"]).symbols_by_exchange()
    live = df[df["exchange"].isin(lc["exchanges"]) & df["type"].isin(lc["types"])]
    parts = [live]
    if lc["include_delisted"]:
        parts.append(df[(df["exchange"] == "DELISTED") & df["type"].isin(lc["types"])])
    out = pd.concat(parts)[["symbol", "exchange", "type", "organ_name"]].drop_duplicates("symbol")
    if tickers:
        missing = set(tickers) - set(out["symbol"])
        if missing:
            print("Không tìm thấy mã:", sorted(missing))
        out = out[out["symbol"].isin(tickers)]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    out.to_csv(p, index=False, encoding="utf-8-sig")
    return out
