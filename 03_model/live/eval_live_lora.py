"""Chỉ chấm, không đụng live: sinh + chấm C1–C7 / E3 cho một LoRA head 2 bất kỳ trên các phiên live (T-036).

  python eval_live_lora.py --run q15b_ck800   (mốc)
  python eval_live_lora.py --run q15b         (bản chạy hết 1 epoch)

Dùng lại gen_live_h2.main, chỉ trỏ RUN / LORA_SHA sang runs/t1/h2/<run>. Kịch bản = nhãn đã sửa T-032
(docs/team_label_fix_20261027.csv của live_benchmark: 22, 23, 26/10 FLAT -> DOWN; 27/10 đã đúng), để hai LoRA viết cùng kịch bản.
Mọi file ghi vào eval_live/<run>/: không ghi team_predictions/ hay explanations/ của phiên live.
"""
import argparse
import json
import sys

import pandas as pd

import gen_live_h2 as G

ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True, help="thư mục trong Training_model/runs/t1/h2")
ap.add_argument("--sessions", nargs="+", default=["2026-10-22", "2026-10-23", "2026-10-26", "2026-10-27"])
ap.add_argument("--facts", nargs="+", default=[str(G.HERE / "live_fact_sheets.parquet"),
                                                str(G.HERE / "h2_facts_live/fact_sheets_20261027.parquet")])
ap.add_argument("--labels", default=str(G.HERE / "team_label_fix_20261027.csv"))
a = ap.parse_args()
out = G.HERE / "eval_live" / a.run
fix = pd.read_csv(a.labels)
for s in a.sessions:
    team = json.load(open(G.HERE / "team_predictions" / s / "team.json", encoding="utf-8"))
    f = fix[fix["session"] == s].set_index("ticker")["corrected_label"]
    if len(f):
        assert set(f.index) == {p["ticker"] for p in team["predictions"]}, s
        team["predictions"] = [p | {"label": f[p["ticker"]]} for p in team["predictions"]]
    assert "FLAT" not in {p["label"] for p in team["predictions"]}, f"{s}: còn nhãn FLAT (đổi chỗ T-032)"
    (out / "preds" / s).mkdir(parents=True, exist_ok=True)
    json.dump(team, open(out / "preds" / s / "team.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
pd.concat([pd.read_parquet(p) for p in a.facts]).drop_duplicates(["date", "ticker"]).to_parquet(out / "facts.parquet", index=False)

G.RUN = G.TM / "runs/t1/h2" / a.run
G.LORA_SHA = G.sha((G.RUN / "lora/adapter_model.safetensors").read_bytes())
sys.argv = [sys.argv[0], "--facts", str(out / "facts.parquet"), "--preds", str(out / "preds"), "--out", str(out),
            "--sessions", *a.sessions]
G.main()
