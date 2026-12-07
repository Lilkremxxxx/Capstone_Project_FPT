"""Task 6: gắn thêm bài tin cho mã qua tên công ty con / liên kết (từ BCTC), chỉ trong khoảng ngày tên đó còn trong BCTC.

Chỉ đo độ phủ, không đụng giá hay nhãn. Ngày của bài = effective_trade_date (đã áp mốc cắt).
Bí danh lấy từ cạnh subsidiary_of / associate_of (bctc_notes, pit_safe, mẹ thuộc 48 mã), KHÔNG dùng bảng bên liên quan.
Một bí danh phải là "từ thương hiệu": chữ hoa giữa từ (VinFast, CrownX) hoặc Vin.../Win..., hoặc tên ngắn trong ngoặc kép chứa từ đó.
So khớp KHÔNG phân biệt hoa thường (Vinfast = VinFast), có ranh giới từ. Lọc: từ chung (GmbH, Mekong...) và thương hiệu của tập đoàn mẹ
(PetroVietnam), trùng bảng tên của Nam, chứa mã chứng khoán, thuộc >1 mã trong cùng khoảng thời gian, quá phổ biến (> DF_CAP bài).
python merged/code/alias_links.py -> merged/alias_table.csv, article_entity_alias.parquet, alias_report.json, alias_sample30.csv
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
M = HERE.parent
sys.path.insert(0, str(M / "KG_copy"))
import build_article_entity as BA  # noqa: E402
import validate_v2 as V  # noqa: E402

U = sorted(V.U)
FAR = "2262-01-01"
DF_CAP = 1000           # > 1000 bài (2,5% kho) coi là không đặc trưng (bản đầu 300 làm rơi VinFast 567, WinCommerce 417)
QUOTED = re.compile(r"[\"“”]([^\"“”]{3,40})[\"“”]")
LEGAL = re.compile(r"^(công ty|cty|ctcp|tổng công ty)?\s*(cổ phần|tnhh|cp)?\s*(một thành viên|mtv)?\s*", re.I)
BRAND = re.compile(r"(?<![\w])([A-Z][a-z]+[A-Z][A-Za-z]*|Vin[a-z]{3,}|Win[a-z]{3,})(?![\w])")
COMMON = {"Group", "Holding", "Holdings", "Company", "Limited", "Investment", "Development", "Land", "Real", "Estate", "Services",
          "Service", "Trading", "International", "Vietnam", "Viet", "Nam", "Asia", "Pacific", "Global", "Capital", "Energy", "Green",
          "Smart", "City", "Park", "Tower", "Resort", "Hotel", "Food", "Foods", "Industrial", "Logistics", "Saigon", "Hanoi",
          "Securities", "Bank", "Finance", "Insurance", "Power", "Technology", "Tech", "Solutions", "Software", "Corporation",
          "GmbH", "Windows", "MeKong", "Mekong", "LightHouse", "ApS",
          "PetroVietnam"}  # PetroVietnam = thương hiệu của PVN (mẹ), không riêng PVD


def names(n_raw, aliases):
    out = {n_raw} | {a for a in str(aliases or "").split("; ") if a}
    return out


def candidates(raw_names):
    """Bí danh ứng viên: từ thương hiệu trong tên, và tên ngắn trong ngoặc kép có chứa từ thương hiệu."""
    c = set()
    for s in raw_names:
        for b in BRAND.findall(s):
            if b.lower() not in {x.lower() for x in COMMON}:
                c.add(b)
        for q in QUOTED.findall(s):
            q = LEGAL.sub("", q).strip()
            if BRAND.search(q) and len(q) >= 5:
                c.add(q)
    return c


def norm(s):
    return unicodedata.normalize("NFC", s)


def main():
    e = pd.read_parquet(M / "edges_clean.parquet")
    n = pd.read_parquet(M / "nodes_clean.parquet").set_index("id")
    own = e[(e.source == "bctc_notes") & e.rel_type.isin(["subsidiary_of", "associate_of"]) & e.pit_safe & e.dst.isin(U) & ~e.src.isin(U)]
    rows = []
    for r in own.itertuples():
        for a in candidates(names(n.loc[r.src, "name_raw"], n.loc[r.src, "aliases"])):
            rows.append({"ticker": r.dst, "alias": norm(a).lower(), "spelling": norm(a), "entity": n.loc[r.src, "name"], "rel": r.rel_type,
                         "vf": r.valid_from.strftime("%Y-%m-%d"), "vt": r.valid_to.strftime("%Y-%m-%d") if pd.notna(r.valid_to) else FAR})
    A = pd.DataFrame(rows)
    # luật lọc
    nam_map = {k.lower(): v for k, v in BA.alias_map(U).items()}
    A["reason"] = ""
    A.loc[A.alias.str.lower().isin(nam_map), "reason"] = "đã có trong bảng tên của Nam"
    A.loc[(A.reason == "") & A.alias.map(lambda a: any(k in a.lower() for k in nam_map if len(k) >= 5)), "reason"] = "chứa tên đã có của Nam"
    A.loc[(A.reason == "") & A.spelling.map(lambda a: any(re.search(rf"(?<!\w){t}(?!\w)", a) for t in U)), "reason"] = "chứa mã chứng khoán"
    def overlap(g):  # cùng bí danh thuộc hai mã trong khoảng thời gian chồng nhau
        w = list(zip(g.ticker, g.vf, g.vt))
        return any(t1 != t2 and a1 < b2 and a2 < b1 for t1, a1, b1 in w for t2, a2, b2 in w)
    multi = A.groupby("alias").apply(overlap, include_groups=False)
    A.loc[(A.reason == "") & A.alias.map(multi), "reason"] = "thuộc nhiều mã cùng lúc"

    d = pd.read_parquet(BA.SRC, columns=["article_id", "url", "publish_time", "effective_trade_date", "effective_session", "title", "content", "is_useful"])
    d["text"] = (d.title.fillna("") + "\n" + d.content.fillna("")).map(norm)
    d["day"] = d.effective_trade_date.astype(str).str[:10]
    al = sorted(A[A.reason == ""].alias.unique(), key=len, reverse=True)
    rx = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, al)) + r")(?!\w)", re.I)
    hits = [(i, {x.lower() for x in rx.findall(t)}) for i, t in zip(d.article_id, d.text)]
    df = pd.Series([a for _, s in hits for a in s]).value_counts()
    A["df"] = A.alias.map(df).fillna(0).astype(int)
    A.loc[(A.reason == "") & (A.df > DF_CAP), "reason"] = f"quá phổ biến (> {DF_CAP} bài)"
    A.loc[(A.reason == "") & (A.df == 0), "reason"] = "không có bài nào"
    A["kept"] = A.reason == ""
    # khoảng hiệu lực: hợp các đoạn của (mã, bí danh)
    K = A[A.kept]
    win = K.groupby(["alias", "ticker"]).apply(lambda g: sorted(zip(g.vf, g.vt)), include_groups=False).to_dict()
    A.sort_values(["ticker", "kept", "df"], ascending=[True, False, False]).to_csv(M / "alias_table.csv", index=False, encoding="utf-8-sig")

    day = dict(zip(d.article_id, d.day))
    links = []
    for i, s in hits:
        for a in s:
            for (al_, t), w in win.items():
                if al_ == a and any(vf <= day[i] < vt for vf, vt in w):
                    links.append((i, t, a))
    L = pd.DataFrame(links, columns=["article_id", "ticker", "via_alias"]).drop_duplicates(["article_id", "ticker"])
    ae = pd.read_parquet(M / "KG_copy/data/frozen_2026-12-02/article_entity.parquet")
    have = set(zip(ae.article_id, ae.ticker))
    L["already"] = [(i, t) in have for i, t in zip(L.article_id, L.ticker)]
    new = L[~L.already].merge(d[["article_id", "url", "publish_time", "effective_trade_date", "effective_session", "title", "is_useful"]], on="article_id")
    new = new.assign(in_universe=True, is_assigned=False, assigned_role=None, by_llm=False, by_text=False,
                     in_title=[a in str(tt).lower() for a, tt in zip(new.via_alias, new.title)], article_useful=new.is_useful.astype(bool))
    out = pd.concat([ae.assign(via_alias=None), new[list(ae.columns) + ["via_alias"]]], ignore_index=True)
    out.to_parquet(M / "article_entity_alias.parquet", index=False)

    # độ phủ mã-phiên: lịch phiên từ OHLCV, bài ở phiên i tính cho phiên i..i+4 (như news5 của Nam)
    oh = pd.read_csv(Path(BA.SRC).parents[4] / "Training_model/sources/Data_OHLC/ohlcv_daily.csv", usecols=["stock_id", "date"])
    days = np.array(sorted(oh.date.unique()))
    days = days[(days >= d.day.min()) & (days <= d.day.max())]
    pos = {x: i for i, x in enumerate(days)}
    ix = {t: j for j, t in enumerate(U)}
    listed = np.zeros((len(days), len(U)), bool)
    for t, dd in zip(oh.stock_id, oh.date):
        if t in ix and dd in pos:
            listed[pos[dd], ix[t]] = True

    def cover(df_):
        c = np.zeros_like(listed)
        for x, t in zip(df_.effective_trade_date.astype(str).str[:10], df_.ticker):
            if x in pos and t in ix:
                c[pos[x]:pos[x] + 5, ix[t]] = True
        return float((c & listed).sum() / listed.sum())
    u = out[out.in_universe & out.article_useful]
    nam_new = u[u.via_alias.isna()]
    cov = {"sessions": int(len(days)), "stock_sessions": int(listed.sum()), "window": "bài ở phiên i tính cho phiên i..i+4; chỉ bài useful",
           "old_assigned_only": round(cover(nam_new[nam_new.is_assigned]), 4), "nam_new_links": round(cover(nam_new), 4),
           "nam_new_plus_alias": round(cover(u), 4),
           "nam_new_plus_alias_all_articles": round(cover(out[out.in_universe]), 4), "nam_new_all_articles": round(cover(out[out.in_universe & out.via_alias.isna()]), 4)}
    smp = new.sample(30, random_state=20261202)
    txt = dict(zip(d.article_id, d.text))
    smp = smp.assign(snippet=[re.sub(r"\s+", " ", txt[i][max(0, txt[i].lower().find(a) - 150): txt[i].lower().find(a) + 150]) for i, a in zip(smp.article_id, smp.via_alias)])
    smp[["article_id", "ticker", "via_alias", "effective_trade_date", "title", "snippet", "url"]].to_csv(M / "alias_sample30.csv", index=False, encoding="utf-8-sig")
    rep = {"alias_candidates": int(A.alias.nunique()), "alias_kept": int(A[A.kept].alias.nunique()),
           "dropped_by_reason": A[~A.kept].drop_duplicates("alias").reason.value_counts().to_dict(),
           "kept_by_ticker": A[A.kept].groupby("ticker").alias.nunique().to_dict(),
           "alias_hits_in_window": int(len(L)), "already_in_nam": int(L.already.sum()), "new_links": int(len(new)),
           "new_links_useful": int(new.article_useful.sum()), "new_links_by_ticker": new.ticker.value_counts().to_dict(),
           "new_links_top_alias": new.via_alias.value_counts().head(15).to_dict(), "new_articles": int(new.article_id.nunique()),
           "coverage_stock_sessions": cov}
    (M / "alias_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
