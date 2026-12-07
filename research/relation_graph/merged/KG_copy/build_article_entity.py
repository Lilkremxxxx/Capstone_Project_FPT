"""B0: bảng nhiều-nhiều bài tin x mã (sửa lỗi khử trùng URL chỉ giữ một mã).

python KG/build_article_entity.py  ->  KG/data/article_entity.parquet, KG/data/b0_report.json
Đã tìm để dùng lại: mentioned_tickers (LLM Phase 2, có sẵn trong raw_llm_json, chưa bước nào dùng), company_aliases.json (ESG).
Không đọc giá hay nhãn. Không sửa News/.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = Path("D:/Learning/FPT/Semester 9/AI Capstone/news_daily_pc1/News/v2/data_v2_4/full_canonical_news_v2_4.parquet")  # [PC1 copy fix] md5 = minipc Data_Folder copy
OUT = Path(__file__).resolve().parent / "data"  # [PC1 copy fix] was ROOT / "KG/data"

# Tên dài hơn phải thắng tên ngắn: "FPT Shop" là FRT, không phải FPT. None = bỏ (không phải công ty trong 48 mã).
OVERRIDE = {"FPT Shop": "FRT", "FPT Retail": "FRT", "FPT Long Châu": "FRT", "Long Châu": "FRT",
            "Vincom Retail": "VRE", "Vinhomes": "VHM", "Vingroup": "VIC", "Novaland": "NVL", "Sacombank": "STB",
            "Techcombank": "TCB", "Vietcombank": "VCB", "VietinBank": "CTG", "BIDV": "BID", "VPBank": "VPB",
            "HDBank": "HDB", "LPBank": "LPB", "LienVietPostBank": "LPB", "Hòa Phát": "HPG", "Hoa Sen": "HSG",
            "Nam Kim": "NKG", "Vinamilk": "VNM", "Masan": "MSN", "Sabeco": "SAB", "Petrolimex": "PLX", "Vietjet": "VJC",
            "Hoàng Anh Gia Lai": "HAG", "Bảo Việt": "BVH", "Đất Xanh": "DXG", "Phát Đạt": "PDR", "Khang Điền": "KDH",
            "Kinh Bắc": "KBC", "Gemadept": "GMD", "Thế Giới Di Động": "MWG", "Thế giới Di động": "MWG",
            "VNDirect": "VND", "VNDIRECT": "VND", "Vietcap": "VCI", "Tân Tạo": "ITA", "FPT Securities": None,
            "FPTS": None, "FPT Capital": None, "Chứng khoán Bảo Việt": None, "BVSC": None, "Masan Consumer": None,
            "Masan High-Tech Materials": None, "VND/": None, "VP Bank": "VPB", "HD Bank": "HDB", "LP Bank": "LPB", "MBBank": "MBB", "MB Bank": "MBB", "Ngân hàng Quân đội": "MBB",
            "Ngân hàng TMCP Quân đội": "MBB", "MB": "MBB", "HAGL": "HAG", "Hóa chất Đức Giang": "DGC", "Đạm Cà Mau": "DCM",
            "Đạm Phú Mỹ": "DPM", "PV Power": "POW", "PV Drilling": "PVD", "Vietjet Air": "VJC", "Eximbank": None}
AMBIGUOUS = {"GAS", "VND"}  # trùng từ thường / đơn vị tiền: chỉ tính theo tên, không theo ký hiệu trần


def alias_map(universe):
    al = json.loads((Path(__file__).resolve().parent / "config/company_aliases.json").read_text(encoding="utf-8"))  # [PC1 copy fix] copied from minipc Data_Folder/Data_BCTN_ESG
    m = {t: t for t in universe if t not in AMBIGUOUS}
    m |= {al[t]["name"]: t for t in universe if al.get(t, {}).get("name")}
    m |= {"PV GAS": "GAS", "PV Gas": "GAS", "PVGas": "GAS"}
    for k, t in list(m.items()):
        if k.startswith("Ngân hàng TMCP "):
            m |= {k.replace("TMCP", "Thương mại Cổ phần"): t, "Ngân hàng " + k[len("Ngân hàng TMCP "):]: t}
            if k.endswith("Việt Nam"):
                m |= {k[:-len("Việt Nam")] + "VN": t}
    m |= {"Ngân hàng TMCP Phát triển Thành phố Hồ Chí Minh": "HDB", "Ngân hàng TMCP Phát triển TP HCM": "HDB",
          "Ngân hàng TMCP Phát triển TP.HCM": "HDB", "Ngân hàng Thương mại Cổ phần Phát triển Thành phố Hồ Chí Minh": "HDB"}
    return m | OVERRIDE


def finder(universe):
    """Hàm s -> {mã}. Tên dài (> 8 ký tự, như "Ngân hàng TMCP Ngoại Thương Việt Nam") so không phân biệt hoa thường; ký hiệu mã giữ nguyên hoa thường."""
    m = alias_map(universe)
    alt = lambda ks: r"(?<!\w)(" + "|".join(map(re.escape, sorted(ks, key=len, reverse=True))) + r")(?!\w)"
    rx, lo = re.compile(alt(m)), {k.lower(): v for k, v in m.items() if len(k) > 8}
    rxi = re.compile(alt(lo), re.I)
    return lambda t: ({m[x] for x in rx.findall(t)} | {lo[x.lower()] for x in rxi.findall(t)}) - {None}


def main():
    d = pd.read_parquet(SRC, columns=["article_id", "url", "ticker", "publish_time", "effective_trade_date", "effective_session",
                                      "title", "content", "is_useful", "target_entity_role", "raw_llm_json"])
    U = sorted(d["ticker"].unique())
    m = alias_map(U)
    rx = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, sorted(m, key=len, reverse=True))) + r")(?!\w)")
    rows = []
    for r in d.itertuples(index=False):
        head = r.title or ""
        in_title = {m[x] for x in rx.findall(head)} - {None}
        in_text = in_title | ({m[x] for x in rx.findall(r.content or "")} - {None})
        llm = set()
        if isinstance(r.raw_llm_json, str):
            llm = {str(x).upper().strip() for x in json.loads(r.raw_llm_json)["scope_and_tickers"].get("mentioned_tickers") or []}
        for t in {r.ticker} | in_text | llm:
            rows.append((r.article_id, r.url, t, r.publish_time, r.effective_trade_date, r.effective_session, t in U,
                         t == r.ticker, r.target_entity_role if t == r.ticker else None, t in llm, t in in_text,
                         t in in_title, r.is_useful))
    e = pd.DataFrame(rows, columns=["article_id", "url", "ticker", "publish_time", "effective_trade_date", "effective_session",
                                    "in_universe", "is_assigned", "assigned_role", "by_llm", "by_text", "in_title", "article_useful"])
    # bài xuất hiện nhiều dòng (tin hằng ngày, khóa url+ticker): gộp theo url
    k = e.groupby("url").ticker.nunique()
    assert not e.duplicated(["article_id", "ticker"]).any()
    OUT.mkdir(exist_ok=True)
    e.to_parquet(OUT / "article_entity.parquet", index=False)
    x = e[e.in_universe & ~e.is_assigned]
    rep = {"articles": int(len(d)), "links": int(len(e)), "links_universe_new": int(len(x)),
           "new_by_both": int((x.by_llm & x.by_text).sum()), "new_llm_only": int((x.by_llm & ~x.by_text).sum()),
           "new_text_only": int((~x.by_llm & x.by_text).sum()), "urls_ge2_entities": float((k >= 2).mean().round(4)),
           "assigned_not_in_text": int((e.is_assigned & ~e.by_text).sum()),
           "by_llm_grounded_in_text": float(x[x.by_llm].by_text.mean().round(4))}
    (OUT / "b0_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
