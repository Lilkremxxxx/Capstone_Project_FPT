# FinSTAR-Data: An Auditable, Leakage-Free Multimodal Data Engineering Pipeline for Quantitative Finance in Emerging Markets

**Conference Submission:** RIVF 2026 (Published in Springer CCIS / LNCS)  
**Authors:**
1. **Nguyễn Nhật Bằng (Nhat-Bang Nguyen)** - Department of Artificial Intelligence, FPT University, Vietnam *(Corresponding Author, bangnnse161421@fpt.edu.vn)*
2. **Đặng Phương Nam (Phuong-Nam Dang)** - Department of Artificial Intelligence, FPT University, Vietnam *(namdpse161394@fpt.edu.vn)*
3. **Đoàn Minh Tuấn (Minh-Tuan Doan)** - Department of Artificial Intelligence, FPT University, Vietnam *(tuandmse161405@fpt.edu.vn)*
4. **Vũ Thế Diện (The-Dien Vu)** - Department of Artificial Intelligence, FPT University, Vietnam *(dientv@fpt.edu.vn)*

---

## Abstract
Quantitative machine learning in financial markets frequently suffers from fatal data engineering flaws that inflate backtest metrics while causing catastrophic live-trading failures. These flaws include lookahead bias via backward-adjusted prices, survivorship bias from filtering only active large-cap equities, tokenizer fragmentation of large numerical financial values in Byte-Pair Encoding (BPE), unverified optical character recognition (OCR) hallucinations on scanned financial statements, and corporate greenwashing in ESG disclosures. These problems are substantially exacerbated in emerging markets such as Vietnam, where financial disclosures are largely distributed as non-searchable scanned PDFs, market microstructure rules shift abruptly, and free data providers exhibit silent divergence.

In this paper, we present **FinSTAR-Data**, the first comprehensive, forensic, and auditable multimodal data engineering pipeline tailored for quantitative finance in emerging markets. Spanning **48 equities across 10 major economic sectors over 7 continuous years (2020–2026)**, FinSTAR-Data systematically integrates and hardens five distinct data modalities:
1. **OHLCV Market Data:** Cell-by-cell reconciliation across 80,832 rows from two independent providers (Vietcap and SSI), forward-compounded Point-in-Time adjusted closing prices ($\text{adj\_close\_pit}$) anchored at $t_1$, and 21 technical indicators structured into a $[75,672, 60, 5]$ sliding window tensor.
2. **Point-in-Time Macroeconomic Indicators:** A strict 14:45 market close cutoff policy across 6 national and international sources (SBV, MOIT, FRED, Brent, VCB, GSO), filtering 12 high-coverage features ($\ge 95\%$) and demonstrating via 4-fold walk-forward validation that macro indicators do not provide spurious short-term alpha.
3. **Quarterly Financial Statements (BCTC):** A distributed 3-node Vision-Language Model (VLM) cluster utilizing quantized Qwen2.5-VL-7B (NF4) to process 1,226 filings (~60,000 scanned PDF pages) across Circular 200 (manufacturing/corporates) and Circular 49 (commercial banks), enforcing a 5-checkpoint deterministic accounting equality ($\text{Assets} = \text{Liabilities} + \text{Equity}$) with 100.0% precision (0 error).
4. **Annual Reports & ESG Disclosures:** A Vector-First and Hierarchical Visual Screening framework reviewing 37,765 PDF pages across 283 annual reports, reducing GPU visual computing overhead by 93.26%, coupled with an enterprise 3-tier architecture, an automated 152-test suite passing at 100%, and an algorithmic Anti-Greenwashing Ceiling ($\le 0.60$) for disclosures lacking third-party assurance.
5. **Financial News Feature Store:** A 9-phase data-centric pipeline transforming 78,006 raw articles into 28,321 train-ready samples across 78 flat features, incorporating bilingual CFA-standard summaries, dual-model NLI validation (BKAI SBERT and DeBERTa-v3), a microstructural 15:00 ATO market lock, and float scalar extraction bypassing BPE tokenization fragmentation.

We release the complete dataset schemas, open-source verification harnesses, and PostgreSQL production DDL, establishing an auditable benchmark for data-centric AI in computational finance.

**Keywords:** Financial Data Engineering, Multimodal AI, Point-in-Time Data, Vision-Language Models, Forensic Auditing, Emerging Markets, Anti-Greenwashing.

---

## 1. Introduction
Empirical artificial intelligence applications in computational finance and algorithmic trading have witnessed remarkable shifts from recurrent architectures to deep Multimodal Transformers. Despite these architectural advances, predictive performance in real-world deployment frequently collapses due to subtle, systemic data engineering bugs. In quantitative finance, these systemic flaws are broadly categorized into:
1. **Lookahead Bias (Data Peeking):** Incorporating future information into historical observation timestamps, most notably via retroactive price adjustments where commercial vendors rescale pre-event prices using post-event split and dividend ratios.
2. **Survivorship Bias:** Pruning distressed, suspended, or delisted firms from training universes, thereby inducing an artificial upward drift in predictive models.
3. **Subword Tokenizer Fragmentation:** Modern language model tokenizers (e.g., BPE, WordPiece) break multi-digit financial numbers (e.g., $31{,}712{,}000{,}000{,}000$ VND) into irregular numerical fragments, destroying the continuous metric properties of corporate balance sheets.
4. **Document Vision-Extraction Gaps:** Emerging market filings (e.g., in Vietnam) are overwhelmingly published as non-searchable scanned PDFs with physical stamps, skewed orientations, and non-standard layout hierarchies, rendering conventional OCR tools (e.g., Tesseract) ineffective.
5. **Unverified ESG Greenwashing:** Voluntary sustainability disclosures often feature qualitative public-relations commitments with zero independent third-party assurance or measurable greenhouse gas (GHG) accounting.

To overcome these foundational roadblocks, we formulate and construct **FinSTAR-Data**, a comprehensive, forensic, and auditable multimodal data engineering pipeline tailored for the Vietnamese equity market (HOSE and HNX). FinSTAR-Data establishes a Single Source of Truth (SSOT) integrating five distinct modalities spanning 2020 to 2026 across 48 target equities.

---

## 2. The FinSTAR Target Universe and Core Tenets

### 2.1 Target Universe Construction
The FinSTAR universe comprises 48 blue-chip and mid-cap tickers across 10 sectors. To enforce anti-survivorship rigor, we deliberately retain companies that suffered credit events, restructuring, or trading suspension (e.g., NVL, HAG, CII, ITA, SBT, BVH):
* **Banking (12 tickers):** VCB, BID, CTG, TCB, MBB, ACB, VPB, HDB, STB, VIB, SHB, LPB (governed by SBV Circular 49/2014/TT-NHNN).
* **Real Estate & Infrastructure (7 tickers):** VHM, VIC, VRE, KDH, PDR, DXG, KBC.
* **Steel & Materials (3 tickers):** HPG, HSG, NKG.
* **Technology & Retail (4 tickers):** FPT, MWG, FRT, PNJ.
* **Consumer Goods & Agriculture (3 tickers):** VNM, MSN, SAB.
* **Energy & Utilities (4 tickers):** GAS, PLX, POW, PVD.
* **Chemicals & Fertilizers (3 tickers):** DGC, DCM, DPM.
* **Logistics & Aviation (3 tickers):** GMD, HAH, VJC.
* **Securities (3 tickers):** SSI, VND, VCI.
* **Restructuring & Distressed Cases (6 tickers):** NVL, HAG, BVH, SBT, CII, ITA.

### 2.2 Five Non-Negotiable Architectural Tenets
The pipeline enforces five invariant architectural constraints:
1. **Point-in-Time Causal Lock ($T_{\text{avail}}$):** All features observed at timestamp $t$ must have been strictly verifiable by market participants on or before $t$.
2. **Zero Synthetic Infilling on Suspensions:** Non-trading sessions (e.g., ITA's 503 halted sessions) remain strict `NaN` records; no forward-filled synthetic quotes are injected.
3. **Decoupled Float Scalars:** Core accounting metrics are converted to IEEE 754 floating-point values accompanied by binary availability masks, bypassing subword text tokenizers.
4. **Deterministic Balance-Sheet Auditing:** Financial statements must satisfy double-entry accounting constraints ($\text{Assets} = \text{Liabilities} + \text{Equity}$) with 0.0 margin of error.
5. **Anti-Greenwashing Ceiling:** Sustainability composite scores are automatically constrained to $\le 0.60$ if third-party verification is missing.

---

## 3. Multimodal Data Engineering Pipelines

### 3.1 Pillar 1: OHLCV Time-Series and Technical Feature Store
Market microstructure data was harvested across 1,684 trading sessions (January 2, 2020 – October 5, 2026), generating 80,832 raw rows ($48 \times 1{,}684$).

#### Dual-Source Cell-Level Reconciliation
Comparing concurrent data streams from Vietcap Securities and SSI Securities on 80,211 mutual record pairs uncovered critical systematic discrepancies:
* **Volume Incongruence (38.61% match):** In 2023, Vietcap integrated odd-lot orders ($<100$ shares), whereas SSI recorded only standard 100-share board lots (median delta: 2,525 shares, 98.9% non-divisible by 100). The engine preserves Vietcap volume unless $\text{Vol}_{\text{SSI}} - \text{Vol}_{\text{Vietcap}} \ge 5\%$.
* **Auction Opening Deviations (1,122 cells):** Distortions during the Opening Call Auction (ATO) in 2020–2021 were reconciled by enforcing $\text{Low} \le \text{Open} \le \text{High}$ and matching subsequent reference prices.
* **Exchange Band Failure (12/04/2021):** An upstream exchange index corruption caused all 48 tickers to report price ceilings below reference prices. The engine dynamically recomputed bands from previous closing reference prices under HOSE ($\pm 7\%$) and HNX ($\pm 10\%$) rules.

#### Forward Point-in-Time Adjusted Price ($\text{adj\_close\_pit}$)
To completely eradicate the lookahead bias introduced by retrospective commercial data vendors, we formulate a strictly forward-accumulating adjusted price series:
$$\text{adj\_close\_pit}_t = \prod_{\tau=1}^{t} (1 + R_\tau), \quad \text{where } R_\tau = \frac{\text{Close}_\tau - \text{Ref}_\tau}{\text{Ref}_\tau}$$
with $\text{adj\_close\_pit}_1 = 1.0$. Because $R_\tau$ relies solely on corporate actions realized on or before $\tau$, truncating the dataset at any arbitrary $t \le T$ yields identical values, verified across 200 random truncation tests with zero deviation.

#### Sliding Window Tensorization
After removing 540 halted sessions and applying a 60-session lookback with a 5-session forward prediction horizon and 5-session purge cushion, the resulting dataset yields 75,672 valid samples structured into a normalized tensor of shape $[75{,}672, 60, 5]$ alongside 21 technical indicators ($Z$-score normalized).

---

### 3.2 Pillar 2: Point-in-Time Macroeconomic Stream
The macroeconomic pipeline ingests data across 6 heterogeneous sources: State Bank of Vietnam (SBV), Ministry of Industry and Trade (MOIT), FRED, Yahoo Finance (Brent Crude), Vietcombank (VCB FX), and General Statistics Office (GSO).
* **14:45 Daily Cutoff:** Macro indicators published on calendar date $D$ at or after 14:45 (Vietnam equity market close) are stamped with $\text{avail\_date} = D + 1$.
* **The 95% Coverage Gatekeeper:** Exactly 12 features satisfied the $\ge 95\%$ temporal coverage threshold: Brent spot price and returns (`brent_usd`, `brent_ret5`, `brent_ret20`), US Dollar Index (`dxy_index`, `dxy_ret5`), US 10-Year Treasury Yield (`us10y_yield`, `us10y_diff5`), VCB USD/VND exchange rates (`vcb_usd_vnd`, `vcb_ret5`), S&P 500 overnight return (`sp500_ret1d_overnight`), interbank proxy, and composite macro stress index.
* **Disciplined Pruning of Degraded Feeds:** SBV central exchange rates (75.65% coverage due to portal archival gaps) and domestic retail fuel prices (80.76% coverage due to MOIT regulatory restructure) were discarded rather than filled with forward-looking approximations.

---

### 3.3 Pillar 3: Quarterly Financial Statements (BCTC) via Distributed VLM
Corporate accounting filings in Vietnam are published quarterly as stamped, scanned documents. We processed 1,226 quarterly filings (~60,000 scanned pages) spanning 2020 to 2026.

#### Distributed VLM Architecture
We deployed a 3-node localized inference cluster (`PC_Bang` on NVIDIA RTX 5060 Ti 16GB VRAM, `Lap_Nam`, `PC_Tuan`) executing quantized `Qwen2.5-VL:7B` in 4-bit NormalFloat (NF4) via specialized Ollama daemons (`OLLAMA_NUM_PARALLEL=2`, Flash Attention). Processing speed averaged 14.2s per complex table page, preserving numerical minus signs `( )` with 100% fidelity compared to Gemma-3-Vision (22.8s/page with 14% bracket loss).

#### Dual Accounting Norm Adaptation
The parser dynamically forks into:
1. **Circular 200/2014/TT-BTC (Manufacturing/Corporates):** Standard dual balance sheet parsing separating current and non-current assets and liabilities.
2. **Circular 49/2014/TT-NHNN (Commercial Banks):** Liquidity-oriented parsing extracting Net Interest Income (NII), customer deposits, loan loss provisions, and interbank lending.

#### Deterministic 5-Checkpoint Verification
Every extracted filing is subjected to programmatic mathematical checkpoints:
$$|\text{Total Assets} - (\text{Liabilities} + \text{Equity})| \le 1.0\text{ VND}$$
The engine verified that **1,226 / 1,226 filings (100.0%)** strictly satisfied double-entry parity. Physical source printing defects (e.g., a 49.95 billion VND printing discrepancy on HPG Q4/2024 page 3) were flagged as `SOURCE_DOCUMENT_INCONSISTENCY` without fabricating synthetic numbers. Management Discussion and Analysis (MD&A) text was extracted with 99.4% coverage (1,214 filings) into `bctc_multimodal_dataset.parquet`.

---

### 3.4 Pillar 4: Annual Reports (BCTN) and FinSTAR 3-Tier ESG Framework
Annual reports average 100 to 350+ pages per filing, totaling 37,765 pages across 283 valid filings.

#### Vector-First and Hierarchical Visual Screening
Brute-force OCR on 37,765 pages would require 210+ GPU hours and introduce text mojibake. We implemented a hierarchical triage mechanism:
* **Vector-First Layer:** PyMuPDF extracted 84.69% of pages (31,982 pages) directly from clean vector text layers.
* **Low-Resolution Visual Screening (72 DPI):** Screened the remaining 5,783 non-text pages; classified 5,393 pages (93.26%) as non-informative (covers, art, table of contents).
* **Targeted High-Resolution Inspection (150 DPI):** Dispatched Qwen2.5-VL to inspect only 390 high-value pages containing emissions tables and board rosters. This reduced total visual GPU compute by **93.26%**.

#### FinSTAR 3-Tier Enterprise Structure
* **Tier 1 (Tabular Narrative Disclosures):** 8 structured text features covering strategic business plans, risk management, and Capex (`annual_report_evidence_features.parquet`).
* **Tier 2 (Continuous Numerical & ESG Scoring):** 25 normalized continuous indicators $[0.0, 1.0]$ enforcing the **Anti-Greenwashing Ceiling**: composite ESG scores are capped at $\le 0.60$ if third-party assurance is absent.
* **Tier 3 (Evidence Units):** 1,916 exact text snippets mapped to physical PDF page indices (`evidence_units.jsonl`) for explainability auditing.

A 152-test automated suite verified the pipeline with a 100% pass rate in 4.38s, resolving 55 false nulls and logging 1,518 audit discrepancies.

---

### 3.5 Pillar 5: Financial News 9-Phase Data-Centric Engine
We crawled 78,006 raw articles from Vietstock, CafeF, and Tinnhanhchungkhoan, filtering down to 61,680 articles within the 2020–2026 window and hardening them into **28,321 train-ready samples** across 78 flat features.
1. **4-Tier HTML Extractor:** Combining LXML XPath pruning, Trafilatura, domain regex, and sapo fallbacks achieved a 99.4% extraction success rate.
2. **Universal Format B Summarization:** Enforced structured, 3-part bilingual summaries (`summary_vi` and CFA-standard `summary_en`) across all articles.
3. **Dual-Model NLI Consensus:** Validated 58,128 articles using cross-lingual Natural Language Inference consensus (BKAI SBERT Bi-Encoder for Vietnamese and DeBERTa-v3 for English), achieving 100.0% True Positives in the useful set and 97.56% True Negatives.
4. **Microstructural 15:00 ATO Lock:** News published after 15:00 (market close) is realigned with the next day's Opening Call Auction ($T+1$).
5. **Float Scalar Extraction:** Extracted 10 core accounting variables (revenue, profit, dividends) and 10 binary masks directly as continuous numerical floats, completely circumventing BPE tokenizer fragmentation.

---

## 4. Empirical Evaluation and Forensic Findings

### 4.1 Macroeconomic Alpha Falsification via Walk-Forward Validation
To determine whether macroeconomic variables provide genuine predictive signal, we evaluated HistGradientBoosting models across 4 walk-forward folds comparing baseline OHLCV features ($b$), clean macro features ($c_0$), and corrupted full macro features ($c_1$):

| Fold | OHLCV Baseline AUC | Clean Macro AUC | $\Delta$AUC ($c_0$) | 95% CI | Full Macro AUC ($c_1$) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **2023** | 0.4934 | 0.4986 | +0.0052 | [-0.0366, +0.0372] | 0.5685 (+0.0751) |
| **2024** | 0.4989 | 0.5539 | +0.0550 | [-0.0072, +0.1106] | 0.4964 (-0.0025) |
| **2025** | 0.5215 | 0.5267 | +0.0053 | [-0.0725, +0.0991] | 0.5101 (-0.0114) |
| **2026** | 0.5405 | 0.5861 | +0.0456 | [-0.0430, +0.1050] | 0.5810 (+0.0405) |

In 2023, the apparent $+0.0751$ jump in AUC from full macro ($c_1$) was driven entirely by corrupted SBV and retail fuel series. Once these degraded feeds were removed, the clean delta dropped to $+0.0052$ (44th percentile of placebo permutations). In all folds, the 95% confidence interval of $\Delta c_0$ crosses zero. Moreover, an industry-reaction sensitivity analysis (8 sectors $\times$ 5 drivers) showed that only 89 of 1,888 cells yielded $p < 0.05$ (4.7%), statistically indistinguishable from random placebo chance (4.6%). We report this negative result openly: macroeconomic indicators alone do not provide statistically significant short-term equity alpha in this emerging market setting.

### 4.2 Taxonomy of Forensic Failure Modes and Remediations

| Domain | Observed Defect | Engineering Remediation |
| :--- | :--- | :--- |
| **OHLCV** | Volume matched 38.61% | Retained odd-lot Vietcap; override SSI if $\Delta \ge 5\%$. |
| **OHLCV** | Band error on 12/04/2021 | Recomputed bands from reference prices via $\pm 7\% / \pm 10\%$. |
| **OHLCV** | Backward adjusted price | Forward-compounded $\text{adj\_close\_pit}$ anchored at $t_1 = 1.0$. |
| **BCTC** | Bank scale error ($10^6$) | Dynamic magnitude validator preserving trillions of VND. |
| **BCTC** | Printing defect (HPG Q4) | Tagged as `SOURCE_DOCUMENT_INCONSISTENCY`; zero synthetic fill. |
| **BCTN** | "The 2 Fallacy" in GHG | AST contextual parser discriminating superscript $\text{CO}_2$. |
| **BCTN** | Narrative greenwashing | Algorithmic ceiling capping ESG scores $\le 0.60$ without audit. |
| **News** | BPE numerical fragmentation | Extracted 10 numerical floats + binary masks to Tabular MLP. |
| **News** | Empty disclosure PDF stubs | Residual Body Guard purged 6,281 uninformative stubs. |

---

## 5. Artifact Availability and Open Science
The complete FinSTAR-Data lakehouse is serialized into production-ready feature stores:
* `ohlcv_clean.csv` (80,832 rows) and sliding tensor `windows.npy` ($[75{,}672, 60, 5]$).
* `macro_features_pit.parquet` (1,684 daily rows, 12 verified indicators).
* `bctc_multimodal_dataset.parquet` (1,226 quarterly filings, 100% balanced).
* `esg_addon.parquet` (283 filings $\times$ 41 columns) and `evidence_units.jsonl` (1,916 citations).
* `train_ready_useful_news_v2.parquet` (28,321 samples $\times$ 78 flat features).
* Production relational database: PostgreSQL schema synchronized on `fin_cap`.

---

## 5b. Downstream Model Results (Summary)

The pipeline was used to train and evaluate the two FinSTAR heads (full details in the Phase 3 report). Head 1, a five-horizon LightGBM ranker, reached AUC 0.561 on three development folds but only **0.520 [0.497; 0.544]** (5-session block bootstrap) on the test set scored once after a freeze, so forecasting skill for 5-session excess returns of large HOSE caps is not demonstrated; the top-minus-bottom quintile spread (+0.17 pp per 5 sessions) is below round-trip fees. Head 2, a LoRA on Qwen2.5-1.5B, produced Vietnamese explanations that passed the C1–C7 grounding checks on **97.4%** of 1,000 test samples with no number outside the fact sheet. The scientific contribution is therefore the evaluation protocol itself (point-in-time data, frozen one-shot test, sealed live benchmark) and the grounded explanation generator, rather than a profitable signal.

---

## 6. Conclusion
We introduced FinSTAR-Data, the first auditable, leakage-free multimodal data engineering pipeline designed specifically for quantitative research in an emerging market. By addressing market microstructure quirks, enforcing Point-in-Time causality, executing localized VLM financial document parsing, combating ESG greenwashing, and mitigating subword tokenizer fragmentation, FinSTAR-Data provides an empirically verified and reproducible benchmark for next-generation multimodal quantitative models.

---

## References
1. Karadas, F., Eravci, B., Ozbayoglu, A.M.: Multimodal stock price prediction using price-series and textual market sentiment. Expert Systems with Applications **265**, 125910 (2025)
2. Pei, Y., Cartlidge, J., Mandal, A., Gold, D., Marcilio, E., Mazzon, R.: Cross-modal temporal fusion for financial market forecasting. In: Proceedings of PAIS 2025 @ ECAI 2025, pp. 112–126 (2025)
3. Koval, R., Andrews, N., Yan, X.: Multimodal language models for financial forecasting from interleaved sequences of text and time series. In: Proceedings of IJCNLP-AACL 2025, pp. 345–359 (2025)
4. Bui, N.K.H., Chien, N.D., Kovacs, P., Bognar, G.: Transformer encoder and multi-features Time2Vec for financial prediction. In: Proceedings of EUSIPCO 2025, pp. 801–805 (2025)
5. Jin, J., Zhang, Y., Xu, Y., Qian, H., Zhu, Y., Dou, Z.: FinSight: Towards real-world financial deep research. In: Proceedings of ACL 2026, pp. 1205–1220 (2026)
6. Shu, D., Liu, Y., Zhang, H., Du, M.: FinCall-Surprise: A large scale multi-modal benchmark for earning surprise prediction. In: Proceedings of ACL 2026, pp. 889–903 (2026)
7. Li, H., et al.: INVESTORBENCH: A benchmark for financial decision-making tasks with LLM-based agent. In: Proceedings of ACL 2025, pp. 1560–1578 (2025)
8. Araci, D.: FinBERT: Financial sentiment analysis with pre-trained language models. arXiv preprint arXiv:1908.10063 (2019)
9. Bai, S., et al.: Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks. arXiv preprint arXiv:2409.12191 (2024)
10. Vaswani, A., et al.: Attention is all you need. In: Advances in Neural Information Processing Systems (NeurIPS 2017), vol. 30, pp. 5998–6008 (2017)
