"""Per-source content cleaning, exactly as V1 produced the `content` that V2.2 kept, plus CafeF publish time from the
article page and detection of bot-block / error pages.

How V2.2 `content` was made (verified by re-fetching 24 V2.2 URLs, see validate_cleaning.py):
  * CafeF, Vietstock: V1 populate_news_content.clean_vietnamese_news; rows it left under 50 chars were re-fetched by
    fetch_vietstock_remaining_content.clean_vietstock_html;
  * TNCK: V1 populate_tnck_content.clean_tnck_news (drops box-relate, article__relate, ...); rows with <= 400 chars
    were re-fetched by fetch_tnck_remaining_body.extract_full_body;
  * then, for every source, V1 offline_enrichment_pipeline.clean_article_content (vendored), which cuts the
    "related news" tails that the source cleaners keep (Vietstock popular_items, "Tin liên quan", headline+time lists).
"""
import re

import pandas as pd

import legacy
from vendor.v1_offline_enrichment_clean import clean_article_content

VN_TZ = "Asia/Ho_Chi_Minh"

# Markers of bot-challenge / WAF pages. Weak words ("captcha", "404", "không tồn tại") also occur in normal
# article pages of these sites (comment forms, scripts), so they are not used.
BLOCK_MARKERS = (
    "just a moment...", "cf-browser-verification", "cf-chl-", "/cdn-cgi/challenge-platform", "attention required!",
    "access denied", "_incapsula_resource", "incapsula incident", "the requested url was rejected",
    "request unsuccessful", "ddos protection by", "checking your browser",
)
MIN_ARTICLE_HTML = 5000  # real article pages of the 3 sources are 68-465 KB; error stubs are tiny


def block_reason(status_code, raw_html):
    """Why a fetched page is not a usable article page, or None. 404/410 = dead link (final);
    any other non-200, a challenge page or a tiny page = temporary (retry next run)."""
    if status_code in (404, 410):
        return f"dead_link_http_{status_code}"
    if status_code != 200:
        return f"http_{status_code}"
    low = (raw_html or "")[:200000].lower()
    for m in BLOCK_MARKERS:
        if m in low:
            return f"block_page:{m}"
    if len(raw_html or "") < MIN_ARTICLE_HTML:
        return f"tiny_page_{len(raw_html or '')}b"
    return None


def fetch_url(url):
    """URL actually fetched for a stored URL (V1 normalize_url: long Vietstock URLs -> canonical form)."""
    pnc = legacy.v1_cleaners()[0]
    return pnc.normalize_url(url)


def clean_content(raw_html, url, source, ticker="", title=""):
    """Cleaned article text as V1/V2.2 would store it. Returns (text, cleaner_label)."""
    pnc, fvr, ptc, ftr = legacy.v1_cleaners()
    if source == "tinnhanhchungkhoan":
        res = ptc.clean_tnck_news(raw_html, url)
        text, label = (res.get("clean_text") or "") if res.get("status") == "success" else "", "clean_tnck_news"
        if len(text) <= 400:
            body = ftr.extract_full_body(raw_html)
            if body:
                text, label = body, "extract_full_body"
    else:  # cafef_search, vietstock
        res = pnc.clean_vietnamese_news(raw_html, url)
        text, label = (res.get("clean_text") or "") if res.get("status") == "success" else "", "clean_vietnamese_news"
        if len(text) < 50:
            text, label = (fvr.clean_vietstock_html(raw_html, url) or ""), "clean_vietstock_html"
    return clean_article_content(text, ticker, title), label + "+clean_article_content"


def to_vn(value):
    """Parse a time string; naive values are Vietnam local time (never the host's zone). NaT if unparsable."""
    if value is None or (isinstance(value, float) and pd.isna(value)) or str(value).strip() == "":
        return pd.NaT
    s = str(value).strip()
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4}) - (\d{1,2}):(\d{2}) ?([AP]M)?", s)  # CafeF "06-04-2026 - 08:26 AM"
    if m:
        d, mo, y, h, mi, ap = m.groups()
        h = int(h) % 12 + (12 if ap == "PM" else 0) if ap else int(h)
        s = f"{y}-{mo}-{d} {h:02d}:{mi}:00"
    try:
        ts = pd.Timestamp(re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", s))  # "+0700" -> "+07:00"
    except (ValueError, TypeError):
        return pd.NaT
    return ts.tz_localize(VN_TZ) if ts.tzinfo is None else ts.tz_convert(VN_TZ)


def page_publish_time(raw_html):
    """(raw string, label) of the publish time printed on a CafeF article page, or (None, None).
    Order: span.pdate[datetime] (has +07:00), meta article:published_time, JSON-LD datePublished, pdate text."""
    from lxml import html
    try:
        tree = html.fromstring(raw_html)
    except Exception:  # noqa: BLE001
        return None, None
    for xp, label in (('//*[@data-role="publishdate"]/@datetime | //*[contains(@class,"pdate")]/@datetime', "page_pdate"),
                      ('//meta[@property="article:published_time"]/@content', "page_meta")):
        vals = [v.strip() for v in tree.xpath(xp) if v and v.strip()]
        if vals:
            return vals[0], label
    for blob in tree.xpath('//script[@type="application/ld+json"]/text()'):
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', blob)
        if m:
            return m.group(1), "page_jsonld"
    vals = [t.strip() for t in tree.xpath('//*[@data-role="publishdate"]/text() | //*[contains(@class,"pdate")]/text()')
            if t.strip()]
    if vals:
        return vals[0], "page_pdate_text"
    return None, None


def article_from_html(raw_html, url, source, ticker, title):
    """All page-derived fields of one (url, ticker): content, cleaner, and for CafeF the page publish time."""
    text, cleaner = clean_content(raw_html, url, source, ticker, title)
    out = {"content": text, "content_cleaner": cleaner, "page_time_raw": None, "page_time_source": None}
    if source == "cafef_search":
        out["page_time_raw"], out["page_time_source"] = page_publish_time(raw_html)
    return out


