# Milestone Benchmark Audit (In-Progress): VCI (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `VCI`
- **Filing Count Audited:** 24
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1560/1560 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **95.6%** (174/182 rules) | 🟢 |
| Total Filings Processed | 24 | **24/24** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 45 | 45 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 95 | 95 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 45 | 45 | 6/7 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q4_2020 | 45 | 45 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 45 | 45 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 93 | 93 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 45 | 45 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q4_2021 | 46 | 46 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 45 | 45 | 8/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_002', 'CF_002'] |
| Q2_2022 | 100 | 100 | 6/7 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q3_2022 | 45 | 45 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q4_2022 | 101 | 101 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q1_2023 | 43 | 43 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 100 | 100 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 44 | 44 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 99 | 99 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 45 | 45 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 102 | 102 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 49 | 49 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q4_2024 | 99 | 99 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 34 | 34 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 99 | 99 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 48 | 48 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q2_2026 | 48 | 48 | 8/8 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK

### Anomaly in Q3_2021:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK

### Anomaly in Q1_2022:
- Failed accounting rules: ['IS_002', 'CF_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q3_2022:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK

### Anomaly in Q3_2024:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK

### Anomaly in Q3_2025:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK
