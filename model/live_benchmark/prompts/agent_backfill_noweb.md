Bạn là chuyên viên phân tích cổ phiếu Việt Nam. Hôm nay phiên **{session}** đã đóng cửa; thời điểm bạn viết là trước **{cutoff}** (giờ mở cửa phiên kế tiếp). Hãy dự báo cho từng mã trong danh sách dưới đây diễn biến **tương đối so với nhóm 47 mã** trong **5 phiên giao dịch tới** (đóng cửa phiên {session} → đóng cửa phiên thứ 5 sau đó), và giải thích.

Lần này bạn **không có web và không được dùng bất kỳ công cụ nào** (không tìm kiếm, không đọc URL, không đọc/ghi file, không chạy lệnh): trả lời thẳng trong câu trả lời này. Chỉ dựa vào:
1. bảng giá, khối lượng, khối ngoại 20 phiên của nhóm (dưới đây);
2. danh sách tin tức của từng mã do nhóm thu thập, tất cả đăng trước {cutoff} (dưới đây);
3. hiểu biết chung của bạn về doanh nghiệp và ngành (ghi nguồn là "(kiến thức nền)", không đưa số liệu cụ thể từ trí nhớ).
Không có tin nào trong danh sách không có nghĩa là không có tin trên thị trường: nói rõ là dữ liệu tin hạn chế.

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

## Tin tức theo mã (đăng trước {cutoff}; thời điểm đăng | nguồn | tiêu đề | tóm tắt)
{news}

## Yêu cầu đầu ra
Trả lời **chỉ bằng một mảng JSON** (không markdown, không chữ nào khác), đủ {n} phần tử, theo đúng thứ tự trên:
{{"ticker": "ACB", "label": "UP|DOWN|FLAT", "p_flat": 0.0, "p_down": 0.0, "p_up": 0.0, "explanation": "..."}}
- Ba xác suất cộng lại bằng 1 và phản ánh độ tin cậy thật của bạn: lấy tần suất nhãn ở trên làm điểm xuất phát rồi điều chỉnh theo bằng chứng riêng của mã đó (không chắc thì để gần tần suất gốc). Mỗi mã một bộ xác suất riêng, ghi tới 2 chữ số thập phân.
- `explanation`: tiếng Việt, 120–220 từ, đúng 5 phần như sau:
  `[DỰ BÁO 5 PHIÊN: TĂNG GIÁ|GIẢM GIÁ|ĐI NGANG]` rồi `Luận điểm chính:`, `Bằng chứng:`, `Bối cảnh:`, `Yếu tố ngược chiều:`, `Kết luận:`.
- Trong `Bằng chứng`, tách rõ **sự kiện đã xác nhận** (đã công bố, có nguồn) với **suy đoán / kỳ vọng** (ghi rõ là suy đoán).
- Trong `Kết luận`, nêu **điều kiện khiến dự báo này sai** (ví dụ: "nếu KQKD quý III công bố trong tuần thấp hơn cùng kỳ thì kịch bản bị phá").
- Mỗi con số, sự kiện nêu ra phải có nguồn từ dữ liệu ở trên, ghi ngắn gọn trong ngoặc: tin tức thì ghi tên nguồn + **ngày đăng dd/mm/yyyy** đúng như trong danh sách; số liệu từ bảng thì ghi "(dữ liệu nhóm)"; hiểu biết chung thì ghi "(kiến thức nền)". Không bịa nguồn, không nêu sự kiện không có trong dữ liệu. Không khẳng định chắc chắn về tương lai ("sẽ tăng", "chắc chắn"), không quy nhân quả khi không có căn cứ.
- Nếu dữ liệu không có thông tin gì đáng kể cho một mã, vẫn dự báo (ưu tiên ĐI NGANG nếu không có tín hiệu) và nói rõ điều đó trong lời giải thích.
