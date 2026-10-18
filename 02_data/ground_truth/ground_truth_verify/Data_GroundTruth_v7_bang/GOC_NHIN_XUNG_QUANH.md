# Giúp mô hình "nhìn xung quanh": ngành, thị trường và vĩ mô

> Cập nhật 2026-10-17. Liên quan: `TANG1_QUY_TAC.md` (quy tắc tầng 1), `VI_DU_TANG1.md` (ví dụ đầy đủ).
> Ví dụ ở cuối file được sinh tự động bằng `scripts/09_around_examples.py`.

## 1. Vì sao cần

Một chuyên gia không bao giờ đánh giá một cổ phiếu tách rời khỏi bối cảnh. Cùng một tin "LNST tăng 20%" nhưng:

- nếu **cả thị trường đang bán tháo**, giá vẫn có thể giảm;
- nếu **cả ngành cùng tăng**, việc cổ phiếu tăng không còn là điều đặc biệt;
- nếu **doanh nghiệp cùng ngành vừa dính bê bối**, tâm lý với cả nhóm có thể xấu đi dù công ty không làm gì sai.

Nhãn của mô hình là **excess return so với thị trường**, nên lời giải thích bắt buộc phải nói được cổ phiếu đứng ở đâu so với thị trường và so với ngành. Trước khi bổ sung, chỉ 71,3% mẫu có ít nhất một ý "xung quanh" đủ nổi bật để đưa vào lời giải thích.

## 2. Bốn lớp "xung quanh" đã xây

| Lớp | Câu hỏi chuyên gia đặt ra | Dữ kiện (module) | Ví dụ câu |
|---|---|---|---|
| **1. Vĩ mô và thế giới** | Môi trường tiền tệ, tỷ giá, hàng hoá, thị trường quốc tế đang thế nào? | Tỷ giá USD/VND, DXY, Brent, S&P 500, giá xăng trong nước, **lãi suất điều hành NHNN** (`v7_feat_market`, bảng `finstar_gt.sbv_policy_rate_events`) | "NHNN vừa tăng lãi suất tái cấp vốn lên 6,0% (hiệu lực 25/10/2022), chính sách tiền tệ thắt chặt…" |
| **2. Thị trường chung** | Thị trường đang tăng hay giảm, mạnh hay yếu trên diện rộng? | VN-Index 5/20 phiên, sụt giảm từ đỉnh 1 năm (`v7_feat_market`); **độ rộng**: số mã trên MA20, số mã có lợi suất dương (`v7_feat_sector`) | "Chỉ 6/48 mã nằm trên MA20, thị trường suy yếu trên diện rộng" |
| **3. Ngành** | Ngành của cổ phiếu đang được hay bị dòng tiền? Cổ phiếu đứng thứ mấy trong ngành? | Sức mạnh ngành và thứ hạng giữa 7 nhóm ngành; thứ hạng của cổ phiếu trong ngành theo lợi suất 20 phiên **và** theo tăng trưởng LNST (`v7_feat_sector`); so với trung vị ngành (`v7_feat_market`) | "Nhóm bất động sản giảm 38,2% trong 20 phiên, yếu nhất trong 7 nhóm ngành"; "Tăng trưởng LNST đứng thứ 10/10 trong nhóm bất động sản" |
| **4. Doanh nghiệp cùng ngành** | Có chuyện gì với các công ty cùng ngành có thể lan sang cổ phiếu này? | Số doanh nghiệp cùng ngành có tin trong 5 phiên; doanh nghiệp cùng ngành có tin tiêu cực hoặc pháp lý (`v7_feat_sector`) | "Doanh nghiệp cùng ngành KBC vừa có thông tin tiêu cực" |

Lớp "xung quanh" cũng có **trí nhớ**:

- **Thị trường:** "Lần gần nhất VN-Index giảm sâu tương tự là 03/2020, cổ phiếu kém thị trường 13,4 điểm %".
- **Ngành:** "Trong đợt nhóm ngân hàng giảm sâu 10/2022, cổ phiếu giảm ít hơn trung vị ngành 9,8 điểm %".

Nhờ vậy lời giải thích nói được không chỉ "bối cảnh hiện tại" mà cả "cổ phiếu thường phản ứng thế nào trong bối cảnh như vậy".

## 3. Cách phân ngành

48 mã được chia thành **7 nhóm ngành hiệu lực**, đếm theo số mã, không theo số báo cáo. Ngành nào dưới 4 mã thì gộp vào nhóm lớn:

| Nhóm | Số mã | Mã |
|---|---|---|
| Ngân hàng | 12 | ACB, BID, CTG, HDB, LPB, MBB, SHB, STB, TCB, VCB, VIB, VPB |
| Bất động sản | 10 | CII, DXG, ITA, KBC, KDH, NVL, PDR, VHM, VIC, VRE |
| Hàng tiêu dùng | 5 | HAG, MSN, SAB, SBT, VNM |
| Công nghệ, bán lẻ | 4 | FPT, FRT, MWG, PNJ |
| Dầu khí | 4 | GAS, PLX, POW, PVD |
| Tài chính khác | 4 | (chứng khoán, bảo hiểm) |
| Phi tài chính khác | 9 | (gộp nhiều ngành nhỏ) |

Nguồn phân ngành: `esg.esg_canonical_raw_v32` (cột `sector`, `sector_group`).

## 4. Bảo đảm không nhìn tương lai

- Mọi phép so sánh "so với ngành", "so với thị trường", "thứ hạng" chỉ dùng dữ liệu **cùng ngày t hoặc trước đó**.
- Thứ hạng LNST trong ngành chỉ dùng BCTC **đã công bố trước 14:45 ngày t** của từng doanh nghiệp.
- Tin của doanh nghiệp cùng ngành chỉ tính các bài thuộc phiên ≤ t (đăng trước 14:15).
- Trí nhớ ngành và thị trường chỉ dùng các đợt giảm **đã kết thúc trước t**.
- Một lỗi thật đã gặp và đã chặn: bảng ngành có một dòng cho mỗi *báo cáo*, kể cả báo cáo công bố sau t, nên khi ghép vào dữ liệu ngày thì nhân bản các dòng. Cả hai module giờ chỉ giữ một dòng mỗi mã, và có test kiểm tra số dòng không đổi sau khi ghép.
- Đã kiểm bằng phép "cắt dữ liệu tại t" (30 mẫu) trong test của từng module, và phép "làm hỏng dữ liệu sau t" trong kiểm toán độc lập (`reports/A2_V7_LEAK_AUDIT.md`).

## 5. Cách các dữ kiện này đi vào ground truth

1. **Tầng 1:** hai đoạn thuyết minh riêng, `gt_market_vi` ("Thị trường, vĩ mô và dòng tiền") và `gt_sector_vi` ("Ngành và mặt bằng thị trường"). Mỗi dữ kiện kèm câu diễn giải theo quy tắc, ví dụ "nhóm ngành đang bị dòng tiền rời bỏ" hay "tin xấu của doanh nghiệp cùng ngành có thể ảnh hưởng tới tâm lý với cả nhóm".
2. **Bộ chọn dữ kiện** (`scripts/08_selector.py`) bắt buộc lời giải thích cuối có ít nhất một ý từ góc nhìn **xung quanh**, nếu có ý đủ nổi bật, bên cạnh hai góc *hiện tại* và *quá khứ*.

| Chỉ số | Trước khi có module ngành | Sau |
|---|---|---|
| Mẫu có góc nhìn "xung quanh" trong lời giải thích | 71,3% | **98,9%** |
| Mẫu có đủ 3 góc nhìn (hiện tại, quá khứ, xung quanh) | 70,5% | **97,0%** |
| Tỷ lệ ý "+" được chọn theo nhãn UP / FLAT / DOWN | 60 / 59,5 / 59% | 57,7 / 56,8 / 56,9%: **không thiên theo nhãn** |

## 6. Ba lỗi tìm ra khi đọc ví dụ (17/10, đã sửa)

| Lỗi | Ví dụ | Sửa |
|---|---|---|
| Trí nhớ ngành đo **phần hồi phục** thay vì cú giảm (đo từ ngày chạm ngưỡng −15% đến hết đợt) | PNJ 07/2026 giảm khoảng 48% so với trung vị ngành khoảng 13%, nhưng bị ghi "giảm *ít hơn* trung vị ngành" | Đo từ đầu cửa sổ 20 phiên dẫn tới ngưỡng cho tới **đáy**: giờ "giảm nhiều hơn trung vị ngành 32,2 điểm %" |
| `macro_daily` lưu **log-return** nhưng module đọc như % thường | Brent 20/03/2020 ghi "giảm 77,4%" (thực tế −52%); VN-Index "−30,4%" (thực tế −26,2%); phép "cổ phiếu so với VN-Index" bị lệch | Đổi `exp(x) − 1` ngay khi đọc; đã kiểm bằng cột `*_level`: mọi cột `*_ret*` đều là log |
| Quý I/2020 (Covid) **không có dữ kiện thị trường**, vì mức nổi bật cần 60 phiên lịch sử mà dữ liệu bắt đầu 02/01/2020 | VCB 23/03/2020 không nhắc VN-Index sập | Khi chưa đủ lịch sử, dùng độ lệch chuẩn tiên nghiệm cố định (không ước lượng từ dữ liệu sau này): mẫu 01–04/2020 có dữ kiện VN-Index tăng từ 20% lên 77% |

## 6b. Hạn chế

- Chỉ có 48 mã. Ngân hàng (12) và bất động sản (10) đủ để so sánh trong ngành; các nhóm 4–5 mã thì thứ hạng thô hơn ("đứng thứ 2/4"). Nhóm "phi tài chính khác" gồm nhiều ngành khác nhau nên so sánh trong nhóm ít ý nghĩa.
- "VN-Index" trong các phép so sánh của module ngành là trung vị 48 mã (cùng định nghĩa với nhãn), không phải chỉ số VN-Index chính thức.
- Tin "doanh nghiệp cùng ngành" chỉ gồm 48 mã trong phạm vi dữ liệu, không gồm các công ty ngoài danh sách.
- Lãi suất điều hành chỉ gồm tái cấp vốn và tái chiết khấu. Từ 19/06/2023 đến ít nhất 07/10/2026 không đổi.

## 7. Ví dụ

<!-- VI_DU_START -->

### VCB, phiên 23/03/2020: đáy thị trường mùa Covid

*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): UP, excess +11.37 điểm %*

> Thị trường, vĩ mô và dòng tiền: Chỉ số SPX giảm 15,0% trong 5 phiên, tâm lý thị trường toàn cầu kém tích cực. Giá dầu Brent giảm 53,9% trong 20 phiên, biến động giá dầu ảnh hưởng tới chi phí đầu vào và nhóm cổ phiếu năng lượng. VN-Index 20 phiên -26,2%, thị trường chung đang trong nhịp điều chỉnh.
>
> Ngành và mặt bằng thị trường: Đứng thứ 12/12 trong nhóm ngân hàng về lợi suất 20 phiên, cổ phiếu thuộc nhóm yếu nhất trong ngành. 3 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành.

**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** Chỉ số SPX giảm 15,0% trong 5 phiên; Giá dầu Brent giảm 53,9% trong 20 phiên; Đứng thứ 12/12 trong nhóm ngân hàng về lợi suất 20 phiên.

### NVL, phiên 15/11/2022: khủng hoảng trái phiếu bất động sản

*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): DOWN, excess -37.62 điểm %*

> Thị trường, vĩ mô và dòng tiền: Khối ngoại mua ròng 5 phiên +101,6% giá trị khớp lệnh, khối ngoại đang ủng hộ cổ phiếu. Lợi suất 20 phiên thấp hơn VN-Index 37,5 điểm %, cổ phiếu yếu hơn mặt bằng chung. VN-Index cách đỉnh 252 phiên -40,3%, thị trường chung đang trong giai đoạn suy giảm. Chỉ số DXY giảm 4,8% trong 20 phiên, đồng USD suy yếu, giảm áp lực lên tỷ giá trong nước.
>
> Ngành và mặt bằng thị trường: Nhóm bất động sản giảm 38,2% trong 20 phiên, yếu nhất trong 7 nhóm ngành, nhóm ngành đang bị dòng tiền rời bỏ. Trong đợt nhóm bất động sản giảm sâu 05/2022, cổ phiếu giảm ít hơn trung vị ngành 10,7 điểm %, khi ngành khủng hoảng trước đây, cổ phiếu chống chịu tốt hơn doanh nghiệp cùng ngành. 5 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành. Đứng thứ 9/10 trong nhóm bất động sản về lợi suất 20 phiên, cổ phiếu thuộc nhóm yếu nhất trong ngành.

**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** Nhóm bất động sản giảm 38,2% trong 20 phiên, yếu nhất trong 7 nhóm ngành; Trong đợt nhóm bất động sản giảm sâu 05/2022, cổ phiếu giảm ít hơn trung vị ngành 10,7 điểm %.

### KDH, phiên 07/10/2022: doanh nghiệp cùng ngành dính tin pháp lý

*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): UP, excess +3.32 điểm %*

> Thị trường, vĩ mô và dòng tiền: Tỷ giá USD/VND tăng 0,7% trong 20 phiên, áp lực tỷ giá tăng, bất lợi cho dòng vốn ngoại. VN-Index cách đỉnh 252 phiên -32,2%, thị trường chung đang trong giai đoạn suy giảm. Lợi suất 20 phiên thấp hơn trung vị ngành 14,2 điểm %, cổ phiếu tụt lại trong nhóm ngành. VN-Index 5 phiên -8,5%, tâm lý chung của thị trường đang tiêu cực.
>
> Ngành và mặt bằng thị trường: Nhóm bất động sản vượt trội trung vị thị trường 8,6 điểm % trong 20 phiên, ngành đang dẫn dắt thị trường. Chỉ 0/48 mã có lợi suất 20 phiên dương, áp lực điều chỉnh diện rộng, phần lớn cổ phiếu đang giảm giá, môi trường chung bất lợi. Doanh nghiệp cùng ngành ITA vừa có tin pháp lý tiêu cực, rủi ro pháp lý trong ngành có thể lan sang tâm lý với các doanh nghiệp cùng nhóm. Trong đợt nhóm bất động sản giảm sâu 05/2022, cổ phiếu giảm ít hơn trung vị ngành 0,9 điểm %, khi ngành khủng hoảng trước đây, cổ phiếu chống chịu tốt hơn doanh nghiệp cùng ngành.

**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** Nhóm bất động sản vượt trội trung vị thị trường 8,6 điểm % trong 20 phiên; Chỉ 0/48 mã có lợi suất 20 phiên dương, áp lực điều chỉnh diện rộng; Tỷ giá USD/VND tăng 0,7% trong 20 phiên.

### ACB, phiên 14/01/2025: ngân hàng, thị trường suy yếu diện rộng

*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): FLAT, excess -0.25 điểm %*

> Thị trường, vĩ mô và dòng tiền: Room khối ngoại còn lại ở mức 0,0%, room ngoại gần cạn, hạn chế khả năng mua thêm của khối ngoại. Chỉ số DXY tăng 2,8% trong 20 phiên, đồng USD mạnh lên, gia tăng áp lực tỷ giá. Lãi suất tái cấp vốn giữ nguyên 396 phiên kể từ lần giảm gần nhất (06/2023), môi trường lãi suất điều hành ổn định trong thời gian dài.
>
> Ngành và mặt bằng thị trường: 7 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành. Nhóm ngân hàng giảm 0,5% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, vị thế của nhóm ngành so với các nhóm khác là bối cảnh quan trọng. Chỉ 8/48 mã nằm trên MA20, thị trường suy yếu trên diện rộng, đà suy yếu lan rộng trên toàn thị trường. Tăng trưởng LNST đứng thứ 10/12 trong nhóm ngân hàng, kết quả kinh doanh kém hơn phần lớn doanh nghiệp cùng ngành.

**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** 7 doanh nghiệp cùng ngành có tin trong 5 phiên; Nhóm ngân hàng giảm 0,5% trong 20 phiên, mạnh nhất trong 7 nhóm ngành.

### VIC, phiên 12/03/2025: ngành bất động sản dẫn dắt dòng tiền

*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): UP, excess +8.70 điểm %*

> Thị trường, vĩ mô và dòng tiền: Chỉ số DXY giảm 4,5% trong 20 phiên, đồng USD suy yếu, giảm áp lực lên tỷ giá trong nước. Lợi suất 20 phiên cao hơn VN-Index 15,2 điểm %, cổ phiếu mạnh hơn mặt bằng chung. Chỉ số SPX giảm 3,6% trong 5 phiên, tâm lý thị trường toàn cầu kém tích cực. Lợi suất 20 phiên cao hơn trung vị ngành 9,0 điểm %, cổ phiếu nổi trội trong nhóm ngành.
>
> Ngành và mặt bằng thị trường: 7 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành. Tăng trưởng LNST đứng thứ 10/10 trong nhóm bất động sản, kết quả kinh doanh kém hơn phần lớn doanh nghiệp cùng ngành. Nhóm bất động sản tăng 11,6% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, dòng tiền đang ưu tiên nhóm ngành này. Đứng thứ 2/10 trong nhóm bất động sản về lợi suất 20 phiên, cổ phiếu thuộc nhóm dẫn đầu trong ngành.

**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** 7 doanh nghiệp cùng ngành có tin trong 5 phiên; Chỉ số DXY giảm 4,5% trong 20 phiên; Tăng trưởng LNST đứng thứ 10/10 trong nhóm bất động sản.

### PNJ, phiên 15/09/2026: sau bê bối của chính doanh nghiệp

*Thực tế 5 phiên sau (chỉ để đối chiếu, model không thấy): DOWN, excess -4.07 điểm %*

> Thị trường, vĩ mô và dòng tiền: Tỷ lệ sở hữu nước ngoài tăng 1,57 điểm % trong 20 phiên, nhà đầu tư nước ngoài đang gia tăng tỷ trọng nắm giữ. Giá xăng dầu trong nước kỳ điều hành gần nhất tăng 5,4%, chi phí nhiên liệu tăng, gây áp lực lên lạm phát và chi phí doanh nghiệp. Khối ngoại mua ròng 5 phiên +18,4% giá trị khớp lệnh, khối ngoại đang ủng hộ cổ phiếu. Giá dầu Brent tăng 19,4% trong 20 phiên, biến động giá dầu ảnh hưởng tới chi phí đầu vào và nhóm cổ phiếu năng lượng.
>
> Ngành và mặt bằng thị trường: Đứng thứ 1/4 trong nhóm công nghệ - bán lẻ về lợi suất 20 phiên, cổ phiếu thuộc nhóm dẫn đầu trong ngành. 3 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành. Trong đợt nhóm công nghệ - bán lẻ giảm sâu 07/2026, cổ phiếu giảm nhiều hơn trung vị ngành 32,2 điểm %, khi ngành khủng hoảng trước đây, cổ phiếu chịu thiệt hại nặng hơn doanh nghiệp cùng ngành.

**Bộ chọn giữ lại cho lời giải thích cuối (góc xung quanh):** Đứng thứ 1/4 trong nhóm công nghệ - bán lẻ về lợi suất 20 phiên.

<!-- VI_DU_END -->
