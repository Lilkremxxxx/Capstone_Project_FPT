# Live benchmark: kết quả cộng dồn (cập nhật 26/11/2026 07:30)

Số phiên đã chấm: 19 (2026-10-22 → 2026-11-17). KTC 95%: bootstrap theo phiên.

Loại khỏi chấm: 2026-10-23 gemini (agy tự cập nhật giữa lúc chạy, 0/47 (quyết định 26/10)).
Loại khỏi chấm: 2026-11-10 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-11 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-12 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).
Loại khỏi chấm: 2026-11-13 gemini (danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)).

| Hệ | n | acc | MCC [KTC] | F1 macro | AUC UP/DOWN | log-loss |
|---|---|---|---|---|---|---|
| gemini | 564 | 0.358 | 0.030 [-0.035; 0.091] | 0.359 | 0.466 | 1.145 |
| gemini_close | 94 | 0.309 | -0.040 [-0.051; -0.040] | 0.301 | 0.581 | 1.148 |
| naive_flat | 893 | 0.280 | 0.000 [0.000; 0.000] | 0.146 | 0.500 | 1.302 |
| naive_momentum | 893 | 0.343 | 0.007 [-0.037; 0.052] | 0.337 | 0.517 | 1.180 |
| team | 893 | 0.349 | -0.009 [-0.058; 0.041] | 0.308 | 0.481 | 1.098 |

Nhãn thật theo phiên: {datetime.date(2026, 10, 22): {'DOWN': 13, 'FLAT': 15, 'UP': 19}, datetime.date(2026, 10, 23): {'DOWN': 17, 'FLAT': 13, 'UP': 17}, datetime.date(2026, 10, 26): {'DOWN': 15, 'FLAT': 15, 'UP': 17}, datetime.date(2026, 10, 27): {'DOWN': 16, 'FLAT': 9, 'UP': 22}, datetime.date(2026, 10, 28): {'DOWN': 19, 'FLAT': 9, 'UP': 19}, datetime.date(2026, 10, 29): {'DOWN': 16, 'FLAT': 12, 'UP': 19}, datetime.date(2026, 10, 30): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 2): {'DOWN': 14, 'FLAT': 11, 'UP': 22}, datetime.date(2026, 11, 3): {'DOWN': 20, 'FLAT': 8, 'UP': 19}, datetime.date(2026, 11, 4): {'DOWN': 14, 'FLAT': 16, 'UP': 17}, datetime.date(2026, 11, 5): {'DOWN': 10, 'FLAT': 24, 'UP': 13}, datetime.date(2026, 11, 6): {'DOWN': 16, 'FLAT': 20, 'UP': 11}, datetime.date(2026, 11, 9): {'DOWN': 15, 'FLAT': 18, 'UP': 14}, datetime.date(2026, 11, 10): {'DOWN': 19, 'FLAT': 16, 'UP': 12}, datetime.date(2026, 11, 11): {'DOWN': 21, 'FLAT': 7, 'UP': 19}, datetime.date(2026, 11, 12): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 13): {'DOWN': 19, 'FLAT': 10, 'UP': 18}, datetime.date(2026, 11, 16): {'DOWN': 15, 'FLAT': 16, 'UP': 16}, datetime.date(2026, 11, 17): {'DOWN': 16, 'FLAT': 11, 'UP': 20}}

## Chênh lệch ghép cặp (kết quả chính; KTC 95% bootstrap theo phiên)

| Hệ − mốc | số phiên | Δ độ chính xác [KTC] | Δ log-loss [KTC] (âm = tốt hơn) |
|---|---|---|---|
| gemini − naive_flat | 12 | +0.062 [+0.014; +0.115] | -0.139 [-0.196; -0.086] |
| gemini − naive_momentum | 12 | +0.016 [-0.034; +0.064] | -0.028 [-0.065; +0.009] |
| gemini_close − naive_flat | 2 | +0.021 [-0.043; +0.085] | -0.146 [-0.186; -0.106] |
| gemini_close − naive_momentum | 2 | -0.032 [-0.043; -0.021] | -0.053 [-0.095; -0.011] |
| naive_flat − naive_momentum | 19 | -0.063 [-0.115; -0.010] | +0.122 [+0.075; +0.168] |
| naive_momentum − naive_flat | 19 | +0.063 [+0.010; +0.113] | -0.122 [-0.167; -0.076] |
| team − naive_flat | 19 | +0.069 [+0.006; +0.132] | -0.204 [-0.255; -0.150] |
| team − naive_momentum | 19 | +0.007 [-0.039; +0.050] | -0.082 [-0.106; -0.053] |
| team − gemini | 12 | +0.007 [-0.066; +0.082] | -0.050 [-0.092; -0.010] |
| team − gemini_close | 2 | +0.011 [-0.043; +0.064] | -0.036 [-0.054; -0.019] |

_Mới 19 phiên (< 40): chỉ đọc mô tả, chưa kết luận (PROTOCOL.md mục 6)._
