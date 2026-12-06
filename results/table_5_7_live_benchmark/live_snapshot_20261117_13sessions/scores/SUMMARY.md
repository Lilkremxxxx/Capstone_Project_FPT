# Live benchmark: kết quả cộng dồn (cập nhật 17/11/2026 07:30)

Số phiên đã chấm: 13 (2026-10-22 → 2026-11-09). KTC 95%: bootstrap theo phiên.

Loại khỏi chấm: 2026-10-23 gemini (agy tự cập nhật giữa lúc chạy, 0/47 (quyết định 26/10)).
Loại khỏi chấm: 2026-11-10 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-11 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-12 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-13 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).

| Hệ | n | acc | MCC [KTC] | F1 macro | AUC UP/DOWN | log-loss |
|---|---|---|---|---|---|---|
| gemini | 564 | 0.358 | 0.030 [-0.035; 0.091] | 0.359 | 0.466 | 1.145 |
| naive_flat | 611 | 0.295 | 0.000 [0.000; 0.000] | 0.152 | 0.500 | 1.286 |
| naive_momentum | 611 | 0.339 | -0.001 [-0.055; 0.055] | 0.333 | 0.487 | 1.174 |
| team | 611 | 0.362 | 0.021 [-0.024; 0.065] | 0.328 | 0.510 | 1.099 |

Nhãn thật theo phiên: {datetime.date(2026, 10, 22): {'DOWN': 13, 'FLAT': 15, 'UP': 19}, datetime.date(2026, 10, 23): {'DOWN': 17, 'FLAT': 13, 'UP': 17}, datetime.date(2026, 10, 26): {'DOWN': 15, 'FLAT': 15, 'UP': 17}, datetime.date(2026, 10, 27): {'DOWN': 16, 'FLAT': 9, 'UP': 22}, datetime.date(2026, 10, 28): {'DOWN': 19, 'FLAT': 9, 'UP': 19}, datetime.date(2026, 10, 29): {'DOWN': 16, 'FLAT': 12, 'UP': 19}, datetime.date(2026, 10, 30): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 2): {'DOWN': 14, 'FLAT': 11, 'UP': 22}, datetime.date(2026, 11, 3): {'DOWN': 20, 'FLAT': 8, 'UP': 19}, datetime.date(2026, 11, 4): {'DOWN': 14, 'FLAT': 16, 'UP': 17}, datetime.date(2026, 11, 5): {'DOWN': 10, 'FLAT': 24, 'UP': 13}, datetime.date(2026, 11, 6): {'DOWN': 16, 'FLAT': 20, 'UP': 11}, datetime.date(2026, 11, 9): {'DOWN': 15, 'FLAT': 18, 'UP': 14}}

## Chênh lệch ghép cặp (kết quả chính; KTC 95% bootstrap theo phiên)

| Hệ − mốc | số phiên | Δ độ chính xác [KTC] | Δ log-loss [KTC] (âm = tốt hơn) |
|---|---|---|---|
| gemini − naive_flat | 12 | +0.062 [+0.016; +0.112] | -0.139 [-0.190; -0.086] |
| gemini − naive_momentum | 12 | +0.016 [-0.035; +0.062] | -0.028 [-0.063; +0.010] |
| naive_flat − naive_momentum | 13 | -0.044 [-0.100; +0.013] | +0.112 [+0.059; +0.163] |
| naive_momentum − naive_flat | 13 | +0.044 [-0.015; +0.103] | -0.112 [-0.166; -0.057] |
| team − naive_flat | 13 | +0.067 [-0.018; +0.147] | -0.187 [-0.255; -0.110] |
| team − naive_momentum | 13 | +0.023 [-0.039; +0.080] | -0.076 [-0.107; -0.040] |
| team − gemini | 12 | +0.007 [-0.064; +0.080] | -0.050 [-0.092; -0.010] |

_Mới 13 phiên (< 40): chỉ đọc mô tả, chưa kết luận (PROTOCOL.md mục 6)._
