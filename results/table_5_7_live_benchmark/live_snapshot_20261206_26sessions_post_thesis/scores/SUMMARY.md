# Live benchmark: kết quả cộng dồn (cập nhật 06/12/2026 12:19)

Số phiên đã chấm: 26 (2026-10-22 → 2026-11-27). KTC 95%: bootstrap theo phiên.

Loại khỏi chấm: 2026-10-23 gemini (agy tự cập nhật giữa lúc chạy, 0/47 (quyết định 26/10)).
Loại khỏi chấm: 2026-11-10 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-11 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-12 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-13 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).

| Hệ | n | acc | MCC [KTC] | F1 macro | AUC UP/DOWN | log-loss |
|---|---|---|---|---|---|---|
| gemini | 564 | 0.358 | 0.030 [-0.035; 0.091] | 0.359 | 0.466 | 1.145 |
| gemini_close | 423 | 0.312 | -0.025 [-0.071; 0.017] | 0.311 | 0.477 | 1.148 |
| naive_flat | 1222 | 0.286 | 0.000 [0.000; 0.000] | 0.148 | 0.500 | 1.295 |
| naive_momentum | 1222 | 0.327 | -0.016 [-0.057; 0.025] | 0.322 | 0.496 | 1.191 |
| team | 1175 | 0.323 | -0.047 [-0.098; 0.004] | 0.281 | 0.450 | 1.105 |

Nhãn thật theo phiên: {datetime.date(2026, 10, 22): {'DOWN': 13, 'FLAT': 15, 'UP': 19}, datetime.date(2026, 10, 23): {'DOWN': 17, 'FLAT': 13, 'UP': 17}, datetime.date(2026, 10, 26): {'DOWN': 15, 'FLAT': 15, 'UP': 17}, datetime.date(2026, 10, 27): {'DOWN': 16, 'FLAT': 9, 'UP': 22}, datetime.date(2026, 10, 28): {'DOWN': 19, 'FLAT': 9, 'UP': 19}, datetime.date(2026, 10, 29): {'DOWN': 16, 'FLAT': 12, 'UP': 19}, datetime.date(2026, 10, 30): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 2): {'DOWN': 14, 'FLAT': 11, 'UP': 22}, datetime.date(2026, 11, 3): {'DOWN': 20, 'FLAT': 8, 'UP': 19}, datetime.date(2026, 11, 4): {'DOWN': 14, 'FLAT': 16, 'UP': 17}, datetime.date(2026, 11, 5): {'DOWN': 10, 'FLAT': 24, 'UP': 13}, datetime.date(2026, 11, 6): {'DOWN': 16, 'FLAT': 20, 'UP': 11}, datetime.date(2026, 11, 9): {'DOWN': 15, 'FLAT': 18, 'UP': 14}, datetime.date(2026, 11, 10): {'DOWN': 19, 'FLAT': 16, 'UP': 12}, datetime.date(2026, 11, 11): {'DOWN': 21, 'FLAT': 7, 'UP': 19}, datetime.date(2026, 11, 12): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 13): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 16): {'DOWN': 15, 'FLAT': 16, 'UP': 16}, datetime.date(2026, 11, 17): {'DOWN': 16, 'FLAT': 11, 'UP': 20}, datetime.date(2026, 11, 18): {'DOWN': 18, 'FLAT': 17, 'UP': 12}, datetime.date(2026, 11, 19): {'DOWN': 15, 'FLAT': 17, 'UP': 15}, datetime.date(2026, 11, 20): {'DOWN': 19, 'FLAT': 14, 'UP': 14}, datetime.date(2026, 11, 23): {'DOWN': 17, 'FLAT': 14, 'UP': 16}, datetime.date(2026, 11, 25): {'DOWN': 19, 'FLAT': 14, 'UP': 14}, datetime.date(2026, 11, 26): {'DOWN': 18, 'FLAT': 10, 'UP': 19}, datetime.date(2026, 11, 27): {'DOWN': 15, 'FLAT': 14, 'UP': 18}}

## Chênh lệch ghép cặp (kết quả chính; KTC 95% bootstrap theo phiên)

| Hệ − mốc | số phiên | Δ độ chính xác [KTC] | Δ log-loss [KTC] (âm = tốt hơn) |
|---|---|---|---|
| gemini − naive_flat | 12 | +0.062 [+0.016; +0.115] | -0.139 [-0.193; -0.085] |
| gemini − naive_momentum | 12 | +0.016 [-0.035; +0.062] | -0.028 [-0.062; +0.009] |
| gemini_close − naive_flat | 9 | +0.012 [-0.021; +0.045] | -0.131 [-0.161; -0.102] |
| gemini_close − naive_momentum | 9 | +0.014 [-0.028; +0.059] | -0.067 [-0.094; -0.039] |
| naive_flat − naive_momentum | 26 | -0.041 [-0.083; -0.001] | +0.104 [+0.070; +0.141] |
| naive_momentum − naive_flat | 26 | +0.041 [+0.001; +0.085] | -0.104 [-0.142; -0.070] |
| team − naive_flat | 25 | +0.034 [-0.024; +0.090] | -0.187 [-0.230; -0.141] |
| team − naive_momentum | 25 | -0.010 [-0.054; +0.034] | -0.080 [-0.104; -0.054] |
| team − gemini | 12 | +0.007 [-0.064; +0.078] | -0.050 [-0.090; -0.010] |
| team − gemini_close | 8 | -0.059 [-0.130; +0.003] | -0.013 [-0.044; +0.019] |

_Mới 26 phiên (< 40): chỉ đọc mô tả, chưa kết luận (PROTOCOL.md mục 6)._
