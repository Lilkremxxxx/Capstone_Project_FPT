# Bảng số cho chương kết quả (T-043)

_Lập 31/10/2026 (claude-code, PC1). Dàn ý: `CHUONG_KET_QUA_DAN_Y.md`. Mọi số dưới đây là dev / val, **không có số test mới**. Số test một lần ở `BAO_CAO_CHINH.md` mục 3, 4._

Nguồn viết tắt: **NK** = `~/FPT_Capstone/New_method_training/Seperate_task/results/laptop/NHAT_KY_LAPTOP.md` trên minipc.

## CH1-b. Thang mốc: AUC UP/DOWN trên nhãn 5 phiên, dev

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

## CH1-c. Thêm nguồn hay đổi model có giúp không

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

## CH2-a

Xem `New_method_training/26_10_2026_Data_method/eval_mhqc/coverage_dev.md`. Tóm tắt ở `CHUONG_KET_QUA_DAN_Y.md`.

## CH3-e. Lỗi head 2 và ví dụ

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
