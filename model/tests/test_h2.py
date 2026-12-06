import os
import sys

import numpy as np
import pytest

pytest.importorskip("torch")  # LLM requirements (requirements-head2.txt); skipped on a CPU-only install
pytest.importorskip("transformers")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "h2"))
import train_h2  # noqa: E402


def test_collate_masks_prompt_and_padding():
    enc = [{"ids": [5, 6, 7, 8, 9], "dec_pos": 1, "tgt_start": 3}, {"ids": [5, 6, 7], "dec_pos": 1, "tgt_start": 2}]
    ids, att, lab = train_h2.collate(enc, [0, 1], pad=0, device="cpu")
    assert ids.tolist() == [[5, 6, 7, 8, 9], [5, 6, 7, 0, 0]]
    assert att.tolist() == [[1, 1, 1, 1, 1], [1, 1, 1, 0, 0]]
    assert lab.tolist() == [[-100, -100, -100, 8, 9], [-100, -100, 7, -100, -100]]  # chỉ lời giải thích + eos tính loss


def test_length_batches_covers_every_sample_once():
    enc = [{"ids": [0] * n} for n in np.random.default_rng(1).integers(5, 50, 103)]
    b = train_h2.length_batches(enc, 8, np.random.default_rng(0))
    assert sorted(np.concatenate(b).tolist()) == list(range(103))
