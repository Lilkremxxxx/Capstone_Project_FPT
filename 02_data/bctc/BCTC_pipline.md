# KIẾN TRÚC PIPELINE XỬ LÝ DỮ LIỆU BÁO CÁO TÀI CHÍNH & VĂN BẢN (MD&A)
**Đề tài:** Multi-Task Decoder-Only Transformer for Hybrid Data (Time Series + Financial Text + ESG)
**Mục tiêu:** Xây dựng tập dữ liệu chất lượng cao (Gold-Standard Dataset) phục vụ huấn luyện (training & fine-tuning) mô hình Transformer đa nhiệm phân tích và dự báo thị trường chứng khoán Việt Nam.

---

## 1. ĐẶT VẤN ĐỀ & PHÂN TÍCH HAI CÁCH TIẾP CẬN TRUYỀN THỐNG

Để mô hình AI hiểu được bản chất doanh nghiệp, dữ liệu văn bản tài chính (đặc biệt là Thảo luận của Ban Điều hành - MD&A và Thuyết minh BCTC) đóng vai trò sống còn. Tuy nhiên, hai cách tiếp cận thông thường đều bộc lộ những khuyết điểm nghiêm trọng khi dùng để huấn luyện mô hình:

### 1.1. Cách tiếp cận 1: Đọc và bóc tách toàn bộ tài liệu PDF thô (Full PDF Extraction)
- **Quy trình:** Tải hàng trăm trang file PDF BCTC có mộc đỏ từ CafeF/HOSE → Dùng OCR / PyMuPDF trích xuất text thô → Đưa vào mô hình.
- **Rủi ro lớn khi Train Model:**
  - **Tỷ lệ Tín hiệu trên Nhiễu cực thấp (Low Signal-to-Noise Ratio):** 80% dung lượng một bản BCTC là các bảng biểu định dạng ma trận kế toán (bảng CĐKT, LCTT, bảng phân bổ khấu hao...). Khi convert sang text, cấu trúc cột bị vỡ nát, lẫn lộn giữa số năm trước và năm nay.
  - **Nhiễu thủ tục hành chính:** Hàng nghìn từ vô nghĩa đối với dự báo giá cổ phiếu (tên điều khoản kế toán, căn cứ pháp luật, chữ ký, con dấu, số trang) khiến Attention Mechanism của Transformer bị phân tán, dẫn đến hiện tượng **Overfitting vào rác tài liệu**.
  - **Vấn đề "Lost in the Middle":** Một bản PDF dài 60-120 trang (~30.000-50.000 tokens) vượt quá dung lượng xử lý hiệu quả của các mô hình nén, khiến mô hình bỏ sót các chỉ số then chốt nằm ẩn ở giữa tài liệu.

### 1.2. Cách tiếp cận 2: Chỉ đưa các con số cốt lõi vào LLM để tự sinh văn bản (Pure Rule/Metric Prompting)
- **Quy trình:** Kéo vài con số (Doanh thu, LNST, Nợ) → Yêu cầu LLM viết một đoạn giải thích.
- **Rủi ro lớn khi Train Model:**
  - **Ảo giác bối cảnh (Lack of Grounded Facts):** LLM chỉ nhìn thấy các con số đơn lẻ, nó **hoàn toàn không biết các sự kiện kinh doanh thực tế diễn ra ngoài đời** trong quý đó (ví dụ: Doanh nghiệp trúng gói thầu lớn, nhà máy bị tạm dừng vì bão lũ, mở bán dự án bất động sản trọng điểm...).
  - **Văn bản dập khuôn, thiếu tín hiệu thị trường (Generic Representation):** Văn bản sinh ra chỉ mang tính suy đoán lý thuyết chung chung, thiếu đi các "tín hiệu Alpha" thực sự tác động đến quyết định mua/bán của nhà đầu tư lớn.

---

## 2. GIẢI PHÁP TỐI ƯU: HYBRID DATA-DRIVEN FINANCIAL PIPELINE

Phương pháp tối ưu đạt chuẩn các nghiên cứu tài chính AI quốc tế (tương tự FinGPT / BloombergGPT) là kết hợp **Số liệu tài chính thực tế + Sự kiện kinh doanh trọng yếu + Local LLM chuyên sâu**:

```mermaid
flowchart TD
    subgraph DATA_INGESTION ["1. TẦNG THU THẬP DỮ LIỆU THỰC TẾ"]
        A1[Vnstock Finance API: Báo cáo kết quả HĐKD, CĐKT, LCTT] --> S1[Số liệu định lượng chuẩn xác: Doanh thu, LNST, Biên lãi, Nợ/Vốn chủ, ROE]
        A2[Scraper Tin tức CafeF / Vietstock / ĐHĐCĐ] --> S2[Sự kiện kinh doanh trọng yếu quý đó]
    end

    subgraph REASONING_SYNTHESIS ["2. TẦNG ĐẶC TẢ & SINH NGỮ NGHĨA (SYNTHESIS ENGINE)"]
        S1 --> P[Prompt Kỹ thuật Tài chính: Số liệu thực + Sự kiện thực]
        S2 --> P
        P --> LLM[Local LLM: Qwen2.5-7B / 14B-Instruct trên PC Host]
        LLM --> NARRATIVE[Đoạn văn bản MD&A & Thuyết minh tổng hợp chất lượng cao: 200 - 300 từ]
    end

    subgraph PERSISTENCE_TRAINING ["3. TẦNG LƯU TRỮ & HUẤN LUYỆN DỰ ÁN CAPSTONE"]
        S1 --> DB[(PostgreSQL fin_cap & SQLite: financial_reports_quarterly)]
        NARRATIVE --> DB
        DB --> TF[Multi-Task Decoder-Only Transformer]
        TF --> T1[Task 1 Head: Phân loại xu hướng T+5, T+20 UP/DOWN]
        TF --> T2[Task 2 Head: Causal LM sinh giải thích luận điểm đầu tư]
    end
```

---

## 3. CÁC THÀNH PHẦN CHI TIẾT TRONG PIPELINE

### 3.1. Thành phần 1: Trích xuất Chỉ số Tài chính Thật (Vnstock API)
- **Nguồn:** Gọi trực tiếp qua `vnstock.Finance(symbol, source='VCI')`.
- **Dữ liệu thu được:**
  - Doanh thu thuần (`net_sales`), Giá vốn (`cogs`), Lợi nhuận gộp (`gross_profit`), LNST (`net_profit`).
  - Tổng tài sản (`total_assets`), Nợ phải trả (`liabilities`), Vốn chủ sở hữu (`owners_equity`), Tiền mặt (`cash`).
  - Hệ số sinh lời & định giá: `roe`, `roa`, `pe`, `pb`, `eps`.
- **Ưu điểm:** Độ chính xác toán học 100%, không bị vỡ bảng, thời gian gọi cực nhanh (~0.5s/mã).

### 3.2. Thành phần 2: Thu thập Sự kiện & Tin tức Kinh doanh Trọng yếu (Corporate News Feeds)
- **Nguồn:** Cổng công bố thông tin doanh nghiệp của CafeF (`s.cafef.vn`) hoặc Vietstock.
- **Dữ liệu lọc:** Các tiêu đề tin tức nổi bật trong quý gắn liền với mã cổ phiếu:
  - Thông báo tiến độ dự án lớn / đưa nhà máy vào vận hành.
  - Nghị quyết HĐQT thông qua kế hoạch trả cổ tức, phát hành thêm vốn.
  - Các hợp đồng xuất khẩu hoặc biến động giá nguyên vật liệu đầu vào chính.

### 3.3. Thành phần 3: Local LLM Synthesis Engine (Qwen2.5-7B / 14B)
- **Môi trường chạy:** Máy PC riêng có GPU (RTX 3060/4060/3090) chạy qua **Ollama** hoặc **vLLM**, mở cổng API nội bộ `http://<IP_PC>:11434/v1`.
- **Cấu trúc Prompt chuẩn gửi tới LLM:**
  ```text
  Bạn là Giám đốc Phân tích Tài chính cao cấp tại thị trường chứng khoán Việt Nam.
  Dựa trên số liệu tài chính quý thực tế và các sự kiện kinh doanh dưới đây của doanh nghiệp:
  - Mã cổ phiếu: HPG | Quý: Q2/2024 | Ngành: Thép
  - Doanh thu: 38,420 tỷ (+18.2% YoY) | LNST: 4,115 tỷ (+42.5% YoY)
  - Biên lãi gộp: 13.8% (Quý trước: 11.2%) | Tỷ lệ Nợ/Vốn chủ: 0.74 lần
  - Sự kiện ghi nhận: Lò cao số 1 phân kỳ 2 dự án Dung Quất 2 bước vào giai đoạn lắp đặt cuối cùng; giá thép xây dựng tiêu thụ nội địa tăng 3%.
  
  YÊU CẦU: Viết một đoạn Thảo luận Ban Điều Hành (MD&A) dài 150-250 từ phân tích:
  1. Động lực cốt lõi thúc đẩy doanh thu và lợi nhuận trong quý.
  2. Sự cải thiện về biên lợi nhuận gộp và tình hình chi phí nguyên liệu.
  3. Đánh giá sức khỏe bảng cân đối kế toán (đòn bẩy nợ và an toàn dòng tiền).
  Văn phong khách quan, sắc sảo, ngôn ngữ chuyên ngành tài chính chuẩn mực.
  ```
- **Kết quả đầu ra:** Đoạn văn bản vừa chứa đựng tính chính xác của các con số thật, vừa phản ánh đúng sự kiện kinh tế đang diễn ra, loại bỏ hoàn toàn hiện tượng dập khuôn template.

---

## 4. TẠI SAO TẬP DỮ LIỆU NÀY LẠI TỐT NHẤT CHO VIỆC TRAIN MODEL CAPSTONE?

### 4.1. Khả năng liên kết chéo đa phương thức (Cross-Modality Alignment)
Khi train mô hình **Decoder-Only Transformer** kết hợp cả Time-Series (Giá nến `stock_ohlc`) và Text:
- **Time-Series Layer:** Nhận diện được mẫu hình giá đang tạo nền tích lũy hoặc bùng nổ khối lượng.
- **Text Embedding Layer:** Tiếp nhận đoạn văn bản MD&A chất lượng cao giải thích chính xác lý do tại sao dòng tiền lớn lại đổ vào cổ phiếu đó trong quý này.
- Hai luồng thông tin bổ trợ trực tiếp cho nhau, giúp Loss function của mô hình hội tụ nhanh hơn và giảm thiểu tình trạng học vẹt.

### 4.2. Khả năng sinh luận điểm đầu tư có căn cứ (Task 2: Explainable AI Head)
- Mục tiêu chính của đề tài Capstone là **Task 2 Head** có thể tự sinh ra lời giải thích: *"Tại sao cổ phiếu này có khả năng tăng giá trong T+20 phiên tới?"*
- Nếu dữ liệu train là text rác từ PDF hoặc text dập khuôn: Lời giải thích của mô hình sinh ra sau này sẽ vô nghĩa hoặc sai lệch logic tài chính.
- Với tập dữ liệu tổng hợp theo kiến trúc này: Lời giải thích của mô hình sẽ chặt chẽ, chuyên nghiệp và có chiều sâu thuyết phục hoàn toàn hội đồng bảo vệ.

---

## 5. TỔNG KẾT & QUY TRÌNH TRIỂN KHAI

| Hạng mục | Công nghệ sử dụng | Trách nhiệm |
| :--- | :--- | :--- |
| **Kéo số liệu số học** | `vnstock.Finance` (VCI / TCBS) | Tự động cập nhật vào các cột định lượng của bảng `financial_reports_quarterly`. |
| **Kéo sự kiện kinh doanh** | CafeF Web Scraper | Cung cấp ngữ cảnh sự kiện thực tế trong quý. |
| **Sinh văn bản MD&A** | Local `Qwen2.5-7B` qua Ollama | Đọc số liệu + tin tức để sinh văn bản phân tích chất lượng cao vào cột `mda_text`. |
| **Phân loại kiểm toán** | Logic theo mùa báo cáo | Q1/Q3 tự lập, Q2 soát xét, Q4 kiểm toán độc lập Big 4 vào cột `auditor_opinion`. |
| **Lập lịch tự động** | Linux User Systemd Timer | Chạy đều đặn mỗi ngày sau giờ thị trường đóng cửa (15:15 GMT+7). |
