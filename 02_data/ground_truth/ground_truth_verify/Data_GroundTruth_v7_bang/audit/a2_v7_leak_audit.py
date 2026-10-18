#!/usr/bin/env python3
"""Independent Audit Script for V7 Explanation Features (Leak & Contract Audit - A2).

Audits modules: ohlcv, news, market, bctc, esg.
Checks:
1. Contract: row count, sample_id alignment, column naming, fact schema, salience >= 0, direction, <= 8 facts.
2. Numbers: verify every number in phrase_vi is a formatted fact value, date, period, or window length.
3. Lookahead by perturbation: corrupt future data (t+1..) and verify sample outputs remain identical.
4. Label leakage: Spearman correlation of features with excess_return_5d on train split (|rho| > 0.15 flagged).
5. Forbidden phrases: detect future wording ('sẽ tăng', 'sẽ giảm', 'dự kiến tăng giá', 'chắc chắn').

Outputs: reports/A2_V7_LEAK_AUDIT.md (Vietnamese report)
"""
import argparse
import importlib
import json
import math
import os
import re
import sys
import time
from datetime import datetime

import numpy as np
import pandas as pd
from scipy import stats

# Path setup
AUDIT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(AUDIT_DIR)
SCRIPTS_DIR = os.path.join(PROJECT_ROOT, "scripts")
DATA_WORK_DIR = os.path.join(PROJECT_ROOT, "data", "work")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")

sys.path.insert(0, SCRIPTS_DIR)
from common import (
    calendar,
    fact,
    fmt_num,
    fmt_pct,
    fmt_price_k,
    fmt_ty,
    snap,
    work,
)

MODULE_NAMES = ["ohlcv", "news", "market", "bctc", "esg", "memory", "sector"]
FORBIDDEN_PHRASES = ["sẽ tăng", "sẽ giảm", "dự kiến tăng giá", "chắc chắn"]
EXPECTED_FACT_KEYS = {
    "modality",
    "metric",
    "value",
    "unit",
    "period",
    "source_span",
    "phrase_vi",
    "salience",
    "direction",
}
ALLOWED_DIRECTIONS = {"+", "-", None}


# ============================================================================
# Check 1: Contract Audit
# ============================================================================
def audit_contract(m: str, df: pd.DataFrame, sk: pd.DataFrame) -> dict:
    """Audit schema, row count, column naming, and fact properties."""
    errors = []
    warnings = []

    # 1. Row count & sample_id alignment
    if len(df) != len(sk):
        errors.append(f"Row count mismatch: got {len(df):,}, expected {len(sk):,}")

    if "sample_id" not in df.columns:
        errors.append("Missing required column 'sample_id'")
    else:
        if not df["sample_id"].is_unique:
            errors.append("Column 'sample_id' contains duplicate entries")
        if not df["sample_id"].equals(sk["sample_id"]):
            diff = set(sk["sample_id"]) - set(df["sample_id"])
            if diff:
                errors.append(f"Missing {len(diff):,} sample_ids present in skeleton")
            else:
                warnings.append("sample_id order does not match skeleton exactly")

    # 2. Column names
    facts_col = f"facts_{m}"
    if facts_col not in df.columns:
        errors.append(f"Missing required facts column '{facts_col}'")

    feat_cols = [c for c in df.columns if c not in ("sample_id", facts_col)]
    invalid_feat_cols = [c for c in feat_cols if not c.startswith(f"f_{m}_")]
    if invalid_feat_cols:
        errors.append(
            f"Found {len(invalid_feat_cols)} columns not following 'f_{m}_*' naming: {invalid_feat_cols[:5]}"
        )

    # 3. Facts validation
    total_facts = 0
    facts_per_sample = []
    invalid_keys_count = 0
    negative_salience_count = 0
    invalid_direction_count = 0
    exceed_max_facts_count = 0
    sample_fact_examples = []

    if facts_col in df.columns:
        for idx, (sid, raw_facts) in enumerate(zip(df["sample_id"], df[facts_col])):
            flist = []
            if isinstance(raw_facts, str):
                try:
                    flist = json.loads(raw_facts)
                except Exception as e:
                    errors.append(f"Sample {sid}: Failed to parse JSON in '{facts_col}': {e}")
                    continue
            elif isinstance(raw_facts, list):
                flist = raw_facts
            elif raw_facts is None or (isinstance(raw_facts, float) and math.isnan(raw_facts)):
                flist = []
            else:
                errors.append(f"Sample {sid}: Unknown format for '{facts_col}': {type(raw_facts)}")
                continue

            n_facts = len(flist)
            facts_per_sample.append(n_facts)
            total_facts += n_facts

            if n_facts > 8:
                exceed_max_facts_count += 1
                if exceed_max_facts_count <= 3:
                    errors.append(f"Sample {sid}: has {n_facts} facts (maximum allowed is 8)")

            for f in flist:
                if not isinstance(f, dict):
                    invalid_keys_count += 1
                    continue

                if set(f.keys()) != EXPECTED_FACT_KEYS:
                    invalid_keys_count += 1
                    if invalid_keys_count <= 3:
                        errors.append(f"Sample {sid}: fact keys mismatch: {set(f.keys())} vs {EXPECTED_FACT_KEYS}")

                sal = f.get("salience")
                if sal is not None and not (isinstance(sal, float) and math.isnan(sal)):
                    if not isinstance(sal, (int, float)) or sal < 0:
                        negative_salience_count += 1
                        if negative_salience_count <= 3:
                            errors.append(f"Sample {sid}: negative/invalid salience {sal} in metric {f.get('metric')}")

                d = f.get("direction")
                if d not in ALLOWED_DIRECTIONS:
                    invalid_direction_count += 1
                    if invalid_direction_count <= 3:
                        errors.append(f"Sample {sid}: invalid direction '{d}' (must be '+', '-', or None)")

            if len(sample_fact_examples) < 3 and n_facts > 0:
                sample_fact_examples.append({"sample_id": sid, "n_facts": n_facts, "facts": flist[:2]})

    facts_stat = {
        "min": int(np.min(facts_per_sample)) if facts_per_sample else 0,
        "mean": float(np.mean(facts_per_sample)) if facts_per_sample else 0.0,
        "median": float(np.median(facts_per_sample)) if facts_per_sample else 0.0,
        "max": int(np.max(facts_per_sample)) if facts_per_sample else 0,
        "zero_facts_count": int(sum(1 for x in facts_per_sample if x == 0)),
    }

    return {
        "pass": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "feature_columns_count": len(feat_cols),
        "feature_columns": feat_cols,
        "total_facts": total_facts,
        "facts_stat": facts_stat,
        "invalid_keys_count": invalid_keys_count,
        "negative_salience_count": negative_salience_count,
        "invalid_direction_count": invalid_direction_count,
        "exceed_max_facts_count": exceed_max_facts_count,
        "examples": sample_fact_examples,
    }


# ============================================================================
# Check 2: Numbers in phrase_vi Audit
# ============================================================================
CONTEXT_PATTERNS = [
    # Dates: dd/mm/yyyy, mm/yyyy, yyyy
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b"),
    re.compile(r"\b\d{1,2}/\d{4}\b"),
    re.compile(r"\b(?:19|20)\d{2}\b"),
    # Quarters: Q1..Q4, quý 1..4
    re.compile(r"\bQ[1-4](?:/\d{4})?\b", re.I),
    re.compile(r"\bquý\s+[1-4](?:/\d{4})?\b", re.I),
    # Window lengths / session counts: (?<![.,\d]) ensures no splitting of decimals like 15,9
    re.compile(r"(?<![.,\d])\d+\s*(?:phiên|ngày|tháng|năm|tuần|session|quy|quý|h|giờ|phút|giây)(?![.,\d])", re.I),
    # Standard counts in context
    re.compile(r"(?<![.,\d])\d+\s*(?:nguồn|lần|mã|bài|báo|tin|sự kiện|người|cuộc|đợt|bước|hạng|nhóm)(?![.,\d])", re.I),
    re.compile(r"\b(?:top|chuỗi|sau|gấp)\s*\d+\b(?![.,\d])", re.I),
    re.compile(r"\bT\+[0-5]\b"),
    re.compile(r"\bp\d+\b"),
    re.compile(r"\bMA\d+\b", re.I),
    re.compile(r"\bRSI\d+\b", re.I),
]


def _get_allowed_formatted_numbers(val: float) -> set:
    """Generate all valid Vietnamese format representations of a fact value."""
    allowed = set()
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return allowed

    candidates = [
        val,
        abs(val),
        val * 100,
        abs(val) * 100,
        val / 1e9,
        abs(val) / 1e9,
        val / 1000,
        abs(val) / 1000,
        val / 100,
        abs(val) / 100,
    ]
    for d in (0, 1, 2, 3):
        for base_v in candidates:
            try:
                s = fmt_num(base_v, d)
                allowed.add(s)
                allowed.add(s.replace(".", ""))  # unpunctuated thousands
                allowed.add(f"+{s}")
                allowed.add(f"-{s}")
                # Dot-based alternative (e.g. 15.9 instead of 15,9)
                s_dot = s.replace(",", ".")
                allowed.add(s_dot)
                allowed.add(s_dot.replace(".", ""))
                allowed.add(f"+{s_dot}")
                allowed.add(f"-{s_dot}")
            except Exception:
                pass

    # Round integer directly
    try:
        r_int = str(int(round(val)))
        allowed.add(r_int)
        allowed.add(f"+{r_int}")
        allowed.add(f"-{r_int}")
        r_abs = str(int(abs(round(val))))
        allowed.add(r_abs)
    except Exception:
        pass

    return allowed


def audit_numbers(m: str, df: pd.DataFrame, max_samples_check: int = None) -> dict:
    """Audit that every number in every phrase_vi equals formatted fact value or context."""
    facts_col = f"facts_{m}"
    if facts_col not in df.columns:
        return {"pass": False, "errors": [f"Missing {facts_col}"], "violations": []}

    total_phrases = 0
    total_violations = 0
    violation_examples = []

    # Iterate rows
    subset_df = df if max_samples_check is None else df.iloc[:max_samples_check]

    for sid, raw_facts in zip(subset_df["sample_id"], subset_df[facts_col]):
        flist = []
        if isinstance(raw_facts, str):
            try:
                flist = json.loads(raw_facts)
            except Exception:
                continue
        elif isinstance(raw_facts, list):
            flist = raw_facts
        else:
            continue

        for f in flist:
            phrase = f.get("phrase_vi")
            if not phrase or not isinstance(phrase, str):
                continue
            total_phrases += 1

            # Check if qualitative quote from report (e.g. ESG evidence)
            src = str(f.get("source_span", ""))
            metric = str(f.get("metric", ""))
            if m == "esg" and (src.startswith("esg:") or "quote" in metric or "evidence" in metric):
                # Verbatim quote from annual report
                continue

            val = f.get("value")
            period = str(f.get("period", ""))

            p = phrase
            # 1. Mask allowable context patterns
            for pat in CONTEXT_PATTERNS:
                p = pat.sub(" ", p)

            # Period numbers from fact['period']
            if period:
                for pdg in re.findall(r"\d+", period):
                    p = re.sub(rf"(?<![.,\d]){pdg}(?![.,\d])", " ", p)

            # 2. Tokenize numbers as \d+(?:[.,]\d+)* per Vietnamese format: '.' thousands, ',' decimals
            allowed = _get_allowed_formatted_numbers(val)
            tokens = re.findall(r"\d+(?:[.,]\d+)*", p)
            unmatched = []
            for tok in tokens:
                clean_tok = tok.strip(".,")
                if not clean_tok or clean_tok in ("__MASK__", "__VAL__"):
                    continue
                if clean_tok in allowed:
                    continue

                # Also check float equivalence in Vietnamese format (. thousands, , decimals)
                parsed_ok = False
                try:
                    if "," in clean_tok and "." in clean_tok:
                        f_val = float(clean_tok.replace(".", "").replace(",", "."))
                    elif "," in clean_tok:
                        f_val = float(clean_tok.replace(",", "."))
                    else:
                        f_val = float(clean_tok)

                    if val is not None and not (isinstance(val, float) and math.isnan(val)):
                        for target in (
                            val,
                            abs(val),
                            val * 100,
                            abs(val) * 100,
                            val / 1e9,
                            abs(val) / 1e9,
                            val / 1000,
                            abs(val) / 1000,
                            val / 100,
                            abs(val) / 100,
                        ):
                            if abs(f_val - target) < 1e-3:
                                parsed_ok = True
                                break
                except Exception:
                    pass

                if not parsed_ok:
                    unmatched.append(clean_tok)

            if unmatched:
                total_violations += 1
                if len(violation_examples) < 10:
                    violation_examples.append({
                        "sample_id": sid,
                        "metric": metric,
                        "fact_value": val,
                        "phrase_vi": phrase,
                        "unmatched_numbers": unmatched,
                    })

    return {
        "pass": total_violations == 0,
        "total_phrases_checked": total_phrases,
        "violations_count": total_violations,
        "violations_rate": float(total_violations / total_phrases) if total_phrases else 0.0,
        "examples": violation_examples,
    }


# ============================================================================
# Check 3: Lookahead by Perturbation Audit
# ============================================================================
def _normalize_date_series(s: pd.Series, tz: str = "Asia/Ho_Chi_Minh") -> pd.Series:
    """Normalise every date column with pd.to_datetime(...).dt.tz_localize(None) after converting to Asia/Ho_Chi_Minh."""
    dt = pd.to_datetime(s, errors="coerce")
    if hasattr(dt.dt, "tz") and dt.dt.tz is not None:
        dt = dt.dt.tz_convert(tz).dt.tz_localize(None)
    return dt


def _normalize_timestamp(t, tz: str = "Asia/Ho_Chi_Minh") -> pd.Timestamp:
    ts = pd.to_datetime(t)
    if hasattr(ts, "tzinfo") and ts.tzinfo is not None:
        ts = ts.tz_convert(tz).tz_localize(None)
    return ts


def _corrupt_inputs_after_t(inputs: dict, t_date: pd.Timestamp) -> dict:
    """Corrupt all input rows dated after session t."""
    corrupted = {}
    t_norm = _normalize_timestamp(t_date)
    date_col_candidates = [
        "date",
        "trade_date",
        "effective_trade_date",
        "effective_session",
        "publish_time",
        "published_at",
        "available_at",
        "bctc_available_at",
        "prediction_date",
    ]

    for k, v in inputs.items():
        if isinstance(v, pd.DatetimeIndex):
            v_dt = pd.to_datetime(v)
            if hasattr(v_dt, "tz") and v_dt.tz is not None:
                v_dt = v_dt.tz_convert("Asia/Ho_Chi_Minh").tz_localize(None)
            corrupted[k] = v[v_dt.normalize() <= t_norm.normalize()]
            continue
        if not isinstance(v, pd.DataFrame):
            corrupted[k] = v
            continue

        df_copy = v.copy()
        # Find date column
        dt_col = None
        for cand in date_col_candidates:
            if cand in df_copy.columns:
                dt_col = cand
                break

        if dt_col is not None:
            col_dt = _normalize_date_series(df_copy[dt_col])
            future_mask = col_dt.dt.normalize() > t_norm.normalize()

            # If it's an event-based table (articles, filings, evidence), drop future rows
            if k in (
                "news_articles_input",
                "news_context",
                "news_media_attention",
                "esg_evidence_corpus_v32",
                "esg_report_registry_v32",
                "esg_report_registry",
                "articles",
                "context",
                "media",
                "bctc_filings_v7",
            ) or ("filing" in k or "article" in k or "quote" in k):
                df_copy = df_copy[~future_mask].copy()
            elif k in ("skeleton", "samples"):
                # For skeleton / samples: corrupt future rows' features and drop future bctc
                if "excess_return_5d" in df_copy.columns:
                    df_copy.loc[future_mask, "excess_return_5d"] = df_copy.loc[future_mask, "excess_return_5d"] * 1000.0
                if "forward_return_5d" in df_copy.columns:
                    df_copy.loc[future_mask, "forward_return_5d"] = df_copy.loc[future_mask, "forward_return_5d"] * 1000.0
                if "bctc_filing_id" in df_copy.columns:
                    df_copy.loc[future_mask, "bctc_filing_id"] = np.nan
                if "bctc_available_at" in df_copy.columns:
                    df_copy.loc[future_mask, "bctc_available_at"] = np.nan
                if "bctc_published_at" in df_copy.columns:
                    df_copy.loc[future_mask, "bctc_published_at"] = np.nan
                if "v5_text_prompt_prefix" in df_copy.columns:
                    df_copy.loc[future_mask, "v5_text_prompt_prefix"] = "CORRUPTED_FUTURE_PROMPT"
            else:
                # Numeric perturbation: multiply numeric columns by 1000
                num_cols = df_copy.select_dtypes(include=[np.number]).columns
                for nc in num_cols:
                    if nc not in ("stock_id", "ticker_id", dt_col) and not ("date" in nc.lower() or "time" in nc.lower() or "at" in nc.lower()):
                        df_copy.loc[future_mask, nc] = df_copy.loc[future_mask, nc] * 1000.0

                # Text perturbation
                obj_cols = df_copy.select_dtypes(include=["object"]).columns
                for oc in obj_cols:
                    if oc not in ("ticker", "stock_id", "sample_id", dt_col) and not ("date" in oc.lower() or "time" in oc.lower() or "at" in oc.lower()):
                        df_copy.loc[future_mask, oc] = "CORRUPTED_FUTURE_TEXT"

        corrupted[k] = df_copy

    return corrupted


def audit_perturbation(
    m: str,
    module_obj,
    inputs: dict,
    sk: pd.DataFrame,
    n_samples: int = 30,
    seed: int = 42,
) -> dict:
    """Audit lookahead by corrupting data after t and recomputing."""
    if not hasattr(module_obj, "compute"):
        return {
            "pass": False,
            "error": f"Module {m} does not expose a compute(inputs) function",
            "samples_tested": 0,
            "violations_count": 0,
        }

    # Baseline compute on clean inputs
    print(f"  Computing baseline with clean inputs for {m}...")
    t0 = time.time()
    try:
        base_raw = module_obj.compute(inputs)
        base_df = base_raw[0] if isinstance(base_raw, tuple) else base_raw
    except Exception as e:
        return {
            "pass": False,
            "error": f"Base compute(inputs) failed for module {m}: {e}",
            "samples_tested": 0,
            "violations_count": 0,
        }
    print(f"  Baseline computed in {time.time() - t0:.2f}s ({len(base_df):,} rows)")

    # Key base_df by (ticker, date) or sample_id
    base_df = base_df.copy()
    has_sample_id = "sample_id" in base_df.columns
    if has_sample_id:
        base_lookup = base_df.set_index("sample_id")
    else:
        base_df["date"] = _normalize_date_series(base_df["date"])
        base_lookup = base_df.set_index(["ticker", "date"])

    feat_cols = [c for c in base_df.columns if c.startswith(f"f_{m}_")]
    facts_col = f"facts_{m}"

    # Pick n_samples random samples
    rng = np.random.RandomState(seed)
    # Pick dates with sufficient history and not the very last day
    sk_clean = sk.dropna(subset=["date", "ticker"]).copy()
    sk_clean["dt"] = _normalize_date_series(sk_clean["date"])
    # Filter to intermediate dates so future rows actually exist to corrupt
    min_date = sk_clean["dt"].quantile(0.1)
    max_date = sk_clean["dt"].quantile(0.85)
    valid_sk = sk_clean[(sk_clean["dt"] >= min_date) & (sk_clean["dt"] <= max_date)]

    sample_indices = rng.choice(valid_sk.index, size=min(n_samples, len(valid_sk)), replace=False)
    test_samples = valid_sk.loc[sample_indices]

    violations = []
    print(f"  Running perturbation test across {len(test_samples)} random samples...")

    for idx, (_, srow) in enumerate(test_samples.iterrows()):
        sid = srow["sample_id"]
        ticker = srow["ticker"]
        t_date = srow["dt"]

        # Corrupt inputs after t
        corrupted_inputs = _corrupt_inputs_after_t(inputs, t_date)

        # Recompute
        try:
            re_raw = module_obj.compute(corrupted_inputs)
            re_df = re_raw[0] if isinstance(re_raw, tuple) else re_raw
        except Exception as e:
            violations.append({
                "sample_id": sid,
                "ticker": ticker,
                "date": str(t_date),
                "error": f"Recompute crashed after corruption: {e}",
            })
            continue

        # Lookup sample row
        if has_sample_id:
            if sid not in re_df["sample_id"].values:
                violations.append({"sample_id": sid, "error": "Sample missing in recomputed DataFrame"})
                continue
            re_row = re_df[re_df["sample_id"] == sid].iloc[0]
            base_row = base_lookup.loc[sid]
        else:
            re_df["date"] = _normalize_date_series(re_df["date"])
            t_dt_norm = _normalize_timestamp(t_date)
            match = re_df[(re_df["ticker"] == ticker) & (re_df["date"].dt.normalize() == t_dt_norm.normalize())]
            if match.empty:
                violations.append({"sample_id": sid, "error": f"Row ({ticker}, {t_date}) missing in recomputed"})
                continue
            re_row = match.iloc[0]
            base_row = base_lookup.loc[(ticker, t_date)]

        # Compare features
        diffs = []
        for fc in feat_cols:
            bv = base_row.get(fc)
            rv = re_row.get(fc)
            if pd.isna(bv) and pd.isna(rv):
                continue
            if pd.isna(bv) != pd.isna(rv) or not np.isclose(float(bv), float(rv), rtol=1e-5, atol=1e-5):
                diffs.append((fc, bv, rv))

        # Compare facts
        if facts_col in base_row and facts_col in re_row:
            bfacts = json.loads(base_row[facts_col]) if isinstance(base_row[facts_col], str) else base_row[facts_col]
            rfacts = json.loads(re_row[facts_col]) if isinstance(re_row[facts_col], str) else re_row[facts_col]
            # Compare count and metric/value pairs
            if len(bfacts or []) != len(rfacts or []):
                diffs.append(("facts_count", len(bfacts or []), len(rfacts or [])))
            else:
                for b_f, r_f in zip(bfacts or [], rfacts or []):
                    if b_f.get("metric") != r_f.get("metric") or b_f.get("value") != r_f.get("value"):
                        diffs.append(("fact_change", b_f, r_f))
                        break

        if diffs:
            violations.append({
                "sample_id": sid,
                "ticker": ticker,
                "date": str(t_date),
                "diffs_count": len(diffs),
                "diff_examples": diffs[:3],
            })

    return {
        "pass": len(violations) == 0,
        "samples_tested": len(test_samples),
        "violations_count": len(violations),
        "violations": violations,
    }


# ============================================================================
# Check 4: Label Leakage Audit (Spearman correlation on train split)
# ============================================================================
def audit_label_leakage(m: str, df: pd.DataFrame, sk: pd.DataFrame) -> dict:
    """Compute Spearman correlation of every f_<m>_* with excess_return_5d on train split."""
    # Merge label and split from skeleton
    merged = df.merge(sk[["sample_id", "split", "excess_return_5d"]], on="sample_id", how="inner")
    train_df = merged[merged["split"] == "train"].copy()

    feat_cols = [c for c in df.columns if c.startswith(f"f_{m}_")]
    correlations = []
    suspicious = []

    for fc in feat_cols:
        sub = train_df[[fc, "excess_return_5d"]].dropna()
        if len(sub) < 30:
            continue

        # Spearman rank correlation
        res = stats.spearmanr(sub[fc], sub["excess_return_5d"])
        rho = float(res.statistic)
        pval = float(res.pvalue)

        entry = {
            "feature": fc,
            "spearman_rho": round(rho, 4),
            "abs_rho": round(abs(rho), 4),
            "p_value": pval,
            "n_samples": len(sub),
        }
        correlations.append(entry)

        # Flag threshold |rho| > 0.15
        if abs(rho) > 0.15:
            suspicious.append(entry)

    correlations.sort(key=lambda x: x["abs_rho"], reverse=True)

    return {
        "pass": len(suspicious) == 0,
        "train_samples_count": len(train_df),
        "features_evaluated": len(correlations),
        "suspicious_count": len(suspicious),
        "suspicious_features": suspicious,
        "top_correlations": correlations[:10],
    }


# ============================================================================
# Check 5: Forbidden Future Wording Audit
# ============================================================================
def audit_phrases(m: str, df: pd.DataFrame) -> dict:
    """Check phrases for forbidden future wording: 'sẽ tăng', 'sẽ giảm', 'dự kiến tăng giá', 'chắc chắn'."""
    facts_col = f"facts_{m}"
    if facts_col not in df.columns:
        return {"pass": False, "errors": [f"Missing {facts_col}"], "violations": []}

    wording_counts = {w: 0 for w in FORBIDDEN_PHRASES}
    violations = []
    total_phrases = 0

    for sid, raw_facts in zip(df["sample_id"], df[facts_col]):
        flist = []
        if isinstance(raw_facts, str):
            try:
                flist = json.loads(raw_facts)
            except Exception:
                continue
        elif isinstance(raw_facts, list):
            flist = raw_facts
        else:
            continue

        for f in flist:
            phrase = f.get("phrase_vi")
            if not phrase or not isinstance(phrase, str):
                continue
            total_phrases += 1

            # Skip ESG raw quote excerpts if they originate from historical corporate reports
            src = str(f.get("source_span", ""))
            if m == "esg" and src.startswith("esg:"):
                continue

            phrase_lower = phrase.lower()
            found_words = [w for w in FORBIDDEN_PHRASES if w in phrase_lower]
            if found_words:
                for w in found_words:
                    wording_counts[w] += 1
                violations.append({
                    "sample_id": sid,
                    "metric": f.get("metric"),
                    "forbidden_words": found_words,
                    "phrase_vi": phrase,
                })

    return {
        "pass": len(violations) == 0,
        "total_phrases_checked": total_phrases,
        "total_violations": len(violations),
        "forbidden_word_breakdown": wording_counts,
        "examples": violations[:10],
    }


# ============================================================================
# In-Memory Unit Test Suite (Synthetic Module)
# ============================================================================
def run_self_tests():
    """Unit-test the audit suite against a tiny synthetic module in memory."""
    print("=" * 70)
    print("RUNNING AUDITOR SELF-TESTS (IN-MEMORY SYNTHETIC MODULE)")
    print("=" * 70)

    # 1. Create synthetic skeleton
    dates = pd.date_range("2024-01-01", periods=10, freq="B")
    sample_ids = [f"SYNTH_{i:04d}" for i in range(20)]
    tickers = ["ABC", "XYZ"] * 10
    sk_dates = [dates[i // 2] for i in range(20)]
    splits = ["train"] * 14 + ["val"] * 3 + ["test"] * 3
    excess_returns = np.random.RandomState(42).normal(0, 2.5, 20)

    synth_sk = pd.DataFrame({
        "sample_id": sample_ids,
        "ticker": tickers,
        "date": sk_dates,
        "split": splits,
        "excess_return_5d": excess_returns,
    })

    # 2. Define synthetic module compute function
    class SyntheticModule:
        @staticmethod
        def compute(inputs: dict) -> pd.DataFrame:
            df = inputs["ohlcv"].sort_values(["ticker", "date"]).copy()
            df["f_synth_ret1"] = df.groupby("ticker")["close"].pct_change() * 100.0
            # Build valid facts
            facts_list = []
            for _, row in df.iterrows():
                val = row["f_synth_ret1"]
                if pd.isna(val):
                    facts_list.append(json.dumps([]))
                else:
                    f = fact(
                        modality="synth",
                        metric="ret1",
                        value=val,
                        unit="%",
                        period="1d",
                        source_span="ohlcv.close",
                        phrase_vi=f"Thay đổi {fmt_pct(val, 1)} trong 1 phiên",
                        salience=abs(val) / 2.0,
                        direction="+" if val > 0 else "-",
                    )
                    facts_list.append(json.dumps([f]))
            df["facts_synth"] = facts_list
            return df[["sample_id", "ticker", "date", "f_synth_ret1", "facts_synth"]]

    # 3. Create synthetic input
    synth_inputs = {
        "ohlcv": pd.DataFrame({
            "sample_id": sample_ids,
            "ticker": tickers,
            "date": sk_dates,
            "close": [10.0 + i * 0.5 for i in range(20)],
        })
    }

    # Run clean compute
    clean_output = SyntheticModule.compute(synth_inputs)
    clean_parquet = clean_output[["sample_id", "f_synth_ret1", "facts_synth"]]

    # Test 1: Contract audit passes on clean data
    res_c = audit_contract("synth", clean_parquet, synth_sk)
    assert res_c["pass"], f"Contract audit failed unexpectedly: {res_c['errors']}"
    assert res_c["total_facts"] == 18

    # Test 1b: Contract audit catches negative salience
    bad_output = clean_parquet.copy()
    bad_fact = fact("synth", "ret1", 5.0, "%", "1d", "s", "Tăng 5,0%", -1.5, "+")
    bad_output.loc[0, "facts_synth"] = json.dumps([bad_fact])
    res_bad_c = audit_contract("synth", bad_output, synth_sk)
    assert not res_bad_c["pass"], "Contract audit failed to catch negative salience"
    assert res_bad_c["negative_salience_count"] > 0

    # Test 2: Number audit passes on formatted phrase
    res_num = audit_numbers("synth", clean_parquet)
    assert res_num["pass"], f"Number audit failed unexpectedly: {res_num}"

    # Test 2b: Number audit catches illegal hardcoded number
    bad_num_output = clean_parquet.copy()
    illegal_fact = fact("synth", "ret1", 5.0, "%", "1d", "s", "Tăng 99,99% đột biến", 2.0, "+")
    bad_num_output.loc[1, "facts_synth"] = json.dumps([illegal_fact])
    res_bad_num = audit_numbers("synth", bad_num_output)
    assert not res_bad_num["pass"], "Number audit failed to catch illegal unformatted number"
    assert res_bad_num["violations_count"] > 0

    # Test 3: Perturbation audit passes on leak-free module
    res_pert = audit_perturbation("synth", SyntheticModule, synth_inputs, synth_sk, n_samples=5)
    assert res_pert["pass"], f"Perturbation audit failed on leak-free module: {res_pert}"

    # Test 3b: Perturbation audit catches lookahead module
    class LeakyModule:
        @staticmethod
        def compute(inputs: dict) -> pd.DataFrame:
            df = inputs["ohlcv"].sort_values(["ticker", "date"]).copy()
            # Future lookahead: shift(-1)
            df["f_synth_ret1"] = df.groupby("ticker")["close"].shift(-1)
            df["facts_synth"] = json.dumps([])
            return df[["sample_id", "ticker", "date", "f_synth_ret1", "facts_synth"]]

    res_leaky = audit_perturbation("synth", LeakyModule, synth_inputs, synth_sk, n_samples=5)
    assert not res_leaky["pass"], "Perturbation audit failed to detect future lookahead!"
    assert res_leaky["violations_count"] > 0

    # Test 4: Label leakage audit
    res_leak = audit_label_leakage("synth", clean_output, synth_sk)
    assert res_leak["pass"] or len(res_leak["suspicious_features"]) == 0

    # Test 5: Forbidden phrase audit
    bad_phrase_output = clean_output.copy()
    phrase_fact = fact("synth", "ret1", 5.0, "%", "1d", "s", "Cổ phiếu chắc chắn sẽ tăng mạnh", 2.0, "+")
    bad_phrase_output.loc[0, "facts_synth"] = json.dumps([phrase_fact])
    res_phr = audit_phrases("synth", bad_phrase_output)
    assert not res_phr["pass"], "Forbidden phrases check failed to catch 'chắc chắn' / 'sẽ tăng'"
    assert res_phr["total_violations"] > 0

    print("ALL AUDITOR SELF-TESTS PASSED SUCCESSFULLY (5/5 Checks Verified)!\n")


# ============================================================================
# Markdown Report Generator (in Vietnamese)
# ============================================================================
def generate_markdown_report(audit_results: dict, output_file: str):
    """Generate reports/A2_V7_LEAK_AUDIT.md in Vietnamese."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    md = []
    md.append("# BÁO CÁO KIỂM TOÁN ĐỘC LẬP: RÒ RỈ VÀ CHUẨN ĐẶC TẢ TÍNH NĂNG V7 (A2)")
    md.append(f"\n*Thời điểm kiểm toán: {now_str} | Kiểm toán viên độc lập A2*\n")

    md.append("## 1. TỔNG QUAN KIỂM TOÁN (EXECUTIVE SUMMARY)\n")
    md.append(
        "Kiểm toán độc lập 6 module tính năng giải thích (`ohlcv`, `news`, `market`, `bctc`, `esg`, `memory`) "
        "theo đặc tả `SPEC_V7_FEATURES.md` và `scripts/common.py`. Kiểm toán bao gồm 5 tiêu chí độc lập:\n"
    )
    md.append("- **1. Contract (Hợp đồng dữ liệu)**: Khớp 79.676 sample_id, đúng tiền tố `f_<m>_*`, schema fact, `salience >= 0`, `direction in {'+','-',None}`, `<= 8` facts/sample.")
    md.append("- **2. Con số trong diễn giải (`phrase_vi`)**: Mọi số phải là format hợp lệ từ `fact.value` hoặc là ngày/kỳ/độ dài cửa sổ.")
    md.append("- **3. Lookahead bằng nhiễu (Perturbation)**: Nhiễu toàn bộ dữ liệu sau session $t$ (nhân 1.000, xáo trộn text, loại bỏ tin/báo cáo tương lai), recompute và so sánh kết quả tại $t$.")
    md.append("- **4. Rò rỉ nhãn (Label Leakage)**: Tương quan Spearman với `excess_return_5d` trên tập `train`, gắn cờ cảnh báo nếu $|\rho| > 0.15$.")
    md.append("- **5. Từ ngữ cấm**: Phát hiện từ ngữ dự đoán tương lai ('sẽ tăng', 'sẽ giảm', 'dự kiến tăng giá', 'chắc chắn').\n")

    # Summary table
    md.append("| Module | Trạng thái Parquet | Hợp đồng (Contract) | Con số (Numbers) | Lookahead (Nhiễu) | Rò rỉ nhãn (rho > 0.15) | Từ ngữ cấm | Kết luận |")
    md.append("|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")

    for m in MODULE_NAMES:
        res = audit_results.get(m)
        if not res or not res.get("file_exists"):
            md.append(f"| **{m}** | ❌ Chưa có | - | - | - | - | - | BỎ QUA |")
            continue

        c_pass = "✅ ĐẠT" if res["contract"]["pass"] else "❌ LỖI"
        n_pass = "✅ ĐẠT" if res["numbers"]["pass"] else f"⚠️ {res['numbers']['violations_count']} lỗi"
        p_pass = "✅ ĐẠT" if res["perturbation"]["pass"] else f"❌ {res['perturbation']['violations_count']} mẫu lệch"
        l_pass = "✅ ĐẠT" if res["label_leakage"]["pass"] else f"⚠️ {res['label_leakage']['suspicious_count']} cột nghi vấn"
        ph_pass = "✅ ĐẠT" if res["phrases"]["pass"] else f"❌ {res['phrases']['total_violations']} vi phạm"

        overall = "✅ HOÀN HẢO" if (
            res["contract"]["pass"]
            and res["numbers"]["pass"]
            and res["perturbation"]["pass"]
            and res["label_leakage"]["pass"]
            and res["phrases"]["pass"]
        ) else "⚠️ CẦN SỬA"
        md.append(f"| **{m}** | ✅ Tồn tại | {c_pass} | {n_pass} | {p_pass} | {l_pass} | {ph_pass} | **{overall}** |")

    md.append("\n---\n")

    # Detailed section for each module
    for m in MODULE_NAMES:
        res = audit_results.get(m)
        md.append(f"## 2. KẾT QUẢ CHI TIẾT MODULE: `{m.upper()}`\n")
        if not res or not res.get("file_exists"):
            md.append(f"> Module `{m}` chưa hoàn thành hoặc chưa có file `data/work/feat_{m}.parquet`.\n")
            continue

        # Contract
        c = res["contract"]
        md.append("### 2.1. Hợp đồng dữ liệu (Contract)")
        md.append(f"- Số dòng: `{res.get('n_rows', 0):,}` (Khớp skeleton: {c['pass']})")
        md.append(f"- Số cột tính năng `f_{m}_*`: `{c['feature_columns_count']}` cột")
        md.append(f"- Tổng số facts trích xuất: `{c['total_facts']:,}`")
        md.append(f"- Thống kê facts/sample: Min={c['facts_stat']['min']}, Trung bình={c['facts_stat']['mean']:.2f}, Trung vị={c['facts_stat']['median']}, Max={c['facts_stat']['max']}")
        md.append(f"- Số mẫu không có facts nào: `{c['facts_stat']['zero_facts_count']:,}`")
        if c["errors"]:
            md.append("\n**Lỗi Contract:**")
            for err in c["errors"][:5]:
                md.append(f"- ❌ {err}")
        else:
            md.append("- ✅ Tất cả các fact tuân thủ nghiêm ngặt schema `common.fact`, salience >= 0, direction hợp lệ, tối đa 8 facts/sample.")

        # Numbers
        num = res["numbers"]
        md.append("\n### 2.2. Kiểm toán con số trong diễn giải (`phrase_vi`)")
        md.append(f"- Tổng số cụm diễn giải đã duyệt: `{num['total_phrases_checked']:,}`")
        md.append(f"- Số trường hợp con số không khớp fact value / quy tắc: `{num['violations_count']}`")
        if num["examples"]:
            md.append("\n**Ví dụ vi phạm số:**")
            for ex in num["examples"][:5]:
                md.append(f"- Mẫu `{ex['sample_id']}` ({ex['metric']}): Số không khớp `{ex['unmatched_numbers']}` | Value: `{ex['fact_value']}` | Câu: *\"{ex['phrase_vi']}\"*")
        else:
            md.append("- ✅ 100% các con số xuất hiện trong `phrase_vi` được định dạng chuẩn xác từ `fact.value` hoặc là ngày/kỳ/cửa sổ giao dịch.")

        # Perturbation
        pert = res["perturbation"]
        md.append("\n### 2.3. Kiểm tra Lookahead bằng phương pháp Nhiễu (Perturbation)")
        md.append(f"- Số mẫu kiểm tra ngẫu nhiên: `{pert['samples_tested']}` mẫu")
        md.append(f"- Số mẫu bị ảnh hưởng khi nhiễu dữ liệu tương lai (> t): `{pert['violations_count']}` mẫu")
        if pert.get("error"):
            md.append(f"- ⚠️ Lỗi thực thi kiểm tra nhiễu: `{pert['error']}`")
        elif pert["violations"]:
            md.append("\n**Phát hiện rò rỉ tương lai (Lookahead Leakage):**")
            for vio in pert["violations"][:5]:
                if vio.get("error"):
                    md.append(f"- Mẫu `{vio['sample_id']}` ({vio.get('ticker')}, {vio.get('date')}): Lỗi recompute sau nhiễu: `{vio['error']}`")
                else:
                    md.append(f"- Mẫu `{vio['sample_id']}` ({vio.get('ticker')}, {vio.get('date')}): `{vio.get('diffs_count')}` giá trị thay đổi khi tương lai bị nhiễu!")
                if "diff_examples" in vio:
                    for d in vio["diff_examples"]:
                        md.append(f"  + Lệch tại `{d[0]}`: ban đầu `{d[1]}`, sau nhiễu `{d[2]}`")
        else:
            md.append("- ✅ Tuyệt đối không có Lookahead: Khi toàn bộ dữ liệu ngày > t bị nhân 1.000 hoặc xóa bỏ, kết quả tính năng và fact tại session t hoàn toàn không đổi.")

        # Label leakage
        ll = res["label_leakage"]
        md.append("\n### 2.4. Kiểm tra rò rỉ nhãn (Label Leakage với `excess_return_5d` trên Train)")
        md.append(f"- Số tính năng kiểm tra tương quan Spearman: `{ll['features_evaluated']}`")
        md.append(f"- Số tính năng vượt ngưỡng cảnh báo (|rho| > 0.15): `{ll['suspicious_count']}`")
        if ll["suspicious_features"]:
            md.append("\n**CẢNH BÁO TÍNH NĂNG TƯƠNG QUAN BẤT THƯỜNG VỚI NHÃN:**")
            for sf in ll["suspicious_features"]:
                md.append(f"- ⚠️ `{sf['feature']}`: Spearman rho = `{sf['spearman_rho']}` (p = {sf['p_value']:.2e}, n = {sf['n_samples']:,})")
        else:
            md.append("- ✅ Không có rò rỉ nhãn: Mọi tính năng đều có |rho| <= 0.15 đối với nhãn tương lai 5 phiên.")

        if ll["top_correlations"]:
            md.append("\n**Top 5 tính năng có tương quan cao nhất:**")
            for tc in ll["top_correlations"][:5]:
                md.append(f"- `{tc['feature']}`: rho = `{tc['spearman_rho']}` (|rho| = {tc['abs_rho']})")

        # Phrases
        ph = res["phrases"]
        md.append("\n### 2.5. Kiểm tra từ ngữ cấm (Forbidden Future Wording)")
        md.append(f"- Tổng số cụm từ kiểm tra: `{ph['total_phrases_checked']:,}`")
        md.append(f"- Số vi phạm phát hiện: `{ph['total_violations']}`")
        if ph["examples"]:
            md.append("\n**Các cụm từ vi phạm phát hiện:**")
            for phex in ph["examples"][:5]:
                md.append(f"- Mẫu `{phex['sample_id']}`: chứa từ `{phex['forbidden_words']}` trong câu: *\"{phex['phrase_vi']}\"*")
        else:
            md.append("- ✅ Không chứa bất kỳ từ cấm đoán tương lai nào ('sẽ tăng', 'sẽ giảm', 'dự kiến tăng giá', 'chắc chắn').")

        md.append("\n---\n")

    # Conclusion & Recommendations
    md.append("## 3. KẾT LUẬN & KIẾN NGHỊ KIỂM TOÁN\n")
    all_passed = all(
        res.get("file_exists")
        and res["contract"]["pass"]
        and res["numbers"]["pass"]
        and res["perturbation"]["pass"]
        and res["label_leakage"]["pass"]
        and res["phrases"]["pass"]
        for res in audit_results.values()
        if res.get("file_exists")
    )
    if all_passed and len([m for m in MODULE_NAMES if audit_results.get(m, {}).get("file_exists")]) == len(MODULE_NAMES):
        md.append("🎉 **TẤT CẢ CÁC MODULE ĐÃ VƯỢT QUA KIỂM TOÁN TOÀN DIỆN V7 KHÔNG RÒ RỈ.**")
        md.append("Dữ liệu sẵn sàng tích hợp cho các pipeline giải thích và huấn luyện mô hình đa phương thức.")
    else:
        md.append("⚠️ **CÁC ĐIỂM CẦN LƯU Ý VÀ KHẮC PHỤC:**")
        for m in MODULE_NAMES:
            res = audit_results.get(m)
            if not res or not res.get("file_exists"):
                md.append(f"- **Module `{m}`**: Cần tạo và hoàn thiện file `feat_{m}.parquet`.")
                continue
            issues = []
            if not res["contract"]["pass"]:
                issues.append("sửa lỗi hợp đồng schema/keys")
            if not res["numbers"]["pass"]:
                issues.append(f"sửa {res['numbers']['violations_count']} lỗi format số trong câu")
            if not res["perturbation"]["pass"]:
                issues.append("KHẮC PHỤC RÒ RỈ LOOKAHEAD trong hàm compute()")
            if not res["label_leakage"]["pass"]:
                issues.append(f"kiểm tra {res['label_leakage']['suspicious_count']} cột tương quan nhãn bất thường")
            if not res["phrases"]["pass"]:
                issues.append("loại bỏ từ ngữ cấm đoán tương lai")
            if issues:
                md.append(f"- **Module `{m}`**: {', '.join(issues)}.")

    content = "\n".join(md)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"\n[REPORT WRITTEN] Saved report to {output_file}")


# ============================================================================
# Input Builders for Perturbation Testing
# ============================================================================
def build_inputs_for_module(m: str, mod) -> dict:
    """Build or load the inputs dictionary for a given module."""
    # 1. Try helper functions on the module
    for helper_name in ("load_inputs", "build_inputs", "get_inputs", "read_inputs", "load_data"):
        if hasattr(mod, helper_name):
            try:
                fn = getattr(mod, helper_name)
                print(f"  Using {m}.{helper_name}() to build inputs...")
                return fn()
            except Exception as e:
                print(f"  Call to {m}.{helper_name}() failed: {e}")

    # 2. Fallback to standard input loading per SPEC_V7_FEATURES
    print(f"  Building default inputs dictionary for module {m}...")
    sk = work("skeleton")
    inputs = {"skeleton": sk}

    if m == "ohlcv":
        inputs["ohlcv_daily"] = snap("ohlcv_daily")
        inputs["features_daily"] = snap("features_daily")
        inputs["features_explain"] = snap("features_explain")
    elif m == "news":
        inputs["news_articles_input"] = snap("news_articles_input")
        inputs["articles"] = inputs["news_articles_input"]
        inputs["news_media_attention"] = snap("news_media_attention")
        inputs["media"] = inputs["news_media_attention"]
        inputs["news_context"] = snap("news_context")
        inputs["context"] = inputs["news_context"]
        inputs["ohlcv_daily"] = snap("ohlcv_daily")
        inputs["ohlcv"] = inputs["ohlcv_daily"]
    elif m == "market":
        inputs["macro_daily"] = snap("macro_daily")
        inputs["features_daily"] = snap("features_daily")
        inputs["ohlcv_daily"] = snap("ohlcv_daily", [
            "stock_id", "date", "adj_close_pit", "foreign_buy_val",
            "foreign_sell_val", "matched_value", "foreign_owned_pct",
            "foreign_current_room", "foreign_total_room"
        ])
        esg_raw = snap("esg_canonical_raw_v32", ["stock_id", "sector", "sector_group"]).drop_duplicates()
        inputs["esg_canonical_raw_v32"] = esg_raw
        inputs["esg"] = esg_raw
        # SBV decisions (scripts/ref_sbv_policy_rates.py); corrupted by effective_session like other dated inputs
        inputs["policy_events"] = work("sbv_policy_rate_events")
    elif m == "bctc":
        inputs["calendar"] = calendar()
        filings_path = os.path.join(DATA_WORK_DIR, "bctc_filings_v7.parquet")
        if os.path.exists(filings_path):
            inputs["bctc_filings_v7"] = pd.read_parquet(filings_path)
    elif m == "esg":
        inputs["esg_report_registry"] = snap("esg_report_registry_v32")
        inputs["esg_report_registry_v32"] = inputs["esg_report_registry"]
        inputs["esg_canonical_raw"] = snap("esg_canonical_raw_v32")
        inputs["esg_canonical_raw_v32"] = inputs["esg_canonical_raw"]
        inputs["esg_features_report_level"] = snap("esg_features_report_level_v32")
        inputs["esg_features_report_level_v32"] = inputs["esg_features_report_level"]
        clean_path = os.path.join(DATA_WORK_DIR, "esg_evidence_clean.parquet")
        if os.path.exists(clean_path):
            inputs["esg_evidence_clean"] = pd.read_parquet(clean_path)
        else:
            inputs["esg_evidence_clean"] = snap("esg_evidence_corpus_v32")
        inputs["ohlcv_daily"] = snap("ohlcv_daily", columns=["date"])
    elif m == "sector":
        return mod.load_inputs()
    elif m == "memory":
        if hasattr(mod, "load_inputs"):
            return mod.load_inputs()
        o = snap("ohlcv_daily", ["stock_id", "date", "adj_close_pit"]).rename(columns={"stock_id": "ticker"})
        n = snap("news_articles_input", ["article_id", "ticker", "effective_trade_date", "catalyst_type_fixed",
                                         "growth_direction_fixed"])
        sk = work("skeleton")[["sample_id", "ticker", "date"]]
        return {"ohlcv": o, "news": n, "samples": sk}

    return inputs


# ============================================================================
# Main Execution
# ============================================================================
def run_audit(target_modules=None, poll=False, timeout_minutes=45):
    """Run audit across modules."""
    print("=" * 70)
    print("STARTING INDEPENDENT AUDIT A2: V7 LEAK & CONTRACT AUDIT")
    print("=" * 70)

    modules_to_audit = target_modules if target_modules else MODULE_NAMES
    sk = work("skeleton")
    print(f"Loaded skeleton: {len(sk):,} rows")

    start_time = time.time()
    poll_interval = 180  # 3 minutes

    if poll:
        print(f"Polling mode enabled. Waiting up to {timeout_minutes} minutes for parquet files...")
        while time.time() - start_time < timeout_minutes * 60:
            existing = [
                m for m in modules_to_audit
                if os.path.exists(os.path.join(DATA_WORK_DIR, f"feat_{m}.parquet"))
            ]
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Found {len(existing)}/{len(modules_to_audit)} parquets: {existing}")
            if len(existing) == len(modules_to_audit):
                print("All target parquet files found! Proceeding with audit...")
                break
            time.sleep(poll_interval)

    audit_results = {}

    for m in modules_to_audit:
        print(f"\n" + "-" * 60)
        print(f"AUDITING MODULE: {m.upper()}")
        print("-" * 60)

        parquet_file = os.path.join(DATA_WORK_DIR, f"feat_{m}.parquet")
        script_file = os.path.join(SCRIPTS_DIR, f"v7_feat_{m}.py")
        if not os.path.exists(script_file):
            alt_script = os.path.join(SCRIPTS_DIR, f"v7_{m}.py")
            if os.path.exists(alt_script):
                script_file = alt_script

        if not os.path.exists(parquet_file):
            print(f"Parquet file {parquet_file} does NOT exist yet. Skipping gracefully.")
            audit_results[m] = {"file_exists": False}
            continue

        print(f"Loading {parquet_file}...")
        df = pd.read_parquet(parquet_file)
        print(f"Loaded {len(df):,} rows, {len(df.columns)} columns.")

        # 1. Contract Audit
        print("\n[1/5] Checking Contract & Schema...")
        res_contract = audit_contract(m, df, sk)
        print(f"  Contract Pass: {res_contract['pass']} (Errors: {len(res_contract['errors'])})")

        # 2. Number Audit
        print("\n[2/5] Checking Numbers in phrase_vi...")
        res_numbers = audit_numbers(m, df)
        print(f"  Numbers Pass: {res_numbers['pass']} (Violations: {res_numbers['violations_count']})")

        # 3. Lookahead Perturbation Audit
        print("\n[3/5] Checking Lookahead via Perturbation...")
        res_pert = {"pass": False, "samples_tested": 0, "violations_count": 0}
        if os.path.exists(script_file):
            try:
                mod_name = f"v7_feat_{m}"
                if not os.path.exists(os.path.join(SCRIPTS_DIR, f"{mod_name}.py")):
                    mod_name = f"v7_{m}"

                if mod_name in sys.modules:
                    mod = importlib.reload(sys.modules[mod_name])
                else:
                    mod = importlib.import_module(mod_name)

                inputs = build_inputs_for_module(m, mod)
                res_pert = audit_perturbation(m, mod, inputs, sk, n_samples=30)
                print(f"  Perturbation Pass: {res_pert['pass']} (Violations: {res_pert['violations_count']})")
            except Exception as e:
                print(f"  Could not run perturbation on module {m}: {e}")
                res_pert["error"] = str(e)
        else:
            print(f"  Script {script_file} does not exist. Skipping perturbation test.")
            res_pert["error"] = f"Script {script_file} not found"

        # 4. Label Leakage Audit
        print("\n[4/5] Checking Label Leakage (Spearman correlation with excess_return_5d)...")
        res_label = audit_label_leakage(m, df, sk)
        print(f"  Label Leakage Pass: {res_label['pass']} (Suspicious |rho| > 0.15: {res_label['suspicious_count']})")

        # 5. Forbidden Phrases Audit
        print("\n[5/5] Checking Forbidden Future Wording...")
        res_phrases = audit_phrases(m, df)
        print(f"  Phrases Pass: {res_phrases['pass']} (Violations: {res_phrases['total_violations']})")

        audit_results[m] = {
            "file_exists": True,
            "n_rows": len(df),
            "contract": res_contract,
            "numbers": res_numbers,
            "perturbation": res_pert,
            "label_leakage": res_label,
            "phrases": res_phrases,
        }

    # Generate Vietnamese markdown report
    report_file = os.path.join(REPORTS_DIR, "A2_V7_LEAK_AUDIT.md")
    generate_markdown_report(audit_results, report_file)
    print("\n" + "=" * 70)
    print("AUDIT EXECUTION COMPLETE!")
    print("=" * 70)
    return audit_results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="V7 Explanation Features Leak & Contract Audit")
    parser.add_argument("--self-test", action="store_true", help="Run in-memory unit tests")
    parser.add_argument("--poll", action="store_true", help="Poll until parquets exist")
    parser.add_argument("--module", type=str, help="Audit specific module only (e.g. ohlcv)")
    parser.add_argument("--timeout", type=int, default=45, help="Polling timeout in minutes")
    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
    else:
        target_mods = [args.module] if args.module else None
        run_audit(target_modules=target_mods, poll=args.poll, timeout_minutes=args.timeout)
