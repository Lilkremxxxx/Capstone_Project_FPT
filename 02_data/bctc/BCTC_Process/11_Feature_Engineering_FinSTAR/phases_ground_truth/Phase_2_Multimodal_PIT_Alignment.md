# PHASE 2: GHÉP NỐI ĐA PHƯƠNG THỨC THEO QUY TẮC THỜI ĐIỂM (MULTIMODAL PIT ALIGNMENT)

> **Mục tiêu:** Tại mỗi điểm quan sát $(i, t)$ của bảng khung xương đã tạo ở Phase 1, thực hiện ghép nối chính xác dữ liệu từ 4 khối độc lập theo quy tắc Point-in-Time (PIT) nghiêm ngặt để đảm bảo mô hình chỉ nhìn thấy dữ kiện đã thực sự công bố trước thời điểm 15:00 ngày $t$.

---

## 1. QUY TẮC GHÉP NỐI TỪNG KHỐI DỮ LIỆU

### 1.1. Khối BCTC Quý (`financial_reports_quarterly`)
- **Vấn đề:** Trong bảng, cột `report_date` là ngày kết thúc kỳ kế toán (31/03, 30/06, 30/09, 31/12). Thực tế, doanh nghiệp cần 20 - 90 ngày sau đó mới công bố BCTC ra thị trường.
- **Quy tắc thời điểm công bố (Thông tư 96/2020/TT-BTC):**
  - Quý 1 ($Y$): Ngày khả dụng = `30/04/Y`
  - Quý 2 ($Y$ - Bán niên soát xét): Ngày khả dụng = `15/08/Y`
  - Quý 3 ($Y$): Ngày khả dụng = `30/10/Y`
  - Quý 4 ($Y$ - Kiểm toán năm): Ngày khả dụng = `30/03/(Y+1)`
- **Thuật toán ghép nối (As-of Join):**
  $$\text{BCTC}(i, t) = \arg\max_{k} \{ \text{disclosure\_date}_k \mid \text{disclosure\_date}_k \le t \}$$
- **Trường dữ liệu trích xuất:**
  - 8 chỉ số tài chính định lượng: `revenue`, `net_profit`, `gross_profit`, `operating_cash_flow`, `total_assets`, `total_liabilities`, `equity`, `roe`.
  - Văn bản phân tích: `mda_text` (tóm tắt giải trình nguyên nhân biến động lợi nhuận từ file PDF scan).

### 1.2. Khối Tin tức Tài chính (`news_train_ready`)
- **Quy tắc nhân quả ATO (15:00 Cut-off):**
  - Bài báo xuất bản $\le 15:00$ ngày $t$: Ảnh hưởng đến phiên $t$.
  - Bài báo xuất bản $> 15:00$ ngày $t$: Được đẩy sang phiên $t+1$.
- **Cửa sổ sự kiện (Event Window):** Lấy các bài báo trong khoảng $[t - 7 \text{ days}, t]$.
- **Tiêu chí lọc:** Chỉ lấy bài có `is_useful = true` (đã qua NLI đồng thuận và kiểm duyệt chống rác).
- **Trường dữ liệu trích xuất:**
  - Text tóm tắt Format B song ngữ: `sum_event_vi`, `sum_context_vi`, `sum_transmission_vi`.
  - Nhãn phân loại xúc tác: `catalyst_type`, `dim_fundamental`, `dim_short_term_sentiment`.
  - 10 float scalars số học kế toán: `feat_net_profit_vnd`, `feat_revenue_vnd`, `feat_yoy_growth_pct`, `feat_cash_dividend_pct`, `feat_stock_dividend_pct`, `feat_shares_volume`... kèm binary masks.
- **Xử lý phiên không có tin:** Điền chuỗi rỗng cho text, gán 0 cho các float scalars và bật mặt nạ `mask = 0`.

### 1.3. Khối BCTN & ESG (`esg_metrics_yearly`, `esg_addon`, `esg_evidence_units`)
- **Quy tắc thời điểm:** Báo cáo thường niên năm $Y$ chỉ được công bố sau Đại hội đồng Cổ đông thường niên (thường diễn ra vào tháng 4 năm $Y+1$). Neo mốc khả dụng là ngày `30/04/(Y+1)`.
- **Trường dữ liệu trích xuất:**
  - Điểm số ESG: `total_esg_score`, `e_score`, `s_score`, `g_score` (kèm cơ chế trần $\le 0.60$ nếu thiếu kiểm toán).
  - Chỉ tiêu định lượng: `co2_emissions_scope12`, `female_workforce_pct`, `board_independence_pct`, `is_big4_audited`.
  - Dữ kiện bằng chứng: Danh sách các đơn vị bằng chứng có số trang (`esg_evidence_units`).

### 1.4. Khối Kỹ thuật OHLCV & Vĩ mô (`stock_prices_vnstock`, `macro_indicators`)
- **Cửa sổ trượt OHLCV:** Ma trận kích thước $[60, 5]$ (60 phiên kết thúc tại phiên $t$).
  - 5 kênh chuẩn hóa: $\ln(\text{open}/\text{ref}), \ln(\text{high}/\text{ref}), \ln(\text{low}/\text{ref}), \ln(\text{close}/\text{ref}), \ln(V / \text{MA20}(V))$.
- **Biến vĩ mô:** 12 biến sạch đạt ngưỡng phủ $\ge 95\%$ (DXY, Brent, SPX, VN-Index, Lãi suất liên ngân hàng...) lấy tại mốc $14:45$ ngày $t$.

---

## 2. LƯU Ý KỸ THUẬT VÀ TỐI ƯU HÓA

1. **Bộ nhớ RAM và Định dạng lưu trữ:** Tránh lưu các cột text khổng lồ dư thừa. Chỉ trích xuất các cột chuẩn đã tinh lọc trong database.
2. **Xử lý Cold Start (Đầu giai đoạn 2020):** Các phiên đầu năm 2020 cần dữ liệu BCTC và BCTN năm 2019 để làm nền tảng. Database `fin_cap` đã có sẵn dữ liệu từ 2018-2019 nên không bị thiếu hụt.
3. **Tính nhất quán của Ticker:** Đảm bảo mã cổ phiếu (ticker) được chuẩn hóa chữ hoa (`str.upper().strip()`) xuyên suốt tất cả các bảng.

---

## 3. TIÊU CHÍ NGHIỆM THU PHASE 2
- [ ] 100% các dòng dữ liệu ghép nối tuân thủ luật $t_{\text{available}} \le t$.
- [ ] Không có giá trị vô hạn (`inf`), các ô thiếu được gán mặt nạ mask tường minh.
- [ ] Xuất file: `BCTC_Done/finstar/02_multimodal_features.parquet`.
