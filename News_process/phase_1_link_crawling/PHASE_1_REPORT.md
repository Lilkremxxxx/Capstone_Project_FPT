# BÁO CÁO THỰC NGHIỆM PHASE 1: THU THẬP LIÊN KẾT BÁO CHÍ (LINK CRAWLING)

## 1. Mục Tiêu & Phạm Vi (Scope)
* **Mục tiêu:** Xây dựng hệ thống thu thập tự động toàn bộ đường dẫn (URLs) và siêu dữ liệu (metadata: tiêu đề, ngày đăng, mã cổ phiếu) cho rổ danh mục gồm **48 mã cổ phiếu trọng điểm** của thị trường chứng khoán Việt Nam (được định nghĩa trong [`stocks_universe.json`](file:///home/zafkiel/Workspace/CapstoneProject/stocks_universe.json)).
* **Phạm vi thời gian ban đầu:** Đặt mục tiêu bao phủ lịch sử từ **2016 đến nay** nhằm tạo bộ dữ liệu chuỗi thời gian dài hạn phục vụ huấn luyện mô hình đa phương thức (Multimodal Transformer).

---

## 2. Nguồn Dữ Liệu & Phương Pháp Triển Khai

Hệ thống được thiết kế để cào song song từ 3 trang tin tài chính có uy tín và độ bao phủ tin tức doanh nghiệp niêm yết lớn nhất Việt Nam:
1. **Vietstock (`vietstock.vn`):** Nguồn tin doanh nghiệp chuẩn mực, các văn bản giải trình BCTC, biên bản họp ĐHCĐ, báo cáo sở hữu cổ đông lớn.
2. **CafeF (`cafef.vn`):** Nguồn tin tức thời sự thị trường, nhận định vĩ mô, tâm lý giao dịch của các CTCK.
3. **Tin Nhanh Chứng Khoán (`tinnhanhchungkhoan.vn`):** Kênh báo chí chuyên sâu thuộc Báo Đầu Tư, có phân tích chuyên gia và phỏng vấn lãnh đạo doanh nghiệp.

### Thuật Toán Chuẩn Hóa Canonical URL & Chống Trùng Lặp
* Mỗi nguồn tin thường gắn các tham số tracking (`?utm_source=...`, `&ref=...`, `fbclid=...`).
* Vietstock thường xuyên sinh ra các đường dẫn URL mở rộng dài trên 150 ký tự dẫn về cùng một bài báo gốc.
* **Giải pháp:** Sử dụng Regular Expression để bóc tách mã định danh gốc của bài báo và chuẩn hóa về dạng Canonical:
  $$\text{URL} \longrightarrow \text{Canonical URL: } \texttt{https://vietstock.vn/\{YYYY/MM\}/news-\{article\_id\}.htm}$$

---

## 3. Kết Quả Thu Thập Thực Tế

Sau quá trình cào vét và khử trùng lặp (Deduplication), tổng kho dữ liệu thu được:
* **Tổng số liên kết bài báo:** **78.006 bài báo**
* **Số lượng mã cổ phiếu:** Đủ **48/48 mã** (100% thuộc Universe, 0 bài bị lệch ra ngoài danh mục).
* **Phân bổ theo giai đoạn:**
  * Giai đoạn 2007 – 2019: **16.326 bài**
  * Giai đoạn 2020 – 2026: **61.680 bài** (chiếm 79.1% tổng lượng tin)

---

## 4. Thách Thức Kỹ Thuật & Bài Học Kinh Nghiệm

1. **Vấn đề Rate Limiting & Anti-Scraping:**
   * Các trang tin áp dụng chặn IP nếu gửi request tần suất quá cao.
   * *Giải pháp:* Thiết lập Session HTTP bất đồng bộ (`httpx.AsyncClient`), xoay vòng User-Agent Header chuẩn trình duyệt, thêm độ trễ ngẫu nhiên (jitter delay 0.5s – 1.2s) giữa các trang pagination.
2. **Hiện tượng "Tin tức đa mã" (Cross-Ticker Pollution):**
   * Một bản tin thị trường chung liệt kê nhiều mã cổ phiếu cùng lúc.
   * *Giải pháp:* Gắn nhãn ticker dựa trên query tìm kiếm ban đầu, nhưng cần một bước tiếp theo (Phase 2 & Phase 3) để kiểm tra thực tế xem bài viết có thực sự nói về mã đó hay chỉ đề cập thoáng qua.

---
*Tệp mẫu dữ liệu thu thập:* [`sample_links.json`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_1_link_crawling/sample_links.json)  
*Mã nguồn thực thi:* [`crawl_vietstock_cafef_tnck.py`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_1_link_crawling/crawl_vietstock_cafef_tnck.py)
