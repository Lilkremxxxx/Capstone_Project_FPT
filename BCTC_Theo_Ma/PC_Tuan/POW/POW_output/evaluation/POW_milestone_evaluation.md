# Milestone Benchmark Audit (In-Progress): POW (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `POW`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🔴 FAIL (Milestone Issues Detected)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1133/1133 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **93.6%** (279/298 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 38 | 38 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q2_2020 | 39 | 39 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q3_2020 | 26 | 26 | 0/1 | 🟡 FLAGGED | Failed accounting rules: ['IS_004']; CRITICAL: Total assets is 0 VND (zeroed-out KPI) |
| Q4_2020 | 41 | 41 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |
| Q1_2021 | 39 | 39 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003', 'CF_002'] |
| Q2_2021 | 50 | 50 | 9/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003', 'IS_004', 'XRECON_001'] |
| Q3_2021 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2021 | 41 | 41 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003'] |
| Q1_2022 | 39 | 39 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q2_2022 | 54 | 54 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003'] |
| Q3_2022 | 39 | 39 | 11/11 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 56 | 56 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2023 | 39 | 39 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 52 | 52 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002'] |
| Q3_2023 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 55 | 55 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 38 | 38 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 51 | 51 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003'] |
| Q3_2024 | 37 | 37 | 10/10 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 52 | 52 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 39 | 39 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 54 | 54 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['XRECON_001'] |
| Q3_2025 | 38 | 38 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 38 | 38 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 38 | 38 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 59 | 59 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002'] |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2020:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2020:
- Failed accounting rules: ['IS_004']
- CRITICAL: Total assets is 0 VND (zeroed-out KPI)
#### Failed Rule Math Traces:
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q4_2020:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q1_2021:
- Failed accounting rules: ['BS_003', 'CF_002']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể
- `CF_002`: Tiền cuối kỳ

### Anomaly in Q2_2021:
- Failed accounting rules: ['BS_003', 'IS_004', 'XRECON_001']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể
- `IS_004`: Cơ cấu LNST Cổ đông
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q4_2021:
- Failed accounting rules: ['IS_003']
#### Failed Rule Math Traces:
- `IS_003`: LNST

### Anomaly in Q1_2022:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2022:
- Failed accounting rules: ['BS_003']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể

### Anomaly in Q2_2023:
- Failed accounting rules: ['BS_002']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn

### Anomaly in Q2_2024:
- Failed accounting rules: ['BS_003']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể

### Anomaly in Q2_2025:
- Failed accounting rules: ['XRECON_001']
#### Failed Rule Math Traces:
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2026:
- Failed accounting rules: ['CF_002']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
