# Independent Benchmark Evaluation: MWG (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `MWG`
- **Filing Count:** 26
- **Overall Verdict:** **🔴 NEEDS_IMPROVEMENT**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **84.8%** (862/1016 pages) | 🔴 |
| Accounting Identities Pass Rate | 100% | **96.9%** (218/225 rules) | 🟢 |
| Total Filings Processed | 26 | **22/26** | 🔴 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 37 | 0 | 0/0 | 🔴 MISSING | Output files not found |
| Q2_2020 | 38 | 38 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 41 | 41 | 6/9 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_001', 'XRECON_001'] |
| Q4_2020 | 24 | 0 | 0/0 | 🔴 MISSING | Output files not found |
| Q1_2021 | 37 | 37 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002'] |
| Q2_2021 | 39 | 39 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 37 | 37 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 37 | 37 | 6/6 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 37 | 37 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 37 | 37 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 37 | 37 | 4/5 | 🟡 FLAGGED | Failed accounting rules: ['CF_001'] |
| Q4_2022 | 38 | 38 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2023 | 36 | 36 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 39 | 39 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 38 | 38 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 38 | 38 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 39 | 39 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 41 | 41 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 39 | 39 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 44 | 44 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 42 | 42 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['CF_001'] |
| Q3_2025 | 42 | 42 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 44 | 44 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 43 | 0 | 0/0 | 🔴 MISSING | Output files not found |
| Q2_2026 | 50 | 0 | 0/0 | 🔴 MISSING | Output files not found |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Output files not found

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_003', 'CF_001', 'XRECON_001']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_001`: LCTT thuần
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q4_2020:
- Output files not found

### Anomaly in Q1_2021:
- Failed accounting rules: ['BS_002']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn

### Anomaly in Q3_2022:
- Failed accounting rules: ['CF_001']
#### Failed Rule Math Traces:
- `CF_001`: LCTT thuần

### Anomaly in Q4_2022:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2025:
- Failed accounting rules: ['CF_001']
#### Failed Rule Math Traces:
- `CF_001`: LCTT thuần

### Anomaly in Q1_2026:
- Output files not found

### Anomaly in Q2_2026:
- Output files not found
