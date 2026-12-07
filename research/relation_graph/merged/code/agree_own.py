"""Task 3: đồng thuận cạnh sở hữu (own) giữa BCTC của tôi (đọc bảng bằng code) và của Nam (LLM đọc tin + BCTN).

Mã-mã: tập cặp không thứ tự (mọi thời điểm). Mã-thực thể ngoài sàn: khớp tên trong cùng một mã (chặn theo mã):
  1) exact: tên chuẩn hoá (agree.key + bỏ dấu + bỏ từ pháp lý) trùng, hoặc trùng khi bỏ dấu cách, hoặc cùng tập từ;
     tính cả tên ngắn trong ngoặc kép ("Công ty Sài Đồng")
  2) brand: tên của Nam chỉ còn 1 từ >= 5 ký tự (VinFast, VinEG) và từ đó có trong tên của tôi
  3) fuzzy: hai tên đều >= 12 ký tự, difflib SequenceMatcher ratio >= 0.90
  (bản đầu dùng "tập từ chứa nhau" + ratio 0.85: sinh 7 cặp sai như nhân thọ/phi nhân thọ Techcom -> bỏ)
python merged/code/agree_own.py -> merged/agreement_own.json, agreement_unlisted_matches.csv
"""
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
M = HERE.parent
sys.path.insert(0, str(M / "KG_copy"))
from agree import key  # noqa: E402
import validate_v2 as V  # noqa: E402

U = set(V.U)
LEGAL = r"\b(mtv|một thành viên|mot thanh vien|cp|jsc|co|ltd|limited|corporation|corp|joint stock company|company|the|tổng|tong|cty|ty|pte|inc|llc|plc|sdn|bhd|gmbh)\b"
# gắn tay theo VAI TRÒ (đọc tên + mech của Nam, không theo kết quả khớp): thực thể là CHỦ của mã hoặc là người.
# Bảng con/liên kết của tôi không chứa loại này; chỉ bảng bên liên quan ('công ty mẹ') có thể bắt được (PVN).
HOLDERS = {("CTG", "Ngân hàng Nhà nước Việt Nam"), ("CTG", "NHNN Việt Nam"), ("FPT", "Trương Gia Bình"), ("GAS", "Tập đoàn Dầu khí Việt Nam"), ("DCM", "Tập đoàn Dầu khí Việt Nam"), ("POW", "Tập đoàn Dầu khí Việt Nam"),
           ("DPM", "Tập đoàn Dầu khí Việt Nam"), ("DPM", "Tập đoàn Dầu Khí Việt Nam (PVN)"),
           ("HDB", "Công ty Cổ phần Sovico"), ("KBC", "Đặng Thành Tâm"), ("MBB", "Tập đoàn Công nghiệp Viễn thông quân đội (Viettel)"),
           ("MBB", "Tập đoàn Công nghiệp - Viễn thông Quân đội"), ("MBB", "Tổng công ty đầu tư và kinh doanh vốn Nhà nước"),
           ("MBB", "Tổng công ty Tân Cảng Sài Gòn"), ("MBB", "Tổng Công ty Tân Cảng Sài Gòn"), ("MBB", "Tổng công ty Trực thăng Việt Nam"),
           ("MBB", "Tổng Công ty trực thăng Việt Nam"), ("TCB", "Công ty Cổ phần Tập đoàn Masan"), ("VIC", "Phạm Nhật Vượng"),
           ("VJC", "Công ty Cổ phần Sovico"), ("VRE", "Công ty Cổ phần Kinh doanh Thương mại SADO")}
HOLDER_PREFIX = ("Nhóm cổ đông nước ngoài",)
# phán quyết tay (của tôi) cho mọi khớp không exact
HAND = {("TCB", "Công ty Cổ phần Tập đoàn Masan"): False, ("TCB", "Công ty Cổ phần Bảo hiểm nhân thọ Techcom"): False,
        ("VIC", "Công ty Vinsmart"): True, ("VIC", "Công ty VinFast"): True, ("VIC", "Công ty VinEG"): True}
QUOTED = re.compile(r"[\"“”']([^\"“”']{2,60})[\"“”']")


def norm2(s):
    s = key(str(s), None)
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(LEGAL, " ", s)
    return re.sub(r"\s+", " ", s).strip()


def names_of(raw):
    """Tên chính + tên ngắn trong ngoặc kép của một tên BCTC."""
    out = {norm2(raw)}
    out |= {norm2(q) for q in QUOTED.findall(str(raw))}
    return {x for x in out if len(x) >= 2}


def match(n, mine):
    """n: tên chuẩn hoá của Nam; mine: {tên chuẩn hoá: tên gốc}. -> (mức, tên gốc của tôi, điểm)."""
    if n in mine:
        return "exact", mine[n], 1.0
    tn = n.split()
    for m, raw in mine.items():
        if m.replace(" ", "") == n.replace(" ", "") or sorted(m.split()) == sorted(tn):
            return "exact", raw, 1.0
    if len(tn) == 1 and len(n) >= 5:
        for m, raw in mine.items():
            if n in m.split():
                return "brand", raw, 1.0
    best = max(((difflib.SequenceMatcher(None, n, m).ratio(), raw, m) for m, raw in mine.items()), default=(0, None, ""))
    ok = best[0] >= 0.90 and len(n) >= 12 and len(best[2]) >= 12
    return ("fuzzy" if ok else None), best[1], round(best[0], 3)


def main():
    nam = pd.read_parquet(M / "KG_copy/data/frozen_2026-12-02/edge_events.parquet")
    nam = nam[nam.type == "own"]
    me = pd.read_parquet(M / "bctc_edge_events.parquet")
    me = me[(me.type == "own") & (me.status == "existing")]
    e = pd.read_parquet(M / "edges_clean.parquet")
    nodes = pd.read_parquet(M / "nodes_clean.parquet")

    # --- mã-mã
    pn = {tuple(sorted(p)) for p in zip(nam[nam.in_u == 2].x, nam[nam.in_u == 2].y)}
    pm = {tuple(sorted(p)) for p in zip(me[me.in_u == 2].x, me[me.in_u == 2].y)}
    own_types = {"subsidiary_of", "associate_of", "invests_in"}
    b = e[e.source.str.startswith("bctc") & e.rel_type.isin(own_types) & e.src.isin(U) & e.dst.isin(U)]
    pm_any = {tuple(sorted(p)) for p in zip(b.src, b.dst)}
    tt = {"nam_pairs": sorted("-".join(p) for p in pn), "mine_pairs_ge5pct_pitsafe": sorted("-".join(p) for p in pm),
          "mine_pairs_any_pct": sorted("-".join(p) for p in pm_any),
          "both_ge5": sorted("-".join(p) for p in pn & pm), "only_nam_vs_ge5": sorted("-".join(p) for p in pn - pm),
          "only_mine_ge5": sorted("-".join(p) for p in pm - pn),
          "both_any": sorted("-".join(p) for p in pn & pm_any), "only_nam_vs_any": sorted("-".join(p) for p in pn - pm_any)}
    tt["share_nam_found_ge5"] = round(len(pn & pm) / len(pn), 3)
    tt["share_mine_in_nam_ge5"] = round(len(pn & pm) / max(1, len(pm)), 3)
    tt["share_nam_found_any"] = round(len(pn & pm_any) / len(pn), 3)

    # --- mã-thực thể ngoài sàn (mọi mức %, cả invests_in < 5%: đo xem tôi có thấy thực thể đó không)
    aliases = dict(zip(nodes.id, nodes.aliases.fillna("")))
    name = dict(zip(nodes.id, nodes.name))
    oe = e[e.source.str.startswith("bctc") & (e.rel_type.isin(own_types) | ((e.source == "bctc_related_party") & (e.rel_type == "subsidiary_of")))]
    mine = {}
    for s, d in zip(oe.src, oe.dst):
        if (s in U) == (d in U):
            continue
        t, x = (s, d) if s in U else (d, s)
        if x not in name:
            continue
        for raw in [name[x]] + [a for a in aliases.get(x, "").split("; ") if a]:
            for k in names_of(raw):
                mine.setdefault(t, {}).setdefault(k, name[x])
    nu = nam[nam.in_u == 1].copy()
    t_list = []
    for a, b_ in zip(nu.a, nu.b):
        if a in U:
            t_list.append(a)
        else:
            t_list.append(b_)
    nu["T"] = t_list
    ext_list = []
    for a, b_ in zip(nu.a, nu.b):
        if a in U:
            ext_list.append(b_)
        else:
            ext_list.append(a)
    nu["ext"] = ext_list
    pairs = nu.drop_duplicates(["T", "ext"])[["T", "ext", "valid_from", "mech", "src"]]
    rows = []
    for r in pairs.itertuples():
        n = norm2(r.ext)
        lvl, raw, sc = match(n, mine.get(r.T, {})) if n else (None, None, 0)
        rows.append({"ticker": r.T, "nam_name": r.ext, "nam_norm": n, "nam_mech": r.mech, "nam_src": r.src, "nam_first": r.valid_from,
                     "level": lvl, "my_name": raw, "score": sc, "ticker_has_my_list": r.T in mine,
                     "nam_is_holder_or_person": (r.T, r.ext) in HOLDERS or str(r.ext).startswith(HOLDER_PREFIX),
                     "hand_ok": HAND.get((r.T, r.ext), True if lvl == "exact" else None)})
    m = pd.DataFrame(rows).sort_values(["ticker", "level"])
    m.to_csv(M / "agreement_unlisted_matches.csv", index=False, encoding="utf-8-sig")
    cov = m[m.ticker_has_my_list]
    tu = {"nam_ticker_unlisted_pairs": len(m), "found_in_mine": int(m.level.notna().sum()),
          "share_found": round(float(m.level.notna().mean()), 3), "by_level": m.level.value_counts().to_dict(),
          "nam_pairs_where_ticker_has_my_list": len(cov), "share_found_there": round(float(cov.level.notna().mean()), 3),
          "nam_holder_or_person_pairs": int(m.nam_is_holder_or_person.sum()),
          "nam_subsidiary_like_pairs": int((~m.nam_is_holder_or_person).sum()),
          "found_correct_subsidiary_like": int((m.level.notna() & (m.hand_ok == True) & ~m.nam_is_holder_or_person).sum()),
          "share_found_correct_subsidiary_like": round(float((m.level.notna() & (m.hand_ok == True))[~m.nam_is_holder_or_person].mean()), 3),
          "non_exact_matches_hand_ok": f"{int((m.level.isin(['brand', 'fuzzy']) & (m.hand_ok == True)).sum())}/{int(m.level.isin(['brand', 'fuzzy']).sum())}",
          "holders_found_correct": int((m.level.notna() & (m.hand_ok == True) & m.nam_is_holder_or_person).sum()),
          "holders_found_correct_list": sorted(f"{t} | {x}" for t, x in zip(m[m.level.notna() & (m.hand_ok == True) & m.nam_is_holder_or_person].ticker, m[m.level.notna() & (m.hand_ok == True) & m.nam_is_holder_or_person].nam_name)),
          "my_ticker_unlisted_entities": int(sum(len({v for v in d.values()}) for d in mine.values())),
          "tickers_nam_without_my_list": sorted(set(m[~m.ticker_has_my_list].ticker))}
    rep = {"ticker_ticker": tt, "ticker_unlisted": tu,
           "method": "khớp trong cùng mã: exact (agree.key + bỏ dấu + bỏ từ pháp lý; hoặc bỏ dấu cách; hoặc cùng tập từ; có tên ngắn trong ngoặc kép) > brand (1 từ >= 5 ký tự) > difflib ratio >= 0.90 (cả hai >= 12 ký tự)"}
    (M / "agreement_own.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
