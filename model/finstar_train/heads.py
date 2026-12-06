"""Head 1 dùng chung (T1, T3a, T4): 3 lớp FLAT/DOWN/UP + hồi quy excess_return_5d."""
import json

import torch
import torch.nn as nn
import torch.nn.functional as F

from finstar_train import data

# độ lệch chuẩn excess (điểm %) dùng để co giãn mục tiêu hồi quy. v4: tính chỉ trên train (manifest);
# bảng cũ không có thì giữ 4,59 (tính trên toàn bộ dữ liệu, kể cả test)
EXCESS_SCALE = json.load(open(data.MANIFEST, encoding="utf-8")).get("labels", {}).get("excess_scale_train", 4.59)


class Head1(nn.Module):
    def __init__(self, d_in, d_hidden=256, dropout=0.1):
        super().__init__()
        self.net = nn.Sequential(nn.LayerNorm(d_in), nn.Linear(d_in, d_hidden), nn.GELU(), nn.Dropout(dropout),
                                 nn.Linear(d_hidden, 4))

    def forward(self, h):
        o = self.net(h)
        return o[:, :3], o[:, 3]  # logits 3 lớp, excess / EXCESS_SCALE


def class_weights(y, n_classes=3):
    """Trọng số nghịch tần suất, trung bình bằng 1."""
    cnt = torch.bincount(torch.as_tensor(y), minlength=n_classes).float()
    return cnt.sum() / (n_classes * cnt)


def head1_loss(logits, reg, y, excess, cls_w, lam):
    ce = F.cross_entropy(logits.float(), y, weight=cls_w)
    hub = F.huber_loss(reg.float(), excess / EXCESS_SCALE, delta=1.0)
    return ce + lam * hub, ce, hub
