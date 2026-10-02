# TỪ ĐIỂN DỮ LIỆU CHUẨN HÓA SCHEMA V2 (CANONICAL DATA DICTIONARY)
## Tập Dữ Liệu Đích Cho Mô Hình: `data/enriched_news_v2.parquet`

> **Dự án:** Vietnam Stock Multimodal News & Technical Trend Prediction  
> **Trạng thái:** FROZEN CANONICAL DATA SCHEMA V2  
> **Cập nhật:** 2026-09-28  
> **Mục tiêu:** Tài liệu hóa toàn diện 100% các cột, trường con lồng nhau, nguồn gốc phát sinh và tác dụng kiến trúc trong mô hình Multimodal Financial Transformer with Explainability.

---

## 1. TỔNG QUAN KIẾN TRÚC TẬP DỮ LIỆU ĐÍCH

Tập dữ liệu [`data/enriched_news_v2.parquet`](file:///home/zafkiel/Workspace/CapstoneProject/data/enriched_news_v2.parquet) là điểm đến cuối cùng của toàn bộ pipeline tiền xử lý tin tức. File được thiết kế theo dạng **Feature Store Đa Phương Thức (Multimodal Feature Store)**, chuyển hóa văn bản báo chí phi cấu trúc thành dữ liệu có cấu trúc phục vụ trực tiếp cho mạng nơ-ron sâu:

```
enriched_news_v2.parquet (19 Cột Cấp 1)
├── [Khối 1: Định Danh & Nội Dung Gốc]
│   ├── article_id, ticker, title, publish_time, date, author, source, url, content, model_used
│
├── [Khối 2: Ngữ Nghĩa & Sinh Giải Trình (Explainability Head)]
│   ├── grounded_evidence       ──> Câu bằng chứng gốc (Fact)
│   └── financial_mechanism     ──> Động cơ chiến lược & Kênh truyền dẫn (Reasoning)
│
├── [Khối 3: Số Liệu Kế Toán Định Lượng & Kiểm Toán Nguồn Gốc (Tabular MLP)]
│   └── provenance_spans        ──> 21 trường số thực + source_sentence + accounting_audited
│
├── [Khối 4: Xúc Tác Sự Kiện & Phân Rã Thời Gian (Attention Priors)]
│   ├── catalysts               ──> primary, secondary, confidence weights
│   └── impact_dimensions       ──> fundamental, short_term_sentiment, long_term_business
│
├── [Khối 5: Bối Cảnh Thị Trường & Khóa Thời Gian (No-Lookahead Causal Alignment)]
│   ├── market_context          ──> T0 OHLCV + RSI14, Volatility20D, VolRatio20D, Beta60D
│   └── causal_time             ──> effective_session (ATO/ATC), t0_date
│
└── [Khối 6: Bộ Nhãn Huấn Luyện Đa Nhiệm (Multi-Task Supervision Labels)]
    ├── labels                  ──> direction, excess_return_5d (Alpha), reaction_regime...
    └── metadata                ──> is_useful, rejection_reason, clean_ratio
```

---

## 2. CHI TIẾT TỪNG TRƯỜNG DỮ LIỆU (DETAILED FIELD SPECIFICATIONS)

### KHỐI 1: ĐỊNH DANH VÀ NỘI DUNG TOÀN VĂN SẠCH (METADATA & CONTENT)

| Tên trường | Kiểu dữ liệu | Nguồn gốc / Phương thức sinh | Tác dụng đối với mô hình & Ý nghĩa | Ví dụ thực tế |
| :--- | :--- | :--- | :--- | :--- |
| `article_id` | `int64` | Định danh tự tăng duy nhất từ Master Table | Primary Key dùng để truy vết và đối soát chéo giữa các phiên bản. | `25979` |
| `ticker` | `string` | Bộ lọc cổ phiếu ban đầu (48 mã) | Token định danh cổ phiếu, nạp vào Ticker Embedding Layer của Transformer. | `"MBB"` |
| `title` | `string` | Crawler CafeF / Vietstock / TNCK | Tiêu đề bài báo, được nối vào đầu văn bản ngữ cảnh trong Text Tokenizer. | `"MB dự chia cổ tức 35% bằng cổ phiếu..."` |
| `publish_time` | `string` | Thời gian xuất bản gốc của bài báo | Mốc thời gian chính xác định dạng `YYYY-MM-DD HH:MM:SS`. | `"2025-04-10 17:00:00"` |
| `date` | `string` | Trích xuất từ `publish_time` | Ngày công bố (`YYYY-MM-DD`), dùng làm khóa Join với bảng giá `prices.parquet`. | `"2025-04-10"` |
| `author` | `string` | Bóc tách từ HTML / Gemini trích xuất | Nhận diện tác giả bài viết hoặc cơ quan báo chí phát hành (phục vụ lọc thiên kiến nguồn tin). | `"Ban biên tập Vietstock"` |
| `source` | `string` | Nguồn báo chí gốc | Phân loại nguồn tin: `vietstock`, `cafef_search`, `tinnhanhchungkhoan`. | `"vietstock"` |
| `url` | `string` | Đường link gốc của bài báo | Dùng để kiểm tra trùng lặp (Deduplication) và truy vết văn bản gốc. | `"https://vietstock.vn/..."` |
| `content` | `string` | Pipeline 4 tầng bóc tách & dọn rác | Toàn văn bài báo đã **loại bỏ 100% sidebar, mã cổ phiếu lạc quẻ và quảng cáo**. Đưa vào ModernBERT/PhoBERT Encoder. | `"Ngân hàng TMCP Quân Đội công bố..."` |
| `model_used` | `string` | Trình ghi nhận hệ thống LLM | Lưu lại phiên bản mô hình LLM và Key thực thi để đánh giá chất lượng prompt. | `"gemini-3.1-flash-lite-preview"` |

---

### KHỐI 2: NGỮ NGHĨA SỰ KIỆN & SINH GIẢI TRÌNH (EXPLAINABILITY HEAD)

Khối này giải quyết bài toán **Explainable AI (XAI)**, biến mô hình từ một "hộp đen" thành một trợ lý phân tích có khả năng lập luận:

#### 1. `grounded_evidence` (`list of strings`)
* **Nguồn gốc:** Được trích xuất trực tiếp từ Khía cạnh 1 (`su_kien_va_thuc_the`) trong Format B của Gemini.
* **Tác dụng kỹ thuật:** 
  * Đây là **Bằng chứng sự kiện (Factual Grounding)**: Chỉ chứa đúng 1–2 câu nguyên văn mô tả sự việc và số liệu cụ thể.
  * Đóng vai trò làm điều kiện tiên quyết (*Conditioning Context*) cho nhánh sinh giải trình, triệt tiêu ảo giác số liệu.
* **Ví dụ:**
  ```json
  [
    "Ngân hàng TMCP Quân Đội (MBB) công bố tài liệu ĐHĐCĐ 2025 với kế hoạch lợi nhuận trước thuế đạt 31.712 tỷ đồng (tăng gần 10%), chia cổ tức tỷ lệ 35% gồm 3% tiền mặt và 32% cổ phiếu."
  ]
  ```

#### 2. `financial_mechanism` (`string`)
* **Nguồn gốc:** Ghép từ Khía cạnh 2 (`sac_thai_chien_luoc`) + Dấu ` | ` + Khía cạnh 3 (`kenh_truyen_dan_thi_truong`) trong Format B của Gemini.
* **Tác dụng kỹ thuật:**
  * Đây là **Nhãn mục tiêu (Ground Truth) cho Explanation Head (Language Decoder)**.
  * Thay vì chỉ dự đoán tăng hay giảm, mô hình được huấn luyện bằng hàm mất mát Cross-Entropy để tự sinh ra đoạn văn giải thích cơ chế tài chính đằng sau (áp lực pha loãng cổ phiếu, chuyển dịch dòng tiền...).
* **Ví dụ:**
  ```text
  "Động thái phân bổ cổ tức tỷ lệ cao phản ánh nỗ lực củng cố bộ đệm vốn điều lệ và giữ lại dòng tiền kinh doanh | Tác động trực tiếp thông qua áp lực pha loãng cổ phiếu trong ngắn hạn trên sàn, đồng thời kích thích tâm lý dòng tiền cá nhân ưa thích cổ tức."
  ```

---

### KHỐI 3: SỐ LIỆU ĐỊNH LƯỢNG & KIỂM TOÁN NGUỒN GỐC (TABULAR MLP)

#### `provenance_spans` (`dict of objects`)
Thay vì để các con số tài chính bị bộ mã hóa từ vựng (BPE Tokenizer) băm nát thành các token vô nghĩa (`31712000000000` $\rightarrow$ `31`, `712`, `000`), khối này bóc tách số thực thô đưa thẳng vào **Tabular MLP Backbone**, đồng thời lưu câu nguồn gốc để phục vụ kiểm toán:

Mỗi trường con bên trong `provenance_spans` tuân thủ cấu trúc chuẩn:
```json
{
  "field": "pre_tax_profit_vnd",
  "original_field": "net_profit_vnd",
  "value": 31712000000000.0,
  "unit": "VND",
  "source_sentence": "Năm 2025, MB đặt kế hoạch lợi nhuận trước thuế tăng gần 10%, đạt 31.712 tỷ đồng.",
  "confidence": 0.98,
  "accounting_audited": true
}
```

* **Các trường số liệu được theo dõi:**
  * `shares_volume` (`float`): Khối lượng cổ phiếu giao dịch / phát hành / đăng ký mua bán.
  * `deal_value_vnd` (`float`): Tổng giá trị giao dịch, quy mô dự án hoặc tổng cổ tức tính bằng VNĐ.
  * `ownership_pct_target` (`float`): Tỷ lệ sở hữu dự kiến sau giao dịch (%).
  * `ownership_pct_change` (`float`): Biên độ thay đổi tỷ lệ sở hữu (%).
  * `cash_dividend_pct` (`float`): Tỷ lệ cổ tức tiền mặt so với mệnh giá 10.000đ (ví dụ: `15.0` tương ứng 1.500đ/cp).
  * `stock_dividend_pct` (`float`): Tỷ lệ cổ tức bằng cổ phiếu / thưởng cổ phiếu (%).
  * `revenue_vnd` (`float`): Doanh thu ghi nhận trong kỳ.
  * `pre_tax_profit_vnd` (`float`): **Lợi nhuận trước thuế (EBT)** – Đã qua kiểm toán phân định.
  * `net_profit_vnd` (`float`): **Lợi nhuận sau thuế (EAT / Lãi ròng)**.
  * `yoy_growth_pct` (`float`): Tốc độ tăng trưởng so với cùng kỳ năm trước (%).
  * `record_date` (`string`): Ngày đăng ký cuối cùng (`YYYY-MM-DD`).
  * `ex_rights_date` (`string`): Ngày giao dịch không hưởng quyền (`YYYY-MM-DD`).

---

### KHỐI 4: XÚC TÁC SỰ KIỆN & PHÂN RÃ ĐA CHIỀU (ATTENTION PRIORS)

#### 1. `catalysts` (`dict`)
* **Nguồn gốc:** Phân loại đa nhãn phân tầng kết hợp giữa từ khóa tiêu đề, nội dung và LLM.
* **Cấu trúc:**
  * `primary` (`string`): Nhãn sự kiện chi phối mạnh nhất (ví dụ: `corporate_action.dividend.stock_dividend`).
  * `secondary` (`list of strings`): Danh sách các sự kiện phụ xuất hiện đồng thời trong bài báo.
  * `confidence` (`dict`): Trọng số tin cậy cho từng nhãn ($0.75 \to 0.95$).
* **Tác dụng:** Dùng làm **Prior Weights** trong cơ chế Attention, giúp mô hình tập trung vào sự kiện chính mà không bị phân tán bởi các chi tiết phụ.

#### 2. `impact_dimensions` (`dict`)
* **Nguồn gốc:** Ánh xạ bản chất kinh tế sự kiện theo 3 chiều độc lập (`positive` / `negative` / `mixed` / `neutral`).
* **Cấu trúc:**
  * `fundamental`: Đánh giá tác động lên nội tại, năng lực tài chính và sức khỏe doanh nghiệp.
  * `short_term_sentiment`: Đánh giá tâm lý dòng tiền đầu cơ và hiệu ứng tâm lý lướt sóng.
  * `long_term_business`: Đánh giá triển vọng mở rộng hoạt động sản xuất kinh doanh 1–3 năm tới.
* **Tác dụng:** Xóa bỏ tư duy ngây thơ "tin tốt = giá tăng ngay". Giúp mô hình hiểu rằng tin phát hành tăng vốn ngắn hạn tạo áp lực pha loãng (`sentiment: mixed`), nhưng dài hạn là tăng quy mô vốn (`long_term_business: positive`).

---

### KHỐI 5: BỐI CẢNH THỊ TRƯỜNG & KHÓA THỜI GIAN NHÂN QUẢ (MARKET CONTEXT)

#### 1. `causal_time` (`dict`)
* **`publication_time`:** Thời điểm xuất bản bài báo.
* **`effective_session`:** Phiên giao dịch chịu hiệu lực thực tế:
  * `next_day_ato`: Tin xuất bản sau **14:45** (khi sàn HOSE/HNX đã đóng cửa) $\rightarrow$ Tác động vào phiên mở cửa ATO sáng hôm sau.
  * `intraday_or_atc`: Tin xuất bản trong giờ giao dịch $\rightarrow$ Tác động vào giá khớp lệnh phiên chiều.
* **`t0_date`:** Ngày giao dịch cơ sở hợp lệ (đã loại trừ Thứ 7, Chủ Nhật và ngày nghỉ lễ).
* **Tác dụng:** Triệt tiêu hoàn toàn **Lookahead Bias (Rò rỉ tương lai)** trong nghiên cứu định lượng.

#### 2. `market_context` (`dict`)
Cung cấp "tọa độ kỹ thuật" của cổ phiếu tại đúng thời điểm bài báo xuất hiện:
* `ohlcv`: Nến giá phiên $T0$ (`open`, `high`, `low`, `close`, `volume`).
* `technical_features`:
  * `return_1d_pct`: Biến động giá 1 ngày trước khi tin ra.
  * `return_5d_pct`: Đà tăng/giảm giá 5 phiên trước tin.
  * `return_20d_pct`: Đà tăng/giảm giá 1 tháng trước tin.
  * `rsi_14`: Chỉ số sức mạnh tương đối RSI chu kỳ 14 phiên.
  * `vol_ratio_20d`: Tỷ lệ khối lượng giao dịch $T0$ so với trung bình 20 phiên.
  * `volatility_20d`: Độ biến động giá lịch sử 20 phiên (Annualized Volatility).
  * `beta_60d`: Hệ số nhạy cảm Beta của cổ phiếu so với chỉ số VN-Index (60 phiên).
* **Tác dụng:** Giúp mô hình phân biệt: Cùng một tin chia cổ tức, nếu $RSI > 75$ (quá mua dốc đứng) thì giá sẽ bị chốt lời (**Sell the news**); nếu $RSI < 30$ (tích lũy đáy) thì giá mới bứt phá.

---

### KHỐI 6: BỘ NHÃN HUẤN LUYỆN ĐA NHIỆM (MULTI-TASK TARGETS)

Toàn bộ các nhãn trong khối này đóng vai trò là **"Đáp án chuẩn" (Ground Truth)** để tính toán hàm tổn thất đa nhiệm:

$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{direction}} + \lambda_1 \mathcal{L}_{\text{return}} + \lambda_2 \mathcal{L}_{\text{explanation}} + \lambda_3 \mathcal{L}_{\text{alignment}}$$

| Tên nhãn trong `labels` | Kiểu dữ liệu | Công thức tính toán | Vai trò trong hàm Loss |
| :--- | :--- | :--- | :--- |
| `forward_return_1d` | `float` | $\frac{P_{T0+1} - P_{T0}}{P_{T0}} \times 100\%$ | Lợi suất thực tế sau 1 phiên giao dịch. |
| `forward_return_5d` | `float` | $\frac{P_{T0+5} - P_{T0}}{P_{T0}} \times 100\%$ | Lợi suất thực tế sau 5 phiên (chu kỳ phản ánh thông tin). |
| `vnindex_return_5d` | `float` | $\frac{\text{VNINDEX}_{T0+5} - \text{VNINDEX}_{T0}}{\text{VNINDEX}_{T0}} \times 100\%$ | Biến động của chỉ số thị trường chung trong cùng 5 phiên. |
| **`excess_return_5d`** | `float` | $\text{Return}_{5d} - \text{VNINDEX\_Return}_{5d}$ | **Mục tiêu Hồi quy Alpha:** Đo lường mức sinh lời vượt trội thực tế của cổ phiếu so với thị trường chung (loại trừ nhiễu thị trường). |
| `abnormal_return_5d` | `float` | $\text{Return}_{5d} - (\beta_{60d} \cdot \text{VNINDEX\_Return}_{5d})$ | Lợi suất bất thường theo mô hình định giá tài sản vốn CAPM. |
| `risk_adjusted_return_5d`| `float` | $\frac{\text{Excess\_Return}_{5d}}{\sigma_{20d} \cdot \sqrt{5} + \epsilon}$ | Lợi suất chuẩn hóa theo độ biến động rủi ro (Z-Score). |
| **`direction`** | `string` | `UP` ($\ge +1\%$), `DOWN` ($\le -1\%$), `FLAT` | **Mục tiêu Phân loại Xu hướng Chính (Focal Cross-Entropy Loss):** 3 lớp cân bằng. |
| **`reaction_regime`** | `string` | Khớp nối giữa Lợi suất và Tâm lý tin tức | **Nhãn Chẩn đoán Phản ứng Thị trường:**<br/>• `congruent_bullish`: Tin tốt $\rightarrow$ Giá tăng mạnh.<br/>• `congruent_bearish`: Tin xấu $\rightarrow$ Giá giảm mạnh.<br/>• `counterfactual_sell_the_news`: Tin cực tốt $\rightarrow$ Giá lại giảm.<br/>• `counterfactual_priced_in`: Báo lỗ/tin xấu $\rightarrow$ Giá lại tăng.<br/>• `neutral_drift`: Tin trôi dạt bình thường. |

---

### KHỐI 7: THÔNG TIN HẬU KIỂM (METADATA)

* `raw_content_length` (`int`): Số ký tự văn bản thô khi mới cào từ web.
* `cleaned_content_length` (`int`): Số ký tự sau khi engine dọn sạch rác, sidebar và quảng cáo.
* `is_useful` (`bool`): `True` nếu bài chứa sự kiện tài chính trọng yếu; `False` nếu là tin thủ tục hành chính, PR thương hiệu.
* `rejection_reason` (`string`): Lý do từ chối cụ thể đối với các bài `is_useful=False` (dùng làm Negative Supervision để mô hình học nhận diện tin rác).

---

## 3. TỔNG KẾT BẢN ĐỒ ÁNH XẠ VÀO MÔ HÌNH HỌC SÂU

```
DỮ LIỆU INPUT                                   KIẾN TRÚC MÔ HÌNH TRANSFORMER
──────────────────────────────────────────────────────────────────────────────
content + grounded_evidence             ──>     Text Encoder (ModernBERT-151M / PhoBERT)
provenance_spans (numerical scalars)    ──>     Tabular MLP Backbone Layer
market_context (technicals + ohlcv)     ──>     Technical Feature Projection Layer
catalysts (prior weights)               ──>     Cross-Attention Weight Modulation
causal_time (t0_date, ATO/ATC)          ──>     Temporal Positional Alignment

DỮ LIỆU TARGET (GIÁM SÁT LOSS)                  ĐẦU RA CỦA MÔ HÌNH (PREDICTION HEADS)
──────────────────────────────────────────────────────────────────────────────
labels.direction                        ──>     Direction Classification Head (Focal Loss)
labels.excess_return_5d                 ──>     Alpha Regression Head (Huber Loss)
financial_mechanism                     ──>     Self-Rationalization Explanation Decoder
labels.reaction_regime                  ──>     Auxiliary Diagnostic Head
```
