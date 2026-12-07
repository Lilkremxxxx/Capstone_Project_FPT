"""Dự đoán T1 từ checkpoint tốt nhất (theo MCC trên inner, data v2; checkpoint v1 cũ không nạp được nữa).

- Head 1 cho val + test -> runs/preds_t1_<run>.parquet (test chỉ được ghi, không chấm ở đây).
- Bảng val so với T0 -> runs/t1/<run>/report_val.md.
- Sinh lời giải thích theo **nhãn dự báo** cho N mẫu val (head2_mask) -> runs/t1/<run>/gen_val.parquet.

python t1/predict_t1.py --run run1 --gen-val 200

Released checkpoints (model/weights/<name>, see finstar_train/checkpoints.py):
python t1/predict_t1.py --ckpt-dir t1_v4_run1 --gen-val 0            # val only; files are checked against weights/SHA256SUMS
FINSTAR_D3=1 python t1/predict_t1.py --ckpt-dir t1_v4_run1 --include-test   # test rows only with both switches (frozen protocol)
Outputs of --ckpt-dir go to --out-dir (default runs/t1/released_<name>); the checkpoint directory is never written.
"""
import unsloth  # noqa: F401

import argparse
import json
import os
import sys
import time
import traceback

import numpy as np
import pandas as pd
import torch
from peft import PeftModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "t1")]
from finstar_train import checkpoints, data, report, text  # noqa: E402
from model_t1 import T1  # noqa: E402
from train_t1 import load_lm, load_split, predict_head1  # noqa: E402

TITLE = {0: "ĐI NGANG", 1: "GIẢM GIÁ", 2: "TĂNG GIÁ"}


def load_model(run_dir):
    lm, tok = load_lm()
    lm = PeftModel.from_pretrained(lm, os.path.join(run_dir, "lora"))
    cfg = json.load(open(os.path.join(run_dir, "config.json"), encoding="utf-8"))
    model = T1(lm, feat=cfg.get("feat_token", False))
    model.fold, model.ablate = cfg.get("fold"), cfg.get("ablate")
    sd = torch.load(os.path.join(run_dir, "heads.pt"), map_location="cuda")
    model.num.load_state_dict(sd["num"]), model.head.load_state_dict(sd["head"])
    model.num.cuda(), model.head.cuda()
    return model.eval(), tok


@torch.no_grad()
def generate(model, tok, enc_row, arr_row, max_new=480):
    """Một mẫu một lần (không padding): soft token + fact sheet + [DECISION] + kịch bản dự báo -> lời giải thích."""
    ids = torch.tensor([enc_row["ids"]], device="cuda")
    emb = model.lm.get_input_embeddings()(ids)
    num_inputs = {}
    for k, v in arr_row.items():
        num_inputs[k] = torch.as_tensor(v[None], device="cuda")  # thêm chiều batch = 1
    soft = model.num(num_inputs).to(emb.dtype)
    x = torch.cat([soft, emb], 1)
    out = model.lm.generate(inputs_embeds=x, attention_mask=torch.ones(x.shape[:2], dtype=torch.long, device="cuda"),
                            max_new_tokens=max_new, do_sample=False, repetition_penalty=1.05,
                            eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id)
    return tok.decode(out[0], skip_special_tokens=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", help="training run in runs/t1/<run> (historical behaviour: val + test rows)")
    ap.add_argument("--ckpt-dir", help="checkpoint directory or released name in model/weights, e.g. t1_v4_run1")
    ap.add_argument("--out-dir", help="output directory for --ckpt-dir (default runs/t1/released_<name>)")
    ap.add_argument("--include-test", action="store_true", help="with --ckpt-dir: also predict test rows (needs FINSTAR_D3=1)")
    ap.add_argument("--gen-val", type=int, default=200)
    ap.add_argument("--limit", type=int, help="chạy thử: chỉ N mẫu mỗi split")
    a = ap.parse_args()
    try:
        run_dir = checkpoints.resolve(a.run, a.ckpt_dir)
        info = checkpoints.validate(run_dir, "t1")
    except checkpoints.CheckpointError as e:
        raise SystemExit(f"checkpoint: {e}")
    if a.include_test and not a.ckpt_dir:
        raise SystemExit("--include-test only applies to --ckpt-dir (--run keeps its historical val + test behaviour)")
    if a.include_test and os.environ.get("FINSTAR_D3") != "1":
        raise SystemExit("test rows are scored once under the frozen protocol: set FINSTAR_D3=1 together with --include-test")
    out_dir, label = run_dir, a.run
    if a.ckpt_dir:
        label = os.path.basename(os.path.normpath(run_dir))
        out_dir = a.out_dir or os.path.join(data.RUNS, "t1", "released_" + label)
    try:
        checkpoints.check_out_dir(out_dir, checkpoints.WEIGHTS)  # --run dirs are training runs; still never write under weights
        if a.ckpt_dir:
            checkpoints.check_out_dir(out_dir, run_dir)
    except checkpoints.CheckpointError as e:
        raise SystemExit(f"output: {e}")
    os.makedirs(out_dir, exist_ok=True)
    print(f"checkpoint {run_dir}: base {info['base_model']}, LoRA r={info['lora_r']}, sha256 checked {info['sha256_checked']} files", flush=True)
    model, tok = load_model(run_dir)
    pad = tok.pad_token_id

    frames, P_all, R_all = [], [], []
    fold = getattr(model, "fold", None)
    splits = ("val",) if fold or (a.ckpt_dir and not a.include_test) else ("val", "test")
    for split in splits:  # run theo fold: chỉ chấm năm của fold (split gốc là train)
        df, arr, enc = load_split(tok, split, a.limit, with_targets=False, feat=model.num.feat is not None, fold=fold,
                                  ablate=getattr(model, "ablate", None))
        P, R = predict_head1(model, enc, arr, pad)
        frames.append(df), P_all.append(P), R_all.append(R)
        if split == "val":
            va = (df, arr, P)
    df = pd.concat(frames, ignore_index=True)
    name = "t1_" + label.replace("/", "_")  # --run run2b/last -> t1_run2b_last
    print(data.save_preds(df, np.concatenate(P_all), np.concatenate(R_all), name), flush=True)
    try:  # chạy không người trông: lỗi ở báo cáo không được làm mất phần sinh lời giải thích
        if a.limit is None and not fold:
            md, _ = report.table(["t0_lgbm_v4", "bvol_v4", name], "val", base="t0_lgbm_v4")  # mốc: LightGBM nhãn v4 (data_v4/gate_v4.py, 5 seed)
            open(os.path.join(out_dir, "report_val.md"), "w", encoding="utf-8").write(f"# T1 `{label}` trên val\n\n{md}\n")
            print(md, flush=True)
    except Exception:
        traceback.print_exc()
    if a.gen_val and not fold and not getattr(model, "ablate", None):
        try:
            gen_val(a, model, tok, va, out_dir)
        except Exception:
            traceback.print_exc()


def gen_val(a, model, tok, va, run_dir):
    """Sinh lời giải thích theo nhãn dự báo cho a.gen_val mẫu val có head2_mask."""
    vdf, varr, P = va
    model.eval()  # predict_head1 trả model về train(); BatchNorm/dropout phải ở chế độ suy luận
    full = data.load(["kich_ban", "head2_mask", "nguoc_kich_ban", "fact_sheet_vi", "explanation_vi"], splits=("val",))
    full = full.set_index("sample_id").loc[vdf["sample_id"]].reset_index()
    kb = data.kich_ban_by_class(full)
    pick = full.index[full["head2_mask"]].to_numpy()
    pick = np.random.default_rng(0).choice(pick, min(a.gen_val, len(pick)), replace=False)
    pred = P.argmax(1)
    facts = full.loc[pick, "fact_sheet_vi"].tolist()
    pred_kb = []
    for c in pred[pick]:
        pred_kb.append(kb[int(c)])
    enc = text.encode(tok, facts, pred_kb)
    rows, t0 = [], time.time()
    for j, (i, e) in enumerate(zip(pick, enc)):
        g = generate(model, tok, e, {k: v[i] for k, v in varr.items()})
        rows.append({"sample_id": full.at[i, "sample_id"], "y": int(full.at[i, "y"]), "pred": int(pred[i]),
                     "nguoc_kich_ban": bool(full.at[i, "nguoc_kich_ban"]), "fact_sheet_vi": full.at[i, "fact_sheet_vi"],
                     "explanation_gen": g, "explanation_ref": full.at[i, "explanation_vi"],
                     "title_ok": g.startswith(f"[DỰ BÁO 5 PHIÊN: {TITLE[int(pred[i])]}]")})
        if j % 20 == 0:
            print(f"gen {j + 1}/{len(pick)} {time.time() - t0:.0f}s", flush=True)
    g = pd.DataFrame(rows)
    g.to_parquet(os.path.join(run_dir, "gen_val.parquet"), index=False)
    print(f"gen_val: {len(g)} mẫu, tiêu đề khớp nhãn dự báo {g['title_ok'].mean():.3f}, {time.time() - t0:.0f}s", flush=True)
    print("VÍ DỤ:\n" + g.iloc[0]["explanation_gen"][:1200], flush=True)


if __name__ == "__main__":
    main()
