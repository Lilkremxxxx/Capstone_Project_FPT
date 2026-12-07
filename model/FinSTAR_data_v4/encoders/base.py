"""Shared interface of the numeric encoders ("projectors"), WORK_SPLIT_V2.md §2.

Every encoder maps a batch of numbers to K vectors of size d:
    tokens = encoder(batch)            # [B, K, d]  -> soft tokens for the LLM (main model)
    pooled = AttentionPool(d)(tokens)  # [B, d]     -> direct prediction (bake-off, two-branch model)
A batch is a dict of tensors:
    ohlcv       [B, 60, 5]  log(open/high/low/close / close_t), log volume ratio (from the train table)
    tab, tab_mask [B, 6]    tabular_safe_vector / tabular_safe_mask (train table v2 / v3)
    <g>, <g>_mask [B, w_g]  g in tech, trade, esg, media, bctc, macro, cal (token_features_v2 / v3)
Sequence encoders only differ in how they read `ohlcv`; the non-sequence groups always go through GroupTokens, so the
bake-off compares sequence models on the same tabular context.
To add a model: subclass SeqEncoder, implement forward_seq(ohlcv) -> [B, K_seq, d], register it in encoders/__init__.py.
"""
import torch
from torch import nn

GROUPS = ["tab", "tech", "trade", "esg", "media", "bctc", "macro", "cal"]


class GroupTokens(nn.Module):
    """One token per numeric group: Linear(concat(values, mask)) -> d."""

    def __init__(self, widths, d):
        super().__init__()
        group_proj = {}
        for g, w in widths.items():
            group_proj[g] = nn.Sequential(nn.Linear(2 * w, d), nn.GELU(), nn.Linear(d, d))
        self.proj = nn.ModuleDict(group_proj)

    def forward(self, batch):
        group_tokens = []
        for g in self.proj:
            values_and_mask = torch.cat([batch[g], batch[f"{g}_mask"].float()], -1)
            group_tokens.append(self.proj[g](values_and_mask))
        return torch.stack(group_tokens, 1)


class AttentionPool(nn.Module):
    """Learned-query attention over tokens -> one vector."""

    def __init__(self, d):
        super().__init__()
        q_init = torch.randn(d) / d ** 0.5
        self.q = nn.Parameter(q_init)
        self.norm = nn.LayerNorm(d)

    def forward(self, tokens):
        w = torch.softmax(tokens @ self.q / tokens.shape[-1] ** 0.5, 1)
        weighted = w.unsqueeze(-1) * tokens
        pooled = weighted.sum(1)
        return self.norm(pooled)


class SeqEncoder(nn.Module):
    """Base class: sequence tokens from ohlcv + one token per numeric group."""

    def __init__(self, widths, d=128, use_groups=True):
        super().__init__()
        self.d = d
        self.groups = GroupTokens(widths, d) if use_groups else None

    def forward_seq(self, ohlcv):  # [B, 60, 5] -> [B, K_seq, d]
        raise NotImplementedError

    def forward(self, batch):
        parts = [self.forward_seq(batch["ohlcv"])]
        if self.groups is not None:
            parts.append(self.groups(batch))
        return torch.cat([p for p in parts if p is not None and p.shape[1]], 1)


def chunk_mean(x, k):
    """[B, T, d] -> [B, k, d] by averaging k equal time chunks (T divisible by k)."""
    b, t, d = x.shape
    return x.reshape(b, k, t // k, d).mean(2)
