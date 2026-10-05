# Milestone Benchmark Audit (In-Progress): PLX (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `PLX`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (929/929 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **97.7%** (251/257 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 33 | 33 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004'] |
| Q2_2020 | 34 | 34 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002'] |
| Q3_2020 | 34 | 34 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2020 | 34 | 34 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004'] |
| Q1_2021 | 32 | 32 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 33 | 33 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 34 | 34 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 33 | 33 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 34 | 34 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 33 | 33 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 34 | 34 | 8/9 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q4_2022 | 32 | 32 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q1_2023 | 53 | 53 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 32 | 32 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 32 | 32 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 53 | 53 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 53 | 53 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 26 | 26 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 31 | 31 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 31 | 31 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 53 | 53 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 31 | 31 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 31 | 31 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 31 | 31 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 36 | 36 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 36 | 36 | 10/10 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Failed accounting rules: ['IS_003', 'IS_004']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q2_2020:
- Failed accounting rules: ['BS_002']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn

### Anomaly in Q4_2020:
- Failed accounting rules: ['IS_003', 'IS_004']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q3_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST
