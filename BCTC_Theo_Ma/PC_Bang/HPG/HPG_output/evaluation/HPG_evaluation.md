# Independent Benchmark Evaluation: HPG (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `HPG`
- **Filing Count:** 26
- **Overall Verdict:** **🔴 NEEDS_IMPROVEMENT**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **94.5%** (798/844 pages) | 🔴 |
| Accounting Identities Pass Rate | 100% | **95.8%** (248/259 rules) | 🟢 |
| Total Filings Processed | 26 | **24/26** | 🔴 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 33 | 33 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q3_2020 | 33 | 33 | 7/9 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_001'] |
| Q4_2020 | 33 | 33 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2021 | 22 | 0 | 0/0 | 🔴 MISSING | Output files not found |
| Q2_2021 | 32 | 32 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_001'] |
| Q3_2021 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 33 | 33 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 33 | 33 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 33 | 33 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_001', 'CF_002'] |
| Q3_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 33 | 33 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q1_2023 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 33 | 33 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_001'] |
| Q3_2023 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 33 | 33 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_001'] |
| Q2_2024 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 33 | 33 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002'] |
| Q4_2024 | 32 | 32 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_003'] |
| Q1_2025 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 24 | 0 | 0/0 | 🔴 MISSING | Output files not found |
| Q4_2025 | 33 | 33 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 37 | 37 | 0/0 | 🟡 FLAGGED | CRITICAL: No accounting rules evaluated (0/0 rules found - possible table parsing failure) |
| Q2_2026 | 37 | 37 | 12/12 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q2_2020:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_003', 'CF_001']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_001`: LCTT thuần

### Anomaly in Q1_2021:
- Output files not found

### Anomaly in Q2_2021:
- Failed accounting rules: ['CF_001']
#### Failed Rule Math Traces:
- `CF_001`: LCTT thuần

### Anomaly in Q2_2022:
- Failed accounting rules: ['CF_001', 'CF_002']
#### Failed Rule Math Traces:
- `CF_001`: LCTT thuần
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q4_2022:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q2_2023:
- Failed accounting rules: ['BS_001']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản

### Anomaly in Q1_2024:
- Failed accounting rules: ['BS_001']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản

### Anomaly in Q3_2024:
- Failed accounting rules: ['BS_002']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn

### Anomaly in Q4_2024:
- Failed accounting rules: ['BS_003']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể

### Anomaly in Q3_2025:
- Output files not found

### Anomaly in Q1_2026:
- CRITICAL: No accounting rules evaluated (0/0 rules found - possible table parsing failure)
