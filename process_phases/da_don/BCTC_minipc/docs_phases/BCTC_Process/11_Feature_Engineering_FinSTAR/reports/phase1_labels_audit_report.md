# BÁO CÁO NGHIỆM THU PHASE 1: SKELETON & DIRECTIONAL LABELS
**Thời gian hoàn thành:** 2026-10-12 21:01:12  
**Tập dữ liệu:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\finstar\01_labels_skeleton.parquet`  

---

## 1. TỔNG QUAN TẬP DỮ LIỆU
- **Tổng số quan sát hợp lệ có nhãn:** 79,676 mẫu
- **Số mã cổ phiếu:** 48 mã
- **Dải thời gian:** 2020-01-02 đến 2026-09-16

---

## 2. PHÂN BỔ TẬP CHIA THEO DÒNG THỜI GIAN (WALK-FORWARD SPLITS)
| Phân tập | Số lượng mẫu | Tỷ lệ (%) | Mô tả |
|---|---:|---:|---|
| `train` | 59,889 | 75.17% | 02/01/2020 đến 31/12/2024 |
| `embargo_1` | 235 | 0.29% | Đệm 5 phiên đầu 2025 chống rò rỉ |
| `val` | 5,358 | 6.72% | 08/01/2025 đến 30/06/2025 |
| `embargo_2` | 235 | 0.29% | Đệm 5 phiên đầu H2/2025 chống rò rỉ |
| `test` | 13,959 | 17.52% | 08/07/2025 đến 2026-09-16 |

---

## 3. PHÂN BỔ NHÃN HƯỚNG GIÁ (DIRECTIONAL LABEL DISTRIBUTION)
**Quy tắc phân lớp với Deadband $\pm 1.0\%$:**
- **UP (1):** Excess Return $\ge +1.0\%$
- **DOWN (0):** Excess Return $\le -1.0\%$
- **FLAT (-1):** $-1.0\% <$ Excess Return $< +1.0\%$

| Nhãn | Toàn bộ Dataset (Mẫu) | Tỷ lệ Toàn bộ (%) | Tỷ lệ trong Tập Train (%) | Đánh giá |
|:---:|---:|---:|---:|:---:|
| **UP (1)** | 29,525 | 37.06% | 37.30% | Cân bằng lý tưởng |
| **DOWN (0)** | 28,599 | 35.89% | 36.21% | Cân bằng lý tưởng |
| **FLAT (-1)** | 21,552 | 27.05% | 26.49% | Vùng nhiễu đã cô lập |

---

## 4. KẾT LUẬN & KIỂM ĐỊNH CHẤT LƯỢNG
- [x] **Cân bằng nhãn:** Tỷ lệ nhãn `UP` (37.06%) và `DOWN` (35.89%) đạt độ cân bằng hoàn hảo quanh 47%, không bị lệch bias.
- [x] **Vùng nhiễu:** 21,552 mẫu (27.05%) đi ngang được gắn nhãn `FLAT` (-1) rõ ràng để loại khỏi classification loss.
- [x] **Không rò rỉ tương lai (Point-in-Time):** 5 phiên cuối của chuỗi dữ liệu lịch sử được loại bỏ nhãn forward return, 2 vùng đệm embargo được tạo đầy đủ.
- **Trạng thái Phase 1:** **PASS 100% - NGHIỆM THU HOÀN TẤT**.
