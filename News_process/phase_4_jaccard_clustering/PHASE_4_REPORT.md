# BÁO CÁO THỰC NGHIỆM PHASE 4: ĐỀ XUẤT PHÂN CỤM SỰ KIỆN & ĐẶC TRƯNG TRUYỀN THÔNG (JACCARD BASELINE)

## 1. Mục Tiêu & Cơ Sở Lý Thuyết Tài Chính Định Lượng
Khi đưa tin tức vào mô hình học máy tài chính, có 2 thách thức lớn:
1. **Hiện tượng Trùng Lặp & Overfitting (Media Syndication):** Khi một doanh nghiệp ra tin lớn (ví dụ: công bố cổ tức hoặc lợi nhuận đột biến), hàng loạt trang báo đồng loạt đưa tin. Nếu nạp tất cả các bài viết này vào mô hình, mạng nơ-ron sẽ bị **học vẹt (overfit)** vào các sự kiện có độ phủ truyền thông cao.
2. **Khai Thác Tín Hiệu Chú Ý Truyền Thông (Media Attention Dynamics):** Độ "nóng" của một sự kiện (số lượng bài báo cùng nói về nó, độ đa dạng nguồn tin đưa tin, thời gian lan truyền tin tức) chính là một biến định lượng mạnh mẽ phản ánh tâm lý thị trường (Investor Attention).

### Kiến Trúc Two-Stream Feature Engineering
Hệ thống được thiết kế theo mô hình 2 luồng:
* **Stream 1 (Semantic Alpha):** Gom toàn bộ các bài viết trùng lặp thành một cụm sự kiện (`cluster_id`), sau đó bầu chọn đúng **1 bài báo đại diện duy nhất (`is_representative = true`)** dựa trên trọng số nguồn tin (`tinnhanhchungkhoan` > `vietstock` > `cafef`) và độ đầy đủ của nội dung.
* **Stream 2 (Media Dynamics):** Trích xuất các biến số cấp độ cụm:
  * `cluster_size`: Số bài báo trong cụm.
  * `log_cluster_size`: $\ln(1 + \text{cluster\_size})$ để chuẩn hóa phân phối lệch phải.
  * `cluster_source_diversity`: Số lượng trang báo độc lập cùng đưa tin.
  * `cluster_time_span_h`: Khoảng cách thời gian từ bài báo đầu tiên đến bài cuối cùng trong cụm.
  * `media_burst_flag`: Cờ cảnh báo sự kiện bùng nổ truyền thông.
  * `is_pre_market`: Tin tức ra ngoài giờ giao dịch (trước 09:00 hoặc sau 15:00).

---

## 2. Thiết Kế Cửa Sổ Phiên Giao Dịch (Trading-Day Window)

Tin tức tài chính không thể gom cụm theo ngày lịch thông thường (00:00 - 23:59), vì thị trường chứng khoán Việt Nam đóng cửa khớp lệnh lúc 15:00. Chúng tôi đã thiết kế thuật toán ánh xạ phiên giao dịch:
* **Ngày thường (Thứ 2 – Thứ 5):**
  * Tin từ `00:00 -> 15:00` ngày $T$ $\implies$ Ảnh hưởng phiên giao dịch ngày $T$.
  * Tin sau `15:00` ngày $T$ $\implies$ Đẩy sang ảnh hưởng phiên ngày $T+1$.
* **Cuối tuần (Thứ 6 sau 15h, Thứ 7, Chủ Nhật, Thứ 2 trước 9h):**
  * Toàn bộ tin tức trong khung giờ này được **nén chung vào phiên ATO sáng Thứ Hai**.

---

## 3. Thực Nghiệm Thuật Toán Jaccard Lexical & Thất Bại Nghiêm Trọng

Nhóm nghiên cứu ban đầu áp dụng thuật toán so khớp từ vựng:
* Tạo tập hợp 5-gram ký tự (Character 5-grams).
* Gom cụm nếu: $\text{Jaccard(Tiêu đề)} \ge 0.70$ HOẶC $(\text{Jaccard(Tiêu đề)} \ge 0.50 \text{ VÀ } \text{Jaccard(Đoạn đầu)} \ge 0.60)$.

### Kết quả thống kê trên 78.006 bài báo:
* Tổng số cụm tạo thành: **75.432 cụm**
* **Cụm đơn lẻ (chỉ có đúng 1 bài báo):** **72.942 cụm (chiếm 96.7%)!**
* Cụm đa bài ($\ge 2$ bài báo): Chỉ có **2.490 cụm (chiếm 3.3%)!**

### Phân tích nguyên nhân gốc rễ (Root Cause):
* Thuật toán Jaccard hoàn toàn **"mù" về mặt ngữ nghĩa (Lexical Mismatch)**.
* Các tòa soạn báo chí cạnh tranh câu view nên luôn giật tít khác nhau cho cùng một sự kiện:
  * *Tin Nhanh Chứng Khoán:* "ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn"
  * *Vietstock:* "ACB muốn chi tối đa 10,000 tỷ đồng mua lại trước hạn trái phiếu"
* Khi tính Jaccard 5-gram ký tự, điểm tương đồng chỉ đạt **0.2865**, rớt sâu dưới ngưỡng $0.50$. Hậu quả là thuật toán coi đây là **2 sự kiện hoàn toàn tách biệt**!

---

## 4. Bài Học Rút Ra & Bước Đi Tiếp Theo
1. Thiết kế **Cửa sổ giao dịch (Trading-Day Window)** và **Kiến trúc Two-Stream** là cực kỳ chuẩn xác và giữ nguyên giá trị cốt lõi.
2. Tuy nhiên, **phương pháp gom cụm bằng Jaccard từ vựng đã hoàn toàn phá sản**. Chúng ta bắt buộc phải chuyển sang **Mô hình Semantic Vector (SBERT / Bi-Encoder / FinBERT)**.
3. Nhưng để các mô hình Semantic hoạt động hiệu quả với độ trễ thấp và không bị cắt cụt nội dung, chúng ta cần một bản tóm tắt sạch, chuẩn hóa — dẫn tới bước ngoặt ở Phase 5.

---
*Tệp thống kê cụm:* [`clustering_stats.json`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_4_jaccard_clustering/clustering_stats.json)  
*Mã nguồn phân cụm Jaccard:* [`cluster_jaccard_engine.py`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_4_jaccard_clustering/cluster_jaccard_engine.py)
