"""Train T1: Qwen2.5-1.5B LoRA bf16 (Unsloth) + soft token số; loss = CE có trọng số + λ·Huber + μ·LM (head2_mask).

Chọn checkpoint theo MCC head 1 trên val; test không được đụng tới ở đây.

Chạy thử:  python t1/train_t1.py --run smoke --limit 500 --max-steps 40 --eval-limit 400
Chạy thật: python t1/train_t1.py --run run1
"""
import unsloth  # noqa: F401  (phải import trước transformers/peft)

import argparse
import json
import math
import os
import shutil
import sys
import time

import numpy as np
import pandas as pd
import torch
from unsloth import FastLanguageModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "t1")]
from finstar_train import data, features, metrics, text  # noqa: E402
from finstar_train.heads import EXCESS_SCALE, class_weights, head1_loss  # noqa: E402
from model_t1 import T1, make_batch  # noqa: E402

MODEL = "unsloth/Qwen2.5-1.5B"
ARR = {"ohlcv": "ohlcv_window", "tab": "tabular_safe_vector", "tab_mask": "tabular_safe_mask"}
TOK = ("macro", "tech", "trade")  # token_features_v2; KHÔNG dùng cột `macro_tabular` của bảng (còn 4 slot mức)
COLS = list(ARR.values()) + ["fact_sheet_vi", "kich_ban", "explanation_vi", "head2_mask", "nguoc_kich_ban"]
LORA_TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def load_lm(max_len=1100):
    lm, tok = FastLanguageModel.from_pretrained(MODEL, max_seq_length=max_len, dtype=torch.bfloat16, load_in_4bit=False)
    return lm, tok


def load_split(tok, part, limit=None, seed=0, with_targets=True, feat=False, fold=None, ablate=None):
    df = data.select_rows(part, COLS, fold)
    if limit and limit < len(df):
        df = df.sample(limit, random_state=seed).reset_index(drop=True)
    table_arrays = {}
    for k, c in ARR.items():
        table_arrays[k] = data.array(df, c)
    token_arrays = data.tokens(df, TOK)
    arrays = table_arrays | token_arrays
    if ablate == "num":  # C2: bỏ thông tin số (ids = 0 là <none>), soft token chỉ còn hằng (bias + vị trí)
        zeroed = {}
        for k, v in arrays.items():
            zeroed[k] = np.zeros_like(v)
        arrays = zeroed
    if feat:  # 15 đặc trưng OHLCV (biên độ, biến động, lợi suất...), không có giá trị mức
        arrays["feat"] = features.ohlcv_features(arrays["ohlcv"]).to_numpy(np.float32)
    # kịch bản (nhãn thật) + lời giải thích chỉ ở dòng head2_mask; dòng khác dừng tại [DECISION] cho đỡ tốn tính toán
    expl = df["explanation_vi"].where(df["head2_mask"], None).tolist() if with_targets else None
    kb = df["kich_ban"].where(df["head2_mask"], None).tolist() if with_targets else None
    if feat and ablate == "num":
        arrays["feat"] = np.zeros_like(arrays["feat"])
    if ablate == "facts":  # C2: bỏ fact sheet
        facts = [""] * len(df)
    else:
        facts = df["fact_sheet_vi"].tolist()
    return df, arrays, text.encode(tok, facts, kb, expl)


def length_batches(enc, idx, bs, rng):
    """Xáo trộn, gom các mẫu dài gần nhau (theo khối 50 batch) để giảm padding, rồi xáo thứ tự batch."""
    idx = rng.permutation(idx)
    out = []
    for i in range(0, len(idx), bs * 50):
        chunk = sorted(idx[i:i + bs * 50], key=lambda j: len(enc[j]["ids"]))
        # bỏ batch 1 mẫu (BatchNorm của token đặc trưng không train được với 1 mẫu); mất ≤ 1 mẫu mỗi epoch
        for k in range(0, len(chunk), bs):
            batch = chunk[k:k + bs]
            if len(batch) > 1:
                out.append(np.asarray(batch))
    rng.shuffle(out)
    return out


@torch.no_grad()
def predict_head1(model, enc, arrays, pad_id, bs=32):
    """Head 1 chỉ cần phần tới [DECISION] (causal), nên chạy trên prefix: xác suất 3 lớp và excess dự báo (điểm %)."""
    model.eval()
    lengths = []
    for e in enc:
        lengths.append(len(e["ids"]))
    order = np.argsort(lengths)
    P, R = np.zeros((len(enc), 3), np.float32), np.zeros(len(enc), np.float32)
    for i in range(0, len(order), bs):
        idx = order[i:i + bs]
        b = make_batch(enc, arrays, idx, pad_id, "cuda")
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits, reg, _ = model(b, with_lm=False)
        P[idx] = torch.softmax(logits.float(), -1).cpu().numpy()
        reg_np = reg.float().cpu().numpy()
        R[idx] = reg_np * EXCESS_SCALE
    model.train()
    return P, R


@torch.no_grad()
def lm_loss_on(model, enc, arrays, pad_id, bs=8):
    model.eval()
    tot, n = 0.0, 0
    for i in range(0, len(enc), bs):
        b = make_batch(enc, arrays, np.arange(i, min(i + bs, len(enc))), pad_id, "cuda")
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lm = model(b)[2]
        if lm is not None:
            tot, n = tot + lm.item() * b["n_lm"], n + b["n_lm"]
    model.train()
    return tot / max(n, 1)


def head1_val(df, P, R):
    preds = pd.DataFrame({"sample_id": df["sample_id"], "split": df["split"], "p_flat": P[:, 0], "p_down": P[:, 1],
                          "p_up": P[:, 2], "pred_excess": R, "explanation": None})
    pt = metrics.point(metrics.frame(preds, df))
    return {k: pt[k] for k in ("acc", "macro_f1", "mcc", "rank_ic", "recall_flat", "recall_down", "recall_up", "logloss")}


def save_ckpt(model, out, meta):
    model.lm.save_pretrained(os.path.join(out, "lora"))
    torch.save({"num": model.num.state_dict(), "head": model.head.state_dict()}, os.path.join(out, "heads.pt"))
    json.dump(meta, open(os.path.join(out, "best.json"), "w", encoding="utf-8"), indent=1, default=float)


def init_from(model, run_dir):
    """Nạp LoRA + soft-token encoder + head 1 từ checkpoint tốt nhất của một run (train 2 pha)."""
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file
    sd = load_file(os.path.join(run_dir, "lora", "adapter_model.safetensors"))
    res = set_peft_model_state_dict(model.lm, sd)
    n_lora = sum(1 for n, _ in model.lm.named_parameters() if "lora_" in n)
    assert not res.unexpected_keys and len(sd) == n_lora, (len(sd), n_lora, res.unexpected_keys[:3])
    hs = torch.load(os.path.join(run_dir, "heads.pt"), map_location="cpu")
    model.num.load_state_dict(hs["num"]), model.head.load_state_dict(hs["head"])
    print(f"INIT {run_dir}: {len(sd)} tensor LoRA, heads.pt", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--epochs", type=float, default=2.0)
    ap.add_argument("--bs", type=int, default=4)
    ap.add_argument("--accum", type=int, default=4)
    ap.add_argument("--lr-lora", type=float, default=2e-4)
    ap.add_argument("--lr-head", type=float, default=1e-3)
    ap.add_argument("--lam", type=float, default=0.5, help="trọng số Huber hồi quy excess")
    ap.add_argument("--mu", type=float, default=1.0, help="trọng số LM loss head 2")
    ap.add_argument("--nguoc-w", type=float, default=1.0, help="trọng số LM cho mẫu nguoc_kich_ban")
    ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--evals-per-epoch", type=int, default=4)
    ap.add_argument("--limit", type=int, help="chỉ lấy N mẫu train (chạy thử)")
    ap.add_argument("--eval-limit", type=int)
    ap.add_argument("--max-steps", type=int)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--feat-token", action="store_true", help="thêm soft token thứ 9 từ 15 đặc trưng OHLCV")
    ap.add_argument("--fold", type=int, choices=(2023, 2024), help="C3: train trước năm này, chấm trên năm này thay cho val")
    ap.add_argument("--ablate", choices=("facts", "num"), help="C2: bỏ fact sheet hoặc bỏ đầu vào số")
    ap.add_argument("--init", help="tên run trong runs/t1 để khởi tạo LoRA + heads (train 2 pha)")
    a = ap.parse_args()

    out = os.path.join(data.RUNS, "t1", a.run)
    os.makedirs(out, exist_ok=True)
    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    data.verify_parquet()

    lm, tok = load_lm()
    lm = FastLanguageModel.get_peft_model(lm, r=a.r, lora_alpha=2 * a.r, lora_dropout=0, target_modules=LORA_TARGETS,
                                          use_gradient_checkpointing="unsloth", random_state=a.seed)
    model = T1(lm, feat=a.feat_token)
    if a.init:
        init_from(model, os.path.join(data.RUNS, "t1", a.init))
    model.num.cuda(), model.head.cuda()
    pad = tok.pad_token_id

    use_lm = a.mu > 0  # μ = 0: chuỗi dừng ở [DECISION], không tính LM (chỉ head 1, nhanh hơn)
    tr_df, tr_arr, tr_enc = load_split(tok, "fit", a.limit, a.seed, with_targets=use_lm, feat=a.feat_token, fold=a.fold, ablate=a.ablate)
    va_df, va_arr, va_pre = load_split(tok, "inner", a.eval_limit, a.seed, with_targets=False, feat=a.feat_token, fold=a.fold, ablate=a.ablate)
    if use_lm:
        h2 = va_df.index[va_df["head2_mask"]].to_numpy()[:256]
        _, va_lm_arr, va_lm_enc = load_split(tok, "inner", a.eval_limit, a.seed, feat=a.feat_token, fold=a.fold, ablate=a.ablate)
        va_lm_arr = {k: v[h2] for k, v in va_lm_arr.items()}
        va_lm_enc = [va_lm_enc[i] for i in h2]

    if a.init:  # kiểm đã nạp đúng: MCC val ở bước 0 phải khớp best.json của run gốc
        print("INIT_EVAL " + json.dumps(head1_val(va_df, *predict_head1(model, va_pre, va_arr, pad)), default=float), flush=True)

    y_tr = torch.as_tensor(tr_df["y"].to_numpy(), device="cuda")
    ex_col = "excess_return_5d_clip" if "excess_return_5d_clip" in tr_df else "excess_return_5d"  # v4: cắt ±15
    ex_tr = torch.as_tensor(tr_df[ex_col].to_numpy(), dtype=torch.float32, device="cuda")
    cls_w = class_weights(tr_df["y"].to_numpy()).cuda()
    has_expl = tr_df["head2_mask"].to_numpy()
    nguoc_scale = np.where(tr_df["nguoc_kich_ban"], a.nguoc_w, 1.0)
    lm_w = has_expl * nguoc_scale

    lora = [p for n, p in model.lm.named_parameters() if p.requires_grad]
    head_params = list(model.num.parameters()) + list(model.head.parameters())
    opt = torch.optim.AdamW([{"params": lora, "lr": a.lr_lora},
                             {"params": head_params, "lr": a.lr_head}],
                            weight_decay=0.01)
    n_batches = math.ceil(len(tr_enc) / a.bs)
    total = a.max_steps or int(a.epochs * n_batches / a.accum)
    warm = max(1, int(0.03 * total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / total))))
    eval_every = max(1, (a.max_steps or n_batches // a.accum) // a.evals_per_epoch)

    manifest = json.load(open(data.MANIFEST))
    cfg = vars(a) | {"model": MODEL, "parquet_sha256": manifest["sha256"], "label_map": data.LABEL_MAP,
                     "class_weights": cls_w.tolist(), "n_fit": len(tr_df), "n_inner": len(va_df), "data": "v2", "total_steps": total,
                     "torch": torch.__version__, "unsloth": unsloth.__version__}
    json.dump(cfg, open(os.path.join(out, "config.json"), "w", encoding="utf-8"), indent=1, default=str)
    log = open(os.path.join(out, "log.jsonl"), "a", encoding="utf-8")
    print(json.dumps(cfg, default=str), flush=True)

    model.train()
    step, best, t0, seen = 0, -1.0, time.time(), 0
    run = {"loss": 0.0, "ce": 0.0, "hub": 0.0, "lm": 0.0, "n": 0}
    torch.cuda.reset_peak_memory_stats()
    while step < total:
        for bi, idx in enumerate(length_batches(tr_enc, np.arange(len(tr_enc)), a.bs, rng)):
            b = make_batch(tr_enc, tr_arr, idx, pad, "cuda", lm_weight=lm_w)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits, reg, lm_loss = model(b, with_lm=use_lm)
            l1, ce, hub = head1_loss(logits, reg, y_tr[idx], ex_tr[idx], cls_w, a.lam)
            loss = l1 + (a.mu * lm_loss if lm_loss is not None else 0.0)
            if not torch.isfinite(loss):
                raise FloatingPointError(f"loss không hữu hạn ở bước {step}: ce={ce.item()} hub={hub.item()} lm={lm_loss}")
            (loss / a.accum).backward()
            seen += len(idx)
            for k, v in (("loss", loss), ("ce", ce), ("hub", hub), ("lm", lm_loss if lm_loss is not None else torch.zeros(()))):
                run[k] += float(v)
            run["n"] += 1
            if (bi + 1) % a.accum:
                continue
            torch.nn.utils.clip_grad_norm_(lora + head_params, 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if step % 25 == 0 or step == 1:
                el = time.time() - t0
                avg_losses = {}
                for k in ("loss", "ce", "hub", "lm"):
                    avg_losses[k] = round(run[k] / run["n"], 4)
                eta_h = round((total - step) * el / step / 3600, 2)
                vram_gb = round(torch.cuda.max_memory_allocated() / 2**30, 2)
                rec = {"step": step, "total": total, "epoch": round(seen / len(tr_enc), 3),
                       **avg_losses,
                       "samples_per_s": round(seen / el, 2), "eta_h": eta_h,
                       "vram_gb": vram_gb, "lr": sched.get_last_lr()[0]}
                print(json.dumps(rec), flush=True)
                log.write(json.dumps(rec) + "\n")
                log.flush()
                run = dict.fromkeys(run, 0.0) | {"n": 0}
            if step % eval_every == 0 or step == total:
                P, R = predict_head1(model, va_pre, va_arr, pad)
                inner = head1_val(va_df, P, R)
                if use_lm:
                    inner_lm = round(lm_loss_on(model, va_lm_enc, va_lm_arr, pad), 4)
                else:
                    inner_lm = None
                ev = {"step": step, "epoch": round(seen / len(tr_enc), 3), "inner": inner,
                      "inner_lm": inner_lm}
                if ev["inner"]["mcc"] > best:
                    best = ev["inner"]["mcc"]
                    save_ckpt(model, out, ev)
                    ev["saved"] = True
                print("EVAL " + json.dumps(ev, default=float), flush=True)
                log.write(json.dumps(ev, default=float) + "\n")
                log.flush()
            if step >= total:
                break
    # best.json chọn theo MCC head 1 trên inner; lưu thêm bước cuối cho head 2 (inner_lm giảm tới cuối). Dùng: --run <run>/last
    last = os.path.join(out, "last")
    save_ckpt(model, last, {**ev, "last": True})  # luôn có eval ở step == total
    shutil.copy(os.path.join(out, "config.json"), last)
    print(f"DONE best_inner_mcc={best:.4f} out={out}", flush=True)


if __name__ == "__main__":
    main()
