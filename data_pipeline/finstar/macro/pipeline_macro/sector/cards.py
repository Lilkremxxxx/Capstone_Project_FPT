"""Thẻ bằng chứng (mục 7.8). Mỗi thẻ ở phiên t chỉ dùng bảng macro_event_response tại as_of = phiên cuối tháng gần nhất
TRƯỚC t (bảng áp dụng từ phiên kế tiếp sau as_of). Mọi con số mang `id` = khóa dòng trong bảng để truy nguyên.
Văn bản là liên hệ lịch sử, không phải quan hệ nhân quả; không dùng từ ngữ nhân quả.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from .shocks import DRIVER_NAME_VI, DRIVER_UNIT

CAUSAL = re.compile(r"(?<![\wÀ-ỹ])(do|gây ra|dẫn đến)(?![\wÀ-ỹ])", re.IGNORECASE)
REG_VI = {"trend=up": "xu hướng tăng", "trend=down": "xu hướng giảm", "vol=hi": "biến động cao", "vol=lo": "biến động thấp",
          "dd=drawdown": "sụt giảm ≥ 10% từ đỉnh 1 năm", "all": "mọi trạng thái"}


def row_id(r) -> str:
    return f"{pd.Timestamp(r['as_of_date']).date()}|{r['entity']}|{r['driver']}|{r['direction']}|{r['basis']}|{r['regime']}|{r['window']}"


def _fmt_pct(x: float, nd: int = 2) -> str:
    return f"{x * 100:.{nd}f}".replace(".", ",")


def _text(driver, dirn, thr, sector, mean, n, share, regime_vi, data_from, as_of, label: str = "weak") -> str:
    """strong: "Trong lịch sử, ... có xu hướng ..."; weak: bắt đầu bằng "Dấu hiệu yếu, chưa vượt kiểm soát nhiễu: ..." (vòng 3)."""
    thr_txt = f"≥ {_fmt_pct(thr, 1)}% trong 5 phiên" if driver != "petrol" else "theo một kỳ điều hành"
    move = "tăng" if mean > 0 else "giảm"
    tail = (f"({n} đợt, {_fmt_pct(share, 0)}% đợt cùng chiều, trạng thái {regime_vi}; số liệu từ {data_from} đến {as_of}). "
            "Đây là liên hệ lịch sử, không phải quan hệ nhân quả.")
    cond = f"khi {DRIVER_NAME_VI[driver]} {'tăng' if dirn == 'up' else 'giảm'} mạnh ({thr_txt})"
    if label == "strong":
        return (f"Trong lịch sử, {cond}, nhóm {sector} có xu hướng {move} trung bình {_fmt_pct(abs(mean))}% so với thị trường "
                f"trong 5 phiên tiếp theo {tail}")
    return (f"Dấu hiệu yếu, chưa vượt kiểm soát nhiễu: {cond}, nhóm {sector} {move} trung bình {_fmt_pct(abs(mean))}% so với "
            f"thị trường trong 5 phiên tiếp theo {tail}")


def build_cards(T: pd.DatetimeIndex, eps: dict, events: dict, sh: dict, regimes: pd.DataFrame, table: pd.DataFrame,
                petrol_ev: pd.DataFrame | None, allowed_drivers: set, placebo_ok: set, placebo_as_of) -> tuple[list[dict], dict]:
    """Chỉ driver `ready` (allowed_drivers) được phát thẻ. Nhãn fact:
      strong: ô strong (q < 0,10, CI không chứa 0) VÀ (ngành, driver) vượt p95 placebo dịch chuyển, chỉ khi bảng dùng chính là
              as_of đã hiệu chuẩn placebo (placebo_as_of); use_in_explanation = true.
      weak:   p thô < 0,05 (kể cả ô strong chưa qua placebo); use_in_explanation = false.
      none:   không xuất. Thẻ không còn fact nào thì không xuất (chỉ đếm)."""
    as_ofs = np.array(sorted(table["as_of_date"].unique()), dtype="datetime64[ns]")
    tab = table[(table["basis"] == "excess") & (table["window"] == "F5")].copy()
    tab["id"] = tab.apply(row_id, axis=1)
    by_asof = {a: g for a, g in tab.groupby("as_of_date")}
    trig = {}
    for d, E in eps.items():
        if d not in allowed_drivers:
            continue
        for r in E.itertuples():
            if r.anchor in T:
                trig.setdefault(r.anchor, []).append((d, r.direction, r.thr_anchor, r.x5_anchor))
    cards, stats = [], {"n_trigger_sessions": len(trig), "n_cards_no_fact": 0, "n_strong_downgraded": 0}
    for t in sorted(trig):
        k = np.searchsorted(as_ofs, np.datetime64(t), side="left") - 1  # as_of < t
        g = by_asof.get(pd.Timestamp(as_ofs[k])) if k >= 0 else None
        st = regimes.loc[t]
        cur = [f"trend={st['trend']}", f"vol={st['vol']}"] + (["dd=drawdown"] if st["dd"] == "drawdown" else [])
        card = {"date": str(t.date()), "regime": {"trend": st["trend"], "vol": st["vol"], "dd": st["dd"]},
                "as_of": str(pd.Timestamp(as_ofs[k]).date()) if k >= 0 else None, "driver_facts": [], "sector_facts": []}
        for d, dirn, thr, x5 in trig[t]:
            if d != "petrol":
                s_ = sh[d].loc[t]
                card["driver_facts"].append({"driver": d, "direction": dirn, "level": float(s_["level"]), "unit": DRIVER_UNIT[d],
                                             "x5_log": float(x5), "threshold_q90_log": float(thr),
                                             "data_date": str(pd.Timestamp(s_["obs_date"]).date()), "age_days": float(s_["age"])})
            else:
                card["driver_facts"].append({"driver": d, "direction": dirn, "change_log": float(x5), "unit": DRIVER_UNIT[d]})
            if g is None:
                continue
            cand = g[(g["driver"] == d) & (g["direction"] == dirn) & g["strength"].isin(["strong", "weak"])]
            picks = []
            for sec, gs in cand.groupby("entity"):
                rc = gs[gs["regime"].isin(cur)]
                if len(rc):
                    r, fb = rc.sort_values(["q_fdr", "p"]).iloc[0], None
                else:
                    allc = g[(g["driver"] == d) & (g["direction"] == dirn) & (g["entity"] == sec) & g["regime"].isin(cur)]
                    if (allc["suppressed"] == 1).all() and (gs["regime"] == "all").any():
                        r, fb = gs[gs["regime"] == "all"].iloc[0], "all"
                    else:
                        continue
                picks.append((r, fb))
            pos = sorted([x for x in picks if x[0]["mean"] > 0], key=lambda x: -x[0]["mean"])[:3]
            neg = sorted([x for x in picks if x[0]["mean"] < 0], key=lambda x: x[0]["mean"])[:3]
            for r, fb in pos + neg:
                is_strong = (r["strength"] == "strong" and (r["entity"], d) in placebo_ok
                             and pd.Timestamp(r["as_of_date"]) == pd.Timestamp(placebo_as_of))
                stats["n_strong_downgraded"] += int(r["strength"] == "strong" and not is_strong)
                label = "strong" if is_strong else "weak"
                same = r["share_pos"] if r["mean"] > 0 else 1 - r["share_pos"]
                fact = {"id": r["id"], "field": "mean_F5_excess", "entity": r["entity"], "driver": d, "direction": dirn,
                        "regime": r["regime"], "value": round(float(r["mean"]) * 100, 4), "unit": "%",
                        "n_episodes": int(r["n_episodes"]), "ci_lo": round(float(r["ci_lo"]) * 100, 4),
                        "ci_hi": round(float(r["ci_hi"]) * 100, 4), "ci_of": "lift = mean - baseline",
                        "strength": r["strength"], "label": label, "use_in_explanation": label == "strong",
                        "window": "F5", "as_of": str(pd.Timestamp(r["as_of_date"]).date()),
                        "data_from": str(pd.Timestamp(r["data_from"]).date()),
                        "text_vi": _text(d, dirn, thr, r["entity"], float(r["mean"]), int(r["n_episodes"]), float(same),
                                         REG_VI[r["regime"]], pd.Timestamp(r["data_from"]).date(),
                                         pd.Timestamp(r["as_of_date"]).date(), label)}
                if fb:
                    fact["fallback"] = fb
                card["sector_facts"].append(fact)
        if not card["sector_facts"]:
            stats["n_cards_no_fact"] += 1  # mức none: không xuất thẻ
            continue
        cards.append(card)
    stats["n_cards"] = len(cards)
    stats["by_label"] = pd.Series([f["label"] for c in cards for f in c["sector_facts"]], dtype=object).value_counts().to_dict()
    return cards, stats


def check_cards(cards: list[dict], table: pd.DataFrame, allowed: set | None = None) -> dict:
    """Kiểm tra C7: mọi số truy được; không có ô none/ẩn; không có từ ngữ nhân quả; as_of ≤ ngày thẻ."""
    t = table.copy()
    t["id"] = t.apply(row_id, axis=1)
    t = t.set_index("id")
    n_facts = bad_trace = bad_strength = causal = bad_asof = bad_label = bad_driver = 0
    for c in cards:
        if c.get("as_of") and c["as_of"] > c["date"]:
            bad_asof += 1
        for f in c["sector_facts"]:
            n_facts += 1
            if f["id"] not in t.index:
                bad_trace += 1
                continue
            r = t.loc[f["id"]]
            ok = (abs(r["mean"] * 100 - f["value"]) < 1e-3 and int(r["n_episodes"]) == f["n_episodes"]
                  and abs(r["ci_lo"] * 100 - f["ci_lo"]) < 1e-3 and abs(r["ci_hi"] * 100 - f["ci_hi"]) < 1e-3)
            bad_trace += int(not ok)
            bad_strength += int(r["strength"] not in ("strong", "weak"))
            if f["as_of"] > c["date"]:
                bad_asof += 1
            causal += int(bool(CAUSAL.search(f["text_vi"].replace("Đây là liên hệ lịch sử, không phải quan hệ nhân quả.", ""))))
            bad_label += int((f["label"] == "weak") != f["text_vi"].startswith("Dấu hiệu yếu, chưa vượt kiểm soát nhiễu:")
                             or (f["label"] == "weak" and f["use_in_explanation"]))
            bad_driver += int(allowed is not None and f["driver"] not in allowed)
    return {"n_cards": len(cards), "n_facts": n_facts, "n_cards_no_evidence": sum(1 for c in cards if not c["sector_facts"]),
            "untraceable": bad_trace, "none_or_suppressed": bad_strength, "causal_words": causal, "as_of_after_card": bad_asof,
            "bad_label_text": bad_label, "from_not_ready_driver": bad_driver,
            "pass": bad_trace == bad_strength == causal == bad_asof == bad_label == bad_driver == 0}


def write_jsonl(cards: list[dict], path) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for c in cards:
            f.write(json.dumps(c, ensure_ascii=False, sort_keys=True) + "\n")
