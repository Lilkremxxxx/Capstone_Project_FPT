# TÀI LIỆU CHI TIẾT CƠ SỞ DỮ LIỆU DỰ ÁN CAPSTONE
**Đề tài:** Multi-Task Decoder-Only Transformer for Hybrid Data (Time Series + Financial Text + ESG)
**Hệ quản trị CSDL:** PostgreSQL (`fin_cap`) & SQLite (`capstone_crawler_dataset.sqlite`)

---

## 1. TỔNG QUAN KIẾN TRÚC DỮ LIỆU ĐA PHƯƠNG THỨC (HYBRID DATA ARCHITECTURE)

Hệ thống cơ sở dữ liệu được thiết kế chuyên biệt để nuôi dưỡng mô hình **Multi-Task Transformer**. Mô hình tiếp nhận cùng lúc 3 phương thức dữ liệu (3 modalities) tương ứng với các nhóm bảng:
1. **Modality 1 (Chuỗi thời gian giá & thanh khoản):** Dữ liệu OHLCV, giá trị khớp lệnh, giao dịch khối ngoại của từng cổ phiếu và chỉ số tham chiếu thị trường (VNINDEX).
2. **Modality 2 (Văn bản tài chính & Chỉ số cơ bản):** Báo cáo tài chính quý bao gồm cả số liệu định lượng (Doanh thu, Lợi nhuận, P/E, ROE...) và văn bản tự nhiên (Thảo luận BGĐ, Ý kiến kiểm toán, Thuyết minh BCTC).
3. **Modality 3 (Phát triển bền vững ESG):** Đánh giá các trụ cột Môi trường - Xã hội - Quản trị theo năm, tỷ lệ phát thải khí nhà kính, năng lượng tái tạo, bình đẳng giới và chuẩn mực quản trị HĐQT.

Ngoài ra, CSDL còn quản lý các bảng đầu ra suy luận của mô hình AI (`capstone_predictions`) và các bảng chiến lược tín hiệu định lượng (Intraday, Breakout, Learning-to-Rank).

```mermaid
erDiagram
    stocks ||--o{ stock_ohlc : "has price time series"
    stocks ||--o{ financial_reports_quarterly : "has quarterly reports & text"
    stocks ||--o{ esg_metrics_yearly : "has annual ESG scores"
    stocks ||--o{ capstone_predictions : "model predictions"
    vnindex_ohlc ||--o{ capstone_predictions : "market benchmark"
    stocks ||--o{ ai_signals : "generates breakout signals"
    stocks ||--o{ ltr_signals : "learning to rank scores"
    stocks ||--o{ bcd_signals : "breakdown pattern alerts"
```

---

## 2. CHI TIẾT TỪNG TABLE TRONG DATABASE

### 2.1. `stocks` — Danh mục Cổ phiếu & Thực thể Master (Universe Metadata)
- **Nhiệm vụ:** Quản lý danh sách toàn bộ các mã cổ phiếu trong vũ trụ đầu tư của dự án, lưu trữ thuộc tính định danh, thông tin niêm yết và phân loại ngành.
- **Vai trò trong hệ thống:** Là thực thể trung tâm kết nối (Foreign Key logic) với các chuỗi thời gian, báo cáo tài chính và điểm ESG.
- **Cấu trúc cột & Kiểu dữ liệu:**
  - `stock_id` (VARCHAR(10), Primary Key): Mã chứng khoán (VD: `FPT`, `HPG`, `VNM`, `ACB`).
  - `company_name` (VARCHAR(255)): Tên đầy đủ của doanh nghiệp niêm yết.
  - `exchange` (VARCHAR(10)): Sàn niêm yết (`HOSE`, `HNX`, `UPCOM`).
  - `industry_icb` (VARCHAR(100)): Phân loại ngành theo chuẩn ICB (VD: Ngân hàng, Thép, Công nghệ thông tin...).
  - `market_cap` (DOUBLE PRECISION): Giá trị vốn hóa thị trường (tính bằng tỷ VNĐ).
  - `is_vn30` (BOOLEAN): Cờ đánh dấu cổ phiếu có thuộc rổ chỉ số VN30 hay không.
  - `is_vnsi` (BOOLEAN): Cờ đánh dấu thuộc chỉ số phát triển bền vững VNSI (Vietnam Sustainability Index).
  - `created_at` (TIMESTAMP): Thời gian ghi nhận vào hệ thống.

---

### 2.2. `stock_ohlc` — Chuỗi thời gian Giá & Khối lượng (Modality 1: Price Series)
- **Nhiệm vụ:** Lưu trữ toàn bộ lịch sử biến động nến ngày (OHLCV), biên độ giá trần/sàn, giao dịch mua/bán của khối ngoại và giá trị khớp lệnh thực tế.
- **Vai trò trong mô hình:** Là dữ liệu số liên tục được chuẩn hóa đưa vào module mã hóa chuỗi thời gian (PatchTST / Time-Series Linear Projection Layer) để dự báo xu hướng tương lai.
- **Cấu trúc cột & Kiểu dữ liệu:**
  - `stock_id` (VARCHAR(10), Composite PK): Mã cổ phiếu.
  - `date` (DATE, Composite PK): Ngày giao dịch (YYYY-MM-DD).
  - `open` (DOUBLE PRECISION): Giá mở cửa.
  - `high` (DOUBLE PRECISION): Giá cao nhất trong phiên.
  - `low` (DOUBLE PRECISION): Giá thấp nhất trong phiên.
  - `close` (DOUBLE PRECISION): Giá đóng cửa khớp lệnh.
  - `adj_close` (DOUBLE PRECISION): Giá đóng cửa điều chỉnh (sau chia cổ tức/thưởng).
  - `volume` (BIGINT): Tổng khối lượng cổ phiếu khớp lệnh trong phiên.
  - `return` (DOUBLE PRECISION): Tỷ suất sinh lời theo ngày: `(close - close_prev) / close_prev`.
  - `log_return` (DOUBLE PRECISION): Lợi suất logarit: `ln(close / close_prev)`.
  - `ref_price` (DOUBLE PRECISION): Giá tham chiếu đầu ngày của sàn.
  - `ceiling_price` (DOUBLE PRECISION): Mức giá trần tối đa trong phiên (+7% HOSE, +10% HNX).
  - `floor_price` (DOUBLE PRECISION): Mức giá sàn tối thiểu trong phiên (-7% HOSE, -10% HNX).
  - `foreign_buy_vol` (BIGINT): Khối lượng cổ phiếu nhà đầu tư nước ngoài mua vào.
  - `foreign_sell_vol` (BIGINT): Khối lượng cổ phiếu nhà đầu tư nước ngoài bán ra.
  - `matched_value` (DOUBLE PRECISION): Tổng giá trị khớp lệnh trong ngày (`close * volume` theo VNĐ).

---

### 2.3. `vnindex_ohlc` — Dữ liệu Chỉ số Thị trường Toàn diện (Market Benchmark)
- **Nhiệm vụ:** Lưu chuỗi thời gian nến ngày của chỉ số VN-Index đại diện cho xu hướng chung toàn thị trường chứng khoán Việt Nam.
- **Vai trò trong mô hình:** Giúp mô hình Transformer tách bạch giữa hiệu ứng thị trường chung (Beta) và sức mạnh nội tại của từng cổ phiếu riêng lẻ (Alpha).
- **Cấu trúc cột & Kiểu dữ liệu:**
  - `date` (DATE, Primary Key): Ngày giao dịch.
  - `open`, `high`, `low`, `close` (DOUBLE PRECISION): Các mốc điểm số mở cửa, đỉnh, đáy, đóng cửa của VN-Index.
  - `volume` (BIGINT): Tổng khối lượng giao dịch trên toàn sàn HOSE.
  - `return`, `log_return` (DOUBLE PRECISION): Tỷ suất biến động điểm số chỉ số theo ngày.

---

### 2.4. `financial_reports_quarterly` — Dữ liệu Tài chính Quý & Ngữ nghĩa BCTC (Modality 2: Financial Text)
- **Nhiệm vụ:** Lưu trữ toàn bộ kết quả kinh doanh định kỳ theo quý của doanh nghiệp. Bao gồm cả các chỉ số định lượng cơ bản và các khối văn bản thuyết minh tài chính.
- **Vai trò trong mô hình:** Các cột văn bản (`mda_text`, `auditor_opinion`, `financial_notes_summary`) được đưa qua BPE Tokenizer để Transformer học biểu diễn ngữ nghĩa (Text Embeddings) và kết hợp với dữ liệu chuỗi giá.
- **Cấu trúc cột & Kiểu dữ liệu:**
  - `stock_id` (VARCHAR(10), Composite PK): Mã cổ phiếu.
  - `fiscal_year` (INTEGER, Composite PK): Năm tài chính (VD: 2023, 2024, 2025).
  - `quarter` (INTEGER, Composite PK): Quý báo cáo (1, 2, 3, 4).
  - `revenue` (DOUBLE PRECISION): Doanh thu thuần hợp nhất (VNĐ).
  - `net_profit` (DOUBLE PRECISION): Lợi nhuận sau thuế của công ty mẹ (VNĐ).
  - `pe_ratio` (DOUBLE PRECISION): Hệ số giá trên thu nhập mỗi cổ phần (P/E).
  - `pb_ratio` (DOUBLE PRECISION): Hệ số giá trên giá trị sổ sách (P/B).
  - `roe` (DOUBLE PRECISION): Tỷ suất sinh lời trên vốn chủ sở hữu (ROE %).
  - `roa` (DOUBLE PRECISION): Tỷ suất sinh lời trên tổng tài sản (ROA %).
  - `debt_to_equity` (DOUBLE PRECISION): Tỷ lệ Nợ trên Vốn chủ sở hữu (D/E).
  - `mda_text` (TEXT): Thảo luận và Phân tích của Ban Tổng Giám đốc (MD&A).
  - `auditor_opinion` (VARCHAR(255)): Ý kiến của kiểm toán viên độc lập (Chấp nhận toàn phần, Ngoại trừ...).
  - `financial_notes_summary` (TEXT): Tóm tắt các thuyết minh trọng yếu trên bảng cân đối kế toán và dòng tiền.
  - `earnings_call_summary` (TEXT): Tóm tắt nội dung hội nghị công bố kết quả kinh doanh quý.

---

### 2.5. `esg_metrics_yearly` — Dữ liệu Phát triển Bền vững (Modality 3: ESG Metrics)
- **Nhiệm vụ:** Quản lý hồ sơ phát triển bền vững theo từng năm của doanh nghiệp theo chuẩn mực Môi trường (E), Xã hội (S) và Quản trị (G).
- **Vai trò trong mô hình:** Cung cấp thông tin rủi ro phi tài chính dài hạn, giúp mô hình phân tích sức khỏe toàn diện của doanh nghiệp.
- **Cấu trúc cột & Kiểu dữ liệu:**
  - `stock_id` (VARCHAR(10), Composite PK): Mã cổ phiếu.
  - `year` (INTEGER, Composite PK): Năm đánh giá ESG.
  - `e_score` (DOUBLE PRECISION): Điểm số trụ cột Môi trường (thang 0-100).
  - `s_score` (DOUBLE PRECISION): Điểm số trụ cột Xã hội (thang 0-100).
  - `g_score` (DOUBLE PRECISION): Điểm số trụ cột Quản trị (thang 0-100).
  - `total_esg_score` (DOUBLE PRECISION): Tổng điểm ESG tổng hợp có trọng số.
  - `co2_emission_scope12` (DOUBLE PRECISION): Khối lượng phát thải khí nhà kính Scope 1 & 2 (nghìn tấn CO2e).
  - `clean_energy_ratio` (DOUBLE PRECISION): Tỷ lệ sử dụng năng lượng tái tạo / sạch (%).
  - `female_workforce_ratio` (DOUBLE PRECISION): Tỷ lệ nhân sự nữ trong toàn doanh nghiệp (%).
  - `board_independence_ratio` (DOUBLE PRECISION): Tỷ lệ thành viên Hội đồng quản trị độc lập (%).
  - `big4_audited` (BOOLEAN): Báo cáo được kiểm toán bởi nhóm Big 4 (PwC, Deloitte, EY, KPMG).
  - `sustainability_highlights` (TEXT): Văn bản mô tả tóm tắt các sáng kiến xanh và cam kết Net-Zero của công ty.

---

### 2.6. `capstone_predictions` — Đầu ra Suy luận & Đánh giá Đa nhiệm (Multi-Task Inference & Evaluation)
- **Nhiệm vụ:** Lưu trữ kết quả suy luận của mô hình Multi-Task Transformer cho từng phiên giao dịch và lưu kết quả đánh giá thực nghiệm.
- **Vai trò trong đề tài Capstone:**
  - **Task 1 Head (Classification):** Dự đoán xu hướng giá T+5, T+20 (UP / DOWN) cùng độ tin cậy (`confidence_score`).
  - **Task 2 Head (Causal LM):** Tự sinh lời giải thích bằng văn bản tự nhiên (`explanation_text`) tại sao đưa ra nhận định đó dựa trên tin tức, BCTC và chỉ báo kỹ thuật.
  - **NLI Verification:** Đo lường độ nhất quán logic (`factual_consistency_score`) qua mô hình DeBERTa NLI để tránh hiện tượng ảo giác (hallucination).
- **Cấu trúc cột & Kiểu dữ liệu:**
  - `prediction_id` (VARCHAR(64), Primary Key): Định danh duy nhất cho mỗi lượt dự đoán.
  - `stock_id` (VARCHAR(10)): Mã cổ phiếu được dự báo.
  - `inference_date` (DATE): Ngày chạy mô hình suy luận.
  - `horizon_days` (INTEGER): Khung thời gian dự báo (5 ngày, 20 ngày).
  - `predicted_direction` (VARCHAR(10)): Chiều biến động dự đoán (`UP`, `DOWN`, `SIDEWAYS`).
  - `confidence_score` (DOUBLE PRECISION): Xác suất tin cậy của Softmax output (0.0 đến 1.0).
  - `explanation_text` (TEXT): Đoạn văn bản lý giải được sinh từ Causal Language Model Head.
  - `factual_consistency_score` (DOUBLE PRECISION): Điểm kiểm định tính đúng đắn dựa trên NLI.
  - `actual_direction` (VARCHAR(10)): Kết quả thực tế thị trường sau khi hết chu kỳ T+5/T+20 (dùng để tính Accuracy, F1-Score).
  - `created_at` (TIMESTAMP): Thời điểm thực thi dự đoán.

---

### 2.7. `vn30f1m_intraday` — Dữ liệu Nến 1 Phút Phái sinh (Intraday Sentiment)
- **Nhiệm vụ:** Lưu biến động nến 1 phút của hợp đồng tương lai chỉ số VN30 (`VN30F1M`).
- **Vai trò:** Theo dõi dòng tiền của các nhà đầu tư tổ chức trong phiên, phục vụ đo lường tâm lý thị trường tức thời trước khi thị trường cơ sở đóng cửa.
- **Cấu trúc cột:** `timestamp` (TIMESTAMP, PK), `open`, `high`, `low`, `close`, `volume`, `open_interest` (OI).

---

### 2.8. Các Table Chiến lược Định lượng & Tín hiệu Bổ trợ
1. **`ai_signals`:** Lưu trữ tín hiệu giao dịch kỹ thuật mô hình Breakout/Pivot (Cột: `stock_id`, `signal_date`, `signal_type`, `entry_price`, `target_price`, `stop_loss`, `risk_reward_ratio`).
2. **`daily_signal_summary`:** Bảng tổng kết số lượng tín hiệu sinh ra hàng ngày của hệ thống.
3. **`ltr_signals`:** Lưu điểm xếp hạng các mã tiềm năng theo thuật toán Learning-to-Rank (LTR).
4. **`bcd_signals`:** Cảnh báo tín hiệu gãy nền / phân phối khối lượng lớn (Breakdown / Confirmation Detection).
5. **`trade_history` & `bcd_trade_history`:** Sổ cái ghi nhận các lệnh mô phỏng mua/bán (Paper Trading / Backtesting) để đo lường tỷ lệ thắng (Win Rate), Sharpe Ratio và Maximum Drawdown.

---

## 3. TỔNG HỢP KIỂU DỮ LIỆU & QUY ƯỚC CHUẨN TRÊN POSTGRESQL

| Kiểu dữ liệu chuẩn | Mục đích sử dụng trong CSDL | Ví dụ trường dữ liệu tiêu biểu |
| :--- | :--- | :--- |
| `VARCHAR(10)` / `VARCHAR(64)` | Mã định danh, mã chứng khoán, phân loại ngắn | `stock_id`, `exchange`, `predicted_direction` |
| `DATE` | Ngày giao dịch không chứa thành phần giờ (chuẩn ISO YYYY-MM-DD) | `date`, `inference_date` |
| `TIMESTAMP` | Thời điểm chính xác có ngày giờ | `created_at`, `timestamp` (nến 1 phút) |
| `DOUBLE PRECISION` | Số thực độ chính xác kép cho tỷ giá, điểm số, giá cổ phiếu, phần trăm | `close`, `matched_value`, `e_score`, `roe` |
| `BIGINT` | Số nguyên 64-bit cho khối lượng cổ phiếu lớn, thanh khoản sàn | `volume`, `foreign_buy_vol`, `foreign_sell_vol` |
| `BOOLEAN` | Cờ nhị phân (Đúng/Sai) | `is_vn30`, `is_vnsi`, `big4_audited` |
| `TEXT` | Khối văn bản tự nhiên dài không giới hạn độ dài | `mda_text`, `sustainability_highlights`, `explanation_text` |
