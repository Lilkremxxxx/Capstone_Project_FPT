"""Pillar 1 (technical, raw prices) and pillar 2 (BCTC, reused from v5) for ground truth v6.

Technical facts come from raw ohlcv_daily (unadjusted, as traded on t) and from
features_daily / features_explain (built on adj_close_pit, point-in-time).
BCTC text is copied verbatim from v5: the team audited it (every number is in
the v5 prompt of the same row) and it is the only source of the API fact sheet.
Output: data/work/tech_bctc_by_sample.parquet
"""
import math
import os
import re

import pandas as pd

from common import WORK, fmt_num, fmt_pct, fmt_price_k, snap, to_json, work

BCTC_PILLAR = re.compile(r"(2\. NỀN TẢNG KINH DOANH & KẾT QUẢ TÀI CHÍNH:.*?)\n\n3\. ", re.S)
NPAT_YOY = re.compile(r"LNST công ty mẹ đạt [^()\n]*\(([+-]?[\d.,]+)% YoY\)")


def vn_float(s):
    return float(s.replace(".", "").replace(",", "."))


def bctc_parts(prompt, expl):
    lines = [ln for ln in prompt.split("\n") if ln.startswith("BCTC ")]
    m = BCTC_PILLAR.search(expl)
    pillar = m.group(1).strip() if m else None
    yoy = NPAT_YOY.search(pillar) if pillar else None
    return ("\n".join(lines) or None, pillar, vn_float(yoy.group(1)) if yoy else None)


def tech_row(r):
    d = r.date.strftime("%d/%m/%Y")
    chg = (r.raw_close / r.raw_ref_price - 1) * 100
    ret20 = (math.exp(r.ret20) - 1) * 100 if pd.notna(r.ret20) else None
    gap = r.ma20gap * 100 if pd.notna(r.ma20gap) else None
    facts, signals = [], []

    def fact(metric, value, unit, col):
        facts.append({"subject_entity": r.ticker, "metric": metric, "value": float(value), "unit": unit,
                      "period": r.date.strftime("%Y-%m-%d"), "source_span": col})

    fact("close", r.raw_close, "VND", "ohlcv_daily.close")
    fact("session_change_pct", chg, "%", "ohlcv_daily.close/ref_price")
    fact("volume", r.raw_volume, "shares", "ohlcv_daily.volume")
    s1 = f"- Phiên {d}, {r.ticker} đóng cửa tại {fmt_price_k(r.raw_close)} ({fmt_pct(chg, 2)} so với giá tham chiếu), khối lượng khớp {fmt_num(r.raw_volume)} cổ phiếu."

    trend = []
    if ret20 is not None:
        fact("return_20s_pct", ret20, "%", "features_explain.ret20")
        trend.append(f"lợi suất 20 phiên {fmt_pct(ret20)}")
        if ret20 >= 5:
            signals.append(("+", "đà tăng 20 phiên"))
        elif ret20 <= -5:
            signals.append(("-", "đà giảm 20 phiên"))
    if gap is not None:
        fact("ma20_gap_pct", gap, "%", "features_daily.ma20gap")
        trend.append(f"giá {'cao' if gap >= 0 else 'thấp'} hơn MA20 {fmt_num(abs(gap), 1)}%")
        if gap >= 3:
            signals.append(("+", "giá nằm trên MA20"))
        elif gap <= -3:
            signals.append(("-", "giá nằm dưới MA20"))
    if pd.notna(r.rsi14):
        rsi = round(r.rsi14)
        fact("rsi14", rsi, "index", "features_explain.rsi14")
        zone = "vùng quá mua" if rsi >= 70 else "vùng quá bán" if rsi <= 30 else "vùng trung tính"
        trend.append(f"RSI(14) {rsi} ({zone})")
        if rsi >= 70:
            signals.append(("-", "RSI ở vùng quá mua"))
        elif rsi <= 30:
            signals.append(("+", "RSI ở vùng quá bán"))
    s2 = ("- Xu hướng: " + "; ".join(trend) + ".") if trend else None

    flow = []
    if pd.notna(r.volratio) and r.volratio > 0:
        fact("volume_ratio_20s", round(r.volratio, 1), "x", "features_daily.volratio")
        flow.append(f"khối lượng bằng {fmt_num(r.volratio, 1)} lần trung bình 20 phiên trước")
        if r.volratio >= 1.5:
            signals.append(("+", "thanh khoản tăng mạnh khi giá tăng") if chg > 0 else
                           ("-", "thanh khoản tăng mạnh khi giá giảm") if chg < 0 else (None, None))
    if r.m_foreign == 0 and pd.notna(r.raw_foreign_buy_val) and pd.notna(r.raw_foreign_sell_val):
        net = r.raw_foreign_buy_val - r.raw_foreign_sell_val
        net_ty = round(net / 1e9, 1)
        if net_ty != 0:
            fact("foreign_net_value", net_ty * 1e9, "VND", "ohlcv_daily.foreign_buy_val-foreign_sell_val")
            flow.append(f"khối ngoại {'mua' if net > 0 else 'bán'} ròng {fmt_num(abs(net_ty), 1)} tỷ đồng")
            if r.raw_matched_value and abs(net) / r.raw_matched_value >= 0.05:
                signals.append(("+", "khối ngoại mua ròng") if net > 0 else ("-", "khối ngoại bán ròng"))
    s3 = ("- Thanh khoản & dòng tiền: " + "; ".join(flow) + ".") if flow else None

    pillar = "\n".join(["1. ĐỘNG LƯỢNG KỸ THUẬT & DÒNG TIỀN:"] + [s for s in (s1, s2, s3) if s]
                       + [f"[SRC: OHLCV_{r.date.strftime('%Y-%m-%d')}]"])
    prompt = (f"Kỹ thuật: biến động phiên {fmt_pct(chg, 2)}; khối lượng {fmt_num(r.raw_volume)} cổ phiếu"
              + "".join("; " + x for x in trend + flow) + ".")
    return pillar, prompt, facts, [s for s in signals if s[0]]


def main():
    sk = work("skeleton")
    f = snap("features_daily", ["stock_id", "date", "ma20gap", "volratio", "m_foreign"])
    e = snap("features_explain", ["stock_id", "date", "rsi14", "ret20"])
    for t in (f, e):
        t.rename(columns={"stock_id": "ticker"}, inplace=True)
        t["date"] = pd.to_datetime(t["date"])
    df = sk.merge(f, on=["ticker", "date"], how="left").merge(e, on=["ticker", "date"], how="left")
    assert len(df) == len(sk)

    out = []
    for r in df.itertuples(index=False):
        pillar1, tech_prompt, facts, signals = tech_row(r)
        bctc_prompt, pillar2, npat_yoy = bctc_parts(r.v5_text_prompt_prefix, r.v5_ground_truth_explanation)
        if npat_yoy is not None and npat_yoy >= 10:
            signals.append(("+", "LNST quý gần nhất tăng trưởng so với cùng kỳ"))
        elif npat_yoy is not None and npat_yoy <= -10:
            signals.append(("-", "LNST quý gần nhất suy giảm so với cùng kỳ"))
        out.append({"sample_id": r.sample_id, "tech_pillar_vi": pillar1, "tech_prompt_vi": tech_prompt,
                    "tech_facts_json": to_json(facts), "bctc_prompt_vi": bctc_prompt, "bctc_pillar_vi": pillar2,
                    "bctc_npat_yoy_pct": npat_yoy, "signals_tech_bctc_json": to_json(signals)})
    res = pd.DataFrame(out)
    res.to_parquet(os.path.join(WORK, "tech_bctc_by_sample.parquet"), index=False)
    has_bctc_line = res.bctc_prompt_vi.notna()
    print(len(res), "rows; BCTC prompt lines", has_bctc_line.sum(), "; BCTC pillar parsed", res.bctc_pillar_vi.notna().sum(),
          "; npat yoy parsed", res.bctc_npat_yoy_pct.notna().sum())


if __name__ == "__main__":
    main()
