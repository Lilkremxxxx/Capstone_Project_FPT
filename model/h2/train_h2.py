"""Head 2 tách riêng: LoRA SFT chỉ trên chữ, cùng prompt với T1 (finstar_train.text): fact sheet [DECISION] kịch bản -> lời giải thích.

Thang model (SLM -> LLM, Seperate_task/task.md) chỉ đổi --model. Không có soft token số: v2_abl_num (bỏ đầu vào số) có inner_lm
0,362 ở bước 2.095, ngang run có số (0,353 ở bước 2.060 của v4_run1). Chọn checkpoint theo LM loss trên 256 mẫu head 2 đầu
của inner (như train_t1). Sinh theo lô, nhãn dự báo lấy từ file preds của head 1 (cột p_flat/p_down/p_up), mẫu chọn cố định
(seed 0) để mọi model trong thang chấm trên cùng mẫu. Có Unsloth thì dùng (PC1/PC2, bắt buộc cho --four-bit), không thì
transformers + PEFT.

Chạy thử: python h2/train_h2.py --run h2/smoke --model Qwen/Qwen2.5-0.5B --limit 500 --max-steps 30 --gen-n 8
Thang:    python h2/train_h2.py --run h2/q05b --model Qwen/Qwen2.5-0.5B --limit 30000
Chỉ sinh: python h2/train_h2.py --run h2/q05b --gen-only --preds <preds head 1> --gen-n 200
Chấm:     python t1/eval_head2.py --run h2/q05b
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd
import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from finstar_train import data, text  # noqa: E402

LORA_TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
COLS = ["fact_sheet_vi", "kich_ban", "explanation_vi", "head2_mask", "nguoc_kich_ban"]
TITLE = {0: "ĐI NGANG", 1: "GIẢM GIÁ", 2: "TĂNG GIÁ"}  # như predict_t1.py


def load_lm(name, max_len, four_bit, r, seed):
    """Unsloth phải được import trước transformers/peft nên mọi import model nằm ở đây."""
    try:
        from unsloth import FastLanguageModel
    except ImportError:
        FastLanguageModel = None
    if FastLanguageModel is not None:
        lm, tok = FastLanguageModel.from_pretrained(name, max_seq_length=max_len, dtype=torch.bfloat16, load_in_4bit=four_bit)
        lm = FastLanguageModel.get_peft_model(lm, r=r, lora_alpha=2 * r, lora_dropout=0, target_modules=LORA_TARGETS,
                                              use_gradient_checkpointing="unsloth", random_state=seed)
    else:
        assert not four_bit, "--four-bit cần Unsloth (PC2)"
        from peft import LoraConfig, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer
        tok = AutoTokenizer.from_pretrained(name)
        lm = AutoModelForCausalLM.from_pretrained(name, torch_dtype=torch.bfloat16).cuda()
        lm.gradient_checkpointing_enable()
        lm.enable_input_require_grads()
        lm = get_peft_model(lm, LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.0, target_modules=LORA_TARGETS,
                                           task_type="CAUSAL_LM"))
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    return lm, tok, FastLanguageModel


def load_adapter(lm, path):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file
    sd = load_file(os.path.join(path, "adapter_model.safetensors"))
    res = set_peft_model_state_dict(lm, sd)
    assert not res.unexpected_keys, res.unexpected_keys[:3]


def collate(enc, idx, pad, device="cuda"):
    """Pad phải; labels = -100 ở phần prompt (trước tgt_start) và ở padding, nên loss chỉ tính trên lời giải thích + eos."""
    lengths = []
    for i in idx:
        lengths.append(len(enc[i]["ids"]))
    L = max(lengths)
    ids = torch.full((len(idx), L), pad, dtype=torch.long)
    att = torch.zeros((len(idx), L), dtype=torch.long)
    lab = torch.full((len(idx), L), -100, dtype=torch.long)
    for r, i in enumerate(idx):
        e, n = enc[i], len(enc[i]["ids"])
        ids[r, :n] = torch.as_tensor(e["ids"])
        att[r, :n] = 1
        lab[r, e["tgt_start"]:n] = ids[r, e["tgt_start"]:n]
    return ids.to(device), att.to(device), lab.to(device)


def length_batches(enc, bs, rng):
    """Như train_t1: xáo, gom mẫu dài gần nhau theo khối 50 batch cho đỡ padding, rồi xáo thứ tự batch."""
    idx, out = rng.permutation(len(enc)), []
    for i in range(0, len(idx), bs * 50):
        chunk = sorted(idx[i:i + bs * 50], key=lambda j: len(enc[j]["ids"]))
        for k in range(0, len(chunk), bs):
            out.append(np.asarray(chunk[k:k + bs]))
    rng.shuffle(out)
    return out


def head2_rows(part, tok, limit=None, seed=0, max_len=1100):
    df = data.select_rows(part, COLS)
    df = df[df["head2_mask"]].reset_index(drop=True)
    if limit and limit < len(df):
        df = df.sample(limit, random_state=seed).reset_index(drop=True)
    enc = text.encode(tok, df["fact_sheet_vi"].tolist(), df["kich_ban"].tolist(), df["explanation_vi"].tolist())
    fits = []
    for e in enc:
        fits.append(len(e["ids"]) <= max_len)
    keep = np.array(fits)
    assert keep.mean() > 0.99, f"{(~keep).sum()} mẫu dài hơn {max_len} token"
    return df[keep].reset_index(drop=True), [e for e, k in zip(enc, keep) if k]


@torch.no_grad()
def lm_loss_on(lm, enc, pad, bs=8):
    lm.eval()
    tot, n = 0.0, 0
    for i in range(0, len(enc), bs):
        ids, att, lab = collate(enc, range(i, min(i + bs, len(enc))), pad)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = lm(input_ids=ids, attention_mask=att, labels=lab).loss
        k = int((lab[:, 1:] != -100).sum())
        tot, n = tot + loss.item() * k, n + k
    lm.train()
    return tot / max(n, 1)


@torch.no_grad()
def generate(lm, tok, prompts, bs, max_new=480):
    """Pad trái để sinh theo lô; greedy như predict_t1 (repetition_penalty 1,05)."""
    lm.eval()
    prompt_lens = []
    for p in prompts:
        prompt_lens.append(len(p))
    order = np.argsort(prompt_lens)
    out = [None] * len(prompts)
    for i in range(0, len(order), bs):
        idx = order[i:i + bs]
        lengths = []
        for j in idx:
            lengths.append(len(prompts[j]))
        L = max(lengths)
        ids = torch.full((len(idx), L), tok.pad_token_id, dtype=torch.long)
        att = torch.zeros((len(idx), L), dtype=torch.long)
        for r, j in enumerate(idx):
            start = L - len(prompts[j])
            ids[r, start:] = torch.as_tensor(prompts[j])
            att[r, start:] = 1
        g = lm.generate(input_ids=ids.cuda(), attention_mask=att.cuda(), max_new_tokens=max_new, do_sample=False,
                        repetition_penalty=1.05, eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id, use_cache=True)
        for r, j in enumerate(idx):
            out[j] = tok.decode(g[r, L:], skip_special_tokens=True).strip()
    return out


def gen_split(a, lm, tok, run_dir):
    if a.gen_split == "test":
        assert os.environ.get("FINSTAR_D3") == "1", "test chỉ được sinh ở D3 (đặt FINSTAR_D3=1)"
    df = data.select_rows(a.gen_split, COLS)
    kb = data.kich_ban_by_class(df)
    pool = df[df["head2_mask"]].sort_values("sample_id").reset_index(drop=True)
    pick = pool.iloc[np.sort(np.random.default_rng(0).choice(len(pool), min(a.gen_n, len(pool)), replace=False))]
    if a.fact_extra:  # phương án A: thêm dòng dữ kiện (xác suất head 1, ý kiến theo nguồn) vào cuối fact sheet
        extra_df = pd.read_parquet(a.fact_extra)
        ex = extra_df.set_index("sample_id")["extra"]
        extra_lines = ex.loc[pick["sample_id"]].to_numpy()
        pick = pick.assign(fact_sheet_vi=pick["fact_sheet_vi"] + "\n" + extra_lines)
    p = pd.read_parquet(a.preds).set_index("sample_id").loc[pick["sample_id"]]
    pred = p[["p_flat", "p_down", "p_up"]].to_numpy().argmax(1)
    scenarios = []
    for c in pred:
        scenarios.append(kb[int(c)])
    encoded = text.encode(tok, pick["fact_sheet_vi"].tolist(), scenarios)
    prompts = []
    for e in encoded:
        prompts.append(e["ids"])
    t0 = time.time()
    gen = generate(lm, tok, prompts, a.gen_bs)
    g = pd.DataFrame({"sample_id": pick["sample_id"].to_numpy(), "y": pick["y"].to_numpy(), "pred": pred,
                      "nguoc_kich_ban": pick["nguoc_kich_ban"].to_numpy(), "fact_sheet_vi": pick["fact_sheet_vi"].to_numpy(),
                      "explanation_gen": gen, "explanation_ref": pick["explanation_vi"].to_numpy()})
    title_ok = []
    for s, c in zip(g["explanation_gen"], g["pred"]):
        title = TITLE[int(c)]
        title_ok.append(s.startswith(f"[DỰ BÁO 5 PHIÊN: {title}]"))
    g["title_ok"] = title_ok
    g.to_parquet(os.path.join(run_dir, f"gen_{a.gen_split}.parquet"), index=False)
    print(f"gen_{a.gen_split}: {len(g)} mẫu, tiêu đề khớp nhãn dự báo {g['title_ok'].mean():.3f}, "
          f"{time.time() - t0:.0f}s ({(time.time() - t0) / len(g):.2f} s/mẫu), preds={a.preds}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="thư mục trong runs/t1, ví dụ h2/q05b")
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B")
    ap.add_argument("--four-bit", action="store_true", help="QLoRA 4-bit (cần Unsloth)")
    ap.add_argument("--limit", type=int, help="số mẫu train ngẫu nhiên (seed); thang model dùng cùng một số")
    ap.add_argument("--epochs", type=float, default=1.0)
    ap.add_argument("--max-steps", type=int)
    ap.add_argument("--bs", type=int, default=8)
    ap.add_argument("--accum", type=int, default=2)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--max-len", type=int, default=1100)
    ap.add_argument("--evals", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--gen-only", action="store_true")
    ap.add_argument("--adapter", default="lora", choices=["lora", "last/lora"], help="checkpoint để sinh: tốt nhất hay bước cuối")
    ap.add_argument("--preds", default=os.path.join(data.RUNS, "preds_t0_lgbm_v4.parquet"), help="preds head 1 cho nhãn dự báo")
    ap.add_argument("--gen-split", default="val", choices=["val", "test"])
    ap.add_argument("--gen-n", type=int, default=200)
    ap.add_argument("--fact-extra", help="parquet sample_id, extra: dòng thêm vào cuối fact sheet khi sinh (phương án A)")
    ap.add_argument("--gen-bs", type=int, default=8)
    a = ap.parse_args()
    run_dir = os.path.join(data.RUNS, "t1", a.run)
    os.makedirs(run_dir, exist_ok=True)
    data.verify_parquet()
    torch.manual_seed(a.seed)
    if a.gen_only:
        config_path = os.path.join(run_dir, "config.json")
        saved_cfg = json.load(open(config_path, encoding="utf-8"))
        a.model = saved_cfg["model"]
    lm, tok, fast = load_lm(a.model, a.max_len, a.four_bit, a.r, a.seed)
    pad = tok.pad_token_id

    if not a.gen_only:
        rng = np.random.default_rng(a.seed)
        tr_df, tr_enc = head2_rows("fit", tok, a.limit, a.seed, a.max_len)
        _, va_enc = head2_rows("inner", tok, max_len=a.max_len)
        va_enc = va_enc[:256]
        lora = [p for p in lm.parameters() if p.requires_grad]
        opt = torch.optim.AdamW(lora, lr=a.lr, weight_decay=0.01)
        n_train = len(tr_enc)
        n_batches = math.ceil(n_train / a.bs)
        total = a.max_steps or int(a.epochs * n_batches / a.accum)
        warm = max(1, int(0.03 * total))
        sched = torch.optim.lr_scheduler.LambdaLR(
            opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / total))))
        eval_every = max(1, total // a.evals)
        manifest = json.load(open(data.MANIFEST, encoding="utf-8"))
        run_info = {"n_fit": len(tr_df), "total_steps": total, "unsloth": fast is not None, "torch": torch.__version__,
                    "parquet_sha256": manifest["sha256"]}
        cfg = vars(a) | run_info
        json.dump(cfg, open(os.path.join(run_dir, "config.json"), "w", encoding="utf-8"), indent=1, default=str)
        log = open(os.path.join(run_dir, "log.jsonl"), "a", encoding="utf-8")
        print(json.dumps(cfg, default=str), flush=True)
        lm.train()
        step, best, seen, t0, run, nb = 0, float("inf"), 0, time.time(), 0.0, 0
        torch.cuda.reset_peak_memory_stats()
        while step < total:
            for bi, idx in enumerate(length_batches(tr_enc, a.bs, rng)):
                ids, att, lab = collate(tr_enc, idx, pad)
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    loss = lm(input_ids=ids, attention_mask=att, labels=lab).loss
                if not torch.isfinite(loss):
                    raise FloatingPointError(f"loss không hữu hạn ở bước {step}")
                (loss / a.accum).backward()
                seen = seen + len(idx)
                run = run + loss.item()
                nb = nb + 1
                if (bi + 1) % a.accum:
                    continue
                torch.nn.utils.clip_grad_norm_(lora, 1.0)
                opt.step()
                sched.step()
                opt.zero_grad(set_to_none=True)
                step += 1
                if step % 25 == 0 or step == 1:
                    el = time.time() - t0
                    epoch_frac = round(seen / n_train, 3)
                    eta_h = round((total - step) * el / step / 3600, 2)
                    peak_bytes = torch.cuda.max_memory_allocated()
                    vram_gb = round(peak_bytes / 2**30, 2)
                    reserved_bytes = torch.cuda.memory_reserved()
                    reserved_gb = round(reserved_bytes / 2**30, 2)
                    lr_now = sched.get_last_lr()[0]
                    rec = {"step": step, "total": total, "epoch": epoch_frac, "lm": round(run / nb, 4),
                           "samples_per_s": round(seen / el, 2), "eta_h": eta_h,
                           "vram_gb": vram_gb,
                           "reserved_gb": reserved_gb, "lr": lr_now}
                    print(json.dumps(rec), flush=True)
                    log.write(json.dumps(rec) + "\n")
                    log.flush()
                    run, nb = 0.0, 0
                if step % eval_every == 0 or step == total:
                    epoch_frac = round(seen / n_train, 3)
                    inner_lm = round(lm_loss_on(lm, va_enc, pad), 4)
                    ev = {"step": step, "epoch": epoch_frac, "inner_lm": inner_lm}
                    if ev["inner_lm"] < best:
                        best, ev["saved"] = ev["inner_lm"], True
                        lm.save_pretrained(os.path.join(run_dir, "lora"))
                        json.dump(ev, open(os.path.join(run_dir, "best.json"), "w", encoding="utf-8"), indent=1)
                    print("EVAL " + json.dumps(ev), flush=True)
                    log.write(json.dumps(ev) + "\n")
                    log.flush()
                if step >= total:
                    break
        lm.save_pretrained(os.path.join(run_dir, "last", "lora"))
        print(f"DONE best_inner_lm={best:.4f} out={run_dir}", flush=True)

    if a.gen_n:
        load_adapter(lm, os.path.join(run_dir, a.adapter))
        if fast is not None:
            fast.for_inference(lm)
        gen_split(a, lm, tok, run_dir)


if __name__ == "__main__":
    main()
