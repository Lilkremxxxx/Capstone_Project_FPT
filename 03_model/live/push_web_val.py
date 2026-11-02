"""Web, hướng B (28/10): đẩy run thật lên FinSTAR Console (tab MLOps → trang "Dự báo & giải thích"), thay cho run giả.

- Head 1 = MHQc_live trên val: điểm ngoài mẫu Fval; xác suất hiệu chỉnh fit F2023 + F2024 (`phuong_an_A/preds_mhqc_live_val.parquet`).
- Head 2 = LoRA q15b_ck1872, lời giải thích cho toàn bộ val head2_mask (`runs/t1/h2/web_val_ck1872`, kịch bản = argmax xác suất trên),
  qua bộ kiểm chứng E3 (bị loại → câu từ chối) và luật chữ hiển thị như live (`gen_live_h2.market_wording`).
- `pred_excess` = điểm hạng MHQc − 0,5. Server chỉ dùng cột này cho IC (Spearman), nên chỉ cần đúng thứ tự.
- Cột theo `UI_UX/docs/MLOPS_API.md`. Không dùng test.

  python push_web_val.py            ghi preds_finstar_val.parquet + tự kiểm
  python push_web_val.py --push     đẩy lên http://100.82.138.69:8945; token máy lấy từ FINSTAR_TOKEN hoặc file %USERPROFILE%\\.finstar_token
"""
import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd

import gen_live_h2 as G  # market_wording; cũng thêm Training_model/t1 vào sys.path
import eval_head2 as E

HERE = Path(__file__).resolve().parent
RUN = G.TM / "runs/t1/h2/web_val_ck1872"
PREDS = HERE.parent / "phuong_an_A/preds_mhqc_live_val.parquet"
SCORE = HERE.parents[1] / "26_10_2026_Data_method/eval_mhqc/preds/MHQc_live_Fval.parquet"
SERVER = "http://100.82.138.69:8945"  # Tailscale: nhận file tới 200 MB, cùng DB với bản public


def build():
    p = pd.read_parquet(PREDS).merge(pd.read_parquet(SCORE), on="sample_id", validate="1:1")
    g = pd.read_parquet(RUN / "gen_val.parquet").merge(pd.read_parquet(RUN / "head2_val.parquet")[["sample_id", "refuse"]],
                                                       on="sample_id", validate="1:1")
    x = p.set_index("sample_id").loc[g["sample_id"]]
    assert (g["pred"].to_numpy() == x[["p_flat", "p_down", "p_up"]].to_numpy().argmax(1)).all(), "kịch bản head 2 khác nhãn head 1"
    g["explanation"] = g["explanation_gen"].where(~g["refuse"], E.REFUSAL).map(G.market_wording)
    out = p.merge(g[["sample_id", "explanation"]], on="sample_id", how="left").assign(pred_excess=lambda d: d["score"] - 0.5)
    out = out[["sample_id", "p_flat", "p_down", "p_up", "pred_excess", "explanation"]]
    assert len(out) == len(p) and np.isfinite(out[["p_flat", "p_down", "p_up", "pred_excess"]].to_numpy()).all()
    path = RUN / "preds_finstar_val.parquet"
    out.to_parquet(path, index=False)
    print(f"{path}: {len(out)} dòng, có lời giải thích {out['explanation'].notna().sum()}, "
          f"từ chối {int(g['refuse'].sum())}, nhãn {pd.Series(out[['p_flat', 'p_down', 'p_up']].to_numpy().argmax(1)).map({0: 'FLAT', 1: 'DOWN', 2: 'UP'}).value_counts().to_dict()}")
    return path


def push(path):
    from finstar_push import FinstarRun
    token = os.environ.get("FINSTAR_TOKEN") or (Path.home() / ".finstar_token").read_text(encoding="utf-8").strip()
    run = FinstarRun(SERVER, token, experiment="FinSTAR cuối", name="MHQc_live + q15b_ck1872 · val", machine="PC1",
                     config={"head1": "MHQc_live (calib fit F2023+F2024)", "head2": f"q15b_ck1872 sha {G.LORA_SHA[:16]}",
                             "split": "val", "pred_excess": "điểm hạng MHQc - 0.5", "wording": "market_wording (PROTOCOL §8 28/10)"})
    print("run", run.id, run.artifact(str(path)))
    run.event(message="AUC UP/DOWN là thước đo chính của head 1 (MCC 3 lớp thấp vì argmax không ra FLAT): MHQc_live Fval",
              auc_updown_fval=0.5720)
    run.finish(status="done")


def push_curve():
    """Đường loss của run train head 2 đang chạy live: q15b, bước 1–800 trên laptop, 800–1.875 trên PC1 (log.jsonl đã nối)."""
    import json
    from finstar_push import FinstarRun
    token = os.environ.get("FINSTAR_TOKEN") or (Path.home() / ".finstar_token").read_text(encoding="utf-8").strip()
    q = G.TM / "runs/t1/h2/q15b"
    cfg = json.load(open(q / "config.json", encoding="utf-8"))
    rows = [json.loads(ln) for ln in open(q / "log.jsonl", encoding="utf-8")]
    assert rows[0]["step"] == 1 and rows[-1]["step"] == cfg["total_steps"], "log.jsonl phải đủ bước 1 → hết"
    run = FinstarRun(SERVER, token, experiment="Head 2 (Qwen2.5-1.5B LoRA)", name="q15b → ck1872 (train 1 epoch)", machine="PC1",
                     config=cfg | {"note": "bước 1–800 laptop 4060, 800–1.875 PC1 (train_h2_resume.py); chọn theo inner: bước 1.872, LoRA sha "
                                           + G.LORA_SHA[:16]}, vram_gb=max(r.get("vram_gb", 0) for r in rows))
    for r in rows:
        keys = ("lm", "lr", "samples_per_s") if "lm" in r else ("inner_lm",)
        run.event(step=r["step"], **{k: r[k] for k in keys})
    run.finish(status="done")
    print("run", run.id, len(rows), "sự kiện")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--curve", action="store_true", help="chỉ đẩy đường loss q15b, không cần lời giải thích val")
    a = ap.parse_args()
    if a.curve:
        push_curve()
    else:
        path = build()
        if a.push:
            push(path)
