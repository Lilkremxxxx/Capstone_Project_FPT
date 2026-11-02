# Milestone Benchmark Audit (In-Progress): HAH (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `HAH`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1342/1342 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **98.0%** (298/304 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 49 | 49 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 45 | 45 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2020 | 50 | 50 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 44 | 44 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 53 | 53 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 48 | 48 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 53 | 53 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 49 | 49 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 55 | 55 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 50 | 50 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 54 | 54 | 7/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004', 'CF_002'] |
| Q1_2023 | 47 | 47 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q2_2023 | 52 | 52 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 48 | 48 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 50 | 50 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 51 | 51 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 53 | 53 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004'] |
| Q3_2024 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 55 | 55 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 62 | 62 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 57 | 57 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 59 | 59 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 58 | 58 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 66 | 66 | 12/12 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q4_2022:
- Failed accounting rules: ['IS_003', 'IS_004', 'CF_002']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2023:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận gộp

### Anomaly in Q2_2024:
- Failed accounting rules: ['IS_003', 'IS_004']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông
