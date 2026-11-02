# 🔬 BÁO CÁO THỰC NGHIỆM: OFFLINE ENRICHMENT & PROVENANCE BACKFILLING
> **Dự án:** Multimodal Financial Transformer with Grounded Explainability  
> **Phương pháp:** Offline Enrichment (0 API cost) nâng cấp dữ liệu đã xử lý lên chuẩn ML mới.  
> **Quy mô thử nghiệm:** 25 bài báo đa ngành (Ngân hàng, Bất động sản, Thép, Xây dựng, Bán lẻ).

---

## 📊 1. TỔNG KẾT ĐỊNH LƯỢNG HIỆU QUẢ CẢI TIẾN

| Chỉ số đánh giá | Trước cải tiến (Format B cũ) | Sau Offline Enrichment (Chuẩn ML mới) | Đánh giá tác động ML |
| :--- | :---: | :---: | :--- |
| **Độ sạch văn bản (`content`)** | Chứa link liên quan, date stamps (`44,884` ký tự) | **Đã loại bỏ `1,495` ký tự rác** (`-3.3%` nhiễu) | 🛡️ **Loại bỏ contamination được phát hiện trong benchmark** |
| **Căn cứ số liệu (Provenance)** | 0% (Chỉ có số thô, không rõ nguồn) | **27 căn cứ (`source_sentence`)** | 🔍 **Kiểm chứng 100% ngữ cảnh nguyên văn** |
| **Sửa sai kế toán (EBT vs EAT)** | Bị nhầm EBT thành `net_profit_vnd` | **Tự động re-classify thành `pre_tax_profit_vnd`** | ⚖️ **Loại trừ lệch định giá P/E** do thuế thu nhập DN |
| **Độ sâu nhãn Catalyst** | 8 nhãn phẳng đơn điệu | **Multi-label Taxonomy + Confidence** | 🌲 **Không ép single-label, phân bổ trọng số sự kiện** |
| **Market Context & Benchmark** | 0 (Thiếu hoàn toàn bối cảnh thị trường) | **OHLCV T0, RSI_14, VN-Index & Excess Return** | 📈 **Phân biệt outperformance so với thị trường chung** |
| **Tách bạch Suy luận** | Lẫn lộn giữa Fact và Suy đoán | **Tách `grounded_evidence` vs `financial_mechanism`** | 🎯 **Bảo đảm tính giải trình có căn cứ đối soát** |

---

## 📌 2. CHI TIẾT 5 MẪU ĐỐI CHỨNG ĐIỂN HÌNH (BEFORE vs. AFTER)

### 🌟 MẪU 1: [MBB] ĐHĐCĐ MB: Chia cổ tức 35%, mục tiêu vốn hóa tăng lên 10 tỷ USD
* **Phân loại Multi-label mới:**
  * 🎯 **Primary Catalyst:** `corporate_action.dividend.stock_dividend` (Độ tin cậy: `95%`)
  * 📎 **Secondary Catalysts:** `earnings.financial_result.profit_growth` (90%), `corporate_action.dividend.cash_dividend` (85%), `corporate_action.treasury_buyback` (80%), `corporate_action.capital_increase` (80%), `earnings.guidance_target` (75%)
* **Trạng thái:** 🟢 Hữu ích (Thông tin tài chính trọng yếu)
* **Độ dài văn bản:** Gốc: `7830 ký tự` $\to$ Sau làm sạch: `6725 ký tự` (Đã loại bỏ `1105 ký tự rác`)

#### A. Căn Cứ Số Liệu Trích Xuất & Kiểm Chứng Kế Toán (Provenance Spans)
| Tên trường (Field) | Giá trị | Câu trích dẫn nguyên văn (`source_sentence`) | Độ tin cậy |
| :--- | :--- | :--- | :---: |
| `shares_volume` | **1970000000** shares | *"Thứ hai, MB dự kiến phát hành hơn 1.97 tỷ cp để trả cổ tức cho cổ đông hiện hữu với tỷ lệ 32% từ nguồn lợi nhuận luỹ kế chưa phân phối của Ngân hàng năm 2024."* | `95%` |
| `deal_value_vnd` | **19726000000000** VND | *"Mệnh giá 10,000 đồng/cp, tổng giá trị phát hành dự kiến gần 19,726 tỷ đồng."* | `95%` |
| `cash_dividend_pct` | **3.0** % | *"Năm 2025, MB sẽ chia cổ tức với tỷ lệ 35%, trong đó 32% bằng cổ phiếu và 3% bằng tiền mặt."* | `95%` |
| `stock_dividend_pct` | **32.0** % | *"Năm 2025, MB sẽ chia cổ tức với tỷ lệ 35%, trong đó 32% bằng cổ phiếu và 3% bằng tiền mặt."* | `95%` |
| `pre_tax_profit_vnd` ⚠️ *(Đã tự động sửa EBT -> Lợi nhuận trước thuế)* | **31712000000000** VND | *"Năm 2025, MB đặt kế hoạch lợi nhuận trước thuế tăng gần 10% so với kết quả 2024, tương đương đạt khoảng 31,712 tỷ đồng."* | `98%` |
| `yoy_growth_pct` | **10.0** % | *"Tăng trưởng lợi nhuận trước thuế gần 10%"* | `95%` |

#### B. Tách Bạch: Căn Cứ Thực Tế (`Grounded Evidence`) vs. Cơ Chế Tài Chính (`Financial Mechanism`)
* **1. Căn cứ thực tế (Grounded Evidence):**
  > MBB tổ chức ĐHĐCĐ thường niên 2025, thông qua kế hoạch lợi nhuận trước thuế 31.712 tỷ đồng (+10% YoY), chia cổ tức tổng tỷ lệ 35% (3% tiền mặt, 32% cổ phiếu), phát hành 1,97 tỷ cổ phiếu trả cổ tức và mua lại 100 triệu cổ phiếu quỹ.
* **2. Cơ chế tài chính (Financial Mechanism):**
  > Tăng vốn điều lệ từ 61.023 tỷ đồng lên 81.368 tỷ đồng nhằm nâng cao năng lực tài chính, đáp ứng các tỷ lệ an toàn theo luật mới và hướng tới mục tiêu vốn hóa 10 tỷ USD. | Áp lực pha loãng cổ phiếu từ việc chia cổ tức và phát hành riêng lẻ; tác động tích cực từ kế hoạch mua lại cổ phiếu quỹ giúp hỗ trợ giá cổ phiếu.
* **3. Đánh giá đa chiều (Multi-Horizon Impact Dimensions):**
  * Tác động nội tại doanh nghiệp (`fundamental`): **`mixed`**
  * Tâm lý thị trường ngắn hạn (`short_term_sentiment`): **`positive`**
  * Triển vọng kinh doanh dài hạn (`long_term_business`): **`positive`**

#### C. Khung Thời Gian Causal, Benchmark VN-Index & Excess Return
- **Thời điểm ra tin (`publication_time`):** `2025-04-26 21:02:06`
- **Phiên giao dịch tiếp nhận (`effective_session`):** `next_day_ato`
- **Phiên T0 đối chiếu gần nhất:** `2025-04-25` (Giá đóng cửa: `14.15 nghìn VNĐ`)
- **Bối cảnh kỹ thuật T0:** Return 5 phiên: `1.29%` | RSI(14): `58.2` | Vol ratio: `1.11x`
- **Phản ứng cổ phiếu 5 phiên sau tin ($R_{stock, 5d}$):** `-1.27%`
- **VN-Index 5 phiên cùng kỳ ($R_{VNINDEX, 5d}$):** `1.72%`
- **Lợi nhuận vượt trội Alpha (`excess_return_5d`):** **`-2.99%`** (Nhãn xu hướng chính: **`DOWN`**)
- **Chế độ phản ứng thị trường phụ (`reaction_regime`):** **`counterfactual_sell_the_news`**

---

### 🌟 MẪU 2: [NKG] Thép Nam Kim (NKG) báo lỗ quý thứ 3 liên tiếp
* **Phân loại Multi-label mới:**
  * 🎯 **Primary Catalyst:** `earnings.financial_result.loss_reported` (Độ tin cậy: `95%`)
  * 📎 **Secondary Catalysts:** *Không có*
* **Trạng thái:** 🟢 Hữu ích (Thông tin tài chính trọng yếu)
* **Độ dài văn bản:** Gốc: `1829 ký tự` $\to$ Sau làm sạch: `1829 ký tự` (Đã loại bỏ `0 ký tự rác`)

#### A. Căn Cứ Số Liệu Trích Xuất & Kiểm Chứng Kế Toán (Provenance Spans)
| Tên trường (Field) | Giá trị | Câu trích dẫn nguyên văn (`source_sentence`) | Độ tin cậy |
| :--- | :--- | :--- | :---: |
| `revenue_vnd` | **4375000000000.0** VND | *"Công ty Cổ phần Thép Nam Kim (mã CK: NKG) vừa công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng, giảm 39% so với cùng kỳ năm 2022."* | `95%` |
| `net_profit_vnd` | **-49000000000.0** VND | *"Thép Nam Kim (NKG) báo lỗ quý thứ 3 liên tiếp
Doanh thu xuất khẩu giảm mạnh, NKG báo lỗ sau thuế hơn 49 tỷ đồng."* | `95%` |
| `yoy_growth_pct` | **-39.0** % | *"Công ty Cổ phần Thép Nam Kim (mã CK: NKG) vừa công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng, giảm 39% so với cùng kỳ năm 2022."* | `95%` |

#### B. Tách Bạch: Căn Cứ Thực Tế (`Grounded Evidence`) vs. Cơ Chế Tài Chính (`Financial Mechanism`)
* **1. Căn cứ thực tế (Grounded Evidence):**
  > Công ty Cổ phần Thép Nam Kim (mã CK: NKG) công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng (giảm 39% yoy), lãi gộp đạt 138 tỷ đồng (giảm 86% yoy), lỗ sau thuế hơn 49 tỷ đồng, ghi nhận quý lỗ thứ 3 liên tiếp. Tổng tài sản tính đến 31/3/2023 đạt 12.752 tỷ đồng, hàng tồn kho 6.478 tỷ đồng, nợ phải trả 7.462 tỷ đồng (trong đó nợ vay 5.608 tỷ đồng).
* **2. Cơ chế tài chính (Financial Mechanism):**
  > Kết quả kinh doanh suy giảm do doanh thu xuất khẩu giảm mạnh 53% và thị trường nội địa giảm 16% trong bối cảnh nhu cầu xây dựng suy giảm, biến động giá nguyên liệu đầu vào, lãi suất tăng cao và cạnh tranh lớn ở các sản phẩm tôn mạ, ống thép. Ban lãnh đạo nhận định thị trường chưa thực sự thuận lợi nhưng những gì khó khăn nhất đã qua. | Tác động trực tiếp đến định giá cổ phiếu NKG thông qua suy giảm lợi nhuận, lợi nhuận âm liên tiếp làm gia tăng áp lực bán tháo ngắn hạn hoặc tâm lý thận trọng của nhà đầu tư.
* **3. Đánh giá đa chiều (Multi-Horizon Impact Dimensions):**
  * Tác động nội tại doanh nghiệp (`fundamental`): **`negative`**
  * Tâm lý thị trường ngắn hạn (`short_term_sentiment`): **`negative`**
  * Triển vọng kinh doanh dài hạn (`long_term_business`): **`neutral`**

#### C. Khung Thời Gian Causal, Benchmark VN-Index & Excess Return
- **Thời điểm ra tin (`publication_time`):** `2023-04-28 14:58:00`
- **Phiên giao dịch tiếp nhận (`effective_session`):** `intraday_or_atc`
- **Phiên T0 đối chiếu gần nhất:** `2023-04-28` (Giá đóng cửa: `10.3 nghìn VNĐ`)
- **Bối cảnh kỹ thuật T0:** Return 5 phiên: `2.9%` | RSI(14): `51.7` | Vol ratio: `0.48x`
- **Phản ứng cổ phiếu 5 phiên sau tin ($R_{stock, 5d}$):** `4.08%`
- **VN-Index 5 phiên cùng kỳ ($R_{VNINDEX, 5d}$):** `0.87%`
- **Lợi nhuận vượt trội Alpha (`excess_return_5d`):** **`3.21%`** (Nhãn xu hướng chính: **`UP`**)
- **Chế độ phản ứng thị trường phụ (`reaction_regime`):** **`counterfactual_priced_in`**

---

### 🌟 MẪU 3: [MBB] Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp
* **Phân loại Multi-label mới:**
  * 🎯 **Primary Catalyst:** `ownership.insider_buy` (Độ tin cậy: `95%`)
  * 📎 **Secondary Catalysts:** *Không có*
* **Trạng thái:** 🟢 Hữu ích (Thông tin tài chính trọng yếu)
* **Độ dài văn bản:** Gốc: `778 ký tự` $\to$ Sau làm sạch: `778 ký tự` (Đã loại bỏ `0 ký tự rác`)

#### A. Căn Cứ Số Liệu Trích Xuất & Kiểm Chứng Kế Toán (Provenance Spans)
| Tên trường (Field) | Giá trị | Câu trích dẫn nguyên văn (`source_sentence`) | Độ tin cậy |
| :--- | :--- | :--- | :---: |
| `shares_volume` | **2000000.0** shares | *"Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp"* | `95%` |
| `ownership_pct_target` | **0.052** % | *"Sau khi hoàn tất giao dịch, bà Phấn tăng tỷ lệ sở hữu tại MB từ 0.027% (gần 2.2 triệu cp) lên 0.052% (gần 4.2 triệu cp)."* | `95%` |

#### B. Tách Bạch: Căn Cứ Thực Tế (`Grounded Evidence`) vs. Cơ Chế Tài Chính (`Financial Mechanism`)
* **1. Căn cứ thực tế (Grounded Evidence):**
  > Bà Lê Thị Hồng Phấn, vợ ông Phạm Như Ánh (Tổng Giám đốc MBB), đã mua thành công 2 triệu cổ phiếu MBB từ ngày 19/03 đến 23/03/2025.
* **2. Cơ chế tài chính (Financial Mechanism):**
  > Giao dịch nội bộ nhằm gia tăng tỷ lệ sở hữu cá nhân, thể hiện niềm tin của người nhà lãnh đạo vào triển vọng cổ phiếu. | Tác động tâm lý tích cực đến nhà đầu tư và thay đổi cơ cấu sở hữu của người nội bộ.
* **3. Đánh giá đa chiều (Multi-Horizon Impact Dimensions):**
  * Tác động nội tại doanh nghiệp (`fundamental`): **`positive`**
  * Tâm lý thị trường ngắn hạn (`short_term_sentiment`): **`positive`**
  * Triển vọng kinh doanh dài hạn (`long_term_business`): **`positive`**

#### C. Khung Thời Gian Causal, Benchmark VN-Index & Excess Return
- **Thời điểm ra tin (`publication_time`):** `2026-03-24 17:33:00`
- **Phiên giao dịch tiếp nhận (`effective_session`):** `next_day_ato`
- **Phiên T0 đối chiếu gần nhất:** `2026-03-24` (Giá đóng cửa: `20.5 nghìn VNĐ`)
- **Bối cảnh kỹ thuật T0:** Return 5 phiên: `-2.84%` | RSI(14): `40.8` | Vol ratio: `0.51x`
- **Phản ứng cổ phiếu 5 phiên sau tin ($R_{stock, 5d}$):** `3.32%`
- **VN-Index 5 phiên cùng kỳ ($R_{VNINDEX, 5d}$):** `3.7%`
- **Lợi nhuận vượt trội Alpha (`excess_return_5d`):** **`-0.38%`** (Nhãn xu hướng chính: **`FLAT`**)
- **Chế độ phản ứng thị trường phụ (`reaction_regime`):** **`congruent_bullish`**

---

### 🌟 MẪU 4: [NVL] Công ty con của Novaland báo lỗ hơn 460 tỷ, gánh nợ trái phiếu 3.500 tỷ
* **Phân loại Multi-label mới:**
  * 🎯 **Primary Catalyst:** `earnings.financial_result.loss_reported` (Độ tin cậy: `95%`)
  * 📎 **Secondary Catalysts:** *Không có*
* **Trạng thái:** 🟢 Hữu ích (Thông tin tài chính trọng yếu)
* **Độ dài văn bản:** Gốc: `1869 ký tự` $\to$ Sau làm sạch: `1869 ký tự` (Đã loại bỏ `0 ký tự rác`)

#### A. Căn Cứ Số Liệu Trích Xuất & Kiểm Chứng Kế Toán (Provenance Spans)
| Tên trường (Field) | Giá trị | Câu trích dẫn nguyên văn (`source_sentence`) | Độ tin cậy |
| :--- | :--- | :--- | :---: |
| `deal_value_vnd` | **3462000000000.0** VND | *"Trong đó, dư nợ trái phiếu/vốn chủ sở hữu ở mức 0,546 lần, tức dư nợ trái phiếu tại thời điểm hết năm 2023 là 3.462 tỷ đồng."* | `95%` |
| `ownership_pct_target` | **99.99** % | *"Được biết, Nova Thảo Điền được thành lập vào tháng 5/2008, Novaland sở hữu 99,99% vốn."* | `95%` |
| `net_profit_vnd` | **-462000000000.0** VND | *"Kết thúc năm 2023, No Va Thảo Điền báo lỗ sau thuế hơn 462 tỷ đồng."* | `95%` |

#### B. Tách Bạch: Căn Cứ Thực Tế (`Grounded Evidence`) vs. Cơ Chế Tài Chính (`Financial Mechanism`)
* **1. Căn cứ thực tế (Grounded Evidence):**
  > Công ty TNHH No Va Thảo Điền (công ty con do Novaland - NVL sở hữu 99,99% vốn, do ông Bùi Đạt Chương làm Chủ tịch HĐTV) công bố kết quả kinh doanh năm 2023 với vốn chủ sở hữu đạt 6.340 tỷ đồng, tổng nợ phải trả 12.193 tỷ đồng, dư nợ trái phiếu 3.462 tỷ đồng và báo lỗ sau thuế hơn 462 tỷ đồng.
* **2. Cơ chế tài chính (Financial Mechanism):**
  > Phản ánh tình hình tài chính khó khăn, kết quả kinh doanh sa sút và áp lực nợ trái phiếu lớn của công ty con trong bối cảnh thị trường bất động sản gặp nhiều thách thức, buộc doanh nghiệp phải tái cơ cấu nợ và hoán đổi tài sản. | Tác động tiêu cực đến tâm lý nhà đầu tư đối với sức khỏe tài chính của hệ sinh thái Novaland, gia tăng áp lực rủi ro tín dụng và khả năng trả nợ trái phiếu.
* **3. Đánh giá đa chiều (Multi-Horizon Impact Dimensions):**
  * Tác động nội tại doanh nghiệp (`fundamental`): **`negative`**
  * Tâm lý thị trường ngắn hạn (`short_term_sentiment`): **`negative`**
  * Triển vọng kinh doanh dài hạn (`long_term_business`): **`neutral`**

#### C. Khung Thời Gian Causal, Benchmark VN-Index & Excess Return
- **Thời điểm ra tin (`publication_time`):** `2024-05-23 12:52:00`
- **Phiên giao dịch tiếp nhận (`effective_session`):** `intraday_or_atc`
- **Phiên T0 đối chiếu gần nhất:** `2024-05-23` (Giá đóng cửa: `13.42 nghìn VNĐ`)
- **Bối cảnh kỹ thuật T0:** Return 5 phiên: `1.05%` | RSI(14): `46.5` | Vol ratio: `0.48x`
- **Phản ứng cổ phiếu 5 phiên sau tin ($R_{stock, 5d}$):** `-1.71%`
- **VN-Index 5 phiên cùng kỳ ($R_{VNINDEX, 5d}$):** `-1.15%`
- **Lợi nhuận vượt trội Alpha (`excess_return_5d`):** **`-0.56%`** (Nhãn xu hướng chính: **`FLAT`**)
- **Chế độ phản ứng thị trường phụ (`reaction_regime`):** **`congruent_bearish`**

---

### 🌟 MẪU 5: [CTG] VietinBank ra mắt V-Wealth – Nền tảng đầu tư toàn diện theo xu hướng “One App – All Wealth”
* **Phân loại Multi-label mới:**
  * 🎯 **Primary Catalyst:** `governance.brand_marketing` (Độ tin cậy: `95%`)
  * 📎 **Secondary Catalysts:** *Không có*
* **Trạng thái:** 🔴 Reject (Tin PR thương mại, giới thiệu sản phẩm/tính năng mới (V-Wealth) trên ứng dụng ngân hàng số, không phản ánh biến động tài chính trọng yếu hay kết quả kinh doanh.)
* **Độ dài văn bản:** Gốc: `3177 ký tự` $\to$ Sau làm sạch: `3177 ký tự` (Đã loại bỏ `0 ký tự rác`)

#### A. Căn Cứ Số Liệu Trích Xuất & Kiểm Chứng Kế Toán (Provenance Spans)
| Tên trường (Field) | Giá trị | Câu trích dẫn nguyên văn (`source_sentence`) | Độ tin cậy |
| :--- | :--- | :--- | :---: |
*(Không có số liệu định lượng)*

#### B. Tách Bạch: Căn Cứ Thực Tế (`Grounded Evidence`) vs. Cơ Chế Tài Chính (`Financial Mechanism`)
* **1. Căn cứ thực tế (Grounded Evidence):**
  > Ngân hàng TMCP Công Thương Việt Nam (CTG - VietinBank) ra mắt nền tảng đầu tư toàn diện V-Wealth trên ứng dụng VietinBank iPay Mobile theo mô hình 'One App – All Wealth'.
* **2. Cơ chế tài chính (Financial Mechanism):**
  > Chiến lược chuyển đổi số, mở rộng hệ sinh thái dịch vụ quản lý tài sản cá nhân nhằm nâng cao trải nghiệm khách hàng và tăng cường nguồn thu dịch vụ phi tín dụng. | Không có kênh truyền dẫn tác động trực tiếp hay trọng yếu lên định giá, dòng tiền hay cung cầu cổ phiếu trên thị trường trong ngắn hạn.
* **3. Đánh giá đa chiều (Multi-Horizon Impact Dimensions):**
  * Tác động nội tại doanh nghiệp (`fundamental`): **`neutral`**
  * Tâm lý thị trường ngắn hạn (`short_term_sentiment`): **`neutral`**
  * Triển vọng kinh doanh dài hạn (`long_term_business`): **`neutral`**

#### C. Khung Thời Gian Causal, Benchmark VN-Index & Excess Return
- **Thời điểm ra tin (`publication_time`):** `2025-11-21 10:27:00`
- **Phiên giao dịch tiếp nhận (`effective_session`):** `intraday_or_atc`
- **Phiên T0 đối chiếu gần nhất:** `2025-11-21` (Giá đóng cửa: `33.42 nghìn VNĐ`)
- **Bối cảnh kỹ thuật T0:** Return 5 phiên: `1.12%` | RSI(14): `53.3` | Vol ratio: `0.95x`
- **Phản ứng cổ phiếu 5 phiên sau tin ($R_{stock, 5d}$):** `-0.21%`
- **VN-Index 5 phiên cùng kỳ ($R_{VNINDEX, 5d}$):** `2.18%`
- **Lợi nhuận vượt trội Alpha (`excess_return_5d`):** **`-2.39%`** (Nhãn xu hướng chính: **`DOWN`**)
- **Chế độ phản ứng thị trường phụ (`reaction_regime`):** **`neutral_drift`**

---
