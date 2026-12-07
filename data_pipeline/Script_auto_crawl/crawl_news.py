"""Crawl tin tức mới cho 48 mã: CafeF, Vietstock, Tin nhanh chứng khoán. Dùng lại crawler trong Data_Folder/Data_News/v1.

    python crawl_news.py                         # lấy link mới + tải nội dung bài chưa có
    python crawl_news.py --tickers FPT --skip-content

Chỉ quét vài trang đầu mỗi nguồn (tin mới nhất); chạy định kỳ nên không cần quét sâu.
Kết quả: data/news/news_articles.parquet, khóa (url, ticker). Cột lõi khớp news.news_articles trong fin_cap:
article_id (bigint), ticker, publish_time (timestamptz, giờ VN), source (cafef_search|vietstock|tinnhanhchungkhoan),
url, title, content. URL đã có (bảng news trong DB -> in_db, hoặc canonical v2_2 -> in_v2) giữ article_id cũ và không tải
lại nội dung; URL mới: article_id = 60 bit đầu của sha1(url). Bỏ tin đăng trước 2020 (fin_cap bắt đầu từ 2020).
Cột content rỗng = chưa tải được nội dung; lần chạy sau thử lại (xem fetch_content).
Không chạy gán nhãn LLM / phân cụm / media attention (pipeline v2 là lô một lần, cần GPU/LLM).
"""
import argparse
import hashlib
import time
from datetime import datetime, timedelta

import pandas as pd
import requests

from common import DATA, DATA_FOLDER, PROJECT, add_path, pg_connect, setup_log, tickers, upsert_parquet

NEWS = DATA_FOLDER / "Data_News" / "v1" / "News_process"
add_path(NEWS / "phase_1_link_crawling")
add_path(NEWS / "phase_2_html_extraction")
for _p in ("phase_1_link_crawling", "phase_2_html_extraction"):  # bố cục thư mục nộp (data_pipeline/)
    add_path(PROJECT / "news" / "News_process" / _p)
from crawl_news_links import crawl_cafef_ticker, crawl_vietstock  # noqa: E402
from crawl_tnck_news import HEADERS as TNCK_HEADERS, TAG_MAP, crawl_ticker_tnck  # noqa: E402
from custom_vietnamese_extractor import clean_vietnamese_news_content  # noqa: E402

OUT = DATA / "news" / "news_articles.parquet"
CANONICAL = DATA_FOLDER / "Data_News" / "v2" / "data_v2_2" / "full_canonical_news_v2_2.parquet"
MIN_PUBLISH = pd.Timestamp("2020-01-01")  # dữ liệu news trong fin_cap bắt đầu từ đây; tìm kiếm CafeF có trả tin 2008
KEYS = ["url", "ticker"]
VN_TZ = "Asia/Ho_Chi_Minh"
RETRY_AFTER = pd.Timedelta(days=3)
MAX_ATTEMPTS = 8
log = setup_log("news")


def article_id(url):
    """bigint ổn định theo url. ID trong DB là số nhỏ (<1e5) nên 60 bit hash không đụng."""
    return int(hashlib.sha1(url.encode("utf-8")).hexdigest()[:15], 16)


def known_ids():
    """Bài đã có (chỉ đọc): url -> article_id, và tập url nằm trong DB.
    Nguồn: news.news_articles + news_articles_input + news_context trong fin_cap, và bộ canonical v2_2 trên đĩa
    (39.397 bài, chứa mọi url của DB với cùng article_id, đã có content). Nguồn nào lỗi thì bỏ qua nguồn đó."""
    ids, in_db = {}, set()
    try:
        con = pg_connect()
        try:
            cur = con.cursor()
            cur.execute("SELECT url, article_id FROM news.news_articles UNION SELECT url, article_id FROM "
                        "news.news_articles_input UNION SELECT url, article_id FROM news.news_context")
            ids = dict(cur.fetchall())
            in_db = set(ids)
        finally:
            con.close()
    except Exception as e:
        log.warning("Không đọc được bảng news trong DB (%s)", e)
    try:
        c = pd.read_parquet(CANONICAL, columns=["url", "article_id"])
        ids = {**dict(zip(c["url"], c["article_id"].astype("int64"))), **ids}
    except Exception as e:
        log.warning("Không đọc được %s (%s)", CANONICAL, e)
    if not ids:
        log.warning("Không có danh sách bài đã có: mọi article_id lấy từ hash url")
    return ids, in_db


def clean_links(df, now, known=None, in_db=()):
    """Bỏ link thiếu url, publish_time sai định dạng, trước MIN_PUBLISH hoặc ở tương lai (dữ liệu cũ từng có ngày 2040).
    publish_time -> timestamptz giờ VN như DB; article_id lấy từ danh sách bài đã có nếu url đã có."""
    if df.empty:
        return df
    known = known or {}
    df = df[df["url"].fillna("").str.startswith("http")].copy()
    ts = pd.to_datetime(df["publish_time"], errors="coerce", format="%Y-%m-%d %H:%M:%S")
    df = df[ts.isna() | ((ts >= MIN_PUBLISH) & (ts <= now + timedelta(days=1)))].copy()
    df["publish_time"] = ts[df.index].dt.tz_localize(VN_TZ)
    mark_known(df, known, in_db)
    return df.drop_duplicates(KEYS)


def mark_known(df, known, in_db):
    """in_db: url có trong bảng news của fin_cap; in_v2: đã qua pipeline v2 (DB hoặc canonical, đã có content).
    article_id: id cũ nếu đã có (id 0 là hợp lệ), không thì hash url. Sửa df tại chỗ."""
    df["in_db"] = df["url"].isin(in_db)
    df["in_v2"] = df["url"].isin(known.keys())
    article_ids = []
    for u in df["url"]:
        if u in known:
            article_ids.append(known[u])
        else:
            article_ids.append(article_id(u))
    df["article_id"] = pd.Series(article_ids, index=df.index, dtype="int64")


def crawl_links(codes, a):
    rows = []
    for t in codes:
        try:
            rows += crawl_cafef_ticker(t, max_pages=a.cafef_pages, alias_pages=a.alias_pages)
        except Exception as e:
            log.warning("CafeF %s lỗi: %s", t, e)
        if t in TAG_MAP:
            try:
                rows += crawl_ticker_tnck(t, TAG_MAP[t], min_year=datetime.now().year - 1, max_pages=a.tnck_pages)
            except Exception as e:
                log.warning("TNCK %s lỗi: %s", t, e)
    try:
        rows += crawl_vietstock(codes, max_pages=a.vietstock_pages)
    except Exception as e:
        log.warning("Vietstock lỗi: %s", e)
    return pd.DataFrame(rows)


def fetch_content(df, limit, retries, delay, now):
    """Tải nội dung cho các bài chưa có (mỗi url một lần, dùng chung cho các mã). Sửa df tại chỗ.
    Thử ngay tối đa `retries` lần; quá số đó thì thử lại mỗi RETRY_AFTER (nguồn sập lâu không làm mất bài), tối đa
    MAX_ATTEMPTS lần."""
    last = pd.to_datetime(df["content_last_try"], utc=True)
    due = (df["content_attempts"] < retries) | (
        (df["content_attempts"] < MAX_ATTEMPTS) & (last.isna() | (last < now - RETRY_AFTER)))
    todo = df[df["content"].fillna("").eq("") & due & ~df["in_v2"].fillna(False)]  # bài v2 đã có content
    urls = todo["url"].drop_duplicates().head(limit)
    s = requests.Session()
    s.headers.update({"User-Agent": TNCK_HEADERS["User-Agent"]})
    ok = 0
    for url in urls:
        mask = df["url"] == url
        df.loc[mask, "content_attempts"] += 1
        df.loc[mask, "content_last_try"] = now
        try:
            r = s.get(url, timeout=15)
            r.raise_for_status()
            res = clean_vietnamese_news_content(r.text, url)
            if res.get("status") == "success" and res.get("clean_text"):
                df.loc[mask, "content"] = res["clean_text"]
                ok += 1
        except Exception as e:
            log.debug("Nội dung %s lỗi: %s", url, e)
        time.sleep(delay)
    log.info("Nội dung: thử %d url, lấy được %d", len(urls), ok)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", nargs="*")
    ap.add_argument("--cafef-pages", type=int, default=2)
    ap.add_argument("--alias-pages", type=int, default=1)
    ap.add_argument("--vietstock-pages", type=int, default=2)
    ap.add_argument("--tnck-pages", type=int, default=2)
    ap.add_argument("--skip-content", action="store_true")
    ap.add_argument("--content-limit", type=int, default=600, help="số url tối đa tải nội dung mỗi lần chạy")
    ap.add_argument("--content-retries", type=int, default=3)
    ap.add_argument("--delay", type=float, default=0.3)
    a = ap.parse_args(argv)
    codes = tickers(a.tickers)
    now = datetime.now()

    known, in_db = known_ids()
    links = clean_links(crawl_links(codes, a), now, known, in_db)
    if links.empty:
        raise SystemExit("Không lấy được link nào từ cả 3 nguồn (mạng hoặc nguồn đổi cấu trúc)")
    old = pd.read_parquet(OUT) if OUT.exists() else pd.DataFrame(columns=KEYS)
    # chỉ thêm (url, ticker) chưa có, để không ghi đè nội dung đã tải
    fresh = links.merge(old[KEYS], on=KEYS, how="left", indicator=True).query("_merge == 'left_only'").drop(columns="_merge")
    fresh = fresh.assign(content="", content_attempts=0, content_last_try=pd.NaT,
                         crawled_at=pd.Timestamp.now(tz=VN_TZ))
    log.info("Link: quét được %d, mới %d", len(links), len(fresh))
    # không concat với khung rỗng: article_id bị đổi sang float64, mất chính xác id 60 bit
    df = fresh.reset_index(drop=True) if old.empty else pd.concat([old, fresh], ignore_index=True)
    df["content_attempts"] = df["content_attempts"].fillna(0).astype(int)
    if "content_last_try" not in df:  # file tạo trước khi có cột này
        df["content_last_try"] = pd.NaT
    df["content_last_try"] = pd.to_datetime(df["content_last_try"], utc=True).dt.tz_convert(VN_TZ)
    if known:  # sửa lại cả dòng cũ: lần trước DB/canonical có thể không đọc được nên đã gán id hash
        mark_known(df, known, in_db)
    old_n = len(df)  # bỏ cả dòng cũ trước MIN_PUBLISH (file tạo trước khi có bộ lọc này)
    df = df[df["publish_time"].isna() | (df["publish_time"] >= MIN_PUBLISH.tz_localize(VN_TZ))].reset_index(drop=True)
    if len(df) < old_n:
        log.info("Bỏ %d dòng đăng trước %s", old_n - len(df), MIN_PUBLISH.date())
    assert df["article_id"].dtype == "int64", df["article_id"].dtype
    try:
        if not a.skip_content and not df.empty:
            fetch_content(df, a.content_limit, a.content_retries, a.delay, pd.Timestamp.now(tz=VN_TZ))
    finally:  # lỗi hoặc bị systemd dừng (SIGTERM -> SystemExit, xem common.setup_log) vẫn lưu link mới + nội dung đã tải
        total, _ = upsert_parquet(OUT, df, KEYS, replace=True)  # df đã gồm toàn bộ file cũ
    log.info("news_articles.parquet: %d dòng, mới nhất %s", total, df["publish_time"].max() if total else None)


if __name__ == "__main__":
    main()
