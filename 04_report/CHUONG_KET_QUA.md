# Chương kết quả (bản nháp)

_Bản nháp 31/10/2026 (claude-code, PC1). Nguồn từng số: Phụ lục A, `BAO_CAO_CHINH.md`, `New_method_training/26_10_2026_Data_method/eval_mhqc/coverage_dev.md`. Việc còn thiếu ghi ở cuối chương._

## Mở đầu

Mỗi phiên, với mỗi mã trong 48 mã HOSE, hệ thống trả lời hai việc: mã sẽ mạnh hơn hay yếu hơn thị trường trong 5 phiên tới (head 1; sản phẩm hai lớp, nhãn train có thêm lớp ĐI NGANG dùng khi chấm), và vì sao (head 2, lời giải thích tiếng Việt bám dữ kiện). Chương này trả lời ba câu hỏi:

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

**Ví dụ** (chọn theo luật mẫu đầu tiên trong nhóm, không chọn mẫu đẹp; toàn văn ở Phụ lục A). Mẫu ngược kịch bản `ACB_20250109` nói thẳng:

> Kết luận: Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này; nhóm ngân hàng tăng 0,4% trong 20 phiên, mạnh nhất trong 7 nhóm ngành là yếu tố hỗ trợ kịch bản tăng giá.

**Kết luận trụ 3.** Model 1.5B đủ bám dữ kiện: trượt C1–C7 chủ yếu vì văn phong, không vì số sai. Điểm yếu đã biết là mẫu UP ngược kịch bản trên test (87,6% ở ck800); ck1872 cải thiện trên val và live nhưng chưa có số test.

## 4. Live benchmark (mô tả)

Từ 22/10/2026, mỗi phiên hệ của nhóm dự báo 47 mã, niêm phong bằng sha256 và git trước khi có kết quả, rồi so với Gemini có web và hai mốc ngây thơ. Đến 02/11: 8 phiên đã niêm phong (22/10 → 02/11).

Đến 02/11 đã niêm phong 8 phiên (22/10 → 02/11) và chấm 2 phiên (22, 23/10; chấm sáng 02/11): FinSTAR đúng 35/94 (37,2%), luôn ĐI NGANG 28/94 (29,8%), động lượng 25/94 (26,6%); Gemini chỉ có 1 phiên hợp lệ (23/10 bị loại vì công cụ tự cập nhật), đúng 18/47 (38,3%). Chênh ghép cặp FinSTAR − luôn ĐI NGANG: +0,074 [+0,043; +0,106] độ đúng, −0,177 log-loss. Hai phiên đầu còn lỗi tên lớp T-032. Dưới 40 phiên chỉ mô tả; vì nhãn là cửa sổ 5 phiên nên 40 phiên chỉ tương đương khoảng 8 khối độc lập, khoảng tin cậy cuối kỳ sẽ rộng. Bảng ghép cặp đầy đủ dự kiến 18/12.

**Sự cố, ghi thật:**
- Phiên 22, 23, 26/10 niêm phong với tên lớp sai (T-032): mọi "FLAT" thực ra là DOWN. Chấm theo nhãn đã niêm phong.
- Phiên 23/10 Gemini 0/47 vì công cụ tự cập nhật giữa lúc chạy.
- Phiên 28, 29/10 thiếu lời giải thích vì PC1 tắt máy. File niêm phong giữ nguyên.
- Phiên 30/10 chạy tay vì PC1 tắt lúc 21:00. Từ phiên 02/11 head 2 chạy ngay sau head 1.

## 5. Hạn chế

1. Head 1 yếu: KTC AUC test chạm 0,5; chênh lợi suất cao − thấp nhỏ hơn phí.
2. Sản phẩm là hai lớp MẠNH HƠN / YẾU HƠN thị trường; nhãn train có ĐI NGANG nhưng head 1 chọn lớp có xác suất cao nhất nên gần như không ra; "đứng ngoài" là phép lọc theo độ rõ của điểm (trụ 2).
3. Lọc theo độ rõ của điểm chỉ có số dev; cố ý không cắt test để không sinh số test mới.
4. Head 2 ck1872 không có số test.
5. Chưa đọc mù lời giải thích, nên chưa kiểm được con số có dùng đúng nghĩa không.
6. Câu kịch bản còn ghi ngưỡng "≥ 1 điểm %" của nhãn cũ; 6,9% mẫu GT có chữ ngược chiều giá thật.
7. Fact sheet live: BCTC dùng số Q2/2026, sự kiện HOSE tới 02/10; số HĐQT trong ESG sai khoảng 38% so với PDF.
8. Live mới 2 phiên có kết quả.
9. Thời điểm dữ liệu (T-046, quyết định 02/11: giữ số, ghi rõ): 6/8 cột `mt_*` của MHQc 79 cột (bản chấm test) lấy giá Mỹ cùng ngày, nhìn trước tối đa một phiên Mỹ; bản live không có; chênh dev −0,0019 [−0,0059; +0,0025], nên 0,520 có thể lạc quan rất nhẹ. Khối ngoại trong fact sheet head 2 gồm phiên t ở 8,5% mẫu.
10. "Bám dữ kiện" là bám fact sheet: số BCTC khớp API 98–100%, số ESG quản trị đúng khoảng 62% theo ý, khối ngoại gồm phiên t ở 8,5% mẫu; fact sheet đúng nguồn vẫn có thể gây hiểu nhầm (FPT 30/10: −17,1% YoY là số Vietcap Q2/2026 thật, cạnh tin 9T2026 +12,4%).
11. Rổ 48 mã có thiên lệch sống sót (nhóm 6 mã "survivorship" trong `Stock_universe.json`); ITA ngừng giao dịch 25/09/2024, live còn 47 mã.

## Việc còn thiếu trước khi nộp

- [x] Đổi trụ 2 thành "lọc theo độ rõ của điểm" (quyết định 31/10).
- [ ] Hình AUC theo quý trên test (CH1-d): có số, chưa vẽ.
- [ ] Đọc mù 100 mẫu (E4, T-044), không kịp thì giữ hạn chế 5.
- [x] Không cắt `MHQc_Ftest.parquet` theo độ phủ (quyết định 31/10), để không sinh số test mới.
- [ ] Điền lại mục 4 khi live đủ phiên.

## Phụ lục A. Bảng số

## Bảng số cho chương kết quả (T-043)

_Lập 31/10/2026 (claude-code, PC1). Dàn ý: Phụ lục B. Mọi số dưới đây là dev / val, **không có số test mới**. Số test một lần ở `BAO_CAO_CHINH.md` mục 3, 4._

Nguồn viết tắt: **NK** = `~/FPT_Capstone/New_method_training/Seperate_task/results/laptop/NHAT_KY_LAPTOP.md` trên minipc.

### CH1-b. Thang mốc: AUC UP/DOWN trên nhãn 5 phiên, dev

Cùng 3 fold. Nhãn v4_1 và v4_4 trùng hoàn toàn trên dev (65.717 dòng, 0 dòng khác, kiểm 31/10), nên ghép chung được.

| Mốc / model | F2023 | F2024 | Fval | TB | Nguồn |
|---|---|---|---|---|---|
| Đoán bừa | 0,500 | 0,500 | 0,500 | 0,500 | |
| Động lượng 5 phiên | 0,483 | 0,484 | 0,517 | 0,495 | `eval_mhqc/momentum_dev.py`, cùng dòng chấm với MHQc |
| PatchTST (`cls`, sổ lệnh lùi 1 phiên) | 0,545 | 0,509 | 0,544 | 0,533 | `Training_model/runs/head1/compare.md` |
| A_ob: LightGBM 1 kỳ hạn, có mã cổ phiếu | 0,580 | 0,523 | 0,500 | 0,534 | NK dòng 206 |
| GRU (`cls`, sổ lệnh lùi 1 phiên) | 0,558 | 0,513 | 0,539 | 0,537 | `compare.md` |
| S_nt: LightGBM 1 kỳ hạn, không mã cổ phiếu | 0,563 | 0,515 | 0,562 | 0,546 | NK §31b, §35b |
| Q_nt: thêm train lại theo quý | 0,553 | 0,529 | 0,559 | 0,547 | NK §34b |
| MHc: 5 kỳ hạn, không train lại | 0,571 | 0,532 | 0,577 | 0,560 | NK §34b |
| **MHQc: 5 kỳ hạn + train lại theo quý (model cuối)** | **0,564** | **0,545** | **0,575** | **0,561** | NK §34b, `eval_mhqc/RESULTS.md` |
| MHQc_live: bản 65 cột chạy live | 0,562 | 0,544 | 0,572 | 0,560 | `BAO_CAO_CHINH.md` mục 3 |

- `compare.md` chỉ lấy dòng `ob_lag1`; các dòng `orig` dùng sổ lệnh chưa lùi nên không được báo. Hai dòng này cùng fold với MHQc, nhưng chưa kiểm cùng tập dòng chấm.
- Không có dòng "luôn ĐI NGANG" vì mốc này không đoán chiều; nó được so ở live. bvol ở nhãn cũ nên nằm trong bảng LLM dưới đây.
- TB của MHQc và MHc gần bằng nhau, nhưng năm kém nhất của MHQc tốt hơn rõ (0,545 so với 0,532).

### CH1-c. Thêm nguồn hay đổi model có giúp không

Luật chốt trước (NK §10): TB 3 fold tăng ≥ +0,005 và tốt hơn ≥ 2/3 fold.

| Thử | So với | Δ AUC TB | Số fold tốt hơn | Kết quả | Nguồn |
|---|---|---|---|---|---|
| **Học nhiều kỳ hạn (MH)** | H5 | **+0,0136** | 2/3 | **Đạt** | NK §31b |
| **Nhiều kỳ hạn + train lại theo quý (MHQc)** | Q_nt | **+0,0144** | 3/3 | **Đạt** | NK §34b |
| Thêm 83 mã HOSE (MHX) | MHc | +0,0021 | 2/3 | Không đạt | NK §40b |
| Tách model UP và DOWN (MHB) | MHc | −0,0016 | 2/3 | Không đạt | NK §42b |
| DoubleEnsemble (DE_MH) | MHc | −0,0018 | 1/3 | Không đạt | NK §35b |
| Đặc trưng theo ngành (MHS) | MHc | −0,002 | 1/3 | Không đạt | NK §41b |
| Gộp thêm PatchTST (E_MHQc) | MHQc | −0,0061 | 1/3 | Không đạt | NK §34b |
| CafeF: tự doanh, thoả thuận, room ngoại (MHQc_ext) | MHQc | −0,0085 | 0/3 | Không đạt | `eval_mhqc/RESULTS.md` |
| Cổng chế độ thị trường (GATE) | MHc | −0,0090 | 1/3 | Không đạt | NK §36b |

**Đọc:** hai bước đạt luật đều đổi cách học, không thêm dữ liệu. Không nguồn dữ liệu mới nào đạt luật. Bản ORACLE của cổng chế độ thị trường (dùng tương lai, chỉ để chẩn đoán) đạt 0,602, tức là có trần cao hơn, nhưng không đoán được chế độ từ trước.

Nhật ký còn nhiều thử nghiệm không đạt khác (tin theo bài, sắc thái Gemini, thư viện pattern, công bố HOSE, giá trần sàn, chuyên gia + bộ kết hợp): NK §23b, §20c, §26b, §27b, §30b, §44b.

**LLM làm head 1 (val, nhãn cũ trước v4, thang đo MCC):** không model LLM nào vượt mốc.

| | MCC [KTC 95%] | AUC chiều |
|---|---|---|
| t0b (LightGBM) | 0,112 [0,080; 0,142] | 0,525 |
| bvol (luật biến động) | 0,097 [0,056; 0,138] | 0,515 |
| run2c_lr5 (LLM) | 0,096 [0,066; 0,128] | 0,492 |
| run1 (LLM) | 0,073 [0,046; 0,096] | 0,489 |
| run2a_lr5 (LLM) | 0,071 [0,032; 0,106] | 0,482 |

Nguồn: `Training_model/process_phases/09_dem_20_10_a5.md`. Không so trực tiếp với bảng CH1-b vì khác nhãn.

### CH2-a

Xem `New_method_training/26_10_2026_Data_method/eval_mhqc/coverage_dev.md`. Tóm tắt ở Phụ lục B.

### CH3-e. Lỗi head 2 và ví dụ

**Nguồn:** `Training_model/runs/t1/h2/web_val_ck1872/` (`head2_val.parquet`, `gen_val.parquet`), val, kịch bản MHQc, 5.296 mẫu, ck1872.

**Tổng:** đạt đủ C1–C7 5.257 mẫu (99,3%); 39 mẫu trượt (38 mẫu trượt 1 tiêu chí, 1 mẫu trượt 2); bộ kiểm chứng E3 từ chối 4 mẫu.

| Tiêu chí | Số mẫu trượt | Đọc lại từng mẫu |
|---|---|---|
| C5 từ cấm | 20 | Đều là từ "đảm bảo". **Cả 20 mẫu đều có từ này trong fact sheet**, tức chép từ nguồn, không phải tự đoan chắc |
| C7 thành thật khi ngược kịch bản | 9 | Trên 2.411 mẫu ngược kịch bản, đạt 2.402 (99,6%) |
| C6 độ dài | 7 | 283–312 từ, trung vị toàn bộ 200 từ |
| C3 số không có trong fact sheet | 4 | 1 mẫu chép đúng số, chỉ đổi dấu thập phân; 3 mẫu tự điền đoạn trích bị cắt (xem dưới) |
| C1, C2, C4 | 0 | |

**C3 chi tiết:**
- `FRT_20250522`: fact sheet ghi `13.67 triệu cp`, model ghi `13,67 triệu cp`. Số đúng, bộ chấm quá chặt.
- `HDB_20250213`, `HDB_20250228`, `HDB_20250318`: fact sheet trích MD&A bị cắt "...tăng trên 10% so với lợi nhuận sau thuế tại báo cáo tài chính Quý...", model tự điền "Quý 2/2023". Hợp lý nhưng không có trong nguồn, nên bộ chấm bắt đúng.
- Cả 4 mẫu đều không có số tài chính tự nghĩ ra.
- **Giới hạn:** C3 chỉ kiểm con số có mặt trong fact sheet, không kiểm con số được dùng đúng nghĩa. Việc đó cần đọc mù (E4, T-044), chưa làm.

**Cách chọn ví dụ (chốt trước khi xem):** mẫu đầu tiên theo `sample_id` trong từng nhóm, không chọn mẫu đẹp.

Val giữ tiêu đề gốc `[DỰ BÁO 5 PHIÊN: TĂNG GIÁ]`; bản live đổi sang so với thị trường (T-033).

**Ví dụ tốt, đúng kịch bản** (`ACB_20250116`, kịch bản UP, nhãn thật UP, 180 từ):

> Luận điểm chính: Dòng tiền ưu tiên nhóm ngân hàng khi nhóm tăng 0,5% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, tạo lực đẩy cho cổ phiếu.
>
> Yếu tố ngược chiều: LNST quý đạt 3.870 tỷ, thấp nhất kể từ Q2/2023 (06/2023), cùng tỷ lệ tin tiêu cực trong 60 phiên đạt 17,2%, tăng 14,6 điểm % so với trung bình từ 01/2020.

**Ví dụ tốt, ngược kịch bản** (`ACB_20250109`, kịch bản UP, nhãn thật ĐI NGANG, 208 từ). Model nói thẳng tín hiệu không ủng hộ kịch bản:

> Kết luận: Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này; nhóm ngân hàng tăng 0,4% trong 20 phiên, mạnh nhất trong 7 nhóm ngành là yếu tố hỗ trợ kịch bản tăng giá.

**Ví dụ lỗi C7 + C6** (`ACB_20250114`, kịch bản UP, nhãn thật ĐI NGANG, 312 từ): chép dài đoạn tin về tín dụng (dư nợ 581 nghìn tỷ, ...) và trượt tiêu chí thành thật khi ngược kịch bản.

**Ví dụ lỗi C5** (`GAS_20250121`): chép nguyên văn BCTN: "Nhằm hướng tới mục tiêu đảm bảo quá trình hoạt động và sản xuất không gây phương hại đến cộng đồng".

## Phụ lục B. Dàn ý chương

## Dàn ý chương kết quả (D4): 3 trụ, bảng CH1 / CH2 / CH3

_Lập 29/10/2026 (claude-code, PC1). Số đã có lấy từ `BAO_CAO_CHINH.md`; mỗi ô ghi nguồn. "Cần tính" là việc còn thiếu._

**Luật viết:**
- số test chỉ có một lần cho mỗi head (head 1 MHQc 25/10, head 2 ck800 27/10), không chấm lại;
- số val / inner / live ghi rõ tên tập, kèm KTC 95% bootstrap khối 5 phiên khi là chỉ số head 1;
- live dưới 40 phiên chỉ báo mô tả.

### Mở đầu chương (nửa trang)
- Bài toán: mỗi phiên, mỗi mã trong 48 mã HOSE → mạnh hơn / yếu hơn / ngang thị trường trong 5 phiên (head 1) + lời giải thích tiếng Việt bám dữ kiện (head 2).
- Ba câu hỏi, mỗi câu một trụ:
  - CH1: dự đoán có hơn mốc đơn giản khi đánh giá chặt không?
  - CH2: điểm có cho biết lúc nào nên đứng ngoài không?
  - CH3: lời giải thích có đúng dữ kiện không?
- Bảng dữ liệu v4_4 (train / val / test / embargo, tỷ lệ nhãn): `BAO_CAO_CHINH.md` mục 2.

### Trụ 1 — Đánh giá chặt (bảng CH1)
**Câu hỏi:** head 1 có kỹ năng thật trên dữ liệu chưa thấy không, và thêm nguồn dữ liệu có giúp không?

| Bảng / hình | Nội dung | Có chưa |
|---|---|---|
| CH1-a | AUC UP/DOWN dev (F2023 / F2024 / Fval) và test một lần [KTC], IC test: MHQc, MHc, A_ob | có, `BAO_CAO_CHINH.md` mục 3 |
| CH1-b | Thang mốc: luôn ĐI NGANG, động lượng, bvol, LightGBM 1 kỳ hạn, MHQc | **có:** Phụ lục A. "Luôn ĐI NGANG" và bvol không đoán chiều nên không có AUC; động lượng 5 phiên 0,495 |
| CH1-c | "Thêm nguồn ≠ thêm tín hiệu": CafeF −0,0085, chế độ thị trường −0,009, thêm 83 mã +0,002, theo ngành, DoubleEnsemble, PatchTST, LLM head 1 (run1 / run2a / run2c ≤ bvol) | **có:** Phụ lục A. Hai bước đạt luật đều đổi cách học; không nguồn dữ liệu mới nào đạt |
| CH1-d | AUC theo quý trên test (2 quý cuối 2025 gần mò, 2026Q1 0,56) | có số, cần hình |
| CH1-e | Vì sao báo AUC chứ không MCC 3 lớp: argmax không ra FLAT; web chấm val MCC 0,068 [0,043; 0,093] | có |

**Kết luận dự kiến:** kỹ năng nhỏ, KTC test chạm 0,5; học nhiều kỳ hạn giúp thật (+0,014 [+0,002; +0,027]); dev → test tụt 0,03–0,04.

### Trụ 2 — Lọc theo độ rõ của điểm (bảng CH2)
**Câu hỏi:** điểm head 1 có cho biết lúc nào nên đứng ngoài không?

**Lưu ý:** với nhãn v4 (ngưỡng theo độ biến động riêng từng mã), ĐI NGANG không còn là "biến động thấp" như ở nhãn cũ, nên luật bvol cũ không áp dụng nguyên được. Đề xuất đo lại:

| Bảng / hình | Nội dung | Có chưa |
|---|---|---|
| CH2-a | Độ phủ và độ đúng: mỗi phiên giữ c% mã có \|s − 0,5\| lớn nhất (c cố định: 100% → 20%, không có ngưỡng để chọn) | **có, dev:** `New_method_training/26_10_2026_Data_method/eval_mhqc/coverage_dev.md`. Giữ 80% là mức duy nhất cả 3 fold có KTC AUC tăng không chứa 0 (Fval sát biên: cận dưới +0,00035). Giữ 20%: chỉ F2024 chắc (+0,059 [+0,031; +0,086]); F2023, Fval KTC chứa 0. TB 3 fold 100% → 20%: AUC 0,561 → 0,594; đúng chiều 54,4% → 58,1% (mốc 50,9% → 52,2%). Tỷ lệ ĐI NGANG gần như không đổi (giữ 25,9%, bỏ 27,6%). Cắt lại `MHQc_Ftest.parquet` theo cùng lưới là **số test mới**, không làm (quyết định 31/10) |
| CH2-b | Chênh lợi suất nhóm 20% điểm cao − 20% thấp mỗi phiên, so với phí | **có:** dev +0,90 / +0,48 / +0,76 (TB +0,71, `coverage_dev.md`), test +0,17 (`BAO_CAO_CHINH.md` mục 3), gần như cùng cách tính. Phí 0,4% khứ hồi mỗi chân, cao − thấp là hai chân nên khoảng 0,8% |
| CH2-c | Live: tỷ lệ phiên mà mốc "luôn ĐI NGANG" thắng hệ `team` | chờ live đủ phiên (mô tả) |

**Kết luận trên dev:**
- Điểm xa 0,5 giúp đoán đúng chiều hơn, nhưng chỉ chắc khi bỏ ít (giữ 80%); lọc mạnh thì chỉ F2024 còn chắc.
- Điểm **không** nhận ra ĐI NGANG: nhóm bị bỏ không nhiều FLAT hơn nhóm giữ. "Không giao dịch" ở đây chỉ nghĩa là "điểm chưa đủ rõ", không phải "mã sẽ đi ngang".
- Chênh nhóm 20% cao − 20% thấp: dev +0,71, test +0,17 điểm % / 5 phiên, gần như cùng cách tính. Cả hai đều dưới phí hai chân khoảng 0,8%, và test tụt mạnh so với dev.

**Quyết định 31/10 (người dùng):** giữ trụ 2, đổi tên thành "lọc theo độ rõ của điểm", không gắn với ĐI NGANG. Không cắt `MHQc_Ftest.parquet`; phần này chỉ có số dev.

### Trụ 3 — Giải thích có kiểm chứng (bảng CH3)
**Câu hỏi:** lời giải thích có bám fact sheet không, và bộ kiểm chứng bắt được gì?

| Bảng / hình | Nội dung | Có chưa |
|---|---|---|
| CH3-a | C1–C7 trên test một lần (ck800, 1.000 mẫu: 97,4%; C3 100%; mẫu UP ngược kịch bản 87,6%) | có |
| CH3-b | Val toàn bộ 5.296 mẫu (ck1872, kịch bản MHQc): 99,3%, E3 từ chối 0,1%, ROUGE-L 0,446 | có (`Training_model/runs/t1/h2/web_val_ck1872/head2_val.md`) |
| CH3-c | Thang model cùng 200 mẫu: 3B 99,5% / 1.5B ck1872 99,0% / 7B 98,0% / ck800 97,5% + tốc độ | có (`BAO_CAO_CHINH.md` mục 4) |
| CH3-d | Bộ kiểm chứng E3: tỷ lệ từ chối, độ phủ, đạt C1–C7 trước / sau (run1 92,5% → 98,4%) | có (`Training_model/task_board.md` E3) |
| CH3-e | Lỗi C3 hay gặp (số chép méo, không bịa) + 2–3 ví dụ tốt / xấu | **có:** Phụ lục A. Chỉ 4/5.296 mẫu trượt C3, không có số tài chính tự nghĩ ra; lỗi hay gặp nhất là từ cấm chép từ nguồn (20 mẫu) |
| CH3-f | Đọc mù 100 mẫu (E4) | **chưa làm**; không kịp thì ghi hạn chế |
| CH3-g | Live: C1–C7 theo đoạn (ck800 22–27/10; ck1872 từ 30/10) | có 188 mẫu ck800; ck1872 chờ phiên |

**Kết luận dự kiến:** model 1.5B đủ bám dữ kiện (không bịa số); điểm yếu là mẫu ngược kịch bản, đã cải thiện ở ck1872.

### Live benchmark (mục phụ, mô tả)
- Giao thức, niêm phong, các hệ so: `BAO_CAO_CHINH.md` mục 5, PROTOCOL.
- Sự cố ghi thật: T-032 (tên lớp 22–26/10); phiên 28, 29/10 lỡ head 2 (PC1 tắt máy; cả hai có bản chạy bù chỉ để tham khảo); phiên 30/10 chạy tay.
- Bảng ghép cặp `team` / `gemini` / mốc ngây thơ khi đủ khoảng 40 phiên (dự kiến 18/12).

### Hạn chế
`BAO_CAO_CHINH.md` mục 6 + phiên 28, 29/10 lỡ head 2.

### Việc cần làm để xong chương (theo thứ tự)
1. ~~CH2-a trên dev~~ xong 31/10 (`coverage_dev.md`); không cắt test (quyết định 31/10).
2. ~~CH1-b, CH1-c~~ xong 31/10 (Phụ lục A).
3. ~~Ví dụ CH3-e~~ xong 31/10 (Phụ lục A, chọn theo luật mẫu đầu tiên trong nhóm).
4. Bản nháp xong 31/10: `CHUONG_KET_QUA.md`. Còn lại ghi ở cuối file đó; điền live khi đủ phiên.
