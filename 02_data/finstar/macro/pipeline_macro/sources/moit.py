"""Bộ Công Thương (MOIT): thăm dò khả năng truy cập để kiểm chứng giá xăng. Nếu bị chặn thì dừng, không lách.

Vòng 2: đọc robots.txt trước (tôn trọng Disallow cho UA tự khai báo), giãn cách/cooldown theo http.polite.moit.
Kết quả thăm dò (kể cả khi bị chặn) được lưu vào raw/moit/ để chạy lại cho cùng kết quả.
"""
from __future__ import annotations

import json
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from ..fetch import BudgetExhausted, RawCache, SourceBlocked, polite_user_agent


def probe_moit(cache: RawCache, url: str, key: str = "probe_result_r2") -> dict:
    """Vòng 2: robots.txt rồi một yêu cầu tới trang giá xăng dầu. Kết quả cache trong raw/moit/<key>.json."""
    hit = cache.cached("moit", key, "json")
    if hit:
        return json.loads(hit[0])
    res = {"url": url}
    ok, why = cache.cooldown_ok("moit")
    res["cooldown"] = why
    if not ok:
        res.update(accessible=False, status="cooldown")
        return res  # không ghi cache: lần sau còn thử lại được
    root = "{0.scheme}://{0.netloc}".format(urlsplit(url))
    try:
        body, _ = cache.get("moit", "robots_txt", root + "/robots.txt", ext="txt")
        rp = RobotFileParser()
        rp.parse(body.decode("utf-8", "replace").splitlines())
        res["robots_allowed"] = bool(rp.can_fetch(polite_user_agent(), url))
        if not res["robots_allowed"]:
            res.update(accessible=False, status="robots_disallow")
        else:
            _, meta = cache.get("moit", "page_gia_xang_dau", url, ext="html")
            res.update(accessible=True, status=meta.get("status"))
    except (SourceBlocked, BudgetExhausted) as e:
        res.update(accessible=False, status="blocked", detail=str(e))
    except Exception as e:  # mạng lỗi, timeout, 404 robots
        res.update(accessible=False, status="error", detail=repr(e)[:300])
    res["n_requests"] = cache.n_requests.get("moit", 0)
    cache._write("moit", key, "json", json.dumps(res, ensure_ascii=False, sort_keys=True).encode("utf-8"),
                 {"source": "moit", "url": url})
    return res
