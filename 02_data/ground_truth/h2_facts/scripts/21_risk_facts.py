"""Risk facts for GT v10: the events 08_selector.py must (or should) put in the fact sheet, built WITHOUT the label.

    GT_SNAPSHOT=snapshot_20261021_news_v2_3 GT_WORK=work_gt_v10 python 21_risk_facts.py

Why (News phases 7-8, train+val): the 5-session excess return drifts after only two kinds of text events, so an
explanation that leaves them out misses the one text signal that matters:
  * press articles with catalyst_type_fixed == legal_penalty, any growth_direction_fixed (that field is the direction
    of reported numbers, not tone; "X bị phạt" is mostly not_applicable): -1.23 pp, negative 6/6 years;
  * HOSE court / arbitration notices (phase 8 type `court`): -2.46 pp [-3.58; -1.51], 19 episodes.
Should-have (no stable effect alone, but an analyst would mention them): HOSE `warn_in` (warning / control / restricted
status), `criminal`, `debt_distress` (late bond payments, extensions, debt swaps).

Window = the news window of v6_news.py: sessions t-4 .. t, known by 14:15 of t. News articles use their
effective_trade_date (v6 rule); a HOSE item is effective at the first session whose 14:15 cutoff is >= its time.
Per sample, at most one fact per kind, the latest one (press: one per causal cluster, cluster head preferred).
Output: data/<GT_WORK>/risk_facts.parquet (sample_id, risk_facts_json): facts in priority order, each with
`risk` = "must" | "should" and `risk_kind`. A legal article already in the layer-1 facts (news_event of the same
article, or any other legal article of the same window: `alt_spans`) is matched by source_span in 08_selector.py, so
the selector keeps the layer-1 copy (with its mechanism sentence) and the fact sheet changes as little as possible.
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NEWS_WINDOW_SESSIONS, ROOT, TZ, WORK, calendar, fact, snap, to_json, work  # noqa: E402
from v6_news import format_event_text  # noqa: E402

EVENTS = os.path.join(os.path.expanduser("~/FPT_Capstone/Data_Folder/Data_News"), "v2", "process", "phase_8_official_risk_events", "events_hose.parquet")
CUTOFF = pd.Timedelta(hours=14, minutes=15)
# kind -> (risk tier, direction). Legal press: always "-" (phase 7 catalyst_scan: legal news labelled "positive" by the
# news LLM drifts -3.46 pp, "not_applicable" -1.23; that label is the direction of reported numbers, not tone). Court notices: titles mix favourable and unfavourable outcomes -> no direction.
HOSE_KINDS = {"court": ("must", None), "warn_in": ("should", "-"), "criminal": ("should", "-"),
              "debt_distress": ("should", "-")}
ORDER = ["court", "legal_news", "criminal", "warn_in", "debt_distress"]
# written at the head of the fact text (08_selector.py): the writer LLM must mention it (l2_writer.md rule 8, audit C8)
# and head 2 sees the same tag in fact_sheet_vi
TAG = {"court": "[RỦI RO PHÁP LÝ: TÒA ÁN]", "legal_news": "[RỦI RO PHÁP LÝ]", "criminal": "[RỦI RO PHÁP LÝ: HÌNH SỰ]",
       "warn_in": "[RỦI RO NIÊM YẾT]", "debt_distress": "[RỦI RO TRÁI PHIẾU/NỢ]"}


def legal_facts(sk):
    a = snap("news_articles_input", ["article_id", "catalyst_type_fixed", "growth_direction_fixed", "sum_event_vi",
                                     "effective_trade_date", "publish_time", "cluster_id_causal", "is_cluster_head_causal"])
    a = a[a.catalyst_type_fixed == "legal_penalty"].set_index("article_id")
    ids = work("news_by_sample").set_index("sample_id")["news_all_article_ids"]
    out = {}
    for sid in sk.sample_id:
        arts = a.loc[[i for i in json.loads(ids.get(sid, "[]")) if i in a.index]]
        if arts.empty:
            continue
        # one per cluster (head first), then the latest article
        arts = arts.assign(eff=pd.to_datetime(arts.effective_trade_date)).sort_values(
            ["is_cluster_head_causal", "eff", "publish_time"], ascending=False)
        r = arts.drop_duplicates("cluster_id_causal").sort_values(["eff", "publish_time"], ascending=False).iloc[0]
        d = "-"  # GT v11: any direction (v10 kept "+" for growth_direction "positive", but those drift most: -3.46 pp)
        f = fact("news", "news_event", None, None, str(r.effective_trade_date)[:10], f"news:{r.name}",
                 f"Tin ngày {r.eff:%d/%m/%Y}: {format_event_text(r.sum_event_vi).rstrip('.')}", None, d)
        # any legal article of the window that layer 1 already has stands for this one (08_selector.py)
        out[sid] = {**f, "risk": "must", "risk_kind": "legal_news", "alt_spans": [f"news:{i}" for i in arts.index]}
    return out


def hose_facts(sk):
    e = pd.read_parquet(EVENTS)
    e = e[e.type.isin(HOSE_KINDS)].copy()
    cal = calendar()
    # effective session = first session whose 14:15 cutoff is at or after the item's time (compared in UTC)
    cut_utc = (cal.tz_localize(TZ) + CUTOFF).tz_convert("UTC").tz_localize(None).values
    pos = np.searchsorted(cut_utc, e["time"].dt.tz_convert("UTC").dt.tz_localize(None).values, side="left")
    e = e[pos < len(cal)].assign(eff=cal[pos[pos < len(cal)]])
    by = defaultdict(list)
    for r in e.sort_values("time").itertuples():
        by[(r.ticker, r.type)].append(r)
    sess = {d: i for i, d in enumerate(cal)}
    out = defaultdict(list)
    for s in sk.itertuples():
        i = sess.get(s.date)
        if i is None:
            continue
        lo = cal[max(0, i - NEWS_WINDOW_SESSIONS + 1)]
        for kind, (tier, d) in HOSE_KINDS.items():
            hits = [r for r in by.get((s.ticker, kind), []) if lo <= r.eff <= s.date]
            if hits:
                r = hits[-1]
                f = fact("official", f"hose_{kind}", None, None, f"{r.time:%Y-%m-%d}", f"hose:{kind}:{r.time:%Y%m%d%H%M}",
                         f"Công bố thông tin trên HOSE ngày {r.time:%d/%m/%Y}: {r.title.strip().rstrip('.')}", None, d)
                out[s.sample_id].append({**f, "risk": tier, "risk_kind": kind})
    return out


def main():
    sk = work("skeleton")[["sample_id", "ticker", "date", "split"]]
    sk["date"] = pd.to_datetime(sk["date"])
    legal, hose = legal_facts(sk), hose_facts(sk)
    rows = []
    for sid in sk.sample_id:
        fs = hose.get(sid, []) + ([legal[sid]] if sid in legal else [])
        if fs:
            fs.sort(key=lambda f: ORDER.index(f["risk_kind"]))
            fs = [{**f, "risk_tag": TAG[f["risk_kind"]]} for f in fs]
            rows.append({"sample_id": sid, "risk_facts_json": to_json(fs)})
    out = pd.DataFrame(rows, columns=["sample_id", "risk_facts_json"])
    out.to_parquet(os.path.join(WORK, "risk_facts.parquet"), index=False)
    kinds = pd.Series([f["risk_kind"] for js in out.risk_facts_json for f in json.loads(js)]).value_counts()
    sp = sk.set_index("sample_id").loc[out.sample_id, "split"].value_counts()
    print(len(out), "samples with risk facts;", kinds.to_dict(), sp.to_dict())


if __name__ == "__main__":
    main()
