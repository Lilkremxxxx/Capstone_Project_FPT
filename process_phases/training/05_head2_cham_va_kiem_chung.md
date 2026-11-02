# 05. Head 2: bộ chấm và bộ kiểm chứng (19/10)

**Tasks:** E1, E3. **Script:** `t1/eval_head2.py`, import trực tiếp `audit_one` / `audit_honesty` của `ground_truth_verify/.../12_l2_audit.py` (bộ đã dùng dựng GT, không viết lại).

## Cách chấm
- **Lời giải thích sinh ra (gen)** chấm theo **nhãn dự báo**; C7 (trung thực khi dữ kiện ngược kịch bản) tính từ chiều của dữ kiện.
- **Lời giải thích tham chiếu (ref)** chấm theo nhãn thật.
- **ROUGE-L** tách từ theo khoảng trắng, vì tokenizer mặc định xoá dấu tiếng Việt.
- **Kiểm bộ chấm:** chạy trên 5.304 ref val ra **100%** C1–C7, nên bộ chấm tin được.

## Kết quả run1 (200 mẫu val)

| | Đạt tất cả | C3 số liệu | Còn lại |
|---|---|---|---|
| gen run1 | **92,5%** | 95,0% | C1 98%, C2 99%, C4–C7 ≥ 99% |
| ref cùng mẫu | 100% | 100% | 100% |

- ROUGE-L gen vs ref: 0,431. Khi nhãn đúng 0,521, khi nhãn sai 0,376.
- Lỗi C3 phần lớn là số **chép méo** từ fact sheet (`12/02025`, `11.4448`), không phải số bịa hoàn toàn.

## Bộ kiểm chứng (E3)
- **Từ chối** khi sai sự thật: C2 (tiêu đề), C3 (số liệu), C4 (mã lạ). Lỗi văn phong (C1, C5–C7) chỉ đánh dấu.
- run1: từ chối **6,0%** (ref 0%), độ phủ **94,0%**. Trên phần được giữ, tỷ lệ đạt tất cả C1–C7 tăng từ 92,5% lên **98,4%**.

## Quyết định
- Head 2 của run1 đã dùng được. Luật kiểm chứng này áp cho mọi run head 2 sau (run2b, T2).
- Chưa làm:
  - bge-m3 cosine (cần `ollama serve` khi GPU rảnh);
  - bản kiểm chứng mịn hơn chỉ bỏ câu có số lạ thay vì từ chối cả lời giải thích.
