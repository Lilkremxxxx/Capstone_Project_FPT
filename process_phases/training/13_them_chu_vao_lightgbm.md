# 13. Thêm chữ (không tính tin tức) có giúp dự báo chiều không? LightGBM, data v2 (21/10)

**Yêu cầu:** "Giờ có cách thử nghiệm tốt hơn về việc: Thêm text vào có làm dự đoán trend tốt hơn hay không là dùng data text khác, vì news đang đợi xử lý lại" + "model embed thì dùng bge-m3".

**Cách làm** (code: `exp_text_v2/embed_facts.py`, `exp_text_v2/lgbm_text.py`; kết quả: `exp_text_v2/result_*.csv`, `exp_text_v2/preds/`):
- **Chữ dùng:** các dữ kiện trong fact sheet (`selected_facts_json`, khoảng 6/mẫu), **bỏ nhóm tin tức**. Còn 6 nhóm: báo cáo tài chính, ESG, thị trường, tiền lệ, giá, ngành.
- **Kiểm rò dữ liệu tương lai:** câu tiền lệ ("từng vượt thị trường … trong 20 phiên") cách ngày dự báo ít nhất 29 ngày, nên cửa sổ 20 phiên đã kết thúc trước ngày dự báo.
- **Mốc so sánh:** LightGBM chỉ dùng số (106 cột + mã/ngành), tham số và cách chia giống baseline nhóm, 5 seed, chọn số cây trên inner.
  - Tự chạy lại ra **0,092 / 0,047 / 0,107** (2023 / 2024 / val), trùng khớp số nhóm báo cáo. Riêng val trùng đến cả số cây từng seed.
- **3 mức thêm chữ:**
  - Mức 1 (dấu): số dữ kiện +/− và tổng độ quan trọng theo nhóm, 24 cột.
  - Mức 2 (con số trong câu): giá trị theo loại dữ kiện, 83 cột.
  - Mức 3 (ý nghĩa câu): vector bge-m3 (`BAAI/bge-m3`, 48.835 câu khác nhau, 102 giây trên GPU), lấy trung bình theo nhóm, PCA 8 chiều/nhóm fit trên phần fit, 48 cột.
  - "Tất cả" = cả ba mức.
  - Ghi chú: Ollama bge-m3 bị sập ngay lô đầu, nên chuyển sang bản HF.
- **Chấm:** `metrics.py` của gói, so cặp bằng bootstrap khối 5 phiên. Thắng khi khoảng tin cậy của chênh lệch > 0.

## Kết quả (MCC; chênh lệch so với chỉ số [khoảng tin cậy 95%])

| Bản | 2023 | 2024 | val |
|---|---|---|---|
| Chỉ số | 0,092 | 0,047 | 0,107 |
| + dấu | +0,003 [−0,006; +0,011] | −0,006 [−0,014; +0,002] | +0,001 [−0,007; +0,011] |
| + con số trong câu | −0,005 [−0,013; +0,002] | −0,009 [−0,018; +0,001] | +0,003 [−0,007; +0,014] |
| + vector bge-m3 | −0,006 [−0,014; +0,002] | −0,001 [−0,010; +0,009] | +0,011 [−0,001; +0,024] |
| + tất cả | −0,009 [−0,018; +0,002] | −0,003 [−0,016; +0,009] | +0,005 [−0,009; +0,019] |

- **12/12 phép so có khoảng tin cậy chứa 0.** Không bản nào thắng ở năm nào, và cũng không bản nào thua có ý nghĩa.
- Chỉ xét những ngày có tin: các chênh lệch cũng đều chứa 0.
- Lần tăng lớn nhất là vector bge-m3 trên val (+0,011), nhưng chỉ có ở 1/3 năm, khoảng tin cậy chạm 0, và hai năm còn lại âm nhẹ. **Không tính là tăng.**

## Kết luận
- **Chữ không phải tin tức (fact sheet) không thêm khả năng dự báo chiều** so với phần số, dù đưa vào ở mức dấu, con số hay ý nghĩa câu (bge-m3).
- Lý do hợp lý:
  1. Phần lớn dữ kiện được **sinh ra từ chính các bảng số** (giá, thị trường, ngành), nên chỉ kể lại thông tin mà phần số đã có.
  2. BCTC và ESG là thông tin **cũ**: BCTC trung bình khoảng 50 ngày sau khi công bố, ESG một năm đổi một lần. Giá đã phản ánh từ trước.
  3. Fact sheet được chọn để **giải thích**, không phải để dự báo.
- **Hệ quả:**
  - Nguồn chữ còn tiềm năng cho head 1 là **thông tin mới, kịp thời**: tin tức đang được xử lý lại, công bố thông tin chính thức, BCTC đúng lúc vừa ra.
  - Khi có tin mới, chạy lại `lgbm_text.py` với thêm nhóm tin (khoảng 30 phút).
  - Việc làm lại tin tức vẫn nên làm vì **head 2** cần tin sạch (43% fact sheet có dòng tin). Với head 1, không nên kỳ vọng tăng nhiều.

## Giới hạn
- LightGBM nhận chữ qua dấu, con số và vector trung bình theo nhóm (đã rút gọn), không "đọc hiểu" câu như Qwen.
- Chỉ dùng khoảng 6 dữ kiện đã chọn vào fact sheet, không dùng toàn bộ dữ kiện ứng viên.
- IC xếp hạng không so được với baseline nhóm, vì ở đây `pred_excess` = p_up − p_down, còn nhóm dùng một bộ hồi quy riêng.
