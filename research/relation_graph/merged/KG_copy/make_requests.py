"""B3: cắt bài tin thành lô cho LLM trích quan hệ (chỉ câu có nhắc thực thể, không kèm mã được gán để giữ mù).

python KG/make_requests.py dev   -> KG/data/rel/req/dev_*.json   (60 bài đầu của gold300, chỉnh prompt)
python KG/make_requests.py gold  -> gold_*.json (240 bài còn lại)
python KG/make_requests.py bctn  -> bctn_*.json (trang BCTN có nhắc mã khác + từ khoá quan hệ, 12 trang/lô)
python KG/make_requests.py news  -> news_*.json (bài 2-5 mã, bỏ bài lặp, trừ bài gold)
Dùng lại alias_map của B0. Không đọc giá hay nhãn.
"""
import json
import re
import sys

import unicodedata

import pandas as pd

from build_article_entity import OUT, SRC, alias_map

PEOPLE = ["Phạm Nhật Vượng", "Nguyễn Thị Phương Thảo", "Đoàn Nguyên Đức", "Bầu Đức", "Đặng Thành Tâm", "Hồ Hùng Anh", "Nguyễn Đăng Quang",
          "Đỗ Quang Hiển", "Bùi Thành Nhơn", "Trần Đình Long", "Trương Gia Bình"]
ORGS = ["VinFast", "PVN", "Petrovietnam", "SCIC", "Sovico", "Vạn Thịnh Phát", "Gelex", "Thaco", "THACO", "T&T", "FLC"]
COMMO = ["giá dầu", "giá thép", "quặng sắt", "giá khí", "giá ure", "phốt pho", "cước vận tải"]
MAX_CHARS, BATCH = 2600, 30


def excerpt(title, content, rx):
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", content or "") if x.strip()]
    keep, n = [], 0
    for i, s in enumerate(sents):
        if i < 2 or rx.search(s):
            if n + len(s) > MAX_CHARS:
                break
            keep.append(s)
            n += len(s)
    return {"title": title, "text": " ".join(keep)}


def write(kind, recs, size):
    for sub in ("req", "out"):
        (OUT / "rel" / sub).mkdir(parents=True, exist_ok=True)
    base = max([int(f.name.split("_")[1][:3]) + 1 for f in (OUT / "rel/out").glob(f"{kind}_*.P.json")] or [0]) 
    for f in (OUT / "rel/req").glob(f"{kind}_*.json"):
        if int(f.stem.split("_")[1]) >= base:
            f.unlink()
    for i in range(0, len(recs), size):
        (OUT / f"rel/req/{kind}_{base + i // size:03d}.json").write_text(json.dumps(recs[i:i + size], ensure_ascii=False, indent=0))
    print(kind, len(recs), "mục,", -(-len(recs) // size), "lô,", sum(len(r["text"]) + len(r["title"]) for r in recs) // 3, "token ước")


def bctn():
    c = pd.read_parquet(OUT / "bctn_candidates.parquet")
    c = c[c[["sub", "holder", "related", "person", "credit"]].any(axis=1)].drop_duplicates(["a", "year", "page"])
    recs = [{"id": f"{r.a}_{r.year}_{r.page}", "title": f"Báo cáo thường niên của {r.a} năm {r.year}, trang {r.page}",
             "text": unicodedata.normalize("NFC", (OUT / f"bctn_pages/{r.a}/{r.year}/qwen_pages/page_{r.page:03d}.md").read_text(errors="ignore"))[:9000]}
            for r in c.sample(frac=1, random_state=47).itertuples()]
    done = {r["id"] for f in (OUT / "rel/out").glob("bctn_*.P.json") for r in json.loads((OUT / "rel/req" / (f.name.split(".")[0] + ".json")).read_text())}
    write("bctn", [r for r in recs if r["id"] not in done], 12)


VERB = re.compile(r"góp vốn|vốn góp|cổ phần|cổ đông|công ty con|công ty mẹ|công ty liên kết|thành viên|sở hữu|nắm giữ|thoái vốn|mua lại|sáp nhập"
                  r"|phát hành riêng lẻ|vay|tín dụng|tài trợ|bảo lãnh|thế chấp|trái phiếu|dư nợ|cung cấp|cung ứng|hợp đồng|hợp tác|đối tác|liên doanh"
                  r"|cạnh tranh|đầu vào|chủ tịch|chủ đầu tư|bán cho|thuộc tập đoàn|thế chân|tiền gửi phong tỏa"
                  r"|(?:mua|bán|chuyển nhượng|thoái|nắm)[^.]{0,60}cổ ph(?:iếu|ần)", re.I)


def tier1(recs, rx, al):
    """Bậc 1: bài có câu nhắc >= 2 mã trong 48 mã (đã biết) kèm động từ quan hệ."""
    def ok(r):
        return any(VERB.search(s) and len({al[x] for x in rx.findall(s) if x in al} - {None}) >= 2
                   for s in re.split(r"(?<=[.!?])\s+", r["title"] + ". " + r["text"]))
    return [r for r in recs if ok(r)]


def main(kind):
    if kind == "bctn":
        return bctn()
    a = pd.read_parquet(OUT / "article_entity.parquet")
    u = a[a.in_universe]
    rx = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, sorted(list(alias_map(sorted(u.ticker.unique()))) + PEOPLE + ORGS + COMMO, key=len, reverse=True))) + r")(?!\w)")
    gold = pd.read_parquet(OUT / "gold300_blind.parquet").article_id.tolist()
    d = pd.read_parquet(SRC, columns=["article_id", "url", "title", "content", "is_useful", "is_cluster_head_causal"])
    if kind == "news":
        n = u[u.by_llm | u.is_assigned].groupby("article_id").ticker.nunique()
        d = d[d.is_useful & d.is_cluster_head_causal & d.article_id.isin(n[n.between(2, 5)].index) & ~d.article_id.isin(gold)]
        d = d.drop_duplicates("url").assign(k=d.title.str.lower().str.replace(r"\W+", "", regex=True)).drop_duplicates("k")
    else:
        d = d.set_index("article_id").loc[gold[:60] if kind == "dev" else gold[60:]].reset_index()
    recs = [{"id": int(r.article_id), **excerpt(r.title, r.content, rx)} for r in d.itertuples()]
    if kind == "news":
        done = {r["id"] for f in (OUT / "rel/out").glob("news_*.P.json") for r in json.loads((OUT / "rel/req" / (f.name.split(".")[0] + ".json")).read_text())}
        recs = [r for r in recs if r["id"] not in done]
        recs = tier1(recs, rx, alias_map(sorted(u.ticker.unique())))
    write(kind, recs, BATCH)


if __name__ == "__main__":
    main(sys.argv[1])
