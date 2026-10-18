# NHẬT KÝ THỰC THI MODULE ESG (V7 EXPLANATION FEATURES LOG)

> **Module:** `esg` (Corporate Governance & ESG Facts Pipeline)  
> **Thời gian chạy:** 11.14 giây (< 3 phút theo spec)  
> **Tổng số mẫu:** 79.676 mẫu (khớp 100% skeleton)  

---

## 1. NỘI DUNG VÀ TỔNG QUAN ĐẶC TRƯNG ĐƯỢC TÍNH TOÁN

- **Đặc trưng số học (`f_esg_*`):** 21 cột (float; NaN khi không tính được hoặc chưa có BCTN):
  * Tính sẵn có & độ tươi mới: `f_esg_report_available`, `f_esg_fiscal_year`, `f_esg_sessions_since_effective`, `f_esg_is_fresh` (fresh <= 20 phiên).
  * Mức độ quản trị & nhân sự: `f_esg_board_size`, `f_esg_independent_board_ratio`, `f_esg_female_board_ratio`, `f_esg_female_workforce_ratio`, `f_esg_total_employee_count`.
  * Biến động năm qua năm (YoY changes): `f_esg_delta_*` so với BCTN đã xác minh liền trước của cùng mã cổ phiếu.
  * Thông lệ mới áp dụng (Newly adopted practices): `f_esg_new_has_gri_standards`, `f_esg_new_has_sdgs_alignment`, `f_esg_new_has_ghg_inventory`, `f_esg_new_has_renewable_energy`, `f_esg_new_has_independent_assurance`, `f_esg_count_new_practices`.
  * Trích dẫn sạch khả dụng: `f_esg_n_usable_quotes`.
- **Sự kiện giải trình (`facts_esg`):** Danh sách JSON các facts chuẩn hóa (`common.fact`):
  * Sự kiện công bố BCTN mới trong vòng 20 phiên (`report_freshness`).
  * Biến động đáng kể về tỷ lệ độc lập (>= 5%), tỷ lệ nữ (>= 5%), quy mô HĐQT (>= 2).
  * Các thông lệ mới được công bố trong kỳ.
  * Tối đa 2 trích dẫn sạch khả dụng tốt nhất (ưu tiên target/policy/actual về chiến lược, rủi ro, quản trị) với độ dài <= 220 ký tự, không cắt cụt từ.

---

## 2. ĐỘ BAO PHỦ THEO TẬP DỮ LIỆU (COVERAGE BY SPLIT)

| Split | Tổng số mẫu | Có BCTN hợp lệ | Tỷ lệ có BCTN | Mẫu BCTN mới (<= 20 phiên) | Mẫu có ít nhất 1 Fact |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `train` | 59.889 | 42.930 | 71.7% | 3.675 (6.1%) | 34.440 (57.5%) |
| `val` | 5.358 | 5.358 | 100.0% | 945 (17.6%) | 4.253 (79.4%) |
| `test` | 13.959 | 13.959 | 100.0% | 987 (7.1%) | 11.485 (82.3%) |
| `embargo_1` | 235 | 235 | 100.0% | 0 (0.0%) | 170 (72.3%) |
| `embargo_2` | 235 | 235 | 100.0% | 0 (0.0%) | 190 (80.9%) |

---

## 3. BA MẪU MINH HỌA TIÊU BIỂU (3 EXAMPLE SAMPLES WITH FACTS)

### Ví dụ 1: Mẫu `PDR_20230626` (FY2022, phiên thứ 42 sau công bố)
- **Đặc trưng chính:**
  * `f_esg_is_fresh`: 0.0, `f_esg_count_new_practices`: 1.0, `f_esg_n_usable_quotes`: 1.0
  * `f_esg_independent_board_ratio`: 1.0, `f_esg_delta_independent_board_ratio`: nan
- **Danh sách facts (`facts_esg`):**
  * `[new_has_renewable_energy]` (salience=2.0 hướng +): "Báo cáo thường niên năm nay lần đầu ghi nhận: có sử dụng năng lượng tái tạo." [SRC: `esg:REP_PDR_2022_v1:has_renewable_energy`]
  * `[quote_e]` (salience=1.2 hướng +): "Điển hình là việc sử dụng hệ thống năng lượng mặt trời, hệ thống đèn LED công suất thấp và các giải pháp điều khiển thông minh trong căn hộ." [SRC: `esg:REP_PDR_2022_v1:p80`]

### Ví dụ 2: Mẫu `MSN_20231204` (FY2022, phiên thứ 176 sau công bố)
- **Đặc trưng chính:**
  * `f_esg_is_fresh`: 0.0, `f_esg_count_new_practices`: 2.0, `f_esg_n_usable_quotes`: 6.0
  * `f_esg_independent_board_ratio`: nan, `f_esg_delta_independent_board_ratio`: nan
- **Danh sách facts (`facts_esg`):**
  * `[new_has_gri_standards]` (salience=2.0 hướng +): "Báo cáo thường niên năm nay lần đầu ghi nhận: áp dụng chuẩn GRI." [SRC: `esg:REP_MSN_2022_v1:has_gri_standards`]
  * `[new_has_sdgs_alignment]` (salience=2.0 hướng +): "Báo cáo thường niên năm nay lần đầu ghi nhận: gắn với mục tiêu SDGs." [SRC: `esg:REP_MSN_2022_v1:has_sdgs_alignment`]
  * `[quote_e]` (salience=1.2 hướng +): "Chúng tôi phụng sự khách hàng và các bên liên quan bằng cách tạo ra những tác động có ý nghĩa nhằm giúp Masan đạt được các Mục tiêu Phát triển Bền vững của Liên Hợp Quốc (UN SDG)." [SRC: `esg:REP_MSN_2022_v1:p27`]
  * `[quote_g]` (salience=1.2 hướng +): "Đạo đức kinh doanh, cạnh tranh công bằng và quản trị Giữ vững đạo đức Masan chịu trách nhiệm" [SRC: `esg:REP_MSN_2022_v1:p37`]

### Ví dụ 3: Mẫu `CII_20260302` (FY2024, phiên thứ 231 sau công bố)
- **Đặc trưng chính:**
  * `f_esg_is_fresh`: 0.0, `f_esg_count_new_practices`: 0.0, `f_esg_n_usable_quotes`: 2.0
  * `f_esg_independent_board_ratio`: 0.2857, `f_esg_delta_independent_board_ratio`: nan
- **Danh sách facts (`facts_esg`):**
  * `[quote_g]` (salience=1.2 hướng +): "Dự án cao tốc Trung Lương – Mỹ Thuận The Trung Luong - My Thuan Expressway Project LĨNH VỰC KINH DOANH 1" [SRC: `esg:REP_CII_2024_v1:p20`]
  * `[quote_e]` (salience=1.2 hướng +): "THÀNH VÀ PHÁT TRIỂN Năm 2008: Động thổ công trình Lữ Gia Plaza; thu phí giao thông trên Xa Lộ Hà Nội để hoàn vốn đầu tư xây dựng cầu Rạch Chiếc" [SRC: `esg:REP_CII_2024_v1:p9`]

---

## 4. ĐÁNH GIÁ NGHIỆP VỤ VÀ CÁC ĐIỂM CẦN LƯU Ý (DOUBTS & LIMITATIONS)

1. **Độ thưa của dữ liệu BCTN hàng năm:**
   - Mỗi mã cổ phiếu chỉ phát hành BCTN 1 lần/năm (tháng 3 đến tháng 5). Do đó, các đặc trưng mức độ (level) và biến động YoY giữ nguyên trạng thái trong suốt cả năm cho đến kỳ công bố tiếp theo.
   - Tín hiệu động lực ngắn hạn chủ yếu đến từ cờ `f_esg_is_fresh` (20 phiên đầu sau công bố).
2. **Chênh lệch số lượng dẫn chứng giữa các trụ cột:**
   - Trong kho trích dẫn gốc, trụ cột S chỉ có 241 dẫn chứng trên toàn thị trường, dẫn đến chỉ 27.7% báo cáo có dẫn chứng khả dụng cho S.
   - Ngược lại, trụ cột G và E có độ phủ dẫn chứng cao hơn nhiều (52.6% và 61.0%).
3. **Kiểm soát tính không dự phóng (Anti-lookahead):**
   - 100% mẫu được gán BCTN thông qua `effective_session <= date_sample` (chỉ sử dụng báo cáo đã xác minh công bố chính thức).
   - 16 báo cáo không rõ nguồn công bố đã bị loại hoàn toàn.