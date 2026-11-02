# Ground truth v9: tổng hợp cuối

- Số mẫu: **79676** (mỗi mẫu một dòng, khớp `skeleton`)
- Lời giải thích đạt toàn bộ kiểm duyệt C1–C7: **99.6%** (mẫu dùng khuôn mà chưa đạt thường do C6 độ dài: 284)
- Số từ: trung vị 198, p5 164, p95 241

## Nguồn của lời giải thích

| Nguồn | Số mẫu | Tỷ lệ |
|---|---|---|
| `l2` | 78164 | 98.10% |
| `l2_retry` | 1191 | 1.49% |
| `template` | 321 | 0.40% |

`l2`: LLM viết đạt ngay; `l2_retry`: đạt sau khi chạy lại; `l2_honest`: chỉ thiếu câu thừa nhận, đã chèn; `template`: khuôn cố định từ 6 ý của bộ chọn.

## Theo split

| split | l2 | l2_retry | template |
|---|---|---|---|
| embargo_1 | 230 | 1 | 4 |
| embargo_2 | 232 | 3 | 0 |
| test | 13786 | 153 | 20 |
| train | 58688 | 958 | 243 |
| val | 5228 | 76 | 54 |

## Ví dụ lời giải thích theo khuôn

> [DỰ BÁO 5 PHIÊN: GIẢM GIÁ]
> Luận điểm chính: Ở 17 lần công bố BCTC trước kể từ 09/2020, cổ phiếu vượt thị trường 6 lần trong 5 phiên sau, tiền lệ của chính cổ phiếu nghiêng về kịch bản kém thị trường.
> Bằng chứng: Giải trình của Ban Giám đốc (MD&A): "giải trình báo cáo kết quả hoạt động kinh doanh quý III.2024 (trước soát xét) có sự tăng trưởng trên 10% so với kết quả...".
> Bối cảnh: Bối cảnh thị trường và ngành chưa cho thêm tín hiệu nổi bật.
> Yếu tố ngược chiều: Tăng trưởng LNST đứng thứ 1/4 trong nhóm tài chính, kết quả kinh doanh nổi trội so với doanh nghiệp cùng ngành. Nhóm tài chính tăng 13,4% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, dòng tiền đang ưu tiên nhóm ngành này. Phục hồi 55,7% từ đáy 3 năm (31/10/2023) sau khi giảm 37,9% từ đỉnh 04/2022, cổ phiếu đang trong quá trình phục hồi sau giai đoạn sụt giảm sâu. Hiệu suất 1 năm kể từ 02/2024 vượt VN-Index 34,2 điểm %, cổ phiếu thuộc nhóm dẫn dắt trong năm qua.
> Kết luận: Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này; dữ liệu chưa cho tín hiệu rõ ràng ủng hộ kịch bản giảm giá.
