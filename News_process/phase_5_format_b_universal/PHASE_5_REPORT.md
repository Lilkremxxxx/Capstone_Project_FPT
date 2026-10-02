# BÁO CÁO THỰC NGHIỆM PHASE 5: BƯỚC NGOẶT KIẾN TRÚC: "TÓM TẮT CẢ BÀI REJECT" & CHUẨN HÓA FORMAT B SONG NGỮ

## 1. Bối Cảnh & Động Lực Thay Đổi Kiến Trúc
Sau khi trải qua các bài học thất bại ở Phase 3 (Format A mất mát dữ liệu) và Phase 4 (Jaccard mù ngữ nghĩa), nhóm nghiên cứu nhận ra rằng: **Chất lượng của dữ liệu đầu vào quyết định 90% thành công của mô hình học máy tài chính**.
Chúng tôi đã đưa ra một quyết định mang tính bước ngoặt: **Hủy bỏ hoàn toàn triết lý Format A và tái cấu trúc sang Format B Toàn Diện (Universal Format B)**.

---

## 2. Ba Trụ Cột Thay Đổi Cốt Lõi Của Format B

```mermaid
flowchart LR
    A["Raw Financial News"] --> B["Gemini 2.5 Flash Pipeline"]
    B --> C["Quy tắc 1: Bắt buộc Tóm tắt 100%<br/>(Kể cả bài is_useful = false)"]
    B --> D["Quy tắc 2: Song ngữ Song song<br/>(summary_vi VÀ summary_en)"]
    B --> E["Quy tắc 3: Bóc tách Cấu trúc<br/>(catalyst_type & numerical_features)"]
```

### Trụ Cột 1: "Kể Cả Bài Reject Cũng Phải Được Tóm Tắt" (Cascading Multi-Stage Filtering)
* **Khắc phục lỗi False Rejection:** Trong thị trường tài chính, không có tin tức nào hoàn toàn vô nghĩa. Một bài báo bị coi là "nhiễu" đối với mã ACB (vì chỉ nói về tỷ giá USD/VND hoặc chỉ số VN-Index) lại chính là **ngữ cảnh vĩ mô cực kỳ quý giá** cho danh mục toàn thị trường.
* **Chiến lược Lọc Đa Tầng (Cascading Filter):** 
  * Tầng 1 (LLM API): Gán nhãn sơ bộ `is_useful = false` nhưng **vẫn giữ lại bản tóm tắt cô đọng 80–120 tokens**.
  * Tầng 2 (Downstream Layer): Cho phép các kỹ sư sau này tùy ý áp dụng các bộ lọc linh hoạt (theo từ khóa, theo chất xúc tác `catalyst_type`, hoặc theo ngành) mà không bị mất dữ liệu.

### Trụ Cột 2: Chuẩn Hóa Song Ngữ (`summary_vi` & `summary_en`)
* **`summary_vi` (Tiếng Việt cấu trúc):** Gồm 3 phần rành mạch: `su_kien_va_thuc_the`, `sac_thai_va_tac_dong`, `chu_y_va_rui_ro`.
* **`summary_en` (Tiếng Anh cấu trúc):** Bản dịch và chuẩn hóa ngữ nghĩa tài chính song song (`event_and_entities`, `sentiment_and_impact`, `caveats_and_risks`).
* **Ý nghĩa:** Giải quyết trọn vẹn nút thắt ngôn ngữ, cho phép hệ thống vừa tận dụng được các mô hình SBERT tiếng Việt, vừa khai thác được các mô hình NLP tài chính hàng đầu thế giới (FinBERT, DeBERTa).

### Trụ Cột 3: Trích Xuất Biến Số Định Lượng (`numerical_features`) & Chất Xúc Tác (`catalyst_type`)
* Bóc tách các số liệu tài chính cụ thể (doanh thu bao nhiêu tỷ, tăng trưởng bao nhiêu %, cổ tức tiền mặt bao nhiêu đồng).
* Phân loại tự động vào 12 nhóm chất xúc tác tài chính: `ket_qua_kinh_doanh`, `co_tuc`, `phat_hanh_va_trai_phieu`, `hop_dong_va_du_an`, `vi_mo_va_chinh_sach`, v.v.

---

## 3. Mẫu Bản Ghi Thực Tế Bài Reject Vẫn Được Tóm Tắt Hoàn Hảo

Dưới đây là một trích xuất thực tế từ kho dữ liệu [`data/format_b_results.jsonl`](file:///home/zafkiel/Workspace/CapstoneProject/data/format_b_results.jsonl):

```json
{
  "ticker": "ACB",
  "title": "Tỷ giá trung tâm ngày 11/1 tăng nhẹ, tỷ giá USD ngân hàng đồng loạt giảm",
  "is_useful": false,
  "rejection_reason": "Tin vĩ mô cập nhật tỷ giá USD/VND thị trường tự do, không có thông tin hoạt động kinh doanh riêng lẻ của mã ACB.",
  "catalyst_type": "vi_mo_va_chinh_sach",
  "numerical_features": {
    "ty_gia_trung_tam": "21.913 VND/USD",
    "bien_dong_diem": "+4 VND"
  },
  "summary_vi": {
    "su_kien_va_thuc_the": "NHNN công bố tỷ giá trung tâm ngày 11/1 ở mức 21.913 VND/USD, tăng 4 đồng. Tỷ giá tại các NHTM đồng loạt giảm.",
    "sac_thai_va_tac_dong": "Trung tính. Thị trường ngoại tệ hạ nhiệt, thanh khoản ổn định.",
    "chu_y_va_rui_ro": "Biến động tỷ giá tác động gián tiếp đến toàn hệ thống ngân hàng nhưng bài viết không nêu riêng sự kiện của ACB."
  },
  "summary_en": {
    "event_and_entities": "State Bank of Vietnam announced central exchange rate at 21,913 VND/USD, up 4 VND. Commercial banks lowered USD rates.",
    "sentiment_and_impact": "Neutral macroeconomic stabilization.",
    "caveats_and_risks": "Industry-wide macro event; lacks firm-specific event for ACB."
  }
}
```

> Nhờ có bản tóm tắt này, bài viết dù bị gắn cờ `is_useful = false` nhưng **vẫn giữ trọn vẹn số liệu tỷ giá và tác động vĩ mô**, sẵn sàng phục vụ các bài toán dự báo thị trường chung!

---
*Tệp mẫu bản ghi thực tế:* [`sample_format_b_record.json`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_5_format_b_universal/sample_format_b_record.json)  
*Mã nguồn Schema Format B:* [`format_b_schema.py`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_5_format_b_universal/format_b_schema.py)
