"""
Phase 8: write the Vietcap IQ figures, the 22 BCTC candidate features and the OCR-vs-API reconciliation flags back into
BCTC_Done/bctc_multimodal_dataset.{parquet,csv} (one row per filing_id; filings without API data get NaN).
Rerun after etl_build_multimodal_dataset.py / enrich_publication_dataset.py, which rebuild the file without these columns.
"""

import os
import sys

import numpy as np
import pandas as pd

CRAWLER = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(CRAWLER, "scripts"))
from enrich_publication_dataset import backup_file  # noqa: E402

DONE = os.path.join(CRAWLER, "BCTC_Done")
DATA = os.path.join(DONE, "finstar")
REPORTS = os.path.join(CRAWLER, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports")
BACKUPS = os.path.join(CRAWLER, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "backups")
TY = 1e9


UNIT_ERR_LG = 2.5  # |log10(OCR / Vietcap)| >= 2.5: OCR column is ~1000x or more off (lost unit)
OCR_COLS = ("total_assets_ty_vnd", "equity_ty_vnd", "revenue_ty_vnd", "npat_ty_vnd", "npat_parent_ty_vnd")


def unit_error_flags(dataset, vietcap):
    """Per filing: Vietcap total assets / equity (tỷ) and the OCR *_ty_vnd columns that are >=~1000x off Vietcap."""
    v = dataset[["filing_id", "ticker", "year", "quarter", "sector", *OCR_COLS]].merge(
        vietcap, on=["ticker", "year", "quarter"], how="left", validate="one_to_one")
    bank = v.sector.astype(str).str.upper().str.contains("BANK")
    ref = {"total_assets_ty_vnd": v.bsa53, "equity_ty_vnd": v.bsa78, "npat_ty_vnd": v.isa20, "npat_parent_ty_vnd": v.isa22,
           "revenue_ty_vnd": v.isb38.where(bank, v.isa3)}
    bad = pd.DataFrame({c: (np.log10((v[c].abs() / (ref[c].abs() / TY)).replace([0, np.inf], np.nan)).abs() >= UNIT_ERR_LG)
                        for c in OCR_COLS}, index=v.index)
    fixed = {f"ocr_api_fixed_{c}": v[c].where(~bad[c], ref[c] / TY) for c in OCR_COLS}  # Vietcap value where OCR lost its unit
    return pd.DataFrame({
        "filing_id": v.filing_id, "api_total_assets_ty_vnd": v.bsa53 / TY, "api_equity_ty_vnd": v.bsa78 / TY,
        "ocr_api_unit_error_n": bad.sum(axis=1).astype("Int64"),
        "ocr_api_unit_error_fields": bad.apply(lambda r: ",".join(c for c in OCR_COLS if r[c]), axis=1), **fixed})


def build(dataset, filing, facts, recon, vietcap):
    facts = facts.drop(columns=["ticker", "year", "quarter"]).rename(columns={"is_bank": "api_is_bank"})
    for c in ["revenue", "npat_parent", "cfo_q"]:
        facts[c] = facts[c] / TY
    facts = facts.rename(columns={"revenue": "api_revenue_ty_vnd", "npat_parent": "api_npat_parent_ty_vnd",
                                  "cfo_q": "api_cfo_q_ty_vnd"})
    facts = facts.rename(columns={c: f"api_{c}" for c in facts if not c.startswith("api_") and c != "filing_id"})
    filing = filing.drop(columns=["ticker", "year", "quarter"])
    bad = recon[~recon["match"].astype(bool)]
    flags = pd.DataFrame({
        "ocr_api_checked_fields": recon.groupby("filing_id").size(),
        "ocr_api_mismatch_n": bad.groupby("filing_id").size(),
        "ocr_api_mismatch_fields": bad.groupby("filing_id")["field"].agg(lambda s: ",".join(sorted(s))),
    }).reset_index()
    flags["ocr_api_mismatch_n"] = flags["ocr_api_mismatch_n"].fillna(0).astype("Int64")
    units = unit_error_flags(dataset, vietcap)
    new_cols = set(facts) | set(filing) | set(flags) | set(units)
    out = dataset.drop(columns=[c for c in dataset if c in new_cols and c != "filing_id"])
    for extra in (filing, facts, flags, units):
        out = out.merge(extra, on="filing_id", how="left", validate="one_to_one")
    assert len(out) == len(dataset) and out.filing_id.equals(dataset.filing_id)
    return out


def main():
    parquet, csv = os.path.join(DONE, "bctc_multimodal_dataset.parquet"), os.path.join(DONE, "bctc_multimodal_dataset.csv")
    dataset = pd.read_parquet(parquet)
    out = build(dataset, pd.read_parquet(os.path.join(DATA, "05d_bctc_api_filing.parquet")),
                pd.read_parquet(os.path.join(DATA, "05d_bctc_api_facts.parquet")),
                pd.read_csv(os.path.join(REPORTS, "bctc_ocr_vs_api_reconciliation.csv")),
                pd.read_parquet(os.path.join(DONE, "vietcap_statements_quarterly.parquet"),
                                columns=["ticker", "year", "quarter", "bsa53", "bsa78", "isa3", "isa20", "isa22", "isb38"]))
    backup_file(parquet, BACKUPS)
    backup_file(csv, BACKUPS)
    out.to_parquet(parquet, index=False)
    out.to_csv(csv, index=False, encoding="utf-8-sig")
    added = [c for c in out if c not in dataset]
    print(f"{parquet}: {dataset.shape} -> {out.shape}; +{len(added)} cols; "
          f"filings with API data: {out.api_available_at.notna().sum()}/{len(out)}")
    print(added)


if __name__ == "__main__":
    main()
