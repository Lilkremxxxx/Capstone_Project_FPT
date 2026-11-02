# FinSTAR-Data Scientific Papers Package

> **02/11/2026:** `FinSTAR_Springer_RIVF_Paper.md` and `paper_springer_lncs.tex` gained a short section "Downstream Model Results (Summary)" (head 1 AUC test 0.520 [0.497; 0.544], head 2 C1–C7 97.4%). The PDFs in `output/` were **not** regenerated and still describe the data pipeline only.


This directory (`/paper`) contains all research papers, LaTeX source codes, Python PDF compilation engines, and publication-ready PDF builds for **FinSTAR-Data**. It is situated parallel to `/Report` in the project repository.

---

## Directory Organization

```
Capstone_Project_FPT/
├── paper/                                  # Research Papers Workspace (parallel to /Report)
│   ├── generate_pdf_6pages.py              # Single-column PDF generator (Springer LNCS, 6 pages)
│   ├── generate_pdf_ieee_bigcomp.py        # Two-column IEEE PDF generator (IEEE BigComp 2027, up to 8 pages)
│   ├── generate_pdf_icaess.py              # Two-column SCITEPRESS PDF generator (ICAESS 2026)
│   ├── generate_pdf_comnetsat.py           # Two-column IEEE PDF generator (IEEE ComNetSat 2026, 4-7 pages)
│   ├── paper_springer_lncs.tex             # LaTeX source code for Springer LNCS / CCIS (RIVF)
│   ├── paper_ieee_bigcomp.tex              # LaTeX source code for IEEE BigComp 2027 (IEEEtran)
│   ├── paper_icaess_scitepress.tex         # LaTeX source code for ICAESS 2026 (SCITEPRESS)
│   ├── paper_comnetsat_ieee.tex            # LaTeX source code for IEEE ComNetSat 2026 (DSAI Track)
│   ├── FinSTAR_Springer_RIVF_Paper.md      # Full Markdown manuscript (Springer format)
│   ├── README.md                           # This documentation catalog
│   └── output/                             # Generated publication-ready outputs
│       ├── FinSTAR_Data_Paper_Springer_6pages.pdf      # Springer 6-page PDF (0 headers, 0 footers)
│       ├── FinSTAR_Data_Paper_IEEE_BigComp_8pages.pdf  # IEEE BigComp 2-column PDF (up to 8 pages)
│       ├── FinSTAR_Data_Paper_ICAESS_SCITEPRESS.pdf    # ICAESS SCITEPRESS 2-column PDF (up to 20 pages)
│       ├── FinSTAR_Data_Paper_IEEE_ComNetSat_2026.pdf  # IEEE ComNetSat 6-page PDF (DSAI Track, 0 headers/footers)
│       └── FinSTAR_Data_Paper.pdf                      # Master compiled paper copy
└── Report/                                 # Capstone Project Reports and Documentation
```

---

## 1. Springer LNCS / CCIS Edition (Target: RIVF)
* **Venue:** IEEE/Springer RIVF 2026 (Springer CCIS / LNCS series).
* **Format:** Springer LNCS single-column academic format.
* **Length:** Exactly **6 pages** (all pages balanced, references on page 6).
* **Source LaTeX:** `paper_springer_lncs.tex`
* **Python Generator:** `python generate_pdf_6pages.py`
* **Output PDF:** `output/FinSTAR_Data_Paper_Springer_6pages.pdf`
* **Key Characteristics:** 
  - Strictly **0 running headers** and **0 footers / page numbers** per author instruction.
  - No lines of code, no environment variables.
  - Complete 3-tier database architecture (PostgreSQL `fin_cap`, SQLite `crawler_state.db`, Parquet lakehouse, NumPy `windows.npy`).
  - Authors: `Nguyen Nhat Bang1, Doan Minh Tuan1, Vu The Dien1, Dang Phuong Nam1` (FPT University).

---

## 2. IEEE BigComp 2027 Edition (Target: IEEE BigComp)
* **Venue:** 14th IEEE International Conference on Big Data and Smart Computing (IEEE BigComp 2027).
* **Format:** Official IEEE two-column conference proceedings style (`IEEEtran.cls`).
* **Length:** Regular/Full Research Paper (up to **8 pages**).
* **Source LaTeX:** `paper_ieee_bigcomp.tex`
* **Python Generator:** `python generate_pdf_ieee_bigcomp.py`
* **Output PDF:** `output/FinSTAR_Data_Paper_IEEE_BigComp_8pages.pdf`
* **Key Characteristics:**
  - Official IEEE 2-column format with standard column dimensions (width: 3.5 in / 248 pt, gap: 0.25 in / 26 pt).
  - Strictly **0 running headers** and **0 footers** (IEEE submission standard).
  - All 5 engineering pillars, 3 comprehensive tables (Table I, Table II, Table III), mathematical equations (1)-(3), and 20 verified IEEE citations.

---

## 3. ICAESS 2026 / SCITEPRESS Edition (Target: ICAESS)
* **Venue:** 8th International Conference on Applied Economics and Social Science (ICAESS 2026, Politeknik Negeri Batam, Indonesia, on EDAS).
* **Publisher:** **SCITEPRESS** (Science and Technology Publications).
* **Format:** SCITEPRESS official A4 2-column format (`\documentclass[a4paper,twoside]{article}`, `\usepackage{SCITEPRESS}`, Times Roman).
* **Length:** Up to **20 pages** (compiled version is 7 pages, rich in experimental results, audit tables, and forensic methodology).
* **Source LaTeX:** `paper_icaess_scitepress.tex`
* **Python Generator:** `python generate_pdf_icaess.py`
* **Output PDF:** `output/FinSTAR_Data_Paper_ICAESS_SCITEPRESS.pdf`
* **Key Characteristics:**
  - Standard SCITEPRESS layout: Top frame for Title, Authors, Affiliation, Abstract (70-200 words), Keywords; two columns below (width 75 mm, separation 8 mm, top margin 3.3 cm, bottom margin 4.2 cm).
  - Strictly **0 running headers** and **0 footers / page numbers** (SCITEPRESS template rule: publisher adds them electronically during final proceedings production).
  - Complete author block: `Nguyen Nhat Bang1, Doan Minh Tuan1, Vu The Dien1, Dang Phuong Nam1` (FPT University, Vietnam).
  - Zero code snippets, zero environment variable references.
  - Comprehensive explanation of all 5 multimodal data pillars, 3-tier database architecture, mathematical formulation, forensic failure mode taxonomy, and 20 references in SCITEPRESS/Harvard format.

---

## 4. IEEE ComNetSat 2026 Edition (Target: ComNetSat - Data Science & AI Track)
* **Venue:** IEEE International Conference on Communication, Networks and Satellite (IEEE COMNETSAT 2026, on EDAS).
* **Track:** **Data Science and Artificial Intelligence (DSAI)** (Big Data Technologies, Deep Learning, Multimodal Fusion).
* **Proceedings:** **IEEE Xplore Proceedings** (ISBN: 979-8-3195-4153-6, Online ISSN: 2689-8004).
* **Format:** Official IEEE 2-column format on **A4 page** (`\documentclass[conference,a4paper]{IEEEtran}`).
* **Length:** Exactly **5 filled pages** (ComNetSat strict limit: 4 to 7 pages. Calibrated to pass EDAS FAQ 1092 `minpages >= 4` with every single page ending within 0.29 in of nominal bottom margin).
* **Paper Title:** `FinSTAR-Data: An Auditable, Leakage-Resistant Multimodal Data Engineering Pipeline for Quantitative Finance in Emerging Markets`
* **Source LaTeX:** `paper_comnetsat_ieee.tex`
* **Python Generator:** `python generate_pdf_comnetsat.py`
* **Output PDF:** `output/FinSTAR_Data_Paper_IEEE_ComNetSat_2026.pdf`
* **Key Characteristics:**
  - Standard IEEE A4 2-column layout (Left/Right margins 1.57 cm, Top margin 1.9 cm, Bottom margin 2.5 cm, Column gap 18.27 pt, Column width 244 pt).
  - Strictly **0 running headers, 0 footers, 0 page numbers** (IEEE ComNetSat camera-ready requirement).
  - Authors: `Nguyen Nhat Bang, Dang Phuong Nam, Doan Minh Tuan, Dien Vu` (Department of Artificial Intelligence, FPT University, Hanoi, Vietnam; exactly aligned with EDAS registered author order).
  - Title and content updated to emphasize **Leakage-Resistant** architecture.
  - Complete 5 multimodal data engineering pillars, 3-tier database architecture (PostgreSQL `fin_cap`, SQLite `crawler_state.db`, Parquet lakehouse, NumPy `windows.npy`), 3 forensic audit tables, mathematical equations (1)-(2), and 20 IEEE citations.
  - **EDAS FAQ 109 Font Embedding:** 100% embedded TrueType subset fonts (`AAAAAA+TimesNewRomanPS...`), eliminating all Type-1 unembedded font errors (`Times-BoldItalic`).
  - **EDAS FAQ 1092 Page Fill Verification:** All 5 pages have bottom margins between 1.04 in and 1.14 in (strictly within allowable tolerance), ensuring 5 fully-filled pages, completely immune to upload rejections.


