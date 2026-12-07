"""Source 4: news co-mention and theme edges, as quarterly PIT snapshots (trailing 365 days of articles).

Article date = effective_trade_date (already applies the 14:15 cut-off). An edge in the snapshot at t only counts
articles with effective_trade_date < t. Filters drop market digests and incidental mentions; an in-universe ticker
counts as mentioned only if its code or brand name appears verbatim in the title/content (guards against the
extraction LLM 'knowing' relations from the future).
"""
import json
import re

import pandas as pd

from common import NEWS, TICKERS

BRAND = {"ACB": "ACB", "BID": "BIDV", "BVH": "Bảo Việt", "CII": "CII", "CTG": "VietinBank", "DCM": "Đạm Cà Mau",
         "DGC": "Hóa chất Đức Giang", "DPM": "Đạm Phú Mỹ|PVFCCo", "DXG": "Đất Xanh", "FPT": "FPT",
         "FRT": "FPT Retail|FPT Shop|Long Châu", "GAS": "PV Gas", "GMD": "Gemadept", "HAG": "Hoàng Anh Gia Lai|HAGL",
         "HAH": "Hải An", "HDB": "HDBank", "HPG": "Hòa Phát|Hoà Phát", "HSG": "Hoa Sen", "ITA": "Tân Tạo",
         "KBC": "Kinh Bắc", "KDH": "Khang Điền", "LPB": "LPBank|LienVietPostBank", "MBB": "MB Bank|MBBank",
         "MSN": "Masan", "MWG": "Thế Giới Di Động|Thế giới Di động", "NKG": "Nam Kim", "NVL": "Novaland",
         "PDR": "Phát Đạt", "PLX": "Petrolimex", "PNJ": "PNJ", "POW": "PV Power", "PVD": "PV Drilling",
         "SAB": "Sabeco", "SBT": "TTC AgriS|Thành Thành Công", "SHB": "SHB", "SSI": "SSI", "STB": "Sacombank",
         "TCB": "Techcombank", "VCB": "Vietcombank", "VCI": "Vietcap|Bản Việt", "VHM": "Vinhomes", "VIB": "VIB",
         "VIC": "Vingroup", "VJC": "Vietjet", "VND": "VNDirect", "VNM": "Vinamilk", "VPB": "VPBank",
         "VRE": "Vincom Retail"}
# Theme / project nodes (word-boundary keyword match). 'vincom' alone is NOT used: it also hits VinCommerce (MSN).
THEMES = {
    "theme:vinfast": ("VinFast", r"vinfast"), "theme:vinspeed": ("VinSpeed", r"vinspeed"),
    "theme:vinpearl": ("Vinpearl", r"vinpearl"), "theme:vinmec": ("Vinmec", r"vinmec"),
    "theme:vinschool": ("Vinschool", r"vinschool"), "theme:vincommerce": ("VinCommerce / WinMart", r"vincommerce|winmart"),
    "theme:duong_sat_toc_do_cao": ("Đường sắt tốc độ cao", r"đường sắt tốc độ cao|đường sắt cao tốc"),
    "theme:xe_dien": ("Xe điện", r"xe điện|ô tô điện"), "theme:thep_ray": ("Thép ray", r"thép ray|ray đường sắt"),
    "project:ds_hanoi_quangninh": ("Dự án ĐS Hà Nội – Quảng Ninh (Hạ Long)",
                                   r"đường sắt (?:tốc độ cao |cao tốc )?Hà Nội\s*[-–]\s*(?:Quảng Ninh|Hạ Long)"),
}
KEEP_SCOPE = {"company_specific", "multi_company", "sector"}
KEEP_ROLE = {"subject", "counterparty"}
MIN_PAIR, MIN_THEME, WINDOW = 3, 2, pd.Timedelta(days=365)


def load():
    cols = ["article_id", "ticker", "effective_trade_date", "url", "title", "content", "sum_event_vi",
            "raw_llm_json", "target_entity_role", "relevance_scope", "catalyst_type", "is_multi_ticker_digest"]
    d = pd.read_parquet(NEWS, columns=cols)
    d["date"] = pd.to_datetime(d.effective_trade_date)
    d["text"] = (d.title.fillna("") + " \n " + d.sum_event_vi.fillna("") + " \n " + d.content.fillna(""))
    d["mentioned"] = d.raw_llm_json.map(lambda s: (json.loads(s).get("scope_and_tickers") or {}).get("mentioned_tickers")
                                        if isinstance(s, str) else None)
    return d.drop(columns=["raw_llm_json", "content"])


def filtered(d):
    m = d.mentioned.map(lambda x: list(x) if x is not None else [])
    keep = (~d.is_multi_ticker_digest.fillna(False) & (d.catalyst_type != "market_wrap")
            & d.relevance_scope.isin(KEEP_SCOPE) & d.target_entity_role.isin(KEEP_ROLE) & (m.map(len) <= 3))
    return d[keep].assign(mentioned=m[keep])


def verbatim(t, text):
    return bool(re.search(rf"\b{t}\b", text) or re.search(rf"(?<!\w)({BRAND[t]})(?!\w)", text, re.I))


def pair_articles(f):
    rows = []
    for r in f.itertuples():
        for m in set(r.mentioned) & set(TICKERS) - {r.ticker}:
            if verbatim(m, r.text):
                a, b = sorted((r.ticker, m))
                rows.append((a, b, r.date, r.url, r.title, r.article_id))
    return pd.DataFrame(rows, columns=["a", "b", "date", "url", "title", "article_id"])


def theme_articles(d):
    rows = []
    for node, (_, pat) in THEMES.items():
        rx = re.compile(rf"(?<!\w)(?:{pat})(?!\w)", re.I)
        hit = d[d.text.str.contains(rx, na=False)]
        rows += [(r.ticker, node, r.date, r.url, r.title, r.article_id) for r in hit.itertuples()]
    return pd.DataFrame(rows, columns=["a", "b", "date", "url", "title", "article_id"])


def snapshot_rows(pairs, snaps, rel, source, min_n, conf):
    rows = []
    for k, t in enumerate(snaps):
        vt = snaps[k + 1] if k + 1 < len(snaps) else pd.NaT
        w = pairs[(pairs.date < t) & (pairs.date >= t - WINDOW)]
        for (a, b), g in w.groupby(["a", "b"]):
            if len(g) < min_n:
                continue
            first = pairs[(pairs.a == a) & (pairs.b == b)].date.min()
            ex = g.sort_values("date").iloc[-1]
            rows.append(dict(src=a, dst=b, rel_type=rel, source=source,
                             evidence=f"{len(g)} filtered articles in 365d before {t.date()}; first ever "
                                      f"{first.date()}; latest: {ex.title[:90]} ({ex.url})",
                             valid_from=t, valid_to=vt, value=len(g), confidence=conf, pit_safe=True))
    return rows


def hpg_rail_offer(d):
    """The HPG -> Vin rail-steel link: only an offer (chào hàng). Emit as hypothesis with the article as evidence."""
    h = d[(d.ticker == "HPG") & d.text.str.contains(r"chào (?:hàng|bán) ray", case=False, na=False)
          & d.text.str.contains(r"Hà Nội\s*[-–]\s*(?:Quảng Ninh|Hạ Long)", case=False, na=False)]
    if h.empty:
        return [], "HPG rail offer article: not found in news corpus"
    a = h.sort_values("date").iloc[0]
    return [dict(src="HPG", dst="project:ds_hanoi_quangninh", rel_type="supplies", source="news_keyword",
                 evidence=f"offer only ('chào bán ray'), no contract; the line's developer is Vin-side per press, "
                          f"not stated in this article: '{a.title[:120]}' ({a.url})", valid_from=a.date, valid_to=pd.NaT,
                 value=None, confidence="hypothesis", pit_safe=True)], f"HPG rail offer article: {a.date.date()} {a.url}"


def build(snaps):
    d = load()
    f = filtered(d)
    pairs = pair_articles(f)
    rows = snapshot_rows(pairs, snaps, "co_mentioned_with", "news_comention", MIN_PAIR, "statistical")
    th = theme_articles(d[d.relevance_scope.isin(KEEP_SCOPE) & ~d.is_multi_ticker_digest.fillna(False)])
    rows += snapshot_rows(th, snaps, "mentions_theme", "news_keyword", MIN_THEME, "hypothesis")
    extra, note = hpg_rail_offer(d)
    rows += extra
    stats = dict(articles=len(d), kept_after_filter=len(f), pair_article_links=len(pairs),
                 theme_article_links=len(th), note=note)
    return rows, stats
