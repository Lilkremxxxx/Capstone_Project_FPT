# KIẾN TRÚC MÔ HÌNH VÀ BỘ CHỈ SỐ HUẤN LUYỆN
## MULTIMODAL FINANCIAL TRANSFORMER WITH EXPLAINABILITY (SCHEMA V2 & MULTITASK LOSS)

> **Trạng thái:** ĐÃ KHÓA SCHEMA (FROZEN CANONICAL DATA SCHEMA V2)  
> **Dự án:** Vietnam Stock Multimodal News & Technical Trend Prediction (`CapstoneProject`)  
> **Cập nhật:** 2026-09-28  

---

## 1. TỔNG QUAN THIẾT KẾ VÀ TƯ DUY KIẾN TRÚC

Hệ thống hướng tới giải quyết bài toán: **Dự báo xu hướng và mức sinh lời vượt trội (Excess Return / Alpha) của cổ phiếu Việt Nam kết hợp tạo lập luận giải tài chính có thể giải thích được (Grounded Financial Explainability)**.

### Vấn đề cốt lõi của các mô hình Sentiment truyền thống:
1. **Naive Sentiment Assumption:** Giả định tin tốt $\rightarrow$ giá tăng, tin xấu $\rightarrow$ giá giảm. Trong thực tế thị trường chứng khoán, cơ chế phản ánh giá chịu chi phối bởi kỳ vọng trước đó (*Priced-in*) và hiện tượng chốt lời thông tin (*Sell-on-news*).
2. **Semantic Contamination:** Crawl dữ liệu thô đưa cả thanh điều hướng (sidebar), tin doanh nghiệp khác và quảng cáo vào context, khiến transformer học nhầm thực thể chéo.
3. **Thiếu Provenance:** Trích xuất số liệu từ LLM mà không gắn liền câu nguồn gốc (*source_sentence*) dẫn đến nhầm lẫn định nghĩa kế toán nghiêm trọng (như nhầm Lợi nhuận trước thuế EBT với Lợi nhuận sau thuế EAT).
4. **Data Leakage từ Market Reaction Regime:** Nếu đưa trực tiếp phản ứng giá thực tế vào prompt hoặc dùng nhãn giải thích hậu nghiệm làm đầu vào dự báo, mô hình sẽ bị rò rỉ tương lai (*lookahead bias*).

---

## 2. FROZEN CANONICAL DATA SCHEMA (SCHEMA V2)

Dữ liệu được chuẩn hóa thành 6 khối thông tin mạch lạc, đảm bảo tính nhân quả thời gian (*causal timing*) và liên kết kế toán:

```json
{
  "news": {
    "article_id": 12345,
    "ticker": "MBB",
    "title": "MBB công bố kế hoạch kinh doanh và chia cổ tức 32% bằng cổ phiếu",
    "publish_time": "2025-04-10 17:00:00",
    "date": "2025-04-10",
    "author": "Ban biên tập Vietstock",
    "source": "vietstock",
    "url": "https://...",
    "content": "<cleaned_article_text_boilerplate_removed>",
    
    "grounded_evidence": [
      "Năm 2025, MB đặt kế hoạch lợi nhuận trước thuế 31.712 tỷ đồng, chia cổ tức tỷ lệ 35% gồm 3% tiền mặt và 32% cổ phiếu."
    ],
    "financial_mechanism": "Áp lực pha loãng cổ phiếu từ việc chia cổ tức và phát hành riêng lẻ; tác động tích cực dài hạn từ kế hoạch mua lại cổ phiếu quỹ và tăng năng lực vốn điều lệ.",

    "provenance_spans": {
      "net_profit_vnd": {
        "field": "pre_tax_profit_vnd",
        "original_field": "net_profit_vnd",
        "value": 31712000000000,
        "unit": "VND",
        "source_sentence": "Năm 2025, MB đặt kế hoạch lợi nhuận trước thuế đạt 31.712 tỷ đồng...",
        "confidence": 0.98,
        "accounting_audited": true
      },
      "stock_dividend_pct": {
        "field": "stock_dividend_pct",
        "value": 32.0,
        "unit": "%",
        "source_sentence": "...kế hoạch chia cổ tức tỷ lệ 35% (3% tiền mặt và 32% cổ phiếu)...",
        "confidence": 0.95
      }
    },

    "catalysts": {
      "primary": "corporate_action.dividend.stock_dividend",
      "secondary": [
        "earnings.financial_result.profit_growth",
        "corporate_action.dividend.cash_dividend",
        "corporate_action.treasury_buyback",
        "corporate_action.capital_increase",
        "earnings.guidance_target"
      ],
      "confidence": {
        "corporate_action.dividend.stock_dividend": 0.95,
        "corporate_action.dividend.cash_dividend": 0.85,
        "corporate_action.treasury_buyback": 0.80,
        "corporate_action.capital_increase": 0.80,
        "earnings.guidance_target": 0.75,
        "earnings.financial_result.profit_growth": 0.90
      }
    },

    "impact_dimensions": {
      "fundamental": "mixed",
      "short_term_sentiment": "positive",
      "long_term_business": "positive"
    },

    "market_context": {
      "ohlcv": {
        "open": 20.25,
        "high": 20.45,
        "low": 20.00,
        "close": 20.35,
        "volume": 24500000
      },
      "technical_features": {
        "return_1d_pct": 1.29,
        "return_5d_pct": 1.29,
        "return_20d_pct": -1.46,
        "rsi_14": 58.2,
        "vol_ratio_20d": 1.11,
        "price_vs_sma20_pct": 2.18,
        "volatility_20d": 3.27,
        "beta_60d": 1.01
      }
    },

    "causal_time": {
      "publication_time": "2025-04-26 21:02:06",
      "effective_session": "next_day_ato",
      "t0_date": "2025-04-25"
    },

    "labels": {
      "forward_return_1d": 0.64,
      "forward_return_5d": -1.27,
      "forward_return_20d": 4.45,
      "vnindex_return_5d": 1.72,
      "excess_return_5d": -2.99,
      "abnormal_return_5d": -3.01,
      "risk_adjusted_return_5d": -0.41,
      "direction": "DOWN",
      "reaction_regime": "counterfactual_sell_the_news"
    }
  }
}
```

---

## 3. THIẾT KẾ BỘ NHÃN (LABEL CONSTRUCTION)

### 3.1. Phân định Nhãn chính (Primary Targets) vs. Nhãn chẩn đoán (Auxiliary Target)

| Nhãn | Loại | Đơn vị / Miền giá trị | Vai trò học máy |
|---|---|---|---|
| `direction` | Phân loại 3 lớp | `{UP, FLAT, DOWN}` | **Primary Classification Target** |
| `excess_return_5d` | Hồi quy liên tục | $\%$ | **Primary Regression Target (Alpha vs Benchmark)** |
| `abnormal_return_5d` | Hồi quy liên tục | $\%$ | **Risk-Adjusted Alpha Target (CAPM Model)** |
| `risk_adjusted_return_5d` | Hồi quy chuẩn hóa | Số không thứ nguyên (Z-Score) | **Volatility-Scaled Return Target** |
| `reaction_regime` | Phân loại 5 lớp | `{congruent_bullish, congruent_bearish, counterfactual_sell_the_news, counterfactual_priced_in, neutral_drift}` | **Auxiliary Diagnostic Target (Phụ trợ giám sát, KHÔNG dùng làm input)** |

### 3.2. Công thức toán học tính toán Nhãn

1. **Hiệu suất tương đối so với thị trường chung (Excess Return):**
   $$\text{Excess\_Return}_{5d} = R_{i, 5d} - R_{\text{VNINDEX}, 5d}$$
   Trong đó $R_{i, 5d} = \frac{P_{i, T0+5} - P_{i, T0}}{P_{i, T0}} \times 100\%$.

2. **Lợi suất bất thường (Abnormal Return theo mô hình CAPM thị trường):**
   $$\text{Abnormal\_Return}_{5d} = R_{i, 5d} - \beta_{i, 60d} \cdot R_{\text{VNINDEX}, 5d}$$
   Trong đó $\beta_{i, 60d} = \frac{\text{Cov}(R_i, R_{\text{VNINDEX}})_{60d}}{\text{Var}(R_{\text{VNINDEX}})_{60d}}$.

3. **Lợi suất điều chỉnh rủi ro biến động (Risk-Adjusted Return):**
   $$\text{Risk\_Adjusted\_Return}_{5d} = \frac{\text{Excess\_Return}_{5d}}{\sigma_{i, 20d} \cdot \sqrt{5} + \epsilon}$$
   Với $\sigma_{i, 20d}$ là độ lệch chuẩn lợi suất hàng ngày trong 20 phiên gần nhất của cổ phiếu.

4. **Quy tắc phân lớp hướng giá (`direction`):**
   - **`UP`**: $\text{Excess\_Return}_{5d} \ge +1.0\%$
   - **`DOWN`**: $\text{Excess\_Return}_{5d} \le -1.0\%$
   - **`FLAT`**: $-1.0\% < \text{Excess\_Return}_{5d} < +1.0\%$

---

## 4. BẢN ĐỒ CƠ CHẾ PHẢN ỨNG THỊ TRƯỜNG PHẢN THỰC TẾ (COUNTERFACTUAL DYNAMICS)

Thị trường tài chính không vận hành theo logic văn học tuyến tính:

```
[Tin tức tốt] --(Thị trường hiệu quả yếm thế)--> [Priced In / Sell The News] --> Giá GIẢM
[Tin tức xấu] --(Chiết khấu quá mức trước đó)--> [Bad news digested]        --> Giá TĂNG
```

### Các ví dụ thực tế được phát hiện từ dữ liệu:
1. **Case MBB (Sell the news):**
   - **Sự kiện:** Cổ tức khủng 35% (32% cổ phiếu, 3% tiền mặt) + Lợi nhuận kỷ lục 31.712 tỷ + Kế hoạch mua 100 triệu cổ phiếu quỹ.
   - **Sentiment:** Rất tích cực (`positive`).
   - **Phản ứng giá 5 phiên:** MBB giảm $-1.27\%$, trong khi VN-Index tăng $+1.72\%$.
   - $\text{Excess\_Return}_{5d} = -2.99\% \rightarrow$ Nhãn: `DOWN` (Phản ứng: `counterfactual_sell_the_news`).
2. **Case NKG (Priced in / Bắt đáy tin xấu):**
   - **Sự kiện:** Báo lỗ quý 3 liên tiếp, ngành thép đối mặt suy thoái biên lợi nhuận.
   - **Sentiment:** Tiêu cực (`negative`).
   - **Phản ứng giá 5 phiên:** NKG tăng vọt $+4.08\%$ sau phiên công bố.
   - $\text{Excess\_Return}_{5d} = +3.52\% \rightarrow$ Nhãn: `UP` (Phản ứng: `counterfactual_priced_in`).

> [!IMPORTANT]
> **Ý nghĩa đối với Transformer:** Nếu ép mô hình học rằng "Tin tốt bắt buộc phải dự báo giá Tăng", mô hình sẽ triệt tiêu hoàn toàn khả năng nhận diện các bẫy thanh khoản (*Liquidity Traps*) và các nhịp *Sell-the-news* kinh điển của thị trường tài chính.

---

## 5. THIẾT KẾ HÀM LOSS ĐA NHIỆM (MULTITASK LOSS FORMULATION)

### 5.1. Phê phán và Bãi bỏ "Naive Consistency Loss"
- **Cách làm sai lầm:**
  $$\mathcal{L}_{\text{naive}} = \mathcal{L}_{\text{direction}} + \lambda \cdot \mathcal{L}_{\text{consistency}}$$
  với $\mathcal{L}_{\text{consistency}}$ phạt nặng trường hợp `Explanation mang tính Bullish` nhưng `Prediction = DOWN`.
- **Hệ quả tiêu cực:** Làm gãy cấu trúc học phản thực tế. Khi gặp tin tức MBB, mô hình sẽ buộc phải dự báo UP (để tránh bị phạt loss), dẫn đến sai lệch dự báo thị trường thực tế.

### 5.2. Công thức Chuẩn hóa Đa nhiệm (Corrected Multitask Loss)

Hàm loss tổng quát:
$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{direction}} + \lambda_1 \mathcal{L}_{\text{return\_regression}} + \lambda_2 \mathcal{L}_{\text{explanation\_generation}} + \lambda_3 \mathcal{L}_{\text{event\_mechanism\_alignment}}$$

```mermaid
flowchart TD
    subgraph Input ["Đầu vào đa phương thức"]
        Txt["Text & Evidence (Cleaned Article + Provenance)"]
        Tab["Market Context (T0 OHLCV + Technicals + Macro)"]
        Cat["Catalysts & Confidence Weights"]
    end

    subgraph Encoders ["Tầng Trích xuất Đặc trưng"]
        EncTxt["Vietnamese FinBERT / ModernBERT Encoder"]
        EncTab["Temporal Feature & Tabular MLP Encoder"]
        Txt --> EncTxt
        Tab --> EncTab
        Cat --> EncTxt
    end

    subgraph Fusion ["Cross-Modal Attention Fusion"]
        EncTxt & EncTab --> XAttn["Cross-Attention Layer"]
    end

    subgraph Heads ["Các Nhánh Dự báo Đa nhiệm (Prediction Heads)"]
        XAttn --> H_Dir["Direction Head (UP/DOWN/FLAT)"]
        XAttn --> H_Ret["Return Head (Excess & Abnormal Return)"]
        XAttn --> H_Expl["Explanation Decoder (Financial Mechanism)"]
        XAttn --> H_Aux["Auxiliary Diagnostic Head (Reaction Regime)"]
    end

    subgraph Losses ["Hệ thống Loss Đa nhiệm"]
        H_Dir --> L1["L_direction (Focal Cross-Entropy)"]
        H_Ret --> L2["L_return (Huber / Smooth L1 Loss)"]
        H_Expl --> L3["L_explanation (Auto-regressive Cross-Entropy)"]
        H_Expl & Cat --> L4["L_event_mechanism_alignment (Contrastive Alignment)"]
    end
```

### 5.3. Chi tiết từng thành phần Loss:

1. **Phân loại xu hướng $\mathcal{L}_{\text{direction}}$:**
   Sử dụng **Focal Loss** để khắc phục hiện tượng mất cân bằng lớp giữa các phiên biến động mạnh và các phiên tích lũy:
   $$\mathcal{L}_{\text{direction}} = -\alpha_t (1 - p_t)^\gamma \log(p_t)$$

2. **Hồi quy lợi suất vượt trội $\mathcal{L}_{\text{return\_regression}}$:**
   Sử dụng **Smooth L1 Loss (Huber Loss)** đối với `excess_return_5d` và `abnormal_return_5d` để chống nhiễu từ các phiên đột biến biên độ trần/sàn:
   $$\mathcal{L}_{\text{return\_regression}} = \text{HuberLoss}(\hat{y}_{\text{excess}}, y_{\text{excess}}) + 0.5 \cdot \text{HuberLoss}(\hat{y}_{\text{abnormal}}, y_{\text{abnormal}})$$

3. **Sinh luận giải tài chính $\mathcal{L}_{\text{explanation\_generation}}$:**
   Cross-entropy sinh ngôn ngữ tự nhiên đối với chuỗi token của `financial_mechanism`, có điều kiện hóa trên các bằng chứng thực thể đã xác thực (`grounded_evidence`):
   $$\mathcal{L}_{\text{explanation\_generation}} = -\sum_{t=1}^T \log P(w_t \mid w_{<t}, \mathbf{z}_{\text{fused}})$$

4. **Liên kết cơ chế sự kiện $\mathcal{L}_{\text{event\_mechanism\_alignment}}$ (CRITICAL):**
   **Không ép liên kết giữa Luận giải và Hướng giá**. Thay vào đó, ép biểu diễn ẩn của câu luận giải sinh ra phải có độ tương đồng cosine cao với vector biểu diễn sự kiện gốc và cấu trúc danh mục xúc tác (`catalysts`):
   $$\mathcal{L}_{\text{event\_mechanism\_alignment}} = 1 - \cos\left( \mathbf{h}_{\text{explanation}}, \sum_k w_k \mathbf{e}_{\text{catalyst}_k} \right)$$
   Điều này đảm bảo:
   - Bài báo MBB giải thích chuẩn xác rủi ro pha loãng cổ phiếu và tác động chia thưởng.
   - Nhưng nhánh `direction` vẫn tự do dự báo xu hướng `DOWN` dựa trên lực cản kỹ thuật tại vùng kháng cự $T0$ và bối cảnh thị trường chung.

---

## 6. KẾ HOẠCH HÀNH ĐỘNG TIẾP THEO (NEXT STEPS ROADMAP)

1. **Giai đoạn 1: Nâng cấp toàn diện offline cho 39.512 bài báo đã cào (0 chi phí API):**
   - Chạy engine `scripts/offline_enrichment_pipeline.py` trên toàn bộ tệp `data/format_b_results.jsonl`.
   - Kết quả xuất ra: `data/enriched_news_v2.parquet` với đầy đủ 6 khối Schema chuẩn hóa.
   - Thời gian ước tính: $\approx 65$ giây.

2. **Giai đoạn 2: Cập nhật prompt đồng bộ cho các bài báo mới:**
   - Cập nhật bộ khung prompt của `scripts/process_news_batch4.py` theo đúng cấu trúc `Schema v2` để ~19.600 bài còn lại xuất ra đồng nhất.

3. **Giai đoạn 3: Phân tích phân phối Nhãn (Label Distribution & Balance):**
   - Thống kê tỷ lệ phân bố `UP`, `DOWN`, `FLAT` trên toàn bộ tập dữ liệu 2020–2026.
   - Kiểm tra tính ổn định của phân phối excess return qua các năm biến động lớn (2021 uptrend, 2022 downtrend, 2023–2025 phục hồi).

4. **Giai đoạn 4: Xây dựng Kiến trúc Multimodal Transformer:**
   - Tích hợp PhoBERT / ModernBERT với bộ mã hóa số liệu kỹ thuật.
   - Khởi tạo quá trình huấn luyện theo cấu trúc hàm Loss đa nhiệm đã định nghĩa.
