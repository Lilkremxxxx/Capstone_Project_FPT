# Chương kết quả (bản nháp)

_Bản nháp 31/10/2026 (claude-code, PC1). Nguồn từng số: `CHUONG_KET_QUA_BANG.md`, `BAO_CAO_CHINH.md`, `New_method_training/26_10_2026_Data_method/eval_mhqc/coverage_dev.md`. Việc còn thiếu ghi ở cuối chương._

## Mở đầu

Mỗi phiên, với mỗi mã trong 48 mã HOSE, hệ thống trả lời hai việc: mã sẽ mạnh hơn, yếu hơn hay ngang thị trường trong 5 phiên tới (head 1), và vì sao (head 2, lời giải thích tiếng Việt bám dữ kiện). Chương này trả lời ba câu hỏi:

1. Dự đoán có hơn mốc đơn giản khi đánh giá chặt không?
2. Điểm dự đoán có cho biết lúc nào nên đứng ngoài không?
3. Lời giải thích có đúng dữ kiện không?

**Dữ liệu.** Bảng `ready_to_train_v4_4`, 79.676 dòng.

| Phần | Ngày | Số dòng |
|---|---|---|
| train | 02/01/2020 → 31/12/2024 | 59.889 |
| val | 09/01/2025 → 30/06/2025 | 5.358 |
| test | 08/07/2025 → 16/09/2026 (297 phiên) | 13.959 |
| embargo (bỏ) | 01–08/01/2025, 01–07/07/2025 | 470 |

**Nhãn.** Excess là lợi suất 5 phiên của mã trừ trung vị 48 mã cùng ngày. ĐI NGANG khi |excess| nhỏ hơn ngưỡng theo độ biến động riêng của mã. Tỷ lệ: TĂNG 37%, GIẢM 36%, ĐI NGANG 27%.

**Cách đọc số.**
- Dev gồm 3 fold: F2023, F2024, Fval. Chọn model trên dev.
- Test chỉ chấm một lần cho mỗi head (head 1 ngày 25/10, head 2 ngày 27/10), không chấm lại.
- KTC 95% là bootstrap theo khối 5 phiên.
- Live dưới 40 phiên chỉ mang tính mô tả.

## 1. Trụ 1: Đánh giá chặt

**Câu hỏi:** head 1 có kỹ năng thật trên dữ liệu chưa thấy không, và thêm nguồn dữ liệu có giúp không?

**Model cuối** là MHQc: LightGBM học 5 kỳ hạn (1 đến 5 phiên), 5 seed, train lại đầu mỗi quý, không dùng mã cổ phiếu làm đầu vào. Điểm là trung bình hạng trong ngày của (p_up − p_down), nên nằm trong khoảng 0 đến 1.

**Kết quả trên test.**

| Model | AUC dev (TB 3 fold) | AUC test [KTC 95%] | IC test |
|---|---|---|---|
| **MHQc** | 0,561 | **0,520 [0,497; 0,544]** | 0,029 |
| MHc (không train lại theo quý) | 0,560 | 0,522 [0,497; 0,545] | 0,032 |
| A_ob (mốc gốc) | 0,534 | 0,508 [0,483; 0,534] | 0,014 |

KTC test chạm 0,5, nên **kỹ năng trên test chưa chứng minh được**. Mọi model tụt 0,03–0,04 từ dev sang test. Theo quý: 2 quý cuối 2025 gần như đoán mò, 2026Q1 đạt 0,56. Trên test, đoán đúng chiều 51,4% ở các dòng UP/DOWN (mô tả sau khi chấm, nhật ký laptop dòng 967).

**Thang mốc trên dev (AUC UP/DOWN, TB 3 fold).**

| Mốc / model | TB |
|---|---|
| Động lượng 5 phiên | 0,495 |
| PatchTST | 0,533 |
| A_ob: LightGBM 1 kỳ hạn, có mã cổ phiếu | 0,534 |
| GRU | 0,537 |
| S_nt: LightGBM 1 kỳ hạn, không mã cổ phiếu | 0,546 |
| Q_nt: thêm train lại theo quý | 0,547 |
| MHc: 5 kỳ hạn | 0,560 |
| **MHQc: 5 kỳ hạn + train lại theo quý** | **0,561** |

Động lượng 5 phiên ngang đoán bừa. Model chuỗi thời gian không vượt được LightGBM 1 kỳ hạn tốt nhất (S_nt); hai dòng này cùng fold nhưng chưa kiểm cùng tập dòng chấm. Bước tăng lớn nhất đến từ việc học nhiều kỳ hạn.

**Thêm nguồn không đồng nghĩa thêm tín hiệu.** Luật chốt trước: TB 3 fold tăng ít nhất +0,005 và tốt hơn ở ít nhất 2/3 fold.

| Thử | Δ AUC TB | Số fold tốt hơn | Kết quả |
|---|---|---|---|
| Học nhiều kỳ hạn | +0,0136 | 2/3 | **Đạt** |
| Nhiều kỳ hạn + train lại theo quý | +0,0144 | 3/3 | **Đạt** |
| Thêm 83 mã HOSE | +0,0021 | 2/3 | Không đạt |
| Tách model UP và DOWN | −0,0016 | 2/3 | Không đạt |
| DoubleEnsemble | −0,0018 | 1/3 | Không đạt |
| Đặc trưng theo ngành | −0,002 | 1/3 | Không đạt |
| Gộp thêm PatchTST | −0,0061 | 1/3 | Không đạt |
| CafeF: tự doanh, thoả thuận, room ngoại | −0,0085 | 0/3 | Không đạt |
| Cổng chế độ thị trường | −0,0090 | 1/3 | Không đạt |

Hai bước đạt luật đều đổi cách học, không thêm dữ liệu. Không nguồn dữ liệu mới nào đạt luật. LLM làm head 1 cũng không vượt mốc: trên nhãn cũ, MCC val của các run LLM từ 0,071 đến 0,096, thấp hơn LightGBM t0b 0,112 cũng trên nhãn cũ.

**Vì sao báo AUC mà không báo MCC 3 lớp.** Head 1 chọn lớp có xác suất cao nhất, mà ĐI NGANG là lớp ít nhất, nên model gần như không bao giờ ra ĐI NGANG. MCC 3 lớp của MHQc vì thế thấp do cách chọn nhãn (val 0,068 [0,043; 0,093], nhãn v4), không đo đúng phần dự đoán chiều.

**Kết luận trụ 1.** Kỹ năng nhỏ, KTC test chạm 0,5. Học nhiều kỳ hạn giúp thật (+0,014 [+0,002; +0,027]). Khoảng cách dev với test cho thấy đánh giá chặt là cần thiết: nhìn dev thì model có vẻ tốt hơn thực tế.

## 2. Trụ 2: Lọc theo độ rõ của điểm

**Câu hỏi:** điểm head 1 có cho biết lúc nào nên đứng ngoài không?

Với nhãn v4, ngưỡng ĐI NGANG theo độ biến động riêng của từng mã, nên ĐI NGANG không còn nghĩa là "ít biến động" như nhãn cũ. Vì vậy trụ này đo trực tiếp: bỏ các mã có điểm gần 0,5 thì sao.

**Cách đo.** Mỗi phiên giữ c% mã có |điểm − 0,5| lớn nhất, c cố định trước là 100, 80, 60, 40, 20%. Không có ngưỡng nào phải chọn. Chỉ dùng điểm ngoài mẫu trên dev, không đọc test. Vì mỗi phiên có 47–48 mã nên tỷ lệ giữ thật xấp xỉ c.

| Giữ | AUC UP/DOWN | Đúng chiều (mốc đoán lớp nhiều hơn) | ĐI NGANG nhóm giữ / nhóm bỏ |
|---|---|---|---|
| 100% | 0,561 | 54,4% (50,9%) | 27,3% / – |
| 80% | 0,568 | 55,4% (51,0%) | 27,4% / 26,9% |
| 60% | 0,575 | 56,4% (51,2%) | 27,2% / 27,5% |
| 40% | 0,584 | 57,4% (51,0%) | 26,8% / 27,6% |
| 20% | 0,594 | 58,1% (52,2%) | 25,9% / 27,6% |

Mức tăng AUC so với giữ 100% (ghép cặp, KTC 95%):

| Fold | Giữ 80% | Giữ 20% |
|---|---|---|
| F2023 | +0,006 [+0,001; +0,011] | +0,009 [−0,026; +0,043] |
| F2024 | +0,008 [+0,004; +0,013] | +0,059 [+0,031; +0,086] |
| Fval | +0,006 [+0,00035; +0,011] | +0,030 [−0,007; +0,066] |

**Đọc.**
- Giữ 80% là mức duy nhất cả 3 fold có KTC không chứa 0 (Fval sát biên: cận dưới +0,00035). Lọc mạnh hơn thì chỉ F2024 còn chắc.
- Điểm **không** nhận ra ĐI NGANG: nhóm bị bỏ không nhiều ĐI NGANG hơn nhóm giữ. "Đứng ngoài" ở đây nghĩa là "điểm chưa đủ rõ", không phải "mã sẽ đi ngang".

**So với phí.** Nhóm 20% điểm cao nhất trừ nhóm 20% thấp nhất. Dev lấy trung bình chênh theo phiên, test gộp toàn bộ dòng; mỗi phiên có cùng 9–10 mã mỗi nhóm nên lệch không đáng kể:

| F2023 | F2024 | Fval | TB dev | Test |
|---|---|---|---|---|
| +0,90 [+0,37; +1,41] | +0,48 [+0,13; +0,81] | +0,76 [+0,16; +1,35] | +0,71 | +0,17 |

Đơn vị là điểm % trên 5 phiên. Phí khoảng 0,4% khứ hồi mỗi chân, nên chênh cao − thấp (hai chân) tốn khoảng 0,8%. Cả dev lẫn test đều dưới mức phí, và test tụt mạnh so với dev.

**Kết luận trụ 2.** Bỏ một phần nhỏ mã có điểm gần 0,5 giúp đoán đúng chiều hơn một chút, nhưng không đủ bù phí, và không có nghĩa là nhận ra mã đi ngang. Với tín hiệu yếu như vậy, không giao dịch là lựa chọn mặc định hợp lý. Toàn bộ phần lọc theo độ rõ là số dev, chưa kiểm trên test.

## 3. Trụ 3: Giải thích có kiểm chứng

**Câu hỏi:** lời giải thích có bám fact sheet không, và bộ kiểm chứng bắt được gì?

**Model cuối** là Qwen2.5-1.5B LoRA. Số test thuộc bản ck800; bản đang chạy live là ck1872 (chạy hết 1 epoch) và **không có số test**, vì test đã dùng một lần.

| Tập | Model | n | Đạt C1–C7 | Mẫu UP ngược kịch bản vẫn nói rõ (C7) | ROUGE-L |
|---|---|---|---|---|---|
| **Test (một lần)** | ck800 | 1.000 | **97,4%** | 87,6% (186 mẫu) | 0,431 |
| Val 200 | ck800 | 200 | 97,5% | 32/35 | 0,448 |
| Val 200 | ck1872 | 200 | 99,5% | 35/35 | 0,450 |
| Val toàn bộ | ck1872 | 5.296 | 99,3% | | 0,446 |
| Live 22–27/10 | ck800 | 188 | 97,3% | 41/44 | |
| Live 22–27/10 | ck1872 | 188 | 98,9% | 44/44 | |

Val 200 đã được đọc nhiều lần khi so các bản, nên 99,5% là số so sánh, không phải ước lượng mới.

**Thang model.** Cùng 200 mẫu val: 3B đạt 99,5% (4,5 s/mẫu), 1.5B ck1872 99,0% (2,2 s/mẫu), 7B 98,0% (6,4 s/mẫu), 1.5B ck800 97,5% (2,1 s/mẫu). Bản 1.5B ck1872 ngang 3B (chênh 1 mẫu) mà nhanh gấp 2 lần, nên được chọn.

**Bộ kiểm chứng E3.** Từ chối khi sai sự thật (tiêu đề, số liệu, mã lạ); lỗi văn phong chỉ đánh dấu. Trên run1 đời đầu (bảng cũ): từ chối 6,0%, phần được giữ đạt C1–C7 98,4%, so với 92,5% trước kiểm chứng. Trên val ck1872: từ chối 4/5.296 mẫu (0,1%), tức model đã ít lỗi hơn hẳn và bộ kiểm chứng ít phải can thiệp.

**Lỗi còn lại (val ck1872, 5.296 mẫu).** 39 mẫu trượt:

| Tiêu chí | Số mẫu | Đọc lại |
|---|---|---|
| Từ cấm (C5) | 20 | Đều là "đảm bảo", cả 20 đều có trong fact sheet, tức chép từ nguồn |
| Thành thật khi ngược kịch bản (C7) | 9 | Trên 2.411 mẫu ngược kịch bản, đạt 99,6% |
| Độ dài (C6) | 7 | 283–312 từ, trung vị 200 từ |
| Số không có trong fact sheet (C3) | 4 | 1 mẫu chỉ đổi dấu thập phân; 3 mẫu tự điền đoạn trích bị cắt |

Cả 4 mẫu trượt C3 đều không có số tài chính tự nghĩ ra. Nhưng C3 chỉ kiểm con số có mặt trong fact sheet, không kiểm con số được dùng đúng nghĩa.

**Ví dụ** (chọn theo luật mẫu đầu tiên trong nhóm, không chọn mẫu đẹp; toàn văn ở `CHUONG_KET_QUA_BANG.md`). Mẫu ngược kịch bản `ACB_20250109` nói thẳng:

> Kết luận: Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này; nhóm ngân hàng tăng 0,4% trong 20 phiên, mạnh nhất trong 7 nhóm ngành là yếu tố hỗ trợ kịch bản tăng giá.

**Kết luận trụ 3.** Model 1.5B đủ bám dữ kiện: trượt C1–C7 chủ yếu vì văn phong, không vì số sai. Điểm yếu đã biết là mẫu UP ngược kịch bản trên test (87,6% ở ck800); ck1872 cải thiện trên val và live nhưng chưa có số test.

## 4. Live benchmark (mô tả)

Từ 22/10/2026, mỗi phiên hệ của nhóm dự báo 47 mã, niêm phong bằng sha256 và git trước khi có kết quả, rồi so với Gemini có web và hai mốc ngây thơ. Đến 30/10: 6 phiên đã niêm phong (22–29/10), phiên 30/10 chờ niêm phong.

Mới chấm 1 phiên (22/10): FinSTAR đúng 42,6%, Gemini 38,3%, luôn ĐI NGANG 31,9%, động lượng 23,4%. Một phiên chưa nói được gì, và phiên này còn lỗi tên lớp. Bảng ghép cặp sẽ có khi đủ khoảng 40 phiên (dự kiến 18/12).

**Sự cố, ghi thật:**
- Phiên 22, 23, 26/10 niêm phong với tên lớp sai (T-032): mọi "FLAT" thực ra là DOWN. Chấm theo nhãn đã niêm phong.
- Phiên 23/10 Gemini 0/47 vì công cụ tự cập nhật giữa lúc chạy.
- Phiên 28, 29/10 thiếu lời giải thích vì PC1 tắt máy. File niêm phong giữ nguyên.
- Phiên 30/10 chạy tay vì PC1 tắt lúc 21:00. Từ phiên 02/11 head 2 chạy ngay sau head 1.

## 5. Hạn chế

1. Head 1 yếu: KTC AUC test chạm 0,5; chênh lợi suất cao − thấp nhỏ hơn phí.
2. Head 1 gần như không ra ĐI NGANG; live chỉ có MẠNH HƠN / YẾU HƠN.
3. Lọc theo độ rõ của điểm chỉ có số dev; cố ý không cắt test để không sinh số test mới.
4. Head 2 ck1872 không có số test.
5. Chưa đọc mù lời giải thích, nên chưa kiểm được con số có dùng đúng nghĩa không.
6. Câu kịch bản còn ghi ngưỡng "≥ 1 điểm %" của nhãn cũ; 6,9% mẫu GT có chữ ngược chiều giá thật.
7. Fact sheet live: BCTC dùng số Q2/2026, sự kiện HOSE tới 02/10; số HĐQT trong ESG sai khoảng 38% so với PDF.
8. Live mới 1 phiên có kết quả.

## Việc còn thiếu trước khi nộp

- [x] Đổi trụ 2 thành "lọc theo độ rõ của điểm" (quyết định 31/10).
- [ ] Hình AUC theo quý trên test (CH1-d): có số, chưa vẽ.
- [ ] Đọc mù 100 mẫu (E4, T-044), không kịp thì giữ hạn chế 5.
- [x] Không cắt `MHQc_Ftest.parquet` theo độ phủ (quyết định 31/10), để không sinh số test mới.
- [ ] Điền lại mục 4 khi live đủ phiên.
