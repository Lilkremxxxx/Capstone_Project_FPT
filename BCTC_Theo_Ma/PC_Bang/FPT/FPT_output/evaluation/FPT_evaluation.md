# Independent Benchmark Evaluation: FPT (2020-2026)

- **Evaluator:** BENCHMARK_EVALUATOR (Agent 2)
- **Target Ticker:** `FPT`
- **Filing Count:** 5
- **Overall Verdict:** **🔴 NEEDS_IMPROVEMENT**

---

## 1. Summary Metrics

| Metric | Target | Actual | Evaluation |
|---|---:|---:|:---:|
| Page Coverage | 100% | **100.0%** (232/232 pages) | 🟢 |
| Accounting Identities Pass Rate | 100% | **85.0%** (51/60 rules) | 🟡 |
| Total Filings Processed | 5 | **5/5** | 🟢 |

---

## 2. Filing Breakdown

| Period | PDF Pages | Extracted Pages | Rules Passed | Status | Issues |
|---|---:|---:|---:|:---:|---|
| Q2_2025 | 46 | 46 | 7/12 | 🟡 FLAGGED | Failed accounting rules: ['IS_002', 'IS_003', 'IS_004', 'CF_002', 'XRECON_001'] |
| Q3_2025 | 47 | 47 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |
| Q4_2025 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q1_2026 | 46 | 46 | 12/12 | 🟢 PASS | None (100% Balanced) |
| Q2_2026 | 47 | 47 | 10/12 | 🟡 FLAGGED | Failed accounting rules: ['CF_002', 'XRECON_001'] |

---

## 3. Detailed Audit Notes & Anomaly Analysis

### Anomaly in Q2_2025:
- Failed accounting rules: ['IS_002', 'IS_003', 'IS_004', 'CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `IS_002`: Lợi nhuận gộp
- `IS_003`: LNST
- `IS_004`: Cơ cấu LNST Cổ đông
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q3_2025:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT

### Anomaly in Q2_2026:
- Failed accounting rules: ['CF_002', 'XRECON_001']
#### Failed Rule Math Traces:
- `CF_002`: Tiền cuối kỳ
- `XRECON_001`: Đối chiếu Tiền CĐKT & LCTT
