# 🛡️ Kiến Trúc Dual-Role: Khung Phân Cụm Sự Kiện & Financial Risk Guardrail

> **Tài liệu Kỹ thuật & Đề xuất Nghiên cứu Thực nghiệm cho Đồ án Tốt nghiệp**  
> **Đề tài:** *A Multi-Task Decoder-Only Transformer for Hybrid Time-Series, Financial-Text, and ESG Data in Stock Trend Prediction and Self-Rationalization.*

---

## 📌 1. Tổng Quan Triết Lý Thiết Kế "Dual-Role" (Hai Vai Trò Trong Một)

Thay vì sử dụng các công cụ rời rạc, đồ án tích hợp một **Mô hình Encoder-Only chuyên biệt (như OpenJev / ModernBERT / DeBERTa-v3)** để đảm nhiệm đồng thời **2 mắt xích then chốt** trong toàn bộ vòng đời của hệ thống:

```mermaid
flowchart TD
    subgraph STAGE_1 ["GIAI ĐOẠN 1: TIỀN XỬ LÝ & KHAI THÁC ĐỘNG HỌC (Feature Engineering)"]
        A["62.355 Tin Tức Song Ngữ Format B<br>(2020 - Nay)"] --> B["Khóa Cứng Cửa Sổ Thời Gian<br>(Trading Session + Weekend Collapsing)"]
        B --> C["Encoder-Only Semantic Embedding<br>(OpenJev / ModernBERT / PhoBERT)"]
        C --> D["Phân Cụm Sự Kiện Đa Nguồn<br>(Semantic Event Clustering)"]
        D --> D1["1 Bài Đại Diện Chất Lượng Nhất<br>(Semantic Stream cho Backbone)"]
        D --> D2["Vector Động Học Truyền Thông<br>(Media Dynamics Stream cho MLP Head)"]
    end

    subgraph STAGE_2 ["GIAI ĐOẠN 2: HUẤN LUYỆN & TRIỂN KHAI AN TOÀN (Training & Inference)"]
        E["Decoder-Only Backbone (Qwen2.5 / LLaMA-3.2)"] --> F1["Prediction Head (MLP)<br>Dự đoán: UP / DOWN"]
        E --> F2["Explanation Head (Language)<br>Sinh giải trình tự nhiên (Self-Rationalization)"]
        F1 & F2 --> G["FROZEN ENCODER GUARDRAIL<br>(OpenJev / DeBERTa NLI)"]
        G --> H1["Lúc Train: Calibrated Consistency Loss<br>(Phạt mâu thuẫn giữa Predict & Explain)"]
        G --> H2["Lúc Inference: 3-Gate Financial Guardrail<br>(Evidence + Consistency + Confidence Gate >= 75%)"]
    end
```

---

## 🌐 2. VAI TRÒ 1: Phân Cụm Sự Kiện & Khai Thác Động Học Truyền Thông (Luồng 2)

### 2.1. Hạn chế của phương pháp Jaccard hiện tại
1. **Thiên lệch tiêu đề (Title Bias):** Jaccard 5-gram chỉ gom bài khi tiêu đề giống nhau $\ge 50\%$ và 300 ký tự đầu giống $\ge 60\%$. Nếu hai tòa báo diễn đạt khác nhau cho cùng một sự kiện kinh tế $\to$ Jaccard bỏ sót hoàn toàn.
2. **Dữ liệu thực tế:** Khiến $96.7\%$ cụm chỉ có 1 bài báo đơn lẻ, làm suy giảm giá trị tín hiệu đo lường "độ hot" truyền thông.

### 2.2. Giải pháp: Phân Cụm Ngữ Nghĩa với Ràng Buộc Thời Gian Cục Bộ
* **Ràng buộc thời gian tuyệt đối:** Chỉ cho phép gom cụm các bài báo thuộc cùng một mã cổ phiếu (`ticker`) và trong cùng một phiên giao dịch (`trading_session`).
* **Nén cuối tuần (Weekend Collapsing):** Toàn bộ tin tức dồn ứ từ **15:00 chiều Thứ 6 đến 09:00 sáng Thứ 2** được gom thành một đợt sóng thông tin duy nhất tác động lên **Phiên ATO Thứ Hai**.
* **Đo lường ngữ nghĩa:** Sử dụng Cosine Similarity giữa các vector embedding của đoạn tóm tắt `summary_en` (hoặc `summary_vi`) với ngưỡng $\text{Cosine} \ge 0.85$.

### 2.3. Khai thác 5 Biến Động Học Truyền Thông nạp vào Nhánh Tabular / MLP Head:
1. **Cường độ Chú ý Truyền thông (`log_cluster_size`):**  
   $$\text{log\_cluster\_size} = \ln(1 + M_k)$$  
   (Trong đó $M_k$ là số lượng bài báo cùng đưa tin về sự kiện). Theo lý thuyết tài chính hành vi, tin tức càng dồn dập càng kích thích dòng tiền FOMO của nhà đầu tư cá nhân.
2. **Cờ Bùng Nổ Truyền Thông (`media_burst_flag`):** Đánh dấu True nếu $M_k \ge 3$ (sự kiện chấn động).
3. **Độ Đa Dạng Nguồn Báo (`cluster_source_diversity` từ 1 $\to$ 3):** Sự kiện được cả Vietstock, CafeF và Báo Đầu Tư cùng đăng có độ xác tín cao hơn hẳn tin đồn đơn lẻ.
4. **Cờ Ngoài Giờ / Tin Dồn Ứ (`is_pre_market`):** Đánh dấu tin tức phát hành sau 15:00 chiều hoặc trong kỳ nghỉ, là động lực giải thích cho **Bước nhảy giá mở cửa ATO (Gap Open)**.
5. **Độ Trễ Lan Truyền (`cluster_time_span_h`):** Khoảng thời gian từ bài báo đầu tiên đến bài báo cuối cùng trong cụm (đo tốc độ lan truyền thông tin).

---

## ⚖️ 3. VAI TRÒ 2: Trọng Tài Kiểm Định Tính Nhất Quán & Financial Guardrail

### 3.1. Bài toán Mâu Thuẫn Trong Multi-Task Learning
Khi Decoder-Only Transformer vừa dự đoán xu hướng giá (Predict Head) vừa sinh giải trình (Explain Head), rất dễ gặp lỗi ảo giác nghiêm trọng:
* **MLP Head:** Dự đoán giá **DOWN** (Giảm).
* **Language Head:** Lại sinh văn bản khen ngợi: *"Doanh thu tăng trưởng mạnh, biên lợi nhuận mở rộng, triển vọng rất lạc quan"*.

### 3.2. Cơ Chế 3 Cửa Ải (3-Gate Decision Engine):
1. **Evidence Gate (Cửa Ải Bằng Chứng):** Phát hiện các văn bản giải trình chỉ chém gió định tính chung chung, thiếu căn cứ số liệu tài chính $\to$ Gán nhãn `__insufficient_evidence__` (tương ứng với nhãn `neutral` trong NLI).
2. **Consistency Gate (Cửa Ải Nhất Quán):** Đo lường tính đối lập giữa nhãn xu hướng và luận điểm giải trình:
   * Nếu Predict = UP và Explain = Bullish $\to$ Đồng thuận (`entailment`), Loss = 0.
   * Nếu Predict = DOWN và Explain = Bullish $\to$ Mâu thuẫn (`contradiction`), Phạt hàm mất mát nhất quán:
     $$\mathcal{L}_{consistency} = -\log P(\text{entailment} \mid E_{gen}, y_{pred})$$
3. **Confidence Gate (Cửa Ải Hiệu Chuẩn):** Chỉ kích hoạt phạt loss khi độ tin cậy được hiệu chuẩn đạt $\ge 75\%$, tránh phạt oan mô hình trong các phiên thị trường đi ngang (Sideway).

### 3.3. Lợi thế của "Frozen Oracle" (Trọng Tài Đóng Băng)
* Đóng băng hoàn toàn trọng số mô hình Guardrail trong quá trình huấn luyện mô hình chính.
* **Ý nghĩa học thuật:** Tránh hiện tượng **Reward Hacking / Model Collapse** (khi mô hình chính và mô hình chấm điểm "thông đồng" làm sai lệch không gian biểu diễn để hạ loss ảo).

---

## 🏆 4. Danh Mục Các Mô Hình Tiềm Năng Được Lựa Chọn Cho Benchmark

| Nhóm Chiến Lược | Model Name / HuggingFace ID | Số Tham Số | Đầu Vào Tối Ưu | Vai Trò 1: Gom Cụm | Vai Trò 2: Guardrail | Đánh Giá & Khuyến Nghị |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **SOTA NLI** | [`MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli`](https://huggingface.co/MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli) | **86M** | `summary_en` | Rất Tốt | Xuất Sắc | ⭐ **Lựa chọn cân bằng số 1 (Siêu nhẹ, cực nhạy logic)** |
| **SOTA NLI** | [`MoritzLaurer/DeBERTa-v3-large-mnli`](https://huggingface.co/MoritzLaurer/DeBERTa-v3-large-mnli) | **435M** | `summary_en` | Xuất Sắc | Đỉnh Cao | ⭐ **Gold Standard (Mốc đối chứng chất lượng cao nhất)** |
| **Tài Chính** | [`ProsusAI/finbert`](https://huggingface.co/ProsusAI/finbert) | **110M** | `summary_en` | Tốt | Tốt | Hiểu sâu thuật ngữ tài chính chuyên sâu tiếng Anh. |
| **Tài Chính** | [`rohanrajpal/bert-base-en-financial-nli`](https://huggingface.co/rohanrajpal/bert-base-en-financial-nli) | **110M** | `summary_en` | Khá | Tốt | Pretrained trực tiếp trên bài toán Financial NLI. |
| **ModernBERT** | [`answerdotai/ModernBERT-base`](https://huggingface.co/answerdotai/ModernBERT-base) | **149M** | `summary_en` | Xuất Sắc | Cần Zero-shot | Tốc độ suy luận nhanh nhất ($\sim 3\text{ms}$), FlashAttention-2. |
| **Đề Xuất Đề Tài**| **OpenJev (Verdict 2.0)** | **151M** | `summary_en` | Xuất Sắc | Đỉnh Cao | ⭐ **Mô hình mục tiêu đề xuất của Luận văn (Đã calibrate)** |
| **Tiếng Việt** | [`BKAI/vi-cross-encoder-large`](https://huggingface.co/BKAI/vi-cross-encoder-large) | **280M** | `summary_vi` | Tốt | Tốt | Đối chứng khả năng suy luận trực tiếp bằng tiếng Việt. |
| **Tiếng Việt** | [`Demkin/vinli-phobert-base`](https://huggingface.co/Demkin/vinli-phobert-base) | **135M** | `summary_vi` | Tốt | Khá | Baseline tiếng Việt gọn nhẹ. |

---

## 🧪 5. Kịch Bản Thực Nghiệm & Đo Lường (Benchmark Evaluation Framework)

Sau khi hoàn tất thu thập toàn bộ dữ liệu tóm tắt song ngữ, script `scripts/benchmark_event_clustering.py` sẽ thực thi đánh giá đối chuẩn theo các tiêu chí:

### 5.1. Tiêu chí Đánh giá Vai trò 1 (Phân cụm Sự kiện):
1. **Silhouette Score:** Đo độ gắn kết nội cụm và mức độ phân tách giữa các cụm sự kiện độc lập (càng gần 1 càng tốt).
2. **Ground-Truth Major Event Coverage:** Tỷ lệ gom đúng các sự kiện lớn thực tế (ví dụ: đợt phát hành cổ phiếu MBB, VJC phát hành trái phiếu, VCB chi trả cổ tức...).
3. **Downstream Predictive Power (F1 / Sharpe):** Khi nạp các biến động học `log_cluster_size` và `media_burst_flag` vào mô hình dự đoán giá, phương pháp nào nâng cao tỷ lệ dự đoán đúng xu hướng giá nhiều nhất.

### 5.2. Tiêu chí Đánh giá Vai trò 2 (Guardrail & Consistency Loss):
1. **Contradiction Detection F1-Score:** Khả năng bắt lỗi chính xác khi cố tình tạo các cặp mâu thuẫn (Predict = DOWN, Explain = Bullish).
2. **Evidence Gate Accuracy:** Khả năng nhận diện văn bản rác hoặc giải trình thiếu số liệu (dẫn chứng từ nhãn `neutral`).
3. **Inference Latency & VRAM:** Độ trễ tính toán trên GPU ($\text{ms/sample}$) nhằm khẳng định tính khả thi khi triển khai hệ thống giao dịch thời gian thực (Real-Time Financial Risk Guardrail).

---

## 💻 6. Mã Nguồn Mẫu (Ready-to-use Implementation)

```python
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification

class FinancialDualRoleEngine:
    def __init__(self, model_name: str = "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name).to(self.device)
        self.model.eval()

    # VAI TRÒ 1: TRÍCH XUẤT EMBEDDING PHỤC VỤ PHÂN CỤM SỰ KIỆN
    def get_event_embedding(self, text: str) -> torch.Tensor:
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=256).to(self.device)
        with torch.no_grad():
            outputs = self.model(**inputs, output_hidden_states=True)
            # Lấy mean pooling của last hidden state làm vector đặc trưng sự kiện
            embeddings = outputs.hidden_states[-1].mean(dim=1)
            embeddings = F.normalize(embeddings, p=2, dim=1)
        return embeddings.squeeze(0).cpu()

    # VAI TRÒ 2: KIỂM ĐỊNH NHẤT QUÁN & TÍNH LOSS GUARDRAIL
    def evaluate_guardrail(self, explanation_text: str, predicted_trend: str) -> dict:
        hypothesis = f"The stock price trend is {predicted_trend.lower()}."
        inputs = self.tokenizer(explanation_text, hypothesis, return_tensors="pt", truncation=True).to(self.device)
        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = torch.softmax(logits, dim=-1)[0]
        
        # Mapping tiêu chuẩn NLI: [contradiction, neutral, entailment]
        return {
            "is_contradictory": probs[0].item() > 0.5,
            "insufficient_evidence": probs[1].item() > 0.5,
            "consistency_score": probs[2].item(),
            "contradiction_penalty": probs[0].item()
        }
```
