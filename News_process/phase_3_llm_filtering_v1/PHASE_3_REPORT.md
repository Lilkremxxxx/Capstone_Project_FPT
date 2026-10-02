# BÁO CÁO THỰC NGHIỆM PHASE 3: THỬ NGHIỆM PIPELINE LỌC & TÓM TẮT BAN ĐẦU (FORMAT A)

## 1. Đặt Vấn Đề & Mục Tiêu Thiết Kế Ban Đầu
Trong 78.006 bài báo thu thập được từ Phase 1 và 2, có một tỷ lệ rất lớn là tin tức thứ cấp:
* Bản tin tổng hợp thị trường chung phiên sáng/chiều liệt kê hàng loạt cổ phiếu nhưng không phân tích sâu doanh nghiệp.
* Bản tin quảng bá dịch vụ ngân hàng số, sản phẩm bán lẻ, giải thưởng thương hiệu.
* Tin nhận định phái sinh và xu hướng VN-Index.
* **Mục tiêu Phase 3:** Sử dụng mô hình ngôn ngữ lớn (Gemini 2.5 Flash / DeepSeek) để thực hiện tác vụ kép:
  1. Phân loại bài viết có tác động trực tiếp đến giá cổ phiếu hay không (`is_useful = true / false`).
  2. Nếu hữu ích, tóm tắt sự kiện trọng tâm để giảm chiều không gian văn bản.

---

## 2. Thiết Kế Ban Đầu: Triết Lý Format A ("Reject thì Không Tóm Tắt")

Để tối ưu hóa chi phí API và rút ngắn thời gian xử lý, nhóm nghiên cứu ban đầu áp dụng nguyên tắc:
* **Nếu `is_useful == True`:** Trả về nhãn ngành (`category`) và đoạn tóm tắt tiếng Việt ngắn gọn 2–3 câu (`summary`).
* **Nếu `is_useful == False`:** Nêu rõ lý do loại bỏ (`rejection_reason`), và **để trống trường tóm tắt (`summary = ""`)**.

```json
{
  "is_useful": false,
  "category": "thi_truong_chung",
  "rejection_reason": "Bản tin diễn biến thị trường phái sinh, không có sự kiện kinh doanh cốt lõi của mã.",
  "summary": ""
}
```

---

## 3. Những Khiếm Khuyết Kiến Trúc Nghiêm Trọng Phát Hiện Qua Thực Nghiệm

Sau khi chạy thử nghiệm trên hàng nghìn bài báo, chúng tôi đã phát hiện ra 3 lỗ hổng chí mạng của kiến trúc Format A:

### 1. Hiện Tượng "False Rejection" (Loại Bỏ Sai Sót)
* Đánh giá của LLM trong một lần suy luận (single-pass prompt) có tính chủ quan. Nhiều bài báo vĩ mô hoặc ngành (ví dụ: *Quyết định nới room tín dụng của NHNN*, *Quy hoạch điện VIII*, *Giá quặng sắt thế giới giảm sâu*) có tác động mang tính sống còn đến cổ phiếu ngân hàng và Hòa Phát (HPG), nhưng thường bị mô hình phân loại nhầm thành `is_useful = false` (vì bài viết không nhắc riêng một mình doanh nghiệp đó).
* Nếu để `summary = ""`, chúng ta đã **xóa sạch toàn bộ nội dung** của bài viết khỏi hạ tầng phân tích!

### 2. Mất Mát Thông Tin Vĩnh Viễn (Irreversible Information Loss)
* Toàn bộ kho dữ liệu bị phân mảnh thành 2 nhóm: ~60% có tóm tắt và ~40% hoàn toàn trống trơn.
* Các tầng downstream sau này (như phân cụm sự kiện thị trường, đo lường tâm lý vĩ mô toàn cảnh) không thể nào khôi phục lại ngữ cảnh của 40% bài báo này, trừ khi phải tốn toàn bộ thời gian và chi phí để gọi lại API từ đầu.

### 3. Đơn Ngữ & Phi Cấu Trúc Số Liệu
* Bản tóm tắt tiếng Việt tự do không bóc tách được các con số tài chính quan trọng (doanh thu bao nhiêu tỷ, tăng trưởng bao nhiêu %, cổ tức mấy nghìn đồng).
* Toàn bộ tóm tắt chỉ có tiếng Việt khiến chúng ta **bị trói buộc hoàn toàn**, không thể khai thác được các mô hình NLP tài chính hàng đầu thế giới vốn được huấn luyện bằng tiếng Anh (FinBERT, DeBERTa-v3).

---

## 4. Thử Nghiệm Tối Ưu Hóa Kỹ Thuật: Từ Single-Item (1 bài/request) Đến Micro-Batching (4 bài/request)

Trong quá trình triển khai thực tế trên 23 Gemini API keys, nhóm nghiên cứu đã tiến hành benchmark tối ưu hóa cơ chế gửi dữ liệu:

### 1. Thử nghiệm ban đầu: Single-Article Request (Batch = 1)
* Ban đầu, mỗi lượt gọi API chỉ gửi duy nhất 1 bài báo.
* **Hạn chế:**
  * Lãng phí số lượt gọi API (Requests Per Day - RPD): Với hạn mức 1.500 requests/key/ngày của Google AI Studio Free Tier, một key chỉ xử lý được tối đa 1.500 bài/ngày.
  * Tốc độ thông lượng thấp: Do độ trễ bắt tay mạng (HTTP handshake) và thời gian xếp hàng của từng request, hệ sinh thái 23 keys chỉ đạt tốc độ **~25 bài/phút**.
  * Dễ chạm trần tần suất tức thời (15 RPM / key), gây ra nhiều lỗi HTTP 429 tạm thời.

### 2. Thử nghiệm & Benchmark Nâng Batch Lên 4 Bài (Micro-Batching Prompting)
Chúng tôi đã thử nghiệm gộp nhiều bài báo vào trong một câu prompt duy nhất và yêu cầu LLM trả về mảng JSON các bản tóm tắt tương ứng:

| Kích Thước Batch | Tốc Độ Hệ Thống | Mức Độ Tiêu Thụ Request | Độ Ổn Định Định Dạng JSON | Khả Năng Giữ Ngữ Cảnh | Đánh Giá |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **Batch = 1 bài** | ~25 bài/phút | Tốn 100% quota (1 req/bài) | 100% | Tốt | Quá chậm, nhanh hết quota ngày |
| **Batch = 2 bài** | ~50 bài/phút | Tiết kiệm 50% quota | 100% | Tốt | Tốc độ cải thiện nhưng chưa tối ưu |
| **Batch = 4 bài** | **~85 bài/phút** | **Tiết kiệm 75% quota** | **99.8% chuẩn JSON** | **Tuyệt đối chính xác** | **ĐIỂM CÂN BẰNG VÀNG (SWEET SPOT)** |
| **Batch = 8 bài** | ~90 bài/phút | Tiết kiệm 87.5% quota | 94.2% (Đôi khi thiếu phần tử) | Latency kéo dài > 12s | Rủi ro lỗi cấu trúc JSON cao |

### 3. Vì Sao Batch = 4 Là Điểm Cân Bằng Hoàn Hảo?
* **Không sợ tràn Context Window:** Mô hình Gemini 2.5 Flash có cửa sổ ngữ cảnh khổng lồ lên tới **1.000.000 tokens**. Bốn bài báo tài chính gộp lại chỉ chiếm khoảng **3.500 – 4.500 tokens (chưa tới 0.5% dung lượng)**, mô hình xử lý cực kỳ nhẹ nhàng, không gặp bất kỳ hiện tượng mất tập trung hay cắt cụt ngữ cảnh nào.
* **Tận dụng khả năng xử lý song song trong prompt (In-Context Parallel Reasoning):** Mô hình đọc và phân tích đồng thời 4 bài báo, trích xuất cấu trúc độc lập cho từng bài mà không bị lẫn lộn thực thể hay số liệu tài chính giữa các bài.
* **Tăng vọt công suất xử lý:** 
  $$\text{1 request API} \implies \text{Xử lý được 4 bài báo cùng lúc!}$$
  Nhờ đó, một key có hạn mức 1.500 requests/ngày có thể tóm tắt tới **6.000 bài báo/ngày**!

---

## 5. Quyết Định Kiến Trúc Tiếp Theo
Những phát hiện thực nghiệm trên đã định hình 2 quyết định lớn của dự án:
1. Về mặt kỹ thuật truyền tải: **Chuẩn hóa cơ chế Micro-Batching 4 bài/request** cho toàn bộ các worker gọi API.
2. Về mặt logic dữ liệu: **Xóa bỏ triết lý "Reject thì không tóm tắt"**, chuyển sang **Format B Toàn Diện** bắt buộc tóm tắt cả bài reject và chuẩn hóa song ngữ (Phase 5).

---
*Tệp mẫu dữ liệu Format A:* [`sample_format_a_output.json`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_3_llm_filtering_v1/sample_format_a_output.json)  
*Mã nguồn Prompt V1:* [`prompt_format_a.py`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_3_llm_filtering_v1/prompt_format_a.py)
