# CẨM NANG NẮM VỮNG VÀ CHINH PHỤC ĐỀ TÀI AI CAPSTONE
## Multi-Task Decoder-Only Transformer for Hybrid Data (Time-Series, Financial-Text, ESG)

> **Tên đề tài:** Nghiên cứu và hiện thực kiến trúc Decoder-Only Transformer đa nhiệm xử lý dữ liệu lai (Chuỗi thời gian giá – Báo cáo tài chính – ESG) cho dự đoán xu hướng cổ phiếu và tự động sinh giải trình.  
> **Mục tiêu tài liệu:** Tài liệu này được thiết kế dành riêng cho bạn — từ một người mới bắt đầu làm quen với chứng khoán và tài chính, giúp bạn nắm trọn vẹn bản chất bài toán, cơ sở lý thuyết, kiến trúc mô hình và tự tin bảo vệ đề tài trước Hội đồng phản biện.

---

## MỤC LỤC
1. [Bức tranh toàn cảnh 10,000 feet: Đề tài này giải quyết điều gì?](#1-bức-tranh-toàn-cảnh-10000-feet)
2. [Phần 1: Tài chính & Chứng khoán Việt Nam từ số 0 (Finance 101)](#phần-1-tài-chính--chứng-khoán-việt-nam-từ-số-0)
3. [Phần 2: Ba phương thức dữ liệu (3 Modalities) của đề tài](#phần-2-ba-phương-thức-dữ-liệu-3-modalities)
4. [Phần 3: Giải phẫu kiến trúc AI - Decoder-Only Multi-Task](#phần-3-giải-phẫu-kiến-trúc-ai-đề-xuất)
5. [Phần 4: Consistency Loss - Vũ khí phương pháp luận cốt lõi](#phần-4-consistency-loss---vũ-khí-phương-pháp-luận-cốt-lõi)
6. [Phần 5: Lộ trình tự học và thực thi 12 tuần (Step-by-Step Roadmap)](#phần-5-lộ-trình-tự-học-và-thực-thi-12-tuần)
7. [Phần 6: Danh mục Paper & Tài liệu kinh điển cần đọc](#phần-6-danh-mục-paper--tài-liệu-kinh-điển-cần-đọc)
8. [Phần 7: Chiến lược phản biện & Trả lời các câu hỏi hóc búa của Hội đồng](#phần-7-chiến-lược-phản-biện--phòng-thủ-trước-hội-đồng)

---

## 1. Bức Tranh Toàn Cảnh 10,000 Feet

### 1.1. Bài toán thực tế là gì?
Hãy tưởng tượng một nhà phân tích đầu tư tại một quỹ tài chính (hoặc một nhà đầu tư cá nhân). Khi quyết định có nên mua cổ phiếu của công ty **Hòa Phát (HPG)** hay không, họ **không bao giờ chỉ nhìn vào một thứ duy nhất**:
1. Họ nhìn **đồ thị giá** (Time Series): Xem giá mấy tuần qua tăng hay giảm, khối lượng mua bán thế nào.
2. Họ đọc **báo cáo tài chính** (Financial Text): Xem quý này Hòa Phát lãi bao nhiêu, ban giám đốc giải trình vì sao chi phí quặng thép tăng, triển vọng lò cao Dung Quất 2 ra sao.
3. Họ xem xét **yếu tố ESG**: Hòa Phát xử lý xỉ thép ra sao, có bị phạt môi trường không, ban quản trị có minh bạch không (vì nếu dính sự cố môi trường, cổ phiếu có thể rơi tự do).
4. **Quan trọng nhất:** Họ cần một **lời giải trình rõ ràng (Rationale)** để trình lên Giám đốc Đầu tư (CIO): *"Tại sao lại khuyến nghị Mua mã này?"*.

### 1.2. Thực trạng AI tài chính hiện nay gặp vấn đề gì?
- **Sự rời rạc (Fragmented models):** Giới nghiên cứu trước đây thường chia nhỏ bài toán: nhóm làm chuỗi thời gian thì dùng LSTM/ARIMA chỉ nhìn giá; nhóm làm NLP thì dùng FinBERT chỉ phân loại tích cực/tiêu cực câu chữ. Hai mô hình này không nói chuyện với nhau.
- **Vấn đề hộp đen (Black-box AI):** Mô hình AI đưa ra con số xác suất tăng $75\%$, nhưng không giải thích được **tại sao**. Trong tài chính chuyên nghiệp, không nhà quản lý quỹ nào dám giải ngân hàng triệu USD dựa trên một con số vô căn cứ.
- **Rào cản khi dùng GPT-4:** Gọi API GPT-4 thì tốn hàng chục ngàn USD mỗi tháng, độ trễ $2 - 15$ giây (quá chậm để cập nhật phiên giao dịch), và đặc biệt các quỹ **không bao giờ muốn gửi dữ liệu nội bộ/dữ liệu độc quyền ra máy chủ OpenAI bên ngoài**.

### 1.3. Giải pháp của Đề tài bạn
Xây dựng một mô hình **Small Language Model (SLM 0.5B - 1B)** chạy hoàn toàn cục bộ (**On-premise**, trên một chiếc card đồ họa phổ thông 8GB như RTX 4060):
- Nuốt đồng thời cả 3 nguồn dữ liệu: **Đồ thị giá + Báo cáo tài chính + Chỉ số ESG**.
- Cung cấp cùng lúc 2 đầu ra (Multi-task):
  1. Dự đoán xu hướng: **TĂNG (UP) hay GIẢM (DOWN)** trong 5 ngày tới.
  2. Tự động viết một đoạn văn **giải trình lý do** bằng ngôn ngữ tài chính.
- Bổ sung một hàm phạt toán học (**Consistency Loss**): Đảm bảo mô hình **không được "nói một đằng làm một nẻo"** (ví dụ: dự đoán UP mà đoạn văn lại giải thích là công ty sắp phá sản).

---

## Phần 1: Tài Chính & Chứng Khoán Việt Nam Từ Số 0

Dù bạn là dân IT/AI thuần túy, bạn cần nắm vững các thuật ngữ sau để hiểu logic nghiệp vụ và trả lời hội đồng:

### 1.1. Ba Sàn Giao Dịch Chứng Khoán Tại Việt Nam
- **HOSE (Sở GDCK TP.HCM):** Nơi niêm yết các doanh nghiệp lớn nhất Việt Nam (HPG, VNM, VIC, FPT...). Biên độ trần/sàn: **$\pm 7\%$** mỗi ngày.
- **HNX (Sở GDCK Hà Nội):** Các doanh nghiệp quy mô vừa và nhỏ (SHS, CEO, IDC...). Biên độ trần/sàn: **$\pm 10\%$** mỗi ngày.
- **UPCoM:** Thị trường công ty đại chúng chưa niêm yết. Biên độ trần/sàn: **$\pm 15\%$** mỗi ngày.

### 1.2. Ba Mức Giá Sống Còn Trong Phiên (Price Bounds)
Khác với thị trường Mỹ (không giới hạn biên độ), thị trường Việt Nam bị **khóa cứng trần - sàn** trong một ngày:
- **Giá tham chiếu (Reference Price - $P_{ref}$):** Là giá đóng cửa của phiên hôm trước (trên HOSE).
- **Giá trần (Ceiling Price):** Mức giá cao nhất được phép giao dịch trong ngày = $P_{ref} \times (1 + \text{Biên độ})$.
- **Giá sàn (Floor Price):** Mức giá thấp nhất được phép giao dịch trong ngày = $P_{ref} \times (1 - \text{Biên độ})$.

### 1.3. Chu Kỳ Thanh Toán T+2 (Cực kỳ quan trọng!)
- Ở Việt Nam, khi bạn bấm nút "MUA" vào thứ Hai (ngày $T$), tiền bị trừ ngay nhưng **cổ phiếu chưa về tài khoản**.
- Phải đến **chiều thứ Tư (ngày $T+2$)**, cổ phiếu mới về tài khoản để bạn có thể bán.
- **Ý nghĩa đối với đề tài:** Bạn dự báo biến động giá **sau 5 ngày ($T+5$)** là cực kỳ phù hợp với chu kỳ thị trường Việt Nam (đủ thời gian cho cổ phiếu về và chốt lời/cắt lỗ).

### 1.4. Đơn Vị Tính Giá & Khối Ngoại
- **Quy ước đơn vị:** Bảng điện tử ghi giá theo nghìn đồng (ví dụ: HPG ghi `21.2` nghĩa là `21,200 VNĐ`). Trong Database cần thống nhất đơn vị tính.
- **Giao dịch khối ngoại (Foreign Trading):** Khối lượng nhà đầu tư nước ngoài mua ròng hay bán ròng. Tại Việt Nam, hành động của khối ngoại có sức ảnh hưởng tâm lý cực lớn đến thị trường.

---

## Phần 2: Ba Phương Thức Dữ Liệu (3 Modalities)

```mermaid
graph LR
    A["Modality 1: Time Series<br/>(Nến OHLCV 30-60 ngày)"] --> D["Hybrid Input Layer<br/>(Tầng Mã Hóa Lai)"]
    B["Modality 2: Financial Text<br/>(MD&A, Thuyết minh BCTC)"] --> D
    C["Modality 3: ESG Metrics<br/>(E, S, G + Báo cáo bền vững)"] --> D
    D --> E["Token [DECISION]"]
    E --> F["Shared Backbone<br/>(Qwen2.5-0.5B)"]
    F --> G["Prediction Head<br/>(MLP: Up/Down)"]
    F --> H["Explanation Head<br/>(Causal LM: Rationale)"]
```

### 2.1. Modality 1: Chuỗi Thời Gian (Time Series - OHLCV)
Mỗi ngày giao dịch được biểu diễn bằng 1 nến Nhật gồm 5 chỉ số cơ bản:
- **O (Open):** Giá mở cửa.
- **H (High):** Giá cao nhất trong phiên.
- **L (Low):** Giá thấp nhất trong phiên.
- **C (Close):** Giá đóng cửa (quan trọng nhất).
- **V (Volume):** Khối lượng cổ phiếu đã giao dịch.
- **Các chỉ số phái sinh thường dùng:**
  - $Return_t = \frac{C_t - C_{t-1}}{C_{t-1}}$ (Tỷ suất sinh lời theo ngày).
  - $LogReturn_t = \ln(C_t / C_{t-1})$.
  - MA20, MA50 (Đường trung bình động 20 ngày, 50 ngày).
  - RSI (Chỉ số sức mạnh tương đối - đo độ quá mua/quá bán).

### 2.2. Modality 2: Báo Cáo Tài Chính (Financial Text & Fundamentals)
Báo cáo tài chính (BCTC) ra định kỳ hàng quý (Quý 1: tháng 4; Quý 2: tháng 7; Quý 3: tháng 10; Quý 4: tháng 1 năm sau). Gồm 2 phần:
1. **Phần Số (Quantitative):**
   - **Doanh thu thuần (Revenue):** Tiền bán hàng thu về.
   - **Lợi nhuận gộp (Gross Profit) = Doanh thu - Giá vốn.**
   - **Lợi nhuận ròng (Net Profit):** Lãi thực tế sau thuế.
   - **P/E (Price to Earnings):** Giá cổ phiếu / Thu nhập mỗi cổ phiếu.
   - **P/B (Price to Book):** Giá cổ phiếu / Giá trị sổ sách.
   - **ROE (Return on Equity):** Tỷ suất lợi nhuận trên vốn chủ sở hữu (thước đo độ sinh lời của ban lãnh đạo).
2. **Phần Chữ (Qualitative Text - ĐÂY LÀ ĐẦU VÀO CHO TRANSFORMER):**
   - **MD&A (Management Discussion & Analysis):** Báo cáo thảo luận của Ban điều hành, giải thích chi tiết: *"Tại sao quý này lãi giảm 20%? Vì xung đột biển Đỏ làm cước tàu tăng vọt..."*.
   - **Thuyết minh BCTC:** Diễn giải các khoản vay nợ ngân hàng nào, khách hàng nào chưa trả tiền.
   - **Biên bản ĐHĐCĐ (Earnings Call / Shareholder Minutes):** Ban lãnh đạo trả lời chất vấn của cổ đông về tương lai công ty.

### 2.3. Modality 3: Dữ Liệu ESG (Environmental - Social - Governance)
ESG là tiêu chuẩn đo lường sự phát triển bền vững của doanh nghiệp:
- **E (Môi trường):** Lượng phát thải CO2 (Scope 1 & 2), tỷ lệ tiêu thụ năng lượng sạch, hệ thống xử lý nước thải.
- **S (Xã hội):** Bình đẳng giới (tỷ lệ lao động nữ), phúc lợi nhân viên, ngân sách đóng góp từ thiện/CSR, số vụ tai nạn lao động.
- **G (Quản trị):** Tỷ lệ thành viên HĐQT độc lập, có được kiểm toán bởi Big 4 (PwC, EY, KPMG, Deloitte) hay không, cơ cấu sở hữu tránh thâu tóm.
- **Tại Việt Nam lấy ở đâu?**
  - Chỉ số **VNSI (Vietnam Sustainability Index)** của HOSE: Top 20 doanh nghiệp ESG tốt nhất.
  - Bảng xếp hạng **CSI 100** của VBCSD / VCCI: Top 100 doanh nghiệp bền vững.
  - Phần *Báo cáo Phát triển Bền vững* trong Báo cáo Thường niên (bắt buộc theo Thông tư 96/2020/TT-BTC).

---

## Phần 3: Giải Phẫu Kiến Trúc AI Đề Xuất

### 3.1. Phân Định Rạch Ròi: Multi-Head Self-Attention vs Multi-Task Output Heads
> **LƯU Ý SỐNG CÒN TRƯỚC HỘI ĐỒNG:** Đừng bao giờ nhầm lẫn 2 khái niệm này!

| Tiêu chí | Multi-Head Self-Attention | Multi-Task Output Heads |
| :--- | :--- | :--- |
| **Vị trí** | Nằm **bên trong** từng khối layer của Transformer | Nằm ở **tầng cuối cùng (đầu ra)** của mạng |
| **Số lượng** | 8 đến 16 attention heads song song | 2 nhánh đầu ra chuyên biệt |
| **Bản chất** | Cơ chế học ngữ cảnh giữa các token/patch | Hai mạng nơ-ron thực hiện 2 bài toán khác nhau |
| **Đóng góp** | **Không phải** đóng góp mới (Kiến trúc chuẩn từ 2017) | **CHÍNH LÀ ĐÓNG GÓP MỚI** của đề tài của bạn |

```
Transformer Block Layer 1..N:
   [ Token 1 ]  [ Token 2 ]  [ Token 3 ]
        \            |           /
         [ Multi-Head Self-Attention (8 heads) ]  <-- Thành phần chuẩn Transformer
                     |
                 Layer Norm & MLP
                     |
         ... qua N layers ...
                     |
         [ Vector ẩn h_[DECISION] ]
                    /          \
                   /            \
 [ Nhánh 1: Prediction Head ]   [ Nhánh 2: Explanation Head ]  <-- ĐÓNG GÓP ĐỀ TÀI
 (MLP -> Up/Down Probability)    (Causal LM -> Sinh đoạn văn giải trình)
```

---

### 3.2. Tầng Mã Hóa Lai (Hybrid Input Layer)
Làm thế nào để nhét cả "Số" (giá), "Bảng" (ESG) và "Chữ" (báo cáo) vào một mô hình ngôn ngữ?  
Công thức biểu diễn chuỗi đầu vào:
$$H_0 = [T_{ts} \;;\; E_{text} \;;\; E_{esg} \;;\; \text{[DECISION]}]$$

1. **Chuỗi thời gian ($T_{ts}$ - PatchTST mechanism):**
   - Đừng đưa từng nến lẻ tẻ vào vì chuỗi số sẽ quá dài làm tràn context.
   - Thay vào đó, gom một đoạn nến (ví dụ 1 patch = 30 ngày) thành một vector.
   - Chiếu vector này qua một ma trận học được $\mathbf{W}_{ts}$ (Linear Projection) để biến thành embedding có số chiều $d$ (bằng embedding dimension của Qwen, vd: $d = 896$ hoặc $1024$).
   - Cộng thêm **Temporal Positional Embedding** để mô hình biết patch nào diễn ra trước, patch nào diễn ra sau.
2. **Văn bản tài chính ($E_{text}$):**
   - Đưa đoạn văn MD&A / Thuyết minh BCTC qua Tokenizer chuẩn (BPE Tokenizer của Qwen2.5) $\to$ Token Embeddings.
   - Bổ sung **Segment Embedding** để mô hình biết đâu là ranh giới giữa chuỗi giá và văn bản.
3. **Chỉ số ESG ($E_{esg}$):**
   - Các chỉ số số học (E, S, G score, tỷ lệ phát thải) được chuẩn hóa và chiếu qua lớp Linear Projection để có cùng số chiều $d$.
   - Các câu văn tóm tắt ESG được tokenize nối tiếp phía sau.
4. **Token đặc biệt `[DECISION]`:**
   - Đặt một token đặc biệt ở cuối cùng của chuỗi đầu vào.
   - Sau khi thông tin đi qua toàn bộ các layer của Transformer, trạng thái ẩn (hidden state) tại vị trí token này ký hiệu là $\mathbf{h}_{[DECISION]}$.
   - Vector $\mathbf{h}_{[DECISION]}$ này chính là **"bộ não cô đọng"** tổng hợp tinh hoa của cả 3 nguồn dữ liệu.

---

### 3.3. Tại Sao Lại Chọn Decoder-Only SLM (Qwen2.5-0.5B)?
Trước hội đồng, thầy cô chắc chắn sẽ hỏi: *"Tại sao em không dùng BERT (Encoder-only) hay T5 (Encoder-Decoder)?"*  
Bạn trả lời theo bảng so sánh chuẩn xác sau:

| Dòng Kiến Trúc | Đại diện tiêu biểu | Điểm mạnh | Điểm yếu chí mạng đối với đề tài |
| :--- | :--- | :--- | :--- |
| **Encoder-Only** | BERT, RoBERTa, FinBERT | Hiểu ngữ cảnh hai chiều rất tốt, phân loại nhãn chính xác | **KHÔNG THỂ sinh văn bản tự nhiên (không sinh được giải trình)**. Nếu muốn sinh text phải gắn thêm Decoder $\to$ phá vỡ tính đồng nhất. |
| **Encoder-Decoder** | T5, BART | Làm tốt bài toán dịch thuật, tóm tắt | Nặng nề, cộng đồng ít phát triển phiên bản pretrained mạnh cho tài chính, khó fine-tune hiệu quả bằng QLoRA. |
| **Decoder-Only** | **Qwen2.5**, LLaMA, GPT | **Mạnh nhất hiện nay**: Vừa trích xuất vector biểu diễn (Classification), vừa sinh văn bản tự hồi quy mượt mà (Generative) trong cùng một mạng. | Cần cơ chế causal masking cẩn thận khi kết hợp chuỗi thời gian. |

**Tại sao chọn Qwen2.5-0.5B?**
1. **Kích thước lý tưởng (500M params):** Vừa vặn chạy trên card đồ họa phổ thông 8GB VRAM (RTX 4060, Colab Free T4).
2. **Pretrained mạnh mẽ:** Qwen2.5 thuộc top đầu các mô hình mã nguồn mở hiện nay về năng lực lý luận toán học và hiểu văn bản tiếng Á Đông / đa ngôn ngữ.
3. **Độ trễ siêu thấp:** Thời gian suy luận $< 200\text{ ms}$, đạt chuẩn cho các hệ thống giao dịch thời gian thực.

---

### 3.4. Hai Nhánh Đầu Ra (Multi-Task Output Heads)
Từ vector ẩn $\mathbf{h}_{[DECISION]}$, tách làm 2 nhánh:

1. **Prediction Head (Nhánh phân loại xu hướng):**
   - Cấu tạo: Mạng MLP 2 lớp với hàm kích hoạt GELU và Dropout.
   - Đầu ra: Xác suất giá tăng sau 5 ngày: $P(Up) \in [0, 1]$.
   - Hàm mất mát: **Binary Cross Entropy (BCE Loss)**:
     $$\mathcal{L}_{task} = - [y \log(p) + (1-y) \log(1-p)]$$
     *(trong đó $y=1$ nếu giá sau 5 ngày tăng $> 1\%$, ngược lại $y=0$).*
2. **Explanation Head (Nhánh sinh lời giải trình):**
   - Cấu tạo: Tận dụng chính Language Model Head của Qwen2.5.
   - Nhận vào: $\mathbf{h}_{[DECISION]}$ kết hợp với prompt prefix (vd: *"Giải trình đầu tư: "*).
   - Đầu ra: Tự hồi quy sinh từng từ (token-by-token) giải thích lý do tài chính.
   - Hàm mất mát: **Causal Language Modeling Loss ($\mathcal{L}_{LM}$)**:
     $$\mathcal{L}_{LM} = - \sum_{t=1}^{T} \log P(w_t \mid w_{<t}, \mathbf{h}_{[DECISION]})$$

---

## Phần 4: Consistency Loss - Trọng Tâm Phương Pháp Luận

### 4.1. Vấn đề "Nói một đằng, làm một nẻo" (Contradiction)
Một lỗi rất hay gặp khi làm Multi-task:
- **Nhánh Prediction dự đoán:** `UP (TĂNG MẠNH)` với độ tự tin 85%.
- **Nhánh Explanation lại viết:** *"Doanh nghiệp đang chịu gánh nặng nợ vay lớn, dòng tiền kinh doanh âm nặng và triển vọng ngành suy thoái, khuyến nghị nhà đầu tư thận trọng cắt lỗ"*.
$\implies$ **Mâu thuẫn logic nghiêm trọng!** Nếu một báo cáo như vậy gửi cho khách hàng, quỹ đầu tư sẽ mất uy tín ngay lập tức.

### 4.2. Cơ Chế Giải Quyết Bằng DeBERTa-MNLI
Để triệt tiêu hiện tượng này, đề tài đưa vào một mô hình kiểm định trọng tài: **Natural Language Inference (NLI)** sử dụng mô hình nhỏ gọn `DeBERTa-v3-small-MNLI`.
- **Cặp câu kiểm tra:**
  - **Giả thiết (Premise):** Đoạn văn giải trình do Explanation Head sinh ra.
  - **Nhận định (Hypothesis):** Câu khẳng định nhãn: *"Cổ phiếu này có xu hướng tăng trưởng tích cực"* (nếu nhãn là UP).
- Mô hình NLI sẽ xuất ra 3 xác suất:
  - $P_{entailment}$ (Đồng thuận)
  - $P_{neutral}$ (Trung lập)
  - $P_{contradiction}$ (Mâu thuẫn)
- **Hàm mất mát Consistency Loss:**
  $$\mathcal{L}_{consistency} = - \log P_{entailment} + \lambda_{contra} \cdot P_{contradiction}$$
- **Hàm mục tiêu tổng quát của toàn bộ mô hình:**
  $$\mathcal{L}_{total} = \alpha \mathcal{L}_{LM} + \beta \mathcal{L}_{task} + \gamma \mathcal{L}_{consistency}$$
  *(với $\alpha, \beta, \gamma$ là các hệ số điều tiết trọng số mất mát).*

$\implies$ **Ý nghĩa:** Khi mô hình sinh ra một đoạn văn mâu thuẫn với nhãn dự đoán, $\mathcal{L}_{consistency}$ sẽ tăng vọt, tạo ra gradient phạt nặng ép mô hình phải điều chỉnh trọng số để hai nhánh luôn thống nhất với nhau.

---

## Phần 5: Lộ Trình Tự Học Và Thực Thi 12 Tuần

Nếu bạn bắt đầu từ con số 0, hãy chia nhỏ lộ trình học và làm theo 6 chặng sau:

```mermaid
gantt
    title Kế Hoạch Thực Thi Đề Tài Capstone (12 Tuần)
    dateFormat  YYYY-MM-DD
    section Giai đoạn 1
    Nắm tài chính VN & Crawl dữ liệu PostgreSQL :2026-09-01, 14d
    section Giai đoạn 2
    Nắm Transformer, Tokenization, Patching :2026-09-15, 14d
    section Giai đoạn 3
    Dựng Backbone Qwen2.5 & Multi-Task Heads :2026-09-29, 14d
    section Giai đoạn 4
    Tích hợp Consistency Loss (DeBERTa) & Ablation :2026-10-13, 14d
    section Giai đoạn 5
    Evaluation, Backtest tài chính & Benchmark :2026-10-27, 14d
    section Giai đoạn 6
    FastAPI, Streamlit Dashboard & Viết Thuyết Minh :2026-11-10, 14d
```

### Chặng 1: Nền tảng Tài chính & Thu thập Dữ liệu (Tuần 1 – 2)
- **Mục tiêu học:** Hiểu bảng điện, nến OHLCV, đọc hiểu BCTC cơ bản (Doanh thu, LNST, P/E, ROE), ESG là gì.
- **Mục tiêu kỹ thuật:**
  - Viết pipeline cào dữ liệu cho 20–30 mã cổ phiếu lớn (VN30): HPG, FPT, VNM, VHM, MWG, SSI, VCB...
  - Lưu trữ vào PostgreSQL với các bảng đã thiết kế: `stock_ohlc`, `financial_reports_quarterly`, `esg_metrics_yearly`.
  - Dựng baseline thống kê cổ điển: ARIMA / GARCH và baseline ML cổ điển: XGBoost.

### Chặng 2: Kiến trúc Transformer & Tầng Mã Hóa Lai (Tuần 3 – 4)
- **Mục tiêu học:** Hiểu cơ chế Self-Attention, Positional Encoding, causal masking trong Decoder-Only.
- **Mục tiêu kỹ thuật:**
  - Đọc và cài đặt kỹ thuật **Patching** cho chuỗi thời gian (PatchTST): cắt chuỗi 30 ngày nến thành các patch $16 \times 5$, chiếu qua Linear Layer.
  - Sử dụng Tokenizer của Qwen2.5 để mã hóa văn bản tài chính.
  - Ghép nối chuỗi embedding: $H_0 = [T_{ts} ; E_{text} ; E_{esg} ; \text{[DECISION]}]$.

### Chặng 3: Backbone Qwen2.5 & Multi-Task Output Heads (Tuần 5 – 6)
- **Mục tiêu học:** Kỹ thuật **QLoRA (4-bit quantization)** để fine-tune mô hình lớn trên GPU nhỏ mà không tràn VRAM.
- **Mục tiêu kỹ thuật:**
  - Load `Qwen/Qwen2.5-0.5B` bằng thư viện `peft` và `bitsandbytes`.
  - Gắn 2 nhánh đầu ra: `Prediction Head` (MLP 2 lớp) và `Explanation Head` (Causal LM Head).
  - Viết hàm Forward pass cho PyTorch nhận vào $H_0$, xuất ra cả xác suất $P(Up)$ và logits sinh text.

### Chặng 4: Tích Hợp Consistency Loss & Ablation Study (Tuần 7)
- **Mục tiêu học:** Kỹ thuật Natural Language Inference (NLI) và cơ chế Gradient Penalty.
- **Mục tiêu kỹ thuật:**
  - Load mô hình NLI nhỏ gọn (`DeBERTa-v3-small-MNLI`).
  - Viết hàm tính $\mathcal{L}_{total} = \alpha \mathcal{L}_{LM} + \beta \mathcal{L}_{task} + \gamma \mathcal{L}_{consistency}$.
  - Chạy **Ablation Study** (bắt buộc trong nghiên cứu khoa học):
    - Thử bỏ Time Series $\to$ Đo xem accuracy giảm bao nhiêu.
    - Thử bỏ Text $\to$ Đo mức độ suy giảm.
    - Thử bỏ ESG $\to$ Xem điểm số thay đổi thế nào.
    - Thử bỏ Consistency Loss $\to$ Đếm xem có bao nhiêu câu sinh ra bị mâu thuẫn.

### Chặng 5: Đánh Giá Toàn Diện & Backtesting (Tuần 8 – 9)
- **Mục tiêu kỹ thuật:**
  - Tính toán các metric phân loại: **AUC-ROC, PR-AUC, Matthews Correlation Coefficient (MCC)**.
  - Tính toán metric sinh văn bản: **ROUGE-1, ROUGE-L, BLEU-4, Faithfulness Score**.
  - **Backtest chiến lược đầu tư:** Giả lập nếu dùng AI này mua bán cổ phiếu trên dữ liệu lịch sử thì lợi nhuận bao nhiêu (Cumulative Return), rủi ro lớn nhất là bao nhiêu (Max Drawdown), Sharpe Ratio là bao nhiêu.

### Chặng 6: Triển Khai On-Premise & Báo Cáo Bàn Giao (Tuần 10 – 12)
- **Mục tiêu kỹ thuật:**
  - Viết Backend bằng **FastAPI**: Endpoint nhận mã cổ phiếu, nạp dữ liệu từ PostgreSQL, gọi model inference, trả về JSON trong $< 200\text{ ms}$.
  - Viết Giao diện Dashboard tương tác bằng **Streamlit**: Hiển thị biểu đồ nến, khuyến nghị Tăng/Giảm, thanh đo độ tự tin, hộp hiển thị văn bản giải trình và mức tiêu thụ VRAM.
  - Đóng gói toàn bộ vào Docker Container.
  - Hoàn thiện bản báo cáo thuyết minh đề tài và slide bảo vệ.

---

## Phần 6: Danh Mục Paper & Tài Liệu Cần Đọc

Để có cơ sở lý luận vững chắc khi trích dẫn tài liệu tham khảo trong đồ án:

1. **Về Kiến trúc Transformer Căn bản:**
   - *Vaswani et al. (2017)*: *"Attention Is All You Need"* (Khai sinh ra Transformer).
2. **Về Đưa Chuỗi Thời Gian vào Transformer:**
   - *Nie et al. (ICLR 2023)*: *"A Time Series is Worth 64 Words: Long-term Forecasting with PatchTST"* (Kỹ thuật cắt patch nến thành token - Cốt lõi của đề tài bạn).
   - *Jin et al. (ICLR 2024)*: *"Time-LLM: Time Series Forecasting by Reprogramming Large Language Models"*.
3. **Về Mô hình Backbone & Huấn luyện Tối ưu:**
   - *Qwen Team (2024)*: *"Qwen2.5 Technical Report"* (Tài liệu về mô hình Qwen2.5 của Alibaba).
   - *Dettmers et al. (NeurIPS 2023)*: *"QLoRA: Efficient Finetuning of Quantized LLMs"* (Kỹ thuật 4-bit giúp chạy mô hình trên card 8GB VRAM).
4. **Về Giải Trình & Tính Nhất Quán (Self-Rationalization & Consistency):**
   - *Camburu et al. (NeurIPS 2018)*: *"e-SNLI: Natural Language Inference with Natural Language Explanations"*.
   - *He et al. (ACL 2022)*: *"Rethinking Self-Rationalization: Generating Explanations that Align with Model Predictions"*.

---

## Phần 7: Chiến Lược Phản Biện & Phòng Thủ Trước Hội Đồng

Dưới đây là 5 câu hỏi "chí mạng" mà các giảng viên chấm phản biện FPT chắc chắn sẽ hỏi, cùng cách lập luận đanh thép để đạt điểm tối đa:

### Câu hỏi 1: *"Hiện nay GPT-4 đã đọc hiểu tài chính và sinh văn bản rất giỏi. Việc các em làm một mô hình 0.5B như thế này có ý nghĩa thực tế gì?"*
> **Cách trả lời:**  
> *"Dạ thưa Thầy/Cô, GPT-4 rất mạnh nhưng có 3 rào cản chí mạng khiến các tổ chức tài chính và quỹ đầu tư không thể áp dụng vào thực tế:*  
> 1. *Chi phí: Gọi API GPT-4 cho hàng triệu yêu cầu phân tích liên tục tốn từ $10,000 – $100,000 USD/tháng.*  
> 2. *Độ trễ (Latency): GPT-4 mất từ 2 đến 15 giây để sinh phản hồi, hoàn toàn không đáp ứng được yêu cầu cập nhật thời gian thực trong phiên giao dịch.*  
> 3. *Bảo mật dữ liệu (Data Privacy): Luật tài chính cấm các quỹ gửi danh mục đầu tư nội bộ và dữ liệu độc quyền lên máy chủ bên thứ ba (OpenAI).*  
> *Đề tài của chúng em chứng minh một mô hình SLM 0.5B chạy On-premise khép kín, chi phí phần cứng chỉ một GPU phổ thông 8GB (~$30 điện toán), độ trễ dưới 200ms mà vẫn giải trọn vẹn cả bài toán dự báo lẫn tự sinh giải trình."*

### Câu hỏi 2: *"Thị trường tài chính tuân theo Giả thuyết Thị trường Hiệu quả (EMH - Efficient Market Hypothesis), giá phản ánh mọi thông tin và biến động ngẫu nhiên (Random Walk). Dự đoán giá là bất khả thi, vậy đề tài có bị vô nghĩa không?"*
> **Cách trả lời:**  
> *"Dạ thưa Thầy/Cô, đề tài không hề kỳ vọng xây dựng một 'chén thánh' để đánh bại thị trường hay cam kết lợi nhuận tuyệt đối. Đóng góp cốt lõi của đề tài nằm ở hai bài toán khoa học:*  
> 1. *Hợp nhất biểu diễn đa phương thức (Multi-modal Fusion): Kết hợp hài hòa giữa dữ liệu định lượng tần suất cao (giá) và dữ liệu định tính tần suất thấp (BCTC, ESG) trong một mạng Transformer duy nhất.*  
> 2. *Trí tuệ nhân tạo có thể giải thích (Explainable AI - XAI): Biến mô hình hộp đen thành mô hình minh bạch, vừa đưa ra nhận định vừa chỉ ra bằng chứng tài chính cụ thể. Nhiệm vụ dự đoán xu hướng chỉ là một bài toán đại diện (proxy task) để kiểm chứng năng lực biểu diễn của kiến trúc."*

### Câu hỏi 3: *"Tại sao không vẽ biểu đồ nến ra thành ảnh rồi dùng mô hình thị giác (Vision-Language Model) để phân tích cho trực quan?"*
> **Cách trả lời:**  
> *"Dạ thưa Thầy/Cô, chuyển đồ thị thành ảnh có 2 nhược điểm rất lớn:*  
> 1. *Tốn tài nguyên tính toán gấp hàng chục lần (xử lý ma trận điểm ảnh $1024 \times 1024$ đòi hỏi GPU đắt tiền).*  
> 2. *Mất mát độ chính xác số học: Khi biến thành ảnh, các con số chính xác về khối lượng, mức giá khớp lệnh, tỷ lệ phần trăm bị mờ hóa thành điểm ảnh. Phương pháp Patching (PatchTST) mà chúng em sử dụng giữ nguyên 100% giá trị số học nguyên bản và tốc độ tính toán nhanh hơn gấp nhiều lần."*

### Câu hỏi 4: *"Tại sao gọi là Multi-Task Output Heads? Nó khác gì với Multi-Head Attention có sẵn trong Transformer?"*
> **Cách trả lời:**  
> *(Dùng đúng định nghĩa đã nêu ở Mục 3.1)*  
> *"Dạ thưa Thầy/Cô, Multi-Head Attention là thành phần nội tại bên trong mỗi khối Transformer (gồm 8-16 heads) để học mối quan hệ ngữ cảnh giữa các token. Còn đề tài của em đề xuất Multi-Task Output Heads là hai nhánh nơ-ron độc lập ở tầng đầu ra cuối cùng: một nhánh làm nhiệm vụ phân loại xu hướng (MLP Classification Head) và một nhánh làm nhiệm vụ sinh văn bản tự hồi quy (Language Model Head). Đây là thiết kế đa tác vụ ở tầng ứng dụng, hoàn toàn khác biệt với cơ chế chú ý nội bộ."*

### Câu hỏi 5: *"Nếu mô hình dự đoán SAI xu hướng thực tế nhưng văn bản giải trình nghe rất mượt và hợp lý (Ảo giác - Hallucination), em xử lý như thế nào?"*
> **Cách trả lời:**  
> *"Dạ thưa Thầy/Cô, đây chính là lý do chúng em đề xuất hàm mất mát ràng buộc nhất quán (Consistency Loss) sử dụng mô hình NLI DeBERTa-MNLI. Mô hình NLI sẽ trực tiếp so khớp ngữ nghĩa giữa đoạn văn sinh ra và nhãn xu hướng. Nếu văn bản viết theo hướng tiêu cực mà nhãn lại là TĂNG (hoặc ngược lại), mô hình sẽ bị phạt điểm mâu thuẫn rất nặng (Contradiction Penalty). Do đó trong quá trình huấn luyện, mô hình buộc phải học cách liên kết chặt chẽ bằng chứng tài chính với quyết định xu hướng chứ không thể 'chém gió' bừa bãi."*

---

## TỔNG KẾT BẢN ĐỒ KỸ THUẬT CHO BẠN

| Thành phần | Công nghệ / Công cụ cụ thể |
| :--- | :--- |
| **Cơ sở dữ liệu** | PostgreSQL (`fin_cap` host `100.82.138.69:5432`) với 13 bảng cấu trúc |
| **Thu thập dữ liệu** | `vnstock` (VCI / KBS data feed), BCTC TCBS/CafeF, ESG VNSI HOSE |
| **Mô hình Backbone** | `Qwen/Qwen2.5-0.5B` (hoặc `meta-llama/Llama-3.2-1B`) |
| **Kỹ thuật tối ưu hóa** | QLoRA 4-bit (`bitsandbytes` + `peft`), Causal Masking |
| **Mã hóa chuỗi thời gian** | PatchTST Linear Projection + Temporal Positional Embedding |
| **Kiểm soát tính nhất quán**| `cross-encoder/nli-deberta-v3-small` (Consistency Loss) |
| **Giao diện & Dịch vụ** | FastAPI (Backend on-premise) + Streamlit (Interactive Dashboard) |

*Chúc bạn hoàn thành xuất sắc đồ án tốt nghiệp Capstone với kết quả cao nhất!*
