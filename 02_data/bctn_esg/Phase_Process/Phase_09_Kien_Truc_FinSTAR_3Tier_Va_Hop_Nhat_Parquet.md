# GIAI ĐOẠN 9: ĐỘT PHÁ KIẾN TRÚC FINSTAR 3-TIER, TRẦN CHỐNG TẨY XANH & HỢP NHẤT PARQUET TỐI CAO

**Mã giai đoạn:** `PHASE-09-FINSTAR-3TIER-PARQUET-CONSOLIDATION`  
**Khung thời gian:** Ngày 10 – 11 tháng 10 năm 2026  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `src/run_finstar_283_pipeline.py`, `src/merge_esg_addon_parquet.py`, `src/finstar_evaluator.py`, `src/finstar_extractor.py`  
**Tập tin Artifact chính thức:**
- `data/esg_addon.parquet` (1.696.505 bytes, ~1.62 MB, 283 hàng $\times$ 41 cột)
- `data/esg_addon_features.parquet` (Tập tin alias đồng bộ song song, 283 hàng $\times$ 41 cột)
- `data/annual_report_evidence_features.parquet` (1.562.086 bytes, 283 hàng $\times$ 12 cột)
- `data/esg_addon_features.csv` (26.635 bytes, 283 hàng $\times$ 27 cột)
- `data/evidence_units.jsonl` (1.476.504 bytes, 1.916 fact units)
- `data/esg_explain_ground_truth.jsonl` (217.428 bytes, 283 XAI profiles)

---

## 1. BỐI CẢNH VÀ ĐỘT PHÁ CỦA KIẾN TRÚC FINSTAR 3-TIER

Sau khi hoàn thành Sổ cái Giám định ở Giai đoạn 8, hệ thống đối mặt với bài toán cấu trúc hóa dữ liệu phục vụ huấn luyện mô hình học sâu đa thể thức (Multi-modal Transformer):
- Các mô hình AI tài chính hiện đại đòi hỏi sự kết hợp đồng thời giữa **Văn bản định tính (Narrative text)**, **Dữ liệu dạng bảng chuỗi thời gian (Tabular time-series)** và **Minh chứng giải thích được (Explainable Ground Truth)**.
- Kiến trúc cũ lưu trữ phân mảnh trong hàng trăm file JSON nhỏ gây thắt nút cổ chai I/O khi nạp batch vào PyTorch DataLoader.
- Dự án quyết định tái cấu trúc toàn diện thành **Kiến trúc FinSTAR 3-Tier Enterprise** và hợp nhất thành một tập tin Parquet tối cao duy nhất.

---

## 2. CHI TIẾT 3 TẦNG TRONG KIẾN TRÚC FINSTAR

```text
+===================================================================================================+
|                                    FINSTAR 3-TIER ARCHITECTURE                                    |
+===================================================================================================+
|                                                                                                   |
|  [TIER 1: TABULAR NARRATIVE DISCLOSURES] (annual_report_evidence_features.parquet)                |
|  - 8 Cột văn bản phân tích ngữ nghĩa chuyên sâu (đã lọc sạch boilerplate, bảo toàn ngữ cảnh):     |
|    1. strategy_text         : Tầm nhìn, định hướng chiến lược 3-5 năm và tái cấu trúc             |
|    2. esg_environment_text  : Chính sách quản lý môi trường, năng lượng xanh, xử lý chất thải    |
|    3. esg_social_text       : Trách nhiệm xã hội, chế độ đãi ngộ, bình đẳng giới và an toàn       |
|    4. esg_governance_text   : Đánh giá cơ cấu HĐQT, tính độc lập, kiểm soát nội bộ & minh bạch    |
|    5. mda_management_text   : Thông điệp phân tích kết quả kinh doanh từ TGĐ và Ban Điều hành     |
|    6. business_plan_text    : Kế hoạch doanh thu, lợi nhuận và mục tiêu tăng trưởng năm tới       |
|    7. risk_factors_text     : Nhận diện rủi ro thị trường, lãi suất, tỷ giá và an ninh mạng       |
|    8. capex_projects_text   : Các dự án nhà máy mới, khu công nghiệp và đầu tư trọng điểm         |
|  - Lọc phân đoạn động bằng Dynamic TF-IDF & Semantic Lexicon Scoring                              |
|                                                                                                   |
|                                         │                                                         |
|                                         ▼                                                         |
|                                                                                                   |
|  [TIER 2: CONTINUOUS NUMERICAL & ESG SCORING] (esg_addon_features.csv)                            |
|  - 25 Chỉ số định lượng liên tục và cờ Boolean với bộ lọc phân cực phủ định (Negative Polarity)   |
|  - Hệ thống tính điểm chuẩn hóa liên tục trong đoạn [0.0 - 1.0] cho 3 trụ cột và tổng thể:        |
|    * e_score               : Điểm số trụ cột Môi trường (Environment)                             |
|    * s_score               : Điểm số trụ cột Xã hội (Social)                                      |
|    * g_esg_score           : Điểm số Quản trị ESG chuyên sâu (Governance)                         |
|    * overall_esg_score     : Điểm số tổng hợp ESG toàn diện doanh nghiệp                          |
|  - CƠ CHẾ TRẦN BẢO VỆ CHỐNG TẨY XANH (ANTI-GREENWASHING CEILING):                                  |
|    Nếu doanh nghiệp không có Báo cáo kiểm kê KNK hoặc Báo cáo kiểm toán độc lập bên thứ ba        |
|    (Third-party Assurance), điểm e_score bị chặn trần <= 0.60 và overall_esg_score tương ứng.    |
|                                                                                                   |
|                                         │                                                         |
|                                         ▼                                                         |
|                                                                                                   |
|  [TIER 3: EVIDENCE FACT UNITS & XAI PROFILES] (evidence_units.jsonl, esg_explain_ground_truth)   |
|  - 1.916 Đơn vị dữ liệu căn cứ (Fact Units) có trích dẫn số trang chính xác và source_id          |
|  - 283 Bản ghi giải thích lý do XAI (Explainable AI Ground Truth Profile) minh bạch từng quyết định|
|    gồm: summary_rationale, key_strengths, key_risks_or_gaps, verified_standards, evidence_json   |
|                                                                                                   |
|                                         │                                                         |
|                                         ▼                                                         |
|                                                                                                   |
|  [HỢP NHẤT TỐI CAO] ──> data/esg_addon.parquet (283 Hàng x 41 Cột Chuẩn Mực Tuyệt Đối)             |
+===================================================================================================+
```

---

## 3. CƠ CHẾ BẢO VỆ CHỐNG TẨY XANH (ANTI-GREENWASHING INTEGRITY GUARD)

Một rủi ro lớn trong phân tích ESG tại các thị trường mới nổi là hiện tượng doanh nghiệp đưa ra các cam kết hoa mỹ nhưng không có hành động cụ thể (Greenwashing). Hệ thống FinSTAR cài đặt thuật toán kiểm soát trần:
1. **Kiểm tra Bảo đảm Độc lập & Kiểm kê KNK (GHG Inventory & Assurance Check):** Quét BCTN tìm kiếm báo cáo kiểm toán độc lập về phát triển bền vững từ các đơn vị kiểm toán uy tín (Big 4 hoặc tổ chức chứng nhận ISO) và kiểm kê phát thải Scope 1/2.
2. **Áp trần điểm số:** Nếu không có báo cáo kiểm toán độc lập hoặc không đo lường phát thải KNK:
   $$\text{e\_score} \le 0.60 \quad \text{và} \quad \text{overall\_esg\_score} = \min(\text{Raw\_Score}, 0.60)$$
3. **Kết quả kiểm toán trên 283 báo cáo:** **0 trường hợp vi phạm trần tẩy xanh**. Các doanh nghiệp tuyên bố điểm cao đều có báo cáo kiểm toán đi kèm hoặc bị giới hạn đúng mức quy định.

---

## 4. QUY TRÌNH HỢP NHẤT VÀ THẨM ĐỊNH TỆP PARQUET TỐI CAO (`src/merge_esg_addon_parquet.py`)

Script `src/merge_esg_addon_parquet.py` thực hiện chuỗi ghép nối tất định không suy diễn:
1. Đọc và hợp nhất Tier 1 (8 cột Narrative) và Tier 2 (25 cột số liệu ESG) theo cặp khóa `(ticker, year)`.
2. Tích hợp hồ sơ lập luận XAI và chuỗi bằng chứng JSON: `summary_rationale`, `key_strengths`, `key_risks_or_gaps`, `verified_standards`, `total_evidences`, `evidence_json`.
3. Bổ sung trường ngành kinh tế `sector` từ `Universe.json`.
4. Kiểm tra kiểu dữ liệu PyArrow và ghi ra file nhị phân **`data/esg_addon.parquet`** cùng alias **`data/esg_addon_features.parquet`**.

### Bảng Danh Mục Toàn Bộ 41 Cột Chuẩn Mực Trong `esg_addon.parquet`

| Nhóm Cột | Tên Cột Trong Parquet | Kiểu Dữ Liệu | Ý Nghĩa Nghiệp Vụ |
| :--- | :--- | :---: | :--- |
| **Định danh & Metadata** (4 cột) | `ticker`, `year`, `sector`, `extraction_status` | String, Int | Mã cổ phiếu, niên độ, ngành và trạng thái bóc tách |
| **Điểm số ESG Chuẩn hóa** (4 cột) | `overall_esg_score`, `e_score`, `s_score`, `g_esg_score` | Float [0.0 - 1.0] | Điểm chuẩn hóa liên tục 3 trụ cột và tổng hợp |
| **Môi trường & Biến đổi Khí hậu** (7 cột) | `scope1_tco2e`, `scope2_tco2e`, `has_ghg_inventory`, `has_gri_standards`, `has_sdgs_alignment`, `has_renewable_energy`, `has_independent_assurance` | Double, Boolean | Phát thải KNK, tiêu chuẩn GRI, SDGs, năng lượng tái tạo, kiểm toán |
| **Quản trị Công ty** (8 cột) | `board_size`, `independent_board_ratio`, `female_board_ratio`, `board_meetings`, `board_attendance_rate`, `ceo_chair_duality`, `management_change`, `auditor_change` | Float, Boolean | Quy mô HĐQT, tỷ lệ độc lập, tỷ lệ nữ, số phiên họp, kiêm nhiệm, biến động |
| **Nguồn Nhân lực & Lao động** (4 cột) | `female_workforce_ratio`, `total_employee_count`, `training_hours_per_emp`, `employee_turnover_rate` | Float | Tỷ lệ lao động nữ, tổng nhân sự, giờ đào tạo bình quân, tỷ lệ nghỉ việc |
| **Văn bản Tự sự Narrative** (8 cột) | `strategy_text`, `esg_environment_text`, `esg_social_text`, `esg_governance_text`, `mda_management_text`, `business_plan_text`, `risk_factors_text`, `capex_projects_text` | Text / String | 8 trường văn bản định tính trích xuất chuyên sâu phục vụ LLM/RAG/Transformer |
| **Căn cứ Giải thích XAI & Audit** (6 cột) | `summary_rationale`, `key_strengths`, `key_risks_or_gaps`, `verified_standards`, `total_evidences`, `evidence_json` | Text, JSONB / Array | Hồ sơ lập luận giải thích, điểm mạnh, rủi ro, tiêu chuẩn và chuỗi bằng chứng |
| **Tổng Cộng** | **41 Cột Hoàn Toàn Trực Giao** | — | **Sẵn sàng 100% cho PyTorch DataLoader và HuggingFace Datasets** |
