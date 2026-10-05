# Milestone Benchmark Audit (In-Progress): GAS (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `GAS`
- **Filing Count Audited:** 26
- **Overall Verdict:** **🟢 PASS (Milestone Healthy)**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1144/1144 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **96.5%** (301/312 rules) | 🟢 |
| Total Filings Processed | 26 | **26/26** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 31 | 31 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2020 | 31 | 31 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2020 | 31 | 31 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2020 | 31 | 31 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q1_2021 | 31 | 31 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 64 | 64 | 8/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_003', 'IS_003', 'CF_002', 'XRECON_001'] |
| Q3_2021 | 33 | 33 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'IS_004'] |
| Q4_2021 | 33 | 33 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q1_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2023 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 33 | 33 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002'] |
| Q3_2023 | 35 | 35 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 35 | 35 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2024 | 32 | 32 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 33 | 33 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2024 | 75 | 75 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2025 | 76 | 76 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 75 | 75 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2025 | 76 | 76 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2025 | 76 | 76 | 11/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_002'] |
| Q1_2026 | 76 | 76 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 39 | 39 | 12/12 | 🟢 PASS | None (100% Balanced) |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q4_2020:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2021:
- Failed accounting rules: ['BS_003', 'IS_003', 'CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể
- `IS_003`: LNST
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2021:
- Failed accounting rules: ['IS_003', 'IS_004']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông

### Anomaly in Q4_2021:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần

### Anomaly in Q2_2023:
- Failed accounting rules: ['BS_002']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn

### Anomaly in Q4_2025:
- Failed accounting rules: ['IS_002']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận gộp
