"""B2a: trang BCTN của mã A có nhắc mã B kèm từ khóa quan hệ -> danh sách trang cần LLM đọc.

python KG/bctn_candidates.py  ->  KG/data/bctn_candidates.parquet
Dùng lại alias_map của build_article_entity.py. Không đọc giá hay nhãn.
"""
import re

import pandas as pd

import unicodedata

from build_article_entity import OUT, alias_map, finder

KW = {"sub": r"công ty con|công ty liên kết|tỷ lệ (?:sở hữu|lợi ích|biểu quyết)", "holder": r"cổ đông lớn|cổ đông chiến lược|công ty mẹ",
      "related": r"bên liên quan|người có liên quan|bên có liên quan", "person": r"thành viên HĐQT|thành viên Hội đồng [Qq]uản trị|Chủ tịch",
      "credit": r"khoản vay|vay ngân hàng|trái phiếu|hạn mức tín dụng|bảo lãnh", "trade": r"khách hàng|nhà cung cấp|hợp đồng|đối tác"}


def main():
    U = sorted(pd.read_parquet(OUT / "article_entity.parquet", columns=["ticker", "in_universe"]).query("in_universe").ticker.unique())
    m = alias_map(U)
    find = finder(U)
    rx = {t: re.compile("|".join(re.escape(k) for k, v in m.items() if v == t), re.I) for t in U}
    rows = []
    for f in sorted((OUT / "bctn_pages").glob("*/*/qwen_pages/page_*.md")):
        a, year, page = f.parts[-4], int(f.parts[-3]), int(f.stem[5:])
        s = unicodedata.normalize("NFC", f.read_text(errors="ignore"))
        for b in find(s) - {a}:
            win = " ".join(s[max(0, i.start() - 400):i.end() + 400] for i in rx[b].finditer(s))
            rows.append((a, year, page, b, len(s), *[bool(re.search(p, win, re.I)) for p in KW.values()]))
    c = pd.DataFrame(rows, columns=["a", "year", "page", "b", "n_chars", *KW])
    c.to_parquet(OUT / "bctn_candidates.parquet", index=False)
    print(len(c), "cặp trang", c[["a", "b"]].drop_duplicates().shape[0], "cặp mã", c[["a", "year", "page"]].drop_duplicates().shape[0], "trang", c.a.nunique(), "mã")
    k = c[c[["sub", "holder", "related", "person", "credit"]].any(axis=1)]
    print("có từ khóa quan hệ:", k[["a", "b"]].drop_duplicates().shape[0], "cặp mã", k[["a", "year", "page"]].drop_duplicates().shape[0], "trang",
          k.drop_duplicates(["a", "year", "page"]).n_chars.sum() // 4, "token ước")
    g = k.groupby(["a", "b"]).agg(years=("year", "nunique"), **{w: (w, "sum") for w in KW}).sort_values("years", ascending=False)
    print(g[g["sub"] | g["holder"] > 0].head(30).to_string())
    print("thiếu BCTN:", sorted(set(U) - set(c.a)))


if __name__ == "__main__":
    main()
