"""Prompt chung: kịch bản và lời giải thích nằm sau [DECISION]; LM chỉ học phần lời giải thích."""
import math

import pytest

from finstar_train import text

transformers = pytest.importorskip("transformers")


@pytest.fixture(scope="module")
def tok():
    try:
        return transformers.AutoTokenizer.from_pretrained("unsloth/Qwen2.5-1.5B", local_files_only=True)
    except OSError:
        pytest.skip("chưa có tokenizer Qwen2.5 trong cache")


def test_layout(tok):
    full, gen, bare, nan = text.encode(tok, ["Mã ACB."] * 4, ["TĂNG GIÁ", "TĂNG GIÁ", None, math.nan],
                                       ["Lời giải thích.", None, None, math.nan])
    dec = tok.convert_tokens_to_ids(text.DECISION)
    for e in (full, gen, bare, nan):
        assert e["ids"][e["dec_pos"]] == dec
    assert gen["ids"] == full["ids"][:len(gen["ids"])] and gen["tgt_start"] == len(gen["ids"])  # sinh: dừng sau kịch bản
    assert full["ids"][-1] == tok.eos_token_id and full["tgt_start"] == gen["tgt_start"]
    assert tok.decode(full["ids"][full["tgt_start"]:-1]) == "Lời giải thích."
    assert bare["ids"] == nan["ids"] == full["ids"][:full["dec_pos"] + 1]
