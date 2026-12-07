"""Phase 11: BCTC filings for the live fact sheet, numbers only (Vietcap IQ), same text as v5 minus the MD&A quote.

One row per (ticker, quarter) newer than the ticker's last v5 filing, built with the SAME code as v5:
  facts      05d.build_features (revenue, LNST công ty mẹ, YoY, biên LN gộp 4 quý, LCTT quý; banks: tín dụng, nợ xấu, CASA)
  bctc_line  07_package_v4.fact_text + bctc_line form without MD&A  ->  "BCTC Q3/2026 [SRC: BCTC_Q3_2026]: Số liệu: ..."
  pillar2    03_synthesize_xai_explanations pillar 2 without the MD&A bullet
published_date = latest section publicDate (05d rule). available_at is NOT set here: extend_skeleton.py derives it as the
first session strictly after published_date (point_in_time.available_at, precision "date"), using the sessions it has.
Self-check: the v5 line of every ticker's last filing is rebuilt from the same Vietcap table and compared (MD&A stripped).

    python scripts/finstar/11_bctc_live_filings.py --api <vietcap_statements_quarterly.parquet> --v5 <v5_last_rows.parquet> --out <parquet>
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
UNIVERSE = os.path.join(ROOT, "Stock_universe.json")
SECTION_DATES = ["balance_sheet_public_date", "income_statement_public_date", "cash_flow_public_date", "note_public_date"]
FACT_COLS = ["is_bank", "revenue", "revenue_yoy", "npat_parent", "npat_parent_yoy", "cfo_q", "gross_margin_ttm",
             "credit_growth_yoy", "npl_ratio", "casa"]
MDA_TAIL = re.compile(r' MD&A: ".*$', re.S)
MDA_BULLET = re.compile(r"\n- Giải trình từ Ban Giám đốc \(MD&A\):[^\n]*")


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""), os.path.join(HERE, name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def scope_breaks(api):
    """(ticker, year, quarter) whose consolidation scope changed against the same quarter a year earlier (T-048).
    Sign: the minority share of NPAT, 1 - isa22/isa20, moves by >= 10 points and one side is about 0 (FPT from Q1/2026:
    0.16 -> 0.00), in this quarter AND the previous one; a single-quarter swing is usually a small-profit artefact
    (PDR, PVD) or a stake sale that keeps control (MWG). The first quarter of a real break is therefore missed.
    Revenue of a flagged period is not comparable with its history, so its level and YoY are withheld."""
    a = api[["ticker", "year", "quarter", "isa20", "isa22"]].copy()
    a["year"] = a.year.astype(int)
    a["pidx"] = a.year * 4 + a.quarter.str[1].astype(int)
    m = a.merge(a.assign(pidx=a.pidx + 4)[["ticker", "pidx", "isa20", "isa22"]], on=["ticker", "pidx"], suffixes=("", "_ly"))
    mi, mi_ly = 1 - m.isa22 / m.isa20, 1 - m.isa22_ly / m.isa20_ly
    brk = (m.isa20 > 0) & (m.isa20_ly > 0) & ((mi - mi_ly).abs() >= 0.10) & (np.minimum(mi.abs(), mi_ly.abs()) <= 0.02)
    hit = set(zip(m.ticker[brk], m.pidx[brk]))
    keep = m[brk & np.array([(t, p - 1) in hit for t, p in zip(m.ticker, m.pidx)], dtype=bool)]
    return set(zip(keep.ticker, keep.year, keep.quarter))


def pillar2(f, ticker, q, y, vn):
    """03_synthesize_xai_explanations fundamental pillar, without the MD&A bullet."""
    ok = lambda k: k in f and f[k] is not None and np.isfinite(f[k])  # noqa: E731
    parts = []
    if ticker != "BVH" and ok("revenue") and f["revenue"] > 0:
        s = f"{'Tổng thu nhập hoạt động' if f['is_bank'] else 'Doanh thu thuần'} đạt {vn(f['revenue'])}"
        parts.append(s + (f" ({vn(f['revenue_yoy'], True)} YoY)" if ok("revenue_yoy") else ""))
    if ok("npat_parent"):
        s = f"LNST công ty mẹ {'đạt' if f['npat_parent'] >= 0 else 'ghi nhận lỗ'} {vn(f['npat_parent'])}"
        parts.append(s + (f" ({vn(f['npat_parent_yoy'], True)} YoY)" if ok("npat_parent_yoy") else ""))
    lines = [f"- Kết quả kinh doanh kỳ Q{q}/{y}: " + ", ".join(parts) + "."] if parts else []
    extra = [f"Tăng trưởng tín dụng YoY {vn(f['credit_growth_yoy'], True)}"] if f["is_bank"] and ok("credit_growth_yoy") else []
    levels = [("npl_ratio", "Tỷ lệ nợ xấu"), ("casa", "CASA")] if f["is_bank"] else [("gross_margin_ttm", "Biên LN gộp 4 quý")]
    extra += [f"{label} {vn(f[k], True).lstrip('+')}" for k, label in levels if ok(k)]
    if not f["is_bank"] and ok("cfo_q"):
        extra.append(f"LCTT kinh doanh quý {vn(f['cfo_q'])}")
    if extra:
        lines.append("- Chỉ tiêu vận hành & dòng tiền: " + "; ".join(extra) + ".")
    lines.append(f"[SRC: BCTC_Q{q}_{y}]")
    return "2. NỀN TẢNG KINH DOANH & KẾT QUẢ TÀI CHÍNH:\n" + "\n".join(lines)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", required=True)
    ap.add_argument("--v5", required=True, help="parquet: ticker, bctc_filing_id, bctc_line, pillar2 of each ticker's last v5 row")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    toy = pd.DataFrame({"ticker": ["X"] * 4 + ["Y"] * 4, "year": [2025, 2025, 2026, 2026] * 2, "quarter": ["Q2", "Q3"] * 4,
                        "isa20": [100.0] * 8, "isa22": [84, 84, 100, 100, 84, 84, 84, 100]})
    assert scope_breaks(toy) == {("X", 2026, "Q3")}  # X: two quarters at 0% after 16% -> break; Y: one quarter only

    d5, v4 = load("05d_bctc_api_features.py"), load("07_package_v4.py")
    banks = json.load(open(UNIVERSE, encoding="utf-8"))["categories"]["banking"]["symbols"]
    api = pd.read_parquet(a.api)
    api["available_at"] = d5.provider_available_at(api)
    _, facts = d5.build_features(api, banks)
    facts["revenue"] = facts["revenue"].where(facts["revenue"] != 0)  # v5 fix 2: a revenue of exactly 0 is missing (BVH)
    facts["published_date"] = api.set_index(["ticker", "year", "quarter"]).loc[
        list(zip(facts.ticker, facts.year, facts.quarter)), SECTION_DATES].astype(str).replace({"None": "", "nan": ""}).max(axis=1).to_numpy()
    facts["filing_id"] = facts.ticker + "_" + facts.quarter + "_" + facts.year.astype(str)
    facts["q"] = facts.quarter.str[1].astype(int)

    def texts(r):
        f = {k: getattr(r, k) for k in FACT_COLS}
        line = v4.bctc_line(None, r.year, r.quarter, None, v4.fact_text(f))
        return line, pillar2(f, r.ticker, r.q, r.year, v4._vn)

    # Self-check: rebuild the v5 line and pillar of every ticker's last filing from the same Vietcap table.
    v5 = pd.read_parquet(a.v5)
    chk = v5.merge(facts, left_on="bctc_filing_id", right_on="filing_id", how="left", suffixes=("", "_api"))
    same_line = same_pillar = 0
    for r in chk.itertuples():
        if pd.isna(r.filing_id):
            print(f"  {r.ticker} {r.bctc_filing_id}: không có trong bảng Vietcap")
            continue
        line, pil = texts(r)
        ok_l = line == MDA_TAIL.sub("", r.bctc_line)
        ok_p = pil == MDA_BULLET.sub("", r.pillar2)
        same_line += ok_l
        same_pillar += ok_p
        if not ok_l:
            print(f"  LỆCH {r.bctc_filing_id} ({r.bctc_publication_status})\n    v5 : {MDA_TAIL.sub('', r.bctc_line)}\n    api: {line}")
    print(f"Tự kiểm dòng v5: {same_line}/{len(chk)} dòng 'Số liệu' khớp, {same_pillar}/{len(chk)} khối pillar 2 khớp")

    # New filings: for each ticker, quarters after its last v5 filing.
    last = v5.set_index("ticker").bctc_filing_id.str.extract(r"_Q(\d)_(\d{4})$").astype(int)
    last_pidx = last[1] * 4 + last[0]
    facts["pidx"] = facts.year * 4 + facts.q
    new = facts[facts.ticker.isin(last.index) & (facts.pidx > facts.ticker.map(last_pidx)) & (facts.published_date != "")].copy()
    brk = scope_breaks(api)
    sb = [(t, int(y), q) in brk for t, y, q in zip(new.ticker, new.year, new.quarter)]
    new.loc[sb, ["revenue", "revenue_yoy"]] = np.nan
    print("Đổi phạm vi hợp nhất, bỏ doanh thu + YoY (T-048):", new.filing_id[sb].tolist())
    rows = []
    for r in new.itertuples():
        line, pil = texts(r)
        payload_values = {}
        for k in FACT_COLS:
            if pd.isna(getattr(r, k)):
                payload_values[k] = None
            else:
                payload_values[k] = float(getattr(r, k))
        payload = json.dumps(payload_values, sort_keys=True)
        rows.append({"ticker": r.ticker, "filing_id": r.filing_id, "year": int(r.year), "quarter": r.quarter,
                     "published_date": r.published_date, "published_precision": "date", "publication_status": "PROVIDER_API",
                     "payload_sha256": hashlib.sha256(payload.encode()).hexdigest(), "bctc_line": line, "pillar2": pil,
                     **{k: getattr(r, k) for k in FACT_COLS}})
    out = pd.DataFrame(rows).sort_values(["published_date", "ticker"])
    assert out.filing_id.is_unique and out.bctc_line.str.startswith("BCTC Q").all()
    out.to_parquet(a.out, index=False)
    print(f"\n{len(out)} filing mới cho {out.ticker.nunique()} mã -> {a.out}")
    print(out[["ticker", "filing_id", "published_date"]].to_string(index=False))
    print("\nMã chưa có filing mới:", sorted(set(v5.ticker) - set(out.ticker)))
    for ln in out.bctc_line.head(3):
        print(" ", ln)


if __name__ == "__main__":
    main()
