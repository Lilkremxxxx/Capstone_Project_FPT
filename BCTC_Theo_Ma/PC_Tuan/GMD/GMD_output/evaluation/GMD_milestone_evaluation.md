# Milestone Benchmark Audit (In-Progress): GMD (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `GMD`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1218/1218 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **97.7%** (301/308 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2020 | 57 | 57 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 59 | 59 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003'] |
| Q3_2021 | 42 | 42 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q4_2021 | 59 | 59 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 58 | 58 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 41 | 41 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002', 'BS_003'] |
| Q4_2022 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2023 | 40 | 40 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q2_2023 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 55 | 55 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 40 | 40 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003'] |
| Q2_2024 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 55 | 55 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 41 | 41 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q2_2025 | 54 | 54 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 59 | 59 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 63 | 63 | 12/12 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q2_2021:
- Failed accounting rules: ['BS_003']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể

### Anomaly in Q3_2021:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q3_2022:
- Failed accounting rules: ['BS_002', 'BS_003']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn
- `BS_003`: Cân đối tổng thể

### Anomaly in Q1_2023:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2024:
- Failed accounting rules: ['BS_003']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể

### Anomaly in Q1_2025:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST
