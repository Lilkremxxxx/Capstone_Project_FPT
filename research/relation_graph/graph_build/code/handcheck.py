"""Hand-check sample: 20 random BCTC subsidiary/associate edges (+ the VRE row of VIC Q2/2024) vs the raw PDF page.

Step 1 (graph venv):   python code/handcheck.py sample      -> out/handcheck_sample.csv + list of PDFs to copy
Step 2 (anaconda, has pymupdf):  python code/handcheck.py pages  -> page text + PNG per row in raw/handcheck/
The verdict column is filled by a human/agent reading each page (text or PNG); see METHOD.md for the result.
"""
import re
import sys
from pathlib import Path

GB = Path(__file__).resolve().parents[1]
OUT, HC = GB / "out", GB / "raw" / "handcheck"


def sample():
    import pandas as pd
    e = pd.read_parquet(OUT / "edges.parquet")
    b = e[(e.source == "bctc_notes") & e.rel_type.isin(["subsidiary_of", "associate_of"])]
    s = b.sample(20, random_state=20261201)
    extra = b[(b.src == "VRE") & (b.dst == "VIC") & (b.rel_type == "associate_of")]
    s = pd.concat([s.assign(kind="random"), extra.assign(kind="VRE_Q2_2024_shift")])
    m = s.evidence.str.extract(r"^(?P<file>\S+_full_text\.md) p\.(?P<page>\d+|None)")
    s = s.join(m)
    s["pdf"] = s.file.str.replace(r"^(\w+)_(q\d)_(\d{4})_full_text\.md$",
                                  lambda x: f"{x[1].upper()}/{x[1].upper()}_raw/{x[1].upper()}_{x[2].upper()}_{x[3]}.pdf",
                                  regex=True)
    s[["kind", "src", "dst", "rel_type", "value", "file", "page", "pdf", "evidence"]].to_csv(
        OUT / "handcheck_sample.csv", index=False, encoding="utf-8-sig")
    print("\n".join(sorted(set(s.pdf))))


def pages():
    import csv
    import fitz
    HC.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(OUT / "handcheck_sample.csv", encoding="utf-8-sig")))
    for k, r in enumerate(rows):
        pdf = HC / "pdf" / Path(r["pdf"]).name
        if r["page"] in ("", "None") or not pdf.exists():
            print(k, "missing page/pdf", r["pdf"], r["page"])
            continue
        doc = fitz.open(pdf)
        p = int(r["page"]) - 1
        txt = "\n".join(doc[i].get_text() for i in range(max(0, p), min(len(doc), p + 1)))
        (HC / f"{k:02d}.txt").write_text(txt, encoding="utf-8")
        doc[p].get_pixmap(dpi=110).save(HC / f"{k:02d}.png")
        print(k, r["src"][:45], r["value"], "| text chars:", len(txt.strip()))


if __name__ == "__main__":
    {"sample": sample, "pages": pages}[sys.argv[1]]()
