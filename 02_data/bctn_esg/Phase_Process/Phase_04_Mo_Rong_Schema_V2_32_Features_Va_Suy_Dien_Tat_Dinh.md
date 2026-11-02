# GIAI ĐOẠN 4: MỞ RỘNG SCHEMA V2 32 PRIMARY FEATURES & SUY DIỄN TOÁN HỌC TẤT ĐỊNH

**Mã giai đoạn:** `PHASE-04-SCHEMA-V2-EXPANSION-DERIVATIONS`  
**Khung thời gian:** Ngày 09 – 10 tháng 10 năm 2026  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `src/schemas.py`, `src/feature_extractor_v2.py`, `src/text_normalizer.py`, `tests/test_normalizer.py`  
**Tệp dữ liệu đầu ra:** `data/<TICKER>/<YEAR>/features_v2.json`, `data/<TICKER>/<YEAR>/features_v2.md`  

---

## 1. MỤC TIÊU VÀ SỰ CẦN THIẾT CỦA SCHEMA V2

Phiên bản sơ khởi (V1) chỉ trích xuất 19 chỉ tiêu ESG cơ bản, để lộ nhiều khoảng trống lớn khi phục vụ mô hình định giá và phân tích rủi ro đa phương thức (Multi-modal Transformer). Doanh nghiệp cần các biến số trực giao (Orthogonal Features) không trùng lặp với BCTC:
- **Quản trị công ty (Corporate Governance):** Cơ cấu và tính độc lập của HĐQT, quy tắc phân quyền giữa Chủ tịch và CEO theo Nghị định 155/2020/NĐ-CP.
- **Nguồn nhân lực (Human Capital):** Tỷ lệ bình đẳng giới, năng lực đào tạo nhân sự, tỷ lệ biến động nhân sự cấp cao.
- **Rủi ro phi tài chính & Chiến lược:** Đánh giá rủi ro an ninh mạng, rủi ro pháp lý và thích ứng biến đổi khí hậu.

---

## 2. DANH MỤC 32 PRIMARY FEATURES TRONG SCHEMA V2

Schema V2 quy định chặt chẽ **đúng 32 Primary Features** chia thành 5 nhóm chuyên biệt:

```text
SCHEMA V2 (32 FEATURES)
├── Group A: Môi trường & Khí hậu (8 Features)
│   ├── scope1                     (Phát thải KNK trực tiếp - tCO2e)
│   ├── scope2                     (Phát thải KNK gián tiếp từ điện - tCO2e)
│   ├── has_ghg_inventory          (Cờ xác nhận có kiểm kê khí nhà kính - Bool)
│   ├── ghg_standard               (Tên tiêu chuẩn kiểm kê: ISO 14064, GHG Protocol...)
│   ├── has_gri_standards          (Cờ tuân thủ bộ tiêu chuẩn báo cáo GRI - Bool)
│   ├── sdg_count                  (Số lượng mục tiêu UN SDGs cam kết: 0 - 17)
│   ├── renewable_energy_amount    (Sản lượng điện tái tạo tiêu thụ - kWh/MWh/GJ)
│   └── renewable_energy_share     (Tỷ trọng năng lượng tái tạo - %)
│
├── Group B: Nguồn nhân lực & Lao động (7 Features)
│   ├── female_workforce_ratio     (Tỷ lệ lao động nữ toàn công ty - %)
│   ├── female_employee_count      (Số lượng lao động nữ - Người)
│   ├── training_hours_total       (Tổng số giờ đào tạo trong năm - Giờ)
│   ├── training_hours_per_employee(Số giờ đào tạo bình quân / nhân viên - Giờ/người)
│   ├── employee_turnover_rate     (Tỷ lệ nghỉ việc / thôi việc - %)
│   ├── employee_growth_rate       (Tốc độ tăng trưởng nhân sự so với năm trước - %)
│   └── female_management_ratio    (Tỷ lệ nữ trong ban quản lý / lãnh đạo - %)
│
├── Group C: Quản trị doanh nghiệp (8 Features)
│   ├── board_size                 (Tổng số thành viên HĐQT - Người)
│   ├── independent_board_ratio    (Tỷ lệ thành viên HĐQT độc lập - %)
│   ├── female_board_ratio         (Tỷ lệ thành viên nữ trong HĐQT - %)
│   ├── board_meetings             (Số phiên họp HĐQT tổ chức trong năm - Phiên)
│   ├── board_attendance_rate      (Tỷ lệ tham dự họp HĐQT bình quân - %)
│   ├── ceo_chair_duality          (Kiêm nhiệm Chủ tịch HĐQT và CEO - Bool)
│   ├── management_change          (Có biến động nhân sự ban điều hành - Bool)
│   └── auditor_change             (Có thay đổi công ty kiểm toán độc lập - Bool)
│
├── Group D: Rủi ro & Chiến lược (6 Features)
│   ├── climate_risk_disclosed        (Công bố rủi ro biến đổi khí hậu - Bool)
│   ├── cybersecurity_risk_disclosed  (Công bố rủi ro an ninh mạng/CNTT - Bool)
│   ├── regulatory_risk_disclosed     (Công bố rủi ro tuân thủ pháp lý - Bool)
│   ├── digital_transformation        (Định hướng chuyển đổi số & công nghệ - Bool)
│   ├── innovation_rd_focus           (Tập trung đổi mới sáng tạo, nghiên cứu & phát triển R&D - Bool)
│   └── expansion_plan                (Kế hoạch mở rộng công suất, chuỗi chi nhánh, M&A - Bool)
│
└── Group E: Công bố & Tự sự Narrative (3 Features)
    ├── esg_disclosure_feature_count  (Số lượng chỉ tiêu ESG được công bố thực tế: 0 - 32)
    ├── summary_rationale             (Văn bản phân tích lập luận tổng hợp thực trạng ESG doanh nghiệp)
    └── key_risks_gaps                (Danh sách các rủi ro trọng yếu, lỗ hổng công bố và mâu thuẫn nội tại)
```

---

## 3. BỘ 19 TRƯỜNG HỢP SUY DIỄN TOÁN HỌC TẤT ĐỊNH (DETERMINISTIC DERIVATIONS)

Nhằm tối đa hóa độ bao phủ mà không làm sai lệch tính căn cứ thực tế, module `apply_safe_derivations.py` và `FeatureExtractorV2` cài đặt và thực thi **19 trường hợp suy diễn tất định an toàn (Safe Deterministic Derivations)** đã được kiểm chứng đối soát 100%:

### 3.1 17 Trường hợp Thu hồi Quy mô HĐQT (`board_size`) từ Mẫu số Căn cứ Tỷ lệ
Khi trường `board_size` bị khuyết nhưng trong các câu văn căn cứ (grounded evidence) của `independent_board_ratio` hoặc `female_board_ratio` có chứa mẫu số chỉ rõ tổng số thành viên HĐQT (bắt mẫu regex `/\s*(\d{1,2})\s*thành viên` với $3 \le \text{board\_size} \le 25$), hệ thống tự động suy diễn và điền quy mô HĐQT thực tế:
- **Số lượng:** **17 trường hợp báo cáo** được khôi phục thành công.
- **Nguồn trích dẫn:** Gán `source = "DERIVED_FROM_GROUNDED_VALUES"`, giữ nguyên số trang gốc của tỷ lệ HĐQT đã được thẩm định.

### 3.2 2 Trường hợp Tính Giờ Đào tạo Bình quân (`training_hours_per_employee`)
Tại 2 báo cáo có đầy đủ căn cứ thực tế về Tổng số giờ đào tạo (`training_hours_total`) và Tổng số lao động (`total_employee_count`), hệ thống thực hiện phép chia tất định để thu hồi chỉ tiêu giờ đào tạo bình quân trên mỗi nhân viên:
1. **SBT-2024 (Thành Thành Công - Biên Hòa):**
   - Căn cứ: Tổng giờ đào tạo $116.660\text{ giờ}$ / Tổng nhân sự $335\text{ người}$ (trang 145).
   - Suy diễn: `training_hours_per_employee = 348.24 giờ/người` (gắn nhãn `DERIVED_FROM_GROUNDED_VALUES`).
2. **VPB-2022 (VPBank):**
   - Căn cứ: Tổng giờ đào tạo $881.457\text{ giờ}$ / Tổng nhân sự $29.111\text{ người}$ (trang 138).
   - Suy diễn: `training_hours_per_employee = 30.28 giờ/người` (gắn nhãn `DERIVED_FROM_GROUNDED_VALUES`).

### 3.3 Các Quy tắc Tất định Bổ trợ Cốt lõi
- **Kiểm kê phát thải:** Tự động gán `has_ghg_inventory = True` nếu `scope1 is not null` hoặc `scope2 is not null`.
- **Mục tiêu SDGs:** `sdg_count = len(unique_sdgs)` được trích xuất từ danh sách mục tiêu 1 đến 17.
- **Kiêm nhiệm CEO - Chủ tịch:** So khớp chuỗi họ tên Chủ tịch HĐQT và Tổng Giám đốc. Nếu khác nhau rõ ràng, gán `ceo_chair_duality = False` theo quy định Nghị định 155/2020/NĐ-CP.
- **Bảo tồn nguồn gốc (Provenance Tagging):** Mọi giá trị suy diễn đều được gắn nhãn `source: DERIVED_FROM_GROUNDED_VALUES` để phân biệt hoàn toàn với trích xuất trực tiếp nguyên văn.

---

## 4. HỆ THỐNG PHÂN LOẠI TRẠNG THÁI NULL (NULL TAXONOMY)

Tuyệt đối cấm để giá trị `null` mơ hồ mà không có lý do. Mỗi trường dữ liệu rỗng phải mang một trong các nhãn phân loại:
- `NOT_DISCLOSED_CONFIRMED`: Doanh nghiệp có phát hành BCTN hợp lệ nhưng không công bố chỉ tiêu này.
- `SOURCE_NOT_YET_AVAILABLE`: Toàn bộ các slot năm 2026 khi doanh nghiệp chưa kết thúc năm tài chính.
- `SOURCE_MISSING`: File PDF không tìm thấy trên cổng thông tin (`DCM-2020`, `ITA-2025`, `SBT-2025`).
- `SOURCE_INVALID`: File PDF bị hỏng hoặc không phải BCTN (`GAS-2024`, `ITA-2020`).
- `INSUFFICIENT_COMPARABLE_HISTORY`: Thiếu dữ liệu năm liền trước để tính tỷ lệ tăng trưởng.

---

## 5. KẾT QUẢ XUẤT SONG SONG (DUAL OUTPUT) TRÊN 336 SLOTS

Hệ thống đã khởi tạo hoàn tất **cặp tệp song song cho toàn bộ 336 slots** ($48 \times 7$):
- `data/<TICKER>/<YEAR>/features_v2.json`: File cấu trúc máy đọc (Machine-readable) phục vụ huấn luyện AI.
- `data/<TICKER>/<YEAR>/features_v2.md`: Bản trình bày báo cáo dạng bảng và trích dẫn bằng chứng (Human-readable) phục vụ công tác thanh tra độc lập.
- Đạt tính toàn vẹn (Parity) $100\%$ giữa định dạng JSON và Markdown.
