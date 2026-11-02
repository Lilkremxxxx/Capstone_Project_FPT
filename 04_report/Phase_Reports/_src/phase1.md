::: {custom-style="ReportTitle"}
FinSTAR: Tổng quan tài liệu và đề xuất mô hình đa nhiệm dự báo cổ phiếu Việt Nam kèm giải thích có bằng chứng
:::

::: {custom-style="ReportSub"}
Báo cáo Giai đoạn 1: Lên đề tài
:::

::: {custom-style="ReportAuthor"}
Nhóm đồ án FinSTAR, chuyên ngành Trí tuệ nhân tạo, Trường Đại học FPT. Số liệu chốt ngày 31/10/2026.
:::

::: {custom-style="AbstractHead"}
Tóm tắt
:::

::: {custom-style="AbstractBody"}
Báo cáo này làm lại hồ sơ lên đề tài của FinSTAR theo form bài báo, gồm tổng quan tài liệu, đề xuất ban đầu và phần đối chiếu với kết quả đã chốt. Đề xuất ngày 12/10/2026 đặt mục tiêu dùng một Transformer nhỏ, Qwen2.5-1.5B tinh chỉnh bằng QLoRA, để vừa dự báo xu hướng 5 phiên của 48 mã cổ phiếu Việt Nam từ năm nguồn dữ liệu, vừa sinh giải trình truy nguyên được về nguồn. Tổng quan đọc 48 công trình giai đoạn 2021–2026, chia thành sáu nhóm chủ đề. Toàn bộ thông tin thư mục đã được đối chiếu lại với Crossref và arXiv: 17 dòng trong phiếu đọc ban đầu được chỉnh thông tin thư mục, trong đó 12 dòng có lỗi và 6 dòng sai hẳn danh sách tác giả. Năm khoảng trống được rút ra: không có công trình nào trong tập đã đọc về thị trường Việt Nam, ít chú trọng ràng buộc thời điểm công bố, chưa có giải thích tiếng Việt được kiểm chứng, ESG chưa nối với dự báo, và chưa có bằng chứng tài chính rõ ràng rằng đa nhiệm tốt hơn tách rời. Trong quá trình làm, đề tài đổi đáng kể: nhãn chuyển từ giá tuyệt đối sang so với thị trường, kiến trúc dùng chung được tách thành hai head, và mô hình dự báo chuyển sang LightGBM đa kỳ hạn. Đối chiếu đến 31/10/2026 cho thấy tiêu chí về dự báo chưa đạt (AUC test 0,520 [0,497; 0,544]), tiêu chí giải trình đạt ở mức luật tự động (97,4% bộ kiểm C1–C7 trên test), và tiêu chí độ trễ chưa được đo. Một số khẳng định "100%" trong đề xuất đã được đánh giá lại và không giữ nguyên.
:::

::: {custom-style="AbstractBody"}
**Từ khóa:** tổng quan tài liệu; dự báo cổ phiếu đa phương thức; mô hình ngôn ngữ nhỏ; QLoRA; học đa nhiệm; giải thích có bằng chứng; point-in-time; thị trường chứng khoán Việt Nam.
:::

# 1. Bối cảnh và vấn đề

Dự báo lợi suất cổ phiếu là bài toán có tỷ lệ tín hiệu trên nhiễu thấp. Ngay trên dữ liệu lớn của thị trường Mỹ, mô hình học máy cũng chỉ giải thích được một phần nhỏ phương sai lợi suất ngoài mẫu [49]. Bài toán còn khó hơn khi thông tin đến từ nhiều nguồn với nhịp khác nhau: giá cập nhật theo phiên, báo cáo tài chính (BCTC) theo quý, báo cáo thường niên (BCTN) theo năm, còn tin tức xuất hiện bất thường. Nếu ghép sai thời điểm, mô hình dùng nhầm thông tin tương lai và kết quả kiểm thử trở nên quá đẹp. Nếu chỉ tối ưu độ chính xác, người dùng không biết dự báo dựa trên bằng chứng nào.

Thị trường Việt Nam có thêm các khó khăn riêng. Nhiều báo cáo công bố dưới dạng PDF scan nên phải qua OCR; quy định giao dịch có thay đổi trong giai đoạn nghiên cứu; và các nhà cung cấp dữ liệu miễn phí có thể lệch nhau mà không báo. Cuối cùng, người đọc cần lời giải thích bằng tiếng Việt, trong khi các nghiên cứu sinh giải thích tài chính trong tập đã đọc không làm trên tiếng Việt.

Từ bối cảnh đó, đề xuất ngày 12/10/2026 xác định bốn vấn đề cần giải quyết:

- Hợp nhất chuỗi số, bảng tài chính và văn bản trong một pipeline thống nhất.
- Bảo đảm mọi tài liệu đã sẵn có trước hoặc đúng thời điểm dự báo, nhằm hạn chế thiên lệch nhìn trước.
- Đo được giá trị tăng thêm của BCTC, BCTN và tin tức so với mô hình đối chứng chỉ dùng giá.
- Sinh giải trình có nguồn, đúng số và nhất quán với dự báo, thay vì chỉ tạo văn bản nghe hợp lý.

Đề tài là nghiên cứu nguyên mẫu, không đặt mục tiêu tự động giao dịch hay cam kết lợi nhuận.

**Về bản báo cáo này.** Đề xuất gốc không có mục đóng góp và không có danh mục tài liệu tham khảo; phiếu đọc tài liệu và bản nháp bài báo về dữ liệu có lỗi thư mục. Báo cáo này bổ sung các phần còn thiếu, sửa thông tin thư mục, giữ nguyên ý của đề xuất ở Mục 4, rồi đối chiếu với thực tế ở Mục 5 và 6. Mục 2 nêu câu hỏi và mục tiêu. Mục 3 là tổng quan tài liệu. Mục 7 thảo luận và Mục 8 kết luận.

# 2. Câu hỏi nghiên cứu và mục tiêu

## 2.1. Mục tiêu

Mục tiêu cốt lõi của đề xuất là xây dựng và kiểm chứng một mô hình Transformer nhỏ có thể hợp nhất chuỗi thời gian, số liệu tài chính và văn bản để dự báo xu hướng 5 phiên tiếp theo, đồng thời tạo giải trình truy nguyên được về nguồn dữ liệu. Tầm nhìn là một nguyên mẫu nghiên cứu có thể tái lập, biết chính xác dữ liệu nào đã tồn tại tại thời điểm dự báo.

## 2.2. Câu hỏi nghiên cứu

Bảng 1 giữ nguyên ba câu hỏi của đề xuất. Các báo cáo giai đoạn sau đặt lại câu hỏi theo kiến trúc đã đổi, nên ký hiệu CH ở báo cáo này chỉ áp dụng cho đề xuất ban đầu.

: Bảng 1. Câu hỏi nghiên cứu ban đầu.

| Mã | Câu hỏi |
|:---|:-----------------|
| CH1 | Giá gốc, giá điều chỉnh hay lợi suất điều chỉnh tạo biểu diễn ổn định và tổng quát hóa tốt hơn? |
| CH2 | BCTC, BCTN và tin tức có tạo giá trị dự báo tăng thêm ngoài chuỗi giá hay không? |
| CH3 | Học đa nhiệm dự báo và giải trình có cải thiện chất lượng tổng thể so với đơn nhiệm hoặc pipeline rời hay không? |

## 2.3. Đóng góp dự kiến

Đề xuất chỉ liệt kê bốn đầu ra: bộ dữ liệu có phiên bản, mô hình FinSTAR, đối chuẩn nghiên cứu và nguyên mẫu ứng dụng. Khi viết lại, nhóm diễn đạt chúng thành các đóng góp học thuật dự kiến như sau:

- **Bộ dữ liệu đa nguồn theo thời điểm cho 48 mã Việt Nam**, giữ nhóm mã sa sút để giảm thiên lệch sống sót, mỗi dữ kiện có nguồn và dấu thời gian.
- **Một kiến trúc nhỏ dùng chung cho dự báo và sinh giải trình**, hướng tới chạy được trên GPU 8 GB.
- **Một đối chuẩn trung thực**, gồm mô hình đối chứng, thí nghiệm bỏ từng nguồn và khoảng tin cậy theo thời gian.
- **Một cách đánh giá giải trình theo bằng chứng**, đo độ đúng số, trích dẫn, mâu thuẫn và độ phủ khi từ chối, thay vì chỉ đo độ giống văn bản tham chiếu.

Đây là các đóng góp dự kiến tại thời điểm đề xuất. Mục 6 cho biết phần nào đã thành hiện thực.

# 3. Tổng quan tài liệu

## 3.1. Phương pháp tổng quan

**Nguồn.** Tổng quan dựa trên một phiếu đọc chung lập đến ngày 17/09/2026, gồm 48 công trình, do bốn thành viên đọc (mỗi người 11–13 bài). Mỗi bài có một dòng phiếu và một dòng mô tả dữ liệu.

**Cách đọc.** Phiếu chia làm ba vòng: vòng 1 ghi tên bài, tác giả, nơi đăng; vòng 2 ghi vấn đề, phương pháp, kết quả chính, đóng góp; vòng 3 ghi hạn chế và khả năng áp dụng cho đề tài.

**Tiêu chí chọn.** Phiếu đọc không lưu chuỗi tìm kiếm và không ghi tiêu chí loại bài, nên đây không phải tổng quan hệ thống theo nghĩa PRISMA. Các tiêu chí dưới đây được suy ra từ chính danh sách 48 bài: (i) liên quan trực tiếp đến ít nhất một thành phần của đề tài; (ii) ưu tiên công bố gần đây; (iii) ưu tiên nơi đăng có bình duyệt, chỉ giữ 3 preprint mới có nội dung sát đề tài; (iv) có mô tả dữ liệu đủ rõ để đối chiếu.

**Kiểm tra thông tin thư mục.** Khi làm lại báo cáo, toàn bộ 48 dòng được đối chiếu với Crossref, arXiv và trang kỷ yếu vào ngày 30–31/10/2026. Kết quả ở Bảng 2. Danh mục tài liệu tham khảo của báo cáo dùng thông tin đã kiểm, số thứ tự [1] đến [48] trùng số dòng trong phiếu, và Phụ lục A ghi trạng thái từng dòng.

: Bảng 2. Kết quả kiểm thông tin thư mục của 48 dòng phiếu đọc.

| Kết quả | Số dòng | Dòng | Xử lý |
|:------|:-|:---------|:---------|
| Sai hẳn danh sách tác giả | 6 | 8, 31, 40, 42, 47, 48 | Thay bằng tác giả đúng; dòng 31 sửa cả tên bài |
| Sai tác giả đầu, thiếu hoặc lệch tác giả | 5 | 22, 30, 36, 44, 45 | Bổ sung, sửa; dòng 45 sửa cả số trang |
| Sai năm và đường dẫn | 1 | 32 | Năm đúng 2025, tạp chí tập 273 |
| Ghi thiếu nơi đăng hoặc lệch tên bài | 5 | 15, 16, 17, 26, 35 | Ghi đúng "Findings of" hoặc tên bài đã đăng |
| Chỉ có preprint | 3 | 19, 30, 37 | Trích là arXiv; dòng 30 cũng nằm trong nhóm sửa tác giả |
| Khớp, không phải sửa | 29 | Các dòng còn lại | Giữ nguyên |

**Giới hạn của phép kiểm.** Phép kiểm chỉ xác nhận thông tin thư mục. Các cột vấn đề, phương pháp và kết quả chưa được đối chiếu với bài gốc, nên Mục 3.2 đến 3.7 và Phụ lục A chỉ tóm tắt theo phiếu đọc và không nêu lại con số kết quả. Dòng 31 được đọc lại phần tóm tắt trên arXiv vì phiếu mô tả lệch với tên bài thật. Ngoài ra, cột ghi chú của phiếu còn giữ một số ý thiết kế cũ, như hàm mất mát nhất quán hay patch 30 ngày. Các ý này không có trong đề xuất 12/10 và mô hình cuối cũng không dùng, nên không được đưa vào đây.

**Mô tả tập bài.** Hình 1 cho thấy tập bài tập trung vào giai đoạn gần: 36 trên 48 bài công bố từ năm 2024. Về nơi đăng, có 21 bài thuộc nhóm hội nghị ngôn ngữ học tính toán (ACL, EMNLP và các hội nghị liên quan), 15 bài ở các hội nghị học máy và khai phá dữ liệu lớn, 6 bài ở các hội nghị chuyên đề khác, 3 bài tạp chí và 3 preprint.

![Hình 1. Số bài theo năm công bố và nhóm chủ đề, n = 48. Năm lấy theo nơi đăng đã kiểm.](fig/p1_themes.png){width=15.5cm}

## 3.2. Dự báo đa phương thức

Sáu bài trong nhóm này có chung luận điểm: văn bản và số liệu kế toán bổ sung thông tin cho chuỗi giá. Karadaş và cộng sự [1] ghép sắc thái từ tweet và tin với giá rồi dự báo bằng LSTM. Pei và cộng sự [2] đưa giá, vĩ mô, tin và báo cáo vào một Transformer hợp nhất cho năm doanh nghiệp FTSE100. Koval và cộng sự [15] dự báo earnings từ số kế toán, vĩ mô và văn bản dài, và theo phiếu đọc, mô hình đa phương thức đạt kết quả tốt nhất khi cách hợp nhất được thiết kế cẩn thận. Bài tiếp theo của cùng nhóm [7] xử lý chuỗi xen kẽ văn bản và lợi suất bằng các chuyên gia riêng cho từng phương thức. Bonnier [16] xét cách mã hóa số và cách hợp nhất cho dữ liệu bảng kèm văn bản. Zong và cộng sự [36] dùng gated cross-attention để xử lý xung đột giữa các luồng.

Theo phiếu đọc, các bài đều báo cáo cải thiện so với mốc so sánh của mình. Tuy nhiên, chúng dừng ở đầu ra dự báo, không sinh giải thích bằng ngôn ngữ, và không dùng dữ liệu thị trường Việt Nam.

## 3.3. LLM và Transformer cho chuỗi thời gian

Đây là cơ sở kỹ thuật của kiến trúc đề xuất. PatchTST [20] chia chuỗi thành patch rồi chiếu tuyến tính, nhờ đó giữ được ngữ nghĩa cục bộ mà không cần rời rạc hóa. Gruver và cộng sự [41] cho thấy LLM có thể dự báo khi nhận chuỗi số dưới dạng văn bản, nhưng theo phiếu đọc cách này làm chuỗi dài ra. Time-LLM [21] ánh xạ patch số vào không gian của LLM. One Fits All [42] giữ nguyên phần lõi đã tiền huấn luyện và chỉ tinh chỉnh tầng đầu vào, đầu ra. AutoTimes [40] chiếu patch tuyến tính vào embedding của LLM decoder-only và dùng cơ chế tự hồi quy sẵn có. Đây là luận cứ trực tiếp nhất cho việc chọn decoder-only. ChatTime [22] mở rộng từ vựng để vào ra hai chiều số và chữ, đổi lại phải rời rạc hóa giá trị. UniTS [23] và MOMENT [43] xây backbone chung cho nhiều tác vụ. multivariateGPT [30] mở rộng decoder-only cho dữ liệu hỗn hợp số và phân loại. TabPFN [17] đưa khái niệm mô hình nền tảng sang dữ liệu bảng nhỏ.

Điểm cần lưu ý là phần lớn các bài này đo trên benchmark chuỗi thời gian phi tài chính. Kết quả tốt ở đó không tự động chuyển sang lợi suất cổ phiếu, nơi tỷ lệ tín hiệu trên nhiễu thấp hơn nhiều. Đề xuất đã chấp nhận khả năng này như một giả thuyết cần kiểm chứng.

## 3.4. Mô hình tài chính chuyên biệt

Nhóm này có ba dòng. Dòng thứ nhất là LLM tài chính. PIXIU [28], FinGPT [29], FinTral [35] và FinDAP [12] tìm cách tinh chỉnh LLM cho miền tài chính. FinGPT đáng chú ý với đề tài vì dùng LoRA và QLoRA [56, 57] trên phần cứng phổ thông. AlphaFin [31] kết hợp truy xuất với mô hình ngôn ngữ cho dự báo và hỏi đáp.

Dòng thứ hai là mô hình định lượng. MASTER [38] dùng thông tin toàn thị trường để dẫn hướng việc chọn đặc trưng và mô hình hóa tương quan giữa các mã. Stockformer [32] tách tần số bằng wavelet và dự báo đồng thời lợi suất và xu hướng. RiskAwareTNet [33] dự báo giá và rủi ro. Bui và cộng sự [3] cải thiện biểu diễn thời gian bằng Time2Vec. NumHTML [34] nhấn mạnh rằng con số trong văn bản tài chính không nên được xem như từ thông thường. Ý này phù hợp với cách đề xuất tách số thực khỏi tokenizer.

Dòng thứ ba là tác tử: AlphaAgent [13] khai phá alpha, còn CryptoTrade [14] ra quyết định trên tiền mã hóa. Theo phiếu đọc, CryptoTrade không vượt các tín hiệu giao dịch truyền thống, và kết quả của AlphaAgent dựa trên backtest lịch sử. Đây là lời nhắc hữu ích về khoảng cách giữa kiểm thử và thực tế.

## 3.5. Sinh giải thích và tính trung thành

Bốn công trình gần đề tài nhất nằm ở đây. PEN [24] căn chỉnh dự báo với việc chọn câu giải thích, nhưng giải thích chỉ ở mức trích câu có sẵn. SEP [25] dùng vòng tóm tắt, giải thích, dự báo với tác tử tự phản tư và tự sinh dữ liệu giải thích, song theo phiếu đọc pipeline nhiều giai đoạn và cần LLM lớn. STRUX [9] cô đọng tài liệu thành bảng dữ kiện rồi nêu yếu tố thuận lợi, bất lợi. VTA [8] kết hợp suy luận ngôn từ với mô hình chuỗi thời gian để vừa dự báo giá vừa có dấu vết lý luận.

Về cơ chế, Hsieh và cộng sự [26] cho thấy mô hình nhỏ học đồng thời nhãn và lý do có thể vượt mô hình lớn hơn nhiều, nhưng trên tác vụ NLP thuần túy. Đây là một lập luận chính cho học đa nhiệm.

Về đo lường, Siegel và cộng sự [18] đo độ trung thành qua thay đổi xác suất dự đoán. Parcalabescu và Frank [27] đo tính tự nhất quán giữa giải thích và dự đoán. Sun và cộng sự [39] đề xuất điểm nhất quán dựa trên NLI cho tài chính. Các bài này cùng cho rằng một lời giải thích nghe hợp lý chưa chắc phản ánh quyết định của mô hình. Jain và Wallace [59] từ trước đã cảnh báo rằng trọng số attention không thể coi là lời giải thích. Cách nhìn này phù hợp với việc đề xuất tách bộ kiểm chứng khỏi mô hình sinh.

## 3.6. ESG và văn bản tài chính

Nhóm nhỏ nhất, gồm năm bài. ESGLens [37] dùng RAG để bóc tách báo cáo ESG theo chuẩn GRI và dự đoán điểm ESG, nhưng chưa đưa kết quả vào dự báo giá. Koval và cộng sự dự báo earnings surprise từ biên bản họp [47] và so sánh báo cáo năm liền kề để lọc nội dung lặp [48]. Ý so sánh giữa các năm rất gần với bài toán BCTN của đề tài. FinCall-Surprise [5] cung cấp benchmark earnings call và cảnh báo accuracy có thể gây hiểu nhầm khi lệch lớp. FinAnchor [19] căn chỉnh biểu diễn của nhiều LLM khi đọc văn bản dài.

## 3.7. Đánh giá và benchmark

FinQA [44], TAT-QA [45] và MultiHiertt [46] xây dựng bài toán suy luận số trên bảng và văn bản tài chính. Theo phiếu đọc, các mô hình tốt nhất vẫn còn nhiều hạn chế. FinDVer [10] yêu cầu xác minh phát biểu kèm bằng chứng, và ghi nhận hệ thống tốt nhất vẫn kém chuyên gia. DataTales [11] cho thấy mô hình còn yếu về độ chính xác và chiều sâu khi viết từ dữ liệu thị trường. InvestorBench [6] và FinSight [4] mở rộng đánh giá sang tác tử và báo cáo nghiên cứu. Thông điệp chung là không nên đo văn bản tài chính chỉ bằng độ giống tham chiếu, mà phải kiểm tra số liệu và bằng chứng.

Về đánh giá dự báo, đề xuất chọn MCC; Chicco và Jurman [51] cho rằng chỉ số này đáng tin hơn accuracy và F1 trong phân loại nhị phân. Ngoài 48 bài của phiếu đọc, cần lưu ý cảnh báo của Harvey và cộng sự [50]: khi nhiều giả thuyết được thử trên cùng dữ liệu, ngưỡng ý nghĩa thông thường trở nên quá lỏng.

## 3.8. So sánh các công trình chính

Bảng 3 so các công trình gần đề tài nhất. Nội dung lấy theo phiếu đọc. Dòng cuối là đề xuất FinSTAR tại thời điểm 12/10, tức mục tiêu, chưa phải kết quả.

: Bảng 3. So sánh các công trình chính theo phiếu đọc.

| Công trình | Đầu vào | Đầu ra | Dữ liệu | Hạn chế so với đề tài |
|:------|:------|:-----|:------|:-------|
| Pei và cộng sự [2] | Giá, vĩ mô, tin, báo cáo | Hướng giá | 5 mã FTSE100 | Không sinh giải thích, không ESG |
| Koval và cộng sự [15] | Số kế toán, vĩ mô, văn bản dài | Earnings quý sau | Doanh nghiệp Mỹ | Không sinh giải thích |
| Koval và cộng sự [7] | Văn bản xen lợi suất | Dự báo tài chính | FNSPID | Kiến trúc nhiều chuyên gia, tốn bộ nhớ |
| Zong và cộng sự [36] | Chỉ báo, tin, đồ thị quan hệ | Tăng, giảm | BigData22, ACL18, CIKM18, InnoStock | Không sinh giải thích, không ESG |
| MASTER [38] | Yếu tố số, thông tin thị trường | Lợi suất | CSI 300, CSI 800 | Không văn bản, không giải thích |
| Stockformer [32] | Yếu tố giá và khối lượng | Lợi suất và xu hướng | Cổ phiếu Trung Quốc | Không văn bản, không ESG |
| PEN [24] | Giá, tweet hoặc tin | Hướng giá, câu trích | ACL18, DJIA | Chỉ trích câu, không tự sinh |
| SEP [25] | Giá, tweet | Hướng giá, giải thích | Kiểu StockNet, 2020–2022 | LLM lớn, nhiều giai đoạn |
| STRUX [9] | Earnings call | Quyết định, bảng giải thích | Earnings call | Chưa hợp nhất chuỗi giá |
| VTA [8] | Chuỗi giá | Quỹ đạo giá, dấu vết lý luận | StockNet và các chỉ số | Chỉ phân tích kỹ thuật |
| FinDVer [10] | Tài liệu SEC | Xác minh, bằng chứng | 10-K, 10-Q | Không dự báo |
| AutoTimes [40] | Patch chuỗi số | Dự báo số | Benchmark chung | Không văn bản, không tài chính |
| ESGLens [37] | Báo cáo ESG | Điểm ESG | Doanh nghiệp Mỹ | Chưa nối với dự báo giá |
| **FinSTAR (đề xuất)** | **Giá, BCTC, BCTN và ESG, tin, vĩ mô** | **P(UP), giải trình có nguồn** | **48 mã Việt Nam** | **Mục tiêu, cần kiểm chứng** |

## 3.9. Khoảng trống nghiên cứu

Từ phiếu đọc, nhóm rút ra năm khoảng trống. Nhận định này giới hạn trong 48 bài đã đọc.

- **K1, thị trường và ngôn ngữ.** Không bài nào lấy thị trường Việt Nam làm đối tượng, và không bài nào sinh giải thích tiếng Việt.
- **K2, ràng buộc thời điểm.** Phiếu đọc không ghi nhận công trình nào lấy thời điểm công bố làm trọng tâm thiết kế dữ liệu. Vì phiếu không có cột riêng cho ý này, đây là nhận định cần đọc lại bài gốc để khẳng định.
- **K3, dự báo đi cùng giải thích được kiểm chứng.** Các bài có giải thích [8, 9, 24, 25] chưa kèm bộ kiểm số liệu và nguồn. Các bài có kiểm chứng [10, 44, 45] lại không dự báo.
- **K4, ESG trong dự báo.** Bài về ESG [37] dừng ở chấm điểm, chưa đo giá trị dự báo.
- **K5, đa nhiệm so với tách rời trên tài chính.** Bằng chứng ủng hộ đa nhiệm [26] đến từ tác vụ NLP. Chưa có phép so trực tiếp giữa một mô hình nhỏ dùng chung và hai mô hình tách rời trên lợi suất cổ phiếu.

Đề xuất của nhóm nhắm vào cả năm khoảng trống, đồng thời đặt thêm ràng buộc thực tế là mô hình phải nhỏ.

# 4. Đề xuất ban đầu

Mục này trình bày đúng nội dung đề xuất ngày 12/10/2026. Các nhận xét về sau được đặt riêng ở Mục 5 và 6.

## 4.1. Dữ liệu dự kiến

Bảng 4 tóm tắt năm nguồn theo đề xuất. Các con số là số do đề xuất ghi tại thời điểm đó, không phải số cuối cùng. Một số khẳng định về chất lượng dữ liệu đã được đánh giá lại ở Mục 6.3.

: Bảng 4. Năm nguồn dữ liệu theo đề xuất ngày 12/10/2026.

| Nguồn | Phạm vi theo đề xuất | Cách xử lý dự kiến | Vai trò |
|:---|:---------|:---------|:-----|
| Giá giao dịch OHLCV | 48 mã, 1.684 phiên, 80.832 dòng | Đối soát hai nhà cung cấp, giá điều chỉnh dựng xuôi, cửa sổ 60 phiên | Chuỗi giao dịch |
| BCTC | 1.226 kỳ quý, khoảng 60.000 trang PDF | OCR bằng mô hình thị giác, chuẩn hóa theo mẫu ngân hàng và doanh nghiệp, tách MD&A | Tài chính quý, văn bản quản trị |
| BCTN và ESG | 283 báo cáo, khoảng 37.765 trang | Đọc lớp chữ trước, lọc trang rồi OCR có chọn lọc, ba tầng chữ, chỉ số, đoạn trích | Bối cảnh dài hạn |
| Tin tức | 78.006 bài thô, 28.321 bài dùng để huấn luyện | Pipeline 9 bước, tóm tắt song ngữ, kiểm NLI, tách số thực khỏi tokenizer | Sự kiện ngắn hạn |
| Vĩ mô | 12 biến chọn từ 16 ứng viên, 6 nguồn | Khóa ngày khả dụng, bỏ biến phủ dưới 95% | Bối cảnh thị trường |

Danh mục gồm 48 mã phân thành 10 nhóm, trong đó nhóm thứ mười không phải một ngành mà là 6 mã từng thuộc nhóm vốn hóa lớn rồi sa sút, được giữ lại để giảm thiên lệch sống sót. Đề xuất ghi phạm vi là HOSE và HNX.

## 4.2. Căn chỉnh thời điểm và nhãn

Mỗi mẫu được khóa theo mã và thời điểm quan sát, chỉ ghép dữ liệu đã sẵn có trước hoặc đúng thời điểm dự báo. Bản sửa đổi BCTC không được thay ngược dữ liệu lịch sử, và mọi dữ kiện giữ mã nguồn, trang, phiên bản. Mốc đề xuất là 14:45 cho vĩ mô và 15:00 cho tin tức.

Gọi $R_{i,t}$ là lợi suất 5 phiên tiếp theo của mã $i$, đã xử lý cổ tức và chia tách. Nhãn nhị phân được định nghĩa là

$$ y_{i,t} = \begin{cases} 1 & R_{i,t} > 0 \\ 0 & R_{i,t} \le 0. \end{cases} \qquad (1) $$

Như vậy, đề xuất dự báo giá tuyệt đối của chính mã. Giá ở $t+5$ chỉ dùng tạo nhãn sau khi đã xảy ra.

## 4.3. Kiến trúc Qwen đa nhiệm

Hình 2 vẽ lại kiến trúc đề xuất. Backbone ứng viên là Qwen2.5-1.5B-Instruct [58], một Transformer decoder-only với 28 tầng, $d = 1.536$. Tinh chỉnh dùng QLoRA [56, 57], tức học adapter trên backbone lượng tử hóa 4-bit.

![Hình 2. Kiến trúc đề xuất ngày 12/10/2026: một backbone dùng chung cho hai nhánh, bộ kiểm chứng nằm sau mô hình sinh. Hình vẽ lại từ đề xuất.](fig/p1_arch.png){width=16cm}

**Mã hóa đầu vào.** Với phương án khởi tạo, 60 phiên OHLCV chia thành 6 patch không chồng lấn, mỗi patch 10 phiên nhân 5 kênh. Phép chiếu đưa mỗi patch về cùng số chiều với token:

$$ z_k = W\,\mathrm{vec}(P_k), \qquad W \in \mathbb{R}^{1536 \times 50}, \quad k = 1,\dots,6. \qquad (2) $$

Chỉ tiêu BCTC và vĩ mô dùng vector gồm tên chỉ tiêu, giá trị chuẩn hóa, độ tuổi và mặt nạ thiếu. BCTN và tin tức dùng tokenizer Qwen. Các con số trong tin được tách thành biến thực để tránh bị tokenizer băm vỡ. Số patch, stride và độ dài văn bản là siêu tham số cần chốt theo dữ liệu.

**Hợp nhất.** Chuỗi được ghép theo thứ tự [patch giá | chỉ tiêu tài chính và vĩ mô | văn bản có mã nguồn | DECISION]. Token DECISION đứng cuối nên trạng thái ẩn $h$ tại đó đọc được toàn bộ phần trước qua causal self-attention. Kiến trúc không có khối cross-attention riêng. Ngữ cảnh thử nghiệm là 512–1.024 token.

**Hai đầu ra.** Một MLP đọc $h$ và cho một logit, sigmoid biến logit thành xác suất tăng. Sau khi chọn UP hoặc DOWN, hệ thống thêm nhãn đó vào prompt phía sau DECISION và dùng LM head sinh giải trình. Hàm mất mát cơ bản là

$$ \mathcal{L} = \mathcal{L}_{\mathrm{BCE}}(\hat{p}, y) + \lambda\,\mathcal{L}_{\mathrm{CE}}(\text{token giải trình}), \qquad (3) $$

trong đó đề xuất chưa chốt trọng số $\lambda$. Đề xuất cũng ghi cần đánh giá riêng độ lệch giữa dùng nhãn thật khi huấn luyện và nhãn dự báo khi suy luận.

**Bộ kiểm chứng sau sinh.** Bộ này nhận dự báo, giải trình và các đoạn nguồn có dấu thời gian, kiểm tra số liệu, trích dẫn, mâu thuẫn, rồi từ chối khi bằng chứng không đủ. Điểm kiểm chứng chỉ dùng để đánh giá và chặn đầu ra, không truyền gradient.

## 4.4. Chiến lược đánh giá

**Mô hình đối chứng.** Lớp đa số và động lượng, hồi quy logistic, XGBoost [54], LSTM [53], PatchTST [20], và pipeline mã hóa văn bản cộng XGBoost.

**Thí nghiệm loại bỏ.** Giá gốc, giá điều chỉnh, lợi suất; bỏ từng nguồn BCTC, BCTN, tin; đơn nhiệm so với đa nhiệm.

**Chỉ số.** MCC là chỉ số dự báo chính. Giải trình đo mức bằng chứng hỗ trợ, độ chính xác số liệu, độ chính xác trích dẫn, mâu thuẫn và độ phủ khi từ chối.

**Chia tập.** Chia theo thời gian, không ngẫu nhiên, loại mẫu có nhãn vượt ranh giới, đánh giá cuốn chiếu. Đề xuất chỉ yêu cầu khoảng tin cậy theo thời gian. Bootstrap khối [52] là cách nhóm hiện thực yêu cầu này về sau.

## 4.5. Tiêu chí thành công

: Bảng 5. Tiêu chí thành công theo đề xuất.

| Trục | Tiêu chí | Cách xác nhận |
|:---|:-----------|:------|
| Dữ liệu | Mẫu đánh giá truy nguyên được nguồn gốc và không vi phạm thời điểm công bố | Kiểm tra dữ liệu, báo cáo độ phủ |
| Dự báo | So MCC với mô hình đối chứng mạnh; chỉ kết luận khi chênh lệch được khoảng tin cậy theo thời gian ủng hộ | Đánh giá cuốn chiếu, khoảng tin cậy |
| Giải trình | Tăng tỷ lệ nhận định có nguồn, giảm sai số số học và mâu thuẫn; báo cáo độ phủ khi từ chối | Bộ kiểm chứng, người đánh giá |
| Hệ thống | Mô hình chính hướng tới 8 GB VRAM; độ trễ p95 của nhánh dự báo dưới 500 ms trên cấu hình đánh giá đã định | Đánh giá đối chuẩn hệ thống |

## 4.6. Rủi ro

Đề xuất liệt kê sáu rủi ro (Bảng 6). Năm dòng được đề xuất ghi là đã kiểm chứng. Bảng này giữ phần rủi ro và biện pháp, còn mức độ tin cậy của các nhãn đó được xét lại ở Mục 6.3. Bản đề xuất trước đó có thêm dòng rủi ro quá tải GPU và tiến độ, nhưng bản 12/10 đã bỏ.

: Bảng 6. Rủi ro và biện pháp theo đề xuất.

| Rủi ro | Biện pháp đề xuất | Trạng thái đề xuất ghi |
|:------|:---------|:---|
| Thiếu lịch sử hoặc dấu thời gian | Bổ sung bằng PDF chính thức; khóa ngày khả dụng | Đã kiểm chứng |
| OCR sai, tóm tắt sinh sai BCTC | Pipeline OCR kèm bộ kiểm toán kế toán tất định | Đã kiểm chứng |
| Giá sai lệch âm thầm, vĩ mô suy hao | Đối soát hai nguồn từng ô; bỏ biến phủ thấp | Đã kiểm chứng |
| Tẩy xanh BCTN | Trần điểm khi thiếu kiểm toán độc lập | Đã kiểm chứng |
| Tin rác, vỡ token, rò rỉ thực thể | Pipeline nhiều bước, tách số thực, khóa theo mốc 15:00 | Đã kiểm chứng |
| Giải trình hợp lý nhưng sai | Bộ kiểm chứng sau sinh, kiểm số, nguồn, có từ chối | Đang tích hợp |

## 4.7. Kế hoạch và nguồn lực

: Bảng 7. Kế hoạch theo đề xuất.

| Giai đoạn | Tuần | Mục tiêu chính | Sản phẩm |
|:--|:-|:---------|:----|
| 1 | 1–2 | Chốt đề tài, tổng quan tài liệu | Phiếu đọc |
| 2 | 3–5 | Chốt dữ liệu, dựng bốn khối dữ liệu, mô hình đối chứng, bản thảo bài báo | Dữ liệu sẵn sàng |
| 3 | 6–8 | Xây dựng, cải tiến mô hình, phân tích, thí nghiệm loại bỏ | Mô hình tốt nhất, phân tích |
| 4 | 8–10 | Viết tài liệu, hoàn thiện đồ án | Tài liệu cuối |
| 5 | 10–13 | Sửa theo phản hồi | Tài liệu và mã bản cuối |

Trang đầu đề xuất ghi 12 tuần, nhưng bảng kế hoạch chạy tới tuần 13 và tuần 8 thuộc cả hai giai đoạn. Đây là điểm chưa nhất quán trong bản gốc.

: Bảng 8. Nguồn lực theo đề xuất.

| Nhóm | Yêu cầu | Ghi chú |
|:---|:------|:---------|
| Nhân sự | Ba thành viên phụ trách giá và vĩ mô, BCTC và OCR, tin tức | Người phụ trách mô hình và tích hợp chốt ở tuần 1 |
| Tính toán | GPU cho QLoRA và suy luận | Mục tiêu suy luận trong 8 GB VRAM, thuê GPU khi cần |
| Dữ liệu | API, PDF, kho tin tức | Bộ nhớ đệm, điểm lưu, quản lý phiên bản, lưu nguồn gốc |
| Phần mềm | Python, PyMuPDF và OCR, Hugging Face, FastAPI, Streamlit | Khóa phiên bản môi trường để tái lập |

# 5. Thay đổi so với đề xuất trong quá trình làm

## 5.1. Dòng thời gian

Hình 3 cho thấy các mốc đổi hướng. Phần lớn thay đổi diễn ra trong khoảng hai tuần sau đề xuất, khi mô hình đầu tiên được chạy và dữ liệu được kiểm kỹ hơn.

![Hình 3. Các mốc của đề tài năm 2026. Khoảng cách trên trục không theo tỷ lệ thời gian.](fig/p1_timeline.png){width=16.5cm}

## 5.2. Bảng thay đổi

Bảng 9 so đề xuất với hiện trạng. Trong bảng, MHQc là LightGBM [55] năm kỳ hạn huấn luyện lại theo quý, 79 cột; bản chạy thời gian thực có 65 cột. S800 và S1872 là hai checkpoint LoRA trên Qwen2.5-1.5B tại bước 800 và 1.872. Head 1 là phần dự báo, head 2 là phần giải thích. Fact sheet là bảng dữ kiện tiếng Việt dựng sẵn cho từng mẫu. C1–C7 là bộ kiểm tự động bảy tiêu chí của lời giải thích, trong đó C3 kiểm mọi con số có trong fact sheet. Dev là ba fold phát triển 2023, 2024, 2025H1; inner là 10% số ngày cuối của phần train, dùng để chọn mô hình. Chi tiết nằm ở báo cáo Giai đoạn 3.

: Bảng 9. Đề xuất ngày 12/10/2026 so với hiện trạng ngày 31/10/2026.

| Khía cạnh | Đề xuất | Hiện trạng | Lý do |
|:----|:------|:-------|:-------|
| Câu hỏi dự báo | Giá của mã có tăng không | Mã mạnh hơn, yếu hơn hay ngang thị trường | Nhãn giá tuyệt đối chủ yếu đoán chiều thị trường chung |
| Kỳ hạn | 5 phiên | Vẫn 5 phiên; MHQc học kỳ hạn 1–5, chấm ở 5 | Đã cân nhắc 1 ngày ngày 21/10 và giữ nguyên |
| Nhãn | Nhị phân theo giá tuyệt đối | Ba lớp, so với trung vị cùng ngày, dải FLAT theo biến động riêng, $k = 0{,}270749$ | Nhãn ±1% đời giữa làm FLAT gắn với mức biến động |
| Đầu ra dự báo | Một xác suất P(UP) | Điểm xếp hạng trong ngày, hiệu chỉnh thành xác suất ba lớp | Bài toán xếp hạng; thực tế chỉ phát ra UP và DOWN |
| Kiến trúc | Một backbone dùng chung, hai nhánh | Hai head tách rời, nối qua file dự đoán | Mô hình chung thua LightGBM và học không ổn định |
| Mô hình dự báo | Qwen2.5-1.5B và MLP | MHQc | LightGBM tốt hơn; lưới mạng chuỗi hòa ở mức tốt nhất |
| Mô hình giải thích | Qwen2.5-1.5B-Instruct, QLoRA 4-bit | Qwen2.5-1.5B, LoRA $r = 16$, $\alpha = 32$, không lượng tử | Thang 1.5B, 3B, 7B cho chất lượng gần nhau, chọn bản nhỏ |
| Nguồn cho dự báo | Giá, BCTC, BCTN, ESG, tin, vĩ mô | Kỹ thuật, giao dịch, độ phủ tin, vĩ mô, lịch, ngành; bỏ BCTC và ESG số | BCTC số 0/22 đặc trưng qua cổng; ESG số 0/3 fold |
| Sổ lệnh, khối ngoại | Chưa nêu | Chỉ dùng số lùi 1 phiên | Số cuối ngày chưa công bố lúc 14:45 |
| Đầu vào giải thích | Tiền tố số, văn bản, nhãn dự báo | Chỉ chữ: fact sheet và câu kịch bản | Đơn giản hóa sau khi tách head |
| Mốc thời gian | Vĩ mô 14:45, tin 15:00 | Mọi dữ liệu trước 14:45, tin trước 14:15 | Thống nhất thời điểm dự báo |
| Chỉ số chính | MCC | AUC UP/DOWN và Rank-IC; C1–C7 cho giải thích | MCC cũ phần lớn đến từ lối tắt biến động |
| Chia tập | Theo thời gian, cuốn chiếu | Ba fold phát triển, tập inner, test chấm một lần | Giảm thiên lệch chọn lựa |
| Phạm vi, quy mô | 48 mã HOSE và HNX, 75.672 mẫu | 48 mã, từ tập val còn 47 mã; 79.676 dòng, 127 cột | Xác định lại khi dựng dữ liệu; ITA ngừng từ 26/09/2024 |

## 5.3. Lý do chính

**Mô hình chung không học được chiều giá.** Trên dữ liệu đời giữa, MCC val của mô hình chung là 0,059 so với LightGBM 0,107, chênh −0,048 [−0,079; −0,019]. Khả năng phân biệt tăng và giảm trên val chỉ đạt 0,477, không hơn đoán ngẫu nhiên. Trong các lượt chạy có cả hiện tượng sụp hẳn, và việc tắt nhánh giải thích cũng không cứu được nhánh dự báo.

**Nhãn cũ đo sai điều cần đo.** Với ngưỡng cố định ±1 điểm phần trăm, tỷ lệ FLAT giảm từ 35,6% ở nhóm biến động thấp xuống 17,9% ở nhóm biến động cao, nên mô hình có thể đạt MCC khá chỉ nhờ nhận ra mã ít dao động. Nhãn so với trung vị và dải theo biến động riêng đã loại lối tắt này. Nhóm cũng không dùng nhãn giá tuyệt đối làm nhãn chính, vì 62% mẫu cùng chiều với số đông mã trong ngày và tập val chỉ có 114 phiên.

**BCTC và ESG số không có tín hiệu đo được.** Không đặc trưng BCTC nào trong 22 đặc trưng qua được cổng kiểm định, và 18 cột ESG số không đạt ở fold nào. Thí nghiệm bỏ nhóm cho thấy tin tức chỉ đóng góp khoảng −0,001 AUC khi bị bỏ, trong khi giá là −0,027 và luồng lệnh là −0,012.

**Tín hiệu vốn yếu.** Khi đổi mô hình không làm chỉ số tăng, nhóm ghi nhận kết quả hòa thay vì tiếp tục tối ưu trên val. Từ 28/10 sản phẩm chỉ giữ dự đoán mã so với thị trường và không dự đoán thị trường chung.

## 5.4. Các đầu vào khác của giai đoạn này

**Bản nháp bài báo về dữ liệu.** Ngày 13/10 nhóm có bản nháp mô tả đường ống dữ liệu, với một kết luận âm tính đáng chú ý: thêm vĩ mô sạch vào mô hình giá không cho mức tăng có ý nghĩa, khoảng tin cậy chứa 0 ở cả bốn fold. Hồ sơ không có xác nhận bài đã được nộp hay chấp nhận. Bản nháp có nhiều lỗi trích dẫn (8 trong 13 trích dẫn thân bài) và nhiều chi tiết không truy được nguồn, nên báo cáo này không dùng lại danh mục tham khảo và các số đo hệ thống của nó.

**Ghi chú kỹ thuật bên ngoài ngày 21/10.** Nhóm nhận một ghi chú góp ý về dữ liệu đa tần suất và kiến trúc hai head, được nhóm ghi nhận là góp ý của ChatGPT, nên được xem là góp ý bên ngoài. Nhóm giữ lại các ý: huấn luyện head dự báo trước, head giải thích theo dự đoán; không đưa lời giải thích mục tiêu vào đầu vào dự báo; phải so với lớp đa số. Nhóm bỏ các ý: nhãn so với VN-Index (mốc đúng là trung vị các mã); nhãn giá tuyệt đối làm nhãn chính; ưu tiên embedding tin và gated fusion. Gated fusion, cross-attention và các đặc trưng tuổi, sự kiện cho BCTC, ESG trong ghi chú không được hiện thực.

# 6. Đối chiếu tiêu chí với thực tế đến 31/10/2026

## 6.1. Tiêu chí thành công

Bảng 10 đối chiếu từng tiêu chí của Bảng 5. Số liệu khớp báo cáo Giai đoạn 3. Tập test có 13.959 dòng, 297 phiên và mỗi head chỉ được chấm một lần.

: Bảng 10. Tiêu chí thành công đối chiếu với thực tế.

| Tiêu chí | Thực tế | Kết luận |
|:------|:-----------|:---|
| Dữ liệu: truy nguyên, không vi phạm thời điểm | Có nhiều lớp chặn rò rỉ, chia theo thời gian, embargo 5 phiên. Còn hai vấn đề mới phát hiện: 6 trong 8 cột vĩ mô tổng hợp cũ của bản 79 cột dùng số cùng ngày theo lịch Mỹ; khối ngoại cộng dồn trong fact sheet gồm cả phiên $t$ ở 8,5% fact sheet train và val | **Đạt một phần** |
| Dự báo: hơn đối chứng mạnh, có khoảng tin cậy | Thước đo đổi sang AUC UP/DOWN. MHQc dev 0,561, test 0,520 [0,497; 0,544], cận dưới dưới 0,5. So với LightGBM một kỳ hạn: +0,012 [−0,008; +0,033], chưa có ý nghĩa. Chênh lệch nhóm 20% cao và thấp +0,17 điểm phần trăm, nhỏ hơn phí khoảng 0,4% | **Chưa đạt** |
| Giải trình: có nguồn, đúng số, báo độ phủ | S800 trên 1.000 mẫu test: C1–C7 97,4%, C3 100%, từ chối 0,0%. S1872 đang chạy đạt 99,3% trên val, không có số test. Mới ở mức luật tự động, chưa kiểm từng mệnh đề, chưa có đọc mù của con người | **Đạt một phần** |
| Hệ thống: 8 GB VRAM | Head 2 1.5B cấp phát 4,08 GB ở bản S1872 | **Đạt** với head 2 |
| Hệ thống: p95 dưới 500 ms | Không có số đo trong tài liệu đã rà soát. Nhánh dự báo nay là LightGBM, không phải LLM như lúc đặt tiêu chí | **Chưa đo** |

Một kết quả tích cực của phần dự báo vẫn đứng vững ngoài mẫu: học nhiều kỳ hạn hơn một kỳ hạn huấn luyện lại theo quý, +0,014 [+0,002; +0,027] trên test. Tuy nhiên, điều này không đủ để bác giả thuyết không có kỹ năng.

## 6.2. Đầu ra và câu hỏi nghiên cứu

: Bảng 11. Bốn đầu ra của đề xuất.

| Đầu ra | Thực tế | Kết luận |
|:----|:-----------|:---|
| Bộ dữ liệu có phiên bản | 12 phiên bản ground truth chính, 2 hệ nhãn, 9 gói huấn luyện; bản chính thức 79.676 dòng, 127 cột | **Đạt, đổi hình thức** |
| Mô hình FinSTAR | Hai model đã đóng băng: MHQc và LoRA Qwen2.5-1.5B | **Đổi** kiến trúc |
| Đối chuẩn nghiên cứu | Benchmark 18 mô hình và mốc động lượng trên dev, thí nghiệm bỏ sáu nhóm cột, test một lần. XGBoost và pipeline văn bản cộng XGBoost không làm đúng nguyên dạng; LightGBM và embedding tin được dùng thay | **Đạt, đổi nội dung** |
| Nguyên mẫu ứng dụng | Có giao diện web và kiểm chứng thời gian thực từ 22/10; đến 31/10 đã niêm phong 6 phiên, mới chấm 1 phiên | **Đạt một phần** |

: Bảng 12. Ba câu hỏi nghiên cứu ban đầu.

| Câu hỏi | Trả lời đến 31/10/2026 | Trạng thái |
|:---|:-----------|:---|
| CH1: biểu diễn giá | Không thấy thí nghiệm so ba biểu diễn trong tài liệu đã rà soát. Giá điều chỉnh theo thời điểm được chọn vì đúng thời điểm, không phải nhờ kết quả so sánh | **Chưa trả lời** |
| CH2: giá trị tăng thêm của BCTC, BCTN, tin | Gần như không có với dự báo: BCTC số 0/22, ESG số 0/3 fold, tin khoảng −0,001 AUC. Các nguồn này vẫn có ích cho giải thích | **Trả lời, âm tính** |
| CH3: đa nhiệm so với tách rời | Mô hình chung thua LightGBM ở dự báo, nên nhóm chuyển sang tách head. Không có phép so đầy đủ, vì phần chấm head 2 của mô hình chung trên nhãn mới đã bị hủy | **Trả lời một phần** |

## 6.3. Đánh giá lại các khẳng định trong đề xuất

Đề xuất và bản nháp bài báo có nhiều khẳng định mạnh. Bảng 13 ghi lại những khẳng định đã thay đổi. Các câu "100%" trong bảng là lời của đề xuất, không phải kết luận của báo cáo này.

: Bảng 13. Khẳng định của đề xuất và kết quả đánh giá lại.

| Đề xuất ghi | Đánh giá lại ở giai đoạn sau |
|:--------|:-----------------|
| 1.226 kỳ BCTC "sạch 100%", "cân đối 100%" | Phần lớn phép kiểm cân đối đúng theo cách dựng dữ liệu, vì nợ phải trả được tính từ tài sản và vốn chủ, nên không phát hiện được lỗi đơn vị. Đối chiếu với Vietcap cho 173/1.226 kỳ lỗi đơn vị; một phép so với vốn hóa ghi 281/1.226 dòng nhưng chưa tái lập được. Hai cách đếm khác nhau. Head 1 không dùng BCTC số, fact sheet dùng số từ Vietcap |
| Pipeline ESG đạt toàn bộ bài test tự động | Test phần mềm không đo độ đúng của dữ kiện. Đối chiếu 20 mẫu với PDF cho thấy 25/66 ý về quản trị sai |
| Loại trừ toàn bộ rò rỉ nhìn trước | Nhiều lớp chặn có tác dụng, nhưng tổng hợp cuối cùng vẫn phát hiện hai vấn đề thời điểm dữ liệu ở Bảng 10 |
| Dữ liệu đã đóng băng, sẵn sàng huấn luyện | Sau đề xuất còn nhiều phiên bản: ground truth đến v12, bảng huấn luyện đến v4.4; nhãn được định nghĩa lại hoàn toàn |
| 80.832 phiên OHLCV | Con số này là số dòng. Số cuối là 81.744 dòng, 1.703 phiên |
| 28.321 bài tin dùng để huấn luyện | Dữ liệu tin được làm lại: 61.173 bài sau làm sạch, 20.904 bài dùng được |
| Phạm vi HOSE và HNX | Tài liệu dự án sau đó ghi 48 mã HOSE; riêng ITA ngừng giao dịch từ 26/09/2024 và hiện ở UPCoM |

Các con số trong Bảng 4 vì vậy nên được đọc như ảnh chụp tại ngày 12/10, không phải như mô tả dữ liệu cuối cùng.

# 7. Thảo luận

**Tổng quan định hướng đúng bài toán, nhưng quá lạc quan về tín hiệu.** Hầu hết công trình trong phiếu đọc báo cáo cải thiện so với mốc so sánh, nên đề xuất ngầm kỳ vọng thêm nguồn và thêm kiến trúc sẽ giúp dự báo. Thực tế ngược lại. Có hai cách lý giải. Một là thiên lệch công bố: kết quả âm tính ít được đăng hơn. Hai là khác bối cảnh: nhiều bài dùng benchmark phi tài chính hoặc thị trường khác, và không phải bài nào cũng dùng kiểm tra chặt như chấm test một lần. Với nhóm, bài học là phần tổng quan nên có một cột riêng ghi thiết kế đánh giá của từng bài, chứ không chỉ ghi kết quả.

**Ý tưởng từ tổng quan vẫn có giá trị với phần giải thích.** Các bài về đo độ trung thành và xác minh bằng chứng [10, 18, 27, 44] đã định hướng đúng khi tách bộ kiểm khỏi mô hình sinh. Đây là phần của đề xuất giữ được gần nguyên vẹn. Mô hình nhỏ cũng đủ dùng cho việc viết: thang 1.5B, 3B, 7B cho chất lượng gần nhau. Ngược lại, luận cứ decoder-only cho chuỗi số [40] không chuyển được sang lợi suất cổ phiếu trong đề tài này.

**Đa nhiệm cần được kiểm chứng sớm hơn.** Đề xuất lấy đa nhiệm làm thiết kế trung tâm dựa trên bằng chứng từ tác vụ NLP [26]. Khi nhánh dự báo không học được, cả kiến trúc phải đổi. Nếu một phép so nhỏ giữa mô hình cây và mô hình chung được làm ngay từ đầu, nhóm có thể đổi hướng sớm hơn. Điều này cũng lý giải vì sao CH3 chưa có câu trả lời đầy đủ.

**Khẳng định về chất lượng dữ liệu cần đi kèm phép đo độc lập.** Các nhãn "đã kiểm chứng" trong đề xuất dựa trên kiểm tra nội bộ của chính pipeline. Mục 6.3 cho thấy những phép kiểm như vậy có thể đúng về hình thức mà không phát hiện lỗi thật. Đối chiếu với một nguồn độc lập, như Vietcap cho BCTC hay PDF gốc cho ESG, mới cho biết chất lượng thực.

**Hạn chế của báo cáo.** Thứ nhất, cột nội dung của phiếu đọc chưa đối chiếu bài gốc, nên các nhận định ở Mục 3 mang tính tóm tắt theo phiếu. Thứ hai, tiêu chí chọn bài được suy ra sau, không phải quy trình hệ thống chốt trước. Thứ ba, khoảng trống K2 cần đọc lại bài gốc để khẳng định. Thứ tư, bản viết lại nhìn từ thời điểm sau, nên phần diễn giải có thể chịu ảnh hưởng của việc đã biết kết quả; vì vậy Mục 4 được tách riêng và giữ đúng nội dung đề xuất.

# 8. Kết luận

Giai đoạn 1 đã xác định bài toán, đọc 48 công trình và đề xuất một Transformer nhỏ đa nhiệm cho dự báo và giải trình trên thị trường Việt Nam. Tổng quan cho thấy năm khoảng trống: thị trường và ngôn ngữ Việt Nam, ràng buộc thời điểm, dự báo đi cùng giải thích được kiểm chứng, ESG trong dự báo, và bằng chứng về đa nhiệm trên tài chính.

Đến 31/10/2026, đề tài vẫn giữ kỳ hạn 5 phiên, năm nguồn dữ liệu và mục tiêu giải thích có kiểm chứng, nhưng đã đổi nhãn, kiến trúc và mô hình dự báo. Tiêu chí dự báo chưa đạt: AUC test 0,520 [0,497; 0,544]. Tiêu chí giải trình đạt ở mức luật tự động: 97,4% trên test với S800. Tiêu chí 8 GB VRAM đạt với head 2, còn độ trễ p95 chưa được đo. Trong ba câu hỏi ban đầu, CH2 có câu trả lời âm tính rõ ràng, CH3 mới được trả lời một phần, và CH1 chưa được thực hiện.

Việc còn lại liên quan đến phạm vi giai đoạn này gồm đọc lại bài gốc của các công trình được dùng làm luận cứ chính, thực hiện hoặc chính thức đóng CH1, đo độ trễ của hệ thống đang chạy, và tổ chức đọc mù cho phần giải thích.

# Phụ lục A. Bảng tóm tắt 48 công trình

Bảng A1 giữ thứ tự phiếu đọc, số trong cột đầu cũng là số tài liệu tham khảo. Cột CĐ là chủ đề: A, Dự báo đa phương thức; B, LLM, Transformer cho chuỗi thời gian; C, Mô hình tài chính chuyên biệt; D, Sinh giải thích và tính trung thành; E, ESG và văn bản tài chính; F, Đánh giá và benchmark. Cột Ý chính tóm tắt theo phiếu đọc, chưa đối chiếu bài gốc. Cột Kiểm cho biết thông tin thư mục sau khi đối chiếu ngày 30–31/10/2026.

: Bảng A1. Tóm tắt 48 công trình theo phiếu đọc.

| Số | Công trình | Nơi đăng | CĐ | Ý chính | Kiểm |
|:-|:-----|:----|:-|:----------|:--|
| [1] | Karadaş và cộng sự (2025) | ICAART | A | Ghép giá với sắc thái từ tweet, tin (ChatGPT-4o, FinBERT), dự báo bằng LSTM cho ba mã Mỹ. | Khớp |
| [2] | Pei và cộng sự (2025) | PAIS @ ECAI | A | Hợp nhất giá, vĩ mô, tin và báo cáo bằng Transformer, phân loại hướng giá 5 doanh nghiệp FTSE100. | Khớp |
| [3] | Bui và cộng sự (2025) | EUSIPCO | C | Transformer Encoder với Time2Vec và chọn đặc trưng theo tương quan; chỉ dùng chuỗi giá. | Khớp |
| [4] | FinSight, Jin và cộng sự (2026) | ACL | F | Hệ đa tác tử viết báo cáo nghiên cứu tài chính có biểu đồ; không trực tiếp dự báo tăng giảm. | Khớp |
| [5] | FinCall-Surprise, Shu và cộng sự (2026) | ACL | E | Benchmark earnings call có transcript, audio, slide; cảnh báo accuracy gây hiểu nhầm khi lệch lớp. | Khớp |
| [6] | InvestorBench, Li và cộng sự (2025) | ACL | F | Benchmark tác tử LLM cho quyết định đa tài sản, so nhiều backbone trong cùng môi trường. | Khớp |
| [7] | Koval và cộng sự (2025) | IJCNLP-AACL | A | Chuỗi xen kẽ văn bản và lợi suất, chuyên gia riêng cho từng phương thức, căn chỉnh chéo; dữ liệu FNSPID. | Khớp |
| [8] | VTA, Koa và cộng sự (2026) | ICLR | D | Verbal Technical Analysis: kết hợp suy luận ngôn từ và suy luận ẩn trên chuỗi giá. | Đã sửa |
| [9] | STRUX, Lu và cộng sự (2025) | NAACL | D | Cô đọng tài liệu dài thành bảng dữ kiện, chỉ ra dữ kiện thuận lợi, bất lợi rồi ra quyết định. | Khớp |
| [10] | FinDVer, Zhao và cộng sự (2024) | EMNLP | F | Xác minh phát biểu trên tài liệu tài chính dài, kèm bằng chứng và giải thích. | Khớp |
| [11] | DataTales, Yang và cộng sự (2024) | EMNLP | F | Sinh văn bản từ dữ liệu thị trường; mô hình còn yếu về độ chính xác và chiều sâu. | Khớp |
| [12] | FinDAP, Ke và cộng sự (2025) | EMNLP | C | Nghiên cứu có hệ thống các bước hậu huấn luyện để tạo LLM tài chính. | Khớp |
| [13] | AlphaAgent, Tang và cộng sự (2025) | KDD | C | Tác tử LLM khai phá alpha, có điều chuẩn để chống suy giảm alpha; đánh giá bằng backtest. | Khớp |
| [14] | CryptoTrade, Li và cộng sự (2024) | EMNLP | C | Tác tử LLM cho tiền mã hóa, ghép dữ liệu on-chain, tin và cơ chế phản tư. | Khớp |
| [15] | Koval và cộng sự (2024) | Findings EMNLP | A | Dự báo earnings quý sau từ số kế toán, vĩ mô và văn bản dài; mỗi nguồn mang thông tin riêng. | Đã sửa |
| [16] | Bonnier (2024) | Findings ACL | A | Tabular-Text Transformer hai luồng; xét cách mã hóa số, cách hợp nhất và độ bất định. | Đã sửa |
| [17] | TabPFN, Hollmann và cộng sự (2025) | Nature | B | Transformer tiền huấn luyện trên dữ liệu tổng hợp cho bảng nhỏ. | Đã sửa |
| [18] | Siegel và cộng sự (2024) | ACL | D | Đo độ trung thành của giải thích tự do qua thay đổi xác suất dự đoán. | Khớp |
| [19] | FinAnchor, He và cộng sự (2026) | arXiv | E | Căn chỉnh biểu diễn của nhiều LLM khi đọc văn bản tài chính dài; chỉ dùng văn bản. | Preprint |
| [20] | PatchTST, Nie và cộng sự (2023) | ICLR | B | Chia chuỗi thành patch, chiếu tuyến tính, xử lý độc lập từng kênh. | Khớp |
| [21] | Time-LLM, Jin và cộng sự (2024) | ICLR | B | Tái lập trình patch số qua nguyên mẫu văn bản để đưa vào LLM giữ nguyên trọng số. | Khớp |
| [22] | ChatTime, Wang và cộng sự (2025) | AAAI | B | Coi chuỗi số như một ngoại ngữ, mở rộng từ vựng để vào ra hai chiều số và chữ. | Đã sửa |
| [23] | UniTS, Gao và cộng sự (2024) | NeurIPS | B | Một backbone chia sẻ cho nhiều tác vụ chuỗi thời gian. | Khớp |
| [24] | PEN, Li và cộng sự (2023) | AAAI | D | Căn chỉnh dự báo hướng giá với việc chọn câu làm giải thích; giải thích ở mức trích câu. | Khớp |
| [25] | SEP, Koa và cộng sự (2024) | WWW | D | Tóm tắt, giải thích, dự báo với tác tử tự phản tư; tự sinh dữ liệu giải thích. | Khớp |
| [26] | Hsieh và cộng sự (2023) | Findings ACL | D | Mô hình nhỏ học đồng thời nhãn và lý do được chưng cất từ mô hình lớn. | Đã sửa |
| [27] | Parcalabescu, Frank (2024) | ACL | D | Đo tính tự nhất quán giữa giải thích và dự đoán của mô hình ngôn ngữ. | Khớp |
| [28] | PIXIU, Xie và cộng sự (2023) | NeurIPS | C | Mô hình FinMA, tập chỉ dẫn và benchmark mở cho các tác vụ tài chính. | Khớp |
| [29] | FinGPT, Yang và cộng sự (2023) | IJCAI FinLLM | C | Khung mã nguồn mở tinh chỉnh LLM tài chính bằng LoRA, QLoRA. | Khớp |
| [30] | multivariateGPT, Loza và cộng sự (2025) | arXiv | B | Decoder-only cho chuỗi hỗn hợp biến số và biến phân loại, thử trên dữ liệu y tế. | Đã sửa |
| [31] | AlphaFin, Li và cộng sự (2024) | LREC-COLING | C | Bộ dữ liệu và khung Stock-Chain dùng truy xuất tăng cường cho dự báo và hỏi đáp tài chính. | Đã sửa |
| [32] | Stockformer, Ma và cộng sự (2025) | ESWA | C | Wavelet với self-attention đa nhiệm, dự báo đồng thời lợi suất và xu hướng; cổ phiếu Trung Quốc. | Đã sửa |
| [33] | RiskAwareTNet, Nova và cộng sự (2025) | ECCE | C | BiLSTM và Transformer đa nhiệm, dự báo giá và rủi ro cho hai mã Mỹ. | Khớp |
| [34] | NumHTML, Yang và cộng sự (2022) | AAAI | C | Transformer phân cấp nhận biết loại con số trong earnings call, tối ưu đa nhiệm Pareto. | Khớp |
| [35] | FinTral, Bhatia và cộng sự (2024) | Findings ACL | C | Họ mô hình đa phương thức tài chính dựa trên Mistral-7B. | Đã sửa |
| [36] | MSGCA, Zong và cộng sự (2025) | CAIS | A | Gated cross-attention hợp nhất chỉ báo kỹ thuật, tin và đồ thị quan hệ. | Đã sửa |
| [37] | ESGLens, Yang, Chen (2026) | arXiv | E | RAG kết hợp LLM bóc tách báo cáo ESG theo chuẩn GRI và dự đoán điểm ESG. | Preprint |
| [38] | MASTER, Li và cộng sự (2024) | AAAI | C | Transformer dẫn hướng bằng thông tin thị trường, mô hình hóa tương quan giữa các mã. | Khớp |
| [39] | Sun và cộng sự (2025) | ICAIF | D | Bộ thước đo độ bền của NLP tài chính trước trôi ngữ nghĩa, có điểm nhất quán dựa trên NLI. | Khớp |
| [40] | AutoTimes, Liu và cộng sự (2024) | NeurIPS | B | Chiếu patch tuyến tính vào embedding của LLM decoder-only, dự báo tự hồi quy. | Đã sửa |
| [41] | Gruver và cộng sự (2023) | NeurIPS | B | Token hóa chuỗi số như văn bản, đưa vào LLM để dự báo không cần huấn luyện lại. | Khớp |
| [42] | One Fits All, Zhou và cộng sự (2023) | NeurIPS | B | Đóng băng Transformer tiền huấn luyện, chỉ tinh chỉnh tầng đầu vào và đầu ra. | Đã sửa |
| [43] | MOMENT, Goswami và cộng sự (2024) | ICML | B | Họ mô hình nền tảng mở cho chuỗi thời gian, tiền huấn luyện kiểu che mặt nạ. | Khớp |
| [44] | FinQA, Chen và cộng sự (2021) | EMNLP | F | Hỏi đáp suy luận số trên báo cáo tài chính, sinh chương trình kiểm tra được. | Đã sửa |
| [45] | TAT-QA, Zhu và cộng sự (2021) | ACL-IJCNLP | F | Hỏi đáp trên nội dung lai giữa bảng và văn bản tài chính. | Đã sửa |
| [46] | MultiHiertt, Zhao và cộng sự (2022) | ACL | F | Suy luận số trên nhiều bảng phân cấp và văn bản dài. | Khớp |
| [47] | Koval và cộng sự (2023) | Findings ACL | E | Dự báo earnings surprise từ toàn văn biên bản họp công bố kết quả. | Đã sửa |
| [48] | Koval và cộng sự (2024) | Findings EACL | E | So sánh báo cáo năm liền kề để lọc phần lặp, phục vụ dự báo tài chính. | Đã sửa |


# Tài liệu tham khảo

::: {custom-style="RefItem"}
[1] F. Karadaş, B. Eravcı, A. Özbayoğlu, "Multimodal Stock Price Prediction," in *Proc. ICAART*, 2025, pp. 687–694.
:::

::: {custom-style="RefItem"}
[2] Y. Pei, J. Cartlidge, A. Mandal, D. Gold, E. Marcilio, R. Mazzon, "Cross-Modal Temporal Fusion for Financial Market Forecasting," *Frontiers in Artificial Intelligence and Applications* (PAIS @ ECAI 2025), 2025, doi: 10.3233/FAIA251474.
:::

::: {custom-style="RefItem"}
[3] N. K. H. Bui, N. D. Chien, P. Kovács, G. Bognár, "Transformer Encoder and Multi-features Time2Vec for Financial Prediction," in *Proc. EUSIPCO*, 2025, pp. 1682–1686.
:::

::: {custom-style="RefItem"}
[4] J. Jin, Y. Zhang, Y. Xu, H. Qian, Y. Zhu, Z. Dou, "FinSight: Towards Real-World Financial Deep Research," in *Proc. ACL*, 2026, pp. 5868–5894.
:::

::: {custom-style="RefItem"}
[5] D. Shu, Y. Liu, H. Zhang, M. Du, "FinCall-Surprise: A Large Scale Multi-modal Benchmark for Earning Surprise Prediction," in *Proc. ACL*, 2026, pp. 13357–13370.
:::

::: {custom-style="RefItem"}
[6] H. Li et al., "INVESTORBENCH: A Benchmark for Financial Decision-Making Tasks with LLM-based Agent," in *Proc. ACL*, 2025, pp. 2509–2525.
:::

::: {custom-style="RefItem"}
[7] R. Koval, N. Andrews, X. Yan, "Multimodal Language Models for Financial Forecasting from Interleaved Sequences of Text and Time Series," in *Proc. IJCNLP-AACL*, 2025, pp. 987–1001.
:::

::: {custom-style="RefItem"}
[8] K. J. L. Koa, J. Chen, Y. Ma, H. Zheng, T.-S. Chua, "Reasoning on Time-Series for Financial Technical Analysis," in *Proc. ICLR*, 2026; arXiv:2511.08616.
:::

::: {custom-style="RefItem"}
[9] Y. Lu, Y. Hu, H. Foroosh, W. Jin, F. Liu, "STRUX: An LLM for Decision-Making with Structured Explanations," in *Proc. NAACL (Short Papers)*, 2025, pp. 131–141.
:::

::: {custom-style="RefItem"}
[10] Y. Zhao et al., "FinDVer: Explainable Claim Verification over Long and Hybrid-content Financial Documents," in *Proc. EMNLP*, 2024, pp. 14739–14752.
:::

::: {custom-style="RefItem"}
[11] Y. Yang, Q. Liu, M.-Y. Kan, "DataTales: A Benchmark for Real-World Intelligent Data Narration," in *Proc. EMNLP*, 2024, pp. 10764–10788.
:::

::: {custom-style="RefItem"}
[12] Z. Ke, Y. Ming, X.-P. Nguyen, C. Xiong, S. Joty, "Demystifying Domain-adaptive Post-training for Financial LLMs," in *Proc. EMNLP*, 2025, pp. 31021–31047.
:::

::: {custom-style="RefItem"}
[13] Z. Tang et al., "AlphaAgent: LLM-Driven Alpha Mining with Regularized Exploration to Counteract Alpha Decay," in *Proc. ACM SIGKDD*, 2025, pp. 2813–2822.
:::

::: {custom-style="RefItem"}
[14] Y. Li, B. Luo, Q. Wang, N. Chen, X. Liu, B. He, "CryptoTrade: A Reflective LLM-based Agent to Guide Zero-shot Cryptocurrency Trading," in *Proc. EMNLP*, 2024, pp. 1094–1106.
:::

::: {custom-style="RefItem"}
[15] R. Koval, N. Andrews, X. Yan, "Financial Forecasting from Textual and Tabular Time Series," in *Findings of EMNLP*, 2024, pp. 8289–8300.
:::

::: {custom-style="RefItem"}
[16] T. Bonnier, "Revisiting Multimodal Transformers for Tabular Data with Text Fields," in *Findings of ACL*, 2024, pp. 1481–1500.
:::

::: {custom-style="RefItem"}
[17] N. Hollmann et al., "Accurate predictions on small data with a tabular foundation model," *Nature*, vol. 637, no. 8045, pp. 319–326, 2025.
:::

::: {custom-style="RefItem"}
[18] N. Siegel, O.-M. Camburu, N. Heess, M. Perez-Ortiz, "The Probabilities Also Matter: A More Faithful Metric for Faithfulness of Free-Text Explanations in Large Language Models," in *Proc. ACL (Short Papers)*, 2024, pp. 530–546.
:::

::: {custom-style="RefItem"}
[19] Z. He, H. Zhang, Y. Liu, S. Wu, M. Du, "FinAnchor: Aligned Multi-Model Representations for Financial Prediction," arXiv:2602.20859, 2026 (preprint).
:::

::: {custom-style="RefItem"}
[20] Y. Nie, N. H. Nguyen, P. Sinthong, J. Kalagnanam, "A Time Series is Worth 64 Words: Long-term Forecasting with Transformers," in *Proc. ICLR*, 2023; arXiv:2211.14730.
:::

::: {custom-style="RefItem"}
[21] M. Jin et al., "TIME-LLM: Time Series Forecasting by Reprogramming Large Language Models," in *Proc. ICLR*, 2024, pp. 23857–23880.
:::

::: {custom-style="RefItem"}
[22] C. Wang et al., "ChatTime: A Unified Multimodal Time Series Foundation Model Bridging Numerical and Textual Data," in *Proc. AAAI*, vol. 39, no. 12, pp. 12694–12702, 2025.
:::

::: {custom-style="RefItem"}
[23] S. Gao, T. Koker, O. Queen, T. Hartvigsen, T. Tsiligkaridis, M. Zitnik, "UniTS: A Unified Multi-Task Time Series Model," in *Proc. NeurIPS*, 2024, pp. 140589–140631.
:::

::: {custom-style="RefItem"}
[24] S. Li, W. Liao, Y. Chen, R. Yan, "PEN: Prediction-Explanation Network to Forecast Stock Price Movement with Better Explainability," in *Proc. AAAI*, vol. 37, no. 4, pp. 5187–5194, 2023.
:::

::: {custom-style="RefItem"}
[25] K. J. L. Koa, Y. Ma, R. Ng, T.-S. Chua, "Learning to Generate Explainable Stock Predictions using Self-Reflective Large Language Models," in *Proc. The Web Conference*, 2024, pp. 4304–4315.
:::

::: {custom-style="RefItem"}
[26] C.-Y. Hsieh et al., "Distilling Step-by-Step! Outperforming Larger Language Models with Less Training Data and Smaller Model Sizes," in *Findings of ACL*, 2023, pp. 8003–8017.
:::

::: {custom-style="RefItem"}
[27] L. Parcalabescu, A. Frank, "On Measuring Faithfulness or Self-consistency of Natural Language Explanations," in *Proc. ACL*, 2024, pp. 6048–6089.
:::

::: {custom-style="RefItem"}
[28] Q. Xie et al., "PIXIU: A Comprehensive Benchmark, Instruction Dataset and Large Language Model for Finance," in *Proc. NeurIPS (Datasets and Benchmarks)*, 2023, pp. 33469–33484.
:::

::: {custom-style="RefItem"}
[29] H. Yang, X.-Y. Liu, C. D. Wang, "FinGPT: Open-Source Financial Large Language Models," FinLLM Symposium at IJCAI 2023; arXiv:2306.06031.
:::

::: {custom-style="RefItem"}
[30] A. J. Loza et al., "multivariateGPT: a decoder-only transformer for multivariate categorical and numeric data," arXiv:2505.21680, 2025 (preprint).
:::

::: {custom-style="RefItem"}
[31] X. Li et al., "AlphaFin: Benchmarking Financial Analysis with Retrieval-Augmented Stock-Chain Framework," in *Proc. LREC-COLING*, 2024; arXiv:2403.12582.
:::

::: {custom-style="RefItem"}
[32] B. Ma, Y. Xue, Y. Lu, J. Chen, "Stockformer: A price–volume factor stock selection model based on wavelet transform and multi-task self-attention networks," *Expert Systems with Applications*, vol. 273, art. 126803, 2025.
:::

::: {custom-style="RefItem"}
[33] A. A. Nova, M. N. Nagib, R. Pervez, J. Maua, M. Ahmed, M. F. Mridha, "RiskAwareTNet: A Multi-Task Deep Learning Framework for Stock Price Prediction and Risk Assessment," in *Proc. ECCE*, 2025, pp. 1–6.
:::

::: {custom-style="RefItem"}
[34] L. Yang, J. Li, R. Dong, Y. Zhang, B. Smyth, "NumHTML: Numeric-Oriented Hierarchical Transformer Model for Multi-Task Financial Forecasting," in *Proc. AAAI*, vol. 36, no. 10, pp. 11604–11612, 2022.
:::

::: {custom-style="RefItem"}
[35] G. Bhatia, E. M. B. Nagoudi, H. Cavusoglu, M. Abdul-Mageed, "FinTral: A Family of GPT-4 Level Multimodal Financial Large Language Models," in *Findings of ACL*, 2024, pp. 13064–13087.
:::

::: {custom-style="RefItem"}
[36] C. Zong, J. Wan, L. Cascone, H. Zhou, "Stock movement prediction with multimodal stable fusion via gated cross-attention mechanism," *Complex & Intelligent Systems*, vol. 11, no. 9, art. 396, 2025.
:::

::: {custom-style="RefItem"}
[37] T.-Y. Yang, M.-C. Chen, "ESGLens: An LLM-Based RAG Framework for Interactive ESG Report Analysis and Score Prediction," arXiv:2604.19779, 2026 (preprint).
:::

::: {custom-style="RefItem"}
[38] T. Li, Z. Liu, Y. Shen, X. Wang, H. Chen, S. Huang, "MASTER: Market-Guided Stock Transformer for Stock Price Forecasting," in *Proc. AAAI*, vol. 38, no. 1, pp. 162–170, 2024.
:::

::: {custom-style="RefItem"}
[39] Z. Sun, C. Xiao, A. Harit, J. Yu, "Quantifying Semantic Shift in Financial NLP: Robust Metrics for Market Prediction Stability," in *Proc. ACM ICAIF*, 2025, pp. 177–184.
:::

::: {custom-style="RefItem"}
[40] Y. Liu, G. Qin, X. Huang, J. Wang, M. Long, "AutoTimes: Autoregressive Time Series Forecasters via Large Language Models," in *Proc. NeurIPS*, 2024, pp. 122154–122184.
:::

::: {custom-style="RefItem"}
[41] N. Gruver, M. Finzi, S. Qiu, A. Wilson, "Large Language Models Are Zero-Shot Time Series Forecasters," in *Proc. NeurIPS*, 2023, pp. 19622–19635.
:::

::: {custom-style="RefItem"}
[42] T. Zhou, P. Niu, X. Wang, L. Sun, R. Jin, "One Fits All: Power General Time Series Analysis by Pretrained LM," in *Proc. NeurIPS*, 2023, pp. 43322–43355.
:::

::: {custom-style="RefItem"}
[43] M. Goswami, K. Szafer, A. Choudhry, Y. Cai, S. Li, A. Dubrawski, "MOMENT: A Family of Open Time-series Foundation Models," in *Proc. ICML*, PMLR vol. 235, 2024, pp. 16115–16152.
:::

::: {custom-style="RefItem"}
[44] Z. Chen et al., "FinQA: A Dataset of Numerical Reasoning over Financial Data," in *Proc. EMNLP*, 2021, pp. 3697–3711.
:::

::: {custom-style="RefItem"}
[45] F. Zhu et al., "TAT-QA: A Question Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance," in *Proc. ACL-IJCNLP*, 2021, pp. 3277–3287.
:::

::: {custom-style="RefItem"}
[46] Y. Zhao, Y. Li, C. Li, R. Zhang, "MultiHiertt: Numerical Reasoning over Multi Hierarchical Tabular and Textual Data," in *Proc. ACL*, 2022, pp. 6588–6600.
:::

::: {custom-style="RefItem"}
[47] R. Koval, N. Andrews, X. Yan, "Forecasting Earnings Surprises from Conference Call Transcripts," in *Findings of ACL*, 2023, pp. 8197–8209.
:::

::: {custom-style="RefItem"}
[48] R. Koval, N. Andrews, X. Yan, "Learning to Compare Financial Reports for Financial Forecasting," in *Findings of EACL*, 2024, pp. 500–512.
:::

::: {custom-style="RefItem"}
[49] S. Gu, B. Kelly, D. Xiu, "Empirical Asset Pricing via Machine Learning," *The Review of Financial Studies*, vol. 33, no. 5, pp. 2223–2273, 2020.
:::

::: {custom-style="RefItem"}
[50] C. R. Harvey, Y. Liu, H. Zhu, "... and the Cross-Section of Expected Returns," *The Review of Financial Studies*, vol. 29, no. 1, pp. 5–68, 2016.
:::

::: {custom-style="RefItem"}
[51] D. Chicco, G. Jurman, "The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation," *BMC Genomics*, vol. 21, no. 1, 2020.
:::

::: {custom-style="RefItem"}
[52] H. R. Künsch, "The Jackknife and the Bootstrap for General Stationary Observations," *The Annals of Statistics*, vol. 17, no. 3, pp. 1217–1241, 1989.
:::

::: {custom-style="RefItem"}
[53] S. Hochreiter, J. Schmidhuber, "Long Short-Term Memory," *Neural Computation*, vol. 9, no. 8, pp. 1735–1780, 1997.
:::

::: {custom-style="RefItem"}
[54] T. Chen, C. Guestrin, "XGBoost: A Scalable Tree Boosting System," in *Proc. ACM SIGKDD*, 2016, pp. 785–794.
:::

::: {custom-style="RefItem"}
[55] G. Ke et al., "LightGBM: A Highly Efficient Gradient Boosting Decision Tree," in *Proc. NeurIPS*, 2017, pp. 3146–3154.
:::

::: {custom-style="RefItem"}
[56] T. Dettmers, A. Pagnoni, A. Holtzman, L. Zettlemoyer, "QLoRA: Efficient Finetuning of Quantized LLMs," arXiv:2305.14314, 2023.
:::

::: {custom-style="RefItem"}
[57] E. J. Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models," in *Proc. ICLR*, 2022; arXiv:2106.09685.
:::

::: {custom-style="RefItem"}
[58] A. Yang et al., "Qwen2 Technical Report," arXiv:2407.10671, 2024.
:::

::: {custom-style="RefItem"}
[59] A. Jain, B. C. Wallace, "Attention is not Explanation," in *Proc. NAACL*, 2019, pp. 3543–3556.
:::
