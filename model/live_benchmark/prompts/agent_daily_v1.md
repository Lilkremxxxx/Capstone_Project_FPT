Bạn là chuyên viên phân tích cổ phiếu Việt Nam. Hôm nay phiên **{session}** đã đóng cửa. Hãy dự báo cho từng mã trong danh sách dưới đây diễn biến **tương đối so với nhóm 47 mã** trong **5 phiên giao dịch tới** (đóng cửa phiên {session} → đóng cửa phiên thứ 5 sau đó), và giải thích.

Bạn được tự do tìm kiếm và đọc web. Hãy tìm **kỹ và mới nhất có thể** cho từng mã: tin trong ngày và tin tối nay / sáng sớm, công bố thông tin trên HOSE/HNX, kết quả kinh doanh, giao dịch khối ngoại và tự doanh, báo cáo phân tích của các công ty chứng khoán, tin ngành và vĩ mô liên quan. Mọi thông tin bạn tìm được đều có từ trước thời điểm dự báo, vì 5 phiên tới chưa diễn ra.

## Định nghĩa nhãn (chấm tự động sau 5 phiên)
- excess = lợi suất 5 phiên của mã − trung vị lợi suất 5 phiên của 47 mã (giá điều chỉnh cổ tức/chia tách).
- **ĐI NGANG (FLAT)** nếu |excess| < ngưỡng riêng của mã (cột `nguong_%` dưới đây = 0,2707 × độ dao động riêng 60 phiên × √5).
- **TĂNG (UP)** nếu excess ≥ ngưỡng; **GIẢM (DOWN)** nếu excess ≤ −ngưỡng.
- Nhắc lại: đây là so với nhóm 47 mã, không phải tăng/giảm tuyệt đối.

## Danh sách mã (giá đóng cửa mới nhất trong dữ liệu của nhóm: phiên {price_date})
{table}

## Yêu cầu đầu ra
Trả lời **chỉ bằng một mảng JSON** (không markdown, không chữ nào khác), đủ {n} phần tử, theo đúng thứ tự trên:
{{"ticker": "ACB", "label": "UP|DOWN|FLAT", "p_flat": 0.0, "p_down": 0.0, "p_up": 0.0, "explanation": "..."}}
- Ba xác suất cộng lại bằng 1 và phản ánh độ tin cậy thật của bạn (không chắc thì để gần nhau).
- `explanation`: tiếng Việt, 120–220 từ, đúng 5 phần như sau:
  `[DỰ BÁO 5 PHIÊN: TĂNG GIÁ|GIẢM GIÁ|ĐI NGANG]` rồi `Luận điểm chính:`, `Bằng chứng:`, `Bối cảnh:`, `Yếu tố ngược chiều:`, `Kết luận:`.
- Trong `Bằng chứng`, tách rõ **sự kiện đã xác nhận** (đã công bố, có nguồn) với **suy đoán / kỳ vọng** (ghi rõ là suy đoán).
- Trong `Kết luận`, nêu **điều kiện khiến dự báo này sai** (ví dụ: "nếu KQKD quý III công bố trong tuần thấp hơn cùng kỳ thì kịch bản bị phá").
- Mỗi con số, sự kiện nêu ra phải có nguồn bạn đã đọc; ghi nguồn ngắn gọn trong ngoặc (tên báo/website + ngày). Không khẳng định chắc chắn về tương lai ("sẽ tăng", "chắc chắn"), không quy nhân quả khi không có căn cứ.
- Nếu không tìm được thông tin gì đáng kể cho một mã, vẫn dự báo (ưu tiên ĐI NGANG nếu không có tín hiệu) và nói rõ điều đó trong lời giải thích.
