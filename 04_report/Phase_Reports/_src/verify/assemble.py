"""Assemble phase1.md: hand-written body + generated appendix and reference list."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from p1_data import P, THEMES, EXTRA, ref, load

body = open(f"{HERE}/phase1_body.md", encoding="utf8").read().rstrip()
d = load()
ST = {"K": "Khớp", "S": "Đã sửa", "P": "Preprint"}
o = ["", "", "# Phụ lục A. Bảng tóm tắt 48 công trình", "",
     "Bảng A1 giữ thứ tự phiếu đọc, số trong cột đầu cũng là số tài liệu tham khảo. Cột CĐ là chủ đề: " + "; ".join(f"{k}, {v}" for k, v in THEMES.items()) + ". Cột Ý chính tóm tắt theo phiếu đọc, chưa đối chiếu bài gốc. Cột Kiểm cho biết thông tin thư mục sau khi đối chiếu ngày 30–31/10/2026.", "",
     ": Bảng A1. Tóm tắt 48 công trình theo phiếu đọc.", "",
     "| Số | Công trình | Nơi đăng | CĐ | Ý chính | Kiểm |", "|:-|:-----|:----|:-|:----------|:--|"]
for n, (nm, y, v, t, s, sm) in P.items():
    o.append(f"| [{n}] | {nm} ({y}) | {v} | {t} | {sm} | {ST[s]} |")
o += ["", "", "# Tài liệu tham khảo", ""]
refs = [ref(n, d).replace("K. J.L. Koa", "K. J. L. Koa") for n in P] + [f"[{49 + i}] {e}" for i, e in enumerate(EXTRA)]
for r in refs:
    o += ['::: {custom-style="RefItem"}', r, ":::", ""]
md = body + "\n".join(o)
open(f"{ROOT}/phase1.md", "w", encoding="utf8").write(md)

# self-checks: citations resolve, every reference is cited in the body or appendix, forbidden patterns absent
cited = set()
for g in re.findall(r"\[(\d+(?:, \d+)*)\]", body):
    cited |= {int(x) for x in g.split(", ")}
print("cited in body:", len(cited), "not in body:", sorted(set(range(1, 60)) - cited), "out of range:", sorted(x for x in cited if x > 59))
bad = [r"`", "§", "—", r"[A-Za-z]:\\", r"\.py\b", r"\.md\b", r"\.parquet", r"\.json", r"\.docx", "minipc", "PC1", "PC2", "zafkiel", "Lap_", "PC_", r"T-0\d", "sha", r"100\.82", r"\{\{T:",
       "crawler_state", "proxy", "79.515", "82,4%", "618,4", "42,1 ms", "1.840", "1.509", "Boroushaki", "Tiwari", "Gurevych", "Calik", "Hollmann, ", "lopez", "Lopez et", "Acar", "Ding et"]
for b in bad:
    for m in re.finditer(b, md):
        print("HIT", b, repr(md[max(0, m.start() - 40):m.end() + 30]))
print("words", len(md.split()), "refs", len(refs))
