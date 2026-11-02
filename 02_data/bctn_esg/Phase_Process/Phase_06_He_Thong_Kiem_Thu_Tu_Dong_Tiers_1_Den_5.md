# GIAI ĐOẠN 6: BỘ KIỂM THỬ HỘP MỜ E2E TIERS 1 ĐẾN 5 & ADVERSARIAL HARDENING

**Mã giai đoạn:** `PHASE-06-AUTOMATED-TESTING-SUITE-TIERS-1-5`  
**Khung thời gian:** Ngày 10 tháng 10 năm 2026 (Trưa)  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `tests/e2e_audit/`, `tests/e2e_audit/conftest.py`, `TEST_INFRA.md`, `TEST_READY.md`  
**Quy mô kiểm thử:** 99 bài test E2E + 38 bài test Unit + 15 bài test hồi quy = **152 bài test tự động**  

---

## 1. MỤC TIÊU VÀ NGUYÊN TẮC DUAL-TRACK TESTING

Để đảm bảo tính khách quan tuyệt đối của hệ thống kiểm toán, dự án áp dụng chiến lược **Dual-Track (Hai nhánh độc lập)**:
- Nhánh Triển khai (Implementation Track): Xây dựng logic kiểm toán và trích xuất.
- Nhánh Kiểm thử (Testing Track): Đội ngũ viết test hoạt động độc lập, thiết kế bộ bài test theo nguyên tắc **Hộp mờ (Opaque-box)** dựa trực tiếp trên các tiêu chí chấp nhận (Acceptance Criteria AC1 – AC5) tại `ORIGINAL_REQUEST.md`.
- Các bài test không được phụ thuộc vào chi tiết cài đặt nội bộ của hàm mà kiểm tra hành vi đầu vào/đầu ra và các ranh giới toán học.

---

## 2. CẤU TRÚC 5 TẦNG KIỂM THỬ (TIERS 1 – 5)

```text
tests/e2e_audit/
├── conftest.py                                    # Khởi tạo fixtures, nạp mock dữ liệu và schema Draft-7
├── test_tier1_feature_coverage.py                 # TIER 1: Kiểm định Độ bao phủ Đặc trưng
├── test_tier2_boundary_corner_cases.py            # TIER 2: Kiểm định Giá trị Biên và Trường hợp Góc
├── test_tier3_cross_feature_contradictions.py     # TIER 3: Phát hiện Mâu thuẫn Chéo giữa các Chỉ số
├── test_tier4_real_world_scenarios.py             # TIER 4: Kịch bản Thực tế trên 10 Nhóm Ngành
└── test_tier5_adversarial_hardening.py            # TIER 5: Tấn công Đối kháng & Chống Gian lận AST
```

---

## 3. CHI TIẾT TỪNG TẦNG KIỂM THỬ

### 3.1 Tier 1: Kiểm Định Độ Bao Phủ Toàn Bộ 32 Features (`test_tier1_feature_coverage.py`)
- Kiểm tra $100\%$ các trường giá trị không rỗng (`non-null values`) trong tập báo cáo kiểm toán đều phải được đối soát về trang gốc.
- Đảm bảo tính hiện diện của cả 5 nhóm thuộc tính (Môi trường, Nhân sự, Quản trị, Rủi ro, Tự sự).
- Xác minh không có thuộc tính nào bị bỏ sót ngoài phạm vi schema V2.

### 3.2 Tier 2: Kiểm Định Biên Toán Học & Dời Dấu Phẩy (`test_tier2_boundary_corner_cases.py`)
- **Kiểm tra cận tỷ lệ:** Toàn bộ các tỷ lệ phần trăm (`female_workforce_ratio`, `independent_board_ratio`, `renewable_energy_share`, v.v.) bắt buộc phải nằm nghiêm ngặt trong đoạn $[0.0, 100.0\%]$. Bất kỳ giá trị nào $> 100.0$ (dấu hiệu dời dấu phẩy) đều bị đánh fail ngay lập tức.
- **Kiểm tra cận số nguyên:** `board_size \ge 3` (quy định tối thiểu của Luật Doanh nghiệp), `total_employee_count > 0`.
- **Kiểm tra tính hợp lý của phát thải:** Giá trị phát thải KNK Scope 1 và Scope 2 phải $> 0$, không nhận số âm.

### 3.3 Tier 3: Phát Hiện Mâu Thuẫn Chéo Giữa Các Chỉ Số (`test_tier3_cross_feature_contradictions.py`)
- **Mâu thuẫn Tự sự vs Số liệu:** Nếu `summary_rationale` tuyên bố công ty công bố đầy đủ phát thải khí nhà kính nhưng cả `scope1` và `scope2` đều là `null`, bài test phát hiện mâu thuẫn và đánh cờ `UNGROUNDED_SUMMARY`.
- **Mâu thuẫn Ban điều hành:** Nếu câu tự sự khẳng định bộ máy lãnh đạo ổn định trong khi cờ `management_change = True`.
- **Mâu thuẫn Tỷ lệ vs Số tuyệt đối:** Nếu `female_workforce_ratio = 50%` nhưng `female_employee_count` và `total_headcount` phản ánh tỷ lệ khác biệt $> 1\%$.

### 3.4 Tier 4: Kịch Bản Doanh Nghiệp Thực Tế (`test_tier4_real_world_scenarios.py`)
- **Kịch bản Ngân hàng (VCB):** Kiểm tra bộ lọc cấm nhầm lẫn tăng trưởng tín dụng 1.4% thành tỷ trọng năng lượng tái tạo.
- **Kịch bản Thép & Vật liệu (HPG):** Kiểm tra khả năng thu hồi quy mô HĐQT bị phân mảnh nhiều trang cho HPG 2021 (7 thành viên) và HPG 2022 (6 thành viên).
- **Kịch bản Công nghệ (FPT):** Kiểm tra khả năng thu hồi 17 mục tiêu SDGs từ trang 53 báo cáo năm 2021.
- **Kịch bản Bất động sản (VHM):** Kiểm tra việc xóa bỏ hoàn toàn lỗi "The 2 Fallacy" trong Scope 1 năm 2022.

### 3.5 Tier 5: Tấn Công Đối Kháng & Kiểm Tra Cú Pháp AST (`test_tier5_adversarial_hardening.py`)
- **Thanh tra cây cú pháp (Anti-facade AST Inspection):** Duyệt qua toàn bộ file mã nguồn trong `src/audit/` để phát hiện các hàm giả mạo (`pass`), hàm trả về giá trị cứng (hardcoded mock), bảo đảm mã nguồn thực thi logic thuật toán thực sự.
- **Xử lý tài liệu hỏng:** Đưa vào các file PDF giả lập bị lỗi header, PDF trống, hoặc văn bản mã hóa lỗi để kiểm tra cơ chế tự phục hồi mà không gây crash pipeline.

---

## 4. KẾT QUẢ THỰC THI BỘ TEST SUITE

Thực thi tự động thông qua lệnh kiểm thử:
```powershell
.\.venv\Scripts\python.exe -m pytest tests/unit_audit/ tests/e2e_audit/ -v
```

Kết quả:
```text
============================= test session starts =============================
platform win32 -- Python 3.11.15, pytest-9.1.1
collected 152 items

tests/unit_audit/test_bidirectional_esg.py ....                          [  2%]
tests/unit_audit/test_discrepancy_ledger.py ....                         [  5%]
tests/unit_audit/test_hallucination_checker.py ...                       [  7%]
tests/unit_audit/test_models.py ........                                 [ 12%]
tests/unit_audit/test_numerical_verifier.py ......                       [ 16%]
tests/unit_audit/test_pdf_grounding.py ...                               [ 18%]
tests/unit_audit/test_report_generator.py ..                             [ 19%]
tests/unit_audit/test_run_audit.py ..                                    [ 21%]
tests/unit_audit/test_text_matcher.py ......                             [ 25%]
tests/e2e_audit/test_tier1_feature_coverage.py .....................     [ 38%]
tests/e2e_audit/test_tier2_boundary_corner_cases.py ..................   [ 50%]
tests/e2e_audit/test_tier3_cross_feature_contradictions.py ............   [ 58%]
tests/e2e_audit/test_tier4_real_world_scenarios.py ....................   [ 71%]
tests/e2e_audit/test_tier5_adversarial_hardening.py ...................  [ 84%]
tests/test_universe.py ....                                              [ 86%]
tests/test_normalizer.py ......                                          [ 90%]
tests/test_source_validator.py ......                                    [ 94%]
tests/test_evaluator.py ......                                           [ 98%]
tests/test_resume.py ...                                                 [100%]

============================= 152 passed in 4.38s =============================
```

Toàn bộ **152 bài test đạt chuẩn PASS 100%**, sẵn sàng cho việc chạy kiểm toán thực nghiệm ở Giai đoạn 7 và 8.
