# Milestone Benchmark Audit (In-Progress): PVD (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `PVD`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (2135/2135 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **91.6%** (284/310 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 60 | 60 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 88 | 88 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 60 | 60 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2020 | 106 | 106 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2021 | 60 | 60 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q2_2021 | 102 | 102 | 9/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_002', 'XRECON_001'] |
| Q3_2021 | 60 | 60 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q4_2021 | 103 | 103 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2022 | 60 | 60 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 101 | 101 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_002'] |
| Q3_2022 | 60 | 60 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q4_2022 | 102 | 102 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2023 | 61 | 61 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q2_2023 | 101 | 101 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 61 | 61 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q4_2023 | 106 | 106 | 9/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004', 'CF_002'] |
| Q1_2024 | 62 | 62 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q2_2024 | 107 | 107 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q3_2024 | 60 | 60 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q4_2024 | 108 | 108 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 60 | 60 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q2_2025 | 109 | 109 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q3_2025 | 60 | 60 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q4_2025 | 106 | 106 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2026 | 59 | 59 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['XRECON_001'] |
| Q2_2026 | 113 | 113 | 12/12 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q4_2020:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2021:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2021:
- Failed accounting rules: ['IS_003', 'CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2021:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q4_2021:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2022:
- Failed accounting rules: ['IS_003', 'CF_002']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q3_2022:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q4_2022:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2023:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2023:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q4_2023:
- Failed accounting rules: ['IS_003', 'IS_004', 'CF_002']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2024:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2024:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q3_2024:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2025:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2025:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q3_2025:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q4_2025:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2026:
- Failed accounting rules: ['XRECON_001']
#### Failed Rule Math Traces:
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT
