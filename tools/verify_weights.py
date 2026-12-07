"""Read-only check of every released model in model/weights.

    python tools/verify_weights.py               # hashes + file layout + LightGBM boosters (+ heads.pt if torch is installed)
    python tools/verify_weights.py --load-lm     # also load each LoRA on its base model (needs the LLM requirements; GPU if available)

Hash sources: MHQc_live/manifest.json (written when the model was frozen), the explainer LoRA hash in
model/live/gen_live_h2.py (LORA_SHA, recorded with the live protocol on 28/10/2026), and model/weights/SHA256SUMS
(recorded from the frozen files for this release). Exit code 1 if anything fails.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "model"))
from finstar_train import checkpoints as ck  # noqa: E402

T1 = ("t1_v4_run1", "t1_v4_run1_s1", "t1_v4_run1_s2")
EXPLAINER = "q15b_ck1872"
fails = []


def check(name, cond, detail=""):
    print(f"[{'ok' if cond else 'FAIL'}] {name}{': ' + detail if detail else ''}")
    if not cond:
        fails.append(name)


def lora_sha_recorded():
    src = open(os.path.join(ROOT, "model", "live", "gen_live_h2.py"), encoding="utf-8").read()
    return re.search(r'LORA_SHA = "([0-9a-f]{64})"', src).group(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--load-lm", action="store_true", help="load base model + LoRA for each checkpoint (slow, needs peft)")
    a = ap.parse_args()

    sums = ck.read_sums()
    bad = []
    for n, h in sums.items():
        if ck.sha256(os.path.join(ck.WEIGHTS, n)) != h:
            bad.append(n)
    summary = f"{len(sums) - len(bad)}/{len(sums)} files match"
    if bad:
        summary += f", mismatch {bad}"
    check("SHA256SUMS", not bad, summary)

    on_disk = set()  # every file under model/weights, as a path relative to it
    for d, _, fs in os.walk(ck.WEIGHTS):
        for f in fs:
            if f != "SHA256SUMS":
                rel_path = os.path.relpath(os.path.join(d, f), ck.WEIGHTS)
                on_disk.add(rel_path.replace(os.sep, "/"))
    listed = set(sums)
    check("no unlisted files in model/weights", on_disk <= listed, str(sorted(on_disk - listed)))

    # MHQc_live: LightGBM, 5 horizons x 5 seeds, 65 features, 3 classes (FLAT, DOWN, UP)
    mdir = os.path.join(ck.WEIGHTS, "MHQc_live")
    man = json.load(open(os.path.join(mdir, "manifest.json"), encoding="utf-8"))
    bad = [f for f, h in man["sha256"].items() if ck.sha256(os.path.join(mdir, f)) != h]
    check("MHQc_live manifest sha256", not bad, f"{len(man['sha256'])} boosters" + (f", mismatch {bad}" if bad else ""))
    check("MHQc_live feature list", len(man["features"]) == 65, f"{len(man['features'])} features")
    try:
        import lightgbm as lgb
        n_ok = 0
        for f in sorted(man["sha256"]):
            b = lgb.Booster(model_file=os.path.join(mdir, f))
            n_ok += b.num_feature() == len(man["features"]) and b.feature_name() == man["features"]
        check("MHQc_live boosters load", n_ok == len(man["sha256"]), f"{n_ok}/{len(man['sha256'])} with the manifest feature order")
    except ImportError:
        print("[skip] lightgbm not installed: boosters not loaded")

    # Explainer LoRA (text only)
    info = ck.validate(os.path.join(ck.WEIGHTS, EXPLAINER), "lora")
    sha = ck.sha256(os.path.join(ck.WEIGHTS, EXPLAINER, "lora", "adapter_model.safetensors"))
    check(f"{EXPLAINER} LoRA = recorded LORA_SHA", sha == lora_sha_recorded(), f"base {info['base_model']}, r={info['lora_r']}")

    # Multi-task Transformer seeds
    try:
        import torch
    except ImportError:
        torch = None
        print("[skip] torch not installed: heads.pt not opened")
    for name in T1:
        info = ck.validate(os.path.join(ck.WEIGHTS, name), "t1")
        detail = f"base {info['base_model']}, seed {info['config'].get('seed')}, r={info['lora_r']}, sha256 {info['sha256_checked']} files"
        if torch is not None:
            sd = torch.load(os.path.join(ck.WEIGHTS, name, "heads.pt"), map_location="cpu", weights_only=True)
            n_params = 0
            for part in ("num", "head"):
                for t in sd[part].values():
                    n_params += t.numel()
            detail += f", heads.pt {sorted(sd)} {n_params:,} params"
            check(f"{name} heads.pt", {"num", "head"} <= set(sd), detail)
        else:
            check(f"{name} layout", True, detail)

    if a.load_lm:
        from peft import PeftModel
        from transformers import AutoModelForCausalLM
        dev = "cuda" if torch is not None and torch.cuda.is_available() else "cpu"
        for name in (EXPLAINER,) + T1:
            d = os.path.join(ck.WEIGHTS, name)
            adapter_config = json.load(open(os.path.join(d, "lora", "adapter_config.json"), encoding="utf-8"))
            base = adapter_config["base_model_name_or_path"]
            lm = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.bfloat16).to(dev)
            lm = PeftModel.from_pretrained(lm, os.path.join(d, "lora"))
            n_lora = 0
            for n, p in lm.named_parameters():
                if "lora_" in n:
                    n_lora += p.numel()
            check(f"{name} LoRA loads on {base}", n_lora > 0, f"{n_lora:,} LoRA params on {dev}")
            del lm
            if dev == "cuda":
                torch.cuda.empty_cache()

    print(f"\n{'ALL OK' if not fails else 'FAILED: ' + ', '.join(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
