# 12. Tổng hợp: kiến trúc T1 và vì sao head 1 dự đoán kém (21/10)

**Yêu cầu:** "tổng hợp hết những thứ mới chat về việc cấu trúc, tại sao head 1 lại dự đoán kém". Số liệu lấy từ phase 06–11.

## 1. Kiến trúc T1 (bản data v2)

Qwen2.5-1.5B (gắn LoRA) đọc một chuỗi từ trái sang phải:

```
[11 token số] + [fact sheet tiếng Việt] + [DECISION] + [kịch bản] + [lời giải thích]
                                              │                │
                                     head 1 đọc ở đây   head 2 viết từ đây
```

**11 token số** (mỗi nhóm đi qua một MLP nhỏ để thành 1 token):

| Token | Nội dung |
|---|---|
| 6 token giá | Giá 60 phiên (OHLCV), chia 6 đoạn × 10 phiên |
| 1 token "tabular_safe" | 6 cột + mask: lợi suất ngày + **5 cột số liệu tin tức** (giá trị deal, khối lượng cp, tăng trưởng YoY, tỷ lệ cổ tức, số tin 7 ngày) |
| 1 token macro | 23 cột dạng % thay đổi + mask |
| 1 token kỹ thuật, sổ lệnh | 22 cột + mask |
| 1 token giao dịch | 6 cột + mask |
| 1 token mã cổ phiếu, ngành | Bảng tra (embedding) |

| | Head 1: dự báo | Head 2: giải thích |
|---|---|---|
| Đầu vào | 11 token số + fact sheet + chính token [DECISION] (đọc trạng thái Qwen **tại** [DECISION]) | Như head 1 + dòng kịch bản, viết tiếp sau [DECISION] |
| Kịch bản lấy từ | (không có) | Train: nhãn thật. Dùng thật: lớp head 1 đoán |
| Cách tính | Trạng thái Qwen tại [DECISION] → MLP nhỏ → 3 xác suất FLAT/DOWN/UP + mức lời/lỗ 5 phiên | Chính Qwen viết tiếp từng chữ |
| Học trên | Mọi mẫu train | Chỉ mẫu có lời giải thích đạt chuẩn |

- **Fact sheet:** khoảng 6 dòng (~960 ký tự), mỗi dòng một dữ kiện có nhãn thời gian (hiện tại / quá khứ / xung quanh) và dấu (+/−). Dữ kiện chọn từ 7 nhóm:
  - giá;
  - thị trường, khối ngoại;
  - tin tức (43% mẫu có dòng "Tin ngày…");
  - báo cáo tài chính;
  - ngành;
  - ESG;
  - tiền lệ của chính mã.
- **Đường vào của từng nguồn:**
  - ESG, báo cáo tài chính, nội dung tin, ngành, tiền lệ: **chỉ qua chữ**. ESG và BCTC dạng số đã bỏ khỏi token số.
  - Giá, khối ngoại: qua **cả số lẫn chữ** (trùng một phần).
  - Tin tức: qua chữ + 5 cột số trong token tabular_safe. Không dùng media 18 cột và embedding tin.
- Hai head học cùng lúc: tổng lỗi = lỗi head 1 + lỗi head 2.
- Head 1 không thấy kịch bản hay lời giải thích, nên không nhìn trộm được đáp án.
- **Head 2 phụ thuộc head 1:** khi dùng thật, lời giải thích viết theo lớp head 1 đoán. Head 1 sai thì lời giải thích biện minh cho cái sai (khoảng 6/10 mẫu). Bộ chấm 7 tiêu chí chỉ kiểm khuôn, số liệu và tính trung thực, không kiểm dự báo đúng hay sai.

## 2. Kết quả hiện có (data v2, chọn model công bằng trên inner)

| | Val | 2023 | 2024 |
|---|---|---|---|
| T1 | 0,059 | −0,011 (seed 0, sụp) / 0,069 (seed 1) | 0,070 |
| LightGBM v2 (5 seed) | 0,107 | 0,092 | 0,047 |

- Val: T1 thua LightGBM có ý nghĩa (−0,048 [−0,079; −0,019]).
- 2023 / 2024: chưa so cặp được, vì thiếu file dự đoán của nhóm.
- Phân biệt tăng/giảm của T1 trên val: 0,477, không hơn đoán bừa.
- Head 2: 96,5% đạt 7 tiêu chí, tốt nhất từ trước tới giờ.

## 3. Vì sao head 1 dự đoán kém

### Tầng 1 (chính): bài toán gần như không đoán được chiều
1. **Nhãn khó.**
   - Đoán mức lời/lỗ 5 phiên so với trung vị 48 mã. Thị trường chung đã bị trừ đi, chỉ còn phần chênh giữa các mã.
   - "Đi ngang" chỉ là dao động trong ±1 điểm %.
   - Nhãn của các ngày liền nhau chồng lên nhau (5 phiên), nên số mẫu thật sự độc lập ít hơn nhiều so với 60 nghìn.
2. **Dữ liệu chỉ có tín hiệu về biến động, không có tín hiệu về chiều.**

   | Model | Phân biệt tăng/giảm (0,5 = bừa) | MCC |
   |---|---|---|
   | LightGBM v2 (tốt nhất) | 0,52, khoảng tin cậy chứa 0,5 | 0,107 |
   | Luật chỉ dùng độ biến động | 0,515 | 0,097 |
   | Chỉ chữ (T0c) | 0,49 | 0,035 |

   - Điểm MCC của mọi model gần như đến hết từ việc đoán đúng "đi ngang": cổ phiếu ít biến động thì dễ đi ngang.
   - Đã đo: tin tức (cả embedding), ESG và báo cáo tài chính **không** thêm tín hiệu chiều. Chỉ sổ lệnh (`szr5`) giúp nhẹ.
3. **Thị trường đổi theo thời gian.** Tỷ lệ "đi ngang" tăng từ 20% lên 35%, và năm dễ, năm khó khác nhau: val dễ hơn 2023 và 2024.

### Tầng 2: T1 chưa đạt tới mức trần của dữ liệu
1. **Mô hình ngôn ngữ học số kém hơn mô hình cây.**
   - Cùng phần số, T1 đạt 0,059 còn LightGBM đạt 0,107.
   - Trong chuỗi, phần chữ dài khoảng 1.000 token, còn phần số chỉ có 11 token.
2. **Train không ổn định.**
   - 2/5 lần chạy bị sụp: model trả về cùng một kết quả cho mọi mẫu.
   - Cùng dữ liệu năm 2023, seed 0 sụp còn seed 1 đạt 0,069. Lỗi là do may rủi lúc khởi tạo.
3. **Học muộn.** Head 1 thường tới khoảng nửa chặng train mới bắt đầu học. Trước đó nó đoán lung tung một lớp.

### Những nguyên nhân đã kiểm và **không** phải lỗi chính
- **Phần lời giải thích lấn át head 1: không phải.** Tắt hẳn head 2 (run2a_lr5) vẫn chỉ đạt 0,071, ngang run1 (0,072).
- **Đầu vào lệch với baseline: không giải thích được.** Lúc còn dùng data v1, T0b dùng đúng đầu vào số như T1 mà vẫn hơn (0,112 so với 0,073).
- **Data v2 làm điểm thấp đi: không phải.** Số cũ (0,073–0,096) được chọn trên chính val nên đẹp hơn thực tế 0,014–0,040. Số v2 là số trung thực.

## 4. Chưa trả lời được
- T1 dựa vào phần số hay phần chữ nhiều hơn: bản "bỏ fact sheet" bị sụp, bản "bỏ phần số" dừng ở 65% (chưa chấm trên val).
- T1 có ổn định khi chạy nhiều seed ở val và 2024 không: chưa chạy.
- So cặp năm 2023/2024 với LightGBM: cần file dự đoán của nhóm.

## 5. Ý nghĩa
- **Luận văn:** phần giải thích có căn cứ là thế mạnh. Phần dự báo chiều 5 phiên không vượt mức ngẫu nhiên với dữ liệu này, và mô hình ngôn ngữ không hơn mô hình cây.
- **Nhóm làm lại ground truth:**
  - Head 2 có thể tốt lên trực tiếp nhờ lời giải thích mẫu tốt hơn.
  - Head 1 chỉ có thể tốt lên nếu **định nghĩa nhãn** đổi (ngưỡng đi ngang, số phiên, so với VN-Index thay vì trung vị). Dữ liệu sạch hơn với cùng định nghĩa nhãn thì khó nâng điểm head 1.
