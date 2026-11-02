# Live benchmark: kết quả cộng dồn (cập nhật 02/11/2026 07:37)

Số phiên đã chấm: 2 (2026-10-22 → 2026-10-23). KTC 95%: bootstrap theo phiên.

Loại khỏi chấm: 2026-10-23 gemini (agy tự cập nhật giữa lúc chạy, 0/47 (quyết định 26/10)).

| Hệ | n | acc | MCC [KTC] | F1 macro | AUC UP/DOWN | log-loss |
|---|---|---|---|---|---|---|
| gemini | 47 | 0.383 | 0.069 [0.069; 0.069] | 0.382 | 0.512 | 1.137 |
| naive_flat | 94 | 0.298 | 0.000 [0.000; 0.000] | 0.153 | 0.500 | 1.282 |
| naive_momentum | 94 | 0.266 | -0.108 [-0.147; -0.067] | 0.277 | 0.295 | 1.213 |
| team | 94 | 0.372 | 0.052 [-0.002; 0.107] | 0.291 | 0.552 | 1.105 |

Nhãn thật theo phiên: {datetime.date(2026, 10, 22): {'DOWN': 13, 'FLAT': 15, 'UP': 19}, datetime.date(2026, 10, 23): {'DOWN': 17, 'FLAT': 13, 'UP': 17}}

## Chênh lệch ghép cặp (kết quả chính; KTC 95% bootstrap theo phiên)

| Hệ − mốc | số phiên | Δ độ chính xác [KTC] | Δ log-loss [KTC] (âm = tốt hơn) |
|---|---|---|---|
| gemini − naive_flat | 1 | +0.064 [+0.064; +0.064] | -0.122 [-0.122; -0.122] |
| gemini − naive_momentum | 1 | +0.149 [+0.149; +0.149] | -0.101 [-0.101; -0.101] |
| naive_flat − naive_momentum | 2 | +0.032 [-0.021; +0.085] | +0.069 [+0.021; +0.117] |
| naive_momentum − naive_flat | 2 | -0.032 [-0.085; +0.021] | -0.069 [-0.117; -0.021] |
| team − naive_flat | 2 | +0.074 [+0.043; +0.106] | -0.177 [-0.181; -0.173] |
| team − naive_momentum | 2 | +0.106 [+0.021; +0.191] | -0.108 [-0.160; -0.056] |
| team − gemini | 1 | +0.043 [+0.043; +0.043] | -0.059 [-0.059; -0.059] |

_Mới 2 phiên (< 40): chỉ đọc mô tả, chưa kết luận (PROTOCOL.md mục 6)._
