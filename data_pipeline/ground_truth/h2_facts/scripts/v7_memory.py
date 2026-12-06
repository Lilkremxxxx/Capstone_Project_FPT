"""v7 module "memory": past company episodes an analyst would remember (scandals, shocks, silent crashes).

Episode at session e (per ticker):
  * event episode: company news at e (V2.2, catalyst not in market_wrap/administrative/other) whose
    20-session EXCESS return vs the cross-sectional median of the 48 tickers is >= EVENT_PP in the same
    direction as the news (negative news -> excess <= -EVENT_PP, positive -> >= +EVENT_PP);
  * silent episode: |excess20| >= SILENT_PP with no company news from e-3 to e+5.
Excess (not raw) returns keep the late-2022 market crash from being blamed on company news.
An episode is known only from session e+21 (its 20-session window has closed), so it can be
recalled at t only when known_from <= t. Recall at t, among episodes known at t: score = severity * 0.5 ** (age_sessions / 250), x1.5 for negative
news episodes; recalled when score >= 20 or (its catalyst matches a company news catalyst at t-4..t and
severity >= 15); at most 2, more than 20 sessions apart, the second one of the opposite sign when possible.
Output: data/work/feat_memory.parquet, data/work/memory_episodes.parquet
"""
import os

import numpy as np
import pandas as pd

from common import WORK, fact, fmt_num, snap, to_json, work

EVENT_PP, SILENT_PP, HORIZON, HALF_LIFE, RECALL_MIN, NEG_EVENT_WEIGHT = 15.0, 25.0, 20, 250, 20.0, 1.5
SKIP_CAT = {"market_wrap", "administrative", "other"}
CATALYST_VN = {"earnings_release": "kết quả kinh doanh", "ownership_change": "thay đổi sở hữu",
               "operational_expansion": "mở rộng hoạt động", "dividend_issuance": "cổ tức",
               "debt_issuance": "phát hành nợ", "business_partnership": "hợp tác kinh doanh",
               "management_change": "thay đổi nhân sự quản lý", "legal_penalty": "pháp lý/xử phạt",
               "m_and_a": "M&A", "debt_redemption": "mua lại/trả nợ trái phiếu",
               "equity_issuance": "phát hành cổ phiếu", "macro_industry": "vĩ mô/ngành"}


def load_inputs():
    o = snap("ohlcv_daily", ["stock_id", "date", "adj_close_pit"]).rename(columns={"stock_id": "ticker"})
    n = snap("news_articles_input", ["article_id", "ticker", "effective_trade_date", "catalyst_type_fixed",
                                     "growth_direction_fixed"])
    sk = work("skeleton")[["sample_id", "ticker", "date"]]
    return {"ohlcv": o, "news": n, "samples": sk}


def episodes(o, n):
    o = o.assign(date=pd.to_datetime(o["date"])).sort_values(["ticker", "date"]).reset_index(drop=True)
    cal = pd.DatetimeIndex(np.sort(o["date"].unique()))
    pos = pd.Series(np.arange(len(cal)), index=cal)
    o["si"] = pos.reindex(o["date"]).values
    g = o.groupby("ticker")["adj_close_pit"]
    # reaction path measured from the close BEFORE session e (news at e is published <= 14:15 of e,
    # so e's own move is part of the reaction); keep the most extreme cumulative excess over k = 1..20
    o["prev_px"] = g.shift(1)
    ex = []
    for k in range(HORIZON):
        r = (g.shift(-k) / o["prev_px"] - 1) * 100
        ex.append(r - r.groupby(o["date"]).transform("median"))
    ex = pd.concat(ex, axis=1)
    o["ex_min"], o["ex_max"] = ex.min(axis=1, skipna=False), ex.max(axis=1, skipna=False)
    o["excess20"] = np.where(o["ex_min"].abs() >= o["ex_max"].abs(), o["ex_min"], o["ex_max"])
    o = o[o["excess20"].notna()]

    n = n.assign(date=pd.to_datetime(n["effective_trade_date"]))
    n = n[n["date"].isin(cal)]
    n["si"] = pos.reindex(n["date"]).values
    company = n[~n["catalyst_type_fixed"].isin(SKIP_CAT)]
    # one row per (ticker, session): dominant catalyst / net direction of that day's company news
    sgn = company["growth_direction_fixed"].map({"positive": 1, "negative": -1}).fillna(0)
    # scandal news is often labelled not_applicable (ITA 09/2022, PNJ 07/2026): a legal case is negative news
    sgn = sgn.where(~((company["catalyst_type_fixed"] == "legal_penalty") & (sgn == 0)), -1)
    day = (company.assign(sgn=sgn)
           .groupby(["ticker", "si"])
           .agg(sgn=("sgn", "sum"), cat=("catalyst_type_fixed", lambda s: s.value_counts().index[0]),
                ids=("article_id", lambda s: ",".join(map(str, sorted(s)[:3])))).reset_index())
    ev = o.merge(day, on=["ticker", "si"])
    ev = ev[((ev["sgn"] < 0) & (ev["ex_min"] <= -EVENT_PP)) | ((ev["sgn"] > 0) & (ev["ex_max"] >= EVENT_PP))]
    ev["excess20"] = np.where(ev["sgn"] < 0, ev["ex_min"], ev["ex_max"])
    ev = ev.assign(kind="event")

    # silent: no company news (any catalyst) from e-3 to e+5
    news_si = n.groupby("ticker")["si"].apply(lambda s: np.sort(s.unique()))
    def quiet(row):
        s = news_si.get(row.ticker, np.array([]))
        return not ((s >= row.si - 3) & (s <= row.si + 5)).any()
    big = o[o["excess20"].abs() >= SILENT_PP]
    sil = big[[quiet(r) for r in big.itertuples()]].assign(kind="silent", cat=None, ids=None, sgn=np.sign(big["excess20"]))

    ep = pd.concat([ev, sil], ignore_index=True)
    ep["severity"] = ep["excess20"].abs()
    # no global de-duplication here: which neighbour is "the" episode may depend on later sessions,
    # so clustering is done at recall time among episodes already known at t (see compute)
    ep["known_from"] = ep["si"] + HORIZON + 1
    return ep[["ticker", "date", "si", "known_from", "kind", "cat", "ids", "excess20", "severity", "prev_px"]], o, pos


def compute(inputs):
    ep, o, pos = episodes(inputs["ohlcv"], inputs["news"])
    sk = inputs["samples"].assign(date=pd.to_datetime(inputs["samples"]["date"]))
    sk["si"] = pos.reindex(sk["date"]).values
    px = o.set_index(["ticker", "si"])["adj_close_pit"]
    full_px = inputs["ohlcv"].assign(date=pd.to_datetime(inputs["ohlcv"]["date"]))
    full_px = full_px.assign(si=pos.reindex(full_px["date"]).values).set_index(["ticker", "si"])["adj_close_pit"]

    n = inputs["news"].assign(date=pd.to_datetime(inputs["news"]["effective_trade_date"]))
    n = n[n["date"].isin(pos.index)]
    n["si"] = pos.reindex(n["date"]).values
    cur = sk[["sample_id", "ticker", "si"]].merge(n[["ticker", "si", "catalyst_type_fixed"]].rename(columns={"si": "nsi"}),
                                                   on="ticker")
    cur = cur[(cur["nsi"] <= cur["si"]) & (cur["nsi"] >= cur["si"] - 4)]
    cur_cats = cur.groupby("sample_id")["catalyst_type_fixed"].agg(set)

    cand = sk.merge(ep, on="ticker", suffixes=("", "_ep"))
    cand = cand[cand["known_from"] <= cand["si"]].copy()
    cand["age"] = cand["si"] - cand["si_ep"]
    cand["match"] = [c in cur_cats.get(s, set()) for s, c in zip(cand["sample_id"], cand["cat"])]
    neg_event = (cand["kind"] == "event") & (cand["excess20"] < 0)  # risk memories weigh more for an analyst
    # ranking uses severity, age and the risk weight only; a catalyst match decides WHETHER to recall, not which
    # neighbour represents the episode (otherwise a minor same-day article would replace the real cause)
    cand["score"] = cand["severity"] * 0.5 ** (cand["age"] / HALF_LIFE) * np.where(neg_event, NEG_EVENT_WEIGHT, 1.0)
    cand["px_now"] = full_px.reindex(list(zip(cand["ticker"], cand["si"]))).values
    cand["recovered"] = cand["px_now"] >= cand["prev_px"]
    cand["month"] = cand["date_ep"].dt.to_period("M")

    stats = cand.groupby("sample_id").agg(
        f_memory_n_neg=("month", lambda s: s[cand.loc[s.index, "excess20"] < 0].nunique()),
        f_memory_n_pos=("month", lambda s: s[cand.loc[s.index, "excess20"] > 0].nunique()),
        f_memory_worst_excess20=("excess20", "min"))
    last_neg = cand[cand["excess20"] < 0].groupby("sample_id")["age"].min().rename("f_memory_sessions_since_neg")
    # recall only what an analyst would bring up: heavy after decay, or same kind of news as today
    recall = cand[(cand["score"] >= RECALL_MIN) | (cand["match"] & (cand["severity"] >= EVENT_PP))]
    recall = recall.sort_values("score", ascending=False)
    first = recall.groupby("sample_id").head(1)
    rest = recall.merge(first[["sample_id", "si_ep", "excess20"]].rename(columns={"si_ep": "first_si", "excess20": "first_ex"}),
                        on="sample_id")
    rest = rest[(rest["si_ep"] - rest["first_si"]).abs() > HORIZON]  # a different episode
    # balance: prefer an episode of the opposite sign as the second memory when one is recalled
    rest = rest.assign(opp=np.sign(rest["excess20"]) != np.sign(rest["first_ex"])).sort_values(
        ["opp", "score"], ascending=[False, False])
    second = rest.groupby("sample_id").head(1).drop(columns=["first_si", "first_ex", "opp"])
    top = pd.concat([first, second])

    facts = {}
    for r in top.itertuples():
        when = r.date_ep.strftime("%m/%Y")
        move = f"{'kém' if r.excess20 < 0 else 'vượt'} thị trường {fmt_num(abs(r.excess20), 1)} điểm %"
        if r.kind == "event":
            text = f"{r.ticker} từng {move} trong 20 phiên sau tin {CATALYST_VN.get(r.cat, r.cat)} ({when})"
            span = f"news:{r.ids}"
        else:
            text = f"{r.ticker} từng {move} trong 20 phiên ({when}) mà không có tin doanh nghiệp"
            span = "ohlcv_daily.adj_close_pit"
        if r.excess20 < 0:
            text += ", đến nay đã vượt mức giá trước sự kiện" if r.recovered else ", đến nay chưa lấy lại mức giá trước sự kiện"
        facts.setdefault(r.sample_id, []).append(
            fact("memory", f"{r.kind}_episode_excess20", r.excess20, "pp", r.date_ep.strftime("%Y-%m-%d"), span,
                 text, r.score / 10, None))
    out = sk[["sample_id"]].merge(stats, on="sample_id", how="left").merge(last_neg, on="sample_id", how="left")
    out[["f_memory_n_neg", "f_memory_n_pos"]] = out[["f_memory_n_neg", "f_memory_n_pos"]].fillna(0)
    out["facts_memory"] = [to_json(facts.get(s, [])) for s in out["sample_id"]]
    return out, ep


def main():
    out, ep = compute(load_inputs())
    out.to_parquet(os.path.join(WORK, "feat_memory.parquet"), index=False)
    ep.to_parquet(os.path.join(WORK, "memory_episodes.parquet"), index=False)
    has = out["facts_memory"] != "[]"
    print(f"episodes: {len(ep)} ({ep.kind.value_counts().to_dict()}), negative {int((ep.excess20 < 0).sum())}; "
          f"samples with a memory fact: {int(has.sum())}/{len(out)}")


if __name__ == "__main__":
    main()
