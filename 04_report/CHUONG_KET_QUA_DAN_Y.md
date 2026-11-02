# Dàn ý chương kết quả (D4): 3 trụ, bảng CH1 / CH2 / CH3

_Lập 29/10/2026 (claude-code, PC1). Số đã có lấy từ `BAO_CAO_CHINH.md`; mỗi ô ghi nguồn. "Cần tính" là việc còn thiếu._

**Luật viết:**
- số test chỉ có một lần cho mỗi head (head 1 MHQc 25/10, head 2 ck800 27/10), không chấm lại;
- số val / inner / live ghi rõ tên tập, kèm KTC 95% bootstrap khối 5 phiên khi là chỉ số head 1;
- live dưới 40 phiên chỉ báo mô tả.

## Mở đầu chương (nửa trang)
- Bài toán: mỗi phiên, mỗi mã trong 48 mã HOSE → mạnh hơn / yếu hơn / ngang thị trường trong 5 phiên (head 1) + lời giải thích tiếng Việt bám dữ kiện (head 2).
- Ba câu hỏi, mỗi câu một trụ:
  - CH1: dự đoán có hơn mốc đơn giản khi đánh giá chặt không?
  - CH2: điểm có cho biết lúc nào nên đứng ngoài không?
  - CH3: lời giải thích có đúng dữ kiện không?
- Bảng dữ liệu v4_4 (train / val / test / embargo, tỷ lệ nhãn): `BAO_CAO_CHINH.md` mục 2.

## Trụ 1 — Đánh giá chặt (bảng CH1)
**Câu hỏi:** head 1 có kỹ năng thật trên dữ liệu chưa thấy không, và thêm nguồn dữ liệu có giúp không?

| Bảng / hình | Nội dung | Có chưa |
|---|---|---|
| CH1-a | AUC UP/DOWN dev (F2023 / F2024 / Fval) và test một lần [KTC], IC test: MHQc, MHc, A_ob | có, `BAO_CAO_CHINH.md` mục 3 |
| CH1-b | Thang mốc: luôn ĐI NGANG, động lượng, bvol, LightGBM 1 kỳ hạn, MHQc | **có:** `CHUONG_KET_QUA_BANG.md`. "Luôn ĐI NGANG" và bvol không đoán chiều nên không có AUC; động lượng 5 phiên 0,495 |
| CH1-c | "Thêm nguồn ≠ thêm tín hiệu": CafeF −0,0085, chế độ thị trường −0,009, thêm 83 mã +0,002, theo ngành, DoubleEnsemble, PatchTST, LLM head 1 (run1 / run2a / run2c ≤ bvol) | **có:** `CHUONG_KET_QUA_BANG.md`. Hai bước đạt luật đều đổi cách học; không nguồn dữ liệu mới nào đạt |
| CH1-d | AUC theo quý trên test (2 quý cuối 2025 gần mò, 2026Q1 0,56) | có số, cần hình |
| CH1-e | Vì sao báo AUC chứ không MCC 3 lớp: argmax không ra FLAT; web chấm val MCC 0,068 [0,043; 0,093] | có |

**Kết luận dự kiến:** kỹ năng nhỏ, KTC test chạm 0,5; học nhiều kỳ hạn giúp thật (+0,014 [+0,002; +0,027]); dev → test tụt 0,03–0,04.

## Trụ 2 — Lọc theo độ rõ của điểm (bảng CH2)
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

## Trụ 3 — Giải thích có kiểm chứng (bảng CH3)
**Câu hỏi:** lời giải thích có bám fact sheet không, và bộ kiểm chứng bắt được gì?

| Bảng / hình | Nội dung | Có chưa |
|---|---|---|
| CH3-a | C1–C7 trên test một lần (ck800, 1.000 mẫu: 97,4%; C3 100%; mẫu UP ngược kịch bản 87,6%) | có |
| CH3-b | Val toàn bộ 5.296 mẫu (ck1872, kịch bản MHQc): 99,3%, E3 từ chối 0,1%, ROUGE-L 0,446 | có (`Training_model/runs/t1/h2/web_val_ck1872/head2_val.md`) |
| CH3-c | Thang model cùng 200 mẫu: 3B 99,5% / 1.5B ck1872 99,0% / 7B 98,0% / ck800 97,5% + tốc độ | có (`BAO_CAO_CHINH.md` mục 4) |
| CH3-d | Bộ kiểm chứng E3: tỷ lệ từ chối, độ phủ, đạt C1–C7 trước / sau (run1 92,5% → 98,4%) | có (`Training_model/task_board.md` E3) |
| CH3-e | Lỗi C3 hay gặp (số chép méo, không bịa) + 2–3 ví dụ tốt / xấu | **có:** `CHUONG_KET_QUA_BANG.md`. Chỉ 4/5.296 mẫu trượt C3, không có số tài chính tự nghĩ ra; lỗi hay gặp nhất là từ cấm chép từ nguồn (20 mẫu) |
| CH3-f | Đọc mù 100 mẫu (E4) | **chưa làm**; không kịp thì ghi hạn chế |
| CH3-g | Live: C1–C7 theo đoạn (ck800 22–27/10; ck1872 từ 30/10) | có 188 mẫu ck800; ck1872 chờ phiên |

**Kết luận dự kiến:** model 1.5B đủ bám dữ kiện (không bịa số); điểm yếu là mẫu ngược kịch bản, đã cải thiện ở ck1872.

## Live benchmark (mục phụ, mô tả)
- Giao thức, niêm phong, các hệ so: `BAO_CAO_CHINH.md` mục 5, PROTOCOL.
- Sự cố ghi thật: T-032 (tên lớp 22–26/10); phiên 28, 29/10 lỡ head 2 (PC1 tắt máy; cả hai có bản chạy bù chỉ để tham khảo); phiên 30/10 chạy tay.
- Bảng ghép cặp `team` / `gemini` / mốc ngây thơ khi đủ khoảng 40 phiên (dự kiến 18/12).

## Hạn chế
`BAO_CAO_CHINH.md` mục 6 + phiên 28, 29/10 lỡ head 2.

## Việc cần làm để xong chương (theo thứ tự)
1. ~~CH2-a trên dev~~ xong 31/10 (`coverage_dev.md`); không cắt test (quyết định 31/10).
2. ~~CH1-b, CH1-c~~ xong 31/10 (`CHUONG_KET_QUA_BANG.md`).
3. ~~Ví dụ CH3-e~~ xong 31/10 (`CHUONG_KET_QUA_BANG.md`, chọn theo luật mẫu đầu tiên trong nhóm).
4. Bản nháp xong 31/10: `CHUONG_KET_QUA.md`. Còn lại ghi ở cuối file đó; điền live khi đủ phiên.
