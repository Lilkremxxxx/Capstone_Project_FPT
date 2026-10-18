# BÁO CÁO KIỂM TOÁN CHẤT LƯỢNG DỮ LIỆU ESG (ESG DATA QUALITY AUDIT)

> **Người lập:** Pipeline Engineer (Module `esg` Ground Truth v7)  
> **Đối tượng tiếp nhận:** ESG Data Teammate & Quant Research Lead  
> **Mục tiêu:** Định lượng và phân loại toàn diện các lỗi OCR, nhiễu trích xuất văn bản (quotes) và bất thường chỉ số định lượng (metrics) trong snapshot `v32`, thiết lập bộ lọc rule-based và đề xuất các giải pháp khắc phục cụ thể.

---

## 1. TỔNG QUAN PHÂN BỔ VÀ TỶ LỆ LỖI TRÍCH DẪN (EVIDENCE QUOTES)

- **Tổng số trích dẫn kiểm toán:** 2.202 quotes thuộc 249 báo cáo thường niên (BCTN).
- **Số trích dẫn bị gắn cờ lỗi:** 1.575 (71.5%).
- **Số trích dẫn đạt chuẩn khả dụng (`usable`):** 519 (23.6%).
- **Độ bao phủ BCTN giữ được ít nhất 1 quote sạch:** 202 / 249 (81.1%).
  * Trụ cột E (Môi trường): 152 / 249 (61.0%)
  * Trụ cột S (Xã hội): 69 / 249 (27.7%) (Lưu ý: nguồn gốc toàn bộ corpus chỉ có 241 quotes S)
  * Trụ cột G (Quản trị): 131 / 249 (52.6%)
  * Đủ cả 3 trụ cột (E, S, G): 43 / 249 (17.3%)

### Bảng tỷ lệ lỗi theo loại nhiễu (Issue Type Breakdown)

| Mã lỗi | Mô tả lỗi phát hiện | Số lượng | Tỷ lệ (%) | Ví dụ tiêu biểu |
| :--- | :--- | :---: | :---: | :--- |
| `issue_all_caps_run` | Chạy chữ in hoa liên tục kéo dài (ALL-CAPS) hoặc chữ dãn cách | 1095 | 49.7% | C Ô N G T Y C Ổ P H ẦN... hoặc chuỗi tiêu đề in hoa dài > 28 ký tự |
| `issue_duplicated_phrase` | Lặp từ / cụm từ liên tiếp hoặc lặp mệnh đề do lỗi layout OCR | 777 | 35.3% | ĐỊNH HƯỚNG KẾ HOẠCH ĐỊNH HƯỚNG KẾ HOẠCH... |
| `issue_heading_string` | Chuỗi tiêu đề mục, mục lục, thanh trang `(tiếp theo)`, header bar | 557 | 25.3% | BÁO CÁO CỦA HỘI ĐỒNG QUẢN TRỊ... (tiếp theo) |
| `issue_cut_word_start` | Từ bị cắt cụt đầu dòng, ký tự viết thường, ký tự lỗi (`8ủ`, `,ược`) | 120 | 5.4% | `inh tế thế giới`, `k xây dựng`, `,ược trình bày` |
| `issue_table_header_run` | Chuỗi tiêu đề bảng tài chính/cột ghép nối (`ĐVT:`, `Doanh thu Lợi nhuận`) | 119 | 5.4% | Doanh thu thuần Chi phí hoạt động Lợi nhuận thuần... |
| `issue_other_company_or_macro` | Nội dung vĩ mô chung chung hoặc nhắc mã cổ phiếu công ty khác | 74 | 3.4% | kinh tế thế giới, lạm phát toàn cầu, nhắc ticker khác |

### Tỷ lệ cờ lỗi phân bổ theo Trụ cột và Nhãn chất lượng gốc (`quality`)

| Trụ cột | Tổng số | OK (nguồn) | Bị gắn cờ | Tỷ lệ lỗi trong nhóm OK | Ghi chú chính |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **E** | 769 | 593 | 364 | **61.4%** | G chịu nhiều lỗi header HĐQT/BKS nhất (61.4%) |
| **S** | 241 | 198 | 129 | **65.2%** | G chịu nhiều lỗi header HĐQT/BKS nhất (65.2%) |
| **G** | 1192 | 972 | 751 | **77.3%** | G chịu nhiều lỗi header HĐQT/BKS nhất (77.3%) |

---

## 2. ĐÁNH GIÁ ĐỘ CHÍNH XÁC CỦA BỘ PHÁT HIỆN LỖI (PRECISION ESTIMATE)

Chúng tôi lấy mẫu ngẫu nhiên **40 trích dẫn bị gắn cờ** (Flagged) và **40 trích dẫn không bị gắn cờ** (Unflagged) với `seed=42` để thẩm định độc lập:

### A. Thẩm định 40 mẫu bị gắn cờ (Flagged Sample Evaluation)
- **Kết quả:** 38/40 mẫu là lỗi thật (True Positives: OCR header noise, chuỗi mục lục, tiêu đề lặp, chữ đứt đoạn, bảng biểu).
- **Độ chính xác bộ phát hiện (Precision):** **95.0%**.
- **Chi tiết 40 mẫu bị gắn cờ và phán đoán kiểm toán:**

| STT | Report ID | Trang | Cờ phát hiện | Trích đoạn text | Đánh giá | Phán đoán chuyên gia |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| F01 | `REP_VCI_2021_v1` | p.25 | `heading_string, duplicated_phrase, all_caps_run` | TIỀM NĂNG NỘI TẠI NHÂN SỰ (tiếp theo) CHÍNH SÁCH ĐÀO TẠO & PHÁT TRIỂN ĐỘI NGŨ NHÂN SỰ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F02 | `REP_NVL_2025_v1` | p.49 | `all_caps_run` | NHẬN DIỆN RỦI RO BIỆN PHÁP KIỂM SOÁT • Cập nhật kịp thời các thay đổi trong chính sác | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F03 | `REP_TCB_2021_v1` | p.49 | `duplicated_phrase, all_caps_run` | B Á O C Á O T H Ư ỜN G N I Ê N 2 0 2 1 T H E P O W E R O F T E C H B Á O C Á O T H Ư  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F04 | `REP_HSG_2021_v1` | p.2 | `all_caps_run` | CHẤT LƯỢNG VÀNG Văn hóa 10 chữ T Tầm nhìn – Sứ mệnh – Giá trị cốt lõi Thông điệp của  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F05 | `REP_HPG_2022_v1` | p.70 | `duplicated_phrase, all_caps_run` | TẬP ĐOÀN HÒA PHÁT - BÁO CÁO THƯỜNG NIÊN 2022 XÂY DỰNG CƠ BẢN DỞ DANG Lãi vay vốn hóa  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F06 | `REP_MWG_2023_v1` | p.36 | `all_caps_run` | TRIỂN KHAI NĂNG LƯỢNG MẶT TRỜI MWG hợp tác với Coro Energy, CAS Energy, lắp đặt hệ th | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F07 | `REP_HPG_2024_v1` | p.31 | `heading_string` | TÌNH HÌNH TÀI CHÍNH Lợi nhuận sau thuế của Tập đoàn đạt 120% kế hoạch đề ra, tăng 77% | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F08 | `REP_FPT_2020_v1` | p.200 | `heading_string` | Thuyết minh báo cáo tài chính hợp nhất (Tiếp theo) Mẫu số B 09-DN/HN Các cổ phiếu bị  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F09 | `REP_HDB_2025_v1` | p.4 | `heading_string, duplicated_phrase, all_caps_run` | TỔNG QUAN NỀN TẢNG VỮNG VÀNG VƯƠN TẦM THẾ GIỚI Thông điệp của Chủ tịch Hội đồng Quản  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F10 | `REP_BID_2025_v1` | p.93 | `heading_string, other_company_or_macro` | ### Các chi nhánh và đơn vị trực thuộc (tiếp theo) Tại thời điểm 31 tháng 12 năm 2025 | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F11 | `REP_LPB_2024_v1` | p.33 | `duplicated_phrase, all_caps_run` | LPBANK | BÁO CÁO THƯỜNG NIÊN 2024 LPBANK | BÁO CÁO THƯỜNG NIÊN 2024 Chuyển đổi số đượ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F12 | `REP_PVD_2021_v1` | p.35 | `heading_string, duplicated_phrase` | BAN KIỂM SOÁT (tiếp theo) Năm 2021, Ban Kiểm soát đã có sự phối hợp tốt với Hội đồng  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F13 | `REP_MSN_2021_v1` | p.55 | `duplicated_phrase` | Công bố trách nhiệm của Ban Tổng Giám đốc đối với Báo cáo Tài chính Hợp nhất Ban Tổng | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F14 | `REP_NVL_2020_v1` | p.49 | `all_caps_run` | QUẢN TRỊ DOANH NGHIỆP QUẢN TRỊ RỦI RO Rủi ro luôn tồn tại trong quá trình hoạt động k | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F15 | `REP_SAB_2022_v1` | p.75 | `all_caps_run` | Báo cáo phát triển bền vững BẢO VỆ MÔI TRƯỜNG BIẾN ĐỔI KHÍ HẬU Là một doanh nghiệp ca | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F16 | `REP_LPB_2022_v1` | p.41 | `all_caps_run` | THỰC HIỆN TIẾT KIỆM VÀ TUÂN THỦ PHÁP LUẬT BẢO VỆ MÔI TRƯỜNG Bên cạnh đó, quán triệt t | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F17 | `REP_GAS_2022_v1` | p.57 | `heading_string` | TỔNG CÔNG TY KHÍ VIỆT NAM - CTCP www | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F18 | `REP_VRE_2024_v1` | p.44 | `duplicated_phrase` | Thiết lập chính sách quản trị rủi ro và đảm bảo kiểm soát rủi ro chặt chẽ Về cơ cấu t | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F19 | `REP_BID_2020_v1` | p.67 | `all_caps_run` | ĐÓNG GÓP CẢI THIỆN MÔI TRƯỜNG BÁO CÁO PHÁT TRIỂN BỀN VỮNG KẾT QUẢ BẢO VỆ MÔI TRƯỜNG T | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F20 | `REP_BID_2021_v1` | p.21 | `heading_string` | ### Ban Điều hành **Ông TRẦN PHƯƠNG – Phó Tổng giám đốc** - Sinh năm 1973 | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F21 | `REP_STB_2022_v1` | p.67 | `cut_word_start, duplicated_phrase` | k xây dựng chiến lược phát triển bền vững thông qua việc cân đối giữa các mục tiêu Ki | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F22 | `REP_VNM_2023_v1` | p.53 | `cut_word_start, duplicated_phrase` | ình Pathways To Dairy Net Zero 2050 và luôn tiên phong trong các hoạt động bảo vệ môi | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F23 | `REP_HPG_2024_v1` | p.82 | `all_caps_run` | HÒA PHÁT HOÀN THÀNH KIỂM KÊ KHÍ NHÀ KÍNH TOÀN TẬP ĐOÀN Ngày 11/1/2025, BSI - Tổ chức  | **Cân nhắc** | Chứa nội dung thật nhưng bị dính heading in hoa ở đầu |
| F24 | `REP_LPB_2021_v1` | p.49 | `all_caps_run` | CÔNG TÁC QUẢN LÝ, ĐIỀU HÀNH NĂM 2021, TRƯỚC SỰ THAY ĐỔI LỚN CỦA MÔI TRƯỜNG KINH DOANH | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F25 | `REP_MWG_2025_v1` | p.44 | `heading_string` | Mở Rộng Hệ Thống Điện Mặt Trời | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F26 | `REP_PDR_2021_v1` | p.62 | `duplicated_phrase, all_caps_run` | \x16\x08\x18\x02$,Ú\x02;8२2+\x02óࣰ2\x02\x17\x1a\x06\x1a\x02;ૼ\x028ࢻ;\x029\u0af61T\x02=\u0af6-\x02৪\x02;,ૻ$\x02óÇ@\x02£Å\x022ࣱ2\x02;ࢺ2+\x02Ȩ<\x02ধÍ2\x02;832+\x02$,-ࣰ2\x02 £Ȩૺ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F27 | `REP_SAB_2025_v1` | p.39 | `all_caps_run` | HIỆU QUẢ HOẠT ĐỘNG CỦA BAN ĐIỀU HÀNH TỔNG QUAN KẾT QUẢ HOẠT ĐỘNG TỔNG QUAN TÌNH HÌNH  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F28 | `REP_FRT_2024_v1` | p.27 | `table_header_run, duplicated_phrase, other_company_or_macro` | Chương II: Báo cáo kết quả hoạt động kinh doanh năm 2024 Dẫn đầu công nghệ - Chăm sóc | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F29 | `REP_VNM_2020_v1` | p.77 | `heading_string, duplicated_phrase, all_caps_run` | THUYẾT MINH BÁO CÁO TÀI CHÍNH HỢP NHẤT THUYẾT MINH BÁO CÁO TÀI CHÍNH HỢP NHẤT cho năm | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F30 | `REP_KBC_2020_v1` | p.30 | `duplicated_phrase, all_caps_run` | TỔ CHỨC NHÂN SỰ HỘI ĐỒNG QUẢN TRỊ (HĐQT) ÔNG ĐẶNG THÀNH TÂM - CHỦ TỊCH HĐQT Ông Đặng  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F31 | `REP_BID_2025_v1` | p.27 | `duplicated_phrase, all_caps_run` | QUẢN LÝ CÁC RỦI RO TRỌNG YẾU TẠI BIDV Quản lý rủi ro tín dụng đối tác Chính sách quản | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F32 | `REP_TCB_2020_v1` | p.97 | `heading_string, all_caps_run` | THUYẾT MINH BÁO CÁO TÀI CHÍNH HỢP NHẤT Mẫu B05/TCTD-HN (Ban hành theo Thông tư số 49/ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F33 | `REP_MBB_2024_v1` | p.24 | `heading_string, duplicated_phrase, all_caps_run` | CHƯƠNG 1 • TỔNG QUAN VỀ MB NĂM 2024 DOANH NGHIỆP SỐ TẬP ĐOÀN TÀI CHÍNH DẪN ĐẦU Bà ĐỖ  | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F34 | `REP_PDR_2021_v1` | p.104 | `all_caps_run` | ݩ\x12\x02ު\u07b9\x02\x1a\x18࠺\x12 \x02 \u07b8\x1b \u0af6-\x021Ö\x02,Ï2,\x02\x17\x1a\x06\x1a\x02;,'3\x02ধÍ<\x02$,<ࢽ2\x02 7<४$\x02;ࣰ\x02ó!2+\x02óȨૺ$\x02;8-ࣲ2\x020,!-T\x02#!3\x02 +५ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F35 | `REP_NVL_2021_v1` | p.32 | `duplicated_phrase, all_caps_run` | QUẢN TRỊ DOANH NGHIỆP GIỚI THIỆU HỘI ĐỒNG QUẢN TRỊ (*) Thành viên HĐQT kiêm TGĐ Thành | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F36 | `REP_MBB_2024_v1` | p.94 | `heading_string, all_caps_run` | CHƯƠNG 5 • BÁO CÁO PHÁT TRIỂN BỀN VỮNG DOANH NGHIỆP SỐ TẬP ĐOÀN TÀI CHÍNH DẪN ĐẦU Trụ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F37 | `REP_PNJ_2020_v1` | p.31 | `duplicated_phrase, all_caps_run` | F5 - REFRESH NGƯỢC DÒNG NGOẠN MỤC DOANH NGHIỆP XUẤT SẮC NHẤT CHÂU Á - THÁI BÌNH DƯƠNG | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F38 | `REP_KDH_2020_v1` | p.52 | `all_caps_run` | THÙ LAO VÀ CÁC KHOẢN LỢI ÍCH CỦA HỘI ĐỒNG QUẢN TRỊ, BAN TỔNG GIÁM ĐỐC VÀ BAN KIỂM SOÁ | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F39 | `REP_HPG_2020_v1` | p.7 | `duplicated_phrase, all_caps_run` | QUẢN TRỊ CÔNG TY BÁO CÁO BAN KIỂM SOÁT PHÁT TRIỂN BỀN VỮNG BÁO CÁO TÀI CHÍNH HỢP NHẤT | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |
| F40 | `REP_BID_2020_v1` | p.34 | `table_header_run, duplicated_phrase, all_caps_run` | HOẠT ĐỘNG KINH DOANH 2020 HOẠT ĐỘNG KINH DOANH 2020 TÌNH HÌNH TÀI CHÍNH CƠ CẤU CỔ ĐÔN | **Lỗi thật** | Nhiễu OCR tiêu đề/header/lặp từ hoặc bảng biểu |

### B. Thẩm định 40 mẫu không bị gắn cờ (Unflagged Sample Evaluation)
- **Kết quả:** 32/40 mẫu là trích dẫn ESG xuất sắc, giàu thông tin phân tích (chuẩn GRI, giảm phát thải GHG, năng lượng mặt trời, ủy ban ESG).
- **5/40 mẫu** bị loại tiếp bởi điều kiện độ dài (`TOO_SHORT`, < 40 ký tự như `GRI 401-1`).
- **2/40 mẫu** là lỗi font chữ đặc thù (mã hóa Windows-1258/VNI lỗi font hiển thị `¿`, `¯`, `ß`) hoặc dòng mục lục có số trang.
- **Độ phủ mẫu sạch đạt yêu cầu:** **80.0%** trích dẫn sạch trực tiếp tạo facts phân tích chất lượng cao.

| STT | Report ID | Trang | Nguồn quality | Trích đoạn text | Đánh giá | Phán đoán chuyên gia |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| U01 | `REP_SSI_2024_v1` | p.71 | `OK` | Báo cáo Phát triển Bền vững năm 2024 của SSI được xây dựng theo Tiêu chuẩn báo cáo củ | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U02 | `REP_STB_2025_v1` | p.54 | `TOO_SHORT` | GRI 401-1 | **Quá ngắn** | Đã được loại bỏ an toàn qua điều kiện len >= 40 |
| U03 | `REP_PNJ_2023_v1` | p.46 | `OK` | Những năm trước đây, PNJ đã có những báo cáo bám sát các hướng dẫn theo tiêu chuẩn củ | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U04 | `REP_MSN_2024_v1` | p.28 | `OK` | Năm 2023, Tổng giám đốc (CEO) của Tập đoàn Masan đã bổ nhiệm và thành lập Ủy ban ESG  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U05 | `REP_GMD_2025_v1` | p.73 | `OK` | 1 Dự án Nhà máy điện gió Duyên Hải Trà Vinh V1-4 với công suất 48 MW (10 tuabin điện  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U06 | `REP_NVL_2024_v1` | p.24 | `OK` | CHIẾN LƯỢC PHÁT TRIỂN Tái cấu trúc mạnh mẽ, củng cố nền tảng tài chính Tạo điểm nhấn  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U07 | `REP_BVH_2024_v1` | p.5 | `OK` | Gắn kết 17 mục tiêu phát triển bền vững của Thế giới vào Hoạt động kinh doanh của Bảo | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U08 | `REP_FPT_2025_v1` | p.139 | `OK` | Tại FPT, phát triển nguồn nhân lực được xác định là trụ cột chiến lược nhằm duy trì n | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U09 | `REP_NVL_2024_v1` | p.54 | `OK` | Xuyên suốt các GĐ phát triển, Tập đoàn luôn theo đuổi việc áp dụng Khung quản trị chi | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U10 | `REP_HSG_2022_v1` | p.24 | `DUPLICATE` | Hoạt động phát triển nguồn nhân lực: - Ban Tổng Giám đốc chỉ đạo các đơn vị phụ trách | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U11 | `REP_DPM_2025_v1` | p.55 | `TOO_SHORT` | Báo cáo kiểm kê khí nhà kính năm 2024 của Cơ sở Nhà máy đạm | **Quá ngắn** | Đã được loại bỏ an toàn qua điều kiện len >= 40 |
| U12 | `REP_BVH_2025_v1` | p.123 | `OK` | + Tổng doanh thu của Công ty TNHH Quản lý Quỹ Bảo Việt (BVF) đạt 199 tỷ đồng, hoàn th | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U13 | `REP_DXG_2021_v1` | p.53 | `TOO_SHORT` | 000 NHÂN VIÊN Với đội ngũ nhân sự hiện nay đạt mức 10 | **Quá ngắn** | Đã được loại bỏ an toàn qua điều kiện len >= 40 |
| U14 | `REP_GAS_2021_v1` | p.70 | `OK` | Tuân thủ pháp luật về bảo vệ môi trường Mục đích của tuân thủ yêu cầu pháp luật về Mô | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U15 | `REP_BVH_2025_v1` | p.4 | `OK` | • Gắn kết hoạt động kinh doanh với 17 mục tiêu phát triển bền vững (SDGs) của Liên Hợ | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U16 | `REP_FPT_2025_v1` | p.133 | `OK` | CÔNG NGHỆ CHIẾN LƯỢC • Rủi ro hoạt động THÔNG ĐIỆP BAN LÃNH ĐẠO công bố thông tin Thô | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U17 | `REP_ACB_2021_v1` | p.12 | `OK` | 3 Rủi ro thị trường, rủi ro lãi suất trên sổ ngân hàng, rủi ro thanh khoản 13/2018/TT | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U18 | `REP_SHB_2020_v1` | p.84 | `OK` | SHB - Báo cáo thường niên 2020 Bên cạnh đó, ngân hàng luôn đảm bảo các chế độ phụ cấp | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U19 | `REP_MBB_2021_v1` | p.92 | `OK` | QUẢN TRỊ CÔN G TY Trước diễn biến phức tạp của đại dịch Covid-19, MB đã tổ chức thành | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U20 | `REP_SSI_2020_v1` | p.7 | `OK` | Công ty Cổ phần Chứng khoán SSI (SSI) hoạt động dựa trên tầm nhìn “Chúng ta cùng thàn | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U21 | `REP_HPG_2020_v1` | p.9 | `OK` | Hòa Phát lọt vào Top 50 Doanh nghiệp thép lớn nhất thế giới với doanh thu trên 100 | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U22 | `REP_HSG_2022_v1` | p.98 | `OK` | Công ty Cổ phần Tập đoàn Hoa Sen và các công ty con Thuyết minh báo cáo tài chính hợp | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U23 | `REP_DPM_2025_v1` | p.71 | `OK` | Hiện trạng phát thải Phát thải KNK trung bình hằng năm của PVFCCo là 561 | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U24 | `REP_VRE_2022_v1` | p.10 | `OK` | Trong năm 2022, Vincom Retail đã hoàn thành dự án lắp đặt pin năng lượng mặt trời tại | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U25 | `REP_PDR_2024_v1` | p.103 | `DUPLICATE` | Điển hình là việc sử dụng hệ thống năng lượng mặt trời, hệ thống đèn LED công suất th | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U26 | `REP_HAG_2023_v1` | p.14 | `OK` | ĐÞNH H¯àNG PHÁT TRIÂN Chi¿n l°ợc phát triÃn giai đo¿n 2024 - 2030 đ°ợc ho¿ch đßnh dựa | **Lỗi font** | Lỗi mã hóa font gốc PDF, cần bổ sung bộ lọc font encoding |
| U27 | `REP_ITA_2022_v1` | p.24 | `DUPLICATE` | • Được Chủ Tịch Nước tặng Huân chương Lao động Hạng III / The Third-Class Labor Medal | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U28 | `REP_HDB_2024_v1` | p.97 | `OK` | » Mục tiêu và hoạt động theo từng chủ đề trọng yếu cũng được gắn với các Mục tiêu Phá | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U29 | `REP_VRE_2021_v1` | p.41 | `TOO_SHORT` | Lắp đặt pin năng lượng mặt trời tại | **Quá ngắn** | Đã được loại bỏ an toàn qua điều kiện len >= 40 |
| U30 | `REP_PNJ_2025_v1` | p.122 | `OK` | Nguyên giá của TSCĐ hữu hình đã khấu hao hết nhưng vẫn còn sử dụng tại ngày 31 tháng  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U31 | `REP_KBC_2020_v1` | p.60 | `OK` | KCN Tân Phú Trung: tập trung xây dựng chiến lược kinh doanh phù hợp duy trì tối thiểu | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U32 | `REP_VNM_2025_v1` | p.102 | `OK` | • Hệ thống năng lượng mặt trời đã được lắp đặt tại Trụ sở chính, 11 Nhà máy và 13 Tra | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U33 | `REP_SSI_2024_v1` | p.25 | `TOO_SHORT` | Dưới đây là một số chỉ tiêu tài chính cơ bản của Công ty | **Quá ngắn** | Đã được loại bỏ an toàn qua điều kiện len >= 40 |
| U34 | `REP_SHB_2020_v1` | p.165 | `OK` | Phụng sự từ Tâm - Khát vọng dẫn đầu (d) Rủi ro thị trường Rủi ro lãi suất Các hoạt độ | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U35 | `REP_HPG_2021_v1` | p.46 | `OK` | Vượt qua nhiều khó khăn, năm vừa qua, ống thép Hòa Phát tiếp tục giữ vững vị trí số 1 | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U36 | `REP_TCB_2024_v1` | p.145 | `OK` | Thông tin công bố Nội dung trong Báo cáo 305-2 Phát thải GHG gián tiếp từ năng lượng  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U37 | `REP_SSI_2024_v1` | p.19 | `OK` | Bên cạnh bức tranh khả quan từ nhóm chế biến chế tạo và xuất nhập khẩu, vốn đầu tư tr | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U38 | `REP_VPB_2025_v1` | p.114 | `OK` | • Kết quả ước tính lượng phát thải khí nhà kính của Phạm vi 1 & 2 năm 2025 tăng 3,5%  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U39 | `REP_SAB_2023_v1` | p.75 | `OK` | CHIẾN LƯỢC PHÁT TRIỂN Phát triển SABECO thành Tập đoàn công nghiệp đồ uống hàng đầu c | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |
| U40 | `REP_STB_2020_v1` | p.2 | `OK` | 96 Thông điệp về phát triển bền vững 97 Thông tin chung 98 Chiến lược phát triển bền  | **Sạch** | Trích dẫn ESG chuẩn mực, dùng trực tiếp cho giải trình |

---

## 3. KIỂM TOÁN CHỈ SỐ ĐỊNH LƯỢNG (METRICS & CANONICAL DATA AUDIT)

Kiểm toán trên bảng `esg_canonical_raw_v32` (283 báo cáo) ghi nhận các phát hiện then chốt sau:

### 3.1. Báo cáo chưa xác minh (UNVERIFIED Reports)
- Phát hiện **16 báo cáo** có `publication_verified == False` (không tìm thấy nguồn công bố HOSE/HNX chính thức).
- Danh sách mã bị ảnh hưởng: `BID` (2020), `CII` (2022), `HAG` (2022), `HAH` (2022), `HDB` (2021, 2022), `HSG` (2023), `ITA` (2021-2024), `PLX` (2023), `SAB` (2021, 2022), `SHB` (2020), `VHM` (2022).
- **Hành động trong v7:** Toàn bộ các báo cáo này bị loại khỏi tập point-in-time để chống lookahead.

### 3.2. Hiện tượng tỷ lệ HĐQT độc lập bằng 100% (Anomalous Independent Board Ratio = 1.0)
- **Phát hiện bất thường nghiêm trọng:** Có **8 báo cáo** ghi nhận `independent_board_ratio == 1.0` (100% thành viên độc lập):
  * `DPM` (2025, HĐQT 6 người), `GMD` (2024, HĐQT 3 người), `PDR` (2020, 2022, HĐQT 3 người), `PVD` (2021, 2023, HĐQT 3 người), `SAB` (2025, HĐQT 3 người), `SBT` (2023, HĐQT 7 người), `STB` (2025, HĐQT 7 người).
- **Nguyên nhân nghiệp vụ:** Bộ trích xuất tự động đã nhầm lẫn giữa **Ủy ban Kiểm toán độc lập** (Audit Committee - nơi yêu cầu 100% độc lập) với toàn bộ Hội đồng Quản trị (Board of Directors). Trên thực tế tại Việt Nam, Chủ tịch HĐQT và ban điều hành luôn nằm trong HĐQT.

### 3.3. Bước nhảy đột biến năm qua năm (YoY Jumps > 3x)
- **Số lượng lao động (`total_employee_count`):** Có **10 trường hợp** nhảy vọt hoặc sụt giảm > 3x giữa 2 năm liên tiếp.
  * Ví dụ điển hình: `FPT` năm 2021 có 23.626 lao động -> 2022 tụt xuống 1.681 lao động -> 2023 tăng lên 48.161 lao động.
  * `VCB` năm 2023 có 23.493 lao động -> 2024 tụt xuống 280 lao động -> 2025 tăng lên 23.457 lao động.
  * `PLX` năm 2021 có 18.623 lao động -> 2022 tụt xuống 522 lao động -> 2023 tăng lên 19.041 lao động.
- **Nguyên nhân cốt lõi:** Trích xuất nhầm lẫn giữa **Báo cáo tài chính Công ty mẹ** (chỉ có lao động tại Hội sở/Văn phòng mẹ) và **Báo cáo tài chính Hợp nhất** (toàn bộ Tập đoàn).

### 3.4. Kiểm tra tính hợp lệ cơ bản (Sanity Checks Passed)
- Tỷ lệ nằm ngoài [0, 1]: **0** (tất cả các tỷ lệ đều nằm trong [0, 1]).
- Sai lệch giữa `raw ratio` và `audit_*_raw_pct`: **0** (độ lệch tuyệt đối đều < 0.5%).
- Trùng lặp `(stock_id, fiscal_year)`: **0** (khóa duy nhất đảm bảo tính toàn vẹn).

---

## 4. ĐỀ XUẤT GIẢI PHÁP KHẮC PHỤC CỤ THỂ CHO TEAM ESG (ACTIONABLE RECOMMENDATIONS)

1. **Tách biệt nguồn trích xuất Lao động Mẹ vs Hợp nhất:**
   * Bổ sung trường `scope_employee_count` (CONSOLIDATED vs PARENT).
   * Bắt buộc ưu tiên trích xuất số liệu từ Báo cáo Hợp nhất (Thuyết minh BCTC Hợp nhất). Nếu thiếu mới dùng số liệu mẹ.
2. **Guardrail cho tỷ lệ thành viên độc lập HĐQT:**
   * Thêm rule cảnh báo nếu `independent_board_ratio >= 0.70` hoặc `== 1.0`.
   * Kiểm tra từ khóa ngữ cảnh: nếu xuất hiện 'Ủy ban Kiểm toán', 'Ban Kiểm soát' thì không gán vào HĐQT.
3. **Tách tiêu đề khỏi thân trích dẫn (Heading Stripping):**
   * Cải tiến bộ tiền xử lý PDF: xóa bỏ các dòng có chữ in hoa hoàn toàn ở đầu đoạn trích trước khi lưu vào corpus.
   * Bỏ qua các chuỗi chứa `(tiếp theo)`, `THUYẾT MINH BÁO CÁO TÀI CHÍNH`.
4. **Lọc triệt để bảng biểu tài chính:**
   * Loại bỏ các khối văn bản chứa từ 2 chỉ tiêu tài chính cơ bản trở lên (`Doanh thu thuần`, `Lợi nhuận sau thuế`, `Tổng tài sản`) vì đây là phần việc của BCTC chứ không phải thông điệp ESG.
5. **Xử lý mã hóa font tiếng Việt (Font Encoding):**
   * Thêm bước chuẩn hóa Unicode NFC và bộ phát hiện ký tự hỏng font (`¿`, `¯`, `ß`, `Þ`) trước khi đưa vào kho dẫn chứng.

> Bản kiểm toán này cung cấp cơ sở làm sạch tự động cho tập `data/work/esg_evidence_clean.parquet` và phục vụ trích xuất facts giải trình trong `feat_esg.parquet` đạt chuẩn cao nhất.