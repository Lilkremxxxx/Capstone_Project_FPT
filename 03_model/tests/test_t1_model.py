"""T1 trên Qwen2 tí hon (không tải model): head 1 không thấy kịch bản/lời giải thích, vị trí DECISION đúng, padding không đổi kết quả."""
import os
import sys

import numpy as np
import pytest
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "t1"))
from model_t1 import GROUPS, N_SOFT, T1, make_batch  # noqa: E402

transformers = pytest.importorskip("transformers")
PAD = 0


@pytest.fixture(scope="module")
def model():
    torch.manual_seed(0)
    cfg = transformers.Qwen2Config(vocab_size=300, hidden_size=64, intermediate_size=128, num_hidden_layers=2,
                                   num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=256)
    m = T1(transformers.Qwen2ForCausalLM(cfg)).eval()
    return m


def _arrays(n):
    rng = np.random.default_rng(0)
    out = {"ohlcv": rng.normal(size=(n, 60, 5)).astype(np.float32), "ids": rng.integers(0, 8, size=(n, 2))}
    for g, w in GROUPS.items():
        out[g], out[f"{g}_mask"] = rng.normal(size=(n, w)).astype(np.float32), np.ones((n, w), np.float32)
    return out


def _enc(prefix, suffix):
    ids = prefix + [299] + suffix  # 299 đóng vai [DECISION]
    return {"ids": ids, "dec_pos": len(prefix), "tgt_start": len(prefix) + 1 + 2}


def _logits(model, enc, idx=None):
    idx = np.arange(len(enc)) if idx is None else np.asarray(idx)
    b = make_batch(enc, _arrays(4), idx, PAD, "cpu")
    with torch.no_grad():
        return model(b)[0]


def test_head1_ignores_everything_after_decision(model):
    a = _logits(model, [_enc([5, 6, 7, 8], [10, 11, 12, 13, 14])])
    b = _logits(model, [_enc([5, 6, 7, 8], [90, 91, 92])])  # kịch bản + lời giải thích khác hẳn
    c = _logits(model, [_enc([5, 6, 7, 8], [])])  # chỉ prefix (đường suy luận)
    assert torch.allclose(a, b, atol=1e-5) and torch.allclose(a, c, atol=1e-5)


def test_head1_reads_the_prefix(model):
    a = _logits(model, [_enc([5, 6, 7, 8], [])])
    b = _logits(model, [_enc([5, 6, 7, 9], [])])
    assert not torch.allclose(a, b, atol=1e-4)


def test_right_padding_does_not_change_logits(model):
    e1, e2 = _enc([5, 6, 7], [10, 11, 12]), _enc([1, 2, 3, 4, 5, 6, 7, 8, 9], [10, 11, 12, 13, 14, 15])
    enc = [e1, e2]
    alone = torch.cat([_logits(model, enc, [0]), _logits(model, enc, [1])])
    assert torch.allclose(alone, _logits(model, enc, [0, 1]), atol=1e-5)


def test_feat_token_shifts_decision_and_keeps_no_leak():
    torch.manual_seed(0)
    cfg = transformers.Qwen2Config(vocab_size=300, hidden_size=64, intermediate_size=128, num_hidden_layers=2,
                                   num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=256)
    m = T1(transformers.Qwen2ForCausalLM(cfg), feat=True).eval()
    assert m.num.n_soft == N_SOFT + 1 == 12
    arr = _arrays(4) | {"feat": np.random.default_rng(1).normal(size=(4, 15)).astype(np.float32)}

    def logits(enc):
        with torch.no_grad():
            return m(make_batch(enc, arr, np.arange(len(enc)), PAD, "cpu"))[0]

    a = logits([_enc([5, 6, 7, 8], [10, 11, 12, 13])])
    assert torch.allclose(a, logits([_enc([5, 6, 7, 8], [90, 91])]), atol=1e-5)  # không thấy phần sau DECISION
    arr["feat"] = arr["feat"] + 1.0
    assert not torch.allclose(a, logits([_enc([5, 6, 7, 8], [10, 11, 12, 13])]), atol=1e-4)  # token đặc trưng có tác dụng


def test_lm_loss_only_on_targets(model):
    enc = [_enc([5, 6, 7, 8], [10, 11, 12, 13, 14]), _enc([5, 6], [20, 21, 22])]
    b = make_batch(enc, _arrays(2), np.arange(2), PAD, "cpu", lm_weight=np.array([1.0, 0.0]))
    assert b["n_lm"] == 1 and set(b["tgt_b"].tolist()) == {0}
    assert b["tgt_ids"].tolist() == [12, 13, 14]  # bỏ 2 token kịch bản (10, 11)
    _, _, lm = model(b)
    assert torch.isfinite(lm)


def test_ticker_token_has_effect(model):
    enc = [_enc([5, 6, 7, 8], [])]
    arr = _arrays(1)
    with torch.no_grad():
        a = model(make_batch(enc, arr, np.arange(1), PAD, "cpu"))[0]
        arr["ids"] = arr["ids"] + 1
        assert not torch.allclose(a, model(make_batch(enc, arr, np.arange(1), PAD, "cpu"))[0], atol=1e-4)


def test_no_level_columns_reach_t1():
    """Cột mức/rò của v1 (close, volume, 4 macro mức) không được đọc. Đọc mã nguồn: import train_t1 sẽ kéo theo unsloth."""
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "t1", "train_t1.py"), encoding="utf-8").read()
    arr = src[src.index("ARR = "):src.index("TOK = ")]
    assert "tabular_feature_vector" not in arr and "macro_tabular" not in arr
