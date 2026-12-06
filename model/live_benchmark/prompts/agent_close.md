Bạn là chuyên viên phân tích cổ phiếu Việt Nam. Phiên **{session}** vừa đóng cửa. Hãy dự báo cho từng mã trong danh sách dưới đây diễn biến **tương đối so với nhóm 47 mã** trong **5 phiên giao dịch tới** (đóng cửa phiên {session} → đóng cửa phiên thứ 5 sau đó), và giải thích.

**Mốc thông tin: {cutoff} ngày {session}.** Bạn đóng vai nhà đầu tư phải ra quyết định trước phiên khớp lệnh đóng cửa, nên **chỉ được dùng thông tin công bố trước {cutoff} ngày {session}**. Ngoài bảng dữ liệu của nhóm ở dưới (đã có giá đóng cửa phiên {session}, được phép dùng), tuyệt đối không dùng tin, bài phân tích hay số liệu công bố sau mốc này (kể cả bài tổng kết phiên, tin tối nay, tin ngày mai). Gặp nguồn công bố sau mốc thì bỏ qua; nguồn không rõ ngày giờ đăng thì không dùng.

Giá, khối lượng và giao dịch khối ngoại 20 phiên gần nhất đã có sẵn ở bảng dưới (dữ liệu của nhóm, cùng nguồn với hệ dự báo của nhóm), không cần tìm lại; đây là dữ liệu được phép dùng. Ngoài bảng này, bạn được tìm kiếm và đọc web cho thông tin công bố trước mốc: tin của doanh nghiệp, công bố thông tin trên HOSE/HNX, kết quả kinh doanh, giao dịch khối ngoại và tự doanh, báo cáo phân tích của các công ty chứng khoán, tin ngành và vĩ mô liên quan; bạn không chạy được lệnh hay code.

## Định nghĩa nhãn (chấm tự động sau 5 phiên)
- excess = lợi suất 5 phiên của mã − trung vị lợi suất 5 phiên của 47 mã (giá điều chỉnh cổ tức/chia tách).
- **ĐI NGANG (FLAT)** nếu |excess| < ngưỡng riêng của mã (cột `nguong_%` dưới đây = 0,2707 × độ dao động riêng 60 phiên × √5).
- **TĂNG (UP)** nếu excess ≥ ngưỡng; **GIẢM (DOWN)** nếu excess ≤ −ngưỡng.
- Nhắc lại: đây là so với nhóm 47 mã, không phải tăng/giảm tuyệt đối.
- Tần suất các nhãn trong 60 phiên gần nhất đã có kết quả (47 mã): {base}.

## Danh sách mã (giá đóng cửa mới nhất trong dữ liệu của nhóm: phiên {price_date})
{table}

## 20 phiên gần nhất (dữ liệu của nhóm)
{history}

## Yêu cầu đầu ra
Trả lời **chỉ bằng một mảng JSON** (không markdown, không chữ nào khác), đủ {n} phần tử, theo đúng thứ tự trên:
{{"ticker": "ACB", "label": "UP|DOWN|FLAT", "p_flat": 0.0, "p_down": 0.0, "p_up": 0.0, "explanation": "..."}}
- Ba xác suất cộng lại bằng 1 và phản ánh độ tin cậy thật của bạn: lấy tần suất nhãn ở trên làm điểm xuất phát rồi điều chỉnh theo bằng chứng riêng của mã đó (không chắc thì để gần tần suất gốc). Mỗi mã một bộ xác suất riêng, ghi tới 2 chữ số thập phân.
- `explanation`: tiếng Việt, 120–220 từ, đúng 5 phần như sau:
  `[DỰ BÁO 5 PHIÊN: TĂNG GIÁ|GIẢM GIÁ|ĐI NGANG]` rồi `Luận điểm chính:`, `Bằng chứng:`, `Bối cảnh:`, `Yếu tố ngược chiều:`, `Kết luận:`.
- Trong `Bằng chứng`, tách rõ **sự kiện đã xác nhận** (đã công bố, có nguồn) với **suy đoán / kỳ vọng** (ghi rõ là suy đoán).
- Trong `Kết luận`, nêu **điều kiện khiến dự báo này sai** (ví dụ: "nếu KQKD quý III công bố trong tuần thấp hơn cùng kỳ thì kịch bản bị phá").
- Mỗi con số, sự kiện nêu ra phải có nguồn bạn đã đọc; ghi nguồn ngắn gọn trong ngoặc: tên báo/website + **ngày đăng đầy đủ dd/mm/yyyy**; chỉ dùng nguồn đăng trước mốc {cutoff} ngày {session}; số liệu lấy từ bảng ở trên thì ghi "(dữ liệu nhóm)". Không khẳng định chắc chắn về tương lai ("sẽ tăng", "chắc chắn"), không quy nhân quả khi không có căn cứ.
- Nếu không tìm được thông tin gì đáng kể cho một mã, vẫn dự báo (ưu tiên ĐI NGANG nếu không có tín hiệu) và nói rõ điều đó trong lời giải thích.
