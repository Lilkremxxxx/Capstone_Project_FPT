"""Sequence encoders for the OHLCV window [B, 60, 5]. Small on purpose (they must fit a 4 GB GPU and train in
minutes); each returns K_seq tokens of size d. Hyper-parameters are constructor arguments."""
import torch
from torch import nn

from .base import SeqEncoder, chunk_mean

T, C = 60, 5  # window length, channels


class NoSeq(SeqEncoder):
    """Only the numeric groups (no OHLCV sequence): tells how much the sequence models add."""

    def forward_seq(self, ohlcv):
        return ohlcv.new_zeros(ohlcv.shape[0], 0, self.d)


class LinearPatch(SeqEncoder):
    """Projector of the original main-model design: 6 patches x 10 sessions, Linear(50 -> d) + position."""

    def __init__(self, widths, d=128, patch=10, **kw):
        super().__init__(widths, d, **kw)
        self.patch = patch
        self.proj = nn.Linear(patch * C, d)
        self.pos = nn.Parameter(torch.zeros(T // patch, d))

    def forward_seq(self, ohlcv):
        b = ohlcv.shape[0]
        patches = ohlcv.reshape(b, T // self.patch, self.patch * C)
        return self.proj(patches) + self.pos


class RNN(SeqEncoder):
    """LSTM or GRU over the 60 sessions; tokens = means of the outputs over 6 time chunks."""

    def __init__(self, widths, d=128, cell="lstm", layers=2, dropout=0.1, k=6, **kw):
        super().__init__(widths, d, **kw)
        rnn = nn.LSTM if cell == "lstm" else nn.GRU
        self.rnn = rnn(C, d, num_layers=layers, batch_first=True, dropout=dropout)
        self.k = k

    def forward_seq(self, ohlcv):
        out, _ = self.rnn(ohlcv)
        return chunk_mean(out, self.k)


class TCN(SeqEncoder):
    """Causal dilated 1-D convolutions (dilations 1, 2, 4, 8); tokens = means over 6 time chunks."""

    def __init__(self, widths, d=128, levels=4, kernel=3, dropout=0.1, k=6, **kw):
        super().__init__(widths, d, **kw)
        self.inp = nn.Conv1d(C, d, 1)
        self.blocks = nn.ModuleList()
        for i in range(levels):
            dil = 2 ** i
            self.blocks.append(nn.ModuleDict({
                "conv": nn.Conv1d(d, d, kernel, dilation=dil, padding=(kernel - 1) * dil),
                "norm": nn.BatchNorm1d(d), "drop": nn.Dropout(dropout)}))
        self.k = k

    def forward_seq(self, ohlcv):
        x = self.inp(ohlcv.transpose(1, 2))  # [B, d, T]
        for blk in self.blocks:
            y = blk["conv"](x)[..., :x.shape[-1]]  # cut the right padding -> causal
            y_norm = blk["norm"](y)
            y_act = torch.relu(y_norm)
            x = x + blk["drop"](y_act)
        return chunk_mean(x.transpose(1, 2), self.k)


class PatchTST(SeqEncoder):
    """Channel-independent PatchTST: each channel cut into 6 patches of 10, shared patch embedding + Transformer;
    then the 5 channel outputs of each patch are merged -> 6 tokens."""

    def __init__(self, widths, d=128, patch=10, layers=2, heads=4, dropout=0.1, **kw):
        super().__init__(widths, d, **kw)
        self.patch, self.n = patch, T // patch
        self.embed = nn.Linear(patch, d)
        self.pos = nn.Parameter(torch.zeros(self.n, d))
        layer = nn.TransformerEncoderLayer(d, heads, 2 * d, dropout, batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, layers)
        self.merge = nn.Linear(C * d, d)

    def forward_seq(self, ohlcv):
        b = ohlcv.shape[0]
        x = ohlcv.transpose(1, 2).reshape(b * C, self.n, self.patch)   # [B*C, n, patch]
        x = self.embed(x) + self.pos                                    # [B*C, n, d]
        x = self.enc(x)
        x = x.reshape(b, C, self.n, self.d).permute(0, 2, 1, 3).reshape(b, self.n, C * self.d)
        return self.merge(x)


class ITransformer(SeqEncoder):
    """iTransformer: each channel's whole 60-session series is one token (Linear(60 -> d)); attention runs across
    channels and the numeric-group tokens together."""

    def __init__(self, widths, d=128, layers=2, heads=4, dropout=0.1, **kw):
        super().__init__(widths, d, **kw)
        self.embed = nn.Linear(T, d)
        self.chan = nn.Parameter(torch.zeros(C, d))
        layer = nn.TransformerEncoderLayer(d, heads, 2 * d, dropout, batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, layers)

    def forward_seq(self, ohlcv):
        channels = ohlcv.transpose(1, 2)  # [B, 5, 60]
        return self.embed(channels) + self.chan  # [B, 5, d]; mixed in forward()

    def forward(self, batch):
        return self.enc(super().forward(batch))
