::: {custom-style="ReportTitle"}
FinSTAR: Thu thập, làm sạch và tích hợp dữ liệu đa nguồn theo đúng thời điểm cho dự báo cổ phiếu Việt Nam
:::

::: {custom-style="ReportSub"}
Báo cáo Giai đoạn 2: Tìm và xử lý dữ liệu
:::

::: {custom-style="ReportAuthor"}
Nhóm đồ án FinSTAR, chuyên ngành Trí tuệ nhân tạo, Trường Đại học FPT. Số liệu chốt ngày 31/10/2026.
:::

::: {custom-style="AbstractHead"}
Tóm tắt
:::

::: {custom-style="AbstractBody"}
Báo cáo mô tả toàn bộ quá trình tìm, làm sạch và tích hợp dữ liệu cho FinSTAR, hệ thống dự báo 48 cổ phiếu Việt Nam so với thị trường trong 5 phiên tới, kèm lời giải thích tiếng Việt. Ràng buộc trung tâm là point-in-time: mọi thông tin chỉ được dùng nếu đã có trước 14:45 của phiên dự báo. Năm nguồn được xử lý độc lập. Giá OHLCV hợp nhất từng ô từ hai nhà cung cấp, ra 81.744 dòng và 1.703 phiên. Vĩ mô gồm 14 chuỗi, 22.926 quan sát, gắn ngày khả dụng cho từng dòng. BCTC gồm 1.215 PDF và 1.226 kỳ; số đọc bằng OCR chỉ khớp Vietcap 67,4% nên số liệu chính được lấy từ API, còn OCR dùng để đối chiếu. BCTN gồm 283 báo cáo, 267 báo cáo xác minh được ngày công bố. Tin tức đi từ 61.173 bài xuống 20.904 bài dùng được qua lọc tất định, trích xuất bằng LLM và gom cụm bằng embedding. Các nguồn hội tụ về một bảng huấn luyện 79.676 mẫu, 127 cột, qua 12 phiên bản ground truth chính, 2 hệ nhãn và 9 gói dữ liệu. Kết quả chính của giai đoạn này gồm ba điểm. Thứ nhất, kho dữ liệu có truy vết, có ngày khả dụng và có kiểm thử cắt cụt. Thứ hai, không có đặc trưng số BCTC nào trong 22 ứng viên qua được cổng thống kê, và số ESG không giúp dự báo, nên hai nguồn này chỉ phục vụ giải thích. Thứ ba, nhiều tuyên bố tuyệt đối trong tài liệu cũ không đứng vững khi kiểm lại. Báo cáo ghi rõ các lỗi đã sửa, các lỗi còn mở, và các vấn đề thời điểm mới phát hiện khi tổng hợp.
:::

::: {custom-style="AbstractBody"}
**Từ khóa:** dữ liệu tài chính; point-in-time; rò rỉ dữ liệu; hợp nhất nguồn; OCR; BCTC; ESG; tin tức tiếng Việt; ground truth; thị trường chứng khoán Việt Nam.
:::

# 1. Giới thiệu

Trong dự báo lợi suất, tín hiệu thật rất nhỏ, nên một lỗi dữ liệu nhỏ cũng đủ tạo ra kết quả đẹp giả [1]. Hai kiểu lỗi nguy hiểm nhất là dùng thông tin chưa công bố tại thời điểm dự báo và chọn mẫu theo kết quả [2, 3]. Với dữ liệu văn bản, thêm một rủi ro nữa là mô hình ngôn ngữ tạo ra số liệu không có trong nguồn. Vì vậy, chất lượng dữ liệu của FinSTAR được xem là một kết quả nghiên cứu, không chỉ là bước chuẩn bị.

FinSTAR dự báo mỗi phiên, cho mỗi mã, liệu mã đó mạnh hơn, yếu hơn hay ngang thị trường trong 5 phiên tới, rồi viết lời giải thích. Báo cáo Giai đoạn 3 đã trình bày mô hình và kết quả. Báo cáo này đi sâu vào phần dữ liệu. Nguyên tắc xuyên suốt là point-in-time: một giá trị chỉ được dùng cho phiên $t$ nếu nó đã tồn tại và đã công bố trước 14:45 của phiên $t$. Các nghiên cứu kết hợp giá với văn bản [11, 12] thường ít mô tả chi tiết bước này, trong khi đây lại là phần dễ sai nhất trên dữ liệu Việt Nam, nơi nhiều báo cáo là ảnh scan và ngày công bố không có sẵn.

Báo cáo trả lời ba câu hỏi dữ liệu:

- **D1 (độ tin cậy).** Mỗi nguồn đúng đến mức nào, và phép kiểm nào thực sự chứng minh được điều đó?
- **D2 (thời điểm).** Có xác định được lúc nào mỗi giá trị trở nên khả dụng không, và phần nào của dữ liệu còn vi phạm?
- **D3 (vai trò).** Nguồn nào mang tín hiệu cho dự báo, nguồn nào chỉ có ích cho giải thích?

Đóng góp gồm bốn điểm: một quy trình hợp nhất giá hai nguồn ở mức từng ô, giữ dấu vết nguồn; một phương pháp xác định ngày công bố cho BCTC và BCTN khi nhà cung cấp không ghi ngày này; một pipeline văn bản tiếng Việt lọc trước, trích xuất sau, có đo sai số trên mẫu chấm mù; và một bộ ground truth có bộ kiểm tự động. Báo cáo cũng ghi lại những kết quả âm tính và những con số cũ đã phải đính chính.

Mục 2 mô tả vũ trụ, thời điểm dự báo và kiến trúc lưu trữ. Mục 3 đến 7 trình bày từng nguồn theo cùng một khung: nguồn gốc, các bước xử lý, vấn đề gặp phải, kiểm chất lượng, đặc trưng sinh ra, hạn chế và phần đi vào mô hình. Mục 8 tích hợp thành ground truth. Mục 9 tổng hợp chống rò rỉ. Mục 10 đánh giá chất lượng. Mục 11 thảo luận, mục 12 nêu hạn chế và mục 13 kết luận.

# 2. Vũ trụ, thời điểm dự báo và kiến trúc lưu trữ

## 2.1. Vũ trụ 48 mã

Danh sách nghiên cứu gồm 48 mã thuộc 10 nhóm (Bảng 1). Theo sàn hiện tại, 47 mã ở HOSE và ITA ở UPCoM, nên "48 mã HOSE" chỉ đúng với danh sách nghiên cứu. ITA không giao dịch từ 26/09/2024, nên từ tập val trở đi chỉ còn 47 mã. Nhóm cuối gồm các mã từng thuộc nhóm vốn hóa lớn rồi sa sút, được giữ lại để giảm thiên lệch sống sót. Tuy vậy, danh sách không có mã đã hủy niêm yết, nên thiên lệch chọn mẫu mới được giảm một phần và chưa được kiểm chứng.

: Bảng 1. Vũ trụ nghiên cứu.

| Nhóm | Số mã | Mã |
|:-----|:-|:----------------|
| Ngân hàng | 12 | VCB, BID, CTG, TCB, MBB, ACB, VPB, HDB, STB, VIB, SHB, LPB |
| Bất động sản và xây dựng | 7 | VHM, VIC, VRE, KDH, PDR, DXG, KBC |
| Thép và vật liệu cơ bản | 3 | HPG, HSG, NKG |
| Công nghệ và bán lẻ | 4 | FPT, MWG, FRT, PNJ |
| Hàng tiêu dùng và thực phẩm | 3 | VNM, MSN, SAB |
| Năng lượng và dầu khí | 4 | GAS, PLX, POW, PVD |
| Hóa chất và phân bón | 3 | DGC, DCM, DPM |
| Vận tải biển và hàng không | 3 | GMD, HAH, VJC |
| Chứng khoán | 3 | SSI, VND, VCI |
| Nhóm giảm thiên lệch sống sót | 6 | NVL, HAG, BVH, SBT, CII, ITA |

Dữ liệu dùng bốn cách chia ngành cho bốn mục đích: 10 nhóm mô tả, 8 nhóm theo ICB cho phân tích phản ứng ngành, 7 nhóm cho đầu vào mô hình và các nhóm so sánh của ground truth. Báo cáo dùng 10 nhóm khi mô tả và nói rõ khi dùng cách khác.

## 2.2. Thời điểm dự báo và các khung dữ liệu

Thời điểm dự báo là 14:45 của phiên $t$. Tin được cắt sớm hơn, lúc 14:15, để chừa 30 phút xử lý. Giá đóng cửa phiên $t$ được coi là biết lúc 14:45, đây là một giả định có chủ đích và được bàn ở mục 12. Hình 1 tóm tắt quy tắc thời điểm của từng loại dữ liệu, kể cả hai chỗ vi phạm đã được phát hiện.

![Hình 1. Quy tắc thời điểm quanh mốc 14:45 của phiên $t$. Trục thời gian không theo tỷ lệ.](fig/p2_pit.png){width=16.5cm}

Pipeline giá chạy lại mỗi ngày nên số liệu trôi theo thời gian. Để không trộn số, báo cáo tách các khung ở Bảng 2 và mỗi con số chỉ thuộc một khung. Các số chỉ có trong tài liệu nội bộ, chưa đối chiếu lại với dữ liệu, được ghi là "theo tài liệu dự án".

: Bảng 2. Các khung dữ liệu dùng trong báo cáo.

| Khung | Dữ liệu đến | Quy mô | Dùng cho |
|:-----|:---|:--------|:-------|
| Kho đang chạy, ảnh chụp 30/10/2026 | 30/10/2026 | 81.744 dòng giá, 1.703 phiên, 48 mã | Mô tả nguồn giá và vĩ mô |
| Mẫu của pipeline giá | Nhãn đến 23/10/2026 | 76.565 mẫu, từ 04/05/2020, cần 60 phiên trước và 5 phiên sau | Kiểm thử nội bộ, đo giá trị macro |
| Bảng huấn luyện đóng băng | 16/09/2026 | 79.676 dòng, 127 cột, 1.671 ngày, từ 02/01/2020 | Mọi số về mô hình |
| Chẩn đoán đầu tháng 10 | 05/10/2026 | 80.211 cặp dòng hai nguồn | Riêng phép chẩn đoán khối lượng |

Khung bảng huấn luyện bắt đầu từ 02/01/2020 vì do module BCTC và ground truth đóng khung, còn pipeline giá yêu cầu đủ lịch sử nên bắt đầu muộn hơn. Hai khung này khác nhau thật, không phải lỗi. Chúng cũng dùng hai hệ chia tập riêng, nên không được so trực tiếp.

## 2.3. Kiến trúc lưu trữ

Toàn bộ dữ liệu nằm trong một cơ sở dữ liệu PostgreSQL 15 có phần mở rộng vector, dung lượng 8,66 GB, gồm 7 schema, 57 bảng và 3 view (Bảng 3). Trong đó 5 schema là dữ liệu nghiên cứu, 1 schema chứa các bảng cũ không còn ghi mới, và 1 schema phục vụ kiểm chứng thời gian thực. Hình 2 cho thấy luồng dữ liệu từ nguồn ngoài tới mô hình. BCTC và tin tức có phần lớn dữ liệu gốc ở ngoài DB dưới dạng PDF và file có ghi hash, nên DB không chứa số BCTC thô.

![Hình 2. Luồng dữ liệu từ nguồn ngoài qua kho tới hai head.](fig/p2_arch.png){width=16.5cm}

: Bảng 3. Các schema trong kho dữ liệu.

| Schema theo vai trò | Bảng | View | Dung lượng | Nội dung chính | Trạng thái |
|:-------|:-|:-|:--|:---------|:----|
| Ground truth và huấn luyện | 8 | 0 | 7,15 GB | Các bản ground truth, bảng train, lãi suất điều hành | Đóng băng, mẫu đến 16/09/2026 |
| Tin tức | 14 | 2 | 758,9 MB | Bài báo, embedding, độ chú ý truyền thông | Bản V2.4 chốt 21/10; luồng mới tách riêng |
| BCTC | 2 | 0 | 352,0 MB | Bảng mẫu gắn kỳ BCTC đang hiệu lực | Đóng băng |
| Giá, đặc trưng, vĩ mô | 9 | 0 | 73,1 MB | Giá, đặc trưng, nhãn pipeline, chuỗi vĩ mô | Nạp lại mỗi ngày làm việc |
| BCTN và ESG | 9 | 0 | 52,2 MB | Sổ báo cáo, đặc trưng, câu bằng chứng | Đóng băng |
| Bảng cũ | 8 | 0 | 87,0 MB | Nguồn cũ, phạm vi mã rộng hơn | Không ghi mới |
| Kiểm chứng thời gian thực | 7 | 1 | 1,1 MB | Dự báo niêm phong, kết quả, điểm | Từ phiên 22/10/2026 |

Việc dựng bảng huấn luyện được khóa bằng hash, không đọc từ bảng sống. Lý do là bảng giá được xóa và nạp lại mỗi ngày, và ngày 17/10 đã có một sự cố xóa schema phải khôi phục từ bản chụp. Bảng huấn luyện mới nhất trong DB là bản v4.1. Bản chính thức v4.4 hiện nằm ở dạng file có kiểm hash, chưa nạp DB.

: Bảng 4. Lịch cập nhật, giờ Việt Nam.

| Lịch | Việc | Ghi DB |
|:-----|:--------|:----|
| 18:00 và 20:00, thứ Hai đến thứ Sáu | Giá và vĩ mô: 11 bước từ tải, đối chiếu, đặc trưng tới nạp và kiểm DB. Lần 20:00 tự bỏ qua nếu 18:00 đã xong | Có |
| 06, 09, 12, 15, 18, 21 giờ hằng ngày | Thu thập tin | Không, ghi ra file |
| 21:30 hằng ngày | Thu thập BCTC | Không, ghi ra file |
| 02:00 Chủ nhật | Thu thập BCTN | Không, ghi ra file |
| 14:46, thứ Hai đến thứ Sáu | Chụp nến 1 phút | Không, ghi ra file |
| Mỗi 4 giờ | Sao lưu toàn DB | Không |
| 07:30, thứ Hai đến thứ Sáu | Niêm phong và chấm kiểm chứng thời gian thực | Có |

Trong pipeline giá hằng ngày, chỉ hai bước làm mới tỷ giá ngân hàng và giá xăng là không bắt buộc. Bước bắt buộc lỗi thì dừng, không xuất dữ liệu nửa vời, và đầu ra được ghi qua thư mục tạm rồi đổi tên nguyên tử. Thực tế có hai lần lỗi lúc 18:00 (27/10 và 29/10), cả hai đều chạy lại thành công lúc 20:00.

# 3. Giá OHLCV

## 3.1. Nguồn gốc

Dữ liệu ngày lấy từ hai nhà cung cấp từ 01/01/2020: Vietcap là nguồn chính, có giá gốc, giá điều chỉnh, sổ lệnh, khối ngoại và số cổ phiếu lưu hành; SSI iBoard dùng để đối chiếu. Lý do dùng hai nguồn là dữ liệu miễn phí có thể sai âm thầm và một nguồn không tự phát hiện được lỗi của mình. Trình tải kiểm số dòng theo tổng do API trả về, thử lại tối đa 6 lần với lỗi mạng, và dừng ngay khi gặp 403 hoặc 429. Phiên trong ngày chỉ được coi là đã chốt sau 17:00 để không lưu số tạm.

## 3.2. Hợp nhất từng ô

Hai nguồn được ghép theo (mã, ngày) rồi chọn giá trị theo từng ô, không chọn cả dòng. Thứ tự luật với giá OHLC như sau: hai nguồn khớp thì giữ; nếu lệch thì chọn nguồn hợp lệ về quan hệ thấp, mở, đóng, cao; nếu cả hai hợp lệ thì ưu tiên nguồn có giá đóng cửa bằng giá tham chiếu của phiên sau; nếu vẫn hòa thì lấy SSI khi khối lượng SSI lớn hơn trên 5%. Luật 5% chỉ chạy khi giá hai nguồn lệch, không áp cho mọi dòng. Mỗi dòng giữ cột nguồn và các cờ, nên có thể truy ngược (Bảng 5).

: Bảng 5. Kết quả hợp nhất, ảnh chụp 30/10/2026.

| Chỉ tiêu | Giá trị |
|:---------|:---------|
| Dòng Vietcap / SSI / chung | 81.652 / 81.151 / 81.104 |
| Chỉ có ở Vietcap / chỉ có ở SSI | 548 / 47 |
| Nguồn OHLCV cuối: cả hai / Vietcap / SSI / không có | 79.729 / 1.921 / 49 / 45 |
| Dòng chèn cho đủ lịch phiên | 45 |
| Giá lệch hai nguồn | 1.375 dòng, chỉ ở 2020 và 2021 |
| Giá tham chiếu sửa bằng trung điểm trần, sàn | 7 dòng |
| Trần, sàn tính lại | 49 dòng |
| Khối ngoại lệch hai nguồn | 341 dòng; 2.879 dòng khối ngoại bằng 0 đã xác nhận |
| Phiên không giao dịch | 559 dòng, trong đó ITA 522 |
| Sổ lệnh lỗi | 173 dòng |

Hình 3a cho thấy các trường giá khớp rất cao, nhưng khối lượng chỉ khớp 38,2% và giá trị khớp 29,8%. Chẩn đoán trên 80.211 cặp dòng (Hình 3b) cho thấy tỷ lệ khớp gãy đúng tại năm 2023: 97,46% năm 2021, 69,15% năm 2022, 0,03% năm 2023. Trung vị tỷ lệ SSI trên Vietcap là 0,9997, chênh tuyệt đối trung vị 2.525 cổ phiếu, chỉ 1,15% độ chênh chia hết cho 100. Mẫu này gợi ý Vietcap có phần lô lẻ mà SSI không có từ 2023, nhưng đây là suy luận, chưa có xác nhận của nhà cung cấp. Nhóm giữ khối lượng Vietcap và coi có thể có điểm gãy nhỏ ở các đặc trưng thanh khoản.

![Hình 3. Mức khớp giữa Vietcap và SSI. (a) Theo trường, ảnh chụp 30/10/2026. (b) Khối lượng theo năm, phép chẩn đoán đầu tháng 10/2026. KL là khối lượng, GT là giá trị.](fig/p2_ohlcv.png){width=16cm}

## 3.3. Giá điều chỉnh theo thời điểm

Giá điều chỉnh của nhà cung cấp neo ở phiên cuối, nên mức giá chứa yếu tố hậu nghiệm. Khi có cổ tức mới, toàn bộ quá khứ đổi theo. Log tỷ lệ giữa giá điều chỉnh và giá thô nhảy bậc đúng ngày giao dịch không hưởng quyền; phần "biết trước" này có IC theo ngày −0,058 trên train nhưng 0,000 trên val (theo tài liệu dự án), tức là mô hình học được một thứ không tồn tại ngoài mẫu. Vì vậy nhóm tự dựng giá theo thời điểm:

$$ A_{i,t} = \exp\sum_{s \le t} \ln(1 + \mathrm{ret}_{i,s}), \qquad \mathrm{ret}_{i,t} = \frac{\mathrm{close}_{i,t}}{\mathrm{ref}_{i,t}} - 1. \qquad (1) $$

Giá tham chiếu của sàn đã phản ánh cổ tức và chia tách ngày không hưởng quyền, nên công thức (1) giữ được lợi suất thật qua sự kiện doanh nghiệp mà không cần bảng sự kiện riêng. Chuỗi neo bằng 1 ở phiên đầu, nên giá trị tại $t$ không phụ thuộc dữ liệu sau $t$, và phép kiểm cắt dữ liệu tại $t$ mới có ý nghĩa thật. Có 80.770 dòng dùng công thức này, 415 dòng UPCoM và ngày chuyển sàn dùng lợi suất của nhà cung cấp, 559 dòng không giao dịch. Mọi đặc trưng chỉ dùng tỷ lệ của $A$, không dùng mức.

## 3.4. Vấn đề gặp và cách giải

- **Trần, sàn hỏng.** Ngày 12/04/2021, trần, sàn sai ở cả 48 mã trên cả hai nguồn. Khi trên 20% số mã hỏng thì cả ngày bị coi là hỏng và trần, sàn được tính lại từ giá tham chiếu theo biên độ và bước giá.
- **Giá tham chiếu chưa trừ cổ tức tiền.** 7 dòng được sửa bằng trung điểm trần, sàn, ví dụ DCM ngày 05/07/2022 từ 32.000 xuống 30.200.
- **Phiên không giao dịch.** Dòng được giữ cho đủ lưới nhưng giá chuyển thành thiếu. Mọi mẫu có cửa sổ chạm phiên này, từ 59 phiên trước tới 5 phiên sau, đều bị loại. Mã thiếu phiên gần nhất được coi là lỗi tải, không tự biến thành không giao dịch, trừ mã đã khai báo ngừng.
- **Sổ lệnh lỗi.** 173 dòng bị đặt thiếu cả 4 cột sổ lệnh, gồm 102 dòng có giá trị không dương hoặc thiếu, 126 dòng khối lượng đặt nhỏ hơn khối lượng khớp, 47 dòng ngày 01/10/2026 khi hai nguồn lệch (các lý do chồng nhau).
- **Nhà cung cấp sửa số sau ngày giao dịch.** Sổ ghi thay đổi có 14.748 dòng, toàn bộ từ SSI, trong đó mỗi trường thống kê đặt lệnh 3.601 dòng. Không có dòng nào sửa giá. Điều này ủng hộ quyết định không dùng số sổ lệnh cùng ngày (mục 9).

## 3.5. Kiểm chất lượng

Pipeline có các kiểm tra sau. Thứ nhất, phép cắt cụt: lấy 200 mẫu ngẫu nhiên, cắt đầu vào tại ngày $t$, tính lại 21 đặc trưng, 4 mặt nạ, 12 cột giải trình và cửa sổ, sai số cho phép $10^{-9}$, kết quả 0 sai lệch. Thứ hai, kiểm công thức bằng vòng lặp thuần tại 3 ca tính tay. Thứ ba, 34 kiểm tra toàn vẹn khi xuất DB (khóa chính, khóa ngoại, quan hệ OHLC, giá đóng cửa trong trần, sàn, không có ngày tương lai) đạt 34/34 ở ảnh chụp 30/10. Thứ tư, chạy hai lần cho hash trùng nhau. Một phiên review độc lập ngày 11/10 tính lại nhãn của toàn bộ mẫu lúc đó và không thấy sai lệch (theo tài liệu dự án). Trên kho hiện tại, 0 vi phạm quan hệ OHLC và 0 giá đóng cửa ngoài trần, sàn.

Phép kiểm cắt cụt có giới hạn: nó đọc dữ liệu đã hợp nhất nên không phủ bước hợp nhất. Bước đó có hai chỗ dùng thông tin sau $t$ (mục 12). Giá cũng chưa từng được đối chiếu với số gốc của sàn, chỉ so giữa hai nhà cung cấp.

## 3.6. Đặc trưng sinh ra

Từ bảng giá sinh 21 đặc trưng kỹ thuật cộng một mặt nạ khối ngoại (nhóm 22 cột) và 6 cột giao dịch; công thức ở Phụ lục A của báo cáo Giai đoạn 3. Mẫu của pipeline có tỷ lệ thiếu thấp: khoảng cách tới đỉnh, đáy 252 phiên thiếu 7,43%, động lượng 120 phiên thiếu 2,61%, sở hữu nước ngoài thiếu 0,12%, các cột khác 0%. Không có cặp đặc trưng nào vượt tương quan 0,8 trên train. Hai đặc trưng có IC cao nhất là mất cân bằng sổ lệnh 5 phiên (+0,0537, $t$ = 5,42) và tỷ lệ cỡ lệnh (+0,0526, $t$ = 5,07), nhưng cả hai là số cuối ngày, không dùng được cùng ngày. Một mô hình đo đơn giản trên 21 đặc trưng đạt AUC trung bình 0,5159 trên 4 fold (0,5070 / 0,5175 / 0,5115 / 0,5276), xác nhận tín hiệu rất yếu.

## 3.7. Hạn chế và phần vào mô hình

Head 1 dùng 22 cột kỹ thuật, 6 cột giao dịch và lợi suất ngày; 8 cột sổ lệnh và khối ngoại được lùi 1 phiên. Head 2 dùng giá thô phiên $t$ trong fact sheet, không dùng giá điều chỉnh ngược. Cửa sổ chuỗi 60 × 5 chỉ dùng cho các mô hình chuỗi, và lấy từ nguồn giá cũ, nên một mẫu có thể dùng hai nguồn giá khác nhau; cửa sổ này được chia cho giá ngày $t$ nên hệ số điều chỉnh triệt tiêu. Các hạn chế chính gồm chưa đối chiếu giá với số gốc của sàn, chưa xác định nguyên nhân gãy khối lượng năm 2023, và tỷ lệ tăng giá thay đổi mạnh theo năm nên không dùng độ chính xác thô để đánh giá.

# 4. Vĩ mô

## 4.1. Nguồn gốc

Kho vĩ mô có 14 chuỗi, 22.926 quan sát (Bảng 6). Mọi phản hồi gốc được lưu kèm URL, tham số, hash và thời điểm tải. Với nguồn nhà nước và ngân hàng, nhóm dùng User-Agent tự khai báo, tối đa 1 yêu cầu mỗi 10 giây, dừng ngay khi gặp 403 hoặc 429.

: Bảng 6. Các chuỗi vĩ mô. Độ trễ là trung vị của ngày khả dụng trừ ngày quan sát.

| Chuỗi | Nguồn | Tần suất | Độ trễ | Quan sát | Vai trò |
|:-----|:---|:--|:-|:-|:----|
| Tỷ giá trung tâm | SBV | Ngày làm việc | 0 | 1.584 | Đặc trưng, thiếu nhiều |
| DXY | Yahoo | Ngày Mỹ | 1 | 1.990 | Chính |
| Brent, Brent nối chuỗi | Yahoo | Ngày | 1 | 1.991 mỗi chuỗi | Chính |
| S&P 500 | Yahoo | Ngày Mỹ | 1 | 1.987 | Chính |
| VN-Index | vnstock | Phiên VN | 0 | 1.973 | Chính |
| Xăng E5 RON92, dầu DO | MOIT | Kỳ điều hành | 1 | 161; 208 | Một nguồn |
| Tỷ giá bán, chuyển khoản | Vietcombank | Ngày | 1 | 1.513 mỗi chuỗi | Đối chiếu |
| DXY, Brent, S&P 500 tham chiếu | FRED | Ngày | 1; 14; 1 | 1.970; 2.000; 1.986 | Đối chiếu |
| USD/VND tham chiếu | Yahoo | Ngày | 1 | 2.059 | Kiểm độ hợp lý |

## 4.2. Gắn ngày khả dụng

Mỗi dòng có ngày khả dụng riêng, không dùng chung một độ trễ. Phiên $t$ lấy quan sát mới nhất trong các dòng có ngày khả dụng không muộn hơn $t$. Quá ngưỡng tuổi thì giá trị thành thiếu và bật cờ; tuổi âm làm pipeline dừng lỗi (Bảng 7).

: Bảng 7. Quy tắc thời điểm và độ phủ thực tế theo nhóm.

| Nhóm | Ngày khả dụng | Ngưỡng tuổi | Phiên bị che | Tuổi trung vị |
|:----|:--------|:--|:----|:--|
| Tỷ giá SBV | Ngày $d$; đăng sau 09:00 thì sang ngày sau | 10 ngày | 110 (6,46%) | 0 |
| USD, Brent, S&P 500 | $d + 1$, tức chỉ dùng $d < t$ | 10 ngày | 0 | 1 |
| VN-Index | $d$, chỉ dùng đúng ngày | 0 | 0 | 0 |
| Giá xăng | Kỳ điều hành + 1 | 45 ngày | 324 (19,03%) | 7 |
| Vietcombank | $d + 1$ | Không vào đặc trưng | | |
| FRED Brent | $d + 14$, cận an toàn chưa xác minh | Không vào đặc trưng | | |

## 4.3. Vấn đề gặp và cách giải

**SBV.** API trả 1.907 bản ghi, bỏ 323 bản ghi cuối tuần lặp lại thông báo thứ Sáu, còn 1.584. Chỉ 352 bản ghi có giờ đăng thật, 344 trong đó trước 09:00, sớm nhất 07:32, nên giả định "công bố buổi sáng" cho các bản ghi trước 2025 có cơ sở nhưng vẫn là giả định. Chuỗi thiếu khoảng một tuần cuối mỗi tháng giai đoạn 2019–2024 và gần như thiếu hẳn từ 25/12/2024 tới 10/06/2025. Nhóm đặt giả thuyết lỗi nằm ở cách truy vấn và thử theo tuần, theo ngày tạo, theo tiêu đề; số thông báo nhảy cóc từ 369 lên 383 và không truy vấn nào ra bản ghi thiếu, nên giả thuyết bị bác: cổng không lưu các bản ghi đó. Khi gặp 403 ở lần thăm dò thứ 5, nhóm dừng ngay.

**Vietcombank làm nguồn thay thế.** Tiêu chí được đặt trước khi xem kết quả: lịch sử ít nhất 2 năm, tương quan lợi suất ngày với SBV từ 0,8, chuỗi không đổi dài nhất không quá 10 phiên, phủ đúng ngày từ 98%. Kết quả chỉ đạt lịch sử (khoảng 6,74 năm); tương quan 0,1859 trên 979 cặp, chuỗi đứng yên 16 phiên, phủ 88,84%. Nhóm không hạ ngưỡng, giữ SBV ở trạng thái suy giảm và không đưa hai đặc trưng tỷ giá vào mô hình.

**Brent.** Hợp đồng tương lai đổi kỳ tạo bước nhảy giả. Bản đầu thay lợi suất bằng số FRED ở những ngày chênh lớn, nhưng cách này làm chuỗi phụ thuộc lịch công bố chưa xác minh của FRED, tức tạo rủi ro rò rỉ. Bản hiện tại không thay ngày nào, chỉ gắn cờ 10 ngày nghi đổi hợp đồng và 20 ngày chênh lệch giao ngay, tương lai. Mức giá thấp bất thường ngày 21/04/2020 (19,33 USD) được giữ nguyên.

**Giá xăng.** Dữ liệu đọc từ thông báo gốc của MOIT bằng regex: 903 trang đọc được, 171 trang có giá E5, 684 trang lỗi đọc vì nhiều trang chỉ có PDF. Còn thiếu 65 kỳ, năm 2021 chỉ phủ 18% (Hình 4a). So với một tài liệu bên thứ ba, phép đối chiếu không đạt và nhóm không sửa số cho khớp.

**Lãi suất điều hành.** Cổng SBV chỉ có 1 quyết định từ tháng 6/2023. Lớp đầu vào mô hình dùng 17 dòng từ 10 quyết định giai đoạn 2019–2023, lấy từ nguồn thứ cấp, chưa đối chiếu văn bản gốc.

![Hình 4. (a) Độ phủ theo năm của các nhóm macro, ảnh chụp 30/10/2026. (b) AUC của mô hình đo khi thêm macro, trên cùng tập dòng.](fig/p2_macro.png){width=16cm}

## 4.4. Đặc trưng: hai hệ không được gộp

Pipeline vĩ mô sinh 16 đặc trưng, dùng 12 cột (usd, brent, spx, vni); 4 cột tỷ giá và xăng bị loại vì độ phủ thấp. Các đặc trưng chỉ tính trên lịch quan sát của chính chuỗi rồi ghép as-of vào lịch phiên. Cột tuổi và mặt nạ không vào mô hình vì lý do ở mục 4.5. Nhóm token macro của head 1 có 23 cột: 8 cột tổng hợp cũ, 12 cột của pipeline và 3 cột lãi suất điều hành. Bản đầu có 27 cột; 4 cột mức (Brent, DXY, US10Y, USD/VND) bị bỏ vì trôi theo thời gian và mô hình dùng chúng như một chiếc đồng hồ: khi có macro đầy đủ, MCC 2024 và val là +0,045 và +0,063, bỏ 4 cột mức là +0,052 và +0,095, không có macro là +0,060 và +0,097 (theo tài liệu dự án). Riêng 8 cột tổng hợp cũ có vấn đề thời điểm nêu ở mục 12. Bản chạy thật chỉ còn 15 cột.

Nhánh sự kiện dựng 5 loại cú sốc (tỷ giá, USD, Brent, S&P 500, xăng) trên 8 nhóm ngành. Sự kiện lớn xác định bằng phân vị 90 mở rộng tới $t-1$, gộp theo đợt trong 5 phiên. Lớp giải trình có một câu tiếng Việt mỗi phiên, không dùng từ nhân quả.

## 4.5. Kiểm chất lượng

Phép cắt cụt trên 200 phiên so 5.600 giá trị, 0 lệch. Phép nhiễu đối kháng nhân các quan sát có ngày khả dụng sau $t$ với số rất lớn, 0 giá trị đổi. Ghép theo dòng 76.565 × 16 ô, 0 ô thiếu mà mặt nạ báo có. Scaler chỉ fit trên 1.245 ngày train. Nếu phép kiểm thời điểm thất bại, chương trình thoát lỗi nên không xuất DB. Đối chiếu ngoài: S&P 500 lệch FRED tối đa 0,1189%; DXY tương quan lợi suất ngày 0,7664 với chỉ số USD rộng của FRED (hai đại lượng khác nhau); Brent 0,8219; VN-Index với trung bình 48 mã 0,9531.

Một phép kiểm **không đạt**: mô hình chỉ dùng mặt nạ và tuổi dữ liệu vẫn đạt AUC 0,5390 / 0,5261 / 0,5077 / 0,5257, trong khi yêu cầu mỗi fold quanh 0,5 ± 0,02. Lý do là tuổi dữ liệu mã hóa lịch (chuỗi Mỹ có tuổi 3 vào thứ Hai, tuổi SBV lớn cuối tháng). Vì vậy cột tuổi và mặt nạ của mọi nhóm bị loại khỏi mô hình.

## 4.6. Giá trị dự báo

Bảng 8 đo giá trị macro bằng một mô hình đơn giản, trên cùng tập dòng. Chỉ một trong bốn fold có khoảng tin cậy loại 0 và fold đó dùng bộ 16 cột. Khi bỏ các cột suy giảm, mức tăng +0,0794 của fold 2023 biến mất. Một phép thử khác cho thấy AUC đổi tới ±0,06 chỉ vì đổi tập dòng, nên tín hiệu ở mức ngày không bền. Với nhiều phép thử như vậy, nên đọc kết quả bằng ngưỡng khắt khe [4]. Các phân vị placebo khi hoán vị ngày của bộ 16 cột là 100, 40, 50, 100. Kết luận: chưa chứng minh được macro giúp dự báo. Hai fold 2025 và 2026 của phép đo này chồng lên giai đoạn sau đó là val và test; đây là số của pipeline dữ liệu với mô hình đo riêng và không dùng để chọn mô hình cuối, nhưng cần ghi nhận.

: Bảng 8. Giá trị macro với mô hình đo gradient boosting, 2 lớp, khoảng tin cậy bootstrap khối theo tháng.

| Fold | Dòng chấm | AUC 21 OHLCV | + 16 macro | Δ [KTC 95%] | + 12 macro | Δ [KTC 95%] |
|:-|:--|:--|:--|:------|:--|:------|
| 2023 | 10.464 | 0,4934 | 0,5728 | +0,0794 [0,0227; 0,1316] | 0,4924 | −0,0010 [−0,0408; 0,0322] |
| 2024 | 11.643 | 0,4989 | 0,4982 | −0,0007 [−0,0708; 0,0694] | 0,5626 | +0,0637 [−0,0053; 0,1234] |
| 2025 | 6.627 | 0,5215 | 0,5158 | −0,0057 [−0,0888; 0,1045] | 0,5258 | +0,0044 [−0,0804; 0,0982] |
| 2026 | 9.165 | 0,5393 | 0,5810 | +0,0418 [−0,0305; 0,1024] | 0,5890 | +0,0497 [−0,0237; 0,1078] |

Phân tích phản ứng ngành cũng không tách khỏi nhiễu: 88 trên 1.888 ô có $p < 0{,}05$ (4,7%), trong khi placebo trung bình 4,6%, phân vị 95 là 6,6%. Kết quả chỉ có 76 dữ kiện yếu, 0 dữ kiện mạnh, và chúng không dùng trong lời giải thích. Hiệu ứng qua đêm giữa S&P 500 ngày Mỹ $d$ và VN-Index phiên kế tiếp có tương quan 0,2081 (n = 1.716) nhưng bị cấm dùng vì vi phạm thời điểm; bản lùi đúng chỉ còn 0,1651 với lợi suất thị trường.

## 4.7. Hạn chế và phần vào mô hình

Head 1 của bản chấm test dùng 23 cột macro, bản chạy thật 15 cột; head 2 dùng dữ kiện vĩ mô và lãi suất dạng chữ. Hạn chế gồm: tỷ giá phủ đúng ngày 75,92%, năm 2025 chỉ 57,43%; giá xăng một nguồn; thời điểm công bố của SBV trước 2025 là giả định; lịch FRED Brent chưa xác minh; lãi suất điều hành lấy từ nguồn thứ cấp. VIX và lợi suất trái phiếu Mỹ đã cài nhưng đang tắt. Tỷ giá liên ngân hàng, CPI và chênh tỷ giá tự do chưa làm vì thiếu nguồn kiểm chứng.

# 5. Báo cáo tài chính

## 5.1. Nguồn gốc và quy mô

PDF BCTC được tải từ các CDN công khai theo 29 mẫu URL mỗi kỳ, nhận khi HTTP 200, lớn hơn 5.000 byte và mở đầu bằng chữ ký PDF, lưu theo hash. Từ phase 10, Vietcap IQ API trở thành nguồn số chính với 1.633 kỳ × 2.102 cột từ 2018 tới 2026. Không có thống kê mỗi PDF đến từ nguồn nào. Bảng 9 tóm tắt quy mô, Hình 5a cho thấy số kỳ qua từng bước.

: Bảng 9. Quy mô dữ liệu BCTC.

| Chỉ tiêu | Giá trị |
|:---------|:---------|
| Mã / kỳ | 48 mã; 1.226 kỳ (920 doanh nghiệp, 306 ngân hàng), từ 31/03/2020 tới 30/06/2026 |
| PDF | 1.215 file, 9,02 tỷ byte; 1.214 mở được; 1.208 khớp một kỳ trong bộ dữ liệu; 7 file không có kỳ |
| Kỳ không có PDF | 18 kỳ, lấp từ API, không qua OCR |
| Trang | 65.778 trang PDF; 65.612 trang có trong bản OCR; trung vị 50 trang mỗi PDF, lớn nhất 195 |
| Loại PDF, ước lượng trên tối đa 9 trang mỗi file | 46,4% không trang mẫu nào đủ chữ; 88,2% dưới một nửa số trang mẫu đủ chữ; 7,3% mọi trang mẫu đủ chữ |

![Hình 5. (a) Số kỳ BCTC qua các bước. (b) Tỷ lệ ô OCR đã làm sạch khớp Vietcap, trên 5.610 ô.](fig/p2_bctc.png){width=16.5cm}

## 5.2. Quy trình xử lý theo thời gian

Quy trình đi qua 11 phase từ 25/09 tới 16/10. Crawler ban đầu chỉ lấy được chữ, mất thuyết minh và nợ vay, nên nhóm chuyển sang đọc trực tiếp PDF. Các hướng đã thử gồm OCR truyền thống (dưới 15% khớp, vỡ bảng 4 cột, mất số âm), đọc lớp chữ PDF (dưới 20% đọc được), LLM đám mây (đọc tốt nhưng vướng chi phí và giới hạn lượt gọi), và cuối cùng là mô hình thị giác chạy tại chỗ kết hợp bộ kiểm kế toán. So sánh hai mô hình ở Bảng 10 chỉ có trong tài liệu; file đo gốc không còn.

: Bảng 10. So sánh mô hình OCR, theo tài liệu dự án.

| Tiêu chí | Qwen2.5-VL 7B [13] | Gemma |
|:--------|:---|:---|
| Tốc độ | 14,2 giây/trang | 22,8 giây/trang |
| Độ chính xác tiếng Việt | 98,5% | 91,2% |
| Giữ bảng Markdown | 95,2% | 78,4% |
| Giữ số âm trong ngoặc | 100,0% | 86,0% |

Mô hình chỉ được gọi cho trang dưới 120 ký tự, trang xoay ngang, hoặc trang có số tài chính mà không có bảng, với nhiệt độ 0; nếu luật kế toán không đạt thì đọc lại tối đa 2 lần ở độ phân giải cao hơn. Pipeline chạy trên ba máy GPU của nhóm (22, 22 và 4 mã), 2 luồng, 3,5 đến 5 phút mỗi kỳ. Tóm tắt có cấu trúc dùng Qwen2.5 14B đọc 9 trang đầu và 3 trang cuối, thay cho regex vì regex gán 0 khi không khớp. Ba vòng kiểm trên HPG, FPT, MWG (120 trang) đưa ô số đúng từ 92,0% lên 98,4% và bảng phức tạp từ 45,0% lên 93,5% (theo tài liệu dự án), nhưng đây là ba tài liệu dùng để sửa lỗi, không phải mẫu độc lập.

## 5.3. Kiểm chất lượng: phép kiểm nào có giá trị

**Bộ luật kế toán.** Đây là phép kiểm thật, chạy trên số gốc đọc từ PDF với dung sai 1.000 đồng (Bảng 11). Gộp mọi file đánh giá còn lưu, mỗi kỳ lấy bản mới nhất: 1.215 kỳ, 725 đạt, 490 bị gắn cờ, 9.988 trên 10.514 luật đạt (95,0%). Hai giới hạn cần nói rõ. Luật chỉ chạy khi đọc đủ số, nên mẫu số thay đổi theo kỳ và ngân hàng gần như không được chấm (sau khi gộp: HDB 0 luật, LPB 1, CTG 3, BID 7). Luật nợ vay luôn đạt vì code gán đạt mà không so sánh; bỏ luật này thì tỷ lệ trên 764 kỳ của Bảng 11 là 95,8%.

: Bảng 11. Luật kế toán trên 764 kỳ của tập đánh giá hiện có.

| Luật | Nội dung | Đạt | Không đạt |
|:--|:----------|:-|:-|
| BS 1 / 2 / 3 | Tổng tài sản; tổng nguồn vốn; tài sản bằng nguồn vốn | 538 / 705 / 713 | 9 / 11 / 13 |
| IS 1 / 2 | Doanh thu thuần; lợi nhuận gộp | 564 / 556 | 20 / 21 |
| IS 3 / 4 | LNST từ LNTT; LNST mẹ và không kiểm soát | 623 / 585 | 73 / 25 |
| CF 1 / 2 | Lưu chuyển thuần; tiền cuối kỳ | 636 / 414 | 10 / 76 |
| Đối chiếu | Tiền với lưu chuyển tiền; tiền với thuyết minh | 446 / 484 | 20 / 0 |
| Nợ vay | Không có phép so | 553 | 0 |
| **Tổng** | | **6.817** | **278** |

**Đối chiếu OCR với Vietcap.** Đây là phép kiểm mạnh nhất. Sau làm sạch, 3.782 trên 5.610 ô khớp trong sai lệch 2%, tức 67,4%; theo chỉ tiêu từ 39,6% (LNST mẹ) tới 90,1% (tổng tài sản). Phân loại 1.830 ô lệch ở lần đo đầu (theo tài liệu dự án) cho thấy 50,77% là đọc sai dòng hoặc cột, 18,58% lấy số lũy kế thay số quý, 18,31% khác định nghĩa (HSG, SBT lệch niên độ), 10,00% do Vietcap điều chỉnh hồi tố, 2,35% do đơn vị. Vì kết quả này, số OCR chỉ dùng để đối chiếu.

**Vì sao "100% cân đối" không phải phép kiểm.** Cột nợ phải trả trong bộ dữ liệu được tính bằng tổng tài sản trừ vốn chủ, nên phương trình cân đối luôn đúng, kể cả với dòng sai đơn vị. Tương tự, "0 dòng nợ âm" được bảo đảm bằng code. Nhãn "Clean" ở phase tóm tắt chỉ kiểm hai số có khác 0 hay không. Ca HPG Q4/2024 minh họa phép kiểm thật: Mã 270 in 224.439.754.917.009 đồng và Mã 440 in 224.489.704.917.009 đồng, lệch 49,95 tỷ. Đối chiếu ảnh gốc và Vietcap (224.489,7 tỷ) cho thấy đây là lỗi in của doanh nghiệp, nên số gốc được giữ nguyên.

## 5.4. Các lỗi dữ liệu chính

- **Lẫn đơn vị.** So với Vietcap trên 5 cột, ngưỡng lệch khoảng 316 lần, có 173 kỳ của 25 mã, 7 kỳ ở ngân hàng; đã kiểm lại. Số dòng phụ thuộc mạnh vào ngưỡng: 257 kỳ ở ngưỡng 10 lần, 123 kỳ ở ngưỡng 1.000 lần (đo trên 4 cột). Một số đếm trước đó 281 kỳ theo cách so với vốn hóa chưa tái lập được trên bản dữ liệu còn lưu. Cột OCR được giữ nguyên, thêm cờ và cột đã sửa.
- **CFO lũy kế.** Tỷ lệ trung vị so với Q1 là 1,00 / 1,44 / 2,58 / 3,56, cho thấy số lũy kế từ đầu năm; 54,6% dòng thiếu CFO. Số quý nay lấy từ Vietcap.
- **Số bịa trong tóm tắt.** 12 tóm tắt có chuỗi kiểu 555.555.555, được phát hiện bằng regex. Đây là số dòng có dấu hiệu, không phải tổng số dòng có số bịa.
- **Lỗi code đọc nhầm mã dòng.** Ở 220 kỳ dạng cũ, bước ETL đọc Mã 62 (phần cổ đông không kiểm soát) thay cho Mã 61, làm cột LNST mẹ của OCR sai; 189 trên 213 dòng có Mã 62 bằng đúng Mã 62. Cột này không vào mô hình.
- **MD&A mâu thuẫn.** 69 kỳ (4.553 dòng train-ready) có MD&A mâu thuẫn Vietcap, gồm 50 kỳ sai đơn vị và 22 kỳ số 0 giả, 3 kỳ trùng cả hai.
- **Kỳ gõ tay.** Bốn kỳ KDH từng bị thêm bằng số gõ tay và ghi đạt. Lỗi được phát hiện và gỡ; các kỳ này chưa từng vào dữ liệu train.
- **Bảng BCTC kiểu vnstock có trường bịa.** Bảng cũ có CFO bằng LNST nhân 1,05 ở 2.418 trên 3.690 dòng so được. Nhóm loại toàn bộ.

## 5.5. Ngày công bố

Bộ dữ liệu ban đầu không có ngày công bố, pipeline dùng ngày giả định theo hạn nộp. Ca POW Q2/2024 chứng minh rủi ro: dữ liệu gán 15/08/2024 trong khi công bố thật là 28/08/2024 lúc 18:00, nên 10 quan sát bị dùng sớm. Nhóm quy định không dùng ngày ký, ngày cuối kỳ hay hạn nộp làm ngày công bố. Biết giờ thì so với 14:45; chỉ biết ngày thì dùng từ phiên kế tiếp.

Tìm được bằng chứng trực tiếp cho 60 kỳ (bằng chứng trong PDF, hoặc PDF tải lại trùng hash với website doanh nghiệp), chỉ phủ 16,64% quan sát, quá thấp để huấn luyện. Vì vậy nhóm dùng luật đồng thuận hai nhà cung cấp: với mỗi nguồn lấy ngày muộn nhất trong khoảng 150 ngày sau cuối kỳ và không sớm hơn ngày ký; nguồn lệch quá 14 ngày thì bỏ trống; cuối cùng lấy ngày muộn nhất. Backtest trên 60 kỳ đã xác minh: 53 kỳ có ngày, 0 kỳ sớm hơn ngày thật, lệch trung vị +1 ngày, lớn nhất +64 ngày (theo tài liệu dự án). Lấy ngày muộn nhất chấp nhận mất tín hiệu sớm để tránh rò rỉ.

: Bảng 12. Trạng thái ngày công bố của 1.226 kỳ.

| Trạng thái | Kỳ | Dùng được |
|:---------|:--|:--|
| Xác minh bằng PDF chính thức | 23 | Có |
| Xác minh bằng tuyên bố trong PDF | 37 | Có |
| Đồng thuận nhà cung cấp | 1.061 | Có |
| Xung đột nhà cung cấp | 79 | Không |
| Chưa xác minh | 18 | Không |
| Lệch phiên bản | 8 | Không |

Trong bảng huấn luyện có 75.435 dòng gắn BCTC (94,68%), dùng 1.110 kỳ khác nhau; 4.241 dòng không có BCTC đều ở năm 2020. Trong đó 95,2% dựa vào ngày đồng thuận chưa kiểm bằng PDF. Kiểm thử cho 0 trường hợp ngày khả dụng muộn hơn thời điểm dự báo (theo tài liệu dự án). Kết quả này chứng minh phép ghép đúng với ngày trong sổ, không chứng minh chính ngày đó đúng. BCTC cũ hơn 120 ngày chiếm 6,7% train, 19,8% val.

## 5.6. Đặc trưng và kết quả chọn lọc

Hai lần chọn đặc trưng đều cho 0 đặc trưng đạt. Lần 2 dùng số Vietcap, 22 đặc trưng cơ bản: 10 cho doanh nghiệp (SUE [8], tăng trưởng LNST và doanh thu, thay đổi biên gộp và ROE, accruals, tăng trưởng tài sản, nợ ròng trên vốn, tồn kho so với doanh thu, F-score kiểu Piotroski [9]) và 12 cho ngân hàng (SUE, tăng trưởng, NIM, nợ xấu, chi phí tín dụng, bao phủ nợ xấu, CASA, chi phí trên thu nhập). Cộng ngày từ lúc công bố là 23 ứng viên. Cổng gồm: độ phủ trong nhóm từ 30%; Rank-IC với excess 20 phiên, p Newey–West 12 độ trễ [6], BH-FDR q = 0,10 [7]; cùng dấu ít nhất 3/4 năm; bỏ trung bình theo mã vẫn cùng dấu; rồi đến ablation (Bảng 13).

: Bảng 13. Kết quả qua cổng của 23 ứng viên BCTC.

| Cổng | Số đạt |
|:---------|:--|
| Độ phủ | 23/23 |
| $p < 0{,}05$ chưa hiệu chỉnh | 2/23 (chi phí trên thu nhập ngân hàng; accruals) |
| BH-FDR | **0/23** |
| Cùng dấu từ 3/4 năm | 11/23 |
| Trong từng mã | 6/23 |

Ablation cho hình ảnh không một chiều: thêm BCTC tăng macro-F1 walk-forward từ 0,293 lên 0,316 nhưng giảm macro-F1 val từ 0,379 xuống 0,355. Chẩn đoán cho rằng nút thắt là cỡ mẫu (khoảng 25 kỳ × 48 mã; hạng 1 của BH-FDR cần $p \le 0{,}0045$ trong khi nhỏ nhất là 0,0207), không phải dữ liệu bẩn: dùng số OCR hay số API đều cho 0 đặc trưng. Kết quả 0/22 cho biết kiểm định không phát hiện được tín hiệu, không chứng minh BCTC vô giá trị. Tín hiệu SUE trong 10 phiên đầu sau công bố có IC 0,081 ($t$ = 3,79) trên train theo một cách lấy mẫu, nhưng $t$ rơi còn 1,06 tới 2,38 khi đổi cách lấy mẫu, trung vị chỉ 3 mã mỗi ngày, và không lặp lại trên val. Thử lại dạng sự kiện với nhãn v4 cũng không đạt: ΔIC val −0,036 [−0,064; −0,010].

## 5.7. Hạn chế và phần vào mô hình

Head 1 không dùng số BCTC. Head 2 dùng BCTC dạng chữ: một dòng số liệu Vietcap (doanh thu, LNST mẹ, biên gộp, dòng tiền; với ngân hàng thêm tín dụng, nợ xấu, CASA) và đoạn MD&A đã lọc. Một phép kiểm trên 45.933 số BCTC trong 37.484 mẫu cho thấy khớp Vietcap ±2% ở 98,1–100% tùy chỉ tiêu, không số nào lệch từ 30 lần (theo tài liệu dự án). Hạn chế gồm: số Vietcap là bản mới nhất, có thể hồi tố; HSG và SBT lệch niên độ, fact sheet hai mã này có thể ghi sai kỳ; 105 kỳ không có ngày công bố; số trong đoạn trích MD&A chưa được kiểm.

# 6. Báo cáo thường niên và ESG

## 6.1. Nguồn gốc

Không gian khảo sát là 48 mã × 7 năm = 336 ô. Có 283 báo cáo dùng được trong 288 ô năm tài chính 2020–2025 (98,3%), 283 hash khác nhau; 48 ô năm 2026 chưa tới hạn. Năm ô thiếu gồm DCM 2020, GAS 2024, ITA 2020, ITA 2025 và SBT 2025. Tài liệu mô tả một crawler nhiều tầng, nhưng sổ tải cho thấy thực tế khác: 285 file đều HTTP 200, 100% từ kho tĩnh của Vietstock (204 PDF, 45 rar, 36 zip, 4,88 GB), và bước sau chỉ kiểm và chép. Nguồn gốc URL không nằm trong sổ chính thức của DB. PDF gốc phần lớn chỉ còn ở một máy cá nhân, nhưng phép kiểm tay đã tải lại 19 báo cáo và cả 19 trùng hash.

Bộ này không nhầm với 420 PDF giai đoạn 2016–2026 cũng có trong dự án. Bộ đó xếp theo quý, 16 mã, chủ yếu ngân hàng; lấy mẫu 60 file không thấy file nào có chữ "thường niên", nên nhiều khả năng là BCTC. Số BCTN thật là 283.

## 6.2. Trích văn bản và OCR chọn lọc

Tổng cộng 37.765 trang, trung bình 133,4 trang mỗi báo cáo (nhỏ nhất 15, lớn nhất 442). OCR toàn văn được ước tính tốn khoảng 210 giờ GPU (theo tài liệu dự án), nên nhóm chọn cách lấy lớp chữ trước, chỉ đọc ảnh khi cần (Bảng 14). Với 5.783 trang không có chữ, bước quét 72 DPI loại 5.393 trang, 390 trang xem kỹ ở 150 DPI bằng Qwen2.5-VL 7B lượng tử 4-bit [13]. Tệp trạng thái cho thấy bước thị giác này **không thu hồi được đặc trưng nào**. OCR toàn văn theo thiết kế ban đầu cũng không hoàn tất: 265 báo cáo có trang đã đọc (22.649 trang), 5 báo cáo dùng lớp chữ PDF, 13 báo cáo ảnh scan không có chữ nào. Một thử nghiệm đầu với PaddleOCR và VietOCR bị bỏ vì giữ dấu tiếng Việt kém (khoảng 0,26, theo tài liệu dự án).

: Bảng 14. Phân lớp 283 báo cáo. Số trang không chữ theo tài liệu dự án.

| Lớp | Tính chất | Báo cáo | Trang không chữ |
|:-|:--------|:--|:--|
| A | Đã có văn bản sẵn | 14 | 0 |
| B | Vector gần trọn | 55 | 0 |
| C | Phần lớn vector | 161 | 607 |
| D | Toàn ảnh scan | 11 | 1.142 |
| E | Hỗn hợp nhiều ảnh | 42 | 4.034 |

## 6.3. Quy trình theo phiên bản

Nguồn này có nhiều bước tự công bố đã bị phủ định sau đó, nên báo cáo trình bày theo phiên bản, không theo tuyên bố của từng phase (Bảng 15). Ngày 15/10, một đợt kiểm toán độc lập chấm mức sẵn sàng 30/100, kết luận chưa dùng được, với 8 lỗi nghiêm trọng: bảng đặc trưng dựng nhầm nguồn, 9 cột đặc trưng rỗng 100%, Scope 1 có 45/54 giá trị dưới 10, cờ kiêm nhiệm CEO bằng False ở cả 283 báo cáo, Boolean thiếu bị đổi thành False. Bản v3.2.0 ngày 16/10 là kết quả của việc làm lại nền.

: Bảng 15. Các thế hệ dữ liệu BCTN và ESG.

| Thế hệ | Ngày | Số đặc trưng | Trạng thái |
|:---|:--|:----|:--------|
| v1, v2 | 07–10/10 | 19; 32 chỉ tiêu | Cũ; có cột điểm rỗng, 19 ô suy diễn |
| Ba tầng | 10–11/10 | 23 số + 8 chữ | Cũ, nhưng là đầu vào thô của v3.2 |
| v3.0.0 | 14/10 | Rubric 18 tiêu chí | Phần lớn bị kiểm toán bác |
| v3.1.0, v3.1.1 | 15/10 | Nguồn chuẩn 63 cột | Sửa nền; ngày công bố 3 rồi 88 báo cáo |
| **v3.2.0** | 16/10 | 27 mặc định + 4 tùy chọn | **Bản chính thức** |
| Token gói train | 19–21/10 | 31 rồi 18 cột | Bỏ khỏi head 1 |

## 6.4. Thang ESG

Nhóm dựng một rubric 18 tiêu chí, thang 0–3, tham chiếu CSI 2025, GRI, thẻ quản trị ASEAN và một nghiên cứu về công bố ESG tại Việt Nam [18]. Đây là thang nghiên cứu tự dựng, không được tổ chức nào cấp phép, và chưa đối chiếu từng mã tham chiếu với văn bản gốc. Thang này **không dùng được**: 12/18 tiêu chí bằng 0 ở mọi báo cáo; trong 5.094 ô có 3.625 ô mức 0, 1.205 mức 1, 246 mức 2, 0 mức 3, 18 ô không áp dụng; tỷ lệ phủ bằng 1,0 ở cả 283 dòng nên cổng 80% không bao giờ chạy. Điểm trung bình 11,14/100 phản ánh việc trích được mục văn bản hay không, không phản ánh mức công bố của doanh nghiệp. Điểm ESG cũ dạng 0–1 cũng bị bỏ vì không công bố gì vẫn có điểm dương. Không điểm tổng hợp nào đi vào mô hình.

## 6.5. Boolean có căn cứ

Năm chỉ tiêu có/không được làm lại với ba trạng thái. TRUE cần một câu khẳng định kèm trang và trích dẫn; bỏ câu kế hoạch, phủ định, quy định. UNKNOWN khi không thấy, mâu thuẫn hoặc không có chữ. Số TRUE giảm mạnh so với bản cũ (Hình 6b). Kiểm tay đạt 25/30 trước khi chỉnh và 19/20 trên mẫu giữ riêng (theo tài liệu dự án, mẫu nhỏ, recall chưa đo). FALSE bằng 0 ở mọi chỉ tiêu, nên 8 chiều của token E thực chất chỉ mang 4 bit. Đảm bảo độc lập chỉ có 3 TRUE đều thuộc một mã, nên bị đẩy sang tùy chọn.

![Hình 6. (a) Số báo cáo có ngày công bố xác minh qua các bản; mốc 225 của bản v3.0 là ngày ký, đã bị bác. (b) Số báo cáo TRUE của năm chỉ tiêu, trước và sau khi yêu cầu trang và câu trích.](fig/p2_esg.png){width=16cm}

## 6.6. Ngày công bố

Dữ liệu cũ không có ngày công bố, trong khi nối theo năm tài chính sẽ làm mô hình thấy BCTN năm $Y$ ngay trong năm $Y$. Con số 225 báo cáo "đã xác minh" ở bản v3.0 bị bác: 128 là ngày ký kiểm toán, 25 là chữ ký số, 72 là regex khác, và chỉ 5 câu là tuyên bố công bố. Sau đó nhóm tách hẳn ngày ký khỏi ngày công bố, số đúng tụt còn 3, rồi tăng lên 88 khi dùng chuyên mục HOSE và cổng SSC, và lên 267 khi tìm được endpoint HOSE theo tổ chức niêm yết, có archive từ 2006–2020 tùy mã, phủ 47/48 mã (Hình 6a). Trạng thái cuối gồm 199 báo cáo xác minh qua HOSE, 62 qua SSC, 3 trong tài liệu, 3 bản sửa đổi và 16 chưa xác minh.

Chế độ chính là strict: chỉ dùng báo cáo đã xác minh, hiệu lực từ phiên giao dịch đầu tiên sau ngày công bố, kể cả khi biết giờ đăng. Bảng strict phủ 83,23% trên 76.001 mẫu ngày. Chế độ ước tính dùng hạn 110 ngày sau cuối năm tài chính theo Thông tư 96/2020/TT-BTC, chỉ để phân tích độ nhạy, vì 45 trên 264 báo cáo đối chiếu được công bố muộn hơn ngày ước tính, tức ước tính không an toàn. Trên bảng huấn luyện, độ phủ là 71,68% ở train và 100% ở val; lý do là mẫu năm 2020 không có báo cáo năm trước. Sự chênh này tạo rủi ro mô hình học "thiếu nghĩa là giai đoạn sớm". Con số 83,23% và 71,68% đo trên hai tập mẫu khác nhau, không mâu thuẫn.

## 6.7. Câu bằng chứng

Kho câu bằng chứng có 2.202 câu từ 249 báo cáo (1.916 đoạn theo mục văn bản và 286 câu của Boolean), 1.763 câu đạt chất lượng OK. Lớp lọc thứ hai của ground truth còn chặt hơn: 519 câu (23,6%) được coi là dùng được (theo tài liệu dự án), và fact sheet chỉ lấy loại câu này, tối đa 2 câu mỗi báo cáo. Vì vậy "1.763 OK" không phải số câu vào fact sheet. Có 247 trên 283 báo cáo có đoạn ngữ cảnh. Kiểm "trùng tập từ ≥ 0,35" cho 1.905/1.916 đoạn; ngưỡng thấp này không chứng minh câu đúng.

## 6.8. Kiểm chứng với PDF gốc

Đây là bằng chứng mạnh nhất của nguồn này. Ngày 26/10, nhóm lấy ngẫu nhiên 20 dòng ESG khác nhau từ bảng cuối, đối chiếu tay với PDF. Kết quả: 8/20 dòng khớp, 12/20 khớp một phần, không dòng nào sai hết. Năm dòng trích nguyên văn đều khớp, đúng trang. Dòng tóm tắt thì kém hơn: tách thành 66 ý có 41 đúng, 25 sai (Bảng 16). Một dòng chỉ bị tính sai khi mọi ý đều sai, nên "0 dòng sai" không có nghĩa dữ liệu ổn.

: Bảng 16. Kiểm tay 66 ý của dòng tóm tắt ESG so với PDF.

| Loại ý | Đúng / tổng | Loại ý | Đúng / tổng |
|:-----|:-|:-----|:-|
| GRI, SDGs, kiểm kê KNK, NL tái tạo | 14/14 | Số thành viên HĐQT | 7/14 |
| Số cuộc họp HĐQT | 7/8 | Tỷ lệ nữ trong HĐQT | 3/6 |
| Số lao động | 1/1 | Tỷ lệ HĐQT độc lập | **4/12** |
| Tỷ lệ lao động nữ | 5/7 | Tỷ lệ tham dự họp HĐQT | **0/4** |

Nguyên nhân gồm lấy sai thời điểm (nhiệm kỳ cũ), tử số và mẫu số khác nhóm, đếm số lần chữ "độc lập" xuất hiện rồi chia số thành viên, giả định 7 thành viên khi không biết, và bằng chứng do máy viết không có trong PDF. Kiểm trên toàn bộ dữ liệu xác nhận dấu hiệu: 9/164 tỷ lệ độc lập nhân số thành viên không ra số nguyên, 15 báo cáo có tỷ lệ độc lập từ 0,8, 9 báo cáo bằng 1,0, 18 báo cáo có trên 30 cuộc họp. Cờ có/không thì đúng 14/14 trên mẫu này. Lỗi chưa được sửa, vì phải trích lại từ PDF và dựng lại fact sheet.

## 6.9. Đặc trưng, vai trò và hạn chế

Bản v3.2.0 có 27 đặc trưng mặc định, thực chất mang 11 tín hiệu (4 E, 2 S, 5 G). Scope 1, 2, giờ đào tạo (phủ 7,8%), tỷ lệ nghỉ việc (6,0%) và mọi điểm tổng hợp đều bị loại. Độ phủ theo báo cáo từ 22,3% (lao động nữ) tới 68,9% (quy mô HĐQT); trụ E 56,2%, S 38,9%, G 72,4%. Token số giảm từ 31 cột xuống 18 cột vì 16 cột mặt nạ ngược cực và trùng thông tin, thay bằng 3 cờ theo trụ.

Số ESG bị bỏ khỏi head 1 vì năm lý do: gần như hằng số theo mã, thực chất chỉ có 283 quan sát độc lập; độ phủ lệch giữa train và val; thử nghiệm đạt 0/3 fold và làm xấu 2023 (ΔAUC −0,030), dù chỉ xấu ở một fold; thông tin cũ, tuổi trung vị 179–265 ngày; chất lượng số thấp. Head 2 dùng ESG dạng chữ với độ ưu tiên thấp. Có 39,2% mẫu train và val có ít nhất một dữ kiện ESG được chọn vào fact sheet (43,1% nếu tính mọi tập); đếm theo từ khóa BCTN, thường niên, ESG trong chữ chỉ khoảng 27–30%. Chưa có phép đo nào cho biết chữ ESG làm lời giải thích tốt hơn bao nhiêu. Hạn chế chính: số HĐQT sai nhiều, 16 báo cáo không có ngày, 13 báo cáo không có chữ, không có phát thải định lượng, số "tr. N" là số thứ tự trang trong file, không phải số in trên trang.

# 7. Tin tức

## 7.1. Nguồn gốc và phễu số lượng

Tin được thu từ Vietstock, CafeF và Tin Nhanh Chứng Khoán cho cả 48 mã. Crawler dùng HTTP bất đồng bộ, giãn cách 0,5–1,2 giây, chuẩn hóa URL. Bộ làm sạch DOM lai bốn tầng kết hợp LXML, Trafilatura [15], regex và phương án dự phòng khi nội dung dưới 50 ký tự. Hình 7 cho thấy phễu của nhánh V2, Bảng 17 cho số bài theo nguồn. Vietstock giảm mạnh vì nhiều bài chỉ là vỏ công bố thông tin kèm PDF.

![Hình 7. Phễu tin tức của nhánh V2. Con số đầu theo tài liệu dự án vì file gốc không còn; các con số sau đã kiểm lại trên dữ liệu.](fig/p2_news.png){width=16cm}

: Bảng 17. Số bài theo nguồn qua các bản.

| Tập | Vietstock | CafeF | TNCK | Tổng |
|:-----|:--|:--|:--|:--|
| V1 đã làm giàu | 27.436 | 22.719 | 11.018 | 61.173 |
| V2.3 sau lọc tất định | 8.340 | 20.846 | 10.211 | 39.397 |
| V2.3 sẵn sàng huấn luyện | 4.518 | 10.789 | 5.597 | 20.904 |
| V2.4 sẵn sàng huấn luyện | 4.592 | 11.108 | 5.689 | 21.389 |

Lọc tất định giữ năm 2020–2026 và độ dài từ 600 ký tự, loại 21.776 bài mà không tốn lượt gọi LLM. Trong 12.560 bài LLM đánh giá không hữu ích có 4.292 bài lặp lại biến động giá, 4.119 bài quảng bá, 2.851 bài chỉ nhắc qua mã, 638 bài hành chính, 536 bài từ thiện và 124 bài rỗng. Từ 20.907 bài về chính công ty, gom cụm còn 15.355 sự kiện.

## 7.2. Các bản và lý do làm lại

Nhánh tin có sáu bản (Bảng 18). Bản V1 gọi LLM trước rồi lọc sau, nên LLM phải suy diễn trên vỏ PDF; trên bộ 200 bài, nhãn loại sự kiện V1 đúng 51,3% so với 82,9% của V2. Tài liệu V1 từng tuyên bố dữ liệu sạch tuyệt đối, nhưng ngay bước sau đã tìm ra 5 lỗi hệ thống và loại 8.153 bài. Bài học là dọn dữ liệu trước khi gọi LLM.

: Bảng 18. Các bản dữ liệu tin.

| Bản | Ngày | Canonical | Sẵn sàng | Điểm chính |
|:-|:--|:--|:--|:---------|
| V1 | 09–10/2026 | 61.173 | 27.895 | LLM trước, lọc sau; gom cụm Jaccard |
| V2 | 13/10 | 39.397 | 26.349 | Lọc code trước LLM; trích lại toàn bộ; gom cụm offline |
| V2.1 | 14/10 | 39.397 | 20.764 | Gom cụm online; mốc 14:15 và 08:45; bảng độ chú ý |
| V2.2 | 16/10 | 39.397 | 20.764 | Luật sửa nhãn, trọng tài LLM, holdout mù |
| V2.3 | 21/10 | 39.397 | 20.904 | bge-m3, ngưỡng 0,787, bỏ luật theo loại tin |
| V2.4 | 21/10 | 40.624 | 21.389 | V2.3 cộng tin hằng ngày 24/09–21/10 |

V2.1 ra đời vì gom cụm offline nhìn tương lai ở 5.901 bài (14,98%), bỏ sót 1.151 bài trong khoảng 14:15–14:45, thiếu ngày nghỉ 2026 và gán nhầm 1.941 bài cuối tuần vào trong phiên. V2.2 thêm các bước làm cứng: thời gian chuẩn ISO có độ chính xác, nhận diện bài điểm tin nhiều mã, kiểm hợp lý theo vốn hóa (266 bài bị che), tách 4 nhãn cụm hậu nghiệm cấm làm đầu vào, và trọng tài LLM cho 5.073 bài V1 và V2 bất đồng (1.691 bài đổi ít nhất một trường). V2.3 sửa gom cụm và NLI. Ground truth từ v8 trở đi lấy tin từ V2.3; token bài báo lấy 21.389 bài V2.4, nhưng khung mẫu dừng ở 16/09/2026.

## 7.3. Trích xuất bằng LLM

Bản V2 dùng Gemini 3.8 Flash Low trích 28 cột trong 40 cột canonical cho toàn bộ 39.397 bài: 4 cột thực thể và chiều, 4 cột phân loại, 12 cột số liệu, 8 cột tóm tắt song ngữ. Bài được gom lô động tối đa 12.000 ký tự, tối đa 5 bài; bài từ 8.000 ký tự đi riêng. Prompt có sáu luật: chỉ điền số khi công ty là chủ thể, giữ đúng chiều tăng giảm, đọc mẫu số trước khi gán phần trăm, dùng bảng loại sự kiện cố định, bảo thủ với bài ngắn, và tóm tắt mọi bài. Các luật này chỉ giảm lỗi, không triệt tiêu. Không có mô hình sentiment riêng: cột chiều là chiều của con số trong bài, không phải tin tốt hay xấu, ví dụ tin phạt có thể mang nhãn không áp dụng.

## 7.4. Đo sai số

Bảng 19 tổng hợp sai số đo được. Toàn bộ người chấm là LLM; chưa có người thật chấm, và người chấm holdout cùng họ với trọng tài.

: Bảng 19. Sai số trích xuất đo được.

| Phép đo | Kết quả | Ghi chú |
|:-------|:---------|:-------|
| Bộ 200 bài, tỷ lệ sai | Loại sự kiện 17,0% [12,4; 22,8]; chiều 8,5% [5,4; 13,2]; thực thể 5,0% [2,7; 9,0]; số liệu 15,2% [12,0; 19,0] trên 415 số | Tạo khi xem nhãn V2, nên thiên vị V2 |
| Chấm mù cặp V1 và V2, 100 bài bất đồng | Loại sự kiện: V2 83,3%, V1 13,3%. Số liệu: V2 55,0%, V1 37,5% | Chỉ trên bài bất đồng |
| Holdout mù, trước và sau trọng tài, tập chung | Bài có số sai 13,2% xuống 9,9%; loại sự kiện 21,7% xuống 18,1% | n = 91 và 83 |
| Holdout mù, tập trọng tài | LNST 16,0% xuống 1,2%; doanh thu 19,5% xuống 2,4%; tăng trưởng 24,3% xuống 2,7% | Người chấm cùng họ |
| Đồng thuận hai người chấm | Số liệu 87–99%; loại sự kiện 83% (kappa 0,81); chiều 82% (kappa 0,68) | Người chấm là LLM |

Lỗi đặc trưng gồm nhầm kế hoạch với thực tế (38 ca), sai loại sự kiện (35), sai kỳ (21). Có ca chưa bắt được, ví dụ số nộp ngân sách 203.750 tỷ của VIC bị trích thành LNST.

**NLI.** Nhóm thử dùng NLI làm cổng chất lượng với BKAI cho tiếng Việt và DeBERTa [17] cho tiếng Anh. Con số "100% đúng dương" của V1 là hệ quả của ngưỡng; riêng BKAI chỉ cho 89,45% và 77,22%. Ở V2, chấm mù 339 bài cho thấy khoảng 87% số bài bị bộ lọc loại thực ra hữu ích. Vì vậy NLI không còn là bộ lọc chính; ở V2.3 nó không loại bài hữu ích nào, việc lọc dựa vào LLM.

## 7.5. Gom cụm

Gom cụm dùng để đếm độ chú ý, tránh lặp sự kiện trong fact sheet. Jaccard ở V1 thất bại vì hai bài cùng sự kiện viết khác chữ. Bản offline của V2 nhìn tương lai. Thiết kế cuối là online theo mã: chỉ so với bài đầu và bài mới nhất của cụm, cụm sống tối đa 36 giờ, nên chỉ dùng thông tin đã có.

Đánh giá dùng 420 cặp bài cùng mã cách nhau tối đa 36 giờ, lấy mẫu phân tầng từ 54.118 cặp, mọi số có trọng số nghịch đảo xác suất chọn; hai LLM chấm độc lập, đồng thuận 393/420, kappa 0,89. Sáu mô hình embedding hòa nhau về AUC nhận tin trùng (0,948–0,971, mọi KTC chênh lệch chứa 0); bge-m3 [16] được chọn vì tốt nhất ở phân loại loại tin (macro-F1 0,646). Bảng 20 cho thấy thay đổi chắc chắn là bỏ luật chặn theo loại tin, không phải đổi mô hình. Ngưỡng 0,787 chọn trên chính 420 cặp nên lạc quan: mức tăng F1 +0,11 trong mẫu còn +0,052 khi kiểm chéo ngoài mẫu, hơn bản cũ ở 84% số lần chia.

: Bảng 20. Cấu hình gom cụm trên 420 cặp.

| Cấu hình | Precision | Recall | F1 | ΔF1 [KTC 95%] |
|:--------|:--|:--|:--|:------|
| V2.2: BKAI, 0,75, có luật | 0,854 | 0,537 | 0,659 | |
| BKAI, 0,75, bỏ luật | 0,852 | 0,583 | 0,692 | +0,032 [+0,010; +0,055] |
| BKAI tách từ, 0,75, bỏ luật | 0,796 | 0,741 | 0,767 | +0,109 [+0,049; +0,175] |
| **bge-m3, 0,787, bỏ luật** | 0,800 | 0,732 | 0,765 | **+0,108 [+0,046; +0,171]** |
| bge-m3, 0,819, bỏ luật | 0,885 | 0,661 | 0,757 | +0,099 [+0,042; +0,159] |

V2.3 có 32.629 cụm, 29,4% bài nằm trong cụm từ 2 bài. Dựng lại ground truth làm 6.974 mẫu (8,8%) đổi nội dung ý được chọn, còn head 1 đổi không đáng kể (ΔMCC −0,0023 / −0,0030 / −0,0042, KTC chứa 0). So sánh "24,98% so với 3,3%" trong tài liệu cũ dùng hai mẫu số khác nhau (tỷ lệ bài so với tỷ lệ cụm), nên không trích.

## 7.6. Thời điểm

Bảng 21 cho quy tắc gán phiên. Độ chú ý truyền thông tính lũy tiến từ 14:15 phiên trước tới 14:15 hôm nay. Tin của mẫu là bài có phiên hiệu lực trong $t-4$ đến $t$, có assert 0 bài đăng sau 14:15 ngày $t$. Trên V2.3, cả bản canonical và bản sẵn sàng đều 0 vi phạm. Một đợt kiểm toán thời điểm ở V2.1 đạt 7/7 phép thử.

: Bảng 21. Gán phiên hiệu lực cho bài báo. Số bài trên V2.3 sẵn sàng.

| Giờ đăng | Phiên | Bài |
|:--------|:-------|:--|
| Ngày giao dịch, đến 08:45:00 | Mở cửa cùng ngày | 2.416 |
| Ngày giao dịch, 08:45:01–14:15:00 | Trong phiên cùng ngày | 6.966 |
| Ngày giao dịch từ 14:15:01, và ngày nghỉ | Mở cửa phiên kế tiếp | 11.522 |

## 7.7. Đặc trưng

Head 1 nhận 18 cột độ phủ tin: 17 cột của một phiên từ bảng độ chú ý (số bài, tỷ lệ hữu ích, số nguồn, HHI nguồn, cụm lớn nhất, tốc độ tin 30 và 60 phút, cờ có tin kết quả, sự kiện doanh nghiệp, nợ) và số bài trong 5 phiên. Mẫu không có dòng độ chú ý được điền 0 kèm một cờ phân biệt. 51,0% mẫu có tin trong 5 phiên, 23,5% mẫu có dòng độ chú ý. Mỗi bài có 11 số liệu kèm mặt nạ và embedding 1024 chiều, chỉ dùng trong các thí nghiệm đọc từng bài. Lớp giải thích có 27 đặc trưng tin (độ chú ý, tiền lệ, lịch sử sắc thái), không vào head 1.

## 7.8. Giá trị dự báo

Ba nhóm thí nghiệm đo giá trị của tin cho head 1, với LightGBM tham số cố định, 5 seed, bootstrap khối 5 phiên [5]. Mốc MCC là 0,0642 / 0,0176 / 0,0286 trên nhãn v4 (Bảng 22). Không biến thể nào thắng cả 3 fold. Hình 8 giải thích vì sao: tin khớp với giá quá khứ gấp 3–6 lần mức dự báo được, và tín hiệu tắt từ phiên $t+1$. Điều này phù hợp với nghiên cứu cho thấy nội dung báo chí vừa phản ánh biến động đã xảy ra, vừa chỉ tạo áp lực ngắn rồi đảo chiều [10]. Tin qua đêm có chênh lệch tích cực trừ tiêu cực +0,401 điểm phần trăm ở khoảng trống mở cửa, nhưng phần mua được chỉ +0,225 trong phiên, nhỏ hơn chi phí một vòng mua bán.

: Bảng 22. ΔMCC khi thêm hoặc bỏ tin so với mốc, KTC 95%.

| Biến thể | F2023 | F2024 | Fval |
|:------|:------|:------|:------|
| Bỏ nhóm độ chú ý | −0,0077 [−0,0160; +0,0006] | +0,0014 [−0,0040; +0,0071] | +0,0103 [−0,0099; +0,0296] |
| Thêm 14 cột nội dung LLM | −0,0016 [−0,0097; +0,0068] | +0,0047 [−0,0027; +0,0114] | −0,0039 [−0,0185; +0,0108] |
| Thêm 32 thành phần embedding | +0,0005 [−0,0093; +0,0104] | +0,0059 [−0,0024; +0,0141] | −0,0262 [−0,0476; −0,0074] |
| Thêm 4 cột chọn sau khi xem số | +0,0001 [−0,0073; +0,0076] | +0,0063 [+0,0007; +0,0121] | −0,0029 [−0,0217; +0,0158] |

![Hình 8. IC Spearman theo ngày của năm tín hiệu tin với lợi suất ở các khoảng thời gian, train và val.](fig/p2_news_ic.png){width=15cm}

Riêng tin xấu có hai kết quả có ý nghĩa. Tin pháp lý trong 5 phiên có excess −0,62 điểm phần trăm [−1,07; −0,13] và tỷ lệ DOWN cao hơn 7,6 điểm trên train và val; theo vụ là −0,93 [−1,46; −0,42]. Giả thuyết này được cố định trước rồi kiểm **một lần trên test** ngày 21/10, trước khi đóng băng, cho riêng thước đo theo vụ: −1,738 [−2,704; −0,765], hai thước đo phụ cùng dấu nhưng KTC chứa 0. Không lựa chọn mô hình nào dùng kết quả này, nhưng cần ghi rõ test đã được xem một lần cho giả thuyết đó. Thông báo tòa án trên HOSE có excess −2,46 [−3,58; −1,51] trên train và val (19 vụ, 8 mã, placebo $p < 0{,}001$). Khi thêm cờ rủi ro vào head 1, mọi ΔMCC đều chứa 0 và đối chứng hoán vị cho thấy thay đổi là nhiễu do thêm cột. Vì các cờ này phủ dưới 2,5% mẫu, nhóm không thêm vào head 1 mà ưu tiên chúng cho head 2.

## 7.9. Hạn chế và phần vào mô hình

Head 1 dùng 18 cột độ phủ và 5 số liệu tin trong bảng an toàn; bản chạy thật bỏ 5 số liệu này. Head 2 dùng nội dung tin, cơ chế tác động và dữ kiện rủi ro. Hạn chế chính: loại sự kiện vẫn sai khoảng 18% trên holdout; không có cột kỳ báo cáo nên lẫn quý, 6 tháng, lũy kế; lẫn số kế hoạch với số thực tế; gom cụm có recall trần khoảng 0,85; phủ tin lệch giữa các mã (133 tới 1.181 bài); tin của VCB, BID, CTG rất ít giai đoạn 2020–2022. Các vấn đề về giờ đăng nêu ở mục 12.

# 8. Tích hợp: ground truth và gói huấn luyện

## 8.1. Ba dòng phiên bản

Dữ liệu huấn luyện đi qua ba dòng phiên bản dùng tên trùng nhau (Hình 9). Dòng A là bản train đầu với lời giải thích theo khuôn tất định. Dòng B là ground truth do LLM viết, dựng trên bản v5 của dòng A và giữ nhãn, chia tập. Dòng C là các gói giao cho huấn luyện, mỗi gói ghép một bản ground truth. Vì thế gói v3 chứa ground truth v8, còn bản train "v4" của dòng A không liên quan tới nhãn v4 của dòng C.

![Hình 9. Ba dòng phiên bản dữ liệu. Mũi tên xám chỉ bản ground truth được đưa vào gói train.](fig/lineage.png){width=16.5cm}

## 8.2. Nhãn

Có đúng hai hệ nhãn. Nhãn gốc lấy ngưỡng cố định ±1 điểm phần trăm trên excess so với trung vị 48 mã, dùng giá điều chỉnh ngược. Nhãn v4 sửa bốn lỗi đo: ngưỡng cố định làm FLAT chỉ đo "ít dao động"; đếm 5 dòng thay vì 5 phiên; giá nguồn cũ có ngày lệch trung vị 0,71 điểm phần trăm; hệ số chuẩn hóa tính cả test. Với $A$ là giá theo thời điểm (phương trình 1):

$$ e_{i,t} = \frac{A_{i,t+5}}{A_{i,t}} - 1 - \operatorname{med}_{j}\left(\frac{A_{j,t+5}}{A_{j,t}} - 1\right), \qquad y_{i,t} = \begin{cases} \text{FLAT} & |e_{i,t}| < k\,\sigma_{i,t}\sqrt{5} \\ \text{UP / DOWN} & \text{còn lại, theo dấu của } e_{i,t}, \end{cases} \qquad (2) $$

với $\sigma_{i,t}$ là độ lệch chuẩn 60 phiên (tối thiểu 20) của lợi suất ngày trừ trung vị cùng ngày, chỉ dùng dữ liệu đến hết $t$. Hằng số $k = 0{,}270749$ fit trên train để giữ đúng tỷ lệ FLAT cũ. Trung vị chỉ tính trên mẫu hợp lệ. Mặt nạ head 1 tắt ở 995 dòng, đều ở train: khoảng 960 dòng đầu 2020 chưa đủ lịch sử và 35 dòng có phiên ngừng giao dịch trong cửa sổ. Nhãn đổi ở 7,19% số dòng hợp lệ, tức 5.656 dòng. Đích hồi quy cắt ở ±15 điểm phần trăm với thang 4,336721, chỉ tính trên train.

: Bảng 23. Hai hệ nhãn. Phân bố theo thứ tự FLAT / DOWN / UP.

| Tiêu chí | Nhãn ±1% (gói v1–v3) | Nhãn v4 (từ gói v4) |
|:---------|:-----------|:-----------|
| Phân bố train | 26,5 / 36,2 / 37,3% | 26,52 / 36,14 / 37,34% |
| Phân bố val | 32,8 / 32,2 / 35,1% | 26,11 / 35,98 / 37,91% |
| FLAT theo 5 nhóm biến động | 35,6% xuống 17,9% | 26,5 / 26,7 / 27,4 / 26,8 / 25,3% |
| FLAT theo mã | 16,4–40,6% | 22,0–31,2% |
| LightGBM, MCC 2023 / 2024 / val | 0,094 / 0,046 / 0,106 | 0,064 / 0,018 / 0,029 |
| LightGBM, AUC UP/DOWN | 0,572 / 0,524 / 0,519 | 0,578 / 0,522 / 0,518 |

MCC giảm nhưng AUC gần như không đổi, nghĩa là MCC cũ phần lớn đến từ lối tắt "ít dao động thì đi ngang". Một phép kiểm độc lập nhãn cũ ngày 17/10 tái lập được 100% với trung vị 48 mã, chỉ 83,91% với VN-Index, xác nhận mốc so sánh là trung vị, không phải VN-Index.

## 8.3. Tầng 1: dữ kiện và fact sheet

Hình 10 cho toàn bộ pipeline. Bảy module (giá, thị trường, tin, BCTC, ngành, ESG, ký ức) sinh dữ kiện không nhìn nhãn, mỗi dữ kiện có đại lượng, giá trị, đơn vị, kỳ, nguồn và chiều. Mỗi module có phép kiểm cắt dữ liệu tại $t$. Khoảng 110 loại câu diễn giải theo quy tắc biến dữ kiện thành tiếng Việt, không có số, không nói tương lai. Tầng này không dùng LLM.

![Hình 10. Pipeline ground truth, số liệu trên gói v4.4.](fig/p2_gt.png){width=16.5cm}

Bộ chọn không nhìn nhãn giữ tối đa 6 ý, tối đa 2 ý mỗi nhóm; lấy ý nổi bật nhất của ba góc nhìn hiện tại, quá khứ, xung quanh nếu mức nổi bật từ 0,5; rồi lấp theo mức nổi bật; nếu mọi ý cùng chiều mà có ý ngược chiều từ 0,3 thì thay ý yếu nhất. Từ v10, dữ kiện pháp lý được ưu tiên ngoài các giới hạn trên. Trên gói v4.4, trung bình 5,959 ý mỗi mẫu; 78.141 mẫu đủ 6 ý; 98,23% có ý ngược chiều; 96,55% đủ ba góc nhìn. Tỷ lệ ý tích cực được chọn gần như không đổi theo nhãn (57,3 / 56,5 / 56,3% cho UP / FLAT / DOWN, theo tài liệu dự án). Fact sheet có trung vị 352 token, p99 485 token theo tokenizer Qwen2.5 [14]. Ví dụ, trích hai trong sáu dòng của một mẫu:

> Mã ACB, phiên 20/01/2025. (xung quanh; +) Nhóm ngân hàng tăng 2,9% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, dòng tiền đang ưu tiên nhóm ngành này. (quá khứ; -) Tỷ lệ tin tiêu cực trong 60 phiên đạt 20,0%, tăng 17,4 điểm % so với trung bình từ 01/2020, sắc thái tin tức về doanh nghiệp đang xấu đi.

## 8.4. Tầng 2: LLM viết lời giải thích

LLM nhận 6 ý đã chọn, câu kịch bản theo nhãn và cờ ngược kịch bản, rồi viết 120–220 từ theo 5 phần: luận điểm chính, bằng chứng, bối cảnh, yếu tố ngược chiều, kết luận. Nhãn được dùng ở tầng này vì lời giải thích là đích của head 2, nhưng dữ kiện đã được chọn khi chưa biết nhãn. Khi nhiều dữ kiện ngược kịch bản hơn thuận, kết luận phải mở đầu bằng một câu thừa nhận cố định. Trên train và val, 30,84% mẫu ở trường hợp này (DOWN 57,91%, UP 26,50%, FLAT luôn không áp dụng).

Trước khi chốt, nhóm thử nhiều mô hình cho tầng này (theo tài liệu dự án): Gemini 3.8 Flash Low đạt 97,0% trên 300 mẫu; một mô hình mở cỡ lớn đạt 80% và bịa số 2/10 mẫu; Claude Sonnet đạt 20% vì viết quá dài; Qwen3.5 chạy tại chỗ đạt 47,9% trên 48 mẫu. Mẫu trượt được viết lại, trượt tiếp thì dùng khuôn dự phòng. Trên gói v4.4 có 77.663 mẫu viết lần đầu, 1.572 mẫu viết lại, 441 mẫu dùng khuôn; mẫu dùng khuôn không làm đích huấn luyện.

## 8.5. Bộ kiểm C1–C10

Bộ kiểm chạy bằng code (Bảng 24). Cần phân biệt: các số head 2 trên val, test và dữ liệu thật ở báo cáo Giai đoạn 3 dùng **C1–C7**; ground truth v10–v12 được kiểm bằng bộ mở rộng tới C8–C10. Kiểm tổng thể trên gói v4.4: cờ đạt ở 99,674% toàn bảng. Chạy lại C1–C7 trên 65.247 dòng train và val được 99,623%, trùng cờ đã lưu ở mọi dòng. Tỷ lệ 100% trong mặt nạ head 2 là hiển nhiên, vì mặt nạ yêu cầu đạt kiểm. C2 chỉ kiểm chuỗi con nên 2 mẫu có hai tiêu đề lọt qua; C3 so chuỗi số, không kiểm số có gắn đúng đại lượng không; C7 chỉ kiểm câu mở đầu và không áp cho FLAT. Bộ kiểm vì vậy đo hình thức và độ bám số, gần với hướng đo độ trung thành của lời giải thích [19, 20] nhưng chưa ở mức từng mệnh đề.

: Bảng 24. Bộ kiểm lời giải thích.

| Mã | Tên | Điều kiện đạt | Từ bản |
|:-|:---|:---------------|:-|
| C1 | Cấu trúc | Mở đầu đúng tiêu đề, đủ 5 mục đúng thứ tự | v7 |
| C2 | Tiêu đề | Chuỗi tiêu đề khớp nhãn có mặt trong văn bản | v7 |
| C3 | Con số | Mọi số có trong dữ kiện, ngày phiên hoặc câu kịch bản | v7 |
| C4 | Mã | Không nhắc mã khác trong rổ, trừ khi dữ kiện có | v7 |
| C5 | Từ cấm | Không có "sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo", "do tin" | v7 |
| C6 | Độ dài | 100–280 từ | v7 |
| C7 | Trung thực | Nếu ngược kịch bản, kết luận mở đầu bằng câu thừa nhận | v7 |
| C8 | Rủi ro | Dữ kiện có thẻ rủi ro phải được nhắc tới | v10 |
| C9 | Văn phong | Không dính 8 mẫu khẳng định quá mức (nhân quả, tất định, "kỷ lục"...) | v11 |
| C10 | Cơ chế bịa | Không dùng từ như "thoái vốn", "chốt lời" khi dữ kiện không có | v11 |

## 8.6. Các phiên bản ground truth

Bảng 25 liệt kê các phiên bản. Cột "Viết lại" là số lời giải thích đổi so với bản trước. Tỷ lệ đạt đo bằng bộ kiểm của đúng bản đó. Số toàn bảng của v10 và v11 theo tài liệu dự án.

: Bảng 25. Các phiên bản ground truth.

| Bản | Ngày | Thay đổi chính | Lý do | Viết lại | Đạt |
|:---|:---|:---------------|:-------------|:---|:---|
| v1 | 12/10 | Khuôn tất định, nhãn ±1% | Lần đóng gói đầu | 79.676 | Chưa có bộ kiểm |
| v2, v3 | 15/10 | Fact sheet Vietcap và MD&A; v3 trùng giá trị v2 | 9 ô BCTC làm macro-F1 val giảm | Không ghi; 0 | Không có |
| v4 | 15/10 | Bỏ câu lợi suất tương lai, bỏ số 0 ảo | Nhãn rò vào 100% lời giải thích | 79.676 | 9/9 tiêu chí |
| v5 | 16/10 | Bỏ MD&A mâu thuẫn, bỏ 5 cột bẩn | Kiểm toán 16/10 | 4.553 | 0 dòng "0 VND" |
| v6 | 17/10 | Làm lại chữ: giá thô, tin V2.2, ESG strict | Giá điều chỉnh ngược lộ tương lai ở 91,7% mẫu train | 79.676 | 0 vi phạm |
| v7 | 18/10 | Hai tầng, 7 module, bộ chọn 6 ý, LLM viết | Cần văn chuyên gia, có chọn lọc | 79.676 | 99,7% |
| FINAL | 18/10 | Gộp số của v6 và chữ của v7 | Cần một bảng train | 0 | Như v7 |
| v8 | 21/10 | Tin V2.3, gom cụm bge-m3 | F1 cặp tin 0,66 lên 0,77 | 6.974 | 99,6% |
| v9 | 21/10 | Theo nhãn v4 | Tiêu đề cũ theo nhãn cũ | 5.656 | 99,6% |
| v10 | 22/10 | Ưu tiên rủi ro pháp lý, thêm C8 | 801 mẫu thiếu tin pháp lý | 1.499 | 99,6% |
| v11 | 22/10 | Siết văn phong, thêm C9, C10 | Khoảng 13,5% câu quá chắc chắn, 3% bịa cơ chế | 17.316 | 99,7% |
| **v12** | 22/10 | Bỏ MD&A thủ tục, dữ kiện độ rộng tự mâu thuẫn | 3.378 fact sheet có MD&A rỗng nội dung | 3.441 | 99,67% |

## 8.7. Gói huấn luyện và chia tập

Bảng 26 liệt kê các gói. Mặt nạ head 2 yêu cầu đạt kiểm, không dùng khuôn và tổng token không quá 960, chừa 64 token trong ngân sách 1.024. Gói v4 tạm tắt các mẫu đổi nhãn, nên chỉ còn 73.691 mẫu. Trên v4.4, trong 489 dòng bị tắt có 441 dòng dùng khuôn, 260 dòng trượt kiểm và 53 dòng vượt ngân sách (các nhóm chồng nhau). Thêm 15 cột từ dữ liệu tự doanh, thỏa thuận, room và lịch cơ cấu chỉ số, lùi 1 phiên, làm AUC giảm 0,0085 và không fold nào tốt hơn, nên không dùng.

: Bảng 26. Các gói dữ liệu huấn luyện.

| Gói | Ngày | Cột | Thay đổi | GT | Mặt nạ head 2 |
|:---|:---|:-|:---------------|:---|:---|
| v1 | 19/10 | 120 | Bảng từ GT FINAL, thêm 7 nhóm token | FINAL | 79.334 |
| v2 | 19/10 | 120 | Bỏ cột giá rò rỉ và đặc trưng mức, sửa media giả ở 79,4% dòng | FINAL | 79.334 |
| v3 | 21/10 | 120 | Tin làm sạch, embedding bge-m3 thay BKAI | v8 | 79.331 |
| v4 | 21/10 | 127 | Nhãn v4 và 7 cột mới | v8 | 73.691 |
| v4.1 | 21/10 | 127 | Viết lại 5.656 mẫu đổi nhãn | v9 | 79.322 |
| v4.2 | 22/10 | 127 | Ưu tiên rủi ro | v10 | 79.302 |
| v4.3 | 22/10 | 127 | Siết văn phong | v11 | 79.267 |
| **v4.4** | 22/10 | 127 | Sạch MD&A. **Bản chính thức** | v12 | **79.187** |
| v4.4 mở rộng | 26/10 | 142 | Thêm 15 cột, không được chọn | v12 | 79.187 |

Chia tập theo thời gian, embargo 5 phiên đúng bằng độ dài nhãn, không đổi từ gói đầu tới gói cuối (Bảng 27). Dòng embargo không bao giờ được dùng. Trong mỗi fold phát triển, 10% ngày cuối là inner để chọn tham số, phần fit kết thúc trước inner 5 phiên.

: Bảng 27. Chia tập trên gói v4.4.

| Tập | Khoảng ngày | Phiên | Số mã | Dòng | Mặt nạ head 2 |
|:---|:---------|:--|:--|:---|:---|
| Train | 02/01/2020 – 31/12/2024 | 1.250 | 48 | 59.889 | 59.530 |
| Embargo 1 | 02/01/2025 – 08/01/2025 | 5 | 47 | 235 | 231 |
| Val | 09/01/2025 – 30/06/2025 | 114 | 47 | 5.358 | 5.296 |
| Embargo 2 | 01/07/2025 – 07/07/2025 | 5 | 47 | 235 | 235 |
| Test | 08/07/2025 – 16/09/2026 | 297 | 47 | 13.959 | 13.895 |

Bảng 28 gom 127 cột của bảng cuối. Cột được phép vào mô hình được kiểm bằng danh sách cấm có assert trong code. Từ gói v2 trở đi, các nhóm đặc trưng token nằm ở file riêng, nối theo định danh mẫu.

: Bảng 28. 127 cột của gói v4.4 theo nhóm.

| Nhóm | Số cột | Nội dung | Vào mô hình |
|:----|:-|:----------|:------|
| Khóa | 5 | Mã mẫu, mã, ngày, tập, thời điểm dự báo | Không |
| Nhãn | 3 | Nhãn chiều, excess, lợi suất 5 phiên | **Cấm** |
| Nhãn và cờ v4 | 7 | Nhãn cũ, excess cắt, sigma, mặt nạ, cờ khóa trần sàn, nhãn tuyệt đối, ngày cuối nhãn | **Cấm**, trừ cờ khóa để lọc khi tính lãi lỗ |
| Đầu vào số dạng mảng | 4 | Cửa sổ 60 × 5, 6 ô an toàn và mặt nạ, macro 12 ô | 6 ô vào head 1; cửa sổ cho mô hình chuỗi; macro 12 ô không dùng |
| BCTC | 10 | Định danh kỳ, ngày, hash, tuổi, tăng trưởng LNST | Không |
| Giá thô phiên $t$ | 10 | Giá, khối lượng, khối ngoại phiên $t$ | **Cấm**, chỉ để viết chữ |
| Tin và độ chú ý | 18 | Cột độ phủ tin | Head 1, qua token |
| ESG | 35 | Định danh, trạng thái, chuẩn hóa, mặt nạ | **Cấm** với head 1 |
| Mã tin | 3 | Danh sách bài, bài chọn, loại sự kiện | Truy vết |
| Đích và kiểm duyệt | 7 | Lời giải thích, nguồn, cờ kiểm, kịch bản | Đích head 2 |
| Đầu vào tầng 2 | 5 | Đầu vào LLM, ý đã chọn, góc nhìn | Truy vết |
| Tầng 1 | 15 | 7 đoạn chữ, 7 số đếm, toàn bộ dữ kiện | **Cấm** |
| Fact sheet và mặt nạ | 5 | Fact sheet, số token, cờ từ lạ, mặt nạ head 2 | Fact sheet vào head 2 |

# 9. Chống rò rỉ và kiểm toán point-in-time

## 9.1. Các lớp chặn

Theo khuyến nghị về purge và embargo [2] và các dạng rò rỉ trong khai phá dữ liệu [3], rò rỉ được chặn ở nhiều tầng (Bảng 29). Một lớp đơn lẻ không đủ, vì mỗi lớp chỉ bắt được một kiểu lỗi.

: Bảng 29. Các lớp chống rò rỉ.

| Lớp | Cách làm |
|:----|:---------------|
| Thời điểm dự báo | Cố định 14:45 cho mọi nguồn |
| Giá | Giá tự dựng neo phiên đầu; đặc trưng chỉ dùng tỷ lệ; chữ dùng giá thô phiên $t$ |
| Sổ lệnh, khối ngoại | Số cuối ngày không dùng cùng ngày, lùi 1 phiên |
| Tin | Đăng trước 14:15 ngày $t$; cụm online; nhãn cụm hậu nghiệm cấm làm đầu vào |
| Vĩ mô | Ngày khả dụng từng dòng; chuỗi Mỹ chỉ dùng $d < t$ |
| BCTC | Ngày khả dụng không muộn hơn thời điểm dự báo; số quý trước chỉ dùng khi đã công bố |
| BCTN và ESG | Chỉ báo cáo xác minh, hiệu lực từ phiên sau ngày công bố |
| Nhãn quá khứ | Nhãn biết sau 6 phiên; ký ức sự kiện biết từ phiên $e + 21$ |
| Đầu vào mô hình | Danh sách cột cấm có assert: nhãn, excess, lời giải thích, kiểm duyệt, mặt nạ, giá thô $t$, ESG, BCTC |
| Chia tập | Theo thời gian, embargo và purge 5 phiên, không kiểm chéo ngẫu nhiên |
| Chọn mô hình | Trên inner; val chỉ để chấm; test khóa tới khi đóng băng |
| Khóa dữ liệu | Kiểm hash bảng train trước khi nạp |

## 9.2. Sổ lệnh và khối ngoại

Tám cột mất cân bằng sổ lệnh, cỡ lệnh và khối ngoại là số chốt cuối ngày nên lúc 14:45 chưa công bố. Hai tài liệu trong dự án từng hiểu khác nhau; bằng chứng nghiêng về cách hiểu chặt, vì thống kê đặt lệnh còn bị nhà cung cấp sửa sau ngày giao dịch (mục 3.4). Nhóm dựng hai biến thể: bỏ hẳn, hoặc lùi 1 phiên. Head 1 cuối dùng biến thể lùi 1 phiên, có 55 dòng không có phiên liền trước. Một phép kiểm độc lập cho thấy cột sổ lệnh tự tính từ nguồn khác khớp cột đã lùi với Spearman 0,99 trên 79.102 dòng; nếu lệch 1 phiên chỉ còn 0,89 (theo tài liệu dự án).

## 9.3. Kết quả kiểm toán

Bảng 30 tóm tắt các phép kiểm đã chạy và phạm vi thực sự của chúng.

: Bảng 30. Kiểm toán point-in-time.

| Nguồn | Phép kiểm | Kết quả | Phạm vi |
|:----|:---------|:-----|:--------|
| Giá | Cắt cụt 200 mẫu, sai số $10^{-9}$ | 0 sai lệch | Không phủ bước hợp nhất |
| Vĩ mô | Cắt cụt 200 phiên, 5.600 giá trị; nhiễu đối kháng | 0 lệch; 0 đổi | Pipeline 12 cột, không phủ 8 cột tổng hợp cũ |
| Vĩ mô | Mô hình chỉ dùng mặt nạ và tuổi | **Không đạt**, AUC tới 0,5390 | Đã loại các cột này |
| BCTC | Ngày khả dụng so với thời điểm dự báo | 0 vi phạm, theo tài liệu dự án | Đúng với ngày trong sổ; 95,2% dòng dùng ngày đồng thuận |
| BCTC | Backtest ngày đồng thuận trên kỳ đã xác minh | 0 kỳ sớm trên 53 kỳ | Mẫu nhỏ |
| ESG | Phiên hiệu lực so với ngày dự báo | 0/63.252 | Đúng với ngày trong sổ; ngày SSC không có giờ |
| Tin | Giờ đăng so với mốc 14:15 | 0 vi phạm trên V2.3 | Giờ đăng có thể không chính xác |
| Ground truth | Nhiễu dữ liệu sau $t$, 30 mẫu mỗi module | 0 đổi sau khi kiểm lại một ca lỗi của bộ kiểm | Lấy mẫu |
| Nhãn | Embargo 5 phiên | 0 vi phạm | Theo tài liệu dự án |
| Dữ liệu thật | Dựng lại fact sheet với dữ liệu đến đúng ngày | 47 + 47 tờ y hệt | Hai phiên |

Một thí nghiệm ở báo cáo Giai đoạn 3 cho thấy các lớp này quan trọng ra sao: cùng mô hình và đặc trưng, chỉ đổi sang chia ngẫu nhiên làm AUC tăng từ 0,546 lên 0,877. Tất cả các phép ở Bảng 30 chứng minh việc ghép dữ liệu đúng với ngày đã ghi, không chứng minh ngày đó đúng. Phần còn lại của rủi ro nằm ở mục 12.

# 10. Đánh giá chất lượng tổng hợp

Bảng 31 tổng kết theo nguồn. Cột cuối cho thấy hai nguồn chất lượng cao nhất về đầu vào số là giá và vĩ mô, trong khi BCTC và ESG chỉ tin được ở dạng đã đối chiếu.

: Bảng 31. Tổng kết theo nguồn.

| Nguồn | Phép kiểm mạnh nhất | Kết quả | Head 1 | Head 2 |
|:---|:--------|:--------|:--|:----|
| Giá | So hai nguồn từng ô | OHLC khớp 98,6–99,99% | 29 cột; bản thật 28 | Dữ kiện chữ |
| Vĩ mô | Cắt cụt, đối chiếu FRED | Đạt trên 12 cột; 2 nhóm suy giảm | 23 cột; bản thật 15 | Dữ kiện chữ |
| BCTC | OCR so Vietcap | 67,4% ô khớp, nên dùng số API | 0 | Số Vietcap, MD&A |
| ESG | Đối chiếu tay với PDF | 25/66 ý sai; có/không 14/14 đúng | 0 | Chữ, ưu tiên thấp |
| Tin | Holdout mù, chấm cặp | Loại sự kiện sai khoảng 18% | 23 cột; bản thật 18 | Nội dung, rủi ro |

Tổng số cột head 1 là 79 gồm thêm 3 cột lịch và 1 cột ngành. Bảng 32 và Bảng 33 liệt kê các lỗi lớn. Bảng 34 ghi các tuyên bố trong tài liệu cũ đã được đính chính, để người đọc tài liệu nội bộ không dùng lại.

: Bảng 32. Các lỗi lớn đã sửa.

| Lỗi | Quy mô | Sửa ở |
|:--------|:------|:--|
| Câu lợi suất tương lai trong lời giải thích | 100% bài ở v1–v3 | GT v4 |
| Giá điều chỉnh ngược trong chữ | 91,7% mẫu train lệch trên 1% | GT v6 |
| Slot giá trong vector số rò tương lai | IC −0,058 train, 0,000 val | Gói v2 |
| Độ chú ý giả do phép chia 0/0 | 3 cột, 79,4% dòng | Gói v2 |
| Gom cụm tin nhìn tương lai | 5.901 bài | Tin V2.1 |
| Lỗi đo của nhãn | Bốn lỗi, 5.656 dòng đổi | Nhãn v4 |
| Sót tin pháp lý trong fact sheet | 801 mẫu | GT v10 |
| Văn khẳng định, bịa cơ chế | 17.316 mẫu viết lại | GT v11 |
| MD&A thủ tục | 3.378 fact sheet | GT v12 |
| MD&A mâu thuẫn Vietcap | 69 kỳ, 4.553 dòng | GT v5 |
| Lẫn đơn vị trong cột OCR | 173 kỳ, 25 mã | Không sửa cột gốc; thêm cờ, dùng số API |
| Kỳ KDH gõ tay | 4 kỳ, chưa vào train | Gỡ |

: Bảng 33. Các vấn đề còn mở.

| Vấn đề | Quy mô | Ảnh hưởng |
|:--------|:------|:------|
| Chữ ngược chiều giá thật do viết "tăng giá" cho nhãn so sánh | 6,9% mẫu GT | Lớp hiển thị đã đổi tiêu đề, thân bài chưa viết lại |
| Câu kịch bản còn ghi "≥ 1 điểm %" của nhãn cũ | Mọi mẫu | Chưa đo |
| Số HĐQT trong fact sheet | 25/66 ý sai trên mẫu | Chưa sửa |
| Ngày công bố đồng thuận chưa kiểm PDF | 1.061 kỳ | Có thể lệch ngày |
| Kỳ không có ngày công bố | 105 kỳ | Không dùng, có dòng phải dùng BCTC cũ |
| HSG, SBT lệch niên độ | 237 ô lệch | Fact sheet có thể sai kỳ, chưa kiểm |
| Số Vietcap có thể hồi tố | 183 ô | Không phải số tại ngày công bố |
| Số trong đoạn trích MD&A | Chưa đo | Chưa kiểm |
| LNST mẹ của OCR đọc nhầm mã dòng | 220 kỳ | Không vào mô hình |
| 99 mẫu khuôn của v12 chưa viết lại | 99 mẫu | Đang tắt mặt nạ |
| Bản v4.4 chưa nạp DB; DB còn cột rò cũ | Vài bảng | Chỉ dùng bản có hash |

: Bảng 34. Đính chính các tuyên bố trong tài liệu cũ.

| Tuyên bố cũ | Thực tế |
|:---------|:------------|
| 1.226 kỳ cân đối 100% | Hiển nhiên, vì nợ được tính từ tài sản trừ vốn |
| 110/110 lượt đạt | File còn lưu: 725 đạt, 490 bị gắn cờ trên 1.215 kỳ |
| 0% số 0 ảo, 676/676 kỳ sạch | Phép kiểm chỉ xem có số khác 0; sau đó phát hiện 22 kỳ số 0 giả |
| 420 PDF là BCTN | Nhiều khả năng là BCTC theo quý; BCTN thật 283 |
| 225 BCTN đã xác minh ngày | Chủ yếu là ngày ký; đúng là 267/283 |
| Đo ablation ESG có lợi | Không có script, log hay file kết quả; không dùng |
| 99,43% căn cứ ở ngưỡng 85% | Ngưỡng thật là 0,35 trùng tập từ |
| 43% fact sheet có chữ ESG | 43,1% là có dữ kiện ESG trên mọi tập; train và val 39,2%; theo từ khóa khoảng 27–30% |
| NLI 100% đúng dương | Hệ quả của ngưỡng; bộ lọc loại nhầm khoảng 87% số bài nó loại |
| Tin V1 sạch tuyệt đối | Bước sau loại thêm 8.153 bài |
| Danh sách 48 mã trong một tài liệu tổng hợp | Lệch 9 mã so với danh sách thật; báo cáo dùng danh sách thật |

# 11. Thảo luận

**D1, độ tin cậy.** Bài học lớn nhất là phép kiểm phải độc lập với thứ được kiểm. Các số đẹp nhất của dự án (100% cân đối, 0% số 0 ảo, 100% đúng dương) đều đến từ phép kiểm tự thỏa mãn. Các phép thực sự phát hiện lỗi đều so với một nguồn khác: OCR với API, tóm tắt với PDF, một nhà cung cấp với nhà cung cấp kia, nhãn của người chấm mù với LLM. Quy mô lỗi lộ ra khi đó lớn hơn nhiều so với tự đánh giá: 67,4% ở OCR và 38% ý sai ở dòng tóm tắt ESG.

**D2, thời điểm.** Ngày công bố là dữ liệu khó nhất trong dự án và không nhà cung cấp nào cho sẵn một cách đáng tin. Hướng chấp nhận được là chọn sai về phía muộn: lấy ngày muộn nhất của hai nguồn, lấy phiên sau ngày công bố, bỏ qua khi xung đột. Cách này mất một phần tín hiệu sớm nhưng không tạo rò rỉ. Tuy vậy, bài học của đợt tổng hợp là kiểm tra phải phủ mọi đường đi của dữ liệu: phép cắt cụt vĩ mô rất chặt, nhưng 8 cột tổng hợp cũ đi đường khác nên không được phủ.

**D3, vai trò của nguồn.** Kết quả nhất quán qua các nguồn là thêm dữ liệu không đồng nghĩa với thêm tín hiệu. BCTC đạt 0/22, ESG đạt 0/3 fold, tin không thắng biến thể nào, macro chưa chứng minh được giá trị, và chỉ giá cùng luồng lệnh đóng góp đo được ở báo cáo Giai đoạn 3. Có ba lý do hợp lý. Nhãn so với trung vị đã trừ phần chung của thị trường, thông tin công khai chậm đã được giá phản ánh, và cỡ mẫu thực của dữ liệu quý và năm rất nhỏ: 25 kỳ × 48 mã hay 283 báo cáo, dù được lặp thành 79.676 dòng. Với kiểm định thiếu sức như vậy, kết luận đúng là chưa phát hiện được tín hiệu, không phải nguồn vô giá trị. Ngược lại, các nguồn này có giá trị rõ cho giải thích, vì tin khớp với biến động vừa xảy ra và BCTC, BCTN cho bối cảnh mà số liệu giá không có.

# 12. Hạn chế và mối đe dọa tính hợp lệ

**Về thời điểm, các phát hiện mới khi tổng hợp báo cáo, chưa có quyết định xử lý.**

- **Sáu trong tám cột macro tổng hợp cũ dùng số cùng ngày theo lịch Mỹ.** Hàm tra lấy dòng ngày $d$ cho mẫu ngày $d$, không có độ trễ. Đối chiếu với Yahoo: DXY khớp cùng ngày ở 99,95% quan sát (n = 1.884), lệch 1 ngày chỉ 4,44%; Brent 100% (n = 1.885), lệch 1 ngày 2,32%. Giá đóng cửa Mỹ có khoảng 03–05 giờ sáng hôm sau, sau 14:45 của ngày $d$. Ba cột đo trực tiếp, cột US10Y suy ra từ cùng file và cách tra, cột tỷ giá trùng Yahoo nhưng giờ chốt chưa xác minh, cột chỉ số căng thẳng tính từ các cột trên. Hai cột còn lại dùng giá đóng cửa Việt Nam. Bản 79 cột đã chấm test có các cột này, bản chạy thật không có, nhưng lý do bỏ là hết nguồn. Ảnh hưởng riêng chưa đo; chỉ số gián tiếp là chênh lệch dev giữa hai bản −0,0019 [−0,0059; +0,0025], đã gồm cả việc bỏ 6 cột khác. Macro giống nhau cho mọi mã trong ngày và nhãn so trong cùng ngày, nên tác động được kỳ vọng nhỏ. Nếu có ảnh hưởng, số test hơi lạc quan, nên không làm yếu kết luận "chưa chứng minh được kỹ năng".
- **Fact sheet tính khối ngoại gồm phiên $t$.** Cộng dồn 5 và 20 phiên không lùi, trong khi head 1 lùi 1 phiên. Dữ kiện này có ở 8,5% fact sheet train và val (n = 64.826); room ngoại phiên $t$ có ở 11,0%. Ví dụ FPT phiên 30/10/2026 ghi −22,8%, lùi đúng ra −23,1%. Đây không phải nhìn tương lai so với kết quả và không ảnh hưởng dự báo, nhưng chưa đúng với cam kết chỉ dùng dữ kiện trước 14:45.
- **Bước hợp nhất dùng thông tin sau $t$ ở hai chỗ**, suy ra từ đọc code, chưa đo. Khi hai nguồn lệch giá, luật ưu tiên nguồn có giá đóng cửa bằng tham chiếu phiên sau, áp vào 1.375 dòng năm 2020–2021. Biên độ giá thiếu có thể lấy từ dòng sau.
- **Giờ đăng tin ở biên.** Trong 22 bài chỉ có ngày, 18 bài vẫn gán mở cửa cùng ngày (4/6 bài ở tập sẵn sàng), dù tài liệu nói đã xử lý. Có 1.488 bài giờ tròn và 482 bài trước 05:00 ở bản canonical. Một phép đếm thấy 168 bài sáng chứa từ khóa kết phiên, trong khi cờ nghi nhìn trước chỉ có 7 bài. Với bài ở ngày cuối của lịch phiên, cần phiên kế tiếp mà lịch có thể chưa có: lịch tin từng thiếu ngày nghỉ 2026 và được sửa ở V2.1, nhãn cụm của 36 giờ cuối có thể chưa đủ. Hồ sơ không có số đo cho trường hợp này.
- **Giá đóng cửa coi như biết lúc 14:45**, trong khi phiên đóng cửa lúc 15:00 và dữ liệu ngày tải từ 18:00. Đây là giả định chung của dữ liệu, chưa đo bằng dấu thời gian. Nến 1 phút từ 27/07/2026 có thể dùng để kiểm sau này.
- **Hai lần chạm vùng test trước khi đóng băng.** Giả thuyết tin pháp lý đã kiểm một lần trên test (mục 7.8). Phép đo giá trị macro dùng fold 2025–2026 (mục 4.6). Cả hai không dùng để chọn mô hình, nhưng test không còn hoàn toàn nguyên vẹn về mặt thủ tục.

**Về dữ liệu chạy thật.**

- Tin giai đoạn 26/09–21/10/2026 không có trong DB nên số bài 5 phiên đếm thiếu cho phiên 22–23/10; luồng tin sống dừng ở 28/10 khi kiểm ngày 31/10, nên phiên 29 và 30/10 có thể thiếu tin, chưa đo ảnh hưởng.
- Cột sở hữu nước ngoài thiếu ở các phiên 16, 23, 26/10. BCTC trong fact sheet dừng ở đa số Q2/2026, kết quả quý 3 chỉ vào qua tin. Sự kiện rủi ro HOSE đến 02/10/2026. Hai cột lãi suất đóng băng từ phiên train cuối.
- Dựng lại đặc trưng cho phiên mới khớp 61/62 cột với bản train; cột số bài 5 phiên lệch 0,5% dòng. Bản chạy thật không có số test riêng.

**Về chọn mẫu và tổng quát hóa.** Vũ trụ là các mã lớn đang giao dịch, không có mã hủy niêm yết. Chuỗi khoảng 6,7 năm, mỗi ô ngành × cú sốc có rất ít đợt. Hằng số $k$ và scaler token fit trên toàn bộ train nên fold 2023, 2024 nhìn trước nhẹ ở khâu định nghĩa. Tiêu chí lọc chất lượng chữ ESG và regex được chỉnh trên toàn bộ 2020–2025, nên lộ nhẹ ở khâu thiết kế.

**Về kiểm chứng.** Mọi đánh giá tin dùng LLM, chưa có người chấm thật. Kiểm tay ESG chỉ trên 20 dòng. Tỷ lệ OCR 98,4% và 93,5% đo trên ba tài liệu dùng để sửa lỗi. Một số bước do tác nhân AI chạy và tự báo cáo. Một số file kết quả gốc không còn, nên các số đó chỉ ở mức theo tài liệu. Dữ liệu chưa được người ngoài nhóm kiểm độc lập.

# 13. Kết luận

Giai đoạn 2 đã xây dựng được một kho dữ liệu năm nguồn có truy vết, có ngày khả dụng và có kiểm thử, gồm 81.744 dòng giá, 14 chuỗi vĩ mô, 1.226 kỳ BCTC, 283 BCTN và 20.904 bài tin dùng được, hội tụ thành bảng huấn luyện 79.676 mẫu, 127 cột và 79.187 lời giải thích đạt kiểm. Ba câu hỏi được trả lời như sau. Về độ tin cậy, phép kiểm độc lập cho kết quả thấp hơn nhiều so với tự đánh giá, nên số BCTC lấy từ API và ESG chỉ tin ở dạng cờ có căn cứ. Về thời điểm, ngày công bố xác định được cho 1.121 kỳ BCTC và 267 BCTN; phép ghép theo ngày đã kiểm đạt 0 vi phạm, nhưng 95,2% dòng có BCTC dựa vào ngày đồng thuận chưa kiểm PDF, và đợt tổng hợp đã tìm thêm các vi phạm thời điểm. Về vai trò, giá và luồng lệnh là nguồn tín hiệu; BCTC, ESG và phần lớn tin phục vụ giải thích.

Việc tiếp theo gồm quyết định xử lý 6 cột macro và khối ngoại trong fact sheet, sửa dữ liệu HĐQT từ PDF, kiểm MD&A và kỳ của HSG, SBT, đưa bản v4.4 vào DB, bổ sung người chấm thật, và đối chiếu giá với số gốc của sàn.

# Tài liệu tham khảo

::: {custom-style="RefItem"}
[1] S. Gu, B. Kelly, D. Xiu, "Empirical Asset Pricing via Machine Learning," *The Review of Financial Studies*, vol. 33, no. 5, pp. 2223–2274, 2020.
:::

::: {custom-style="RefItem"}
[2] M. López de Prado, *Advances in Financial Machine Learning*. Wiley, 2018.
:::

::: {custom-style="RefItem"}
[3] S. Kaufman, S. Rosset, C. Perlich, O. Stitelman, "Leakage in data mining: Formulation, detection, and avoidance," *ACM Transactions on Knowledge Discovery from Data*, vol. 6, no. 4, pp. 1–21, 2012.
:::

::: {custom-style="RefItem"}
[4] C. R. Harvey, Y. Liu, H. Zhu, "... and the Cross-Section of Expected Returns," *The Review of Financial Studies*, vol. 29, no. 1, pp. 5–68, 2016.
:::

::: {custom-style="RefItem"}
[5] H. R. Künsch, "The Jackknife and the Bootstrap for General Stationary Observations," *The Annals of Statistics*, vol. 17, no. 3, pp. 1217–1241, 1989.
:::

::: {custom-style="RefItem"}
[6] W. K. Newey, K. D. West, "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix," *Econometrica*, vol. 55, no. 3, pp. 703–708, 1987.
:::

::: {custom-style="RefItem"}
[7] Y. Benjamini, Y. Hochberg, "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing," *Journal of the Royal Statistical Society: Series B*, vol. 57, no. 1, pp. 289–300, 1995.
:::

::: {custom-style="RefItem"}
[8] V. L. Bernard, J. K. Thomas, "Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?," *Journal of Accounting Research*, vol. 27, pp. 1–36, 1989.
:::

::: {custom-style="RefItem"}
[9] J. D. Piotroski, "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers," *Journal of Accounting Research*, vol. 38, pp. 1–41, 2000.
:::

::: {custom-style="RefItem"}
[10] P. C. Tetlock, "Giving Content to Investor Sentiment: The Role of Media in the Stock Market," *The Journal of Finance*, vol. 62, no. 3, pp. 1139–1168, 2007.
:::

::: {custom-style="RefItem"}
[11] Y. Xu, S. B. Cohen, "Stock Movement Prediction from Tweets and Historical Prices," in *Proc. ACL*, 2018, pp. 1970–1979.
:::

::: {custom-style="RefItem"}
[12] K. J. L. Koa, Y. Ma, R. Ng, T.-S. Chua, "Learning to Generate Explainable Stock Predictions using Self-Reflective Large Language Models," in *Proc. The Web Conference*, 2024, pp. 4304–4315.
:::

::: {custom-style="RefItem"}
[13] P. Wang, S. Bai et al., "Qwen2-VL: Enhancing Vision-Language Model's Perception of the World at Any Resolution," arXiv:2409.12191, 2024.
:::

::: {custom-style="RefItem"}
[14] A. Yang et al., "Qwen2 Technical Report," arXiv:2407.10671, 2024.
:::

::: {custom-style="RefItem"}
[15] A. Barbaresi, "Trafilatura: A Web Scraping Library and Command-Line Tool for Text Discovery and Extraction," in *Proc. ACL System Demonstrations*, 2021, pp. 122–131.
:::

::: {custom-style="RefItem"}
[16] J. Chen et al., "M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings," arXiv:2402.03216, 2024.
:::

::: {custom-style="RefItem"}
[17] P. He, X. Liu, J. Gao, W. Chen, "DeBERTa: Decoding-enhanced BERT with Disentangled Attention," arXiv:2006.03654, 2020.
:::

::: {custom-style="RefItem"}
[18] Ha et al., "The impact of environmental, social and governance disclosure on stock prices: Empirical research in Vietnam," *Heliyon*, vol. 10, no. 19, e38757, 2024.
:::

::: {custom-style="RefItem"}
[19] N. Y. Siegel et al., "The Probabilities Also Matter: A More Faithful Metric for Faithfulness of Free-Text Explanations in Large Language Models," in *Proc. ACL*, 2024, pp. 530–546.
:::

::: {custom-style="RefItem"}
[20] L. Parcalabescu, A. Frank, "On Measuring Faithfulness or Self-consistency of Natural Language Explanations," in *Proc. ACL*, 2024, pp. 6048–6089.
:::
