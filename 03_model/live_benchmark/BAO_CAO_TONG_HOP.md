# Live benchmark: báo cáo tổng hợp (tự cập nhật mỗi đêm, lần cuối 02/11/2026 08:00)

Giao thức: `PROTOCOL.md`. Hệ: Gemini 3.8 Flash High qua agy, có web (`gemini`); mốc luôn ĐI NGANG (`naive_flat`); mốc động lượng 5 phiên (`naive_momentum`). Hệ của nhóm (`team`) sẽ được chạy bù sau.

- Số phiên đã niêm phong: **7** (2026-10-22 → 2026-10-30)
- Số phiên đã có kết quả (đủ 5 phiên sau): **2**. Dưới 40 phiên chỉ đọc mô tả (PROTOCOL.md mục 6).

## Từng phiên

| Phiên | Niêm phong lúc | Gemini: số mã hợp lệ / bắt đầu / thời gian | Gemini UP/DOWN/FLAT | Momentum UP/DOWN/FLAT | Độ chính xác (gemini / flat / momentum) |
|---|---|---|---|---|---|
| 2026-10-22 | 2026-10-27 09:37 | 47/47 / 23:02 / 6 phút | 17/14/16 | 16/19/12 | 0.38 / 0.32 / 0.23 |
| 2026-10-23 | 2026-10-27 09:37 | 0/47 / 07:30 / 0 phút | 0/0/0 | 18/18/11 | nan / 0.28 / 0.30 |
| 2026-10-26 | 2026-10-27 09:37 | 47/47 / 07:30 / 6 phút | 12/20/15 | 18/18/11 | chờ kết quả |
| 2026-10-27 | 2026-10-28 07:38 | 47/47 / 07:30 / 8 phút | 16/17/14 | 16/17/14 | chờ kết quả |
| 2026-10-28 | 2026-10-29 07:36 | 47/47 / 07:30 / 6 phút | 18/17/12 | 21/19/7 | chờ kết quả |
| 2026-10-29 | 2026-10-30 07:39 | 47/47 / 07:30 / 9 phút | 21/15/11 | 19/13/15 | chờ kết quả |
| 2026-10-30 | 2026-11-02 07:37 | 47/47 / 07:30 / 7 phút | 22/13/12 | 17/18/12 | chờ kết quả |

## Kết quả cộng dồn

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


## Ví dụ lời giải thích của Gemini, phiên 2026-10-30 (3 mã ngẫu nhiên)

**MSN**: UP (p_up 0.44, p_down 0.28, p_flat 0.28)

> [DỰ BÁO 5 PHIÊN: TĂNG GIÁ] Luận điểm chính: MSN có khả năng bật tăng tương đối so với nhóm 47 mã khi lùi về vùng hỗ trợ cứng 70.000 đồng/cp sau nhịp điều chỉnh ngắn hạn, được hỗ trợ bởi kết quả kinh doanh quý 3 đột biến. Bằng chứng: Sự kiện đã xác nhận gồm lợi nhuận sau thuế cổ đông công ty mẹ quý 3/2026 đạt 3.671 tỷ đồng, gấp 3 lần cùng kỳ và lũy kế 9 tháng chính thức vượt kế hoạch năm (masangroup.com 20/10/2026); khối ngoại từng mua ròng quyết liệt hơn 590 tỷ đồng từ 21/10 đến 28/10 trước khi bán ròng nhẹ 12,9 tỷ đồng ngày 30/10 (dữ liệu nhóm). Kỳ vọng/suy đoán: ngưỡng 70.000 đồng/cp từng là bệ đỡ vững chắc giữa tháng 10 và dòng tiền lớn sẽ kích hoạt lực cầu bắt đáy. Bối cảnh: Thị trường chung phiên 30/10 ghi nhận 253 mã giảm trên HOSE, áp lực chốt lời lan rộng nhóm vốn hóa lớn (vietnamplus.vn 30/10/2026). Yếu tố ngược chiều: Áp lực cơ cấu danh mục của khối ngoại nếu bán ròng tiếp diễn. Kết luận: Dự báo sẽ không chuẩn xác nếu cổ phiếu đánh mất mốc hỗ trợ tâm lý 70.000 đồng/cp với thanh khoản bán tháo đột biến.

**VNM**: UP (p_up 0.50, p_down 0.20, p_flat 0.30)

> [DỰ BÁO 5 PHIÊN: TĂNG GIÁ] Luận điểm chính: VNM có triển vọng diễn biến tích cực hơn nhóm 47 mã (excess ≥ 0,68%) nhờ kết quả kinh doanh quý III khởi sắc và thông tin tạm ứng cổ tức tiền mặt cao. Bằng chứng: Sự kiện đã xác nhận: BCTC quý III/2026 công bố ngày 30/10/2026 ghi nhận doanh thu 18.465 tỷ đồng (+8,7% YoY), LNST 2.964 tỷ đồng (+17% YoY), lũy kế 9 tháng đạt 8.605 tỷ đồng (Vietstock ngày 30/10/2026). Doanh nghiệp thông qua tạm ứng cổ tức tiền mặt đợt 1/2026 tỷ lệ 25% (2.500 đồng/cp) chi trả ngày 26/11/2026 (Người Quan Sát ngày 30/10/2026). Phiên 30/10/2026, VNM giảm 1,39% về 56.900 đồng/cp, khối ngoại bán ròng 30,7 tỷ đồng (dữ liệu nhóm). Suy đoán / kỳ vọng: Dòng tiền giá trị có thể tích lũy tại vùng hỗ trợ. Bối cảnh: Phiên 30/10/2026, VN-Index giảm 13,99 điểm, khối ngoại bán ròng hơn 635 tỷ đồng trên HOSE (Báo Tin Tức ngày 30/10/2026). Yếu tố ngược chiều: Khối ngoại bán ròng kéo dài có thể tiếp tục gây áp lực cung. Kết luận: Kịch bản tăng bị sai nếu khối ngoại bán tháo khiến VNM thủng 56.500 đồng/cp.

**SHB**: UP (p_up 0.50, p_down 0.20, p_flat 0.30)

> [DỰ BÁO 5 PHIÊN: TĂNG GIÁ] Luận điểm chính: Kết quả kinh doanh quý 3/2026 tăng trưởng đột biến cùng dòng vốn ngoại mua ròng sẽ là động lực giúp SHB tăng giá vượt trội so với nhóm 47 mã. Bằng chứng: Sự kiện đã xác nhận: BCTC quý 3/2026 công bố ngày 31/10/2026 ghi nhận LNTT đạt 5.166 tỷ đồng, tăng 57,1% so với cùng kỳ (nguoiquansat.vn 31/10/2026); hai Phó Tổng Giám đốc đăng ký mua vào 4 triệu cổ phiếu từ 15/10 đến 12/11/2026 (vietnamfinance.vn 10/10/2026); khối ngoại mua ròng 12,3 tỷ đồng phiên 30/10 và 43,5 tỷ đồng phiên 29/10 (dữ liệu nhóm). Suy đoán: Việc hoàn tất thoái vốn SHBFinance dự kiến ghi nhận lợi nhuận trong quý 4 sẽ tiếp tục thúc đẩy kỳ vọng của nhà đầu tư. Bối cảnh: Nhóm cổ phiếu ngân hàng phân hóa mạnh trong phiên điều chỉnh của VN-Index ngày 30/10 (nhandan.vn 30/10/2026). Yếu tố ngược chiều: Áp lực nguồn cung chốt lời tiềm ẩn quanh vùng giá 10.800–11.000 đồng sau nhịp bắt đáy lịch sử ngày 09/10 (dữ liệu nhóm). Kết luận: Dự báo tăng giá sẽ sai nếu áp lực điều chỉnh toàn ngành ngân hàng lan rộng đẩy giá SHB rơi xuống dưới mốc hỗ trợ 10.400 đồng.

