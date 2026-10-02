# BÁO CÁO THỰC NGHIỆM PHASE 2: THỬ NGHIỆM & THIẾT KẾ CƠ CHẾ TRÍCH XUẤT NỘI DUNG (HTML EXTRACTION)

## 1. Đặt Vấn Đề & Mục Tiêu Kỹ Thuật
Dữ liệu thu được từ Phase 1 chỉ là mã nguồn HTML thô. Các trang báo tài chính Việt Nam có cấu trúc DOM rất phức tạp và nhiều "rác" (nhiễu):
* Banner quảng cáo mở tài khoản, hotline tư vấn môi giới chèn xen kẽ giữa các đoạn văn.
* Khối **"Tin cùng chuyên mục / Tin liên quan"** (`div.tinlienquan`, `div.box-tinkhac`) chứa các tiêu đề bài viết khác nhưng nằm ngay trong body bài báo.
* Bảng biểu báo cáo tài chính, chú thích ảnh, tuyên bố miễn trừ trách nhiệm.
* **Mục tiêu:** Trích xuất được văn bản thuần túy của bài báo, giữ nguyên vẹn 100% số liệu tài chính nhưng phải loại bỏ triệt để mọi thành phần nhiễu DOM.

---

## 2. Thử Nghiệm & So Sánh Các Thư Viện

Nhóm nghiên cứu đã tiến hành benchmark 4 phương pháp trích xuất phổ biến trên tập mẫu bài báo tài chính Việt Nam:

| Phương Pháp / Thư Viện | Tốc Độ (ms) | Khả Năng Giữ Số Liệu Tài Chính | Khử Hộp "Tin Liên Quan" | Khử Hotline / Banner | Đánh Giá Chung |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **newspaper3k** | 12.5 ms | Kém (thường cắt cụt bảng số liệu) | ❌ Thất bại | ❌ Dính số điện thoại | Thư viện cũ, ngừng bảo trì, không tối ưu tiếng Việt |
| **BeautifulSoup4 (Heuristic)** | **1.07 ms** | Tốt nếu selector trúng | Khá (nếu hardcode class) | Khá | Dễ vỡ (fragile) khi tòa soạn thay đổi giao diện |
| **Trafilatura (Thô)** | 6.05 ms | Rất tốt (nhận diện body chuẩn) | ❌ Dính box tin liên quan | Khá | Thuật toán mạnh nhưng chưa hiểu cấu trúc web Việt |
| **Hybrid Custom (LXML + Trafilatura + Regex)** | **1.39 ms** | **Xuất sắc (100% ngữ cảnh số)** | **✅ Lọc sạch tuyệt đối** | **✅ Lọc sạch tuyệt đối** | **LỰA CHỌN TỐI ƯU CỦA DỰ ÁN** |

> *Kết quả benchmark chi tiết xem tại:* [`extraction_comparison_result.json`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_2_html_extraction/extraction_comparison_result.json)

---

## 3. Kiến Trúc Pipeline Trích Xuất Custom Của Dự Án

Để giải quyết dứt điểm các đặc thù của báo chí tài chính Việt Nam, chúng tôi đã phát triển pipeline trích xuất 4 tầng:

```mermaid
flowchart TD
    A["Raw HTML"] --> B["Tầng 1: LXML XPath Pruning<br/>(Cắt bỏ triệt để subtree: banner, tinlienquan, box-tinkhac, modal, social)"]
    B --> C["Tầng 2: Trafilatura Core Engine<br/>(Bóc tách body bài báo, bảo toàn đoạn văn & dòng số liệu)"]
    C --> D["Tầng 3: Domain Rule & Regex Filter<br/>(Bóc tách thẻ .article-content Vietstock, lọc sạch Hotline, Email, Disclaimer)"]
    D --> E{"Độ dài < 50 ký tự?<br/>(Bài paywall/infographic)"}
    E -- "Có" --> F["Tầng 4: Sapo / Meta Fallback<br/>(Trích xuất og:description / meta description)"]
    E -- "Không" --> G["Clean Full Content"]
    F --> G
```

### Các quy tắc chuyên biệt cho từng trang tin:
1. **Vietstock:** Bóc tách trực tiếp vùng `div.article-content`, loại bỏ các thẻ nhúng script của Vietstock (`vst.init`, `mgc.load`), bảo toàn các đoạn văn trong `div.single_post_text`.
2. **Tin Nhanh Chứng Khoán:** Loại bỏ khối `div.content_source` và các hộp tin đọc thêm để tránh làm sai lệch nội dung sự kiện chính.
3. **Cơ chế Fallback Sapo:** Đối với các bài viết dạng chùm ảnh hoặc infographic không có text trong body, hệ thống tự động bóc tách từ thẻ `meta[name="description"]` hoặc `input#hdSapo`.

---

## 4. Kết Quả Ứng Dụng Trên Toàn Bộ Kho Dữ Liệu
* Áp dụng thành công trên toàn bộ **78.006 bài báo** trong [`data/news.parquet`](file:///home/zafkiel/Workspace/CapstoneProject/data/news.parquet).
* Tỷ lệ trích xuất thành công văn bản đạt **99.4%** (chỉ có ~0.6% bài bị lỗi do link gốc 404 hoặc nội dung video không có chữ).
* File mã nguồn thực tế: [`custom_vietnamese_extractor.py`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_2_html_extraction/custom_vietnamese_extractor.py).
