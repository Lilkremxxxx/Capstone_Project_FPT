# Live benchmark: báo cáo tổng hợp (tự cập nhật mỗi đêm, lần cuối 17/11/2026 07:30)

Giao thức: `PROTOCOL.md`. Hệ: Gemini 3.8 Flash High qua agy, có web (`gemini`); mốc luôn ĐI NGANG (`naive_flat`); mốc động lượng 5 phiên (`naive_momentum`). Hệ của nhóm (`team`) sẽ được chạy bù sau.

- Số phiên đã niêm phong: **18** (2026-10-22 → 2026-11-16)
- Số phiên đã có kết quả (đủ 5 phiên sau): **13**. Dưới 40 phiên chỉ đọc mô tả (PROTOCOL.md mục 6).

## Từng phiên

| Phiên | Niêm phong lúc | Gemini: số mã hợp lệ / bắt đầu / thời gian | Gemini UP/DOWN/FLAT | Momentum UP/DOWN/FLAT | Độ chính xác (gemini / flat / momentum) |
|---|---|---|---|---|---|
| 2026-10-22 | 2026-10-27 09:37 | 47/47 / 23:02 / 6 phút | 17/14/16 | 16/19/12 | 0.38 / 0.32 / 0.23 |
| 2026-10-23 | 2026-10-27 09:37 | 0/47 / 07:30 / 0 phút | 0/0/0 | 18/18/11 | nan / 0.28 / 0.30 |
| 2026-10-26 | 2026-10-27 09:37 | 47/47 / 07:30 / 6 phút | 12/20/15 | 18/18/11 | 0.34 / 0.32 / 0.26 |
| 2026-10-27 | 2026-10-28 07:38 | 47/47 / 07:30 / 8 phút | 16/17/14 | 16/17/14 | 0.47 / 0.19 / 0.36 |
| 2026-10-28 | 2026-10-29 07:36 | 47/47 / 07:30 / 6 phút | 18/17/12 | 21/19/7 | 0.28 / 0.19 / 0.30 |
| 2026-10-29 | 2026-10-30 07:39 | 47/47 / 07:30 / 9 phút | 21/15/11 | 19/13/15 | 0.28 / 0.26 / 0.32 |
| 2026-10-30 | 2026-11-02 07:37 | 47/47 / 07:30 / 7 phút | 22/13/12 | 17/18/12 | 0.23 / 0.21 / 0.40 |
| 2026-11-02 | 2026-11-03 07:39 | 47/47 / 07:30 / 9 phút | 23/15/9 | 17/15/15 | 0.38 / 0.23 / 0.36 |
| 2026-11-03 | 2026-11-04 07:36 | 47/47 / 07:30 / 6 phút | 18/13/16 | 23/16/8 | 0.32 / 0.17 / 0.38 |
| 2026-11-04 | 2026-11-05 07:36 | 47/47 / 07:30 / 6 phút | 18/18/11 | 19/19/9 | 0.38 / 0.34 / 0.38 |
| 2026-11-05 | 2026-11-06 07:37 | 47/47 / 07:30 / 7 phút | 18/17/12 | 19/17/11 | 0.45 / 0.51 / 0.47 |
| 2026-11-06 | 2026-11-09 07:46 | 47/47 / 07:30 / 16 phút | 21/17/9 | 18/19/10 | 0.45 / 0.43 / 0.34 |
| 2026-11-09 | 2026-11-10 07:36 | 47/47 / 07:30 / 7 phút | 17/16/14 | 21/15/11 | 0.34 / 0.38 / 0.30 |
| 2026-11-10 | 2026-11-11 08:16 | 0/47 / 08:15 / 0 phút | 0/0/0 | 19/20/8 | chờ kết quả |
| 2026-11-11 | 2026-11-12 08:15 | 0/47 / 08:15 / 0 phút | 0/0/0 | 17/14/16 | chờ kết quả |
| 2026-11-12 | 2026-11-13 08:16 | 0/47 / 08:15 / 0 phút | 0/0/0 | 14/11/22 | chờ kết quả |
| 2026-11-13 | 2026-11-16 08:16 | 0/47 / 08:15 / 0 phút | 0/0/0 | 11/16/20 | chờ kết quả |
| 2026-11-16 | 2026-11-17 07:30 | 47/47 / 21:03 / 10 phút | 12/20/15 | 15/14/18 | chờ kết quả |

## Kết quả cộng dồn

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


## Ví dụ lời giải thích của Gemini, phiên 2026-11-16 (3 mã ngẫu nhiên)

**STB**: UP (p_up 0.45, p_down 0.22, p_flat 0.33)

> [DỰ BÁO 5 PHIÊN: TĂNG GIÁ] Luận điểm chính: STB thể hiện sức mạnh giá vượt trội so với thị trường chung, lực cung cạn kiệt ở vùng giá cao và được hỗ trợ bởi động thái tăng vốn cấp 2. Bằng chứng: Sự kiện đã xác nhận: HĐQT Sacombank thông qua hồ sơ chào bán trái phiếu ra công chúng ngày 12/11/2026 và phương án phát hành trái phiếu riêng lẻ tăng vốn cấp 2 ngày 13/11/2026 (sacombank.com.vn 13/11/2026). Phiên 16/11/2026, STB đóng cửa 71,200 đồng (+0.00%, chênh trung vị +0.78%), khối ngoại mua ròng +6.7 tỷ đồng, thanh khoản chỉ 0.88 triệu cp (dữ liệu nhóm). Kỳ vọng / suy đoán: Thanh khoản cạn kiệt cho thấy áp lực bán suy yếu, tạo tiền đề để phe mua đẩy giá bứt phá vùng 72,000 đồng khi tâm lý thị trường ổn định. Bối cảnh: LNTT 9 tháng đạt 5,893 tỷ đồng, đạt gần 73% kế hoạch năm; tổng tài sản vượt 1 triệu tỷ đồng (nguoiquansat.vn 31/10/2026). Yếu tố ngược chiều: Áp lực chốt lời tại vùng đỉnh 72,000 đồng có thể gia tăng nếu thị trường chung diễn biến xấu. Kết luận: STB có triển vọng tăng giá tương đối (excess >= 1.08%). Điều kiện khiến dự báo này sai: nếu lực bán gia tăng mạnh đẩy giá STB rơi thủng mốc 68,500 đồng.

**KDH**: DOWN (p_up 0.25, p_down 0.48, p_flat 0.27)

> [DỰ BÁO 5 PHIÊN: GIẢM GIÁ] Luận điểm chính: KDH có rủi ro cao suy giảm tương đối so với trung vị 47 mã (vượt ngưỡng âm -1,18%) do áp lực chốt lời mạnh và việc cổ đông lớn thoái vốn. Bằng chứng: Về sự kiện xác nhận, Dragon Capital bán 710.000 cp KDH ngày 12/11/2026, giảm tỷ lệ sở hữu xuống 4,99% và không còn là cổ đông lớn (tinnhanhchungkhoan.vn, 12/11/2026); BCTC quý III/2026 ghi nhận doanh thu thuần giảm 96,2% còn 41,4 tỷ đồng (khangdien.com.vn, 30/10/2026). Phiên 16/11/2026, KDH giảm 3,82%, chênh -3,04% so trung vị, đóng cửa thấp nhất ngày 15.100 đồng dù khối ngoại mua ròng 41,3 tỷ đồng (dữ liệu nhóm). Về suy đoán, áp lực chốt lời sau nhịp tăng từ 13.000 lên 15.900 đồng đang chiếm ưu thế. Bối cảnh: KDH quay đầu giảm mạnh và đánh mất hỗ trợ ngắn hạn 15.500 đồng (dữ liệu nhóm). Yếu tố ngược chiều: KDH tăng vốn 2.500 tỷ đồng vào công ty con Khang Phúc (cafef.vn, 12/11/2026). Kết luận: Dự báo KDH giảm giá tương đối. Kịch bản bị phá nếu dòng tiền bắt đáy mạnh kéo giá vượt qua ngưỡng 15.750 đồng.

**VJC**: FLAT (p_up 0.28, p_down 0.28, p_flat 0.44)

> [DỰ BÁO 5 PHIÊN: ĐI NGANG] Luận điểm chính: VJC nhiều khả năng biến động sát trung vị 47 mã với độ lệch tuyệt đối dưới 0,84% do đang trong giai đoạn tích lũy sau nhịp tăng chạm cản. Bằng chứng: Sự kiện đã xác nhận gồm phiên 16/11 giá giảm nhẹ 0,65% về 138.500 đồng, chênh trung vị +0,14%, thanh khoản giảm về 0,84 triệu cp và khối ngoại bán ròng 4,4 tỷ đồng (dữ liệu nhóm); BCTC quý 3/2026 công bố LNST hợp nhất 348 tỷ đồng, tăng 9% svck (mekongasean.vn, 31/10/2026), lũy kế 9 tháng đạt 1.721 tỷ đồng (cafef.vn, 02/11/2026); Vietjet được Forbes vinh danh Top 50 thương hiệu dẫn đầu (vnexpress.net, 12/11/2026). Suy đoán: áp lực cung quanh mốc 140.000 đồng khiến giá cần thêm thời gian hấp thụ. Bối cảnh: Cổ phiếu vừa có phiên bứt phá ngày 13/11 chạm ngưỡng 140.000 đồng rồi thu hẹp biên độ, thanh khoản hạ nhiệt nhanh. Yếu tố ngược chiều: Động lực bất ngờ từ đàm phán thương mại máy bay mới hoặc dòng tiền quốc tế kích hoạt đà vượt cản dứt khoát. Kết luận: Dự báo có thể sai nếu giá bứt phá dứt khoát qua 141.000 đồng đi kèm thanh khoản vượt 2 triệu cổ phiếu/phiên.

