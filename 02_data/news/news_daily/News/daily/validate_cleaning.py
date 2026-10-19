"""Check that stage A cleaning reproduces the stored V2.2 `content`: re-fetch V2.2 URLs, clean them with
clean_sources.clean_content and compare with news.news_articles.content (read-only).

    python validate_cleaning.py --per-source 5 [--since 2025-01-01] [--html-cache DIR] [--out report.csv]

Metrics per row: exact match, match after collapsing whitespace, length ratio new/stored, difflib similarity.
"""
import argparse
import difflib
import json
import os
import re
import time

import pandas as pd
import requests

import clean_sources
import stage_a


def sample_rows(per_source, since):
    sql = ("select json_agg(t) from (select * from (select article_id, ticker, source, url, title, content, "
           "row_number() over (partition by source order by md5(url)) rn from news.news_articles "
           f"where publish_time >= '{since}') x where rn <= {int(per_source)}) t")
    out = stage_a.pg_query_text(sql)
    return json.loads(out)


def squash(s):
    return re.sub(r"\s+", " ", s or "").strip()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-source", type=int, default=5)
    ap.add_argument("--since", default="2025-01-01")
    ap.add_argument("--sample-json", help="rows (article_id, ticker, source, url, title, content) instead of the DB")
    ap.add_argument("--html-cache", help="dir with <article_id>_<ticker>.html; missing pages are fetched and saved")
    ap.add_argument("--delay", type=float, default=1.2)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rows = json.load(open(a.sample_json, encoding="utf-8")) if a.sample_json else sample_rows(a.per_source, a.since)
    sess = requests.Session()
    sess.headers.update(stage_a.HTTP_HEADERS)
    res = []
    for r in rows:
        path = os.path.join(a.html_cache, f"{r['article_id']}_{r['ticker']}.html") if a.html_cache else None
        if path and os.path.exists(path):
            raw, code = open(path, encoding="utf-8").read(), 200
        else:
            resp = sess.get(clean_sources.fetch_url(r["url"]), timeout=15)
            raw, code = resp.text, resp.status_code
            if path:
                os.makedirs(a.html_cache, exist_ok=True)
                open(path, "w", encoding="utf-8").write(raw)
            time.sleep(a.delay)
        blocked = clean_sources.block_reason(code, raw)
        new, cleaner = clean_sources.clean_content(raw, r["url"], r["source"], r["ticker"], r["title"])
        ref = r["content"] or ""
        res.append({"article_id": r["article_id"], "source": r["source"], "blocked": blocked, "cleaner": cleaner,
                    "exact": new == ref, "same_ignoring_ws": squash(new) == squash(ref),
                    "len_ratio": round(len(new) / max(1, len(ref)), 3),
                    "similarity": round(difflib.SequenceMatcher(None, ref, new, autojunk=False).ratio(), 3)})
    df = pd.DataFrame(res)
    print(df.to_string(index=False))
    summ = df.groupby("source").agg(n=("exact", "size"), exact=("exact", "sum"), same_ws=("same_ignoring_ws", "sum"),
                                    median_len_ratio=("len_ratio", "median"), min_similarity=("similarity", "min"))
    print("\n" + summ.to_string())
    print(f"\nALL: exact {df.exact.sum()}/{len(df)}, same ignoring whitespace {df.same_ignoring_ws.sum()}/{len(df)}, "
          f"median similarity {df.similarity.median():.3f}")
    if a.out:
        df.to_csv(a.out, index=False)
    return df


if __name__ == "__main__":
    main()
