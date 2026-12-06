"""Dựng chuỗi giá xăng trực tiếp từ thông báo gốc của Bộ Công Thương (được người dùng cho phép, prompt bản cuối mục 3.2).

  python -m pipeline_macro.sources.moit_crawl            # một lần chạy: ≤ 250 yêu cầu, 1 yêu cầu/10 giây, tiếp tục từ cache

Cách tìm URL: trang tìm kiếm của MOIT (`/?page=search&keyword=...`) chỉ hiển thị trang 1 khi tải trực tiếp; các trang sau do
chính JavaScript của trang tải bằng POST tới `/?module=Content.Listing&cmd=redraw&...` (không cần cookie). Bộ thu thập gọi
đúng endpoint đó với UA tự khai báo, giãn cách và trần yêu cầu như mọi nguồn nhà nước (http.polite.moit). Mọi phản hồi
được cache trong raw/moit/; lần chạy sau đọc cache và chỉ gọi phần còn thiếu.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml
from bs4 import BeautifulSoup

from ..fetch import BudgetExhausted, RawCache, SourceBlocked

ROOT = "https://moit.gov.vn/"
SITE = "2005517"
QUERIES = ["điều hành giá xăng dầu", "điều hành kinh doanh xăng dầu", "giá bán xăng dầu", "Liên Bộ Công Thương - Tài chính điều hành giá xăng dầu",
           # bổ sung để lấp kỳ thiếu (lần chạy thứ 5)
           "kỳ điều hành giá xăng dầu", "giá xăng dầu tăng", "giá xăng dầu giảm", "giữ ổn định giá xăng"]
IPP = 50  # số kết quả mỗi trang (trang web dùng 12; 50 giảm số yêu cầu)
ANN = re.compile(r"dieu-hanh-(?:gia|kinh-doanh)[\w-]*xang-dau|gia-(?:ban-)?xang-dau|ky-dieu-hanh|gia-xang", re.I)


def _key(prefix: str, text: str) -> str:
    return f"{prefix}_{hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]}"


def _token(cache: RawCache) -> str:
    body, _ = cache.get("moit", "search_q1_p1", ROOT, params={"page": "search", "keyword": QUERIES[0]}, ext="html")
    return re.findall(r"securityToken: '([0-9a-f]+)'", body.decode("utf-8", "replace"))[0]


def search_page(cache: RawCache, query: str, page_no: int, token: str) -> tuple[list[str], int | None]:
    form = {"layout": "Portal.clientSearch", "itemsPerPage": str(IPP), "orderBy": "publishTime DESC", "pageNo": page_no,
            "service": "Content.Portal.ClientSearch.search", "widgetCode": "Multimedia", "keyword": query, "type": "Article",
            "htmlCode": "<p>Portal.clientSearch</p>", "modulePosition": "5", "moduleParentId": "7", "page": "search"}
    params = {"module": "Content.Listing", "moduleId": "9", "cmd": "redraw", "securityToken": token, "submitFormId": "9",
              "page": "search", "site": SITE}
    body, _ = cache.get("moit", _key(f"search_ipp{IPP}_p{page_no}", query), ROOT, params=params, data=form, ext="html")
    html = body.decode("utf-8", "replace")
    links = []
    for a in BeautifulSoup(html, "lxml").select("a[href]"):
        h = a["href"]
        if h.endswith(".html") and h not in links:
            links.append(h)
    tot = re.findall(r"totalItems:\s*(\d+)", html)
    return links, (int(tot[0]) if tot else None)


def article(cache: RawCache, url: str) -> bytes:
    full = url if url.startswith("http") else ROOT.rstrip("/") + url
    body, _ = cache.get("moit", _key("art", full.replace("http://", "https://")), full.replace("http://", "https://"), ext="html")
    return body


def crawl(cache: RawCache, max_pages: int = 40) -> dict:
    state = {"queries": {}, "candidates": [], "fetched": 0, "stopped": None}
    try:
        tok = _token(cache)
        cands = []
        for q in QUERIES:
            n_pages, p, found = None, 1, 0
            while p <= max_pages and (n_pages is None or p <= n_pages):
                links, tot = search_page(cache, q, p, tok)
                if tot is not None and n_pages is None:
                    n_pages = -(-tot // IPP)
                new = [u for u in links if ANN.search(u) and u not in cands]
                cands += new
                found += len(new)
                if not links:
                    break
                p += 1
            state["queries"][q] = {"pages": p - 1, "n_pages": n_pages, "new_candidates": found}
        state["candidates"] = cands
        # Ưu tiên: bài "thông tin (về việc) điều hành giá xăng dầu ngày ..." (có giá trong thân bài) → các trang điều hành khác
        # → còn lại (trang văn bản chỉ có PDF đính kèm, tin tổng hợp) cuối cùng
        rank = lambda u: (0 if re.search(r"/tin-tuc/.*dieu-hanh-gia[\w-]*xang-dau-ngay", u) else
                          1 if "dieu-hanh-gia" in u and "/van-ban" not in u else 2)
        state["failed"] = []
        for u in sorted(cands, key=rank):
            try:
                article(cache, u)
                state["fetched"] += 1
            except (SourceBlocked, BudgetExhausted):
                raise
            except Exception as e:  # timeout/lỗi mạng một trang: ghi lại, đi tiếp (không phải 403/429)
                state["failed"].append({"url": u, "error": repr(e)[:160]})
    except (SourceBlocked, BudgetExhausted) as e:
        state["stopped"] = str(e)
    state["n_requests_this_run"] = cache.n_requests.get("moit", 0)
    return state


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--out", default="out_macro/")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    cache = RawCache(Path(a.out) / "raw", cfg["http"])
    st = crawl(cache)
    log = Path(a.out) / "raw" / "moit" / "_crawl_log.jsonl"
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in st.items() if k != "candidates"} | {"n_candidates": len(st["candidates"])},
                           ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in st.items() if k != "candidates"} | {"n_candidates": len(st["candidates"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
