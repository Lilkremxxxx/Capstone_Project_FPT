# Milestone Benchmark Audit (In-Progress): HSG (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `HSG`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (823/823 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **96.2%** (300/312 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 29 | 29 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_002'] |
| Q2_2020 | 27 | 27 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q3_2020 | 30 | 30 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2020 | 28 | 28 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 26 | 26 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 26 | 26 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q3_2021 | 26 | 26 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 26 | 26 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 34 | 34 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_002'] |
| Q1_2023 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 33 | 33 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q3_2024 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 34 | 34 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2025 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 34 | 34 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 33 | 33 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004'] |
| Q2_2026 | 32 | 32 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Failed accounting rules: ['IS_003', 'CF_002']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2020:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q2_2021:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q4_2022:
- Failed accounting rules: ['IS_003', 'CF_002']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2024:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q4_2024:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2026:
- Failed accounting rules: ['IS_003', 'IS_004']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q2_2026:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
