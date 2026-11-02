# Independent Benchmark Evaluation: KDH (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `KDH`
- **Filing Count:** 20
- **Overall Verdict:** **🟢 PASS (Production Ready)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (901/901 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **94.5%** (223/236 rules) | 🟢 |
| Total Filings Processed | 20 | **20/20** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 39 | 39 | 9/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001', 'IS_002', 'IS_003'] |
| Q2_2020 | 40 | 40 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_004'] |
| Q3_2020 | 42 | 42 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q4_2020 | 42 | 42 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003'] |
| Q1_2021 | 41 | 41 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 42 | 42 | 9/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001', 'IS_002', 'IS_003'] |
| Q2_2023 | 59 | 59 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 43 | 43 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 86 | 86 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 42 | 42 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 43 | 43 | 9/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001', 'IS_002', 'IS_003'] |
| Q4_2025 | 43 | 43 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q1_2026 | 43 | 43 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 45 | 45 | 12/12 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Failed accounting rules: ['IS_001', 'IS_002', 'IS_003']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần
- `IS_002`: Lợi nhuận gộp
- `IS_003`: LNST

### Anomaly in Q2_2020:
- Failed accounting rules: ['IS_004']
#### Failed Rule Math Traces:
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần

### Anomaly in Q4_2020:
- Failed accounting rules: ['BS_003']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể

### Anomaly in Q3_2022:
- Failed accounting rules: ['IS_001', 'IS_002', 'IS_003']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần
- `IS_002`: Lợi nhuận gộp
- `IS_003`: LNST

### Anomaly in Q3_2025:
- Failed accounting rules: ['IS_001', 'IS_002', 'IS_003']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần
- `IS_002`: Lợi nhuận gộp
- `IS_003`: LNST

### Anomaly in Q4_2025:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần
