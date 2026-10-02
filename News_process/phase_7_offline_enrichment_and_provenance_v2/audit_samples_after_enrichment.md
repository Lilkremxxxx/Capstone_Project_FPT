# BÁO CÁO HẬU KIỂM DỮ LIỆU BÁO CHÍ (AUDIT SAMPLES AFTER OFFLINE ENRICHMENT)

> **Mục đích:** Đánh giá chất lượng thực tế của dữ liệu sau khi thực hiện bóc tách boilerplate, xác thực provenance câu nguồn, ánh xạ danh mục catalyst đa nhãn và tích hợp bối cảnh thị trường.

## MẪU 1: [NVL] Công ty con của Novaland (NVL) báo lãi, có duy nhất 1 lô trái phiếu đang lưu hành
- **URL:** https://cafef.vn/cong-ty-con-cua-novaland-nvl-bat-ngo-bao-lai-tang-dot-bien-co-duy-nhat-1-lo-trai-phieu-dang-luu-hanh-188240907074120196.chn
- **Nguồn báo chí (Source):** `cafef_search` | **Tác giả (Author):** `Ban biên tập CafeF`
- **Thời điểm công bố (Publish Time):** `2024-09-07 07:41:00` | **Ngày (Date):** `2024-09-07`
- **Causal Alignment:** Phiên hiệu lực: `next_day_ato` | Ngày T0 tính giá: `2024-09-06`
- **Phân loại hữu ích (is_useful):** `HỮU ÍCH (Có catalyst trọng yếu)`
- **Dọn rác semantic:** Gốc `2,303 ký tự` $\rightarrow$ Sau dọn `2,303 ký tự` (Đã bóc tách **0** ký tự sidebar/rác)

### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)
- **Primary Catalyst:** `corporate_action.debt_issuance`
- **Secondary Catalysts:** `['earnings.financial_result.profit_growth']`
- **Catalyst Confidence:** `{"corporate_action.debt_issuance": 0.95, "earnings.financial_result.profit_growth": 0.9}`
- **Impact Dimensions:**
  - Tác động Cơ bản (Fundamental): `neutral`
  - Tâm lý Ngắn hạn (Short-term Sentiment): `neutral`
  - Kinh doanh Dài hạn (Long-term Business): `neutral`

### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)
- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**
  > "Công ty TNHH No Va Thảo Điền (công ty con do Novaland - NVL sở hữu 99.99%, do ông Bùi Đạt Chương - em trai Chủ tịch HĐQT Bùi Thành Nhơn làm Chủ tịch HĐTV) công bố kết quả kinh doanh 6 tháng đầu năm 2024 với lãi sau thuế đạt gần 401 tỷ đồng. Vốn chủ sở hữu đạt 7.826 tỷ đồng, nợ phải trả khoảng 2.895 tỷ đồng (dư nợ trái phiếu hơn 2.100 tỷ đồng), tổng tài sản 10.721 tỷ đồng. Doanh nghiệp còn duy nhất 1 lô trái phiếu lưu hành mã NTDCH2227001 trị giá 2.300 tỷ đồng (phát hành ngày 05/09/2022), đã thanh toán một phần bằng quyền tài sản hoặc hoán đổi tài sản/bất động sản, với tài sản bảo đảm là 54 Giấy chứng nhận quyền sử dụng đất tại phường Thạnh Mỹ Lợi, TP. Thủ Đức, TP.HCM do Novaland thế chấp."
- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**
  > "Sự cải thiện lợi nhuận của công ty con bất động sản lớn kết hợp với việc xử lý nghĩa vụ trái phiếu thông qua hình thức hoán đổi tài sản và bảo đảm bằng tài sản của công ty mẹ, phản ánh nỗ lực cơ cấu nợ vay và giải quyết áp lực tài chính trong hệ sinh thái Novaland. | Tác động tích cực đến định giá và tâm lý giao dịch cổ phiếu NVL nhờ kết quả lãi lớn từ công ty con, đồng thời làm rõ phương thức xử lý nợ trái phiếu bằng tài sản hiện vật giúp giảm áp lực thanh khoản tiền mặt trực tiếp cho tập đoàn."

### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)
- **Chỉ tiêu `deal_value_vnd`**:
  - **Giá trị:** `2,300,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Lô trái phiếu này có giá trị 2.300 tỷ đồng, phát hành ngày 5/9/2022, công ty mới thanh toán 13 triệu đồng trên tổng 100 tỷ đồng lãi phải trả và 285 triệu đồng trên tổng 2.084 tỷ đồng gốc cần thanh toán."*
- **Chỉ tiêu `ownership_pct_target`**:
  - **Giá trị:** `99.99 %` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Nova Thảo Điền là công ty con do Tập đoàn Đầu tư địa ốc No va (Novaland, HoSE: NVL) sở hữu 99,99% vốn."*
- **Chỉ tiêu `net_profit_vnd`**:
  - **Giá trị:** `401,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Công ty con của Novaland (NVL) báo lãi, có duy nhất 1 lô trái phiếu đang lưu hành
6 tháng đầu năm 2024, No Va Thảo Điền - công ty con của Novaland báo lãi gần 401 tỷ đồng."*

### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)
- **T0 OHLCV (2024-09-06):** Mở `12.07` | Cao `12.12` | Thấp `11.79` | Đóng `12.12` | Khối lượng `9,061,300`
- **Chỉ báo T0:** Return 1D=`0.41%` | Return 5D=`-2.26%` | RSI 14=`83.1` | Vol Ratio 20D=`0.62` | Biến động 20D=`2.11` | Beta 60D=`1.4`
- **Bộ nhãn phản ứng giá tương lai:**
  - `forward_return_1d`: `1.49%` | `forward_return_5d`: `-11.22%` | `forward_return_20d`: `-16.58%`
  - `vnindex_return_5d`: `-1.75%`
  - **`excess_return_5d` (Alpha vs VN-Index):** **`-9.47%`**
  - `abnormal_return_5d` (CAPM Model): `-8.77%`
  - `risk_adjusted_return_5d` (Volatility Scaled): `-2.01`
  - 🎯 **`direction` (Primary Target):** **`DOWN`**
  - 🩺 **`reaction_regime` (Auxiliary Target):** **`neutral_drift`**

### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)
```text
Công ty con của Novaland (NVL) báo lãi, có duy nhất 1 lô trái phiếu đang lưu hành
6 tháng đầu năm 2024, No Va Thảo Điền - công ty con của Novaland báo lãi gần 401 tỷ đồng.
Công ty TNHH No Va Thảo Điền vừa công bố kết quả kinh doanh 6 tháng đầu năm 2024 với khoản lãi sau thuế tăng lên gần 401 tỷ đồng.
Tính đến ngày 30/6/2024, vốn chủ sở hữu của công ty đạt 7.826 tỷ đồng, tăng gần 5% so với một năm trước. Hệ số nợ phải trả/vốn chủ sở hữu giảm từ 0,52 lần xuống còn 0,37 lần. Như vậy, nợ phải trả ghi nhận khoảng 2.895 tỷ đồng, trong đó dư nợ trái phiếu chiếm hơn 2.100 tỷ đồng, tương ứng gần 73% tổng nợ. Tổng tài sản của No Va Thảo Điền đạt mức 10.721 tỷ đồng.
Về tình hình chi trả trái phiếu, No Va Thảo Điền hiện có duy nhất lô trái phiếu NTDCH2227001 đang lưu hành. Lô trái phiếu này có giá trị 2.300 tỷ đồng, phát hành ngày 5/9/2022, công ty mới thanh toán 13 triệu đồng trên tổng 100 tỷ đồng lãi phải trả và 285 triệu đồng trên tổng 2.084 tỷ đồng gốc cần thanh toán. Nguyên nhân chậm trả được lý giải là do công ty đã thanh toán một phần bằng quyền tài sản phát sinh từ các khoản phải thu.
Trước đó, No Va Thảo Điền đã nhiều lần thực hiện thanh toán gốc trái phiếu NTDCH2227001 nhưng đáng chú ý, đa số khoản thanh toán là bằng hình thức hoán đổi trái phiếu thành các tài sản khác như quyền tài sản, bất động sản...
Về lô trái phiếu này, trước đó, HĐQT Novaland (công ty mẹ của No Va Thảo Điền) đã thông qua nghị quyết việc sử dụng tài sản của công ty để bảo đảm cho các khoản huy động vốn của No Va Thảo Điền. Theo đó, Novaland đã sử dụng 54 Giấy chứng nhận quyền sử dụng đất, quyền sở hữu nhà ở và tài sản khác gắn liền với đất tại phường Thạnh Mỹ Lợi, TP. Thủ Đức, TP.HCM (tổng diện tích là 93.240 m2) thuộc sở hữu của công ty, để đảm bảo cho nghĩa vụ thanh toán, trả nợ và các nghĩa vụ khác liên quan đến khoản huy động tối đa 2.300 tỷ từ trái phiếu và khoản cấp tín dụng 100 triệu đồng từ ngân hàng SCB của No Va Thảo Điền.
Nova Thảo Điền là công ty con do Tập đoàn Đầu tư địa ốc No va (Novaland, HoSE: NVL) sở hữu 99,99% vốn. Doanh nghiệp này được thành lập vào tháng 5/2008, người đại diện theo pháp luật đồng thời giữ vị trí Chủ tịch HĐTV của No Va Thảo Điền là ông Bùi Đạt Chương, em trai ruột của Chủ tịch Novaland Bùi Thành Nhơn. Hoạt động chính của công ty là kinh doanh bất động sản.
```

---

## MẪU 2: [CTG] VietinBank ra mắt tính năng “Đầu tư tự động” trên nền tảng V-Wealth
- **URL:** https://cafef.vn/vietinbank-ra-mat-tinh-nang-dau-tu-tu-dong-tren-nen-tang-v-wealth-188260128103044123.chn
- **Nguồn báo chí (Source):** `cafef_search` | **Tác giả (Author):** `Ban biên tập CafeF`
- **Thời điểm công bố (Publish Time):** `2026-01-28 10:30:00` | **Ngày (Date):** `2026-01-28`
- **Causal Alignment:** Phiên hiệu lực: `intraday_or_atc` | Ngày T0 tính giá: `2026-01-28`
- **Phân loại hữu ích (is_useful):** `HỮU ÍCH (Có catalyst trọng yếu)`
- **Dọn rác semantic:** Gốc `1,888 ký tự` $\rightarrow$ Sau dọn `1,888 ký tự` (Đã bóc tách **0** ký tự sidebar/rác)

### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)
- **Primary Catalyst:** `operations.business_expansion`
- **Secondary Catalysts:** `[]`
- **Catalyst Confidence:** `{"operations.business_expansion": 0.85}`
- **Impact Dimensions:**
  - Tác động Cơ bản (Fundamental): `neutral`
  - Tâm lý Ngắn hạn (Short-term Sentiment): `neutral`
  - Kinh doanh Dài hạn (Long-term Business): `neutral`

### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)
- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**
  > "Ngân hàng TMCP Công Thương Việt Nam (VietinBank - mã CTG) ra mắt tính năng 'Đầu tư tự động' trên nền tảng V-Wealth tích hợp trong ứng dụng VietinBank iPay Mobile, cho phép tự động chuyển số dư vượt ngưỡng trên tài khoản thanh toán sang sản phẩm tiết kiệm sinh lời lên đến 3%/năm."
- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**
  > "Động thái nâng cấp sản phẩm số và dịch vụ tài chính cá nhân nhằm thu hút và giữ chân khách hàng, tối ưu hóa nguồn vốn huy động tiền gửi không kỳ hạn và có kỳ hạn quy mô nhỏ từ dân cư, gia tăng năng lực cạnh tranh trong mảng ngân hàng bán lẻ. | Tăng cường tỷ lệ tiền gửi không kỳ hạn/có kỳ hạn (CASA/tiền gửi chi phí thấp), cải thiện biên lãi ròng (NIM) và gia tăng thu nhập từ dịch vụ số, tác động tích cực đến hiệu quả sinh lời và định giá dài hạn của cổ phiếu CTG."

### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)
*(Không có chỉ tiêu định lượng cần đối soát trong bài viết này)*

### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)
- **T0 OHLCV (2026-01-28):** Mở `37.77` | Cao `39.05` | Thấp `37.72` | Đóng `37.82` | Khối lượng `15,308,300`
- **Chỉ báo T0:** Return 1D=`0.4%` | Return 5D=`-4.47%` | RSI 14=`51.1` | Vol Ratio 20D=`0.72` | Biến động 20D=`2.21` | Beta 60D=`0.86`
- **Bộ nhãn phản ứng giá tương lai:**
  - `forward_return_1d`: `-0.26%` | `forward_return_5d`: `3.12%` | `forward_return_20d`: `-5.21%`
  - `vnindex_return_5d`: `-0.64%`
  - **`excess_return_5d` (Alpha vs VN-Index):** **`3.76%`**
  - `abnormal_return_5d` (CAPM Model): `3.67%`
  - `risk_adjusted_return_5d` (Volatility Scaled): `0.76`
  - 🎯 **`direction` (Primary Target):** **`UP`**
  - 🩺 **`reaction_regime` (Auxiliary Target):** **`neutral_drift`**

### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)
```text
VietinBank ra mắt tính năng “Đầu tư tự động” trên nền tảng V-Wealth
VietinBank chính thức ra mắt tính năng Đầu tư tự động trên nền tảng V-Wealth, tích hợp trực tiếp trên ứng dụng VietinBank iPay Mobile.
Đây là giải pháp giúp khách hàng tối ưu hoá dòng tiền nhàn rỗi bằng cách tự động chuyển số dư vượt ngưỡng trên Tài khoản thanh toán sang kênh sinh lời an toàn, đồng thời luôn đảm bảo khả năng chi tiêu linh hoạt mà không cần thao tác thủ công.
Vận hành tự động và đơn giản
Khách hàng chỉ cần 01 thao tác cài đặt ngưỡng duy trì trên tài khoản thanh toán, phần còn lại sẽ được tự động vận hành:
• Khi số dư Tài khoản thanh toán vượt ngưỡng đăng kí, phần tiền vượt ngưỡng được tự động chuyển sang sản phẩm Tiết kiệm để sinh lời với lãi suất có kỳ hạn lên đến 3% thay vì lãi suất không kỳ hạn (hiện đang là 0.1%).
• Khi số dư Tài khoản thanh toán thấp hơn ngưỡng đăng kí, tiền sẽ được tự động điều chuyển về Tài khoản thanh toán nhằm đảm bảo cho việc chi tiêu của khách hàng được thực hiện liền mạch, không gián đoạn.
Bật "Đầu tư tự động" – Sinh lời theo cách chủ động
Sau khi kích hoạt, khách hàng có thể chủ động tận hưởng các lợi ích thiết thực mà Đầu tư tự động mang lại:
• Sinh lời hiệu quả: Tiền nhàn rỗi được tối ưu sinh lời mỗi ngày với lãi suất có kỳ hạn thay vì không kỳ hạn.
• Tự động 100%, linh hoạt 24/7: Không cần thao tác gửi hoặc rút tiền thủ công khi có nhu cầu. Khách hàng luôn có thể sử dụng toàn bộ số dư bất kỳ lúc nào.
• An toàn tuyệt đối: Tiền nhàn rỗi được phân bổ vào sản phẩm Tiết kiệm để sinh lời tối ưu.
Đầu tư tự động là bước khởi đầu giúp khách hàng hình thành thói quen quản lý dòng tiền thông minh, tận dụng hiệu quả nguồn tiền nhàn rỗi để chủ động tối đa tiềm năng sinh lời.
Trải nghiệm ngay trên ứng dụng VietinBank iPay Mobile hôm nay để sinh lời mỗi ngày! Gắn deeplink về nền tảng Wealth
Hướng dẫn chi tiết: tại đây
... [Đã hiển thị 15/16 dòng. Toàn bộ nội dung sạch được lưu trong dataset] ...
```

---

## MẪU 3: [MBB] MB dự chia cổ tức 35% bằng cổ phiếu và tiền mặt, bán vốn MCredit, góp vốn dưới 5,000 tỷ vào MBV
- **URL:** https://vietstock.vn/2025/04/mb-du-chia-co-tuc-35-bang-co-phieu-va-tien-mat-ban-von-mcredit-gop-von-duoi-5000-ty-vao-mbv-737-1293839.htm
- **Nguồn báo chí (Source):** `vietstock` | **Tác giả (Author):** `Ban biên tập Vietstock`
- **Thời điểm công bố (Publish Time):** `2025-04-10 17:00:00` | **Ngày (Date):** `2025-04-10`
- **Causal Alignment:** Phiên hiệu lực: `next_day_ato` | Ngày T0 tính giá: `2025-04-10`
- **Phân loại hữu ích (is_useful):** `HỮU ÍCH (Có catalyst trọng yếu)`
- **Dọn rác semantic:** Gốc `4,791 ký tự` $\rightarrow$ Sau dọn `4,401 ký tự` (Đã bóc tách **390** ký tự sidebar/rác)

### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)
- **Primary Catalyst:** `corporate_action.dividend.stock_dividend`
- **Secondary Catalysts:** `['corporate_action.dividend.cash_dividend', 'corporate_action.m_and_a_restructuring', 'earnings.financial_result.profit_growth', 'corporate_action.capital_increase', 'earnings.guidance_target']`
- **Catalyst Confidence:** `{"corporate_action.dividend.stock_dividend": 0.95, "corporate_action.dividend.cash_dividend": 0.95, "corporate_action.capital_increase": 0.8, "corporate_action.m_and_a_restructuring": 0.9, "earnings.guidance_target": 0.75, "earnings.financial_result.profit_growth": 0.9}`
- **Impact Dimensions:**
  - Tác động Cơ bản (Fundamental): `mixed`
  - Tâm lý Ngắn hạn (Short-term Sentiment): `positive`
  - Kinh doanh Dài hạn (Long-term Business): `positive`

### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)
- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**
  > "Ngân hàng TMCP Quân Đội (MBB) công bố tài liệu ĐHĐCĐ thường niên 2025 với kế hoạch lợi nhuận trước thuế đạt 31.712 tỷ đồng (tăng gần 10%), kế hoạch chia cổ tức tỷ lệ 35% (32% bằng cổ phiếu và 3% bằng tiền mặt), tăng vốn điều lệ thêm tối đa 20.346 tỷ đồng (gồm chào bán 62 triệu cp riêng lẻ và phát hành hơn 1,97 tỷ cp trả cổ tức), nâng vốn điều lệ từ 61.023 tỷ đồng lên 81.368 tỷ đồng. Đồng thời, MBB có kế hoạch góp vốn tối đa 5.000 tỷ đồng vào MBV và tái cấu trúc các công ty con/chi nhánh nước ngoài (MBCambodia, MCredit, MB Lào)."
- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**
  > "Triển khai chiến lược tăng trưởng quy mô tài sản, củng cố năng lực tài chính và mở rộng hệ sinh thái kinh doanh thông qua việc tăng vốn điều lệ mạnh mẽ, chi trả cổ tức cao bằng cổ phiếu để giữ lại nguồn vốn tái đầu tư, đồng thời cơ cấu lại các công ty thành viên nhằm tối ưu hóa hiệu quả hoạt động. | Tác động trực tiếp thông qua việc pha loãng cổ phiếu (tăng lượng lớn cổ phiếu lưu hành từ phát hành cổ tức và riêng lẻ), thay đổi quyền lợi cổ đông ngắn hạn (cổ tức tiền mặt 3%), và định hình kỳ vọng tăng trưởng lợi nhuận, dòng tiền của nhà đầu tư đối với cổ phiếu MBB trên sàn."

### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)
- **Chỉ tiêu `shares_volume`**:
  - **Giá trị:** `1,970,000,000 shares` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Thứ hai, MB dự kiến phát hành hơn 1.97 tỷ cp để trả cổ tức cho cổ đông hiện hữu với tỷ lệ 32% từ nguồn lợi nhuận luỹ kế chưa phân phối của Ngân hàng năm 2024."*
- **Chỉ tiêu `deal_value_vnd`**:
  - **Giá trị:** `20,346,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Liên quan phương án chia cổ tức bằng cổ phiếu, năm 2025, MB muốn tăng thêm tối đa 20,346 tỷ đồng vốn điều lệ thông qua 2 hình thức."*
- **Chỉ tiêu `cash_dividend_pct`**:
  - **Giá trị:** `3.0 %` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Năm 2025, MB sẽ chia cổ tức với tỷ lệ 35%, trong đó 32% bằng cổ phiếu và 3% bằng tiền mặt."*
- **Chỉ tiêu `stock_dividend_pct`**:
  - **Giá trị:** `32.0 %` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Năm 2025, MB sẽ chia cổ tức với tỷ lệ 35%, trong đó 32% bằng cổ phiếu và 3% bằng tiền mặt."*
- **Chỉ tiêu `pre_tax_profit_vnd`** ⚠️ **ĐÃ SỬA LỖI PHÂN LOẠI KẾ TOÁN:** Từ `net_profit_vnd` thành `pre_tax_profit_vnd`:
  - **Giá trị:** `31,712,000,000,000 VND` (Độ tin cậy: `0.98`)
  - **Câu nguồn trích xuất:** *"Năm 2025, MB đặt kế hoạch lợi nhuận trước thuế tăng gần 10% so với kết quả 2024, tương đương đạt khoảng 31,712 tỷ đồng."*
- **Chỉ tiêu `yoy_growth_pct`**:
  - **Giá trị:** `10.0 %` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Tăng trưởng lợi nhuận trước thuế gần 10%"*

### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)
- **T0 OHLCV (2025-04-10):** Mở `13.25` | Cao `13.25` | Thấp `13.25` | Đóng `13.25` | Khối lượng `1,687,200`
- **Chỉ báo T0:** Return 1D=`6.85%` | Return 5D=`-9.43%` | RSI 14=`33.7` | Vol Ratio 20D=`0.06` | Biến động 20D=`2.86` | Beta 60D=`1.0`
- **Bộ nhãn phản ứng giá tương lai:**
  - `forward_return_1d`: `6.34%` | `forward_return_5d`: `4.3%` | `forward_return_20d`: `11.09%`
  - `vnindex_return_5d`: `4.19%`
  - **`excess_return_5d` (Alpha vs VN-Index):** **`0.11%`**
  - `abnormal_return_5d` (CAPM Model): `0.11%`
  - `risk_adjusted_return_5d` (Volatility Scaled): `0.02`
  - 🎯 **`direction` (Primary Target):** **`FLAT`**
  - 🩺 **`reaction_regime` (Auxiliary Target):** **`congruent_bullish`**

### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)
```text
MB dự chia cổ tức 35% bằng cổ phiếu và tiền mặt, bán vốn MCredit, góp vốn dưới 5,000 tỷ vào MBV

Ngân hàng TMCP Quân đội (MB, HOSE: MBB) công bố tài liệu họp ĐHĐCĐ thường niên 2025 với các tờ trình kế hoạch kinh doanh, tăng vốn điều lệ, chia cổ tức và một số vấn đề khác.

Tăng trưởng lợi nhuận trước thuế gần 10%

Năm 2025, MB đặt kế hoạch lợi nhuận trước thuế tăng gần 10% so với kết quả 2024, tương đương đạt khoảng 31,712 tỷ đồng.

Ngân hàng đặt mục tiêu đến cuối năm 2025 tăng tổng tài sản 21.2%, đạt gần 1.37 triệu tỷ đồng. Huy động vốn tăng 23.3%, tín dụng tăng 23.7% tùy thuộc theo hạn mức được Ngân hàng Nhà nước (NHNN) giao. Tỷ lệ nợ xấu kiểm soát dưới 1.7%.

Chia cổ tức 2025 tỷ lệ 35% bằng cổ phiếu và tiền mặt

Năm 2025, MB sẽ chia cổ tức với tỷ lệ 35%, trong đó 32% bằng cổ phiếu và 3% bằng tiền mặt.

Liên quan phương án chia cổ tức bằng cổ phiếu, năm 2025, MB muốn tăng thêm tối đa 20,346 tỷ đồng vốn điều lệ thông qua 2 hình thức.
... [Đã hiển thị 15/55 dòng. Toàn bộ nội dung sạch được lưu trong dataset] ...
```

---

## MẪU 4: [VHM] Vinhomes dự kiến chào bán 5.000 tỷ đồng trái phiếu riêng lẻ
- **URL:** https://cafef.vn/vinhomes-du-kien-chao-ban-5000-ty-dong-trai-phieu-rieng-le-188260509075604433.chn
- **Nguồn báo chí (Source):** `cafef_search` | **Tác giả (Author):** `Ban biên tập CafeF`
- **Thời điểm công bố (Publish Time):** `2026-05-09 07:56:00` | **Ngày (Date):** `2026-05-09`
- **Causal Alignment:** Phiên hiệu lực: `next_day_ato` | Ngày T0 tính giá: `2026-05-08`
- **Phân loại hữu ích (is_useful):** `HỮU ÍCH (Có catalyst trọng yếu)`
- **Dọn rác semantic:** Gốc `2,283 ký tự` $\rightarrow$ Sau dọn `2,283 ký tự` (Đã bóc tách **0** ký tự sidebar/rác)

### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)
- **Primary Catalyst:** `corporate_action.debt_issuance`
- **Secondary Catalysts:** `['earnings.financial_result.profit_growth', 'earnings.guidance_target']`
- **Catalyst Confidence:** `{"corporate_action.debt_issuance": 0.95, "earnings.guidance_target": 0.75, "earnings.financial_result.profit_growth": 0.9}`
- **Impact Dimensions:**
  - Tác động Cơ bản (Fundamental): `neutral`
  - Tâm lý Ngắn hạn (Short-term Sentiment): `neutral`
  - Kinh doanh Dài hạn (Long-term Business): `neutral`

### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)
- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**
  > "Công ty Cổ phần Vinhomes (mã: VHM) thông qua kế hoạch chào bán 5.000 tỷ đồng trái phiếu doanh nghiệp riêng lẻ không chuyển đổi, không kèm chứng quyền, có tài sản đảm bảo, kỳ hạn 36 tháng nhằm cơ cấu lại nợ. Doanh nghiệp cũng thông tin về kết quả kinh doanh quý I/2026 với doanh thu thuần hợp nhất đạt 65.114 tỷ đồng và lợi nhuận sau thuế đạt 25.625 tỷ đồng."
- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**
  > "Động thái phát hành trái phiếu nằm trong chiến lược quản lý tài chính và cơ cấu lại các khoản nợ vay của doanh nghiệp, trong bối cảnh Vinhomes duy trì quy mô tài sản lớn (869.975 tỷ đồng) và triển khai kế hoạch kinh doanh tham vọng năm 2026 với mục tiêu doanh thu 285.000 tỷ đồng và lợi nhuận sau thuế 60.000 tỷ đồng. | Việc phát hành trái phiếu quy mô lớn ảnh hưởng đến cấu trúc nợ vay, chi phí tài chính và dòng tiền của doanh nghiệp, đồng thời phản ánh năng lực huy động vốn trên thị trường nợ, tác động trực tiếp đến tâm lý nhà đầu tư và đánh giá định giá cổ phiếu VHM."

### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)
- **Chỉ tiêu `deal_value_vnd`**:
  - **Giá trị:** `5,000,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Vinhomes dự kiến chào bán 5.000 tỷ đồng trái phiếu riêng lẻ
Vinhomes dự kiến chào bán 5.000 tỷ đồng trái phiếu riêng lẻ không chuyển đổi, không kèm chứng quyền, có bảo đảo bằng tài sản."*
- **Chỉ tiêu `revenue_vnd`**:
  - **Giá trị:** `65,114,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Về hoạt động kinh doanh, trong quý I/2026, Vinhomes ghi nhận doanh thu thuần hợp nhất đạt 65.114 tỷ đồng, gấp 4 lần so với cùng kỳ năm 2025."*
- **Chỉ tiêu `net_profit_vnd`**:
  - **Giá trị:** `25,625,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Nhờ tiết giảm các loại chi phí, lợi nhuận sau thuế ghi nhận 25.625 tỷ đồng, tăng gấp 10 lần so với cùng kỳ năm 2025."*

### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)
- **T0 OHLCV (2026-05-08):** Mở `78.0` | Cao `78.96` | Thấp `75.4` | Đóng `78.96` | Khối lượng `7,042,400`
- **Chỉ báo T0:** Return 1D=`1.54%` | Return 5D=`12.32%` | RSI 14=`67.2` | Vol Ratio 20D=`1.09` | Biến động 20D=`4.21` | Beta 60D=`1.5`
- **Bộ nhãn phản ứng giá tương lai:**
  - `forward_return_1d`: `-1.82%` | `forward_return_5d`: `-3.66%` | `forward_return_20d`: `-7.32%`
  - `vnindex_return_5d`: `0.33%`
  - **`excess_return_5d` (Alpha vs VN-Index):** **`-3.99%`**
  - `abnormal_return_5d` (CAPM Model): `-4.16%`
  - `risk_adjusted_return_5d` (Volatility Scaled): `-0.42`
  - 🎯 **`direction` (Primary Target):** **`DOWN`**
  - 🩺 **`reaction_regime` (Auxiliary Target):** **`neutral_drift`**

### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)
```text
Vinhomes dự kiến chào bán 5.000 tỷ đồng trái phiếu riêng lẻ
Vinhomes dự kiến chào bán 5.000 tỷ đồng trái phiếu riêng lẻ không chuyển đổi, không kèm chứng quyền, có bảo đảo bằng tài sản.
Công ty cổ phần Vinhomes (mã: VHM) vừa thông qua việc chào bán trái phiếu doanh nghiệp theo hình thức riêng lẻ không chuyển đổi, không kèm chứng quyền, có bảo đảo bằng tài sản trị giá 5.000 tỷ đồng.
Mỗi trái phiếu có mệnh giá 100 triệu đồng, kỳ hạn 36 tháng, lãi suất kết hợp giữa lãi suất cố định và thả nổi, xác lập nghĩa vụ trả nợ trực tiếp của tổ chức phát hành. Tài sản bảo đảm là tài sản thuộc sở hữu hợp pháp của Vinhomes và/hoặc bên thứ ba. Mục đích phát hành nhằm cơ cấu lại nợ của tổ chức phát hành.
Theo công bố trên Sở giao dịch Chứng khoán Hà Nội (HNX), ngày 28/4 vừa qua, Vinhomes đã thanh toán hơn 61 tỷ đồng tiền lãi và 2.000 tỷ đồng tiền gốc của trái phiếu mã VHMB2426004. Trái phiếu này được phát hành ngày 25/4/2024, kỳ hạn 24 tháng, lãi suất phát hành 12%/năm.
Ở chiều ngược lại, trong khoảng thời gian từ 13-15/4/2026, Vinhomes đã phát hành 60.000 trái phiếu mã VHM12601 mệnh giá 100 triệu đồng/trái phiếu; tương ứng huy động thành công 6.000 tỷ đồng. Với kỳ hạn 30 tháng, lô trái phiếu dự kiến đáo hạn vào ngày 13/10/2028.
Về hoạt động kinh doanh, trong quý I/2026, Vinhomes ghi nhận doanh thu thuần hợp nhất đạt 65.114 tỷ đồng, gấp 4 lần so với cùng kỳ năm 2025. Động lực chính đến từ doanh thu chuyển nhượng bất động sản, đạt 54.782 tỷ đồng, tăng gấp khoảng 7,6 lần.
Nhờ tiết giảm các loại chi phí, lợi nhuận sau thuế ghi nhận 25.625 tỷ đồng, tăng gấp 10 lần so với cùng kỳ năm 2025.
Năm 2026, VHM đặt mục tiêu doanh thu 285.000 tỷ đồng và lợi nhuận sau thuế 60.000 tỷ đồng. Với kết quả đạt được trong 3 tháng đầu năm, Vinhomes đã hoàn thành khoảng 23% kế hoạch doanh thu và 43% chỉ tiêu lợi nhuận năm.
Tính đến cuối quý I/2026, tổng tài sản của Vinhomes đạt 869.975 tỷ đồng, tăng 10% so với đầu năm. Trong đó, hàng tồn kho bất động sản đang xây dựng hơn 117.678 tỷ đồng, tăng thêm hơn 10.700 tỷ đồng so với đầu năm; tiền và các khoản tương đương tiền khoảng 35.838 tỷ đồng, giảm 27% so với đầu năm.
Tổng nợ phải trả ở mức 597.132 tỷ đồng, tăng 10,9% so với đầu năm. Trong đó có hơn 115.257 tỷ đồng là tiền khách hàng trả trước để mua bất động sản và các hợp đồng xây dựng.
```

---

## MẪU 5: [NKG] Thép Nam Kim (NKG) báo lỗ quý thứ 3 liên tiếp
- **URL:** https://cafef.vn/thep-nam-kim-nkg-bao-lo-quy-thu-3-lien-tiep-188230428145810202.chn
- **Nguồn báo chí (Source):** `cafef_search` | **Tác giả (Author):** `Ban biên tập CafeF`
- **Thời điểm công bố (Publish Time):** `2023-04-28 14:58:00` | **Ngày (Date):** `2023-04-28`
- **Causal Alignment:** Phiên hiệu lực: `intraday_or_atc` | Ngày T0 tính giá: `2023-04-28`
- **Phân loại hữu ích (is_useful):** `HỮU ÍCH (Có catalyst trọng yếu)`
- **Dọn rác semantic:** Gốc `1,829 ký tự` $\rightarrow$ Sau dọn `1,829 ký tự` (Đã bóc tách **0** ký tự sidebar/rác)

### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)
- **Primary Catalyst:** `earnings.financial_result.loss_reported`
- **Secondary Catalysts:** `[]`
- **Catalyst Confidence:** `{"earnings.financial_result.loss_reported": 0.95}`
- **Impact Dimensions:**
  - Tác động Cơ bản (Fundamental): `negative`
  - Tâm lý Ngắn hạn (Short-term Sentiment): `negative`
  - Kinh doanh Dài hạn (Long-term Business): `neutral`

### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)
- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**
  > "Công ty Cổ phần Thép Nam Kim (mã CK: NKG) công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng (giảm 39% yoy), lãi gộp đạt 138 tỷ đồng (giảm 86% yoy), lỗ sau thuế hơn 49 tỷ đồng, ghi nhận quý lỗ thứ 3 liên tiếp. Tổng tài sản tính đến 31/3/2023 đạt 12.752 tỷ đồng, hàng tồn kho 6.478 tỷ đồng, nợ phải trả 7.462 tỷ đồng (trong đó nợ vay 5.608 tỷ đồng)."
- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**
  > "Kết quả kinh doanh suy giảm do doanh thu xuất khẩu giảm mạnh 53% và thị trường nội địa giảm 16% trong bối cảnh nhu cầu xây dựng suy giảm, biến động giá nguyên liệu đầu vào, lãi suất tăng cao và cạnh tranh lớn ở các sản phẩm tôn mạ, ống thép. Ban lãnh đạo nhận định thị trường chưa thực sự thuận lợi nhưng những gì khó khăn nhất đã qua. | Tác động trực tiếp đến định giá cổ phiếu NKG thông qua suy giảm lợi nhuận, lợi nhuận âm liên tiếp làm gia tăng áp lực bán tháo ngắn hạn hoặc tâm lý thận trọng của nhà đầu tư."

### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)
- **Chỉ tiêu `revenue_vnd`**:
  - **Giá trị:** `4,375,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Công ty Cổ phần Thép Nam Kim (mã CK: NKG) vừa công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng, giảm 39% so với cùng kỳ năm 2022."*
- **Chỉ tiêu `net_profit_vnd`**:
  - **Giá trị:** `-49,000,000,000 VND` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Thép Nam Kim (NKG) báo lỗ quý thứ 3 liên tiếp
Doanh thu xuất khẩu giảm mạnh, NKG báo lỗ sau thuế hơn 49 tỷ đồng."*
- **Chỉ tiêu `yoy_growth_pct`**:
  - **Giá trị:** `-39.0 %` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Công ty Cổ phần Thép Nam Kim (mã CK: NKG) vừa công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng, giảm 39% so với cùng kỳ năm 2022."*

### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)
- **T0 OHLCV (2023-04-28):** Mở `10.26` | Cao `10.37` | Thấp `10.22` | Đóng `10.3` | Khối lượng `3,119,400`
- **Chỉ báo T0:** Return 1D=`0.39%` | Return 5D=`2.9%` | RSI 14=`51.7` | Vol Ratio 20D=`0.48` | Biến động 20D=`2.08` | Beta 60D=`2.03`
- **Bộ nhãn phản ứng giá tương lai:**
  - `forward_return_1d`: `-1.07%` | `forward_return_5d`: `4.08%` | `forward_return_20d`: `6.5%`
  - `vnindex_return_5d`: `0.87%`
  - **`excess_return_5d` (Alpha vs VN-Index):** **`3.21%`**
  - `abnormal_return_5d` (CAPM Model): `2.31%`
  - `risk_adjusted_return_5d` (Volatility Scaled): `0.69`
  - 🎯 **`direction` (Primary Target):** **`UP`**
  - 🩺 **`reaction_regime` (Auxiliary Target):** **`counterfactual_priced_in`**

### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)
```text
Thép Nam Kim (NKG) báo lỗ quý thứ 3 liên tiếp
Doanh thu xuất khẩu giảm mạnh, NKG báo lỗ sau thuế hơn 49 tỷ đồng.
Công ty Cổ phần Thép Nam Kim (mã CK: NKG) vừa công bố BCTC hợp nhất quý 1/2023 với doanh thu thuần đạt 4.375 tỷ đồng, giảm 39% so với cùng kỳ năm 2022. NKG lãi gộp 138 tỷ đồng, giảm 86% so với cùng kỳ. Biên lợi nhuận gộp giảm xuống chỉ 3,15%.
Doanh thu từ thị trường nội địa của NKG đạt 2.255 tỷ đồng, giảm 16% so với quý 1/2022; doanh thu từ xuất khẩu đạt 2.125 tỷ đồng, giảm tới 53% so với quý 1/2022.
Trong kỳ NKG thu về hơn 57 tỷ đồng doanh thu tài chính, giảm 21% so với quý 1 năm ngoái, chi phí tài chính tăng nhẹ lên 128 tỷ đồng. Đáng chú ý, chi phí bán hàng giảm mạnh từ 295 tỷ đồng xuống còn gần 83 tỷ đồng.
Kết quả sau khi trừ các khoản chi phí, NKG báo lỗ sau thuế hơn 49 tỷ đồng, đây là quý lỗ thứ 3 liên tiếp của NKG.
Năm 2023, NKG đặt kế hoạch tổng doanh thu 20.000 tỷ đồng và lợi nhuận trước thuế 400 tỷ đồng. Như vậy, kết thúc quý 1, công ty đã hoàn thành được 22% kế hoạch doanh thu. 
Tính đến ngày 31/3/2023, tổng tài sản của NKG đạt 12.752 tỷ đồng, giá trị hàng tồn kho ở mức 6.478 tỷ đồng. Về phía nguồn vốn, nợ phải trả thời điểm cuối quý 1 ở mức 7.462 tỷ đồng, giảm 647 tỷ đồng so với đầu năm, trong đó nợ vay hơn 5.608 tỷ đồng.
Tại Đại hội cổ đông thường niên năm 2023, ban lãnh đạo NKG cho biết năm nay, những biến động giá nguyên liệu đầu vào, chất đốt... vẫn rất khó lường; rủi ro về lạm phát tăng cao khiến nhu cầu về xây dựng suy giảm. Kinh tế thế giới đối diện với khủng hoảng khi lãi suất tăng mạnh, các dự án triển khai ngày một ít đi trong khi chi phí lãi vay toàn cầu tăng mạnh. Trong khi đó, mức độ cạnh tranh ngày càng lớn, đặc biệt là các sản phẩm về tôn mạ và ống thép.
NKG cho rằng thị trường năm nay sẽ chưa thực sự thuận lợi để tăng trưởng nhưng những gì khó khăn nhất đã qua.
```

---

## MẪU 6: [MBB] Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp
- **URL:** https://vietstock.vn/2026/03/vo-tong-giam-doc-mb-hoan-tat-mua-2-trieu-cp-757-1415772.htm
- **Nguồn báo chí (Source):** `vietstock` | **Tác giả (Author):** `Ban biên tập Vietstock`
- **Thời điểm công bố (Publish Time):** `2026-03-24 17:33:00` | **Ngày (Date):** `2026-03-24`
- **Causal Alignment:** Phiên hiệu lực: `next_day_ato` | Ngày T0 tính giá: `2026-03-24`
- **Phân loại hữu ích (is_useful):** `HỮU ÍCH (Có catalyst trọng yếu)`
- **Dọn rác semantic:** Gốc `778 ký tự` $\rightarrow$ Sau dọn `778 ký tự` (Đã bóc tách **0** ký tự sidebar/rác)

### 1. Phân loại Sự kiện & Chiều hướng Tác động (Multi-horizon Impact)
- **Primary Catalyst:** `ownership.insider_buy`
- **Secondary Catalysts:** `[]`
- **Catalyst Confidence:** `{"ownership.insider_buy": 0.95}`
- **Impact Dimensions:**
  - Tác động Cơ bản (Fundamental): `positive`
  - Tâm lý Ngắn hạn (Short-term Sentiment): `positive`
  - Kinh doanh Dài hạn (Long-term Business): `positive`

### 2. Luận giải Tài chính & Bằng chứng xác thực (Grounded Reasoning)
- **Bằng chứng sự kiện nguyên văn (Grounded Evidence):**
  > "Bà Lê Thị Hồng Phấn, vợ ông Phạm Như Ánh (Tổng Giám đốc MBB), đã mua thành công 2 triệu cổ phiếu MBB từ ngày 19/03 đến 23/03/2025."
- **Cơ chế truyền dẫn thị trường (Financial Mechanism):**
  > "Giao dịch nội bộ nhằm gia tăng tỷ lệ sở hữu cá nhân, thể hiện niềm tin của người nhà lãnh đạo vào triển vọng cổ phiếu. | Tác động tâm lý tích cực đến nhà đầu tư và thay đổi cơ cấu sở hữu của người nội bộ."

### 3. Đối soát Nguồn gốc Số liệu (Provenance Spans & Accounting Audit)
- **Chỉ tiêu `shares_volume`**:
  - **Giá trị:** `2,000,000 shares` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp"*
- **Chỉ tiêu `ownership_pct_target`**:
  - **Giá trị:** `0.052 %` (Độ tin cậy: `0.95`)
  - **Câu nguồn trích xuất:** *"Sau khi hoàn tất giao dịch, bà Phấn tăng tỷ lệ sở hữu tại MB từ 0.027% (gần 2.2 triệu cp) lên 0.052% (gần 4.2 triệu cp)."*

### 4. Bối cảnh Kỹ thuật T0 & Bộ Nhãn Huấn luyện (Labels)
- **T0 OHLCV (2026-03-24):** Mở `20.62` | Cao `20.82` | Thấp `20.34` | Đóng `20.5` | Khối lượng `13,041,100`
- **Chỉ báo T0:** Return 1D=`2.4%` | Return 5D=`-2.84%` | RSI 14=`40.8` | Vol Ratio 20D=`0.51` | Biến động 20D=`2.7` | Beta 60D=`0.85`
- **Bộ nhãn phản ứng giá tương lai:**
  - `forward_return_1d`: `1.56%` | `forward_return_5d`: `3.32%` | `forward_return_20d`: `2.73%`
  - `vnindex_return_5d`: `3.7%`
  - **`excess_return_5d` (Alpha vs VN-Index):** **`-0.38%`**
  - `abnormal_return_5d` (CAPM Model): `0.17%`
  - `risk_adjusted_return_5d` (Volatility Scaled): `-0.06`
  - 🎯 **`direction` (Primary Target):** **`FLAT`**
  - 🩺 **`reaction_regime` (Auxiliary Target):** **`congruent_bullish`**

### 5. Nội dung bài báo sau khi bóc tách rác (Cleaned Article Content)
```text
Vợ Tổng Giám đốc MB hoàn tất mua 2 triệu cp

Bà Lê Thị Hồng Phấn, vợ của ông Phạm Như Ánh - Thành viên HĐQT kiêm Tổng Giám đốc Ngân hàng TMCP Quân đội (MB, HOSE: MBB), đã mua 2 triệu cp MBB trong thời gian từ 19-23/03 theo phương thức khớp lệnh

Sau khi hoàn tất giao dịch, bà Phấn tăng tỷ lệ sở hữu tại MB từ 0.027% (gần 2.2 triệu cp) lên 0.052% (gần 4.2 triệu cp).

Giá bình quân của cổ phiếu MBB trong thời gian thực hiện giao dịch là 25,783 đồng/cp, ước tính theo giá này, bà Phấn đã chi hơn 51 tỷ đồng để hoàn tất giao dịch.

Theo đó, tỷ lệ sở hữu của Tổng Giám đốc Phạm Như Ánh và vợ được nâng lên 0.124%, tương đương 9.99 triệu cp.

Trên sàn HOSE, cổ phiếu MBB đóng cửa phiên 24/03 ở mức 25,600 đồng/cp, tăng 2% so với đầu năm. Thanh khoản bình quân hơn 31 triệu cp/ngày.
```

---
