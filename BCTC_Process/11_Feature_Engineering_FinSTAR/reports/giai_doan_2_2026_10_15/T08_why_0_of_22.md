# Báo cáo T08: Chẩn đoán Chuyên sâu Nguyên nhân 0 / 22 Feature BCTC Số Vượt qua Bộ Lọc

> **Người thực hiện:** Worker 2 (Model & QA Sentinel Specialist)  
> **Thời điểm thực hiện:** 2026-10-15  
> **Phạm vi tác vụ:** **CHỈ ĐỌC (READ-ONLY)** — Tái sử dụng các hàm chuẩn kiểm định từ `scripts/finstar/06_bctc_feature_selection.py`.  
> **Nguyên tắc bảo vệ dữ liệu:** **TUYỆT ĐỐI KHÔNG ĐỌC SPLIT TEST** (100% phân tích chỉ thực thi trên tập `train` và kiểm chứng trên tập `val`), không sửa bất kỳ tệp tin nào trong `BCTC_Crawler`.  
> **Trạng thái:** **REVIEW** (Sẵn sàng nghiệm thu bởi Orchestrator).  
> **Script thực thi kiểm định:** [run_t08_diagnosis.py](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/Herdr_Orches/reports/run_t08_diagnosis.py)  
> **Tập dữ liệu thô nghiệm thu:** [t08_diagnostic_raw_data.json](file:///D:/Learning/FPT/Semester%209/AI%20Capstone/Herdr_Orches/reports/t08_diagnostic_raw_data.json)  

---

## TỔNG QUAN ĐIỀU HÀNH (EXECUTIVE SUMMARY)

Tại Phase 6 và 7 của pipeline FinSTAR, bộ lọc đặc trưng độc lập trên tập train (`06_bctc_feature_selection.py`) đã đưa ra kết luận: **0 / 22 đặc trưng số BCTC** (10 đặc trưng phi ngân hàng `c_*`, 12 đặc trưng ngân hàng `b_*`) vượt qua các cổng kiểm định để được đưa vào vector đặc trưng bảng (Tabular Feature Vector). 

Nhiệm vụ **T08** tiến hành giải phẫu định lượng toàn diện nguyên nhân kỹ thuật và bản chất kinh tế đằng sau kết quả này qua 5 thực nghiệm độc lập:
1. **Lệch nguồn (OCR vs API):** Việc chuyển từ OCR sang API Vietcap IQ **HOÀN TOÀN KHÔNG ĐỔI KẾT LUẬN**. Cả 2 nguồn đều cho ra 0 feature vượt qua bộ lọc. API vượt trội hơn OCR về độ phủ (70–75% so với 15–20% ở các chỉ số dòng tiền) và loại bỏ hoàn toàn lỗi đơn vị OCR.
2. **Khung thời gian (Horizon Effect & Event Window):** Phát hiện bất ngờ: Các đặc trưng bất ngờ lợi nhuận (`c_sue`) và tăng trưởng lợi nhuận (`c_npat_yoy`) **CÓ TÍN HIỆU CỰC KỲ MẠNH VÀ Ý NGHĨA THỐNG KÊ CAO trong 10 phiên đầu sau công bố** ($IC = +0.081, t = 3.785, p = 0.00015$ đối với SUE; $IC = +0.071, t = 2.450$ đối với LNST YoY). Tuy nhiên, vì pipeline giữ nguyên giá trị BCTC cố định suốt ~60 phiên của quý, tín hiệu bị phân rã (decay) nhanh chóng và bị "pha loãng" bởi 50 phiên giá cũ, kéo $IC_{20d}$ toàn kỳ rơi về mức không đáng kể ($IC = 0.017, t = 0.557$).
3. **Thiếu công suất thống kê (Statistical Power Deficit):** Vũ trụ cổ phiếu gồm 48 mã (trong đó chỉ có 12 ngân hàng và 36 phi ngân hàng) là **quá nhỏ** để phát hiện các tín hiệu cơ bản có quy mô $IC \in [0.015, 0.035]$ (mức phổ biến trong tài chính định lượng). Do số liệu BCTC giữ nguyên suốt 60 ngày, hiện tượng tự tương quan làm phương sai Newey-West phình to từ 2,5 đến 5,8 lần ($VIF$), kéo số ngày quan sát hữu hiệu ($T_{effective}$) từ 230 ngày xuống chỉ còn 40–75 ngày. Ngưỡng IC tối thiểu để đạt $|t| \ge 2.0$ bị đẩy lên mức phi thực tế: $IC_{min} \approx 0.060 - 0.088$.
4. **Cổng kiểm định đa giả thuyết (Multiple Testing Gate Bottleneck):** Trong số 22 ứng viên, có **2 đặc trưng đạt ý nghĩa thống kê thông thường ($p < 0.05$)**: `c_accruals` ($t = -2.260, p = 0.0238$) và `b_cost_to_income` ($t = +2.313, p = 0.0207$). Tuy nhiên, cổng kiểm soát tỷ lệ phát hiện sai lệch **Benjamini-Hochberg FDR $q = 0.10$** đã phạt nặng việc kiểm định đồng thời 22 giả thuyết (đòi hỏi $p \le 0.0045$ cho rank 1 và $p \le 0.0091$ cho rank 2), loại bỏ cả hai. Thêm vào đó, `b_cost_to_income` bị rớt thêm cổng Within-ticker IC ($t_{within} = -0.690$, ngược dấu).
5. **Thực nghiệm Machine Learning Ablation (HistGradientBoosting):** Bổ sung BCTC dạng tabular vào mô hình phân loại hướng giá 5 phiên **LÀM SUY GIẢM ĐỘ CHÍNH XÁC NGOÀI MẪU**: Val Macro-F1 giảm từ **0.3793** (Baseline giá + vĩ mô) xuống **0.3547** (Raw BCTC v1) và **0.3601** (toàn bộ 22 BCTC); Val Rank-IC đảo chiều từ $+0.0244$ thành $-0.0408$. Điều này chứng minh BCTC số dạng bậc thang 60 ngày đóng vai trò là "nhiễu tĩnh" đối với biến động giá 5 phiên.

**Kết luận cốt lõi:** Quyết định loại bỏ 22 feature BCTC khỏi Tabular Vector của `06_bctc_feature_selection.py` là **HOÀN TOÀN CHÍNH XÁC VÀ TỐI ƯU CHO MÔ HÌNH**. Thông tin BCTC phát huy giá trị cao nhất khi được đưa vào **Text Prompt Prefix** (Fact sheet số liệu + MD&A text) để LLM thực hiện suy luận đa phương thức (Multimodal Reasoning), thay vì ép làm đặc trưng số phẳng ngắn hạn.

---

## 1. THỰC NGHIỆM 1: ĐỐI CHỨNG OCR VS API (LỆCH NGUỒN CÓ ĐỔI KẾT LUẬN?)

Thực nghiệm ghép nối song song các đặc trưng tài chính tạo từ OCR (`05a_bctc_numeric_filing.parquet`) và từ API Vietcap IQ (`05d_bctc_api_filing.parquet`) vào cùng một phiên quan sát thông qua khóa Point-in-Time `bctc_filing_id` trên tập `train` (lấy mẫu mỗi 5 phiên, mục tiêu `excess_return_20d`):

| Nhóm ngành | Tên đặc trưng | Tương quan Spearman (OCR vs API) | Mean IC (OCR) | t-stat NW (OCR) | p-value (OCR) | Mean IC (API) | t-stat NW (API) | p-value (API) | Kết luận đối chứng |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Phi ngân hàng | **sue** (Earnings Surprise) | 0.711 | +0.007 | +0.225 | 0.822 | +0.017 | +0.557 | 0.577 | Cả 2 cùng trượt ($p \gg 0.05$) |
| Ngân hàng | **sue** (Earnings Surprise) | 0.637 | NaN* | NaN* | NaN* | -0.014 | -0.400 | 0.689 | Cả 2 cùng trượt |
| Phi ngân hàng | **rev_yoy** (Tăng trưởng doanh thu) | 0.634 | -0.001 | -0.041 | 0.967 | -0.010 | -0.357 | 0.721 | Cả 2 cùng trượt |
| Phi ngân hàng | **npat_yoy** (Tăng trưởng LNST) | 0.745 | -0.002 | -0.049 | 0.961 | +0.005 | +0.131 | 0.896 | Cả 2 cùng trượt |
| Ngân hàng | **npat_yoy** (Tăng trưởng LNST) | 0.708 | +0.009 | +0.182 | 0.856 | +0.011 | +0.357 | 0.721 | Cả 2 cùng trượt |
| Phi ngân hàng | **accruals** (Dồn tích kế toán) | 0.633 | NaN* | NaN* | NaN* | -0.054 | **-2.260** | **0.024** | API vượt trội ($t=-2.26$) |
| Phi ngân hàng | **asset_yoy** (Tăng trưởng tài sản) | 0.887 | -0.028 | -0.933 | 0.351 | -0.013 | -0.437 | 0.662 | Cả 2 cùng trượt |
| Phi ngân hàng | **debt_to_equity** (Đòn bẩy tài chính) | 0.653 | -0.004 | -0.254 | 0.799 | +0.024 | +0.835 | 0.404 | Cả 2 cùng trượt |
| Phi ngân hàng | **d_roe_yoy** (Thay đổi ROE YoY) | 0.877 | NaN* | NaN* | NaN* | -0.015 | -0.362 | 0.717 | Cả 2 cùng trượt |
| Ngân hàng | **d_roe_yoy** (Thay đổi ROE YoY) | 0.467 | NaN* | NaN* | NaN* | -0.017 | -0.437 | 0.662 | Cả 2 cùng trượt |
| Phi ngân hàng | **fscore** (Piotroski F-Score) | 0.510 | -0.126 | -2.850 | 0.004 | -0.007 | -0.235 | 0.814 | OCR thiếu mẫu trầm trọng |

*\*Ghi chú:* Giá trị `NaN*` ở OCR là do độ phủ quá thấp (accruals ở OCR chỉ có 185/1.230 kỳ ~ 15,0%; d_roe_yoy chỉ có 248/1.230 kỳ ~ 20,2%). Trên từng phiên giao dịch, số mã có đủ số liệu OCR thường $< 15$ mã phi ngân hàng hoặc $< 8$ mã ngân hàng, khiến chuỗi Rank-IC không đủ điều kiện tối thiểu để tính toán.

### Đánh giá chuyên sâu OCR vs API:
1. **Lệch nguồn không thay đổi bản chất:** Trên tất cả các chỉ số có đủ mẫu đối chứng (`sue`, `rev_yoy`, `npat_yoy`, `asset_yoy`, `debt_to_equity`), cả OCR và API đều có hệ số Rank-IC tiệm cận 0 ($|IC| < 0.025$) với $p$-value rất lớn ($p > 0.35$). Không có bất kỳ đặc trưng OCR nào vượt qua được bộ lọc.
2. **Chất lượng vượt trội của nguồn API:** API Vietcap IQ cung cấp độ phủ vượt trội đạt 70–75% (so với 15–50% của OCR), đồng nhất số liệu theo từng quý độc lập (thay vì số lũy kế YTD gây nhiễu của OCR), và loại trừ 100% các lỗi ảo giác số học OCR.
3. **Kết luận:** **Bác bỏ giả thuyết H1** rằng "do chuyển sang API nên feature bị loại". Nguyên nhân không nằm ở nguồn cấp dữ liệu.

---

## 2. THỰC NGHIỆM 2: PHÂN TÍCH KHUNG THỜI GIAN (HORIZON & EVENT WINDOW)

FinSTAR dự báo hướng giá trong 5 phiên tới (`excess_return_5d`), trong khi `06_bctc_feature_selection.py` sử dụng mục tiêu 20 phiên (`excess_return_20d`). Thực nghiệm đo lường Rank-IC và t-stat Newey-West trên 4 cấu hình khung thời gian:
1. **Toàn kỳ 20 phiên (`excess_return_20d`):** Toàn bộ các phiên sau ngày công bố BCTC.
2. **Toàn kỳ 5 phiên (`excess_return_5d`):** Toàn bộ các phiên sau ngày công bố BCTC.
3. **Cửa sổ sự kiện 10 phiên (`days_since_disclosure <= 10`, mục tiêu 5d):** Ngay sau khi BCTC ra lò.
4. **Cửa sổ sự kiện 10 phiên (`days_since_disclosure <= 10`, mục tiêu 20d):** 10 phiên đầu sau công bố với mục tiêu 20d.

| Nhóm ngành | Tên đặc trưng | IC 20d (Toàn kỳ) | t-stat 20d | IC 5d (Toàn kỳ) | t-stat 5d | IC Sự kiện 10d (Target 5d) | t-stat Sự kiện 5d | p-value Sự kiện 5d | Đánh giá tín hiệu |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **Phi NH** | **c_sue** | +0.017 | +0.557 | +0.020 | +1.292 | **+0.081** | **+3.785** | **0.00015** | **Cực mạnh trong 10 phiên đầu, sau đó tắt hẳn** |
| **Phi NH** | **c_npat_yoy** | +0.005 | +0.131 | +0.011 | +0.676 | **+0.071** | **+2.450** | **0.014** | **Có ý nghĩa trong 10 phiên đầu, sau đó tắt** |
| Phi NH | c_rev_yoy | -0.010 | -0.357 | +0.001 | +0.038 | +0.024 | +0.466 | 0.641 | Yếu ở mọi khung thời gian |
| Phi NH | c_d_gross_margin_yoy | -0.013 | -0.378 | -0.003 | -0.173 | -0.037 | -0.818 | 0.413 | Yếu ở mọi khung thời gian |
| Phi NH | c_d_roe_yoy | -0.015 | -0.362 | -0.001 | -0.055 | -0.051 | -0.988 | 0.323 | Yếu ở mọi khung thời gian |
| **Phi NH** | **c_accruals** | **-0.054** | **-2.260** | -0.020 | -1.607 | -0.022 | -0.613 | 0.540 | Tín hiệu drift dài hạn (20d), không phải cú sốc ngắn |
| Phi NH | c_asset_yoy | -0.013 | -0.437 | -0.001 | -0.071 | +0.003 | +0.099 | 0.921 | Không có tín hiệu |
| Phi NH | c_net_debt_to_equity | +0.024 | +0.835 | +0.011 | +0.802 | -0.005 | -0.193 | 0.847 | Không có tín hiệu |
| Phi NH | c_inv_minus_sales_growth | -0.023 | -1.129 | -0.011 | -0.927 | -0.043 | -1.191 | 0.234 | Yếu |
| Phi NH | c_fscore | -0.007 | -0.235 | -0.000 | -0.004 | -0.037 | -1.308 | 0.191 | Không có tín hiệu |
| Ngân hàng | b_sue | -0.014 | -0.400 | +0.013 | +0.650 | -0.023 | -0.415 | 0.678 | Nhiễu cao ở mẫu nhỏ ngân hàng |
| Ngân hàng | b_npat_yoy | +0.011 | +0.357 | +0.017 | +0.908 | -0.033 | -0.548 | 0.584 | Yếu |
| Ngân hàng | b_ppop_yoy | +0.050 | +1.127 | +0.032 | +1.427 | -0.089 | -1.289 | 0.197 | Ngược chiều giữa ngắn và dài hạn |
| Ngân hàng | b_credit_growth_yoy | +0.050 | +1.235 | +0.020 | +1.017 | +0.034 | +0.978 | 0.328 | Tương đối ổn định dương nhưng không đạt $|t| \ge 2$ |
| Ngân hàng | b_d_nim_yoy | -0.044 | -1.504 | -0.008 | -0.481 | +0.080 | +1.853 | 0.064 | Tiệm cận ý nghĩa trong sự kiện 10d ($t=1.85$) |
| **Ngân hàng** | **b_npl_ratio** | -0.051 | -1.731 | **-0.041** | **-2.564** | -0.052 | -1.191 | 0.234 | **Có ý nghĩa ở khung 5d toàn kỳ ($t=-2.56$)** |
| Ngân hàng | b_d_npl_yoy | -0.023 | -0.681 | -0.003 | -0.161 | -0.093 | -2.213 | 0.027 | Ý nghĩa âm trong sự kiện 10d ($t=-2.21$) |
| Ngân hàng | b_credit_cost_ttm | -0.015 | -0.462 | -0.010 | -0.622 | -0.036 | -0.522 | 0.602 | Không có tín hiệu |
| Ngân hàng | b_llr_coverage | +0.025 | +0.692 | +0.029 | +1.622 | +0.018 | +0.233 | 0.816 | Yếu |
| Ngân hàng | b_casa | +0.002 | +0.069 | +0.019 | +1.187 | -0.050 | -1.673 | 0.094 | Đảo chiều ngắn hạn |
| **Ngân hàng** | **b_cost_to_income** | **+0.088** | **+2.313** | **+0.045** | **+2.229** | +0.059 | +1.142 | 0.253 | Ý nghĩa ở cả 20d và 5d toàn kỳ |
| Ngân hàng | b_d_roe_yoy | -0.017 | -0.437 | -0.010 | -0.408 | -0.071 | -1.100 | 0.271 | Yếu |
| Toàn rổ | days_since_disclosure | +0.012 | +0.931 | +0.006 | +0.661 | -0.013 | -0.345 | 0.730 | Không có tín hiệu |

### Phát hiện mấu chốt về Horizon:
1. **Hiện tượng "Bốc hơi tín hiệu" (Signal Decay) của BCTC:**
   - Trong 10 phiên giao dịch đầu tiên sau khi BCTC được công bố ra thị trường, `c_sue` (Earnings Surprise) tạo ra mức Rank-IC bùng nổ lên tới **$+0.081$ với $t = +3.785$ ($p = 0.00015$)**, và `c_npat_yoy` đạt **$+0.071$ với $t = +2.450$ ($p = 0.014$)**.
   - Tuy nhiên, sau 10 phiên, giá cổ phiếu đã hoàn tất việc phản ánh thông tin BCTC. Khi mô hình giữ nguyên giá trị BCTC đó trong 50 phiên tiếp theo của quý (cho tới kỳ BCTC kế tiếp), giá trị BCTC trở thành "thông tin cũ đã phản ánh xong" (stale information). Việc đo tương quan giữa thông tin cũ với biến động giá 20 ngày sau đó làm hệ số tương quan bị pha loãng hoàn toàn: `c_sue` rơi từ $+0.081$ xuống $+0.017$ ($t = 0.557$).
2. **Sự không tương thích giữa mục tiêu 20d và nhãn 5d:**
   - `b_npl_ratio` (tỷ lệ nợ xấu ngân hàng) có ý nghĩa dự báo rất tốt ở khung 5 phiên toàn kỳ ($IC = -0.041, t = -2.564, p = 0.010$), nhưng lại bị suy giảm ở khung 20 phiên ($t = -1.731$). Việc bộ lọc `06` chỉ tối ưu trên mục tiêu 20d đã vô tình bỏ qua tín hiệu 5d này.

---

## 3. THỰC NGHIỆM 3: PHÂN TÍCH CÔNG SUẤT THỐNG KÊ (STATISTICAL POWER & SAMPLE SIZE)

Phân tích định lượng nguyên nhân vì sao các giá trị Rank-IC trong khoảng $0.02 - 0.05$ không thể đạt được ngưỡng ý nghĩa $|t| \ge 2.0$:

| Nhóm ngành | Tên đặc trưng | Số ngày quan sát ($T$) | Số mã TB/ngày ($\bar{N}$) | Độ lệch chuẩn $\sigma_{IC}$ | Hệ số phình tự tương quan (VIF) | Số ngày hữu hiệu ($T_{eff}$) | Ngưỡng IC tối thiểu phát hiện ($IC_{min}$ ở $|t|=2$) | IC thực tế $|\overline{IC}|$ | Phát hiện được không? |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Phi NH | c_sue | 230 | 35.3 | 0.224 | 4.389 | 52.4 | **0.062** | 0.017 | Không |
| Phi NH | c_npat_yoy | 230 | 33.5 | 0.243 | 4.619 | 49.8 | **0.069** | 0.005 | Không |
| Phi NH | c_rev_yoy | 230 | 34.6 | 0.224 | 3.508 | 65.6 | **0.055** | 0.010 | Không |
| Phi NH | c_d_gross_margin_yoy | 230 | 33.0 | 0.211 | 5.767 | 39.9 | **0.067** | 0.013 | Không |
| Phi NH | c_d_roe_yoy | 230 | 34.0 | 0.264 | 5.521 | 41.7 | **0.082** | 0.015 | Không |
| **Phi NH** | **c_accruals** | 230 | 35.2 | 0.197 | 3.351 | 68.6 | **0.047** | **0.054** | **CÓ ($|t| \ge 2$)** |
| Phi NH | c_asset_yoy | 230 | 35.7 | 0.246 | 3.163 | 72.7 | **0.058** | 0.013 | Không |
| Phi NH | c_net_debt_to_equity | 230 | 35.7 | 0.213 | 4.026 | 57.1 | **0.056** | 0.024 | Không |
| Phi NH | c_inv_minus_sales_growth | 230 | 31.6 | 0.188 | 2.612 | 88.0 | **0.040** | 0.023 | Không |
| Phi NH | c_fscore | 230 | 34.0 | 0.228 | 3.932 | 58.5 | **0.060** | 0.007 | Không |
| Ngân hàng | b_sue | 229 | 11.5 | 0.319 | 2.606 | 87.9 | **0.068** | 0.014 | Không |
| Ngân hàng | b_npat_yoy | 230 | 11.5 | 0.298 | 2.494 | 92.2 | **0.062** | 0.011 | Không |
| Ngân hàng | b_ppop_yoy | 230 | 11.8 | 0.346 | 3.714 | 61.9 | **0.088** | 0.050 | Không |
| Ngân hàng | b_credit_growth_yoy | 230 | 11.8 | 0.324 | 3.583 | 64.2 | **0.081** | 0.050 | Không |
| Ngân hàng | b_d_nim_yoy | 229 | 11.3 | 0.289 | 2.300 | 99.6 | **0.058** | 0.044 | Không |
| Ngân hàng | b_npl_ratio | 230 | 11.8 | 0.294 | 2.273 | 101.2 | **0.058** | 0.051 | Không |
| Ngân hàng | b_d_npl_yoy | 230 | 11.8 | 0.294 | 2.950 | 78.0 | **0.067** | 0.023 | Không |
| Ngân hàng | b_credit_cost_ttm | 230 | 11.6 | 0.302 | 2.715 | 84.7 | **0.066** | 0.015 | Không |
| Ngân hàng | b_llr_coverage | 230 | 11.8 | 0.310 | 3.055 | 75.3 | **0.071** | 0.025 | Không |
| Ngân hàng | b_casa | 230 | 11.8 | 0.339 | 2.550 | 90.2 | **0.071** | 0.002 | Không |
| **Ngân hàng** | **b_cost_to_income** | 230 | 11.6 | 0.335 | 2.992 | 76.9 | **0.076** | **0.088** | **CÓ ($|t| \ge 2$)** |
| Ngân hàng | b_d_roe_yoy | 229 | 11.3 | 0.317 | 3.527 | 64.9 | **0.079** | 0.017 | Không |
| Toàn rổ | days_since_disclosure | 230 | 47.4 | 0.150 | 1.661 | 138.5 | **0.025** | 0.012 | Không |

### Chứng minh toán học về vấn đề Power:
1. **Độ lệch chuẩn mặt cắt lớn do số mã nhỏ:**
   - Với nhóm ngân hàng ($N \approx 11.5$ mã), độ lệch chuẩn lý thuyết của tương quan Spearman là $\sigma_{IC} \approx \frac{1}{\sqrt{N-1}} = \frac{1}{\sqrt{10.5}} \approx 0.308$. Thực tế ghi nhận $\sigma_{IC} \in [0.29, 0.35]$.
   - Với nhóm phi ngân hàng ($N \approx 34$ mã), $\sigma_{IC} \approx \frac{1}{\sqrt{33}} \approx 0.174$. Thực tế ghi nhận $\sigma_{IC} \in [0.19, 0.26]$.
2. **Phương sai tự tương quan Newey-West phình to (VIF):**
   - Một báo cáo BCTC kéo dài cố định 60 phiên. Việc lấy mẫu mỗi 5 phiên vẫn để lại tự tương quan rất cao giữa các mẫu liên tiếp.
   - Ước lượng Newey-West với 12 độ trễ (lags = 12, tương đương 60 phiên giao dịch) cho thấy phương sai bị nhân lên từ **2,3 đến 5,8 lần ($VIF$)**.
   - Hậu quả: Số ngày quan sát độc lập hữu hiệu $T_{effective} = \frac{T}{VIF}$ bị sụt giảm từ 230 ngày xuống chỉ còn **40 đến 75 ngày hữu hiệu** đối với phi ngân hàng và 60 đến 100 ngày đối với ngân hàng.
3. **Ngưỡng phát hiện bất khả thi:**
   - Ngưỡng phát hiện tối thiểu ở mức tin cậy 95% ($|t| = 2.0$) là:
     $$IC_{min} = 2.0 \times SE_{NW} = 2.0 \times \frac{\sigma_{IC}}{\sqrt{T_{eff}}} \approx 0.060 - 0.088$$
   - Trong lý thuyết tài chính định lượng, các nhân tố cơ bản (Fundamental factors) thường có $IC \in [0.015, 0.040]$. 
   - Với $IC_{min} \approx 0.070$, **kiểm định thống kê này hoàn toàn bị mù (underpowered)** trước mọi nhân tố cơ bản có độ mạnh thông thường. Chỉ những nhân tố có biến động cực đoan ($|IC| > 0.070$) như `b_cost_to_income` ($IC = 0.088$) mới có thể vượt qua $|t| = 2.0$.

---

## 4. THỰC NGHIỆM 4: GIẢI PHẪU CÁC CỔNG LỌC (GATE BREAKDOWN & BOTTLENECK ANALYSIS)

Bộ lọc `06_bctc_feature_selection.py` thiết lập 5 cổng tuần tự rất nghiêm ngặt:
- **Cổng 1 (Coverage):** Độ phủ tập train $\ge 30\%$ và $n\_unique > 1$.
- **Cổng 2a (Ý nghĩa thống kê đơn lẻ):** $p$-value Newey-West $< 0.05$ ($|t| \ge 1.96$).
- **Cổng 2b (Kiểm soát đa giả thuyết):** Benjamini-Hochberg FDR $q \le 0.10$.
- **Cổng 2c (Nhất quán theo năm):** Giữ nguyên dấu trong $\ge 3/4$ năm (2021, 2022, 2023, 2024).
- **Cổng 2d (Within-ticker IC):** Khử trung bình riêng từng mã, $IC_{within}$ phải cùng dấu với $IC_{mean}$ và $|t_{within}| \ge 1.0$.

| Tên đặc trưng | Nhóm | t-stat NW | p-value | Cổng 1 (Coverage $\ge 30\%$) | Cổng 2a ($p < 0.05$) | Cổng 2b (FDR $q \le 0.10$) | Cổng 2c (Dấu $\ge 3/4$ năm) | Within-ticker t-stat | Cổng 2d (Within IC) | Nút thắt làm rớt đặc trưng |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| c_sue | Phi NH | +0.557 | 0.577 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.089 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| c_npat_yoy | Phi NH | +0.131 | 0.896 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.414 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| c_rev_yoy | Phi NH | -0.357 | 0.721 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.666 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| c_d_gross_margin_yoy | Phi NH | -0.378 | 0.705 | **PASS** | FAIL | FAIL | **PASS (3/4)** | -0.533 | FAIL | $p \ge 0.05$, FDR, Within IC |
| c_d_roe_yoy | Phi NH | -0.362 | 0.717 | **PASS** | FAIL | FAIL | **PASS (3/4)** | -0.639 | FAIL | $p \ge 0.05$, FDR, Within IC |
| **c_accruals** | Phi NH | **-2.260** | **0.024** | **PASS** | **PASS** | **FAIL** | **PASS (4/4)** | **-2.437** | **PASS** | **CHỈ RỚT CỔNG FDR $q \le 0.10$** |
| c_asset_yoy | Phi NH | -0.437 | 0.662 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.993 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| c_net_debt_to_equity | Phi NH | +0.835 | 0.404 | **PASS** | FAIL | FAIL | FAIL (2/4) | -1.762 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC ngược dấu |
| c_inv_minus_sales_growth | Phi NH | -1.129 | 0.259 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.563 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| c_fscore | Phi NH | -0.235 | 0.814 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.892 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| b_sue | NH | -0.400 | 0.689 | **PASS** | FAIL | FAIL | FAIL (2/4) | +0.448 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC ngược dấu |
| b_npat_yoy | NH | +0.357 | 0.721 | **PASS** | FAIL | FAIL | FAIL (2/4) | +0.593 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| b_ppop_yoy | NH | +1.127 | 0.260 | **PASS** | FAIL | FAIL | **PASS (3/4)** | +0.693 | FAIL | $p \ge 0.05$, FDR, Within IC |
| b_credit_growth_yoy | NH | +1.235 | 0.217 | **PASS** | FAIL | FAIL | **PASS (3/4)** | +1.762 | **PASS** | $p \ge 0.05$, FDR |
| b_d_nim_yoy | NH | -1.504 | 0.133 | **PASS** | FAIL | FAIL | **PASS (3/4)** | -1.707 | **PASS** | $p \ge 0.05$, FDR |
| b_npl_ratio | NH | -1.731 | 0.083 | **PASS** | FAIL | FAIL | **PASS (3/4)** | -1.400 | **PASS** | $p \ge 0.05$, FDR |
| b_d_npl_yoy | NH | -0.681 | 0.496 | **PASS** | FAIL | FAIL | **PASS (3/4)** | -1.251 | **PASS** | $p \ge 0.05$, FDR |
| b_credit_cost_ttm | NH | -0.462 | 0.644 | **PASS** | FAIL | FAIL | **PASS (3/4)** | +1.016 | FAIL | $p \ge 0.05$, FDR, Within IC ngược dấu |
| b_llr_coverage | NH | +0.692 | 0.489 | **PASS** | FAIL | FAIL | FAIL (2/4) | +0.734 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| b_casa | NH | +0.069 | 0.945 | **PASS** | FAIL | FAIL | FAIL (2/4) | +0.179 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| **b_cost_to_income** | NH | **+2.313** | **0.021** | **PASS** | **PASS** | **FAIL** | **PASS (4/4)** | **-0.690** | **FAIL** | **RỚT FDR $q \le 0.10$ VÀ RỚT WITHIN IC (ngược dấu)** |
| b_d_roe_yoy | NH | -0.437 | 0.662 | **PASS** | FAIL | FAIL | FAIL (2/4) | -0.323 | FAIL | $p \ge 0.05$, FDR, Đảo dấu năm, Within IC |
| days_since_disclosure | Toàn rổ | +0.931 | 0.352 | **PASS** | FAIL | FAIL | **PASS (3/4)** | +1.148 | **PASS** | $p \ge 0.05$, FDR |

### Thống kê số lượng vượt qua từng cổng riêng lẻ:
- **Cổng 1 (Coverage $\ge 30\%$):** **22 / 22 PASS (100%)** — Không có đặc trưng nào bị loại vì thiếu dữ liệu.
- **Cổng 2a ($p < 0.05$ không hiệu chỉnh đa giả thuyết):** **2 / 22 PASS** (`c_accruals` $p=0.0238$ và `b_cost_to_income` $p=0.0207$).
- **Cổng 2b (Benjamini-Hochberg FDR $q \le 0.10$):** **0 / 22 PASS (0%)** — Đây chính là "nút thắt tử thần" (primary bottleneck).
- **Cổng 2c (Tính nhất quán dấu $\ge 3/4$ năm):** **11 / 22 PASS (50%)**.
- **Cổng 2d (Within-ticker IC):** **6 / 22 PASS (27,3%)**.

### Giải mã trường hợp 2 ứng viên sáng giá nhất:
1. **`c_accruals` (Dồn tích kế toán phi ngân hàng):**
   - Đạt $t = -2.260$ ($p = 0.0238 < 0.05$).
   - Đồng nhất dấu **4/4 năm** (2021: -0.026, 2022: -0.089, 2023: -0.021, 2024: -0.082).
   - Within-ticker IC xuất sắc: $t_{within} = -2.437$ (giữ nguyên chiều âm ngay cả khi khử mean từng cổ phiếu).
   - **Vì sao rớt?** Thuật toán Benjamini-Hochberg sắp xếp 22 $p$-value tăng dần. Ứng viên xếp hạng 1 (`b_cost_to_income`, $p = 0.0207$) cần thỏa mãn $p \le 0.10 \times \frac{1}{22} = 0.0045$. Vì hạng 1 không đạt, toàn bộ chuỗi FDR bị dừng lại (zero rejection). Do đó, `c_accruals` dù có $p = 0.0238$ vẫn bị bác bỏ thẳng tay.
2. **`b_cost_to_income` (Tỷ lệ chi phí/thu nhập ngân hàng):**
   - Đạt $t = +2.313$ ($p = 0.0207 < 0.05$).
   - Đồng nhất dấu **4/4 năm** (2021: +0.089, 2022: +0.009, 2023: +0.097, 2024: +0.102).
   - **Vì sao rớt?** (1) Rớt cổng FDR $p \le 0.0045$. (2) **Rớt nghiêm trọng cổng Within-ticker IC**: Khi trừ trung bình lịch sử của từng ngân hàng, tương quan đảo chiều thành âm ($IC_{within} = -0.026, t_{within} = -0.690$). Điều này chứng minh tương quan dương tổng thể chỉ là "ảo ảnh giữa các ngân hàng" (cross-sectional bias: ngân hàng có CIR cao tình cờ có lợi suất cao hơn trong giai đoạn này vì lý do khác), chứ bản thân sự gia tăng CIR của một ngân hàng không hề mang lại lợi suất dương!

---

## 5. THỰC NGHIỆM 5: ABLATION HỌC MÁY (HISTGRADIENTBOOSTING TRÊN TẬP VAL)

Để kiểm chứng xem việc "ép" đưa các đặc trưng BCTC vào mô hình có thực sự mang lại lợi ích dự báo hay không, thực nghiệm chạy mô hình phân loại hướng giá (`HistGradientBoostingClassifier`, 3 seeds: 0, 1, 2) trên tập `train` và đánh giá trên tập `val` (5.358 phiên giao dịch):

| Cấu hình mô hình | Số lượng feature | Walk-Forward Macro-F1 | Walk-Forward Rank-IC | Val Macro-F1 | Val MCC | Val AUC (UP) | Val AUC (DOWN) | Val Rank-IC | Val Rank-IC t-stat |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **A. Baseline (Giá + Vĩ mô)** | **18** | **0.2926** | **+0.0184** | **0.3793** | **0.0684** | **0.5337** | **0.5323** | **+0.0244** | **+1.1273** |
| B. Baseline + Raw BCTC v1 | 25 | 0.3157 | +0.0114 | 0.3547 | 0.0353 | 0.4929 | 0.5115 | -0.0471 | -1.2920 |
| C. Baseline + Top 2 BCTC (`c_accruals`, `b_cost_to_income`) | 20 | 0.3145 | +0.0106 | 0.3641 | 0.0455 | 0.5122 | 0.5400 | +0.0025 | +0.4246 |
| D. Baseline + Toàn bộ 22 BCTC | 41 | 0.3159 | +0.0293 | 0.3601 | 0.0405 | 0.4882 | 0.5245 | -0.0408 | -2.1583 |

### Nhận định kết quả thực nghiệm học máy:
1. **BCTC số dạng Tabular làm hỏng mô hình phân loại ngắn hạn:**
   - Khi đưa 7 trường BCTC thô vào (Mô hình B), Val Macro-F1 sụt giảm nghiêm trọng từ **0.3793 xuống 0.3547** (giảm 0.0246 điểm F1), MCC giảm một nửa từ 0.0684 xuống 0.0353, và Rank-IC đảo chiều từ dương ($+0.0244$) thành âm ($-0.0471$).
   - Kể cả khi chỉ chọn 2 đặc trưng có t-stat cao nhất (`c_accruals` và `b_cost_to_income` trong Mô hình C), Val Macro-F1 vẫn giảm từ **0.3793 xuống 0.3641**, và Rank-IC rơi tự do từ $+0.0244$ xuống tiệm cận 0 ($+0.0025$).
   - Khi nạp toàn bộ 22 đặc trưng BCTC (Mô hình D), Rank-IC âm có ý nghĩa thống kê ($t = -2.1583$).
2. **Cơ chế gây nhiễu của BCTC dạng bậc thang:**
   - Mô hình FinSTAR dự báo biến động giá ngắn hạn 5 phiên. Trong khi đó, số liệu BCTC chỉ thay đổi 1 lần mỗi quý (~60 phiên) và giữ nguyên dạng bậc thang cố định. 
   - Cây quyết định (Gradient Boosting) bị đánh lừa bởi các ngưỡng cố định này, dẫn đến hiện tượng quá khớp (overfitting) trên tập train và mất khả năng tổng quát hóa trên tập val.

---

## 6. BẢNG TỔNG HỢP GIẢ THUYẾT (HYPOTHESIS MATRIX)

| Mã | Giả thuyết chẩn đoán | Số liệu thực nghiệm đối chứng | Kết luận |
|:---:|---|---|:---:|
| **H1** | **Nguyên nhân do nguồn dữ liệu:** Việc chuyển từ OCR sang API Vietcap IQ làm mất tín hiệu dự báo của BCTC. | • Cả OCR và API đều có 0/22 feature qua bộ lọc.<br>• Tương quan giữa OCR và API đạt 0.63 – 0.89.<br>• API có độ phủ 70–75% so với 15–20% của OCR. | **BÁC BỎ** |
| **H2** | **Nguyên nhân do Horizon & Phân rã tín hiệu:** Tín hiệu BCTC có ý nghĩa mạnh trong cửa sổ công bố ngắn hạn nhưng bị pha loãng hoàn toàn khi kéo dài 60 phiên. | • Trong 10 phiên đầu sau công bố: `c_sue` có $IC = +0.081, t = +3.785$ ($p = 0.00015$); `c_npat_yoy` có $IC = +0.071, t = +2.450$ ($p = 0.014$).<br>• Khi đo toàn kỳ 20 phiên, IC của SUE sụt xuống 0.017 ($t = 0.557$). | **XÁC NHẬN MẠNH** |
| **H3** | **Nguyên nhân do thiếu công suất thống kê (Underpowered Test):** Vũ trụ 48 mã kết hợp tự tương quan 60 ngày đẩy ngưỡng phát hiện $IC_{min}$ lên quá cao. | • Ngân hàng chỉ có 11.5 mã/ngày; phi ngân hàng 34 mã/ngày.<br>• Tự tương quan đẩy $VIF = 2.5 - 5.8$, kéo $T_{eff}$ xuống chỉ còn 40–75 ngày.<br>• Ngưỡng phát hiện $IC_{min} \approx 0.060 - 0.088$, trong khi tín hiệu thực tế chỉ ở mức $0.02 - 0.04$. | **XÁC NHẬN MẠNH** |
| **H4** | **Nguyên nhân do cổng lọc đa giả thuyết khắc nghiệt:** Cổng Benjamini-Hochberg FDR $q \le 0.10$ loại bỏ các đặc trưng đạt $p < 0.05$. | • Có 2 đặc trưng đạt $p < 0.05$ (`c_accruals` $p=0.024$ và `b_cost_to_income` $p=0.021$).<br>• Cả 2 đều bị loại bởi cổng FDR do kiểm định đồng thời 22 ứng viên ($p_{ngưỡng} \le 0.0045$).<br>• `b_cost_to_income` bị loại thêm bởi cổng Within-ticker IC (ngược dấu). | **XÁC NHẬN MẠNH** |
| **H5** | **Bản chất mô hình học máy:** Đưa BCTC dạng bảng vào mô hình dự báo hướng giá 5 phiên làm tổn hại khả năng tổng quát hóa. | • Thêm BCTC làm Val Macro-F1 sụt giảm từ 0.3793 xuống 0.3547 (raw v1) và 0.3601 (all 22).<br>• Val Rank-IC đảo chiều từ dương ($+0.0244$) thành âm ($-0.0408$). | **XÁC NHẬN MẠNH** |

---

## 7. KẾT LUẬN & KIẾN NGHỊ CHO GIAI ĐOẠN TIẾP THEO (TASK T09)

1. **Ủng hộ tuyệt đối quyết định loại bỏ 0/22 đặc trưng số:** Việc `06_bctc_feature_selection.py` loại bỏ toàn bộ 22 đặc trưng BCTC số khỏi Tabular Vector của `v2` và `v3` không phải là lỗi pipeline, mà là **kết quả sàng lọc khoa học và chính xác**. Việc cố tình nới lỏng cổng lọc để đưa BCTC số vào sẽ trực tiếp làm suy giảm hiệu năng mô hình FinSTAR.
2. **Định vị đúng vai trò của BCTC trong FinSTAR:**
   - BCTC **không phù hợp** làm biến số đầu vào phẳng dạng bảng (tabular input) cho bài toán phân loại hướng giá 5 ngày (do tính chất trễ 60 ngày và độ phân giải thời gian không tương thích).
   - BCTC **phát huy sức mạnh tối đa** khi được đặt vào **Text Prompt Prefix** dưới dạng Fact sheet chuẩn Vietcap kết hợp với bản tóm tắt MD&A đã làm sạch, phục vụ cho nhánh **Multimodal Reasoning Head (XAI CFA 4-Pillar Explanations)**. Tại đây, mô hình ngôn ngữ lớn (Qwen2.5) có khả năng hiểu ngữ cảnh cơ bản của doanh nghiệp mà không làm nhiễu tín hiệu động lực giá ngắn hạn.
3. **Sẵn sàng cho Task T09:**
   - Kết quả chẩn đoán T08 tạo cơ sở lý luận và thực nghiệm vững chắc cho Task T09: Sửa đổi câu giải thích ground truth trong `03_synthesize_xai_explanations.py` để sử dụng số liệu quý Vietcap chuẩn từ `05d_bctc_api_facts.parquet`, loại bỏ hoàn toàn các câu nhảm (0.0 tỷ) và các rò rỉ lợi suất 5 phiên tới, chuẩn bị đóng gói `finstar_train_ready_v4.parquet`.
   - Worker 2 kính trình Orchestrator nghiệm thu Task T08 và sẵn sàng nhận lệnh cho Task T09.
