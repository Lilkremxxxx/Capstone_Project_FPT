"""Numeric encoders registry. `build("patchtst", widths, d=128)` -> encoder; see base.py for the interface."""
from functools import partial

from .base import GROUPS, AttentionPool, GroupTokens, SeqEncoder, chunk_mean  # noqa: F401
from .seq_models import ITransformer, LinearPatch, NoSeq, PatchTST, RNN, TCN

REGISTRY = {
    "groups_only": NoSeq,
    "linear_patch": LinearPatch,
    "lstm": partial(RNN, cell="lstm"),
    "gru": partial(RNN, cell="gru"),
    "tcn": TCN,
    "patchtst": PatchTST,
    "itransformer": ITransformer,
}


def build(name, widths, **kw):
    if name not in REGISTRY:
        raise KeyError(f"unknown encoder {name!r}; known: {sorted(REGISTRY)}")
    return REGISTRY[name](widths, **kw)
