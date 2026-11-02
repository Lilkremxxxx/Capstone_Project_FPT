# Dữ liệu nào giúp tăng metric head 1? (research 2026-10-26)

Câu hỏi: đổi model/pipeline không làm metric tăng. Phía DỮ LIỆU còn làm được gì?
Theo yêu cầu của điều phối, file chỉ trả lời 2 câu: **(A) thêm đầu vào số nào cho thị trường Việt Nam** và **(B) có nên đổi đầu ra head 1 khỏi 3 lớp UP/DOWN/FLAT không**. Phần kiến trúc model (graph/GNN/HIST, transfer learning, LLM embedding) đã bỏ.

Cách đọc độ tin cậy: "(tóm tắt)" = số lấy từ phần tóm tắt của bài; "(Bảng N)" = số đọc trực tiếp trong bài; "chưa kiểm được nguồn gốc" = chỉ thấy qua nguồn phụ, chưa mở được bài gốc.

---

## Trả lời ngắn

1. **Mức hiện tại là bình thường.** Với cổ phiếu vốn hoá lớn, kỳ hạn 1–5 ngày, các nghiên cứu nghiêm túc chỉ đạt độ đúng khoảng 51–54% hoặc IC khoảng 0,04–0,05. Dev AUC 0,56 / test 0,52 nằm trong vùng này. Đừng mong dữ liệu mới đẩy AUC lên quá 0,60. Mục tiêu thực tế là thêm khoảng +0,005 đến +0,01 cho mỗi nguồn tốt.
2. **Lưu ý quan trọng:** nhãn là lợi suất **vượt trung vị cùng ngày**, nên mọi biến chung cho cả thị trường (lãi suất liên ngân hàng, tỷ giá, S&P 500 đêm trước, VIX, VN30F, số tài khoản mới, dư nợ margin tổng) gần như bị trừ hết. Ưu tiên biến **riêng theo từng mã**.
3. **Top 5 nguồn dữ liệu mới** (bằng chứng × dễ lấy × hợp mốc 14:45):
   1. Thống kê đặt lệnh hằng ngày theo mã: số lệnh và khối lượng đặt mua/bán (CafeF, có từ 2020).
   2. Mua bán tự doanh của công ty chứng khoán (CTCK) theo mã (CafeF, chỉ có từ khoảng 11/2022).
   3. Giao dịch thoả thuận: khối lượng, và giá thoả thuận chênh bao nhiêu so với giá đóng cửa (CafeF, có từ 2020).
   4. Lịch cơ cấu VN30 / ETF ngoại kèm ước tính khối lượng ETF mua bán.
   5. Dữ liệu trong phiên tới 14:45: giá, khối ngoại, lệnh. Bằng chứng hợp nhất, nhưng không có lịch sử miễn phí, nên **bắt đầu tự thu từ hôm nay**.
4. ~~**Làm trước:** nguồn số 1.~~ **Sửa sau khi kiểm (điều phối, 26/10):** nguồn số 1 **đã có trong data**. `obi5` và `szr5` (`finstar/ohlcv/pipeline/features.py`) được tính từ khối lượng và số lệnh đặt mua / đặt bán cả ngày, tức đúng dữ liệu ThongKeDL. Phần còn mới chỉ là `obc5` (chênh lệch **số** lệnh, hiện chỉ dùng để giải trình) và giá trị 1 ngày thay vì trung bình 5 ngày, nên kỳ vọng hoà. **Làm trước: crawl một lần ở CafeF lấy #2 tự doanh và #3 thoả thuận (cùng nguồn, rẻ), và bắt đầu tự thu #5 dữ liệu trong phiên từ hôm nay.** Xem mục A.2.
5. **Head 1: giữ 3 lớp UP/DOWN/FLAT ở đầu ra** vì head 2 cần nó. Không có bài nào cho thấy đổi kiểu nhãn làm metric thật tăng rõ. Chính nhóm cũng đã thử nhãn hạng và mô hình UP/DOWN riêng, cả hai đều hoà. Hai việc nên làm thêm, rẻ:
   - thêm lớp "từ chối" (chỉ báo khi chắc) và báo đường coverage–AUC;
   - thử LightGBM `lambdarank` hoặc hồi quy trên lợi suất vượt chia σ, rồi cắt về 3 lớp.

---

## Mức trần thực tế (ngắn)

| Nghiên cứu | Bối cảnh | Con số | Ý nghĩa cho nhóm |
|---|---|---|---|
| Fischer & Krauss 2018, EJOR | S&P 500, đoán mã nào vượt trung vị ngày mai, 1992–2015 | LSTM đúng 54,3% khi chỉ tính 10 mã cao nhất và 10 mã thấp nhất mỗi ngày. Mở rộng ra 200 mã thì còn 51,4% (Hình 3). Giai đoạn 2010–2015 lợi nhuận gần như mất hết sau phí (mục 4) | Độ đúng chỉ cao ở hai đầu cực. Gần 51% mới là mức thường |
| Xu & Cohen 2018, ACL (StockNet) | 88 mã Mỹ, 1 ngày | Đúng 58,23%, MCC 0,081, **nhưng đã bỏ 38,72% mẫu có biến động nhỏ** (trong khoảng −0,5% đến +0,55%). Bài viết rằng 56% "thường được xem là kết quả tốt" (Bảng 1, mục 3) | Bỏ mẫu nhỏ làm đẹp con số. AUC UP/DOWN của nhóm vốn đã bỏ FLAT |
| Qlib benchmark (Microsoft) | CSI300 Trung Quốc, nhãn lợi suất ngày t+1→t+2, test 2017–2020/08 | LightGBM: IC 0,045, Rank-IC 0,047 (Alpha158); mô hình tốt nhất trong bảng có IC khoảng 0,05 | IC hằng ngày khoảng 0,05 đã là mức tốt cho cổ phiếu lớn |
| Gu, Kelly & Xiu 2020, RFS | Mỹ, đoán theo tháng | R² ngoài mẫu: NN3 0,40% cho toàn bộ, 0,70% cho 1.000 mã lớn nhất; GBRT 0,34% / 0,52% (Bảng 1, bản NBER) | Kể cả theo tháng, phần đoán được vẫn rất nhỏ |
| Leippold, Wang & Zhou 2022, JFE | Cổ phiếu A Trung Quốc, theo tháng | R² ngoài mẫu với nhóm 70% mã lớn: GBRT −0,38, RF −0,04 (âm); nhóm 30% mã nhỏ: NN4 5,50 (Bảng 1). Khả năng đoán ngắn hạn do nhà đầu tư cá nhân tạo ra, chủ yếu ở mã nhỏ (tóm tắt) | Mã lớn khó hơn mã nhỏ rất nhiều, nhất là với mô hình cây |
| Avramov, Cheng & Metzker 2023, Management Science | Mỹ, theo tháng | Khả năng đoán của ML giảm mạnh khi bỏ mã siêu nhỏ, mã khó giao dịch và mã sắp khó khăn tài chính (tóm tắt). Các mức −62% / −68% / −80% **chưa kiểm được nguồn gốc** | Lý giải vì sao 48 mã lớn khó |
| Rahimikia, Ni & Wang 2025, arXiv (chưa bình duyệt) | Lợi suất vượt hằng ngày, 94 nước | CatBoost đúng hơn 51% một chút (phần mở đầu) | Kỳ hạn 1 ngày gần như tung đồng xu |
| Các bài ML về Việt Nam | — | Khoa & Huynh 2021 báo 92,48% đúng chiều ngày mai (Bảng 6–7). Nguyen 2025 báo khoảng 99% và có dùng "cả dữ liệu tương lai" (tóm tắt). Phuoc và cộng sự 2024 đoán **mức giá**, đạt 93% nhưng chính tác giả cho biết cách đoán "giá mai = giá nay" cũng đạt 93% | Các con số cao ở Việt Nam đều có dấu hiệu rò rỉ dữ liệu hoặc đo sai. Không dùng làm mốc |

Kết luận: 0,52–0,56 là bình thường cho 48 mã lớn ở kỳ hạn 5 ngày.

---

## PHẦN A — Thêm đầu vào số nào?

### A.0 Đã có và đã thử (để không đề xuất lại)

Nhóm đã có: OHLCV ngày; obi5/szr5 cuối ngày (lùi 1 ngày); khối ngoại cuối ngày gồm dòng tiền và sở hữu (lùi 1 ngày); tin tức; sự kiện VCI (gồm phát hành thêm, cổ phiếu thưởng, ngày GDKHQ); BCTC; vĩ mô; công bố dòng tiền của HOSE. Đã thử nhưng không giúp: giao dịch cổ đông lớn/nội bộ, sentiment tin, sentiment toàn thị trường.

**Đã xác nhận (điều phối, 26/10):**
- "Công bố dòng tiền HOSE" (nhật ký laptop §27) chỉ gồm công bố mua / bán cổ phiếu quỹ và niêm yết bổ sung. Không có tự doanh hay KL đặt lệnh, nên #2 và #3 là **mới**.
- #1 **đã có**: `obi5` = TB 5 phiên của (B−S)/(B+S), `szr5` = TB 5 phiên của ln((B/Bc)/(S/Sc)), với B/S là KL đặt mua/bán và Bc/Sc là số lệnh mua/bán (`finstar/ohlcv/pipeline/features.py`). `obc5` (chênh số lệnh) đã tính nhưng chỉ dùng để giải trình.
- Đo sẵn giá trị của nhóm số sổ lệnh + khối ngoại với LightGBM (nhật ký §10, `results/pc1/head1/compare.md`), AUC 2023 / 2024 / val:
  - không dùng (`no_ob`): 0,581 / 0,515 / 0,497 (TB 0,531);
  - lùi 1 ngày (`ob_lag1`): 0,580 / 0,523 / 0,500 (TB 0,534);
  - cùng ngày (`orig`, không hợp lệ lúc 14:45): 0,580 / 0,533 / 0,502 (TB 0,538).

  Cả nhóm số này chỉ thêm khoảng +0,003 đến +0,007, nên các biến dòng lệnh khác cũng khó thêm nhiều.

### A.1 Bảng ứng viên

Cột "Mới?" so với danh sách A.0. "Lùi" nghĩa là số liệu công bố sau 14:45 nên ngày t chỉ được dùng số của ngày t−1.

| # | Đầu vào | Lấy ở đâu (đã thử gọi?) | Có từ 2020? | Dùng lúc 14:45 | Bằng chứng dự báo lợi suất ngắn hạn | Dễ lấy | Rủi ro rò rỉ | Mới? |
|---|---|---|---|---|---|---|---|---|
| 1 | **Thống kê đặt lệnh theo mã/ngày**: số lệnh mua, số lệnh bán, KL đặt mua, KL đặt bán, KL trung bình mỗi lệnh, chênh lệch KL | CafeF `https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/ThongKeDL.ashx?Symbol=FPT&StartDate=MM/dd/yyyy&EndDate=MM/dd/yyyy&PageIndex=1&PageSize=N`. **Đã gọi thử, chạy được, có số liệu FPT ngày 31/01/2020** | Có | Lùi t−1 (số cuối ngày) | Chordia & Subrahmanyam 2004 (JFE): mất cân bằng lệnh ngày t dự báo lợi suất ngày t+1, nhưng hiệu ứng chủ yếu ở mã nhỏ; nhóm mã lớn nhất chỉ được 0,03%/ngày (Bảng 7). Boehmer, Jones, Zhang & Zhang 2021 (JF): mất cân bằng lệnh của nhà đầu tư cá nhân dự báo lợi suất **tuần sau**, chênh khoảng 10 bp/tuần (tóm tắt). Barber, Odean & Zhu 2009 (RFS): mất cân bằng của lệnh nhỏ dự báo **cùng chiều** cho tuần sau và ngược chiều ở kỳ hạn 1 năm (tóm tắt). Chưa có bài nào cho Việt Nam | Dễ | Thấp nếu lùi 1 ngày. Lưu ý KL đặt gồm cả lệnh chưa khớp | **Mới**: khác obi5/szr5 vì đây là tổng lệnh đặt cả ngày, có số lệnh và cỡ lệnh. Cỡ lệnh trung bình có thể gợi ý phần của nhà đầu tư cá nhân (suy luận, chưa có bài kiểm cho Việt Nam) |
| 2 | **Tự doanh CTCK theo mã/ngày**: KL và giá trị mua/bán | CafeF `.../GDTuDoanh.ashx?Symbol=FPT&StartDate=..&EndDate=..`. **Đã gọi thử: với FPT, năm 2020 và 2021 trả về 0 dòng, năm 2022 có từ 01/11/2022, năm 2023 có 249 dòng.** HOSE bắt đầu công bố công khai số liệu tự doanh theo mã cuối ngày từ 17/5/2022; trước đó số liệu chỉ bán cho bên trung gian (báo Thời báo Tài chính VN, VnEconomy) | **Không**: chỉ có từ khoảng 2022 | Lùi t−1 | Le 2026 (SSRN, chưa bình duyệt): mua ròng của khối ngoại hôm trước kéo theo áp lực bán ròng của nhà đầu tư trong nước hôm sau ở nhóm VNDIAMOND; tách riêng dòng tự doanh làm hiệu ứng tăng gần gấp 3. Bài này đo dòng lệnh, không đo lợi suất. Barber, Lee, Liu & Odean 2009 (RFS, Đài Loan): tổ chức lãi, cá nhân lỗ (tóm tắt). **Chưa có bài nào cho thấy tự doanh ở Việt Nam dự báo lợi suất** | Dễ | Thấp nếu lùi. Rủi ro chính là lịch sử ngắn: fold 2023 gần như không có dữ liệu để train | **Mới** |
| 3 | **Giao dịch thoả thuận**: KL và giá trị thoả thuận mỗi ngày, suy ra giá thoả thuận bình quân, rồi tính chênh so với giá đóng cửa | CafeF `.../PriceHistory.ashx` có trường `KLThoaThuan`, `GtThoaThuan`. **Đã gọi thử, chạy được** | Có (cùng nguồn lịch sử giá) | Lùi t−1 | Fan, Hu & Jiang 2012 (Pacific-Basin Finance J.): ở Sàn Thượng Hải, giao dịch khối được bán rẻ khoảng 4%. Khi bán rẻ, giá đi xuống bền đến 60 phiên; khi bán đắt hơn giá thì không có tác động đáng kể (tóm tắt). Chưa có bài nào cho Việt Nam | Dễ | Thấp nếu lùi. Ở Việt Nam, thoả thuận hay là giao dịch nội bộ hoặc chuyển nhượng, nên tín hiệu có thể nhiễu | **Mới** |
| 4 | **Lịch cơ cấu VN30 và ETF ngoại** (FTSE Vietnam, MarketVector/VanEck, Fubon, VN Diamond): ngày công bố danh mục, ngày hiệu lực, KL ETF ước tính phải mua/bán | Thông báo của HOSE (kết quả xét VN30), trang của FTSE Russell và MarketVector, báo cáo ước tính của CTCK đăng trên báo. Cần tự gom bằng tay hoặc crawl tin, không có API. Lịch cụ thể từng kỳ **chưa kiểm được nguồn gốc** | Có (tự gom) | Dùng được nếu chỉ dùng thông tin đã công bố trước ngày t | Tổng quát: Petajisto 2011 (J. Empirical Finance): từ ngày công bố đến ngày hiệu lực, mã được thêm vào S&P 500 tăng 8,8%, mã bị loại giảm 15,1%, và mức này đã giảm dần theo thời gian (tóm tắt). Ben-David, Franzoni & Moussawi 2018 (JF): sở hữu ETF cao làm giá đảo chiều nhiều hơn. Việt Nam: chỉ có bài của Lê Như Hiếu & Trương Đông Lộc 2018 về hiệu ứng vào VN30, **chưa kiểm được nguồn gốc**. Không thấy bài nào về áp lực giá do ETF ngoại ở Việt Nam | Vừa (gom tay vài chục sự kiện) | Trung bình: phải dùng ngày công bố chứ không dùng ngày hiệu lực, và danh mục dự kiến của CTCK phải có trước ngày t | **Mới**: lịch VCI không có loại sự kiện này |
| 5 | **Dữ liệu trong phiên tới 14:45**: lợi suất từ giá đóng hôm qua tới 14:45, khối ngoại mua/bán tới 14:45, mất cân bằng lệnh trong phiên | SSI iBoard / VNDirect / DNSE hiển thị dữ liệu trực tiếp. **Đã gọi thử API nến của VNDirect (`dchart-api.vndirect.com.vn/dchart/history?resolution=1`): chỉ trả về nến 1 phút cho vài tháng gần nhất; đầu 2026, 2024 và 2021 đều trả về rỗng.** Lịch sử tick 2020–2025 phải mua (FiinTrade hoặc bên bán dữ liệu) hoặc tự thu từ nay | **Không** (miễn phí) | **Dùng được ngay trong ngày t**, đây là lợi thế của mốc 14:45 | Richards 2005 (JFQA, 6 thị trường châu Á): tác động giá của dòng vốn ngoại khoảng một nửa nằm ngay trong ngày t, khoảng 80% tới t+1 (bản RBA, mục 4.2–4.3). Vo & Đặng Bửu Kiếm 2016 (Tạp chí KT&PT, HOSE): lợi suất bất thường quanh ngày khối ngoại mua mạnh lớn nhất ở ngày 0 (0,63%), sau đó chỉ còn yếu. Gao, Jiang, Xiong & Xiong 2023 (NBER w31839): ở Việt Nam, xu hướng 1 ngày của mã lớn tiếp diễn ở hôm sau, +0,32%/ngày theo tỷ trọng vốn hoá (Bảng VIII), chưa trừ phí. Heston, Korajczyk & Sadka 2010 (JF): lợi suất trong phiên lặp lại theo giờ, nhưng mạnh hơn ở mã nhỏ | Khó (lịch sử) / Dễ (thu từ nay) | Cao nếu lấy nhầm số sau 14:45. Phải lưu mốc giờ từng bản ghi | **Mới** (hiện chỉ có số cuối ngày, đã lùi) |
| 6 | Room ngoại còn lại / tỷ lệ sở hữu ngoại (FOL) | CafeF `.../GDKhoiNgoai.ashx` có `RoomConLai`, `DangSoHuu`. Đã gọi thử, chạy được | Có | Lùi t−1 | Le 2026 (SSRN, chưa bình duyệt): mã gần hết room thì thanh khoản kém hơn. Bài này không đo lợi suất | Dễ | Thấp | **Có thể đã có** (nhóm có "sở hữu khối ngoại"). Nếu chưa có thì thêm biến "% room còn lại" |
| 7 | Google Trends theo mã | Thư viện `pytrends` (không chính thức). Khoảng thời gian dài thì chỉ có số liệu theo tuần, phải ghép nhiều đoạn | Có (theo tuần) | Lùi ít nhất 1 tuần | Da, Engelberg & Gao 2011 (JF): lượng tìm kiếm tăng bất thường thì giá tăng trong 2 tuần rồi đảo chiều trong năm, **chỉ thấy ở nửa nhỏ hơn của Russell 3000** (Bảng 5). Đặng Thị Việt Đức và cộng sự 2024 (Economics and Business Review, Việt Nam): tác động dương trong tuần tìm kiếm, đảo chiều yếu ở tuần sau (tóm tắt, không có hệ số) | Vừa | Trung bình: số liệu Google bị chuẩn hoá lại mỗi lần gọi | Mới, nhưng yếu với mã lớn |
| 8 | Khuyến nghị / giá mục tiêu của CTCK | Báo cáo PDF trên Vietstock, CafeF và trang các CTCK. Không có API, phải đọc PDF | Rời rạc | Theo giờ phát hành | Womack 1996 (JF): đổi khuyến nghị lên mua thì +2,4% trong thời gian ngắn; đổi xuống bán thì −9,1% trong 6 tháng (tóm tắt). Jegadeesh và cộng sự 2004 (JF): thay đổi trong khuyến nghị đồng thuận dự báo tốt hơn mức khuyến nghị. **Việt Nam: chưa có bằng chứng** | Khó | Trung bình (mốc giờ phát hành) | Mới |
| 9 | Chứng quyền có bảo đảm (CW) trên mã cơ sở: số CW đang lưu hành, khối lượng cần phòng hộ | HOSE, CafeF | Có (từ khi CW ra đời) | Lùi t−1 | Lê Phương Lan và cộng sự 2024 (JEBS, Việt Nam, 113 CW, 20 mã): phát hành CW **không** làm thay đổi đáng kể lợi suất bất thường của mã cơ sở; chỉ KL và chênh lệch giá mua-bán đổi (tóm tắt) | Vừa | Thấp | Mới, nhưng bằng chứng âm |
| 10 | Dư nợ margin | Theo quý, theo từng CTCK (từ BCTC của CTCK). **Không có số liệu công khai theo từng mã** | Có (theo quý) | Trễ 1 quý | Bian, He, Shue & Zhou 2018 (NBER w25040, Trung Quốc 2015): mã do các tài khoản sát ngưỡng ký quỹ nắm giữ bị giảm giá rồi hồi lại trong khoảng 40 ngày (Bảng 7). Nhưng bài dùng dữ liệu từng tài khoản, Việt Nam không có | Khó / không có | — | Loại: theo quý, không theo mã, chung cho cả thị trường |
| 11 | Số tài khoản mở mới (VSD, theo tháng) | Tin hằng tháng của VSD | Có | Trễ 1 tháng | Gao và cộng sự 2023 gắn xu hướng 1 ngày với nhà đầu tư mới. Nhưng đây là biến chung cho cả thị trường | Dễ | Thấp | Loại: bị trừ khi lấy lợi suất vượt trung vị |
| 12 | Lãi suất liên ngân hàng, tỷ giá, S&P 500/VIX đêm trước, chứng khoán châu Á buổi sáng, VN30F (basis, OI) | SBV, Yahoo/Investing, VNDirect | Có | S&P/VIX/châu Á sáng thì dùng được ngay ngày t | Ảnh hưởng tới chỉ số chung, không tới thứ hạng giữa các mã | Dễ | Thấp | Loại hoặc ưu tiên thấp: biến chung bị trừ. Chỉ có thể giúp qua tương tác với beta từng mã, nhóm đã có vĩ mô |
| 13 | Phát hành thêm, cổ phiếu thưởng, GDKHQ | Đã có trong sự kiện VCI | — | — | — | — | — | **Đã thử** (lịch sự kiện, hoà) |
| 14 | Giao dịch cổ đông lớn / nội bộ | — | — | — | Không tìm được bằng chứng mạnh nào mới hơn những gì nhóm đã chẩn đoán | — | — | **Đã thử** |

Ghi chú về nguồn CafeF: đây là các đường dẫn AJAX nội bộ của trang, không phải API chính thức, nên có thể đổi bất kỳ lúc nào. Ngày phải viết theo dạng `MM/dd/yyyy`; nếu sai dạng, trang lặng lẽ trả về dữ liệu năm gần nhất. Hãy gọi chậm và lưu lại bản thô. Mình chỉ thử với mã FPT. Nên kiểm thêm 2–3 mã khác trước khi crawl cả 48 mã.

### A.2 Xếp hạng cuối phần A

Điểm là ước lượng chủ quan: bằng chứng (1–3) × dễ lấy (1–3) × hợp mốc 14:45 và kỳ hạn 5 ngày (1–3).

| Hạng | Đầu vào | Bằng chứng | Dễ | Hợp | Điểm | Ghi chú |
|---|---|---|---|---|---|---|
| 1 | Thống kê đặt lệnh (CafeF ThongKeDL) | 2 (Mỹ, kỳ hạn tuần, nhưng yếu ở mã lớn) | 3 | 3 (có từ 2020, đủ cả 3 fold) | 18 | **Làm trước** |
| 2 | Tự doanh theo mã | 1,5 (Việt Nam, chưa bình duyệt, chưa đo lợi suất) | 3 | 2 (thiếu dữ liệu trước 11/2022) | 9 | Chỉ test được ở fold 2024 và val |
| 3 | Thoả thuận (KL và giá chênh so với đóng cửa) | 1,5 (Trung Quốc) | 3 | 2 (ít ngày có giao dịch) | 9 | Rẻ, nên làm chung đợt với #1 vì cùng nguồn CafeF |
| 4 | Lịch VN30/ETF và KL ETF ước tính | 2 (Mỹ, mạnh; Việt Nam chưa kiểm) | 2 | 1,5 (vài sự kiện mỗi năm, ít dòng) | 6 | Chỉ nên đánh giá theo điều kiện, trên các ngày quanh sự kiện |
| 5 | Dữ liệu trong phiên tới 14:45 | 3 (Richards, Vo & Đặng, Gao và cộng sự) | 1 (lịch sử) | 3 | 9, nhưng chưa test được | **Bắt đầu tự thu từ nay**, sau 6–12 tháng sẽ đánh giá |

> **Sửa của điều phối (26/10):** #1 đã có trong data (xem A.0), nên bỏ khỏi hạng. Thứ tự mới:
> 1. **#2 tự doanh + #3 thoả thuận, crawl chung một đợt ở CafeF.** Rẻ, nhưng tự doanh chỉ có từ 11/2022, nên chỉ chấm được fold 2024 và val.
> 2. **#5 dữ liệu trong phiên: bắt đầu tự thu từ hôm nay.** Đây cũng là tập test mới cho sau này.
> 3. #4 lịch VN30 / ETF: chấm theo điều kiện, trên các ngày quanh sự kiện.
> 4. Nếu muốn vắt nốt #1: thêm `obc5` và bản 1 ngày của obi5/szr5. Kỳ vọng hoà.
>
> Phần gạch dưới đây là lập luận gốc của agent, giữ để đối chiếu.

~~**Chọn MỘT cái làm trước: #1 Thống kê đặt lệnh theo mã/ngày (CafeF ThongKeDL).**~~ Lý do (gốc):
- crawl được ngay cho 2020–2026;
- không phải mua;
- rủi ro rò rỉ thấp (chỉ cần lùi 1 ngày);
- bằng chứng ở đúng kỳ hạn khoảng 1 tuần.

Biến gợi ý: (KL đặt mua − KL đặt bán) / (tổng KL đặt); (số lệnh mua − số lệnh bán) / tổng số lệnh; log KL trung bình mỗi lệnh mua và mỗi lệnh bán; trung bình 5 ngày của các biến này; và hạng của từng biến trong ngày, chuẩn hoá theo cùng cách nhóm đang làm.

Rủi ro: các biến này có thể trùng thông tin với obi5/szr5 đã có. Hãy kiểm tương quan trước. Nếu tương quan trên 0,7 thì nhiều khả năng sẽ lại hoà.

---

## PHẦN B — Có nên đổi đầu ra head 1 khỏi 3 lớp?

### B.1 Bảng các cách đặt mục tiêu

| Cách | Bằng chứng | So với phân loại 3 lớp | Hợp với nhóm? | Metric nên báo |
|---|---|---|---|---|
| Nhị phân UP/DOWN (bỏ FLAT khi train) | Xu & Cohen 2018: bỏ 38,72% mẫu nhỏ thì đạt 58% đúng, nhưng tập test cũng đã được lọc. Không có bài nào cho thấy bỏ mẫu nhỏ khi train làm tăng metric trên **cùng** tập test | Chủ yếu làm đẹp con số | Nhóm đã thử "mô hình UP/DOWN riêng" và kết quả hoà. AUC UP vs DOWN của nhóm vốn đã bỏ FLAT khi chấm | Giữ AUC UP vs DOWN trên cùng các dòng |
| Phân loại so với đoán mức lợi suất | Leung, Daouk & Chen 2000 (Int. J. Forecasting): với chỉ số chứng khoán, mô hình phân loại đoán chiều và kiếm lời tốt hơn mô hình đoán mức; thêm quy tắc chỉ giao dịch khi xác suất vượt ngưỡng thì lợi nhuận tăng (tóm tắt) | Ủng hộ giữ phân loại, cộng thêm ngưỡng độ chắc | Bài làm theo chuỗi thời gian của chỉ số, không phải so sánh giữa các mã | AUC, độ đúng, lợi nhuận có ngưỡng |
| Hồi quy lợi suất vượt rồi xếp hạng / learning-to-rank (ListNet, LambdaMART) | Poh, Lim, Zohren & Roberts 2021 (arXiv / SSRN 3751012; nơi đăng chính thức **chưa kiểm được nguồn gốc**): cổ phiếu NYSE, đổi danh mục **hằng tháng**, chỉ dùng biến momentum. LambdaMART có Sharpe khoảng 2,16 so với MLP hồi quy rồi xếp hạng khoảng 0,27; Kendall tau 0,032 so với 0,008. Chưa trừ phí và đã chuẩn hoá về cùng độ biến động (Bảng 2–3, đọc từ PDF; bảng bị vỡ định dạng nên độ chắc vừa phải) | Có lợi khi đo bằng metric xếp hạng hoặc danh mục, nhưng mốc so sánh trong bài yếu | Nhóm đã thử nhãn hạng (§10, biến thể E_ob) và kết quả hoà. **Đã kiểm (điều phối):** E_ob là hồi quy L2 trên hạng Gauss trong ngày, chưa phải `lambdarank`. Lambdarank vẫn chưa thử, nhưng gần với E_ob nên kỳ vọng hoà | Rank-IC, chênh lệch nhóm 20% cao nhất trừ 20% thấp nhất sau phí; sau đó cắt về 3 lớp để tính AUC |
| Chỉ dự báo hai đầu (top/bottom 20%) | Fischer & Krauss 2018: đúng 54,3% với 10 mã đầu/cuối, 51,4% với 200 mã (Hình 3) | Không làm mô hình tốt lên, chỉ cho thấy tín hiệu nằm ở hai đầu | Hợp để **báo cáo**, không cần đổi cách train | AUC và chênh lệch lợi suất trên hai đầu, kèm coverage |
| Triple-barrier / meta-labeling (López de Prado) | Sách AFML 2018, chương 3–4; Joubert 2022 (J. Financial Data Science) đưa ra khung lý thuyết. Mình không tìm được so sánh độc lập nào trên bài toán đoán giữa các mã ở kỳ hạn ngắn. Các bài hội nghị chỉ ra nhãn triple-barrier rất nhạy với cách chọn ngưỡng (kết quả tìm kiếm, **chưa kiểm được nguồn gốc**) | Bằng chứng yếu | FLAT của nhóm (0,27·σ·√5) đã giống "rào ngang theo σ". Ý tưởng meta-labeling giống lớp "từ chối" ở dưới | — |
| Nhãn theo rủi ro (xác suất giảm sâu > x%) | Chen, Hong & Stein 2001 (JFE): độ lệch âm (dễ sập) đoán được từ khối lượng tăng bất thường và lợi suất quá khứ. Corsi 2009: R² ngoài mẫu của biến động 1 ngày khoảng 0,70 (Bảng 5) | AUC sẽ cao hơn nhiều, nhưng chủ yếu nhờ đoán **biến động** chứ không phải chiều. Đây là **đổi metric cho đẹp** nếu dùng thay cho head 1 | Có thể thêm làm **đầu ra phụ** cho cảnh báo rủi ro. Không thay thế head 1 | AUC của nhãn rủi ro, báo riêng |
| Dự báo có thể từ chối (chỉ báo khi chắc) | Chalkidis & Savani 2021 (ICAIF): bộ phân loại 2 lớp và 3 lớp có từ chối, đổi coverage lấy độ đúng, thử trên hợp đồng tương lai hàng hoá (tóm tắt). Leung và cộng sự 2000: quy tắc ngưỡng làm tăng lợi nhuận. Fischer & Krauss: độ đúng cao hơn ở hai đầu | Độ đúng tăng trên phần được báo, đổi lại coverage giảm | **Hợp và rẻ**: không phải train lại, chỉ cần đặt ngưỡng lên điểm số | Đường coverage–AUC (100/50/30/20%), chênh lệch lợi suất sau phí ở từng mức coverage |
| Nhãn mượt / trung bình nhiều kỳ hạn | Không tìm được bài so sánh trực tiếp | — | Nhóm **đã làm** (h=1..5 rồi lấy trung bình hạng) | — |
| Nhãn theo lợi suất chia rủi ro (lợi suất vượt / σ) | Poh và cộng sự 2021 dùng lợi suất chuẩn hoá theo biến động. Howard 2023 (SSRN 4497739) cho rằng chỉnh nhãn, ví dụ trừ trung vị nhóm vốn hoá, giúp tránh khớp quá mức vào mã nhỏ (**chưa kiểm được nguồn gốc**, chỉ đọc qua Quantpedia) | Chưa rõ | Ngưỡng FLAT của nhóm đã dùng σ. Có thể thử hồi quy trên z = lợi suất vượt / (σ·√5) | Rank-IC, AUC sau khi cắt về 3 lớp |

### B.2 Kết luận phần B

**Giữ 3 lớp UP/DOWN/FLAT làm đầu ra head 1.** Không có bài nào cho thấy đổi kiểu nhãn làm metric thật (AUC trên cùng các dòng, chênh lệch lợi suất sau phí) tăng rõ ở bài toán giống của nhóm. Hai phép thử của chính nhóm (nhãn hạng, mô hình UP/DOWN riêng) đều hoà. Nhãn rủi ro hoặc bỏ mẫu nhỏ chỉ làm đẹp con số.

Nên làm thêm, theo thứ tự:
1. **Lớp "từ chối"** đặt trên điểm số hiện có, không train lại. Báo đường coverage–AUC và chênh lệch lợi suất sau phí ở các mức coverage 100/50/30/20%. Đây là cách trung thực để cho thấy mô hình có ích ở đâu.
2. **Một phép thử nhãn rẻ**: LightGBM với `objective=lambdarank` (mỗi ngày là một nhóm), hoặc hồi quy trên z = lợi suất vượt / (σ·√5). Sau đó cắt điểm về 3 lớp theo tỷ lệ UP/DOWN/FLAT của tập train. Chỉ làm nếu §10 chưa thử đúng cách này.

**Cách nối với head 2:** head 1 vẫn trả 3 xác suất UP/DOWN/FLAT, thêm một cờ `confidence` (ví dụ hạng của |điểm| trong ngày). Khi bị từ chối (độ chắc dưới ngưỡng), head 2 dùng kịch bản FLAT nhưng nói rõ là "tín hiệu yếu, không đủ chắc để nghiêng về chiều nào". Không nên trộn nghĩa này với FLAT thật ("dự báo biến động nhỏ"). Nếu đổi sang hồi quy hay xếp hạng thì vẫn cắt điểm về 3 lớp, nên head 2 không phải sửa.

---

## Cách test mỗi ý tưởng theo luật đã đăng ký trước

Luật: thắng nếu AUC trung bình tăng ít nhất +0,005 **và** tốt hơn ở ít nhất 2/3 fold (2023, 2024, val), có kèm paired block bootstrap. **Không dùng lại tập test** vì đã dùng một lần.

1. **Cùng dòng, cùng mô hình gốc.** Chạy LightGBM gốc và LightGBM có biến mới trên cùng các dòng, cùng seed, cùng lịch train lại theo quý. Bootstrap theo khối ngày (ví dụ khối 20 ngày) trên chênh lệch AUC của cùng các dòng.
2. **Dữ liệu có lịch sử ngắn (tự doanh từ 11/2022).** Để NaN ở giai đoạn chưa có (LightGBM tự xử lý NaN), và **thêm cờ "có dữ liệu"**. Fold 2023 gần như không có dữ liệu train nên chỉ còn 2 fold đánh giá được (2024, val). Khi đó phải ghi rõ rằng luật "2/3 fold" trở thành "2/2 fold", và đây là điểm yếu.
3. **Dữ liệu theo sự kiện (VN30/ETF, thoả thuận).** Báo 2 con số: AUC trên tất cả các dòng (theo luật), và AUC trên các dòng có sự kiện (để hiểu cơ chế). Nếu chỉ thắng trên dòng có sự kiện thì không tính là thắng theo luật, nhưng có thể dùng như một bộ lọc.
4. **Lớp từ chối và lọc tập mã.** Khi coverage đổi, AUC của mô hình mới trên tập con phải so với AUC của **mô hình gốc trên đúng tập con đó**, nếu không bootstrap sẽ không còn ghép cặp. Đặt ngưỡng coverage trước (ví dụ 30%), đừng chọn ngưỡng sau khi đã xem kết quả.
5. **Kiểm rò rỉ trước khi chạy.** Mỗi biến mới phải có cột `available_at` và thoả `available_at ≤ ngày t 14:45`. Với dữ liệu CafeF cuối ngày, đặt `available_at` = ngày t−1 lúc 15:30 trở đi. Chạy skill `finstar-leakage-guard`.
6. **Không mở lại tập test.** Ý tưởng nào thắng trên dev thì ghi lại, gộp vào cấu hình cuối, và chỉ chấm test khi có tập test mới (ví dụ dữ liệu sau ngày cắt hiện tại). Khoảng tin cậy của test hiện là [0,497; 0,544], rộng khoảng ±0,024, nên một mức tăng +0,005 không thể xác nhận trên test này.
7. **Dữ liệu trong phiên (#5).** Bắt đầu thu snapshot lúc 14:45 mỗi ngày từ bây giờ. Sau khoảng 6–12 tháng, đánh giá theo kiểu chạy tiến (forward) trên dữ liệu chưa từng thấy. Cách này thay luôn cho một tập test mới.

---

## Tài liệu tham khảo

Đã mở được bài gốc hoặc trang chính thức, trừ chỗ có ghi chú.

**Mức trần / rò rỉ**
- Fischer, T., Krauss, C. (2018). Deep learning with long short-term memory networks for financial market predictions. *European Journal of Operational Research* 270(2), 654–669. doi:10.1016/j.ejor.2017.11.054. Đã đọc bản working paper FAU 11/2017.
- Xu, Y., Cohen, S. B. (2018). Stock Movement Prediction from Tweets and Historical Prices. *ACL 2018*, 1970–1979. https://aclanthology.org/P18-1183/
- Microsoft Qlib benchmarks README (CSI300, Alpha158/Alpha360). https://github.com/microsoft/qlib/blob/main/examples/benchmarks/README.md. Nhãn mặc định `Ref($close,-2)/Ref($close,-1)-1` lấy trong `qlib/contrib/data/handler.py`.
- Gu, S., Kelly, B., Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. *Review of Financial Studies* 33(5), 2223–2273. doi:10.1093/rfs/hhaa009. Số đọc từ bản NBER w25398, Bảng 1.
- Leippold, M., Wang, Q., Zhou, W. (2022). Machine learning in the Chinese stock market. *Journal of Financial Economics* 145(2), 64–82. doi:10.1016/j.jfineco.2021.08.017.
- Avramov, D., Cheng, S., Metzker, L. (2023). Machine Learning vs. Economic Restrictions: Evidence from Stock Return Predictability. *Management Science* 69(5), 2587–2619. doi:10.1287/mnsc.2022.4449. Các con số −62/−68/−80% **chưa kiểm được nguồn gốc**.
- Rahimikia, E., Ni, H., Wang, W. (2025). Re(Visiting) Time Series Foundation Models in Finance. arXiv:2511.18578. Chưa bình duyệt.
- Glasserman, P., Lin, C. (2023). Assessing Look-Ahead Bias in Stock Return Predictions Generated by GPT Sentiment Analysis. arXiv:2309.17322. Liên quan đến nhãn tin do Gemini gán.
- Kapoor, S., Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns* 4(9). doi:10.1016/j.patter.2023.100804. Chỉ kiểm thông tin xuất bản, chưa đọc toàn văn.
- Khoa, B. T., Huynh, T. T. (2021). *Computational Intelligence and Neuroscience* 2021:2917577. doi:10.1155/2021/2917577. Báo 92,48% đúng chiều; có dấu hiệu sai.
- Phuoc, T., Anh, P. T. K., Tam, P. H., Nguyen, C. V. (2024). *Humanities and Social Sciences Communications* 11:393. doi:10.1057/s41599-024-02807-x.
- Nguyen, T. L. (2025). *VNU Journal of Science: Computer Science and Communication Engineering* 42(2). doi:10.25073/2588-1086/vnucsce.3612. Chỉ đọc tóm tắt.

**Phần A**
- Chordia, T., Subrahmanyam, A. (2004). Order imbalance and individual stock returns: Theory and evidence. *Journal of Financial Economics* 72(3), 485–518. doi:10.1016/S0304-405X(03)00175-2. Số đọc từ bản working paper.
- Boehmer, E., Jones, C. M., Zhang, X., Zhang, X. (2021). Tracking Retail Investor Activity. *Journal of Finance* 76(5), 2249–2305. doi:10.1111/jofi.13033. Con số 10 bp/tuần lấy từ tóm tắt. Chi tiết theo cỡ mã **chưa kiểm được nguồn gốc**.
- Barber, B. M., Odean, T., Zhu, N. (2009). Do Retail Trades Move Markets? *Review of Financial Studies* 22(1), 151–186. doi:10.1093/rfs/hhn035. Chỉ đọc tóm tắt.
- Barber, B. M., Lee, Y.-T., Liu, Y.-J., Odean, T. (2009). Just How Much Do Individual Investors Lose by Trading? *Review of Financial Studies*. doi:10.1093/rfs/hhn046. Chỉ đọc tóm tắt.
- Le, A. Q. (2026). SSRN working paper về khối ngoại và áp lực bán của nhà đầu tư trong nước trên HOSE. doi:10.2139/ssrn.6601759. Có thêm bài về FOL và thanh khoản, doi:10.2139/ssrn.7238041. Chưa bình duyệt, chỉ đọc tóm tắt qua Crossref.
- Fan, L., Hu, B., Jiang, C. (2012). Pricing and information content of block trades on the Shanghai Stock Exchange. *Pacific-Basin Finance Journal* 20(3), 378–397. doi:10.1016/j.pacfin.2011.11.004. Chỉ đọc tóm tắt.
- Petajisto, A. (2011). The index premium and its hidden cost for index funds. *Journal of Empirical Finance* 18(2), 271–288. doi:10.1016/j.jempfin.2010.10.002. Tên bài **chưa kiểm được nguồn gốc** (chỉ kiểm DOI và số trong tóm tắt).
- Ben-David, I., Franzoni, F., Moussawi, R. (2018). Do ETFs Increase Volatility? *Journal of Finance* 73(6). doi:10.1111/jofi.12727.
- Lê Như Hiếu, Trương Đông Lộc (2018). Bài về hiệu ứng vào VN30, *Tạp chí Ngân hàng*. **Chưa kiểm được nguồn gốc.**
- Richards, A. (2005). Big Fish in Small Ponds: The Trading Behavior and Price Impact of Foreign Investors in Asian Emerging Equity Markets. *JFQA* 40(1), 1–27. Đã đọc bản RBA RDP 2004-05: https://www.rba.gov.au/publications/rdp/2004/pdf/rdp2004-05.pdf
- Võ Xuân Vinh, Đặng Bửu Kiếm (2016). *Tạp chí Kinh tế & Phát triển* số 225. ktpt.neu.edu.vn.
- Vo, X. V. (2017). *International Review of Financial Analysis* 52, 88–93. doi:10.1016/j.irfa.2017.05.007. Chỉ đọc tóm tắt.
- Gao, Z., Jiang, W., Xiong, W. A., Xiong, W. (2023). Daily Momentum and New Investors in an Emerging Stock Market. NBER Working Paper 31839. https://www.nber.org/papers/w31839
- Heston, S., Korajczyk, R., Sadka, R. (2010). Intraday Patterns in the Cross-section of Stock Returns. *Journal of Finance* 65(4), 1369–1407. arXiv:1005.3535.
- Da, Z., Engelberg, J., Gao, P. (2011). In Search of Attention. *Journal of Finance* 66(5), 1461–1499. doi:10.1111/j.1540-6261.2011.01679.x.
- Đặng Thị Việt Đức và cộng sự (2024). *Economics and Business Review* 10(1). doi:10.18559/ebr.2024.1.778. Chỉ đọc tóm tắt.
- Womack, K. (1996). Do Brokerage Analysts' Recommendations Have Investment Value? *Journal of Finance* 51(1). doi:10.1111/j.1540-6261.1996.tb05205.x.
- Jegadeesh, N., Kim, J., Krische, S., Lee, C. (2004). Analyzing the Analysts: When Do Recommendations Add Value? *Journal of Finance* 59(3). doi:10.1111/j.1540-6261.2004.00657.x.
- Lê Phương Lan và cộng sự (2024). Impact of covered warrant issuance on underlying stocks of listed companies in Vietnam. *Journal of Economic and Banking Studies*. https://jebs.hvnh.edu.vn/index.php/jebs/article/view/1519. Chỉ đọc tóm tắt.
- Bian, J., He, Z., Shue, K., Zhou, H. (2018). Leverage-Induced Fire Sales and Stock Market Crashes. NBER Working Paper 25040.
- Nguồn về dữ liệu tự doanh: Thời báo Tài chính Việt Nam, "HOSE sẽ công bố số liệu tự doanh chiều 17/5…" (2022). https://thoibaotaichinhvietnam.vn/hose-se-cong-bo-so-lieu-tu-doanh-chieu-175-hnx-dam-bao-cong-bo-dung-thoi-han-105280.html
- Các đường dẫn CafeF và VNDirect ở mục A.1 đã được gọi thử ngày 26/10/2026 với mã FPT. Đây là API không chính thức.

**Phần B**
- López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Chương 3 (nhãn, meta-labeling), chương 4 (trọng số mẫu).
- López de Prado, M. (2020). *Machine Learning for Asset Managers*. Cambridge Elements. doi:10.1017/9781108883658. Trend-scanning; chỉ kiểm thông tin xuất bản.
- Joubert, J. F. (2022). Meta-Labeling: Theory and Framework. *Journal of Financial Data Science* 4(3). doi:10.3905/jfds.2022.1.098. Không mở được toàn văn (lỗi 403).
- Leung, M. T., Daouk, H., Chen, A.-S. (2000). Forecasting stock indices: a comparison of classification and level estimation models. *International Journal of Forecasting* 16(2), 173–190. Tóm tắt đọc qua Crossref (bản SSRN doi:10.2139/ssrn.200429).
- Poh, D., Lim, B., Zohren, S., Roberts, S. (2021). Building Cross-Sectional Systematic Strategies By Learning to Rank. arXiv:2012.07149 / doi:10.2139/ssrn.3751012. Việc đã đăng ở *J. Financial Data Science* hay chưa: **chưa kiểm được nguồn gốc**.
- Cao, Z. và cộng sự (2007). Learning to Rank: From Pairwise Approach to Listwise Approach (ListNet). *ICML 2007*. doi:10.1145/1273496.1273513.
- Chalkidis, N., Savani, R. (2021). Trading via Selective Classification. *ICAIF 2021*. doi:10.1145/3490354.3494379. arXiv:2110.14914.
- Chen, J., Hong, H., Stein, J. (2001). Forecasting Crashes: Trading Volume, Past Returns, and Conditional Skewness in Stock Prices. *Journal of Financial Economics* 61(3), 345–381. NBER w7687.
- Corsi, F. (2009). A Simple Approximate Long-Memory Model of Realized Volatility. *Journal of Financial Econometrics* 7(2), 174–196. doi:10.1093/jjfinec/nbp001.
- Howard, C. (2023). Less is More? Reducing Biases and Overfitting in Machine Learning Return Predictions. SSRN 4497739. **Chưa kiểm được nguồn gốc** (chỉ đọc qua Quantpedia).

### Danh sách chưa kiểm được nguồn gốc
- Các mức giảm −62/−68/−80% của Avramov và cộng sự (chỉ có trong thông cáo báo chí năm 2020).
- Chi tiết theo cỡ mã của Boehmer và cộng sự 2021.
- Bài về VN30 của Lê Như Hiếu & Trương Đông Lộc 2018, và bài về sự kiện quỹ VNM của Võ Xuân Vinh và cộng sự.
- Lịch xét danh mục cụ thể của VN30, FTSE Vietnam và MarketVector.
- Howard 2023.
- Nơi đăng chính thức của Poh và cộng sự.
- Các bài hội nghị về độ nhạy của nhãn triple-barrier.
- Tên bài của Petajisto 2011.
- Dang và cộng sự 2026 (ACM ICDAR, AUC khoảng 0,56 cho dự báo trong phiên ở Việt Nam): không mở được nên không đưa vào bảng.
