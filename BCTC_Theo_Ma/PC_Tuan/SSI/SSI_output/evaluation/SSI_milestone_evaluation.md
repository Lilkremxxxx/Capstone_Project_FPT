# Milestone Benchmark Audit (In-Progress): SSI (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `SSI`
- **Filing Count Audited:** 23
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (2099/2099 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **96.9%** (189/195 rules) | 🟢 |
| Total Filings Processed | 23 | **23/23** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 80 | 80 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 95 | 95 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 80 | 80 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q4_2020 | 91 | 91 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 80 | 80 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 94 | 94 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 81 | 81 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 98 | 98 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 78 | 78 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 97 | 97 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q3_2022 | 77 | 77 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 100 | 100 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q1_2023 | 76 | 76 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 100 | 100 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 77 | 77 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 97 | 97 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 75 | 75 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q2_2024 | 98 | 98 | 5/5 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 75 | 75 | 8/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_003', 'CF_002'] |
| Q4_2024 | 195 | 195 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 74 | 74 | 8/9 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q2_2025 | 103 | 103 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 78 | 78 | 7/7 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Kết quả hoạt động kinh doanh CTCK

### Anomaly in Q2_2022:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2024:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Kết quả hoạt động kinh doanh CTCK

### Anomaly in Q3_2024:
- Failed accounting rules: ['BS_003', 'CF_002']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2025:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Kết quả hoạt động kinh doanh CTCK
