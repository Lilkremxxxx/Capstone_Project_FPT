# FinSTAR: bản capstone cuối cùng

_Tài liệu tổng hợp của đồ án AI Capstone, Trường Đại học FPT. Số liệu chốt ngày 02/11/2026. Đây là điểm vào chính: đọc tài liệu này trước, phần chi tiết nằm ở mục Đọc tiếp._

## Tóm tắt

FinSTAR dự báo mỗi phiên, cho 48 cổ phiếu HOSE, mã nào sẽ mạnh hơn hay yếu hơn thị trường trong 5 phiên tới, rồi viết lời giải thích tiếng Việt bám dữ kiện. Mọi đầu vào phải có trước 14:45 của phiên dự báo.

Kết quả chính có ba phần. Head 1 là LightGBM năm kỳ hạn, đạt AUC 0,561 trên dev nhưng chỉ 0,520 [0,497; 0,544] trên test chấm một lần, nên chưa chứng minh được kỹ năng dự báo. Head 2 là Qwen2.5-1.5B LoRA, đạt 97,4% bộ kiểm C1–C7 trên 1.000 mẫu test. Đóng góp lớn nhất là quy trình đánh giá chặt chống rò rỉ, cùng bằng chứng rằng thêm nguồn dữ liệu không tự tạo ra tín hiệu.

## Bài toán

Đầu vào là dữ liệu đa nguồn có trước 14:45. Đầu ra gồm hai phần tách biệt:

- **Head 1:** mã mạnh hơn hay yếu hơn thị trường trong 5 phiên tới. Hệ thống chỉ so mã với thị trường, không dự báo thị trường chung lên hay xuống.
- **Head 2:** lời giải thích tiếng Việt cho dự báo đó, phải qua bộ kiểm C1–C7.

Đề xuất ban đầu (12/10/2026) dùng một Transformer nhỏ làm cả hai việc. Trong quá trình làm, nhãn chuyển từ giá tuyệt đối sang so với thị trường, kiến trúc chung tách thành hai head, và phần dự báo chuyển sang LightGBM vì mô hình ngôn ngữ không học ổn định.

## Tổng quan tài liệu

Nhóm đọc 48 công trình giai đoạn 2021–2026, chia thành sáu chủ đề, và đối chiếu thông tin thư mục với Crossref và arXiv. Năm khoảng trống được rút ra:

1. Không có công trình nào trong tập đã đọc về thị trường Việt Nam.
2. Ít công trình chú trọng ràng buộc thời điểm công bố.
3. Chưa có giải thích tiếng Việt được kiểm chứng.
4. ESG chưa được nối với dự báo.
5. Chưa có bằng chứng tài chính rõ ràng rằng đa nhiệm tốt hơn tách rời.

Chi tiết: báo cáo Giai đoạn 1 (`04_report/Phase_Reports/_src/phase1.md`).

## Dữ liệu

| Nguồn | Quy mô | Vai trò cuối |
|---|---|---|
| Giá OHLCV | 81.744 dòng, 1.703 phiên, hợp nhất từng ô từ hai nhà cung cấp | Đầu vào head 1 |
| Vĩ mô | 14 chuỗi, 22.926 quan sát, có ngày khả dụng | Đầu vào head 1 |
| BCTC | 1.215 PDF, 1.226 kỳ; OCR chỉ khớp Vietcap 67,4% nên số chính lấy từ API | Phụ trợ, fact sheet |
| BCTN và ESG | 283 báo cáo, 267 xác minh được ngày công bố | Chỉ dùng chữ cho head 2 |
| Tin tức | 61.173 bài xuống 20.904 bài dùng được | Đầu vào head 1, head 2 |

Bảng train `ready_to_train_v4_4` có 79.676 mẫu và 127 cột, sau 12 phiên bản ground truth chính, 2 hệ nhãn và 9 gói dữ liệu. Không đặc trưng số BCTC nào trong 22 ứng viên qua được cổng thống kê.

**Nhãn và chia tập.** Excess là lợi suất 5 phiên của mã trừ trung vị 48 mã cùng ngày. ĐI NGANG khi |excess| < 0,270749 × σ × √5, với σ là độ lệch chuẩn 60 phiên của phần lợi suất riêng của mã. Live benchmark dùng 47 mã (bỏ ITA) và lấy trung vị của 47 mã.

| Phần | Ngày | Số dòng |
|---|---|---|
| train | 02/01/2020 → 31/12/2024 | 59.889 |
| val | 09/01/2025 → 30/06/2025 | 5.358 |
| test | 08/07/2025 → 16/09/2026 | 13.959 |
| embargo (bỏ) | 01–08/01/2025, 01–07/07/2025 | 470 |

## Head 1: model dự báo

Model cuối là **MHQc**: LightGBM học 5 kỳ hạn (1 đến 5 phiên), 5 seed, train lại đầu mỗi quý, không dùng mã cổ phiếu làm đầu vào. Bản chạy live **MHQc_live** có 65 cột, bỏ 14 cột không còn nguồn sau 09/2026, cộng lớp hiệu chỉnh xác suất. Nhãn live là lớp có xác suất cao nhất.

Test chỉ chấm một lần cho mỗi head: head 1 ngày 25/10/2026, head 2 ngày 27/10/2026.

| Model | AUC dev (TB 3 fold) | AUC test [KTC 95%] | IC test |
|---|---|---|---|
| **MHQc** | 0,561 | **0,520 [0,497; 0,544]** | 0,029 |
| MHc (không train lại theo quý) | 0,560 | 0,522 [0,497; 0,545] | 0,032 |
| A_ob (mốc gốc) | 0,534 | 0,508 [0,483; 0,534] | 0,014 |

KTC test chạm 0,5, nên kỹ năng trên test chưa chứng minh được. Chênh lợi suất nhóm 20% điểm cao nhất trừ thấp nhất trên test là +0,17 điểm % mỗi 5 phiên, nhỏ hơn phí khoảng 0,8% cho cả hai chân. Hai bước đạt luật chốt trước đều đổi cách học; không nguồn dữ liệu mới nào đạt luật.

## Head 2: model giải thích

Model cuối là **Qwen2.5-1.5B LoRA `q15b_ck1872`**, sha256 `0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c`, chạy live từ phiên 28/10. Checkpoint được chọn theo loss trên inner. Sinh bằng greedy; bộ kiểm chứng E3 thay lời giải thích bằng câu từ chối khi sai tiêu đề, con số hoặc mã.

| Tập | Model | n | Đạt C1–C7 | ROUGE-L |
|---|---|---|---|---|
| **Test (một lần)** | ck800 | 1.000 | **97,4%** | 0,431 |
| Val 200 | ck1872 | 200 | 99,5% | 0,450 |
| Val toàn bộ | ck1872 | 5.296 | 99,3% | 0,446 |
| Live 22–27/10 | ck1872 | 188 | 98,9% | chưa có tham chiếu |

**ck1872 không có số test**, vì test đã dùng một lần; 97,4% là của ck800. C3 (mọi con số có trong fact sheet) đạt 100% trên test và live. C3 không kiểm con số có được dùng đúng nghĩa hay không.

## Live benchmark

Từ 22/10/2026, mỗi phiên hệ của nhóm dự báo 47 mã, niêm phong bằng sha256 và git trước khi có kết quả, rồi so với Agent (Gemini có web) và hai mốc đơn giản. Dưới 40 phiên chỉ báo mô tả; dự kiến đủ khoảng 42 phiên vào 18/12/2026.

**Lịch:** 21:00 PC1 chạy head 1 rồi head 2; 07:30 minipc chạy Agent và niêm phong; 08:00 chấm điểm và đẩy lên web https://finstar.pp.ua. Phiên thứ Sáu niêm phong sáng thứ Hai.

| Hệ | Số phiên đã chấm | Đúng | Ghi chú |
|---|---|---|---|
| FinSTAR | 2 | 37,2% | 42,6% phiên 22/10, 31,9% phiên 23/10 |
| Agent | 1 | 38,3% | Phiên 23/10 bị loại vì công cụ lỗi |
| Luôn đi ngang | 2 | 29,8% | Mốc đơn giản |
| Động lượng | 2 | 26,6% | Mốc đơn giản |

Hai phiên chưa nói được gì về kỹ năng. **Lỗi tên lớp T-032:** phiên 22, 23, 26/10 niêm phong với tên lớp sai, mọi "FLAT" thực ra là DOWN. File niêm phong giữ nguyên và điểm chính thức chấm theo nhãn đã niêm phong; bảng tham khảo ở `03_model/live/team_label_fix_20261027.csv`. Phiên 28, 29/10 không có lời giải thích vì PC1 tắt máy.

## Kết luận

1. Với 5 nguồn dữ liệu trên 48 mã, head 1 có kỹ năng nhỏ và chưa chứng minh được trên test; tín hiệu chưa đủ bù phí giao dịch.
2. Học nhiều kỳ hạn giúp thật (+0,014 [+0,002; +0,027]), còn thêm nguồn dữ liệu thì không.
3. Khi gộp chung với mô hình ngôn ngữ, phần dự báo không học ổn định, nên nhóm tách thành hai head: LightGBM dự báo, Qwen2.5-1.5B LoRA giải thích.
4. Lời giải thích bám fact sheet ở mức cao và có bộ kiểm chứng tự động.
5. Đánh giá chặt là cần thiết: mọi model tụt 0,03–0,04 AUC từ dev sang test.

## Hạn chế

1. Head 1 yếu; KTC AUC test chạm 0,5.
2. Sản phẩm là hai lớp MẠNH HƠN và YẾU HƠN thị trường. Nhãn train có ĐI NGANG nhưng head 1 chọn lớp có xác suất cao nhất nên gần như không ra; "đứng ngoài" là phép lọc theo độ rõ của điểm, chỉ có số dev.
3. Head 2 ck1872 không có số test; val 200 đã đọc nhiều lần nên là số so sánh.
4. Chưa đọc mù lời giải thích (T-044).
5. Thời điểm dữ liệu (T-046, quyết định 02/11: giữ số, ghi rõ): 6/8 cột `mt_*` của MHQc 79 cột (bản chấm test) lấy giá Mỹ cùng ngày, nhìn trước tối đa một phiên Mỹ; bản live không có các cột này; chênh dev −0,0019 [−0,0059; +0,0025], nên AUC test 0,520 có thể lạc quan rất nhẹ và không chấm lại. Khối ngoại trong fact sheet head 2 gồm phiên t ở 8,5% mẫu, giữ nguyên.
6. "Bám dữ kiện" là bám fact sheet, không phải đúng sự thật: số BCTC khớp Vietcap 98–100%, số ESG quản trị đúng khoảng 62% theo ý, khối ngoại gồm phiên t ở 8,5% mẫu. Doanh thu FPT phiên 30/10 "−17,1% YoY" là số Vietcap Q2/2026 thật (16.625 → 13.789 tỷ) nhưng đứng cạnh tin 9T2026 +12,4% nên đọc như mâu thuẫn; bộ kiểm không bắt được (T-048).
8. Rổ 48 mã có thiên lệch sống sót (nhóm 6 mã "survivorship" trong `Stock_universe.json`); ITA ngừng giao dịch 25/09/2024, live còn 47 mã.
9. Từ phiên 03/11, fact sheet head 2 lấy số BCTC mới từ Vietcap (không có MD&A), ghi ở PROTOCOL §8 ngày 02/11; bảng kỳ mới dựng trên PC1, phải dựng lại tay khi có kỳ mới.
7. Live mới có 2 phiên kết quả; 40 phiên cũng chỉ tương đương khoảng 8 khối 5 phiên độc lập.

## Chạy lại

Bản nộp cuối là nhánh `main` của repo `Lilkremxxxx/Capstone_Project_FPT`, nằm ở thư mục `Final_Capstone`. Lệnh `python main.py` chạy lại model mà không cần database hay GPU. Head 1 tính lại khớp file niêm phong cả 7 phiên; `python main.py explain --generate` sinh lại 47/47 lời giải thích phiên 30/10, khớp nguyên văn bản niêm phong.

Bản đang chạy hằng ngày vẫn nằm ở `New_method_training/` và `Training_model/`; code trong `main` là bản chụp.

## Đọc tiếp

| Thứ tự | Tài liệu | Nội dung |
|---|---|---|
| 1 | Báo cáo Giai đoạn 1 | Đề tài, tổng quan 48 công trình, thay đổi so với đề xuất |
| 2 | Báo cáo Giai đoạn 2 | Dữ liệu và chống rò rỉ |
| 3 | Báo cáo Giai đoạn 3 | Xây dựng và đánh giá mô hình |
| 4 | Báo cáo chính | Thông số model cuối, sha256, mốc thời gian |
| 5 | Chương kết quả | Ba trụ kết quả, bảng số, dàn ý |
| 6 | PROTOCOL | Luật live benchmark và mọi thay đổi đã ghi |
| 7 | README | Bản đồ repo và cách chạy |
| 8 | Thư mục đã dọn | Các hướng đã thử và đóng góp của chúng |
