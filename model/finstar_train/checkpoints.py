"""Locate and validate T1 and explainer checkpoints without loading torch.

Released checkpoints live in model/weights/<name>; historical training runs in runs/t1/<run> (git-ignored).
Checksums of every released file are in model/weights/SHA256SUMS (recorded from the frozen files on 2026-12-06, not a
historical seal); MHQc_live/manifest.json and the explainer LoRA hash in model/live/gen_live_h2.py are the hashes
written when those models were frozen.
"""
import hashlib
import json
import os

from . import data

WEIGHTS = os.path.join(data.TRAIN_DIR, "weights")
SUMS = os.path.join(WEIGHTS, "SHA256SUMS")
LORA_FILES = ("lora/adapter_config.json", "lora/adapter_model.safetensors")
T1_FILES = ("config.json", "heads.pt") + LORA_FILES
LFS_HEADER = b"version https://git-lfs"


class CheckpointError(RuntimeError):
    pass


def resolve(run=None, ckpt_dir=None):
    """--ckpt-dir: a path, or a released name such as t1_v4_run1 (looked up in model/weights). --run: runs/t1/<run>."""
    if ckpt_dir:
        for d in (ckpt_dir, os.path.join(WEIGHTS, ckpt_dir)):
            if os.path.isdir(d):
                return os.path.abspath(d)
        raise CheckpointError(f"checkpoint directory not found: {ckpt_dir} (released ones: {', '.join(released())})")
    if run:
        d = os.path.join(data.RUNS, "t1", run)
        if not os.path.isdir(d):
            raise CheckpointError(f"{d} does not exist: runs/ holds local training runs only and is not in the repository. "
                                  f"For a released checkpoint use --ckpt-dir <{'|'.join(released())}>")
        return d
    raise CheckpointError("give --run <training run> or --ckpt-dir <checkpoint directory>")


def check_out_dir(out_dir, ckpt):
    """Outputs must never land inside model/weights or the checkpoint being read (both are frozen)."""
    out = os.path.realpath(out_dir)
    for frozen in (WEIGHTS, ckpt):
        f = os.path.realpath(frozen)
        if out == f or out.startswith(f + os.sep):
            raise CheckpointError(f"refusing to write into frozen directory {frozen}: choose another --out-dir")
    return out_dir


def released():
    if os.path.isdir(WEIGHTS):
        names = []
        for n in os.listdir(WEIGHTS):
            if os.path.isdir(os.path.join(WEIGHTS, n)):
                names.append(n)
        return sorted(names)
    else:
        return []


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def read_sums(path=SUMS):
    """{path relative to model/weights: sha256} from a sha256sum-style file."""
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                h, name = line.rstrip("\n").split(maxsplit=1)
                out[name.lstrip("*")] = h
    return out


def validate(ckpt, kind="t1", check_sums=True):
    """Check required files, Git LFS pointers, base-model consistency and (for released checkpoints) sha256.
    kind: "t1" (LoRA + number encoder/forecast head) or "lora" (text-only explainer). Returns a summary dict."""
    files = T1_FILES if kind == "t1" else LORA_FILES
    missing = [f for f in files if not os.path.isfile(os.path.join(ckpt, f))]
    if missing:
        raise CheckpointError(f"{ckpt}: missing {', '.join(missing)}. A {kind} checkpoint needs {', '.join(files)}")
    for f in files:
        p = os.path.join(ckpt, f)
        if os.path.getsize(p) < 1024:
            with open(p, "rb") as fh:
                if fh.read(len(LFS_HEADER)) == LFS_HEADER:
                    raise CheckpointError(f"{p} is a Git LFS pointer, not the file: run `git lfs pull`")
    adapter = json.load(open(os.path.join(ckpt, "lora/adapter_config.json"), encoding="utf-8"))
    base = adapter.get("base_model_name_or_path")
    cfg = {}
    if os.path.isfile(os.path.join(ckpt, "config.json")):
        cfg = json.load(open(os.path.join(ckpt, "config.json"), encoding="utf-8"))
    if kind == "t1" and cfg.get("model") and cfg["model"] != base:
        raise CheckpointError(f"{ckpt}: config.json model {cfg['model']} != adapter base {base}")
    checked = []
    rel = os.path.relpath(ckpt, WEIGHTS).replace(os.sep, "/")
    if check_sums and not rel.startswith("..") and os.path.isfile(SUMS):
        sums = read_sums()
        for name, want in sums.items():
            if name.startswith(rel + "/"):
                got = sha256(os.path.join(WEIGHTS, name))
                if got != want:
                    raise CheckpointError(f"sha256 mismatch for model/weights/{name}: {got} != {want}")
                checked.append(name)
        if not checked:
            raise CheckpointError(f"no entry for {rel} in {SUMS}")
    return {"dir": ckpt, "kind": kind, "base_model": base, "lora_r": adapter.get("r"), "lora_alpha": adapter.get("lora_alpha"),
            "config": cfg, "sha256_checked": len(checked)}
