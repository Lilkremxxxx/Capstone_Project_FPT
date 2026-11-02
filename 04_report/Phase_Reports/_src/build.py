"""Build a journal-style report: markdown + generated tables -> docx (pandoc) -> styled docx (python-docx).
Usage: build.py <phaseN> <output.docx>"""
import os, re, subprocess, sys
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "..", "bench")
PANDOC = "C:/ProgramData/anaconda3/Scripts/pandoc.exe"
FONT = "Times New Roman"
FOLD = ["F2023", "F2024", "Fval"]
FOLDN = {"F2023": "2023", "F2024": "2024", "Fval": "2025H1"}
NAME = {"MOM5": "Động lượng 5 phiên", "GroupsOnly_ens5": "MLP nhóm (5 seed)", "PatchTST_ens5": "PatchTST (5 seed)"}
ORDER = ["MOM5", "A_ob", "S_nt", "Q_nt", "MHc", "MHQc", "MHQc_live", "MHX", "MHB", "MHS", "DE_MH", "E_MHQc", "STACK_EQ", "E_Q", "ENS2", "PatchTST_ens5", "GroupsOnly_ens5", "NN_NUM", "NN_NEWS"]
SUB = ["MOM5", "A_ob", "S_nt", "Q_nt", "MHc", "MHQc", "MHQc_live", "PatchTST_ens5"]


def f(x, n=3, sign=False):
    s = f"{x:+.{n}f}" if sign else f"{x:.{n}f}"
    return s.replace(".", ",").replace("-", "−")


def nm(m):
    return NAME.get(m, m).replace("_", "\\_")


def bold(m, s):
    return f"**{s}**" if m in ("MHQc", "MHQc_live") else s


def t_bench():
    r, m = pd.read_csv(f"{B}/bench_dev.csv"), pd.read_csv(f"{B}/bench_mean.csv").set_index("model")
    o = [": Bảng 14. Benchmark hài hòa trên dev. AUC UP/DOWN trên hạng trong ngày, KTC 95% bootstrap khối 5 phiên. Δ là chênh lệch trung bình so với MHQc.", "",
         "| Mô hình | 2023 | 2024 | 2025H1 | TB [KTC 95%] | Năm tệ nhất | Δ so MHQc [KTC 95%] |", "|:-----|:--|:--|:--|:------|:--|:------|"]
    for k in ORDER:
        g = r[r.model == k].set_index("fold")
        a = m.loc[k]
        d = "" if k == "MHQc" else f"{f(a.dMHQc, 4, True)} [{f(a.d_lo, 3, True)}; {f(a.d_hi, 3, True)}]"
        o.append(f"| {bold(k, nm(k))} | {f(g.auc[FOLD[0]])} | {f(g.auc[FOLD[1]])} | {f(g.auc[FOLD[2]])} | {bold(k, f(a.auc) + ' [' + f(a.lo) + '; ' + f(a.hi) + ']')} | {f(a.worst)} | {d} |")
    return "\n".join(o)


def t_rank():
    r = pd.read_csv(f"{B}/bench_dev.csv")
    o = [": Bảng 15. Rank-IC theo ngày trên dev, KTC 95% và thống kê t đã tính đến nhãn chồng lấn.", "",
         "| Mô hình | 2023: IC [KTC] | t | 2024: IC [KTC] | t | 2025H1: IC [KTC] | t |", "|:-----|:------|:-|:------|:-|:------|:-|"]
    for k in SUB:
        g = r[r.model == k].set_index("fold")
        c = []
        for x in FOLD:
            c += [f"{f(g.ic[x], 3, True)} [{f(g.ic_lo[x], 3, True)}; {f(g.ic_hi[x], 3, True)}]", f(g.ic_t[x], 2)]
        o.append(f"| {bold(k, nm(k))} | " + " | ".join(c) + " |")
    return "\n".join(o)


def t_econ():
    r = pd.read_csv(f"{B}/bench_dev.csv")
    o = [": Bảng 16. Chênh excess 5 phiên giữa nhóm 20% điểm cao và thấp trên dev (điểm %), Sharpe năm hóa khi cân bằng lại mỗi 5 phiên, vòng quay mỗi chân và phí khứ hồi hòa vốn (điểm %).", "",
         "| Mô hình | Năm | Chênh [KTC 95%] | Sharpe | Vòng quay | Hòa vốn |", "|:-----|:--|:-------|:--|:--|:--|"]
    for k in ["A_ob", "S_nt", "MHc", "MHQc", "MHQc_live"]:
        g = r[r.model == k].set_index("fold")
        for x in FOLD:
            o.append(f"| {bold(k, nm(k))} | {FOLDN[x]} | {f(g.ls[x], 2, True)} [{f(g.ls_lo[x], 2, True)}; {f(g.ls_hi[x], 2, True)}] | {f(g.sharpe[x], 2)} | {f(g.turnover[x], 2)} | {f(g.breakeven_rt[x], 2)} |")
    return "\n".join(o)


def t_class():
    r = pd.read_csv(f"{B}/bench_dev.csv")
    o = [": Bảng 17. Các chỉ số phân lớp trên dev cho mô hình có xác suất. Tỷ lệ lớp lớn nhất (UP) là 36,1 / 37,0 / 37,9%; log-loss đoán đều là 1,0986.", "",
         "| Mô hình | Độ chính xác 2023 / 2024 / 2025H1 | MCC | Macro-F1 | Log-loss |", "|:-----|:-------|:------|:------|:------|"]
    for k in ["A_ob", "S_nt", "Q_nt", "E_Q", "ENS2", "PatchTST_ens5", "GroupsOnly_ens5", "NN_NUM", "NN_NEWS"]:
        g = r[r.model == k].set_index("fold")
        c = [" / ".join(f(g[col][x], 3) for x in FOLD) for col in ("acc", "mcc", "macro_f1", "logloss")]
        o.append(f"| {nm(k)} | " + " | ".join(c) + " |")
    return "\n".join(o)


def t_sel():
    s = pd.read_csv(f"{B}/bench_selective.csv")
    o = [": Bảng 20. Dự đoán chọn lọc của MHQc trên dev. Tỷ lệ đúng tính trên mẫu không FLAT.", "",
         "| Độ phủ | AUC 2023 | AUC 2024 | AUC 2025H1 | Đúng 2023 | Đúng 2024 | Đúng 2025H1 |", "|:--|:--|:--|:--|:--|:--|:--|"]
    for c in [1.0, .8, .6, .4, .2]:
        g = s[s.coverage == c].set_index("fold")
        o.append(f"| {int(c * 100)}% | " + " | ".join(f(g.auc[x]) for x in FOLD) + " | " + " | ".join(f(g.hit[x] * 100, 1) + "%" for x in FOLD) + " |")
    return "\n".join(o)


TABLES = dict(bench=t_bench, rank=t_rank, econ=t_econ, cls=t_class, sel=t_sel)


def set_font(run, size=None, bold=None, italic=None, color=None):
    run.font.name = FONT
    rp = run._element.get_or_add_rPr()
    rf = rp.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rp.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)


def style_font(doc, name, size, bold=None, italic=None, align=None, before=None, after=None, line=None, color="000000", keep=None):
    st = next((x for x in doc.styles if x.name == name), None)
    if st is None:
        return
    st.font.name = FONT; st.font.size = Pt(size)
    rp = st.element.get_or_add_rPr()
    rf = rp.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rp.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    if bold is not None: st.font.bold = bold
    if italic is not None: st.font.italic = italic
    st.font.color.rgb = RGBColor.from_string(color)
    pf = st.paragraph_format
    if align is not None: pf.alignment = align
    if before is not None: pf.space_before = Pt(before)
    if after is not None: pf.space_after = Pt(after)
    if line is not None: pf.line_spacing = line
    if keep is not None: pf.keep_with_next = keep


def borders(tbl):
    """Three-line journal table: top, under header, bottom."""
    pr = tbl._tbl.tblPr
    old = pr.find(qn("w:tblBorders"))
    if old is not None: pr.remove(old)
    b = OxmlElement("w:tblBorders")
    for edge, sz in (("top", 10), ("bottom", 10)):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000"); b.append(e)
    pr.append(b)
    for c in tbl.rows[0].cells:
        tp = c._tc.get_or_add_tcPr()
        tb = OxmlElement("w:tcBorders"); e = OxmlElement("w:bottom"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000"); tb.append(e); tp.append(tb)


def fix_widths(tbl, total=9400):
    """Explicit fixed layout: column width grows with its longest cell, bounded."""
    rows = [tr.findall(qn("w:tc")) for tr in tbl._tbl.findall(qn("w:tr"))]
    cols = max(len(r) for r in rows)
    mx = [0] * cols
    for row in rows:
        for i, tc in enumerate(row):
            txt = "".join(t.text or "" for t in tc.iter(qn("w:t")))
            mx[i] = max(mx[i], max((len(w) for w in txt.split()), default=0) * 2.2, min(len(txt), 70))
    w = [max(v, 7) ** 0.85 for v in mx]
    w = [int(total * v / sum(w)) for v in w]
    pr = tbl._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        o = pr.find(qn(tag))
        if o is not None: pr.remove(o)
    t = OxmlElement("w:tblW"); t.set(qn("w:w"), str(sum(w))); t.set(qn("w:type"), "dxa"); pr.append(t)
    l = OxmlElement("w:tblLayout"); l.set(qn("w:type"), "fixed"); pr.append(l)
    grid = tbl._tbl.find(qn("w:tblGrid"))
    if grid is None:
        grid = OxmlElement("w:tblGrid"); pr.addnext(grid)
    for g in list(grid):
        grid.remove(g)
    for v in w:
        g = OxmlElement("w:gridCol"); g.set(qn("w:w"), str(v)); grid.append(g)
    for row in rows:
        for tc, v in zip(row, w):
            tp = tc.get_or_add_tcPr()
            o = tp.find(qn("w:tcW"))
            if o is not None: tp.remove(o)
            e = OxmlElement("w:tcW"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); tp.insert(0, e)


def style_docx(path):
    d = Document(path)
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = Cm(2.2); s.bottom_margin = Cm(2.2)
    J = WD_ALIGN_PARAGRAPH.JUSTIFY; L = WD_ALIGN_PARAGRAPH.LEFT; C = WD_ALIGN_PARAGRAPH.CENTER
    style_font(d, "Normal", 11, line=1.12)
    for nmz in ("Body Text", "First Paragraph", "Compact"):
        style_font(d, nmz, 11, align=J if nmz != "Compact" else None, before=0, after=6 if nmz != "Compact" else 0, line=1.12)
    style_font(d, "Heading 1", 12.5, bold=True, align=L, before=14, after=6, keep=True)
    style_font(d, "Heading 2", 11.5, bold=True, italic=False, align=L, before=10, after=4, keep=True)
    style_font(d, "Heading 3", 11, bold=True, italic=True, align=L, before=8, after=3, keep=True)
    style_font(d, "Table Caption", 10, bold=False, italic=False, align=L, before=10, after=4, keep=True)
    style_font(d, "Image Caption", 10, italic=False, align=C, before=2, after=10)
    style_font(d, "Captioned Figure", 10, align=C, before=8, after=2, keep=True)
    style_font(d, "ReportTitle", 17, bold=True, align=C, before=0, after=6, line=1.1)
    style_font(d, "ReportSub", 12, italic=True, align=C, before=0, after=4)
    style_font(d, "ReportAuthor", 10.5, align=C, before=0, after=10)
    style_font(d, "AbstractHead", 11, bold=True, align=L, before=6, after=3)
    style_font(d, "AbstractBody", 10.5, align=J, before=0, after=6, line=1.08)
    style_font(d, "RefItem", 10, align=L, before=0, after=3, line=1.05)
    for tb in d.tables:
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        fix_widths(tb)
        borders(tb)
        for ri, row in enumerate(tb.rows):
            tr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); tr.append(cs)
            if ri == 0:
                h = OxmlElement("w:tblHeader"); tr.append(h)
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1); p.paragraph_format.line_spacing = 1.0
                    p.alignment = L
                    for r in p.runs:
                        set_font(r, 9, bold=True if ri == 0 else None)
    # page number field in the footer
    p = s.footer.paragraphs[0]; p.alignment = C
    r = p.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag)
        else:
            e = OxmlElement("w:instrText"); e.text = txt
        r._r.append(e)
    set_font(r, 10)
    d.core_properties.title = "FinSTAR"; d.core_properties.author = "Nhóm đồ án FinSTAR"
    d.save(path)


def main():
    name, out = sys.argv[1], sys.argv[2]
    md = open(f"{HERE}/{name}.md", encoding="utf8").read()
    md = re.sub(r"\{\{T:(\w+)\}\}", lambda m: TABLES[{"class": "cls"}.get(m.group(1), m.group(1))](), md)
    tmp = f"{HERE}/_{name}.md"
    open(tmp, "w", encoding="utf8").write(md)
    subprocess.run([PANDOC, tmp, "-f", "markdown+pipe_tables+tex_math_dollars+fenced_divs+implicit_figures+table_captions-auto_identifiers", "-t", "docx", "--resource-path", HERE, "-o", out], check=True, cwd=HERE)
    style_docx(out)
    os.remove(tmp)
    print("ok", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
