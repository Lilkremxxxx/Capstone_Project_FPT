"""T1 FinSTAR: 11 soft token số (data v2) + Qwen2.5 (LoRA) đọc fact sheet; head 1 tại [DECISION], head 2 = LM trên lời giải thích.

Không import unsloth ở đây để test chạy được với model Qwen2 tí hon; train_t1.py import unsloth trước.
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint

from finstar_train.heads import Head1

# Mỗi nhóm số v2 -> 1 soft token (giá trị + mask). Cùng nhóm đặc trưng với LightGBM v2, bỏ esg/media/bctc (không có tín hiệu head 1)
GROUPS = {"tab": 6, "macro": 23, "tech": 22, "trade": 6}  # tabular_safe + token_features_v2
N_TICKER, N_SECTOR = 49, 8  # token_spec.json vocab
N_SOFT = 6 + len(GROUPS) + 1  # 6 patch OHLCV (10 phiên × 5) + các nhóm + 1 token mã/ngành; +1 nếu có token đặc trưng
N_FEAT = 15  # features.ohlcv_features
LM_CHUNK = 1024 #Số target token tối đa được xử lý trong 1 chunk


class NumEncoder(nn.Module):
    def __init__(self, hidden, emb_std, d=512, feat=False):
        super().__init__()

        def mlp(i):
            return nn.Sequential(nn.Linear(i, d), nn.GELU(), nn.Linear(d, hidden))

        self.patch = mlp(50)
        group_mlps = {}
        for g, w in GROUPS.items():
            group_mlps[g] = mlp(2 * w)
        self.groups = nn.ModuleDict(group_mlps)
        self.ticker, self.sector = nn.Embedding(N_TICKER, d), nn.Embedding(N_SECTOR, d)
        self.ids = nn.Sequential(nn.GELU(), nn.Linear(d, hidden))
        # BatchNorm: chuẩn hoá đặc trưng bằng thống kê của train, lưu sẵn trong heads.pt (running mean/var)
        self.feat = nn.Sequential(nn.BatchNorm1d(N_FEAT), mlp(N_FEAT)) if feat else None
        self.n_soft = N_SOFT + bool(feat)
        self.pos = nn.Parameter(torch.zeros(self.n_soft, hidden))
        self.norm = nn.LayerNorm(hidden)
        self.emb_std = emb_std  # đưa soft token về cùng thang với embedding chữ của Qwen

    def forward(self, b):
        """b: dict có ohlcv [B, 60, 5], <g> và <g>_mask cho mỗi nhóm, ids [B, 2] (ticker, sector), feat nếu có."""
        B = b["ohlcv"].shape[0]
        parts = [self.patch(b["ohlcv"].reshape(B, 6, 50))]
        for g, m in self.groups.items():
            values_and_mask = torch.cat([b[g], b[f"{g}_mask"]], -1)
            group_token = m(values_and_mask)
            parts.append(group_token[:, None])

        ticker_emb = self.ticker(b["ids"][:, 0])
        sector_emb = self.sector(b["ids"][:, 1])
        id_token = self.ids(ticker_emb + sector_emb)
        parts.append(id_token[:, None])

        if self.feat is not None:
            feat_token = self.feat(b["feat"])
            parts.append(feat_token[:, None])

        x = torch.cat(parts, 1)
        x = self.norm(x + self.pos)
        return x * self.emb_std


class T1(nn.Module):
    def __init__(self, lm, feat=False):
        super().__init__()
        base = lm.get_base_model() if hasattr(lm, "get_base_model") else lm
        self.lm = lm
        self.backbone, self.lm_head = base.model, base.lm_head
        emb = lm.get_input_embeddings()
        H = emb.weight.shape[1]
        self.num = NumEncoder(H, float(emb.weight.detach().float().std()), feat=feat)
        self.head = Head1(H)

    def forward(self, b, with_lm=True):
        emb = self.lm.get_input_embeddings()(b["input_ids"])
        soft = self.num(b).to(emb.dtype)
        x = torch.cat([soft, emb], 1)
        B, S = x.shape[0], self.num.n_soft
        attn = torch.cat([torch.ones(B, S, dtype=b["attention_mask"].dtype, device=x.device), b["attention_mask"]], 1)
        h = self.backbone(inputs_embeds=x, attention_mask=attn).last_hidden_state
        logits, reg = self.head(h[torch.arange(B, device=x.device), b["dec_pos"] + S].float())
        lm = None
        if with_lm and b["tgt_ids"].numel():
            hs = h[b["tgt_b"], b["tgt_pos"] + S - 1]  # hidden tại t dự đoán token t+1
            chunk_losses = []
            for i in range(0, len(hs), LM_CHUNK):
                chunk_loss = checkpoint(self._ce, hs[i:i + LM_CHUNK], b["tgt_ids"][i:i + LM_CHUNK], use_reentrant=False)
                chunk_losses.append(chunk_loss)
            tok_loss = torch.cat(chunk_losses)
            lm = (tok_loss * b["tgt_w"]).sum() / b["n_lm"]
        return logits, reg, lm

    def _ce(self, hs, ids):
        return F.cross_entropy(self.lm_head(hs).float(), ids, reduction="none")


def make_batch(enc, arrays, idx, pad_id, device, lm_weight=None, max_len=1056):
    """enc: list kết quả text.encode; arrays: dict các mảng numpy theo dòng; lm_weight: trọng số LM theo mẫu (0 = bỏ)."""
    rows = [enc[i] for i in idx]
    lengths = []
    for r in rows:
        lengths.append(len(r["ids"]))
    L = min(max(lengths), max_len)
    ids = np.full((len(rows), L), pad_id, dtype=np.int64)
    att = np.zeros((len(rows), L), dtype=np.int64)
    tb, tp, tt, tw = [], [], [], []
    n_lm = 0
    for j, (i, r) in enumerate(zip(idx, rows)):
        s = r["ids"][:L]
        ids[j, :len(s)], att[j, :len(s)] = s, 1
        w = 1.0 if lm_weight is None else float(lm_weight[i])
        pos = np.arange(r["tgt_start"], len(s))
        if w > 0 and len(pos):
            n_lm += 1
            tb.append(np.full(len(pos), j))
            tp.append(pos)
            tt.append(np.asarray(s)[pos])
            tw.append(np.full(len(pos), w / len(pos)))
    cat = (lambda xs, dt: torch.as_tensor(np.concatenate(xs) if xs else np.zeros(0), dtype=dt, device=device))
    b = {"input_ids": torch.as_tensor(ids, device=device), "attention_mask": torch.as_tensor(att, device=device),
         "dec_pos": torch.as_tensor([r["dec_pos"] for r in rows], device=device),
         "tgt_b": cat(tb, torch.long), "tgt_pos": cat(tp, torch.long), "tgt_ids": cat(tt, torch.long),
         "tgt_w": cat(tw, torch.float32), "n_lm": max(n_lm, 1)}
    for k, v in arrays.items():
        b[k] = torch.as_tensor(v[idx], device=device)
    return b
