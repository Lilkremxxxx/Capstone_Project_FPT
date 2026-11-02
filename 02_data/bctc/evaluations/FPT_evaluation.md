# Independent Benchmark Evaluation: FPT (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `FPT`
- **Filing Count:** 25
- **Overall Verdict:** **🟢 NEEDS_IMPROVEMENT**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (1079/1079 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **87.7%** (229/261 rules) | 🟡 |
| Total Filings Processed | 25 | **25/25** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q1_2020 | 39 | 39 | 5/7 | 🟡 FLAGGED | Failed accounting rules: ['BS_003', 'XRECON_001'] |
| Q3_2020 | 37 | 37 | 7/9 | 🟡 FLAGGED | Failed accounting rules: ['BS_002', 'XRECON_001'] |
| Q4_2020 | 38 | 38 | 6/8 | 🟡 FLAGGED | Failed accounting rules: ['IS_002', 'XRECON_001'] |
| Q1_2021 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2021 | 40 | 40 | 0/0 | 🟡 FLAGGED | CRITICAL: No accounting rules evaluated (0/0 rules found - possible table parsing failure) |
| Q3_2021 | 41 | 41 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_002', 'IS_001'] |
| Q4_2021 | 41 | 41 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2022 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2022 | 40 | 40 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_001', 'BS_002']; CRITICAL: Placeholder dummy values detected: ['1,234'] |
| Q3_2022 | 40 | 40 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2022 | 40 | 40 | 7/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_003', 'CF_002', 'XRECON_001'] |
| Q1_2023 | 44 | 44 | 9/9 | 🟢 PASS | None (100% Balanced) |
| Q2_2023 | 45 | 45 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['IS_001'] |
| Q3_2023 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q4_2023 | 46 | 46 | 8/10 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q1_2024 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2024 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q3_2024 | 46 | 46 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_001']; CRITICAL: Placeholder dummy values detected: ['1,234,567', '2,345,678'] |
| Q4_2024 | 46 | 46 | 9/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_001'] |
| Q1_2025 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2025 | 46 | 46 | 7/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_002', 'IS_003', 'IS_004', 'CF_002', 'XRECON_001'] |
| Q3_2025 | 47 | 47 | 7/10 | 🟡 FLAGGED | Failed accounting rules: ['BS_001', 'CF_002', 'XRECON_001']; CRITICAL: Placeholder dummy values detected: ['1,234,567', '2,345,678'] |
| Q4_2025 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 46 | 46 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_001', 'BS_003'] |
| Q2_2026 | 47 | 47 | 8/12 | 🟡 FLAGGED | Failed accounting rules: ['BS_001', 'BS_003', 'CF_002', 'XRECON_001'] |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q1_2020:
- Failed accounting rules: ['BS_003', 'XRECON_001']
#### Failed Rule Math Traces:
- `BS_003`: Cân đối tổng thể
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2020:
- Failed accounting rules: ['BS_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q4_2020:
- Failed accounting rules: ['IS_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận gộp
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2021:
- CRITICAL: No accounting rules evaluated (0/0 rules found - possible table parsing failure)

### Anomaly in Q3_2021:
- Failed accounting rules: ['BS_002', 'IS_001']
#### Failed Rule Math Traces:
- `BS_002`: Nguồn vốn
- `IS_001`: Doanh thu thuần

### Anomaly in Q2_2022:
- Failed accounting rules: ['BS_001', 'BS_002']
- CRITICAL: Placeholder dummy values detected: ['1,234']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản
- `BS_002`: Nguồn vốn

### Anomaly in Q4_2022:
- Failed accounting rules: ['IS_003', 'CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `IS_003`: LNST
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2023:
- Failed accounting rules: ['IS_001']
#### Failed Rule Math Traces:
- `IS_001`: Doanh thu thuần

### Anomaly in Q4_2023:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2024:
- Failed accounting rules: ['BS_001']
- CRITICAL: Placeholder dummy values detected: ['1,234,567', '2,345,678']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản

### Anomaly in Q4_2024:
- Failed accounting rules: ['BS_001']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản

### Anomaly in Q2_2025:
- Failed accounting rules: ['IS_002', 'IS_003', 'IS_004', 'CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận gộp
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2025:
- Failed accounting rules: ['BS_001', 'CF_002', 'XRECON_001']
- CRITICAL: Placeholder dummy values detected: ['1,234,567', '2,345,678']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q1_2026:
- Failed accounting rules: ['BS_001', 'BS_003']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản
- `BS_003`: Cân đối tổng thể

### Anomaly in Q2_2026:
- Failed accounting rules: ['BS_001', 'BS_003', 'CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `BS_001`: Tài sản
- `BS_003`: Cân đối tổng thể
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT
