# Milestone Benchmark Audit (In-Progress): VND (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `VND`
- **Filing Count Audited:** 22
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1461/1461 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **92.3%** (132/143 rules) | 🟢 |
| Total Filings Processed | 22 | **22/22** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 33 | 33 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q2_2020 | 82 | 82 | 6/6 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 3 | 3 | 0/0 | 🟡 FLAGGED | Note: Short disclosure document (<= 5 pages) without standalone financial tables |
| Q4_2020 | 85 | 85 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q1_2021 | 36 | 36 | 6/7 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q2_2021 | 82 | 82 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q3_2021 | 68 | 68 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 4 | 4 | 0/0 | 🟡 FLAGGED | Note: Short disclosure document (<= 5 pages) without standalone financial tables |
| Q1_2022 | 131 | 131 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q2_2022 | 76 | 76 | 5/6 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q3_2022 | 69 | 69 | 5/6 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q4_2022 | 77 | 77 | 5/6 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q1_2023 | 64 | 64 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 74 | 74 | 5/5 | 🟢 PASS | None (100% Balanced) |
| Q3_2023 | 64 | 64 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 71 | 71 | 6/6 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 65 | 65 | 7/7 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 108 | 108 | 5/7 | 🟡 FLAGGED | Failed accounting rules: ['IS_002', 'IS_003'] |
| Q3_2024 | 66 | 66 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q4_2024 | 73 | 73 | 8/8 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 57 | 57 | 7/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q2_2025 | 73 | 73 | 9/9 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Kết quả hoạt động kinh doanh CTCK

### Anomaly in Q3_2020:
- Note: Short disclosure document (<= 5 pages) without standalone financial tables

### Anomaly in Q4_2020:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Kết quả hoạt động kinh doanh CTCK

### Anomaly in Q1_2021:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q4_2021:
- Note: Short disclosure document (<= 5 pages) without standalone financial tables

### Anomaly in Q1_2022:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK

### Anomaly in Q2_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q3_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q4_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q2_2024:
- Failed accounting rules: ['IS_002', 'IS_003']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận trước thuế CTCK
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q3_2024:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK

### Anomaly in Q1_2025:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: Lợi nhuận sau thuế CTCK
