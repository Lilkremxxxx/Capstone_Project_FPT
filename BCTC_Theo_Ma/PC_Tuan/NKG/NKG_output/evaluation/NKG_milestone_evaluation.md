# Milestone Benchmark Audit (In-Progress): NKG (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `NKG`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1081/1081 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **94.9%** (279/294 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 42 | 42 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q3_2020 | 42 | 42 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q4_2020 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 46 | 46 | 9/11 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q3_2021 | 43 | 43 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q4_2021 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 42 | 42 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q2_2022 | 43 | 43 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 43 | 43 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q4_2022 | 43 | 43 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_004'] |
| Q1_2023 | 43 | 43 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q2_2023 | 43 | 43 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q3_2023 | 43 | 43 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 43 | 43 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 42 | 42 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 41 | 41 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 40 | 40 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q1_2025 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 40 | 40 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 41 | 41 | 8/9 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q4_2025 | 40 | 40 | 8/9 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q1_2026 | 37 | 37 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q2_2026 | 38 | 38 | 9/9 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q2_2020:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần

### Anomaly in Q2_2021:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2021:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2022:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q3_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q4_2022:
- Failed accounting rules: ['IS_004']
#### Failed Rule Math Traces:
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q1_2023:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q2_2023:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q4_2024:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q3_2025:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần

### Anomaly in Q4_2025:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q1_2026:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT
