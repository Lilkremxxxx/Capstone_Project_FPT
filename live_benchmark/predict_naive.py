"""Naive baselines for session t: always FLAT, and 5-session momentum (sign of the past-5 excess beyond the FLAT band).

    python predict_naive.py 2026-10-22
Writes predictions/<t>/naive_flat.json and naive_momentum.json (same format as every system, see PROTOCOL.md).
"""
import json
import os
import sys

import pandas as pd

import lib

PROBS = {"FLAT": [0.6, 0.2, 0.2], "DOWN": [0.25, 0.5, 0.25], "UP": [0.25, 0.25, 0.5]}


def main(t):
    p = lib.prices()
    s = lib.state_at(p, t)
    out = os.path.join(lib.HERE, "predictions", f"{t:%Y-%m-%d}")
    os.makedirs(out, exist_ok=True)
    for name, rule in (("naive_flat", lambda r: "FLAT"),
                       ("naive_momentum", lambda r: "FLAT" if abs(r.past5_excess) < r.band
                        else ("UP" if r.past5_excess > 0 else "DOWN"))):
        preds = []
        for tk in lib.UNIVERSE:
            if tk not in s.index:
                continue
            lab = rule(s.loc[tk])
            preds.append({"ticker": tk, "label": lab, "p_flat": PROBS[lab][0], "p_down": PROBS[lab][1],
                          "p_up": PROBS[lab][2], "explanation": None})
        json.dump({"system": name, "session": f"{t:%Y-%m-%d}", "predictions": preds}, open(os.path.join(out, f"{name}.json"), "w"),
                  ensure_ascii=False, indent=1)
        print(name, pd.Series([x["label"] for x in preds]).value_counts().to_dict())


if __name__ == "__main__":
    main(pd.Timestamp(sys.argv[1]))
