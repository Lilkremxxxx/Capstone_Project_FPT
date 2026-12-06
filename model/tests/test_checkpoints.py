"""Released checkpoints: resolution, required files, Git LFS pointers, base-model consistency, recorded hashes."""
import json
import os
import shutil

import pytest

from finstar_train import checkpoints as ck

T1 = ("t1_v4_run1", "t1_v4_run1_s1", "t1_v4_run1_s2")


def test_released_names_resolve_from_weights():
    assert set(T1) | {"MHQc_live", "q15b_ck1872"} <= set(ck.released())
    assert ck.resolve(ckpt_dir="t1_v4_run1") == os.path.abspath(os.path.join(ck.WEIGHTS, "t1_v4_run1"))


@pytest.mark.parametrize("name", T1)
def test_t1_checkpoints_validate_with_hashes(name):
    info = ck.validate(ck.resolve(ckpt_dir=name), "t1")
    assert info["base_model"] == "unsloth/Qwen2.5-1.5B" and info["sha256_checked"] == 5
    assert info["config"]["seed"] == {"t1_v4_run1": 0, "t1_v4_run1_s1": 1, "t1_v4_run1_s2": 2}[name]


def test_explainer_validates_as_lora():
    info = ck.validate(ck.resolve(ckpt_dir="q15b_ck1872"), "lora")
    assert info["lora_r"] == 16 and info["sha256_checked"] >= 2


def test_missing_run_points_to_released_checkpoints():
    with pytest.raises(ck.CheckpointError, match="--ckpt-dir"):
        ck.resolve(run="no_such_run")
    with pytest.raises(ck.CheckpointError):
        ck.resolve()


def _copy_small(tmp_path):
    """A T1-shaped directory with the real configs and stand-in weight files (outside model/weights: no hash check)."""
    src = os.path.join(ck.WEIGHTS, "t1_v4_run1")
    d = tmp_path / "ckpt"
    (d / "lora").mkdir(parents=True)
    shutil.copy(os.path.join(src, "config.json"), d / "config.json")
    shutil.copy(os.path.join(src, "lora", "adapter_config.json"), d / "lora" / "adapter_config.json")
    (d / "heads.pt").write_bytes(b"\0" * 2048)
    (d / "lora" / "adapter_model.safetensors").write_bytes(b"\0" * 2048)
    return d


def test_missing_file_is_named(tmp_path):
    d = _copy_small(tmp_path)
    os.remove(d / "heads.pt")
    with pytest.raises(ck.CheckpointError, match="heads.pt"):
        ck.validate(str(d), "t1")


def test_git_lfs_pointer_is_detected(tmp_path):
    d = _copy_small(tmp_path)
    (d / "heads.pt").write_bytes(b"version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 1\n")
    with pytest.raises(ck.CheckpointError, match="git lfs pull"):
        ck.validate(str(d), "t1")


def test_base_model_mismatch_is_rejected(tmp_path):
    d = _copy_small(tmp_path)
    cfg = json.load(open(d / "config.json", encoding="utf-8"))
    cfg["model"] = "Qwen/Qwen2.5-3B"
    json.dump(cfg, open(d / "config.json", "w", encoding="utf-8"))
    with pytest.raises(ck.CheckpointError, match="adapter base"):
        ck.validate(str(d), "t1")


def test_sha256sums_cover_every_released_file():
    listed = set(ck.read_sums())
    on_disk = {os.path.relpath(os.path.join(r, f), ck.WEIGHTS).replace(os.sep, "/")
               for r, _, fs in os.walk(ck.WEIGHTS) for f in fs if f != "SHA256SUMS"}
    assert listed == on_disk


def test_mhqc_live_manifest_hashes_match():
    d = os.path.join(ck.WEIGHTS, "MHQc_live")
    man = json.load(open(os.path.join(d, "manifest.json"), encoding="utf-8"))
    assert len(man["features"]) == 65 and len(man["sha256"]) == 25
    assert all(ck.sha256(os.path.join(d, f)) == h for f, h in man["sha256"].items())


def test_outputs_never_go_into_frozen_dirs(tmp_path):
    frozen = os.path.join(ck.WEIGHTS, "t1_v4_run1")
    for bad in (frozen, os.path.join(frozen, "sub"), ck.WEIGHTS, os.path.join(ck.WEIGHTS, "x")):
        with pytest.raises(ck.CheckpointError):
            ck.check_out_dir(bad, frozen)
    ok = str(tmp_path / "out")
    assert ck.check_out_dir(ok, frozen) == ok
    assert ck.check_out_dir(os.path.join(ck.WEIGHTS + "_copy", "o"), frozen)  # prefix of the name is not inside
