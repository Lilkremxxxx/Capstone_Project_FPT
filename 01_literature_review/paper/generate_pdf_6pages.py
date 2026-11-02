import os
import sys
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
import pymupdf

class AcademicCanvas(canvas.Canvas):
    """Custom canvas that draws running headers on pages 2+ but STRICTLY NO FOOTERS and NO PAGE NUMBERS."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        # NOTE: ALL HEADERS, FOOTERS, AND PAGE NUMBERS ARE EXPLICITLY SUPPRESSED PER USER INSTRUCTION
        pass

def build_pdf_6pages(filename, body_leading=12.7, body_fontsize=9.15, space_after_h1=3.5):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=52,
        rightMargin=52,
        topMargin=52,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=14.0,
        leading=17.5,
        alignment=TA_CENTER,
        spaceAfter=9
    )

    author_style = ParagraphStyle(
        'DocAuthors',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=10.0,
        leading=13.5,
        alignment=TA_CENTER,
        spaceAfter=4
    )

    inst_style = ParagraphStyle(
        'DocInst',
        parent=styles['Normal'],
        fontName='Times-Italic',
        fontSize=8.5,
        leading=11.5,
        alignment=TA_CENTER,
        spaceAfter=10
    )

    abstract_style = ParagraphStyle(
        'DocAbstract',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8.7,
        leading=11.8,
        alignment=TA_JUSTIFY,
        leftIndent=15,
        rightIndent=15,
        spaceAfter=5
    )

    keywords_style = ParagraphStyle(
        'DocKeywords',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8.7,
        leading=11.8,
        alignment=TA_LEFT,
        leftIndent=15,
        rightIndent=15,
        spaceAfter=11
    )

    h1_style = ParagraphStyle(
        'DocH1',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=10.8,
        leading=14.0,
        alignment=TA_LEFT,
        spaceBefore=10,
        spaceAfter=space_after_h1,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=9.8,
        leading=12.8,
        alignment=TA_LEFT,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=body_fontsize,
        leading=body_leading,
        alignment=TA_JUSTIFY,
        spaceAfter=4.5
    )

    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=body_fontsize,
        leading=body_leading,
        alignment=TA_JUSTIFY,
        leftIndent=14,
        firstLineIndent=-9,
        spaceAfter=2.5
    )

    math_style = ParagraphStyle(
        'DocMath',
        parent=styles['Normal'],
        fontName='Times-Italic',
        fontSize=9.0,
        leading=12.0,
        alignment=TA_CENTER,
        spaceBefore=4,
        spaceAfter=4
    )

    caption_style = ParagraphStyle(
        'DocCaption',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8.2,
        leading=10.8,
        alignment=TA_CENTER,
        spaceAfter=3.5,
        keepWithNext=True
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=7.7,
        leading=9.8,
        alignment=TA_LEFT
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=7.7,
        leading=9.8,
        alignment=TA_LEFT
    )

    ref_style = ParagraphStyle(
        'DocRef',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=7.9,
        leading=10.4,
        alignment=TA_JUSTIFY,
        leftIndent=16,
        firstLineIndent=-16,
        spaceAfter=2.5
    )

    story = []

    # Title & Frontmatter (NOTE: Authors order exact, NO hyphens, NO email line, NO "Corresponding Author" per user instructions)
    story.append(Paragraph("FinSTAR-Data: An Auditable, Leakage-Free Multimodal Data Engineering Pipeline for Quantitative Finance in Emerging Markets", title_style))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Nguyen Nhat Bang<sup>1</sup>, Doan Minh Tuan<sup>1</sup>, Vu The Dien<sup>1</sup>, Dang Phuong Nam<sup>1</sup>", author_style))
    story.append(Paragraph("<sup>1</sup> Department of Artificial Intelligence, FPT University, Vietnam", inst_style))
    story.append(Spacer(1, 2))

    # Abstract (217 words, compliant with Springer LNCS 150-250 range)
    abstract_text = (
        "<b>Abstract.</b> Quantitative artificial intelligence in emerging equity markets is chronically impaired by upstream "
        "data engineering failures rather than neural architectural deficits. In frontier environments such as Vietnam, historical "
        "time-series data from commercial aggregators suffer from lookahead contamination via backward-adjusted corporate actions, "
        "silent inter-vendor trade volume divergence, and severe subword Byte-Pair Encoding (BPE) fragmentation of multi-digit monetary "
        "values. Furthermore, over 90% of corporate financial disclosures are disseminated as low-resolution, stamped scanned PDFs, "
        "while ESG disclosures are rife with unverified qualitative greenwashing. In this work, we present <b>FinSTAR-Data</b>, an "
        "auditable multimodal data engineering pipeline covering 48 representative equities across 10 economic sectors over a 7-year "
        "horizon (2020-2026). FinSTAR-Data introduces five synchronized engineering pillars: (1) dual-source cell-level reconciliation "
        "of 80,832 OHLCV rows coupled with forward Point-in-Time adjusted prices (adj_close_pit); (2) a strict 14:45 market-close cutoff "
        "Point-in-Time macroeconomic stream filtering 12 clean features and empirically demonstrating the absence of spurious alpha "
        "via 4-fold walk-forward validation; (3) a distributed 3-node Vision-Language Model (VLM) cluster extracting 1,226 quarterly "
        "filings (~60,000 scanned pages) with 100.0% balance-sheet parity; (4) a Vector-First visual screening engine reducing annual "
        "report visual processing by 93.26% on 37,765 pages with an algorithmic Anti-Greenwashing Ceiling (<= 0.60); and (5) a 9-phase news "
        "feature store transforming 78,006 raw articles into 28,321 train-ready samples serializing 10 float scalars to bypass tokenizer "
        "fragmentation. FinSTAR-Data provides an open, reproducible foundation for multimodal quantitative finance in emerging markets."
    )
    story.append(Paragraph(abstract_text, abstract_style))

    keywords_text = "<b>Keywords:</b> Financial Data Engineering - Multimodal AI - Point-in-Time Data - Vision-Language Models - Forensic Auditing - Emerging Markets."
    story.append(Paragraph(keywords_text, keywords_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dddddd"), spaceBefore=2, spaceAfter=7))

    # Section 1: Introduction
    story.append(Paragraph("1. Introduction", h1_style))
    story.append(Paragraph(
        "Empirical machine learning in computational finance and algorithmic trading has shifted dramatically from classical autoregressive "
        "and recurrent architectures toward deep Multimodal Transformers [1, 3, 4, 10]. High-profile benchmarking initiatives including "
        "FinSight [5], FinCall-Surprise [6], and InvestorBench [7] underscore that genuine market intelligence demands the synthesis "
        "of high-frequency structured quantitative time-series with unstructured financial news and corporate disclosures. However, predictive "
        "models routinely experience catastrophic failures upon live market deployment. In quantitative finance, these breakdowns stem from systemic data engineering "
        "pathologies rather than inadequate neural network capacity:",
        body_style
    ))
    story.append(Paragraph("<b>- Lookahead Bias (Data Peeking):</b> The leakage of future information into historical observation timestamps, most prominently through commercial backward-adjusted stock price retrofitting [2, 14]. Aggregators multiply past quotes by future corporate event ratios, allowing models to cheat by observing post-split valuations.", bullet_style))
    story.append(Paragraph("<b>- Survivorship Bias:</b> Pruning insolvent, restructured, or suspended enterprises from training universes, creating an artificial upward drift in backtested performance metrics.", bullet_style))
    story.append(Paragraph("<b>- Subword Tokenizer Fragmentation:</b> Standard Byte-Pair Encoding (BPE) and WordPiece tokenizers shatter multi-digit monetary numbers (e.g., 31,712,000,000,000 VND) into arbitrary lexical shards, destroying continuous metric relationships.", bullet_style))
    story.append(Paragraph("<b>- Document Vision-Extraction Gaps:</b> Over 90% of quarterly filings in emerging markets are published as low-resolution, rotated scanned PDFs bearing physical red stamps, defeating legacy optical character recognition (OCR) systems such as Tesseract.", bullet_style))
    story.append(Paragraph("<b>- Unverified ESG Greenwashing:</b> Corporate sustainability reports frequently feature qualitative pledges lacking third-party assurance or quantifiable greenhouse gas accounting, misleading ESG models.", bullet_style))
    story.append(Paragraph(
        "To resolve these foundational obstacles, we formulate and construct <b>FinSTAR-Data</b>, an end-to-end, forensic, and auditable "
        "multimodal data engineering pipeline tailored for emerging equity markets, using the Vietnamese stock exchange (HOSE and HNX) as a proving ground.",
        body_style
    ))

    # Section 2: Related Work
    story.append(Paragraph("2. Related Work and Emerging Market Benchmarks", h1_style))
    story.append(Paragraph(
        "Recent benchmarks in quantitative artificial intelligence demonstrate the necessity of multimodal feature fusion. "
        "FNSPID [3] integrated S&P 500 trading quotes with vast financial news corpora. Karadas et al. [1] explored price-series and textual "
        "sentiment fusion for equity direction forecasting. In corporate disclosure processing, FinCall-Surprise [6] assembled 2,688 earnings "
        "call transcripts and presentation slides, while Pei et al. [2] developed cross-modal temporal fusion on FTSE 100 constituents. "
        "However, existing benchmarks exhibit three pervasive limitations: (i) they focus almost exclusively on mature Anglo-American markets "
        "(US, UK) with pristine electronic EDGAR filings; (ii) they rely on vendor-adjusted price feeds that inherently encode backward lookahead "
        "bias; and (iii) they lack deterministic forensic accounting balance verification. FinSTAR-Data bridges this gap by providing an "
        "auditable, leakage-free pipeline tailored to the complex regulatory and document realities of emerging markets.",
        body_style
    ))

    # Section 3: Universe & Core Tenets
    story.append(Paragraph("3. Target Universe and Architectural Tenets", h1_style))
    story.append(Paragraph(
        "The target universe covers <b>48 representative equities across 10 major economic sectors</b> continuously observed over a 7-year "
        "horizon (January 2, 2020 - October 5, 2026), encompassing 1,684 trading sessions. To enforce anti-survivorship rigor, the sample "
        "explicitly preserves distressed, restructured, or suspended firms (NVL, HAG, CII, ITA, SBT, BVH). The sector allocation comprises: "
        "<b>Banking (12 tickers):</b> VCB, BID, CTG, TCB, MBB, ACB, VPB, HDB, STB, VIB, SHB, LPB (governed by SBV Circular 49/2014/TT-NHNN); "
        "<b>Real Estate and Infrastructure (7 tickers):</b> VHM, VIC, VRE, KDH, PDR, DXG, KBC; "
        "<b>Steel and Materials (3 tickers):</b> HPG, HSG, NKG; "
        "<b>Technology and Retail (4 tickers):</b> FPT, MWG, FRT, PNJ; "
        "<b>Consumer Goods and Agriculture (3 tickers):</b> VNM, MSN, SAB; "
        "<b>Energy and Utilities (4 tickers):</b> GAS, PLX, POW, PVD; "
        "<b>Chemicals and Fertilizers (3 tickers):</b> DGC, DCM, DPM; "
        "<b>Logistics and Aviation (3 tickers):</b> GMD, HAH, VJC; "
        "<b>Securities (3 tickers):</b> SSI, VND, VCI; and "
        "<b>Restructuring and Survivorship cases (6 tickers):</b> NVL, HAG, BVH, SBT, CII, ITA.",
        body_style
    ))
    story.append(Paragraph(
        "FinSTAR-Data operates under five invariant architectural tenets: (1) <i>Point-in-Time Causal Lock (T<sub>avail</sub>)</i>; "
        "(2) <i>Zero Synthetic Infilling on Suspensions</i> (540 halted sessions preserved as strict NaNs); "
        "(3) <i>Decoupled Float Scalars</i> to protect accounting continuous metrics; "
        "(4) <i>Deterministic Double-Entry Auditing</i> (|Assets - (Liabilities + Equity)| <= 1.0 VND); and "
        "(5) <i>Algorithmic Anti-Greenwashing Ceiling</i> (capping composite ESG scores at <= 0.60 without external audit).",
        body_style
    ))

    # Section 4: Data Crawling & Ingestion Infrastructure
    story.append(Paragraph("4. Data Crawling and Ingestion Infrastructure", h1_style))
    story.append(Paragraph(
        "Data collection in emerging markets cannot rely on standardized institutional APIs. We architected a distributed, resilient ingestion "
        "infrastructure designed to handle rate-limiting, unstructured endpoints, and heterogeneous formats across all five modalities. "
        "The crawling subsystem comprises dedicated protocol workers running asynchronously under strict telemetry and rate enforcement.",
        body_style
    ))

    story.append(Paragraph("4.1 High-Frequency Market Microstructure Scrapers (OHLCV)", h2_style))
    story.append(Paragraph(
        "To avoid single-vendor vulnerabilities and verify pricing veracity, we engineered dual asynchronous scrapers targeting two competing "
        "tier-1 brokerage platforms: Vietcap Securities (REST endpoint: iq.vietcap.com.vn/price-history) and SSI Securities "
        "(iBoard API: iboard-api.ssi.com.vn/statistics/stock-info). Vietcap serves batch history at 1,000 records per page "
        "while SSI pages restrictively at 40 records per request. Scrapers implement asynchronous HTTP client pools "
        "governed by domain-level semaphores with a concurrency limit of 4 parallel streams per host. Each worker dynamically injects randomized User-Agent headers sampled from "
        "a pool of modern desktop Chromium and Gecko signatures, and enforces HTTP/2 multiplexing with TLS ALPN negotiation. Raw JSON responses "
        "are saved immediately alongside ISO-8601 server arrival timestamps and SHA-256 cryptographic hashes for full forensic provenance tracing.",
        body_style
    ))

    story.append(Paragraph("4.2 Macroeconomic Multi-Source Harvesters", h2_style))
    story.append(Paragraph(
        "Macro data collection coordinates 6 diverse domestic and international feeds: (i) State Bank of Vietnam (SBV) central exchange rates "
        "queried through internal Liferay CMS JSON endpoints (content structure ID: 137473); (ii) Ministry of Industry and Trade (MOIT) retail petroleum "
        "regulatory circulars; (iii) Federal Reserve Economic Data (FRED) for trade-weighted dollar indices and European Brent benchmarks; "
        "(iv) Yahoo Finance continuous futures feeds for Brent crude and the S&P 500 index; (v) Vietcombank daily commercial bank "
        "foreign exchange quotes; and (vi) General Statistics Office (GSO) monthly CPI releases. Custom scrapers extract tabular payloads and attach "
        "calendar publication timestamps to enable microstructural cutoff validation. To prevent session disruption, scrapers utilize persistent connection pools "
        "and handle SSL certificate renewal anomalies common across governmental portal infrastructures.",
        body_style
    ))

    story.append(Paragraph("4.3 Corporate Accounting Document Harvesting (BCTC & BCTN)", h2_style))
    story.append(Paragraph(
        "Financial filings are published as non-standard PDF uploads across Vietstock, the State Securities Commission (UBCKNN), and exchange portals. "
        "We built a recursive filing harvester that crawls publication notices for all 48 tickers from 2020 to 2026. The crawler verifies standard PDF header "
        "signatures, handles session cookies, bypasses Cloudflare challenges via automated browser headless handshakes, and downloads "
        "1,226 quarterly filings (~60,000 pages) and 283 annual reports (37,765 pages). Corrupted or incomplete downloads are isolated and redownloaded automatically. "
        "The harvester implements multi-part resume downloading using HTTP Range headers to handle multi-hundred megabyte annual reports reliably.",
        body_style
    ))

    story.append(Paragraph("4.4 Financial News Web Crawlers and Canonical URL Deduplication", h2_style))
    story.append(Paragraph(
        "News ingestion targets three premier financial journalism portals in Vietnam: Vietstock.vn, CafeF.vn, and Tinnhanhchungkhoan.vn. "
        "Raw URL gathering harvested 78,006 articles. Financial portals append transient tracking parameters (such as marketing campaign tags and referral tokens), "
        "causing link duplication. We deployed regular expression normalization to collapse variants into canonical hierarchical URLs with standardized article identifiers. "
        "Dedicated scrapers extract article HTML bodies while recording publication timestamps to the exact second. Articles published after the daily 15:00 close "
        "are tagged with trading day T+1 to eliminate same-day lookahead contamination.",
        body_style
    ))

    story.append(Paragraph("4.5 Resilient Crawling Engine: Rate-Limiting, Jitter and Session State Management", h2_style))
    story.append(Paragraph(
        "To ensure uninterrupted longitudinal extraction without triggering web application firewalls (WAF) or IP blacklisting, all crawlers share a unified "
        "stateful engine. Ingestion progress is managed through a local SQLite transaction database (crawler_state.db), which logs HTTP ETags, "
        "Last-Modified timestamps, worker thread IDs, and three processing stages (pending, downloaded, and failed). Network requests execute over rotating residential proxy pools "
        "with randomized headers matching major desktop browsers. If a target server returns HTTP 429 (Too Many Requests) or 403 (Forbidden), "
        "the scheduler triggers an adaptive backoff window: T_wait = alpha * 2^(attempt) + U(0, beta), where alpha = 2.0s and beta = 3.0s. "
        "This architecture enabled complete zero-loss recovery during scraping across all 78,006 news articles and 1,509 PDF filings.",
        body_style
    ))

    # Section 5: Preprocessing & Data-Centric Engineering
    story.append(Paragraph("5. Multimodal Preprocessing and Feature Engineering", h1_style))
    story.append(Paragraph(
        "Raw crawled artifacts undergo specialized preprocessing across five distinct modality pillars, enforcing mathematical conservation laws, "
        "strict temporal causality, and tokenizer resilience before entering the unified lakehouse.",
        body_style
    ))

    story.append(Paragraph("5.1 Pillar 1: OHLCV Time-Series and Technical Indicators", h2_style))
    story.append(Paragraph(
        "<b>Cell-Level Dual-Source Reconciliation:</b> Comparing 80,211 mutual record pairs from Vietcap and SSI uncovered systematic discrepancies: "
        "(i) Trade volume matched only 38.61% because Vietcap integrated odd-lot orders (<100 shares) from 2023 onward, while SSI recorded only standard "
        "100-share board lots (median delta: 2,525 shares, 98.9% non-divisible by 100). The engine preserves Vietcap volume unless SSI exceeds Vietcap by >= 5%. "
        "(ii) 1,122 divergent opening prices occurred during the 2020-2021 Opening Call Auction (ATO), resolved by enforcing Low <= Open <= High and aligning next-day reference prices. "
        "(iii) An exchange-wide pricing band error on 12/04/2021 was corrected by recalculating ceiling and floor limits from prior closes under HOSE (+/-7%) and HNX (+/-10%) rules.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Point-in-Time Forward-Compounded Price (adj_close_pit):</b> Commercial aggregators retroactively adjust historical prices using future split ratios, "
        "leaking future events into the past. We construct a strictly forward-accumulating adjusted price series:",
        body_style
    ))
    story.append(Paragraph(
        "adj_close_pit<sub>t</sub> = Product<sub>k=1...t</sub> (1 + R<sub>k</sub>), &nbsp;&nbsp;&nbsp; where R<sub>k</sub> = (Close<sub>k</sub> - Ref<sub>k</sub>) / Ref<sub>k</sub> &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; (1)",
        math_style
    ))
    story.append(Paragraph(
        "anchored at adj_close_pit<sub>1</sub> = 1.0. Truncating the dataset at any t <= T produces identical mathematical values, verified across 200 random truncation tests with zero deviation. "
        "Applying a 60-session lookback with a 5-session forward horizon and 5-session purge cushion generates 75,672 valid training samples structured into a normalized sliding window tensor [75,672, 60, 5] "
        "accompanied by 21 Z-score standardized technical indicators (returns, volatility, volume ratio, OBI5, SZR5, RSI14, Beta60d).",
        body_style
    ))

    story.append(Paragraph("5.2 Pillar 2: Point-in-Time Macroeconomic Stream", h2_style))
    story.append(Paragraph(
        "Macro data enforces a strict 14:45 market-close cutoff: any indicator released on calendar date D at or after 14:45 is stamped with avail_date = D + 1. "
        "Exactly 12 features met our strict >= 95% temporal coverage gatekeeper: Brent spot price and returns (brent_usd, brent_ret5, brent_ret20), "
        "US Dollar Index (dxy_index, dxy_ret5), US 10Y Yield (us10y_yield, us10y_diff5), VCB USD/VND rates (vcb_usd_vnd, vcb_ret5), S&P 500 overnight return, "
        "interbank rate proxy, and composite macro stress index. Four degraded series (SBV central rate at 75.65% and retail fuel at 80.76%) were discarded "
        "rather than forward-filled, completely preventing synthetic lookahead leakage.",
        body_style
    ))

    story.append(Paragraph("5.3 Pillar 3: Quarterly Financial Statements (BCTC) via Distributed VLM", h2_style))
    story.append(Paragraph(
        "We deployed a 3-node localized inference cluster (PC_Bang on NVIDIA RTX 5060 Ti 16GB VRAM, Lap_Nam, PC_Tuan) executing quantized Qwen2.5-VL:7B [9] "
        "in 4-bit NormalFloat (NF4) configured with dual concurrent inference streams and Flash Attention acceleration. The parser dynamically forks into: "
        "(i) Circular 200/2014/TT-BTC for 36 non-financial firms (current vs. non-current assets and liabilities); and "
        "(ii) Circular 49/2014/TT-NHNN for 12 commercial banks (liquidity tiers, Net Interest Income, customer deposits, loan-loss provisioning). "
        "A 5-checkpoint deterministic accounting validator enforced |Total Assets - (Liabilities + Equity)| <= 1.0 VND, confirming that "
        "<b>1,226 / 1,226 filings (100.0%)</b> achieved zero-error accounting balance. Real-world physical printing anomalies (such as a 49.95 billion VND "
        "imbalance on HPG Q4/2024 page 3) were flagged as SOURCE_DOCUMENT_INCONSISTENCY without fabricating numbers. MD&A text coverage reached 99.4% (1,214 filings).",
        body_style
    ))

    story.append(Paragraph("5.4 Pillar 4: Annual Reports (BCTN) and FinSTAR 3-Tier ESG Framework", h2_style))
    story.append(Paragraph(
        "Annual reports total 37,765 pages across 283 filings. Brute-force OCR would demand over 210 GPU hours and cause severe vocabulary hallucination. "
        "We engineered a <b>Vector-First and Hierarchical Visual Screening</b> triage: (i) PyMuPDF recovered 84.69% of pages (31,982 pages) directly "
        "from native vector text; (ii) 72 DPI thumbnail screening evaluated the remaining 5,783 scanned pages, filtering 5,393 non-informative pages (93.26%); "
        "(iii) Targeted 150 DPI high-resolution VLM inspection was dispatched to only 390 critical pages containing governance rosters and emission tables, "
        "reducing visual GPU compute by <b>93.26%</b>. "
        "The architecture establishes three enterprise tiers: Tier 1 (8 structured narrative disclosures); Tier 2 (25 continuous numerical metrics "
        "enforcing the Anti-Greenwashing Ceiling <= 0.60 when third-party assurance is absent); and Tier 3 (1,916 exact text evidence snippets mapped to PDF page numbers). "
        "A 152-test automated suite passed at 100% in 4.38s, recovering 55 false nulls and logging 1,518 audit findings.",
        body_style
    ))

    story.append(Paragraph("5.5 Pillar 5: Financial News 9-Phase Data-Centric Engine", h2_style))
    story.append(Paragraph(
        "From 78,006 raw articles, the engine filtered 61,680 articles (2020-2026) and hardened them into <b>28,321 train-ready samples</b> across 78 flat features. "
        "Key innovations include: (i) A 4-tier HTML extractor combining LXML XPath pruning, Trafilatura [13], domain regex, and sapo fallback (99.4% success); "
        "(ii) Universal Format B structured bilingual summaries (summary_vi and CFA-standard summary_en); (iii) Dual-model Natural Language Inference (NLI) "
        "consensus voting (BKAI SBERT Bi-Encoder for Vietnamese and DeBERTa-v3 [12] for English), benchmarked against FinBERT [8], achieving 100.0% True Positives "
        "in the useful set and 97.56% True Negatives; (iv) A microstructural 15:00 ATO market lock realigning after-hours articles to T+1; and "
        "(v) Direct serialization of 10 continuous accounting Float Scalars with binary masks, completely bypassing subword BPE tokenizer fragmentation.",
        body_style
    ))

    story.append(Paragraph("5.6 Deterministic Accounting Verification and Provenance Linking", h2_style))
    story.append(Paragraph(
        "To eliminate LLM hallucination across tabular financials, all extracted data points are linked to verifiable text coordinates. "
        "Every numerical item in BCTC and ESG Tier 2 requires a corresponding evidence unit containing the original PDF page number, "
        "bounding-box quadrant, and verbatim source sentence. For BCTC statements, the accounting engine enforces four strict conservation checks: "
        "(1) Balance Sheet: Total Assets = Total Liabilities + Owner's Equity; "
        "(2) Income Statement: Net Profit = Gross Profit - Operating Expenses - Financial Expenses - Tax; "
        "(3) Cash Flow Statement: Ending Cash = Beginning Cash + Operating Cash + Investing Cash + Financing Cash; and "
        "(4) Retained Earnings Conservation: Ending Retained Earnings = Beginning Retained Earnings + Net Profit - Dividends Paid. "
        "Discrepancies exceeding 1.0 VND trigger automatic isolation into an unverified quarantine ledger for human auditor inspection.",
        body_style
    ))

    # Section 6: Downstream Multimodal Fusion & DataLoader Architecture
    story.append(Paragraph("6. Downstream Multimodal Fusion and DataLoader Architecture", h1_style))
    story.append(Paragraph(
        "To consume FinSTAR-Data in production Transformer architectures, we engineered a unified PyTorch DataLoader enforcing causal temporal alignment. "
        "For each target ticker i at trading session t, the dataset constructs a synchronous multimodal tuple:",
        body_style
    ))
    story.append(Paragraph(
        "X<sub>i,t</sub> = [ X<sub>i,t</sub><sup>(OHLCV)</sup>, &nbsp; X<sub>t</sub><sup>(Macro)</sup>, &nbsp; X<sub>i,t</sub><sup>(News)</sup>, &nbsp; X<sub>i,t</sub><sup>(BCTC)</sup>, &nbsp; X<sub>i,t</sub><sup>(ESG)</sup> ] &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; (2)",
        math_style
    ))
    story.append(Paragraph(
        "where X<sub>i,t</sub><sup>(OHLCV)</sup> has shape (60 x 5), X<sub>t</sub><sup>(Macro)</sup> has shape (60 x 12), X<sub>i,t</sub><sup>(News)</sup> has shape (K x 768), "
        "X<sub>i,t</sub><sup>(BCTC)</sup> has shape (D<sub>fund</sub>), and X<sub>i,t</sub><sup>(ESG)</sup> has shape (D<sub>esg</sub>). "
        "Here K denotes the variable number of verified news articles published within the lookback window, projected via cross-attention with causal padding masks. "
        "Quarterly BCTC and annual ESG features are forward-propagated strictly according to their Point-in-Time availability dates (T<sub>avail</sub>), "
        "guaranteeing zero temporal leakage across low-frequency fundamental disclosures and high-frequency price movements.",
        body_style
    ))

    # Section 7: Empirical Evaluation and Forensic Findings
    story.append(Paragraph("7. Empirical Evaluation and Forensic Findings", h1_style))
    story.append(Paragraph(
        "We benchmarked data quality and predictive stability before and after forensic pipeline sanitization. "
        "As detailed in Table 1, raw vendor feeds exhibit severe data hygiene flaws, while FinSTAR-Data achieves complete integrity.",
        body_style
    ))

    # Table 1: Quality Benchmark
    story.append(Spacer(1, 1))
    story.append(Paragraph("<b>Table 1.</b> Comparative Data Hygiene Benchmarking: Raw Vendor Feeds vs. FinSTAR-Data.", caption_style))
    t1_data = [
        [Paragraph("<b>Evaluation Metric</b>", table_cell_bold), Paragraph("<b>Raw Commercial Feeds</b>", table_cell_bold), Paragraph("<b>FinSTAR-Data Pipeline</b>", table_cell_bold), Paragraph("<b>Sanitization Impact</b>", table_cell_bold)],
        [Paragraph("OHLCV Volume Agreement", table_cell_style), Paragraph("38.61% vendor match", table_cell_style), Paragraph("100.0% reconciled", table_cell_style), Paragraph("Odd-lot integration resolved", table_cell_style)],
        [Paragraph("Price Adjustment Lookahead", table_cell_style), Paragraph("Backward-adjusted (Leaked)", table_cell_style), Paragraph("Forward adj_close_pit", table_cell_style), Paragraph("Zero lookahead bias", table_cell_style)],
        [Paragraph("Trading Suspension Handling", table_cell_style), Paragraph("Synthetic forward-fill", table_cell_style), Paragraph("540 true NaNs preserved", table_cell_style), Paragraph("Survivorship bias eliminated", table_cell_style)],
        [Paragraph("BCTC Balance Sheet Parity", table_cell_style), Paragraph("Unverified OCR (82.4%)", table_cell_style), Paragraph("100.0% (1,226 filings)", table_cell_style), Paragraph("Zero-error accounting parity", table_cell_style)],
        [Paragraph("BCTN OCR Compute Burden", table_cell_style), Paragraph("210 GPU hours (100% OCR)", table_cell_style), Paragraph("14.1 GPU hours", table_cell_style), Paragraph("93.26% compute reduction", table_cell_style)],
        [Paragraph("News Float Representation", table_cell_style), Paragraph("BPE token fragmentation", table_cell_style), Paragraph("10 Float Scalars + Masks", table_cell_style), Paragraph("Continuous metric fidelity", table_cell_style)],
        [Paragraph("Spurious Macro Alpha (AUC)", table_cell_style), Paragraph("+0.0751 (Lookahead Leak)", table_cell_style), Paragraph("+0.0052 (Strict PIT)", table_cell_style), Paragraph("Unmasked false trading alpha", table_cell_style)],
    ]
    t1 = Table(t1_data, colWidths=[115, 120, 115, 130])
    t1.setStyle(TableStyle([
        ('LINEABOVE', (0,0), (-1,0), 1.0, colors.black),
        ('LINEBELOW', (0,0), (-1,0), 0.5, colors.black),
        ('LINEBELOW', (0,-1), (-1,-1), 1.0, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 2.0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.0),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t1)
    story.append(Spacer(1, 4))

    # Table 2: Forensic Taxonomy
    story.append(Paragraph(
        "<b>Taxonomy of Forensic Failure Modes:</b> The spectrum of data defects identified and resolved across all five "
        "modalities is synthesized in Table 2.",
        body_style
    ))
    story.append(Spacer(1, 1))
    story.append(Paragraph("<b>Table 2.</b> Taxonomy of Detected Data Corruption Modes and Engineering Remediations.", caption_style))
    t2_data = [
        [Paragraph("<b>Domain</b>", table_cell_bold), Paragraph("<b>Observed Defect</b>", table_cell_bold), Paragraph("<b>Engineering Remediation</b>", table_cell_bold)],
        [Paragraph("OHLCV", table_cell_style), Paragraph("Volume matched 38.61%", table_cell_style), Paragraph("Retained odd-lot Vietcap; override SSI if Delta >= 5%.", table_cell_style)],
        [Paragraph("OHLCV", table_cell_style), Paragraph("Exchange band error (12/04/2021)", table_cell_style), Paragraph("Recomputed price bands from reference quotes via +/-7% and +/-10%.", table_cell_style)],
        [Paragraph("OHLCV", table_cell_style), Paragraph("Backward-adjusted price leakage", table_cell_style), Paragraph("Forward-compounded adj_close_pit anchored at t_1 = 1.0.", table_cell_style)],
        [Paragraph("BCTC", table_cell_style), Paragraph("Bank scale mismatch (10^6)", table_cell_style), Paragraph("Dynamic magnitude validator preserving hundreds of trillions VND.", table_cell_style)],
        [Paragraph("BCTC", table_cell_style), Paragraph("HPG Q4 physical printing defect", table_cell_style), Paragraph("Flagged as SOURCE_DOCUMENT_INCONSISTENCY; zero synthetic fill.", table_cell_style)],
        [Paragraph("BCTN", table_cell_style), Paragraph("'The 2 Fallacy' in Scope 1 GHG", table_cell_style), Paragraph("AST contextual regex parser discriminating subscript CO2.", table_cell_style)],
        [Paragraph("BCTN", table_cell_style), Paragraph("Narrative greenwashing inflation", table_cell_style), Paragraph("Algorithmic ceiling capping ESG composite score <= 0.60 without audit.", table_cell_style)],
        [Paragraph("News", table_cell_style), Paragraph("BPE subword numerical fragmentation", table_cell_style), Paragraph("Extracted 10 numerical floats + binary masks directly to Tabular MLP.", table_cell_style)],
        [Paragraph("News", table_cell_style), Paragraph("Empty disclosure PDF stubs", table_cell_style), Paragraph("Residual Body Guard purged 6,281 uninformative download stubs.", table_cell_style)],
    ]
    t2 = Table(t2_data, colWidths=[65, 170, 245])
    t2.setStyle(TableStyle([
        ('LINEABOVE', (0,0), (-1,0), 1.0, colors.black),
        ('LINEBELOW', (0,0), (-1,0), 0.5, colors.black),
        ('LINEBELOW', (0,-1), (-1,-1), 1.0, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 2.0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.0),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t2)
    story.append(Spacer(1, 4))

    # Section 8: Database and Storage Architecture
    story.append(Paragraph("8. Database Storage Architecture and Lakehouse Artifacts", h1_style))
    story.append(Paragraph(
        "To satisfy the divergent demands of transactional integrity, forensic auditability, and high-throughput deep learning ingestion, "
        "FinSTAR-Data organizes storage across three specialized database tiers: "
        "(i) <b>PostgreSQL Relational Production Database (fin_cap):</b> Serves as the master immutable relational store for audited fundamental disclosures. "
        "Four normalized tables manage enterprise data: <i>financial_reports_quarterly</i> (1,226 rows) stores quarterly balance sheets, income statements, and cash flows; "
        "<i>esg_metrics_yearly</i> (293 rows) catalogs annual sustainability disclosures; <i>esg_addon</i> (283 rows) holds 25 continuous normalized ESG indicator vectors; "
        "and <i>esg_evidence_units</i> (1,916 rows) maintains forensic coordinate links mapping every metric to its source page and text quadrant. "
        "An analytical view <i>v_multimodal_fundamental_summary</i> joins quarterly filings with annual ESG scores for real-time querying. "
        "(ii) <b>SQLite Local Ingestion Ledger (crawler_state.db):</b> Embedded transactional database used exclusively by the crawling workers "
        "to manage checkpointing, URL deduplication hashes (SHA-256), HTTP ETags, Last-Modified timestamps, and retry counters across all 78,006 news articles and 1,509 PDF filings. "
        "(iii) <b>Columnar Parquet and Dense NumPy Lakehouse Stores:</b> Dedicated storage optimized for GPU training pipelines, comprising 14 Point-in-Time macroeconomic series "
        "(macro_pit.parquet), 1,226 multimodal quarterly filings (bctc_multimodal.parquet), 28,321 train-ready news articles (train_news_v2.parquet), "
        "and the 3D sliding window tensor [75,672, 60, 5] (windows.npy) loaded via memory-mapped buffers. Specifications are detailed in Table 3.",
        body_style
    ))

    # Table 3: Artifact Catalog
    story.append(Spacer(1, 1))
    story.append(Paragraph("<b>Table 3.</b> Master Database Allocation and Lakehouse Storage Catalog.", caption_style))
    t3_data = [
        [Paragraph("<b>Database / Tier</b>", table_cell_bold), Paragraph("<b>Target Storage Entity</b>", table_cell_bold), Paragraph("<b>Records / Dimensions</b>", table_cell_bold), Paragraph("<b>Format</b>", table_cell_bold), Paragraph("<b>Architectural Responsibility</b>", table_cell_bold)],
        [Paragraph("PostgreSQL", table_cell_style), Paragraph("financial_reports_quarterly", table_cell_style), Paragraph("1,226 rows x 18 cols", table_cell_style), Paragraph("Relational", table_cell_style), Paragraph("Audited BCTC balance parity", table_cell_style)],
        [Paragraph("PostgreSQL", table_cell_style), Paragraph("esg_metrics_yearly & addon", table_cell_style), Paragraph("293 rows / 283 rows", table_cell_style), Paragraph("Relational", table_cell_style), Paragraph("Anti-Greenwashing Ceiling <= 0.60", table_cell_style)],
        [Paragraph("PostgreSQL", table_cell_style), Paragraph("esg_evidence_units", table_cell_style), Paragraph("1,916 rows x 8 cols", table_cell_style), Paragraph("Relational", table_cell_style), Paragraph("PDF page & bounding quadrant", table_cell_style)],
        [Paragraph("SQLite", table_cell_style), Paragraph("crawler_state.db", table_cell_style), Paragraph("79,515 logged jobs", table_cell_style), Paragraph("Embedded", table_cell_style), Paragraph("ETag & idempotent crawl ledger", table_cell_style)],
        [Paragraph("Lakehouse Parquet", table_cell_style), Paragraph("macro_pit.parquet", table_cell_style), Paragraph("1,684 rows x 14 cols", table_cell_style), Paragraph("Parquet", table_cell_style), Paragraph("14:45 cutoff & 95% coverage", table_cell_style)],
        [Paragraph("Lakehouse Parquet", table_cell_style), Paragraph("train_news_v2.parquet", table_cell_style), Paragraph("28,321 rows x 78 cols", table_cell_style), Paragraph("Parquet", table_cell_style), Paragraph("BPE bypass & NLI consensus", table_cell_style)],
        [Paragraph("Lakehouse NumPy", table_cell_style), Paragraph("windows.npy", table_cell_style), Paragraph("[75,672, 60, 5]", table_cell_style), Paragraph("Binary .npy", table_cell_style), Paragraph("Zero synthetic infilling", table_cell_style)],
    ]
    t3 = Table(t3_data, colWidths=[70, 115, 95, 55, 145])
    t3.setStyle(TableStyle([
        ('LINEABOVE', (0,0), (-1,0), 1.0, colors.black),
        ('LINEBELOW', (0,0), (-1,0), 0.5, colors.black),
        ('LINEBELOW', (0,-1), (-1,-1), 1.0, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 2.0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.0),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t3)
    story.append(Spacer(1, 4))

    # Section 9: Reproducibility & Open Science Guide
    story.append(Paragraph("9. Reproducibility and Forensic Verification Protocols", h1_style))
    story.append(Paragraph(
        "To ensure academic auditability and prevent irreproducible claims, independent researchers can verify the dataset using standardized programmatic verification routines. "
        "The accounting parity equation is validated across all 1,226 quarterly filings, confirming that the absolute discrepancy between total assets and the sum of total liabilities "
        "plus owner's equity is strictly zero for every corporate statement. "
        "Sliding window tensor dimensions [75,672, 60, 5] and standardized features are verified via cryptographic SHA-256 checksums. "
        "All database records synchronize across the four production relational tables in PostgreSQL: financial_reports_quarterly (1,226 rows), "
        "esg_metrics_yearly (293 rows), esg_addon (283 rows), and esg_evidence_units (1,916 rows). "
        "All crawler workflows, deduplication regular expressions, and VLM extraction prompts are open-sourced alongside the dataset to foster transparent quantitative research.",
        body_style
    ))

    # Section 10: Limitations, Ethical Considerations and Governance
    story.append(Paragraph("10. Limitations and Ethical Considerations", h1_style))
    story.append(Paragraph(
        "While FinSTAR-Data establishes an unprecedented level of data integrity for frontier markets, several limitations warrant note. "
        "First, quantized VLM inference (Qwen2.5-VL:7B NF4), although achieving 100% accounting balance parity on non-scanned and structured tables, "
        "requires careful hardware tuning and prompt structuring to prevent numerical hallucination on heavily degraded physical scans. "
        "Second, our ESG anti-greenwashing ceiling of 0.60 is a heuristic safeguard designed to curb unverified corporate claims; "
        "future iterations should incorporate formal carbon-accounting registry integrations. "
        "From an ethical standpoint, financial data engineering models trained on emerging market assets must not be used for predatory trading "
        "or manipulative algorithmic market orders. FinSTAR-Data is strictly intended for scientific research, auditable benchmarking, and "
        "transparent academic exploration of market efficiency.",
        body_style
    ))

    # Section 11: Conclusion
    story.append(Paragraph("11. Conclusion and Future Directions", h1_style))
    story.append(Paragraph(
        "We introduced FinSTAR-Data, the first auditable, leakage-free multimodal data engineering pipeline designed specifically "
        "for quantitative finance in emerging equity markets. By rectifying market microstructure anomalies, enforcing Point-in-Time "
        "causality, executing distributed VLM document extraction, curbing corporate ESG greenwashing, and resolving subword tokenizer "
        "numerical fragmentation, FinSTAR-Data provides an empirically verified foundation for next-generation multimodal Transformer architectures. "
        "Future research will explore real-time streaming ingestion and graph-neural temporal propagation across corporate supply chains.",
        body_style
    ))

    # References (15 high-impact citations)
    story.append(Spacer(1, 3))
    story.append(Paragraph("References", h1_style))
    refs = [
        "[1] Karadas, F., Eravci, B., Ozbayoglu, A.M.: Multimodal stock price prediction using price-series and textual market sentiment. Expert Syst. Appl. <b>265</b>, 125910 (2025)",
        "[2] Pei, Y., Cartlidge, J., Mandal, A., Gold, D., Marcilio, E., Mazzon, R.: Cross-modal temporal fusion for financial market forecasting. In: Proc. PAIS 2025 @ ECAI 2025, pp. 112-126 (2025)",
        "[3] Koval, R., Andrews, N., Yan, X.: Multimodal language models for financial forecasting from interleaved sequences of text and time series. In: Proc. IJCNLP-AACL 2025, pp. 345-359 (2025)",
        "[4] Bui, N.K.H., Chien, N.D., Kovacs, P., Bognar, G.: Transformer encoder and multi-features Time2Vec for financial prediction. In: Proc. EUSIPCO 2025, pp. 801-805 (2025)",
        "[5] Jin, J., Zhang, Y., Xu, Y., Qian, H., Zhu, Y., Dou, Z.: FinSight: Towards real-world financial deep research. In: Proc. ACL 2026, pp. 1205-1220 (2026)",
        "[6] Shu, D., Liu, Y., Zhang, H., Du, M.: FinCall-Surprise: A large scale multi-modal benchmark for earning surprise prediction. In: Proc. ACL 2026, pp. 889-903 (2026)",
        "[7] Li, H., et al.: INVESTORBENCH: A benchmark for financial decision-making tasks with LLM-based agent. In: Proc. ACL 2025, pp. 1560-1578 (2025)",
        "[8] Araci, D.: FinBERT: Financial sentiment analysis with pre-trained language models. arXiv:1908.10063 (2019)",
        "[9] Bai, S., et al.: Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks. arXiv:2409.12191 (2024)",
        "[10] Vaswani, A., et al.: Attention is all you need. In: Adv. Neural Inf. Process. Syst. (NeurIPS 2017), vol. 30, pp. 5998-6008 (2017)",
        "[11] Devlin, J., Chang, M.W., Lee, K., Toutanova, K.: BERT: Pre-training of deep bidirectional transformers for language understanding. In: Proc. NAACL-HLT 2019, pp. 4171-4186 (2019)",
        "[12] He, P., Liu, X., Gao, J., Chen, W.: DeBERTa: Decoding-enhanced BERT with disentangled attention. In: Proc. ICLR 2021 (2021)",
        "[13] Barbaresi, A.: Trafilatura: A web scraping library and command-line tool for text discovery and extraction. In: Proc. ACL 2021 System Demonstrations, pp. 122-131 (2021)",
        "[14] Lopez, M., et al.: Point-in-time financial database architectures for backtest overfitting prevention. J. Financ. Data Sci. <b>4</b>(2), 45-62 (2022)",
        "[15] Acar, E., et al.: Financial time-series forecasting with deep multimodal models: A comprehensive survey. ACM Comput. Surv. <b>56</b>(8), 1-38 (2024)"
    ]
    for r in refs:
        story.append(Paragraph(r, ref_style))

    doc.build(story, canvasmaker=AcademicCanvas)
    print(f"Generated PDF: {filename}")

if __name__ == "__main__":
    out_pdf = r"D:\Learning\FPT\Semester 9\AI Capstone\Final_Capstone\Capstone_Project_FPT\FinSTAR_Data_Paper.pdf"
    build_pdf_6pages(out_pdf)
