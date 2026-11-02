::: {custom-style="ReportTitle"}
FinSTAR: Xây dựng và đánh giá mô hình dự báo cổ phiếu đa nguồn kèm giải thích tiếng Việt có kiểm chứng
:::

::: {custom-style="ReportSub"}
Báo cáo Giai đoạn 3: Xây dựng mô hình
:::

::: {custom-style="ReportAuthor"}
Nhóm đồ án FinSTAR, chuyên ngành Trí tuệ nhân tạo, Trường Đại học FPT. Số liệu chốt ngày 31/10/2026.
:::

::: {custom-style="AbstractHead"}
Tóm tắt
:::

::: {custom-style="AbstractBody"}
Báo cáo trình bày toàn bộ quá trình xây dựng FinSTAR, hệ thống dự báo cho 48 cổ phiếu niêm yết tại Việt Nam. Mỗi phiên, hệ thống cho biết một mã sẽ mạnh hơn hay yếu hơn thị trường trong 5 phiên tới, rồi viết lời giải thích tiếng Việt bám theo dữ kiện đã có trước 14:45. Dữ liệu gồm 79.676 mẫu từ năm nguồn: giá, báo cáo tài chính, báo cáo thường niên và ESG, tin tức, vĩ mô. Trong quá trình làm, nhóm đã qua 12 phiên bản ground truth chính, 2 hệ nhãn và 9 gói dữ liệu huấn luyện. Mô hình chung dựa trên ngôn ngữ (Qwen2.5-1.5B) cho thấy phần dự báo không học ổn định, nên kiến trúc được tách thành hai head độc lập. Head 1 cuối cùng là LightGBM năm kỳ hạn huấn luyện lại theo quý, đạt AUC 0,561 trên ba fold phát triển nhưng chỉ đạt 0,520 [0,497; 0,544] trên tập test chấm một lần, nên chưa chứng minh được kỹ năng dự báo. Chênh lệch lợi suất giữa nhóm điểm cao và điểm thấp trên test (+0,17 điểm phần trăm mỗi 5 phiên) nhỏ hơn chi phí giao dịch. Head 2 dùng LoRA trên Qwen2.5-1.5B, đạt 97,4% bộ kiểm C1–C7 trên 1.000 mẫu test và không có con số nào ngoài fact sheet. Kết quả chính của đề tài vì vậy gồm ba phần: một quy trình đánh giá chặt chống rò rỉ, bằng chứng rằng thêm nguồn dữ liệu không đồng nghĩa với thêm tín hiệu, và một bộ sinh giải thích bám dữ kiện. Báo cáo ghi lại cả các lượt chạy thất bại, các lỗi đã phát hiện và hai vấn đề về thời điểm dữ liệu mới tìm thấy khi tổng hợp.
:::

::: {custom-style="AbstractBody"}
**Từ khóa:** dự báo lợi suất vượt trội; dữ liệu đa nguồn; LightGBM; học đa kỳ hạn; Qwen2.5; LoRA; giải thích có kiểm chứng; point-in-time; thị trường chứng khoán Việt Nam.
:::

# 1. Giới thiệu

Dự báo lợi suất cổ phiếu là bài toán có tỷ lệ tín hiệu trên nhiễu rất thấp. Ngay cả những nghiên cứu lớn trên thị trường Mỹ cũng chỉ giải thích được một phần rất nhỏ phương sai lợi suất ngoài mẫu [1]. Các công trình dùng mạng hồi quy [2] hoặc kết hợp giá với văn bản [3] thường báo độ chính xác quanh mức vừa trên ngẫu nhiên. Gần đây, mô hình ngôn ngữ lớn được dùng để vừa dự báo vừa sinh lời giải thích [4]. Hướng này hấp dẫn về mặt sản phẩm, nhưng đặt ra hai câu hỏi: mô hình ngôn ngữ có thực sự dự báo tốt hơn mô hình cây trên dữ liệu bảng không, và lời giải thích có bám dữ kiện không.

FinSTAR được thiết kế để trả lời hai câu hỏi đó trên thị trường Việt Nam, với ràng buộc nghiêm ngặt về thời điểm: chỉ dùng thông tin có trước 14:45 của phiên dự báo. Báo cáo này khép lại Giai đoạn 3 của đồ án. Quy trình chung gồm ba bước: thu thập và xử lý năm nguồn dữ liệu; thử nghiệm và dựng lại mô hình theo các hướng đã xử lý; chạy mô hình theo thời gian thực để kiểm chứng (Hình 1).

![Hình 1. Quy trình tổng thể của FinSTAR. Hai head chỉ nối với nhau qua file dự đoán.](fig/pipeline.png){width=16.5cm}

Báo cáo trả lời ba câu hỏi nghiên cứu:

- **CH1 (đánh giá chặt).** Dự báo có hơn các mốc đơn giản trên dữ liệu chưa thấy không, và thêm nguồn dữ liệu có giúp không?
- **CH2 (không giao dịch).** Điểm dự báo có cho biết khi nào nên đứng ngoài không?
- **CH3 (giải thích có kiểm chứng).** Lời giải thích có bám dữ kiện không, và bộ kiểm chứng bắt được gì?

Đóng góp của giai đoạn này gồm bốn điểm. Thứ nhất, một định nghĩa nhãn loại bỏ được lối tắt "ít biến động thì đi ngang", làm lộ đúng khả năng đoán chiều của mô hình. Thứ hai, một sổ thí nghiệm có luật quyết định chốt trước khi chạy, ghi cả các kết quả âm tính. Thứ ba, một bảng benchmark đưa mọi mô hình về cùng thang đo. Thứ tư, một bộ sinh giải thích tiếng Việt chạy được trên máy phổ thông, có bộ kiểm tự động và cơ chế từ chối.

Phần còn lại được tổ chức như sau. Mục 2 định nghĩa bài toán. Mục 3 mô tả dữ liệu và phả hệ phiên bản. Mục 4 trình bày đặc trưng. Mục 5 trình bày phương pháp. Mục 6 nêu giao thức đánh giá. Mục 7 báo cáo kết quả. Mục 8 thảo luận, mục 9 nêu hạn chế và mục 10 kết luận.

# 2. Định nghĩa bài toán

## 2.1. Nhãn so với thị trường

Gọi $A_{i,t}$ là giá điều chỉnh theo đúng thời điểm của mã $i$ tại phiên $t$. Lợi suất 5 phiên tới là

$$ R_{i,t} = \frac{A_{i,t+5}}{A_{i,t}} - 1. \qquad (1) $$

Lợi suất vượt trội được tính so với trung vị cùng ngày của các mã hợp lệ, không so với VN-Index:

$$ e_{i,t} = R_{i,t} - \operatorname{med}_{j}\left(R_{j,t}\right). \qquad (2) $$

Độ biến động riêng của mã là độ lệch chuẩn 60 phiên (tối thiểu 20 phiên) của phần lợi suất ngày sau khi trừ trung vị cùng ngày, chỉ dùng dữ liệu đến hết $t$. Ký hiệu đại lượng này là $\sigma_{i,t}$. Nhãn ba lớp được xác định bởi

$$ y_{i,t} = \begin{cases} \text{FLAT} & |e_{i,t}| < k\,\sigma_{i,t}\sqrt{5} \\ \text{UP} & e_{i,t} > 0 \text{ và ngoài dải} \\ \text{DOWN} & e_{i,t} < 0 \text{ và ngoài dải.} \end{cases} \qquad (3) $$

Hằng số $k = 0{,}270749$ được chọn trên tập train để giữ tỷ lệ FLAT của nhãn cũ (26,5%) và được giữ cố định cho mọi fold. Khi hiển thị, UP được đọc là "mạnh hơn thị trường" và DOWN là "yếu hơn thị trường". Hệ thống không dự báo thị trường chung tăng hay giảm.

## 2.2. Hai đầu ra

Head 1 nhận vector đặc trưng số và cho một điểm xếp hạng trong ngày. Head 2 nhận fact sheet tiếng Việt cùng câu kịch bản ứng với nhãn dự báo, rồi viết lời giải thích theo khuôn năm phần. Hai head được huấn luyện riêng và chỉ nối với nhau qua file dự đoán.

Bảng 1 định nghĩa các tên mô hình dùng trong báo cáo.

: Bảng 1. Ký hiệu mô hình.

| Tên | Ý nghĩa |
|:-------|:-------------------------------|
| T0a, T0b, T0c | Mốc đời đầu trên nhãn cũ: tỷ lệ lớp, LightGBM 43 đặc trưng, hồi quy logistic trên chiều dữ kiện |
| bvol | Luật một đặc trưng: biến động thấp thì FLAT, còn lại UP |
| T1 | Mô hình chung: Qwen2.5-1.5B có LoRA, hai head đọc từ cùng một chuỗi |
| A_ob | LightGBM một kỳ hạn, có mã cổ phiếu, 80 cột, dùng số sổ lệnh và khối ngoại lùi 1 phiên |
| S_nt | A_ob bỏ mã cổ phiếu, 79 cột, huấn luyện một lần |
| Q_nt | S_nt huấn luyện lại đầu mỗi quý |
| MHc | Năm mô hình cho kỳ hạn 1 đến 5 phiên, huấn luyện một lần, nhãn đã sửa |
| MHQc | MHc huấn luyện lại mỗi quý. **Head 1 cuối, 79 cột** |
| MHQc_live | MHQc bỏ 14 cột không còn nguồn. **Bản chạy thời gian thực, 65 cột** |
| S800, S1872 | LoRA trên Qwen2.5-1.5B tại bước 800 và bước 1.872. **S1872 là head 2 đang chạy** |

# 3. Dữ liệu

## 3.1. Năm nguồn và vai trò

Vũ trụ gồm 48 mã thuộc 10 nhóm, trong đó có 6 mã từng thuộc nhóm vốn hóa lớn rồi sa sút, được giữ lại để giảm thiên lệch sống sót. Mã ITA ngừng giao dịch từ 26/09/2024, nên từ tập val trở đi chỉ còn 47 mã. Toàn bộ dữ liệu nằm trong cơ sở dữ liệu PostgreSQL 8,66 GB với 57 bảng. Bảng 2 tóm tắt từng nguồn.

: Bảng 2. Năm nguồn dữ liệu và vai trò trong mô hình cuối.

| Nguồn | Quy mô | Xử lý chính | Head 1 | Head 2 |
|:-------|:---------|:-----------|:----|:----|
| Giá OHLCV | 81.744 dòng, 1.703 phiên, 2020–2026 | Hợp nhất hai nhà cung cấp theo từng ô, giá điều chỉnh theo thời điểm | Nguồn chính | Dữ kiện chữ |
| BCTC | 1.215 PDF, 65.612 trang OCR, 1.226 kỳ | OCR bằng Qwen2.5-VL, đối chiếu Vietcap, xác định ngày công bố | Không dùng | Dữ kiện chữ, MD&A |
| BCTN và ESG | 283 báo cáo, 2.202 câu bằng chứng | OCR có chọn lọc, boolean có căn cứ, chế độ strict theo ngày hiệu lực | Không dùng | Dữ kiện chữ |
| Tin tức | 61.173 bài sau làm sạch, 20.904 bài dùng được | Trích bằng LLM, gom cụm bge-m3 ngưỡng 0,787, kiểm NLI | 18 cột độ phủ tin | Nội dung tin, cờ rủi ro |
| Vĩ mô | 14 chuỗi, 22.926 quan sát | Gắn ngày khả dụng cho từng dòng | 23 cột (live 15) | Dữ kiện chữ |

## 3.2. Phả hệ phiên bản

Dữ liệu huấn luyện đi qua ba dòng phiên bản. Các dòng này dùng tên trùng nhau nên dễ nhầm: bản train "v4" của dòng A (15/10) không liên quan đến nhãn v4 của dòng C (21/10), và gói v3 chứa GT v8. Hình 2 cho thấy quan hệ giữa ba dòng.

![Hình 2. Ba dòng phiên bản dữ liệu. Mũi tên xám chỉ phiên bản ground truth được đưa vào gói train.](fig/lineage.png){width=16.5cm}

Bảng 3 liệt kê toàn bộ phiên bản ground truth. Từ v7 trở đi, phần lời giải thích do mô hình Gemini 3.8 Flash viết trên dữ kiện do code chọn. Tỷ lệ đạt được đo bằng bộ kiểm của đúng phiên bản đó: C1–C7 đến v9, C1–C8 ở v10, C1–C10 từ v11.

: Bảng 3. Các phiên bản ground truth.

| Bản | Ngày | Thay đổi chính | Lý do | Viết lại | Đạt |
|:---|:---|:---------------|:-------------|:---|:---|
| v1 | 12/10 | Khuôn tất định bốn trụ cột, nhãn ±1% | Lần đóng gói đầu | 79.676 | Chưa có bộ kiểm |
| v2 | 15/10 | Vector số 8 ô; fact sheet Vietcap và MD&A | Thêm 9 ô BCTC làm macro-F1 val giảm từ 0,383 xuống 0,353 | Không ghi | Không có |
| v3 | 15/10 | Đóng gói lại, giá trị trùng v2 | Bảng BCTC tạm đổi | 0 | Không có |
| v4 | 15/10 | Bỏ câu lợi suất tương lai, bỏ số 0 ảo | Nhãn rò vào 100% lời giải thích | 79.676 | 9/9 tiêu chí |
| v5 | 16/10 | Bỏ MD&A mâu thuẫn, bỏ 5 cột bẩn | Kiểm toán 16/10 | 4.553 | 0 dòng "0 VND" |
| v6 | 17/10 | Làm lại toàn bộ chữ: giá thô, tin V2.2, ESG strict | Giá điều chỉnh ngược lộ tương lai ở 91,7% mẫu train | 79.676 | 0 vi phạm |
| v7 | 18/10 | Kiến trúc 2 tầng: 7 module dữ kiện, bộ chọn 6 ý, LLM viết | Cần văn chuyên gia, có chọn lọc | 79.676 | 99,7% |
| v7_bang | 18/10 | Nhánh dựng lại trên máy khác | Bỏ, không nạp | 60.059 | Không dùng |
| FINAL | 18/10 | Gộp số của v6 và chữ của v7 | Cần một bảng train | 0 | Như v7 |
| v8 | 21/10 | Tin V2.3, gom cụm bge-m3 | F1 cặp tin 0,66 lên 0,77 | 6.974 | 99,6% |
| v9 | 21/10 | Theo nhãn v4 | Tiêu đề cũ theo nhãn cũ | 5.656 | 99,6% |
| v10 | 22/10 | Ưu tiên dữ kiện rủi ro pháp lý | 801 mẫu thiếu tin pháp lý | 1.499 | 99,6% |
| v11 | 22/10 | Siết văn phong, chặn cơ chế bịa | Khoảng 13,5% câu quá chắc chắn, 3% bịa cơ chế | 17.316 | 99,7% |
| **v12** | 22/10 | Bỏ MD&A thủ tục, bỏ dữ kiện độ rộng tự mâu thuẫn | 3.378 fact sheet có MD&A rỗng nội dung | 3.441 | 99,67% |

Nhãn có đúng hai hệ. Nhãn gốc lấy ngưỡng cố định ±1 điểm phần trăm và được giữ nguyên qua các gói v1, v2, v3. Nhãn v4 thay ngưỡng bằng dải theo biến động riêng (phương trình 3), dùng giá theo thời điểm và đếm 5 phiên theo lịch sàn. Bảng 4 cho thấy tác dụng: tỷ lệ FLAT không còn phụ thuộc mức biến động.

: Bảng 4. Hai hệ nhãn. Phân bố lớp theo thứ tự FLAT / DOWN / UP, tính trên train.

| Tiêu chí | Nhãn ±1% (gói v1–v3) | Nhãn v4 (từ gói v4) |
|:---------|:-----------|:-----------|
| Ngưỡng FLAT | Cố định ±1 điểm % | $0{,}270749 \times \sigma \times \sqrt{5}$ |
| Phân bố lớp train | 26,5 / 36,2 / 37,3% | 26,52 / 36,14 / 37,34% |
| FLAT theo 5 nhóm biến động, thấp đến cao | 35,6% xuống 17,9% | 26,5 / 26,7 / 27,4 / 26,8 / 25,3% |
| FLAT theo năm | 20,2–34,8% | 24,9–28,6% |
| FLAT theo mã | 16,4–40,6% | 22,0–31,2% |
| LightGBM, MCC 2023 / 2024 / val | 0,094 / 0,046 / 0,106 | 0,064 / 0,018 / 0,029 |
| Luật biến động, MCC 2023 / 2024 / val | 0,082 / 0,008 / 0,077 | 0,020 / −0,030 / 0,034 |
| LightGBM, AUC UP/DOWN | 0,572 / 0,524 / 0,519 | 0,578 / 0,522 / 0,518 |

Sau khi đổi nhãn, MCC giảm gần đúng bằng phần luật biến động mất đi, còn AUC UP/DOWN gần như không đổi. Điều này cho thấy MCC cũ phần lớn đến từ việc đoán "ít dao động thì đi ngang", không phải đoán chiều. Vì lý do này, AUC UP/DOWN được chọn làm thước đo chính của head 1. Không nên so MCC giữa hai hệ nhãn.

Bảng 5 liệt kê các gói train. Bốn gói v4.1 đến v4.4 chỉ sửa phần chữ cho head 2; nhãn và đầu vào số giữ nguyên. Gói v4.4 là bản chính thức.

: Bảng 5. Các gói dữ liệu huấn luyện.

| Gói | Ngày | Kích thước | Thay đổi | GT | head2_mask |
|:---|:---|:---|:---------------|:---|:---|
| v1 | 19/10 | 79.676 × 120 | Bảng từ GT FINAL, thêm 7 nhóm token đặc trưng | FINAL | 79.334 |
| v2 | 19/10 | × 120 | Bỏ cột giá rò rỉ và đặc trưng mức, sửa media giả ở 79,4% dòng, macro 27 xuống 23 cột, ESG 31 xuống 18 cột | FINAL | 79.334 |
| v3 | 21/10 | × 120 | Tin làm sạch, embedding bge-m3 thay BKAI | v8 | 79.331 |
| v4 | 21/10 | × 127 | Nhãn v4 và 7 cột mới; tắt mẫu đổi nhãn | v8 | 73.691 |
| v4.1 | 21/10 | × 127 | Viết lại 5.656 mẫu đổi nhãn | v9 | 79.322 |
| v4.2 | 22/10 | × 127 | Ưu tiên rủi ro | v10 | 79.302 |
| v4.3 | 22/10 | × 127 | Siết văn phong | v11 | 79.267 |
| **v4.4** | 22/10 | × 127 | Sạch MD&A. **Bản chính thức** | v12 | 79.187 |
| v4.4+ext | 26/10 | × 142 | Thêm 15 cột CafeF và lịch chỉ số; không được chọn | v12 | 79.187 |

## 3.3. Chia tập

Dữ liệu được chia theo thời gian, có khoảng embargo 5 phiên bằng đúng độ dài nhãn. Dòng embargo không bao giờ được dùng (Bảng 6).

: Bảng 6. Chia tập trên gói v4.4.

| Tập | Khoảng ngày | Phiên | Số mã | Dòng | head2_mask |
|:---|:---------|:--|:--|:---|:---|
| Train | 02/01/2020 – 31/12/2024 | 1.250 | 48 | 59.889 | 59.530 |
| Embargo 1 | 02/01/2025 – 08/01/2025 | 5 | 47 | 235 | 231 |
| Val | 09/01/2025 – 30/06/2025 | 114 | 47 | 5.358 | 5.296 |
| Embargo 2 | 01/07/2025 – 07/07/2025 | 5 | 47 | 235 | 235 |
| Test | 08/07/2025 – 16/09/2026 | 297 | 47 | 13.959 | 13.895 |

Việc phát triển dùng ba fold thời gian: năm 2023, năm 2024 và val (2025H1). Trong mỗi fold, 10% số ngày cuối của phần gốc là tập inner dùng để chọn số cây, epoch hoặc checkpoint; phần fit kết thúc 5 phiên trước inner. Kích thước fit / inner / chấm lần lượt là 31.128 / 3.648 / 11.712; 41.928 / 4.800 / 11.686 và 52.728 / 5.926 / 5.358 dòng.

## 3.4. Các lớp chống rò rỉ

Rò rỉ được chặn ở nhiều tầng. Cột nhãn, lợi suất tương lai, lời giải thích, kết quả kiểm định và mọi giá thô của phiên $t$ bị cấm làm đầu vào, có assert trong code. Tin tức chỉ lấy bài đăng trước 14:15. BCTC cần ngày khả dụng không muộn hơn thời điểm dự báo. ESG cần phiên hiệu lực không muộn hơn $t$. Số sổ lệnh và khối ngoại cuối ngày chưa công bố lúc 14:45 nên phải lùi 1 phiên. Mọi lựa chọn siêu tham số làm trên inner. Tập test bị khóa cho tới khi đóng băng.

Một thí nghiệm minh họa cho thấy tầm quan trọng của các lớp này (Bảng 7). Cùng mô hình và cùng đặc trưng, chỉ đổi cách chia dữ liệu thành ngẫu nhiên đã làm AUC tăng từ 0,546 lên 0,877.

: Bảng 7. Minh họa rò rỉ trên ba fold phát triển (LightGBM một kỳ hạn, 79 cột, 5 seed).

| Cách làm | AUC TB | Độ chính xác 3 lớp TB |
|:----------------|:--|:---|
| Đúng: chia theo thời gian, purge 5 phiên | 0,546 | 36,3% |
| Chia ngẫu nhiên | 0,877 | 59,3% |
| Thêm lợi suất vượt trội phiên $t+1$ | 0,745 | 47,6% |
| Không purge | 0,540 | 36,2% |

# 4. Đặc trưng

## 4.1. Đặc trưng số của head 1

Bảng 8 mô tả 79 cột của MHQc; công thức từng cột nằm ở Phụ lục A. Các cột được chuẩn hóa bằng scaler fit trên train và cắt ở ±5. Với cột thiếu, giá trị bằng 0 kèm mặt nạ bằng 0.

: Bảng 8. Đặc trưng của head 1.

| Nhóm | Số cột | Nội dung | Bản live |
|:---|:--|:---------------------|:--|
| Kỹ thuật | 22 | Mất cân bằng sổ lệnh và cỡ lệnh (lùi 1 phiên), số phiên chạm trần/sàn, lợi suất 5 phiên, khoảng cách tới trung bình 20 và 50 phiên, động lượng 120 bỏ 20 phiên, khoảng cách tới đỉnh và đáy 252 phiên, khoảng trống giá mở cửa, biến động 20 phiên, độ rộng Bollinger, thanh khoản, đột biến khối lượng, quy mô, beta 60 phiên, sức mạnh tương đối 20 phiên, khối ngoại ròng và sở hữu nước ngoài (lùi 1 phiên) | 22 |
| Giao dịch | 6 | Đóng cửa, biên độ và thân nến so với tham chiếu, giá trị khớp, tỷ trọng khối ngoại (lùi 1 phiên) | 6 |
| Tin tức | 18 | Số lượng tin, tỷ lệ tin hữu ích, độ đa dạng nguồn, tốc độ lan truyền, cờ có tin kết quả kinh doanh, sự kiện doanh nghiệp, nợ | 18 |
| Vĩ mô | 23 | Tỷ giá, Brent, S&P 500, VN-Index, lãi suất điều hành; 8 cột tổng hợp cũ | 15 |
| Lịch | 3 | Số ngày từ cuối quý, mùa báo cáo, khoảng cách tới Tết | 3 |
| Bảng an toàn | 6 | Lợi suất ngày và 5 số liệu trích từ tin | 0 |
| Ngành | 1 | Một trong 7 nhóm ngành | 1 |
| **Tổng** | **79** | | **65** |

Mã cổ phiếu không được đưa vào. Ở nhãn v4, đặc trưng này gần như chỉ giúp mô hình học thuộc mã và làm hỏng fold val: bỏ nó nâng AUC val của LightGBM từ 0,500 lên 0,562.

## 4.2. Fact sheet của head 2

Từ khoảng 50 cột số và các nguồn chữ, bảy module dữ kiện sinh trung bình 28,8 dữ kiện cho mỗi mẫu. Bộ chọn không nhìn nhãn sẽ giữ tối đa 6 ý, tối đa 2 ý mỗi nguồn, bảo đảm có ba góc nhìn hiện tại, quá khứ, xung quanh và có ít nhất một ý ngược chiều nếu tồn tại. Fact sheet có độ dài trung vị 352 token (p99 là 485). Mỗi dòng ghi rõ góc nhìn và chiều tác động.

## 4.3. Cái gì qua được cổng, cái gì không

Nhiều nguồn đã được thử làm đầu vào head 1 nhưng không vượt được luật (Bảng 9). Lý do hợp lý gồm: dữ kiện phần lớn được sinh từ chính các bảng số; BCTC và ESG là thông tin cũ khi đến tay mô hình; và thông tin chung của thị trường bị trừ hết khi tính nhãn so với trung vị.

: Bảng 9. Các nhóm đặc trưng đã thử cho head 1.

| Nhóm thử | Dạng | Kết quả | Quyết định |
|:------|:--------|:--------|:----|
| BCTC số | 22 đặc trưng kiểm định; dạng sự kiện 10 phiên sau công bố | 0/22 đạt; ΔIC val −0,036 [−0,064; −0,010] | Đóng |
| ESG số | 18 cột | 0/3 fold; làm xấu 2023 (ΔAUC −0,030) | Bỏ |
| Embedding tin | Trung bình theo mẫu, PCA 32 | ΔAUC xấp xỉ 0 ở cả 3 fold | Bỏ |
| Mạng đọc từng bài tin | Attention trên tối đa 16 bài | Thua nhánh số; ngang đối chứng trộn tin | Bỏ |
| Sắc thái tin Gemini | 21.389 tiêu đề, κ 0,80, thêm 6 cột | +0,0018, không đạt ngưỡng | Chuyển sang head 2 |
| Chữ không phải tin | Dấu, con số, vector bge-m3 | 12/12 phép so có KTC chứa 0 | Bỏ |
| Lịch sự kiện doanh nghiệp | 7 cột | Hòa; tín hiệu thật nhưng hiếm | Bỏ khỏi mô hình |
| Dữ liệu CafeF và lịch chỉ số | 15 cột lùi 1 phiên | −0,0085, 0/3 fold | Không dùng |
| Thêm 83 mã HOSE khi train | 23.174 dòng | +0,0021, 2/3 fold | Dừng hướng này |
| Đặc trưng theo ngành | 11 cột | −0,0017, 1/3 fold | Bỏ |
| Sổ lệnh lùi 1 phiên | 8 cột | Dương ở mọi fold, là nhóm hữu ích duy nhất ngoài giá | **Giữ** |

# 5. Phương pháp

## 5.1. Tiến trình kiến trúc

Hình 3 tóm tắt hai kiến trúc chính. Hướng ban đầu là một mô hình chung T1: Qwen2.5-1.5B có LoRA đọc một chuỗi gồm các token số, fact sheet và token [DECISION]. Head 1 đọc trạng thái ẩn tại token này. Head 2 viết tiếp lời giải thích từ cùng vị trí đó. Hàm mất mát là

$$ \mathcal{L} = \mathrm{CE}(\hat{p}, y) + 0{,}5\,\mathrm{Huber}(\hat{e}, e/s) + \mu\,\mathcal{L}_{\mathrm{LM}}, \qquad (4) $$

với $s$ là hằng số tỉ lệ và $\mu$ cân bằng hai nhiệm vụ. Causal mask bảo đảm head 1 không thấy kịch bản hay lời giải thích. T1 có 21,3 triệu tham số huấn luyện ở bản 8 token và 23,7 triệu ở bản 11 token.

![Hình 3. Hai kiến trúc chính: (a) mô hình chung và (b) hai head tách rời.](fig/arch.png){width=16cm}

Bảng 10 ghi lại mọi lượt chạy T1. Bản đời đầu chọn checkpoint trên chính val nên lạc quan hơn 0,014–0,040 MCC; từ dữ liệu v2 việc chọn chuyển sang inner.

: Bảng 10. Các lượt chạy mô hình chung T1. Mốc trên val nhãn cũ: T0b 0,112; luật biến động 0,097; LightGBM v2 0,107.

| Lượt | Dữ liệu | $\mu$ | lr LoRA | Trạng thái | MCC [KTC 95%] | AUC chiều |
|:---|:--|:-|:--|:-----|:------|:--|
| run1 | v1 | 1 | 2e-4 | Xong | 0,073 [0,046; 0,096] | 0,489 |
| run2a | v1 | 0 | 2e-4 | **Sụp**, dừng tay | 0,000 | 0,538 |
| run2a_lr5 | v1 | 0 | 5e-5 | Xong | 0,071 [0,032; 0,106] | 0,482 |
| run2c_lr5 | v1 | 0 | 5e-5 | Chết ở bước 3.100 | 0,096 [0,066; 0,128] | 0,492 |
| run2b | v1 | 0,5 | 5e-5 | Xong (train 2 pha) | 0,086 [0,059; 0,106] | 0,480 |
| v2_run1 | v2 | 1 | 2e-4 | Xong | 0,059 [0,029; 0,082] | 0,477 |
| v2_f2023 | v2 | 1 | 2e-4 | **Head 1 sụp**, 2023 | −0,011 [−0,025; +0,002] | Không ghi |
| v2_f2023_s1 | v2 | 1 | 2e-4 | Xong, 2023, seed 1 | 0,069 [0,049; 0,090] | Không ghi |
| v2_f2024 | v2 | 1 | 2e-4 | Xong, 2024 | 0,070 [0,052; 0,089] | Không ghi |
| v2_abl_facts | v2 | 1 | 2e-4 | **Sụp**, bỏ fact sheet | 0,000 | 0,498 |
| v2_abl_num | v2 | 1 | 2e-4 | Dừng ở 65% | Chưa chấm | |
| v4_run1 | v4 | 1 | 2e-4 | Train xong, không chấm val | Inner 0,024 | |

Ba bài học rút ra. Một là không lượt nào có khoảng tin cậy AUC chiều nằm trên 0,5. Hai là việc huấn luyện không ổn định: 2/5 lượt trên dữ liệu v2 bị sụp, và cùng dữ liệu năm 2023, seed 0 sụp còn seed 1 học được. Ba là giả thuyết "loss ngôn ngữ lấn át head 1" không được ủng hộ, vì tắt hẳn head 2 ($\mu = 0$) vẫn chỉ đạt 0,071. Ngược lại, head 2 học tốt ở mọi lượt. Vì vậy, từ 21/10 kiến trúc được tách thành hai head độc lập.

## 5.2. Head 1

**Mô hình chuỗi thời gian.** Hai lưới thí nghiệm đã thử LSTM, GRU, TCN, PatchTST, iTransformer và một mạng chỉ dùng đặc trưng nhóm [13–17]: 180 lượt trên một máy và 324 lượt trên máy khác. Mỗi cấu hình gồm hai biến thể trọng số mất mát, ba seed và các biến thể sổ lệnh. Theo đúng luật chọn trên inner, cấu hình được chọn đạt AUC trung bình 0,510, thấp hơn LightGBM cùng đầu vào (0,534). Việc đọc chuỗi giá không hơn mạng chỉ dùng đặc trưng nhóm. Kết luận là mạng chuỗi hòa LightGBM ở mức tốt nhất và không vượt được sau khi hiệu chỉnh việc chọn. Phụ lục B ghi kết quả của từng kiến trúc.

**LightGBM một kỳ hạn.** Tham số được giữ cố định: 31 lá, tốc độ học 0,03, tối thiểu 200 mẫu mỗi lá, feature fraction và bagging 0,8, L2 bằng 1, tối đa 3.000 cây, dừng sớm 100 vòng trên inner, cân lớp nghịch tần suất, 5 seed [9].

**MHQc.** Với mỗi kỳ hạn $h \in \{1,\dots,5\}$, nhãn được tính từ tổng lợi suất vượt trội ngày, trừ trung vị cùng ngày của tổng đó, với ngưỡng FLAT nhân $\sqrt{h}$. Năm booster cho mỗi kỳ hạn sinh xác suất, và điểm cuối là trung bình hạng trong ngày:

$$ s_h(i) = \overline{P}_h(i,\text{UP}) - \overline{P}_h(i,\text{DOWN}), \qquad \mathrm{score}(i) = \frac{1}{5}\sum_{h=1}^{5} \operatorname{rank}_d\left(s_h(i)\right). \qquad (5) $$

Tất cả nhãn đều so với thị trường, nên đây là một dạng học đa nhiệm [10] trên các phiên bản của cùng một đại lượng. Đầu mỗi quý mô hình được huấn luyện lại từ đầu trên mọi dòng đã có nhãn đầy đủ trước quý đó, có purge 5 phiên. Trong lúc thí nghiệm, nhóm phát hiện nhãn đa kỳ hạn bản đầu thiếu bước trừ trung vị của tổng cộng dồn, làm lệch tỷ lệ lớp, nên đã sửa thành hậu tố "c" trong tên MHc và MHQc.

**Hiệu chỉnh xác suất.** Để có xác suất ba lớp cho head 2 và cho hệ thống chạy thật, điểm $s$ được đưa qua hồi quy logistic trên các biến $[s, s^2, (s-0{,}5)|s-0{,}5|]$, fit trên điểm ngoài mẫu của ba fold phát triển. Trên val, log-loss giảm từ 1,0870 xuống 1,0815 và độ chính xác ba lớp tăng từ 37,9% lên 41,1%. Luật argmax không bao giờ chọn FLAT, vì đây là lớp ít nhất và không có tín hiệu riêng, nên hệ thống thực tế chỉ phát ra UP hoặc DOWN.

## 5.3. Head 2

**Thang mô hình.** Huấn luyện chạy trên các máy GPU phổ thông (RTX 5060 Ti 16 GB và RTX 4060 8 GB). Cùng 30.000 mẫu, một epoch, tốc độ học 2e-4, LoRA $r = 16$, $\alpha = 32$ trên mọi lớp chiếu [11, 12], batch hiệu dụng 16, chọn checkpoint theo mất mát ngôn ngữ trên 256 mẫu inner. Nhóm thử ba cỡ Qwen2.5: 1.5B, 3B và 7B lượng tử 4-bit. Bậc 0.5B được hủy sau khi đã chốt model. Hình 4 cho thấy đường học của ba cỡ trên inner. Bộ kiểm gần chạm trần nên không dùng được để chọn cỡ; lựa chọn dựa vào chất lượng tương đương và tốc độ.

![Hình 4. Mất mát ngôn ngữ trên inner theo bước. Bản 1.5B dùng gói v4.4, hai bản còn lại dùng gói v4.1, nên không so trực tiếp mức tuyệt đối.](fig/ladder.png){width=12.5cm}

**Chuỗi đầu vào.** Prompt gồm fact sheet, token [DECISION], câu kịch bản; nhãn huấn luyện chỉ tính trên phần lời giải thích. Khi huấn luyện, kịch bản theo nhãn thật. Khi suy luận, kịch bản theo nhãn head 1. Sinh văn bản dùng greedy, tối đa 480 token, repetition penalty 1,05, lô 8 trong từng phiên để kết quả chạy lại y hệt.

**Bộ kiểm C1–C7.** Bộ kiểm dùng chính code đã dựng ground truth, không viết lại (Bảng 11). Khi chạy trên 5.304 lời giải thích tham chiếu của val, bộ kiểm đạt 100%. Chạy lại trên train và val của gói v4.4 cho kết quả trùng cờ kiểm duyệt ở cả 65.247 dòng.

: Bảng 11. Bộ kiểm lời giải thích. Một lời giải thích đạt khi qua cả bảy tiêu chí.

| Mã | Tên | Điều kiện đạt |
|:-|:-----|:--------------------|
| C1 | Cấu trúc | Mở đầu đúng tiêu đề, đủ 5 mục đúng thứ tự |
| C2 | Tiêu đề | Tiêu đề khớp kịch bản |
| C3 | Con số | Mọi con số có trong fact sheet, ngày phiên hoặc câu kịch bản |
| C4 | Mã | Không nhắc mã khác trừ khi fact sheet có |
| C5 | Từ cấm | Không có "sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo", "do tin" |
| C6 | Độ dài | 100–280 từ |
| C7 | Trung thực | Nếu đa số dữ kiện ngược kịch bản, phần Kết luận phải mở đầu bằng câu thừa nhận cố định |

**Bộ kiểm chứng E3.** Lời giải thích trượt C2, C3 hoặc C4 bị thay bằng câu từ chối. Các lỗi còn lại chỉ được đánh dấu.

# 6. Giao thức đánh giá

Giao thức đánh giá theo chuẩn của các nghiên cứu học máy tài chính [1, 5–8]: có mốc ngây thơ, chia theo thời gian, khoảng tin cậy tính đến phụ thuộc chuỗi, thước đo kinh tế và kiểm soát thiên lệch chọn lựa.

**Thước đo head 1.** Bảng 12 liệt kê các nhóm thước đo.

: Bảng 12. Thước đo và vai trò.

| Nhóm | Thước đo | Vai trò |
|:----|:---------------|:--------|
| Phân biệt | AUC UP/DOWN trên mẫu không FLAT, gộp fold | Thước đo chính |
| Xếp hạng | Rank-IC theo ngày, độ lệch chuẩn, ICIR, $t = \overline{IC}/\mathrm{sd}(IC)\sqrt{n/5}$ | Chia 5 để tính đến nhãn chồng lấn |
| Kinh tế | Chênh excess nhóm 20% cao và thấp, bỏ mã khóa trần/sàn; Sharpe và vòng quay khi cân bằng lại mỗi 5 phiên | So với phí khứ hồi khoảng 0,4% |
| Phân lớp | Độ chính xác, MCC [20, 21], macro-F1, log-loss | Phụ, chỉ cho mô hình có xác suất |
| Hiệu chỉnh | Log-loss, Brier [22], ECE [23] | Cho bản chạy thật |

**Suy luận thống kê.** Mọi khoảng tin cậy dùng bootstrap khối 5 phiên cố định [19], 1.000 lần, seed 0, cùng một bộ mẫu lại cho mọi mô hình để so ghép cặp. Bootstrap khối là cần thiết vì nhãn 5 phiên chồng lấn. Bài học từ đầu dự án là t của Rank-IC từng được báo 2,67 khi lấy mẫu theo ngày, nhưng chỉ còn 1,20 khi tính đúng.

**Luật quyết định chốt trước.** Một biến thể chỉ được coi là thắng khi AUC trung bình ba fold tăng ít nhất +0,005 và tốt hơn ở ít nhất 2/3 fold. Luật được ghi lại trước khi chạy. Nếu không đạt thì coi là hòa, kể cả khi thiếu rất ít.

**Đa kiểm định.** Tổng cộng có khoảng 45 mục thí nghiệm và 504 lượt trong hai lưới mạng nơ-ron. Luật chốt trước và kiểm định trên ba năm là biện pháp chính để giảm thiên lệch chọn lựa. Nhóm không chạy thêm White's Reality Check [33] hay SPA [34], vì kết quả test đã không bác được giả thuyết không có kỹ năng, nên các phép này không đổi kết luận. Khi đọc kết quả phát triển, nên dùng ngưỡng khắt khe $t > 3$ của Harvey và cộng sự [6].

**Tập test.** Luật đọc được ghi trước khi mở: có kỹ năng nếu KTC AUC nằm trên 0,5. Mỗi head được chấm đúng một lần. Sau khi thấy số, không có thay đổi nào.

**Head 2.** Báo cáo tỷ lệ đạt C1–C7, từng tiêu chí, tỷ lệ từ chối, độ phủ, ROUGE-L [25] và cosine bge-m3 [26] so với tham chiếu, cùng C7 trên mẫu ngược kịch bản. Cách làm này gần với hướng đo độ trung thành của lời giải thích [27, 28] và kiểm số trong văn bản tài chính [29, 30], nhưng ở mức luật tự động, không phải mức từng mệnh đề.

# 7. Kết quả

## 7.1. Sổ thí nghiệm head 1

Bảng 13 tóm tắt các thí nghiệm chính, giữ nguyên số đã ghi tại thời điểm chạy. ΔAUC là chênh lệch trung bình ba fold so với mốc nêu trong cột "Mốc". Cột "Fold" ghi số fold tốt hơn trên 3.

: Bảng 13. Các thí nghiệm head 1 theo thứ tự thời gian, số như đã ghi. Luật đạt: ΔAUC ≥ +0,005 và ≥ 2/3 fold.

| Mã | Giả thuyết | Mốc | ΔAUC | Fold | Kết quả |
|:-|:---------------|:--|:--|:-|:---|
| E10 | Đặc trưng mặt cắt ngang, nhãn hạng | A_ob | −0,0021 | | Hòa |
| E11 | Lịch sự kiện doanh nghiệp | A_ob | Âm nhẹ | | Hòa |
| E13 | Ghép LightGBM với PatchTST | A_ob | +0,0070 | 2 | Đạt, nhờ val |
| E15 | Thêm 83 mã khi train | P48 | −0,0035 | 1 | Không |
| E16 | 5 cách xử lý macro | M0 | Tối đa +0,002 | | Không |
| E17 | Train lại theo quý | S_nt | +0,0004 | 1 | Hòa |
| E18 | Lọc đặc trưng null importance | S_nt | −0,0008 | 0 | Không |
| E20 | Sắc thái tin Gemini | S_nt | +0,0018 | 3 | Hòa |
| E22 | Thay đổi sở hữu từ tin | A_ob | +0,0046 | 2 | Thiếu 0,0004 |
| E23 | Mạng attention đọc tin | NUM | −0,0077 | 0 | Không |
| E25 | Sắc thái chung thị trường | S_nt | −0,0010 | 0 | Không |
| E26 | Thư viện 91 pattern | S_nt | Đạt 1/3 | 1 | Không |
| E27 | Công bố HOSE về dòng tiền | S_nt | Không đạt | | Không |
| E30 | Chuyên gia giá trần, giá sàn | S_nt | Không đạt | | Không |
| **E31** | **Nhiều kỳ hạn 1–5** | **S_nt** | **+0,0136** | **2** | **Đạt** |
| E32 | Nhiều kỳ hạn, train lại theo quý | Q_nt | +0,0131 | 3 | Đạt (nhãn chưa sửa) |
| E33 | Thêm kỳ hạn 10, 20; trung tính beta | MHc | −0,0098; −0,0345 | 1 | Không |
| **E34** | **MHQc (nhãn đã sửa)** | **Q_nt** | **+0,0144** | **3** | **Đạt, ứng viên cuối** |
| E35 | DoubleEnsemble [18] | MHc | −0,0018 | 1 | Không |
| E36 | Cổng chế độ thị trường | MHc | −0,0090 | 1 | Không |
| E37 | Cổng v2, 17 đặc trưng sức khỏe thị trường | Bước sàng lọc | 6/15 ô đạt | | Không |
| E40 | Thêm 83 mã, đủ đặc trưng | MHc | +0,0021 | 2 | Không |
| E41 | Đặc trưng ngành | MHc | −0,0017 | 1 | Không |
| E42 | Tách 2 mô hình UP và DOWN | MHc | −0,0016 | 2 | Không |
| E44 | 5 chuyên gia theo nguồn + bộ kết hợp | MHc | −0,0058 | 2 | Không |
| E45 | Đoán giá tuyệt đối | Luôn UP | Độ chính xác 0,368 so với 0,412 | 1 | Không |

Trong 26 thí nghiệm, chỉ các biến thể nhiều kỳ hạn tạo ra mức tăng ổn định ở hai năm không phải val. Thí nghiệm E36 còn cho một thông tin chẩn đoán: nếu biết trước chế độ thị trường, AUC đạt 0,602. Con số này cho thấy trần lý thuyết cao, nhưng cổng dự đoán chế độ chỉ đạt AUC khoảng 0,50–0,60 nên không khai thác được.

## 7.2. Benchmark hài hòa trên ba fold phát triển

Số trong sổ thí nghiệm không so trực tiếp được với nhau, vì mô hình đa kỳ hạn dùng hạng trong ngày, còn mô hình một kỳ hạn dùng $p_{\mathrm{UP}} - p_{\mathrm{DOWN}}$ thô. Bảng 14 và Hình 5 đưa 18 mô hình và mốc động lượng về cùng một thang: mọi điểm được đổi thành hạng phần trăm trong ngày trước khi chấm. Vì vậy số có thể lệch nhẹ so với Bảng 13 và nhật ký; ví dụ MHQc đạt 0,5594 ở đây so với 0,5612 khi dùng điểm gốc. Phép tính đã được kiểm tra bằng cách tái lập đúng AUC gốc của từng mô hình (A_ob 0,5795 / 0,5233 / 0,5000; MHQc 0,5642 / 0,5446 / 0,5749). Toàn bộ mục này chỉ dùng dữ liệu phát triển.

{{T:bench}}

![Hình 5. AUC UP/DOWN hài hòa trên ba fold phát triển. Cam: mô hình chốt và bản chạy thật. Xám: mốc động lượng.](fig/forest.png){width=13.5cm}

MHQc nằm trong nhóm dẫn đầu, với năm tệ nhất 0,544, gần cao nhất trong bảng. Tuy nhiên, các khoảng tin cậy của nhóm này chồng lấn rất nhiều, nên không thể nói MHQc tốt hơn MHc, MHX, DE_MH, E_MHQc, STACK_EQ hay MLP nhóm. MHQc vượt có ý nghĩa thống kê so với Q_nt, S_nt, E_Q, ENS2, PatchTST, NN_NUM, NN_NEWS, A_ob và mốc động lượng. MHQc_live không kém MHQc: chênh lệch −0,0019 [−0,0059; +0,0025].

Rank-IC cũng cho hình ảnh tương tự (Bảng 15). Thống kê $t$ của MHQc đạt 2,72 / 2,49 / 2,65, chưa vượt ngưỡng 3 ở năm nào. A_ob vượt 3 ở năm 2023, nhưng tín hiệu đó không lặp lại ở 2024 và val.

{{T:rank}}

Về kinh tế, chênh lệch nhóm 20% cao và thấp của MHQc dương ở cả ba fold, nhưng khoảng tin cậy ở val chứa 0 (Bảng 16). Cột hòa vốn cho biết phí khứ hồi trên mỗi chân mà chiến lược vừa đủ bù, khi tính theo vòng quay thực tế khoảng 0,55–0,59 mỗi lần cân bằng lại. Với phí khoảng 0,4%, MHQc có lãi ở năm 2023, hòa ở năm 2024 và lỗ nhẹ ở 2025H1. Bảng này bỏ các mã đóng cửa ở giá trần hoặc sàn vì không giao dịch được. Nếu giữ cả các mã đó, chênh lệch của MHQc là +0,90 / +0,48 / +0,76 điểm phần trăm (trung bình +0,71). Mức tăng lớn ở 2025H1 cho thấy một phần chênh lệch nằm ở các mã không mua bán được. Nếu tính đủ vòng quay 100%, phí hai chân khoảng 0,8 điểm phần trăm; trung bình dev dưới mức này, riêng năm 2023 vượt nhẹ. Cần lưu ý chiến lược dài–ngắn chỉ là thước đo: thị trường Việt Nam không cho bán khống cổ phiếu thông thường.

{{T:econ}}

Với các mô hình có xác suất, MCC và log-loss được nêu ở Bảng 17. Tất cả đều gần mức tỷ lệ lớp. Mô hình đa kỳ hạn chỉ có điểm xếp hạng nên không xuất hiện trong bảng này. Sau hiệu chỉnh, MHQc_live trên val đạt MCC ba lớp 0,068 [0,043; 0,093], macro-F1 0,299, nhưng số này thấp chủ yếu vì luật argmax không ra FLAT, nên AUC UP/DOWN vẫn là thước đo chính.

{{T:class}}

## 7.3. Tập test chấm một lần

Bảng 18 giữ nguyên số đã chấm ngày 25/10/2026 trên 13.959 dòng, 297 phiên. Các ô không có số là chỉ tiêu chưa được chấm trước khi khóa test và sẽ không chấm lại.

: Bảng 18. Head 1 trên tập test, chấm một lần. KTC 95% bootstrap khối 5 phiên.

| Mô hình | AUC [KTC 95%] | AUC dòng giao dịch được | Rank-IC | Dev TB |
|:----|:-------|:---|:--|:--|
| **MHQc** | **0,520 [0,497; 0,544]** | 0,517 | 0,029 | 0,561 |
| MHc | 0,522 [0,497; 0,545] | 0,519 | 0,032 | 0,560 |
| S_nt | 0,518 [0,492; 0,542] | 0,515 | 0,032 | 0,546 |
| A_ob | 0,508 [0,483; 0,534] | 0,507 | 0,014 | 0,534 |
| Q_nt | 0,506 [0,481; 0,529] | 0,502 | 0,013 | 0,547 |

Theo luật đã ghi, cận dưới 0,497 nhỏ hơn 0,5, nên **chưa chứng minh được kỹ năng dự báo trên test**. Hiệu ứng nhiều kỳ hạn thì giữ được: MHQc − Q_nt = +0,014 [+0,002; +0,027]. MHQc không khác có ý nghĩa so với A_ob (+0,012 [−0,008; +0,033]) hay MHc (−0,001 [−0,007; +0,004]).

Mọi mô hình tụt khoảng 0,03–0,04 so với dev (Hình 6). Thiên lệch chọn lựa trên val giải thích một phần; phần còn lại có thể do giai đoạn test khó hơn. Hình 7 cho thấy hai quý cuối 2025 gần như đoán ngẫu nhiên, còn 2026Q1 đạt 0,560.

![Hình 6. AUC trên dev và trên test của 5 mô hình có số test. Đường cam là KTC 95% của test.](fig/devtest.png){width=12.5cm}

![Hình 7. AUC trên test theo quý.](fig/quarter.png){width=11.5cm}

Về kinh tế, nhóm 20% điểm cao nhất có excess trung bình +0,65% trong 5 phiên, nhóm 20% thấp nhất +0,49%, chênh lệch +0,17 điểm phần trăm (A_ob +0,04). Mức này nhỏ hơn phí khứ hồi một chân khoảng 0,4%, và càng nhỏ so với phí hai chân khoảng 0,8%. Con số test gộp toàn bộ dòng và gồm cả mã khóa trần/sàn. Đây là số mô tả, không có khoảng tin cậy. Để định vị, Rank-IC 0,029 thấp hơn mức khoảng 0,04 mà LightGBM đạt trên rổ CSI 300 ở một nghiên cứu gần đây [32], dù đây là thị trường, giai đoạn và kỳ hạn khác nên chỉ có ý nghĩa tham khảo [31].

## 7.4. Đóng góp của từng nhóm đặc trưng

Bảng 19 cho kết quả bỏ từng nhóm khỏi MHQc. Giá và luồng lệnh là hai nhóm có đóng góp lớn nhất. Tin tức gần như không có đóng góp. Ngành giúp 2023–2024 nhưng hại 2025.

: Bảng 19. Ablation MHQc: chênh AUC khi bỏ một nhóm, số như đã ghi.

| Nhóm bỏ | Số cột | 2023 | 2024 | Val | TB |
|:---|:-|:------|:------|:------|:--|
| Giá | 21 | −0,023 [−0,051; +0,004] | −0,006 [−0,029; +0,013] | −0,050 [−0,081; −0,022] | −0,027 |
| Luồng lệnh | 8 | −0,004 [−0,014; +0,007] | −0,007 [−0,018; +0,002] | −0,023 [−0,037; −0,008] | −0,012 |
| Vĩ mô | 23 | −0,013 [−0,032; +0,006] | +0,001 [−0,010; +0,012] | −0,003 [−0,019; +0,013] | −0,005 |
| Lịch | 3 | +0,006 [−0,005; +0,016] | −0,006 [−0,014; −0,000] | −0,010 [−0,022; +0,001] | −0,004 |
| Tin tức | 23 | −0,001 [−0,006; +0,005] | +0,001 [−0,002; +0,004] | −0,003 [−0,008; +0,001] | −0,001 |
| Ngành | 1 | −0,006 [−0,015; +0,001] | −0,006 [−0,012; −0,001] | +0,014 [−0,002; +0,027] | +0,000 |

## 7.5. Lọc theo độ rõ của điểm (CH2)

Câu hỏi ban đầu dựa trên nhãn cũ, nơi FLAT gắn với biến động thấp. Ở nhãn v4, FLAT không còn nghĩa đó, nên nhóm đo trực tiếp bằng dự đoán chọn lọc [24]: mỗi phiên chỉ giữ c% mã có điểm xa 0,5 nhất, với c cố định trước là 100, 80, 60, 40 và 20%. Không có ngưỡng nào phải chọn. Bảng 20 và Hình 8 dùng điểm gốc ngoài mẫu của ba fold phát triển. Theo quyết định của nhóm, phép này không được áp dụng trên test để không sinh số test mới.

: Bảng 20. Lọc theo độ rõ của điểm MHQc trên dev. Đúng chiều tính trên mẫu không FLAT, trong ngoặc là mốc đoán lớp nhiều hơn.

| Giữ | AUC 2023 | AUC 2024 | AUC 2025H1 | AUC TB | Đúng chiều TB | FLAT nhóm giữ / bỏ |
|:--|:--|:--|:--|:--|:----|:----|
| 100% | 0,564 | 0,545 | 0,575 | 0,561 | 54,4% (50,9%) | 27,3% / không có |
| 80% | 0,571 | 0,553 | 0,581 | 0,568 | 55,4% (51,0%) | 27,4 / 26,9% |
| 60% | 0,574 | 0,563 | 0,588 | 0,575 | 56,4% (51,2%) | 27,2 / 27,5% |
| 40% | 0,577 | 0,578 | 0,597 | 0,584 | 57,4% (51,0%) | 26,8 / 27,6% |
| 20% | 0,574 | 0,604 | 0,605 | 0,594 | 58,1% (52,2%) | 25,9 / 27,6% |

![Hình 8. AUC của MHQc theo tỷ lệ mã được giữ mỗi phiên trên ba fold phát triển.](fig/selective.png){width=11.5cm}

Giữ 80% là mức duy nhất mà cả ba fold đều có mức tăng AUC với KTC không chứa 0 (+0,006 / +0,008 / +0,006; riêng 2025H1 sát biên). Lọc mạnh hơn thì chỉ năm 2024 còn chắc (+0,059 [+0,031; +0,086] ở mức 20%). Điểm cũng không nhận ra FLAT: nhóm bị bỏ không nhiều FLAT hơn nhóm giữ. Vì vậy "đứng ngoài" ở đây nghĩa là "điểm chưa đủ rõ", không phải "mã sẽ đi ngang". Kết hợp với kết quả test, kết luận thận trọng cho CH2 là: bỏ một phần nhỏ mã có điểm gần 0,5 giúp đoán đúng chiều hơn một chút, nhưng chưa được xác nhận ngoài mẫu; khi tín hiệu yếu như vậy, không giao dịch là lựa chọn mặc định hợp lý.

## 7.6. Head 2

**Kết quả test.** Bảng 21 giữ nguyên số chấm một lần ngày 27/10/2026 cho S800. Lần chấm đầu bị lỗi đổi chỗ tên lớp FLAT và DOWN nên kịch bản không đúng luật (97,3%). Nhóm quyết định chạy lại một lần với kịch bản đúng, cùng mẫu và cùng LoRA. Cả hai lần đều được ghi nhận; lần 2 là số chính.

: Bảng 21. Head 2 S800 trên test, 1.000 mẫu (DOWN 451, UP 549), so với val. Mọi số theo bộ C1–C7.

| Chỉ tiêu | Val (200 mẫu) | **Test (1.000 mẫu)** |
|:--------|:----|:----|
| Đạt C1–C7 | 97,5% | **97,4%** |
| C1 / C2 / C3 / C4 | 100 / 100 / 99,5 / 100% | 100 / 100 / 100 / 100% |
| C5 / C6 / C7 | 99,5 / 100 / 98,5% | 99,9 / 100 / 97,5% |
| Từ chối E3 | 0,5% | 0,0% |
| ROUGE-L / cosine bge-m3 | 0,448 / 0,892 | 0,431 / 0,881 |
| Đạt theo DOWN / UP | 100 / 95,4% | 99,6 / 95,6% |
| Mẫu ngược kịch bản đạt C7 | 98 mẫu: 96,9% | 486 mẫu: 94,9% |
| Trong đó DOWN / UP | 100 / 91,4% | 99,3 / **87,6%** |
| Tốc độ sinh | | 2,17 giây/mẫu |

Không có con số nào ngoài fact sheet và không có mẫu nào bị loại. Điểm yếu duy nhất là mẫu UP có dữ kiện nghiêng ngược chiều: 12,4% không thừa nhận tín hiệu ngược.

**Thang mô hình.** Bảng 22 so bốn bản trên cùng 200 mẫu val, cùng kịch bản LightGBM, gói v4.1. S1872 ngang 3B (chênh 1 mẫu), hơn 7B và nhanh gấp đôi 3B. Nhóm chọn 1.5B vì chạy được trên máy nhỏ.

: Bảng 22. Thang mô hình head 2 trên cùng 200 mẫu val, bộ C1–C7. Có 64 mẫu ngược kịch bản.

| Mô hình | Đạt C1–C7 | C7 mẫu ngược | ROUGE-L | bge-m3 | Giây/mẫu | VRAM cấp phát |
|:----|:---|:---|:---|:---|:---|:---|
| Qwen2.5-3B | **99,5%** | 100% | 0,426 | 0,892 | 4,50 | 8,62 GB |
| Qwen2.5-7B 4-bit | 98,0% | 100% | 0,426 | 0,889 | 6,42 | 8,91 GB |
| 1.5B S800 | 97,5% | 95,3% | 0,417 | 0,886 | 2,14 | 5,29 GB |
| **1.5B S1872** | **99,0%** | 100% | 0,424 | 0,889 | 2,16 | 4,08 GB |
| Tham chiếu | 100% | | | | | |

**S1872.** Đây là chính lượt S800 chạy tiếp đến hết một epoch, chọn theo inner (0,3505 ở bước 1.872 so với 0,3803 ở bước 702). Vì test đã dùng hết, S1872 **không có số test**. Bảng 23 chỉ có val và dữ liệu thời gian thực. Tập 200 mẫu đã được đọc nhiều lần khi so các bản, nên là số so sánh, không phải ước lượng mới. Trên val đầy đủ 5.296 mẫu, S1872 đạt 99,3%, E3 từ chối 4 mẫu (0,1%), ROUGE-L 0,446. Trong 39 mẫu trượt, các lỗi gồm 20 lần C5 (đều là từ "đảm bảo" chép từ fact sheet), 9 lần C7, 7 lần C6 và 4 lần C3; có mẫu trượt hơn một tiêu chí. Cả 4 lỗi C3 đều không có số tài chính tự nghĩ ra: một mẫu đổi dấu thập phân, ba mẫu tự điền đoạn trích bị cắt.

: Bảng 23. S800 và S1872 trên cùng mẫu, cùng kịch bản đúng.

| Tập | n | S800 | S1872 | C7 mẫu UP ngược, S800 | S1872 |
|:---|:--|:--|:--|:---|:--|
| Val | 200 | 97,5% | 99,5% | 32/35 | 35/35 |
| Thời gian thực, 22–27/10 | 188 | 97,3% | 98,9% | 41/44 | 44/44 |

Ghép cặp val và thời gian thực, S1872 thắng 9 mẫu, thua 2 mẫu ($p \approx 0{,}07$, kiểm dấu hai phía). Riêng mẫu UP ngược kịch bản là 6 thắng, 0 thua ($p \approx 0{,}03$).

**So với mốc đơn giản.** Trên bộ kiểm chặt hơn C1–C10 và 200 mẫu val, S800 đạt 97,5%. Mẫu khuôn cố định đạt 93,5%, LLM gốc chưa huấn luyện đạt 0%, chép lời giải thích của mẫu khác đạt 0%. So với khuôn cố định, chênh lệch là +4,0 điểm phần trăm [+1,0; +7,5] và ROUGE-L +0,095 [+0,076; +0,115]. Như vậy một khuôn đơn giản đã đạt khá cao trên bộ kiểm, nghĩa là bộ kiểm chủ yếu đo hình thức và độ bám số.

**Thêm thông tin vào fact sheet.** Thí nghiệm thêm xác suất head 1 và ý kiến theo nguồn vào fact sheet làm C1–C7 giảm từ 98,0% xuống 89,0%, C7 trên mẫu ngược từ 94,3% xuống 37,1%. Mô hình dùng dòng mới làm bằng chứng ủng hộ kịch bản và bỏ phần thừa nhận, nên hướng này bị loại.

## 7.7. Kiểm chứng thời gian thực

Từ 22/10/2026, hệ thống chạy song song với ba đối thủ: luôn đi ngang, động lượng và Gemini có tìm web. Dự báo mỗi phiên được niêm phong bằng hash, ghi sổ và commit trước khi biết kết quả. Giao thức chốt trước yêu cầu: dưới 40 phiên chỉ mô tả; từ 40 phiên chỉ kết luận khi KTC 95% bootstrap theo phiên của chênh lệch ghép cặp không chứa 0.

Đến 31/10/2026 đã niêm phong 6 phiên và mới chấm được 1 phiên (22/10). Bảng 24 chỉ mang tính mô tả. Một phiên chưa nói được gì. Ngoài ra, phiên này còn chịu lỗi đổi tên lớp: 42,6% chấm theo nhãn đã niêm phong, nếu đổi lại đúng tên thì khoảng 34,0% (số tham khảo). AUC 0,413 của hệ nhóm thấp hơn 0,5.

: Bảng 24. Phiên đã chấm duy nhất (22/10/2026, 47 mã). Chỉ mô tả.

| Hệ | Độ chính xác | MCC | AUC UP/DOWN | Log-loss |
|:----|:--|:--|:--|:--|
| Nhóm (head 1 + head 2) | 42,6% | 0,107 | 0,413 | 1,078 |
| Gemini có web | 38,3% | 0,069 | 0,512 | 1,137 |
| Luôn đi ngang | 31,9% | 0,000 | 0,500 | 1,259 |
| Động lượng | 23,4% | −0,147 | 0,261 | 1,238 |

Quá trình vận hành gặp các sự cố được ghi lại nguyên trạng. Ba phiên 22, 23 và 26/10 niêm phong với tên lớp sai. Phiên 23/10 Gemini không có dự báo nào vì công cụ tự cập nhật giữa lúc chạy. Hai phiên 28 và 29/10 thiếu lời giải thích vì máy tính bị tắt qua đêm, và phiên 30/10 phải chạy tay. Từ phiên 02/11, head 2 chạy ngay sau head 1 để giảm rủi ro này. Giả định không có ngày nghỉ và không phiên nào bị bỏ trống, tới 18/12/2026 có khoảng 36 phiên được chấm, và mốc 40 phiên đạt khoảng 24/12/2026.

# 8. Thảo luận

**CH1.** Trên dữ liệu phát triển, mô hình cây đa kỳ hạn vượt các mốc một cách có ý nghĩa. Trên test, kỹ năng chưa được chứng minh. Cách đọc trung thực là tín hiệu chiều rất yếu, có thể tồn tại nhưng nhỏ hơn mức phát hiện được với 297 phiên. Một kết quả vẫn đứng vững ngoài mẫu: học nhiều kỳ hạn giúp ổn định hơn so với một kỳ hạn train lại theo quý. Điều này hợp lý vì các kỳ hạn gần nhau giúp giảm nhiễu nhãn của từng kỳ hạn.

**Thêm dữ liệu không đồng nghĩa thêm tín hiệu.** Đây là kết quả âm tính quan trọng nhất. Trong năm nguồn, chỉ giá và luồng lệnh có đóng góp đo được. Ba nguồn BCTC, ESG, tin tức có giá trị với giải thích hơn là với dự báo. Nguyên nhân khả dĩ là nhãn so với trung vị 48 mã đã loại phần chung của thị trường, trong khi thông tin công khai chậm đã được giá phản ánh.

**LLM và mô hình cây.** Với 79 đặc trưng số và khoảng 60.000 mẫu, mô hình ngôn ngữ thua cây về dự báo và kém ổn định, nhưng rất tốt ở việc viết. Tách hai head giúp mỗi phần dùng đúng công cụ. Đổi lại, lời giải thích không còn gắn với cơ chế bên trong của head 1. Lời giải thích trình bày dữ kiện ủng hộ và phản bác một kịch bản, chứ không giải thích vì sao LightGBM cho điểm đó.

**Giá trị của giao thức.** Nhiều kết luận trong dự án đã đổi khi đánh giá chặt hơn: t của Rank-IC từ 2,67 còn 1,20; MCC giảm mạnh khi bỏ lối tắt biến động; AUC 0,877 với chia ngẫu nhiên. Với bài toán này, giao thức đánh giá quan trọng ngang kiến trúc.

# 9. Hạn chế và mối đe dọa tính hợp lệ

**Về dự báo.**

- KTC AUC test chạm 0,5; chênh lệch nhóm trên test nhỏ hơn phí giao dịch.
- Fold val đã bị dùng nhiều lần khi quyết định (bỏ mã cổ phiếu, PatchTST, chọn MHQ thay vì bản ghép), nên số dev lạc quan. Hằng số $k$ và scaler token fit trên toàn bộ train nên fold 2023, 2024 nhìn trước nhẹ ở khâu định nghĩa.
- MHQc_live không có số test; số test thuộc về bản 79 cột.
- Sản phẩm là hai lớp (mạnh hơn / yếu hơn thị trường): luật argmax không ra FLAT; "đứng ngoài" được biểu diễn bằng phép lọc theo độ rõ của điểm, chỉ có số dev.
- Rổ 48 mã có thiên lệch sống sót (chọn theo vốn hoá và thanh khoản hiện tại); ITA ngừng giao dịch 25/09/2024 nên hệ thống chạy thật còn 47 mã.

**Về thời điểm dữ liệu (hai phát hiện mới khi tổng hợp báo cáo; quyết định 02/11: giữ số test, không chấm lại, ghi rõ; chênh dev giữa bản không có các cột này và bản 79 cột là −0,0019 [−0,0059; +0,0025]).**

- Sáu trong tám cột vĩ mô tổng hợp cũ dùng số cùng ngày theo lịch Mỹ. Đối chiếu với nguồn gốc cho thấy chuỗi DXY khớp giá đóng cửa Mỹ cùng ngày ở 99,95% quan sát, Brent 100%. Giá đóng cửa Mỹ có sau 14:45 của ngày đó, nên các cột này nhìn trước tối đa một phiên Mỹ. MHQc 79 cột có các cột này, MHQc_live thì không. Chúng giống nhau cho mọi mã trong ngày và nhãn so trong cùng ngày, nên tác động được kỳ vọng nhỏ, nhưng chưa đo riêng. Chỉ số gián tiếp là chênh lệch dev giữa hai bản (−0,0019), đã gồm cả việc bỏ 6 cột khác. Nếu có ảnh hưởng thì số test 0,520 hơi lạc quan, nên không làm yếu kết luận "chưa chứng minh được kỹ năng".
- Fact sheet của head 2 tính khối ngoại cộng dồn 5 và 20 phiên gồm cả phiên $t$, trong khi head 1 lùi 1 phiên. Dữ kiện này có ở 8,5% fact sheet train và val, dữ kiện room ngoại phiên $t$ ở 11,0%. Đây không phải nhìn tương lai so với kết quả và không ảnh hưởng dự báo, vì head 2 chạy sau đóng cửa, nhưng chưa đúng với cam kết "chỉ dùng dữ kiện trước 14:45".
- Quy ước chung của dữ liệu là biết giá đóng cửa phiên $t$ lúc 14:45 và vào lệnh tại giá đó, hơi lạc quan so với thực tế.

**Về giải thích.**

- S1872 không có số test. Bộ kiểm chủ yếu đo hình thức và độ bám số: C3 so chuỗi số chứ không kiểm số gắn đúng đại lượng; C7 chỉ kiểm câu mở đầu.
- Lời giải thích viết theo nhãn dự báo, nên 63,7% mẫu test viết cho nhãn khác nhãn thật. Bộ kiểm không phạt điều này.
- Trong ground truth, 6,9% mẫu có chữ ngược chiều giá thật, vì lời giải thích viết "tăng giá" cho nhãn so sánh; câu kịch bản vẫn ghi "≥ 1 điểm %" của nhãn cũ. Lớp hiển thị đã đổi tiêu đề thành "mạnh hơn / yếu hơn thị trường", nhưng thân bài chưa viết lại.
- Dòng ESG quản trị trong fact sheet sai 25/66 ý khi đối chiếu 20 mẫu với PDF. Bộ kiểm không bắt được vì mô hình bám đúng fact sheet. Nói chung "bám dữ kiện" là bám fact sheet: số BCTC khớp Vietcap 98–100%, số ESG quản trị đúng khoảng 62% theo ý, khối ngoại gồm phiên $t$ ở 8,5% mẫu; fact sheet đúng nguồn vẫn có thể gây hiểu nhầm (doanh thu FPT Q2/2026 −17,1% YoY là số Vietcap thật, đứng cạnh tin 9 tháng +12,4%).
- Chưa có đánh giá đọc mù của con người.
- Luật ưu tiên tin pháp lý trong ground truth v10 dựa trên thống kê trôi giá có tính cả vùng test, nên định nghĩa dữ kiện của head 2 không hoàn toàn mù với test. Việc này không ảnh hưởng số test của head 1.

**Về kiểm chứng thời gian thực.** Mới chấm 2 phiên, và 40 phiên cũng chỉ tương đương khoảng 8 khối 5 phiên độc lập; chuỗi hệ nhóm không đồng nhất (ba phiên đầu có tên lớp sai, hai phiên thiếu lời giải thích). Sổ niêm phong chưa có bản sao độc lập khác máy cho mọi phiên.

# 10. Kết luận

Giai đoạn 3 đã hoàn thành với hai model được đóng băng và chạy thật. Head 1 MHQc đạt AUC 0,561 trên dev, 0,520 [0,497; 0,544] trên test, nên chưa chứng minh được kỹ năng; học nhiều kỳ hạn là cải tiến duy nhất đứng vững ngoài mẫu. Head 2 đạt 97,4% C1–C7 trên test và 99,3% trên toàn bộ val với bản đang chạy, không có con số nào ngoài fact sheet ở bản đã chấm test. Với CH2, trên dev việc bỏ các mã có điểm gần 0,5 cải thiện nhẹ độ đúng chiều, nhưng chưa được xác nhận ngoài mẫu và không có nghĩa là nhận ra mã đi ngang.

Việc tiếp theo gồm tích lũy đủ 40 phiên kiểm chứng thời gian thực, quyết định xử lý hai vấn đề về thời điểm dữ liệu ở mục 9, thực hiện đọc mù, và viết lại phần ground truth có chữ tuyệt đối.

# Phụ lục A. Từ điển đặc trưng

Ký hiệu: $A$ là giá điều chỉnh theo thời điểm; $r$ là log lợi suất ngày; $V$ là khối lượng khớp; $B, S$ là khối lượng đặt mua, đặt bán; $B_c, S_c$ là số lệnh đặt mua, đặt bán; $r_m$ là lợi suất trung bình của thị trường. Dấu * chỉ cột được lùi 1 phiên vì chưa công bố lúc 14:45.

: Bảng A1. Công thức đặc trưng kỹ thuật và giao dịch.

| Đặc trưng | Công thức | Cửa sổ | Ý nghĩa |
|:----|:---------|:--|:-------|
| OBI5* | Trung bình của $(B-S)/(B+S)$ | 5 | Mất cân bằng khối lượng đặt lệnh |
| SZR5* | Trung bình của $\ln\frac{B/B_c}{S/S_c}$ | 5 | Cỡ lệnh mua so với cỡ lệnh bán |
| HIT_UP5, HIT_DN5 | Số phiên đóng cửa ở giá trần, giá sàn | 5 | Áp lực cung cầu cực đoan |
| RET5 | $\ln(A_t/A_{t-5})$ | 5 | Lợi suất ngắn hạn |
| MA20GAP | $A_t/\mathrm{MA}_{20}(A)-1$ | 20 | Khoảng cách tới trung bình ngắn |
| MA20_50 | $\mathrm{MA}_{20}(A)/\mathrm{MA}_{50}(A)-1$ | 20, 50 | Xu hướng trung hạn |
| MOM_120_20 | $\ln(A_{t-20}/A_{t-120})$ | 120 | Động lượng bỏ tháng gần nhất |
| DIST_HI252 | $A_t/\max(A)-1$ | 252 | Khoảng cách tới đỉnh một năm |
| DIST_LO252 | $A_t/\min(A)-1$ | 252 | Khoảng cách tới đáy một năm |
| GAP | $\ln$(mở cửa / tham chiếu) | 1 | Khoảng trống giá |
| VOL20 | Độ lệch chuẩn của $r$ | 20 | Biến động |
| BBW | $4\,\mathrm{sd}_{20}(A)/\mathrm{MA}_{20}(A)$ | 20 | Độ rộng dải Bollinger |
| LOGVAL20 | $\ln$ giá trị khớp trung bình | 20 | Thanh khoản |
| VOLRATIO | $V_t$ chia trung bình $V$ 20 phiên trước | 20 | Đột biến khối lượng |
| SIZE | $\ln$ vốn hóa | 1 | Quy mô |
| BETA60 | $\mathrm{cov}(r,r_m)/\mathrm{var}(r_m)$ | 60 | Độ nhạy với thị trường |
| RS20 | $\sum_{20} r-\sum_{20} r_m$ | 20 | Sức mạnh tương đối |
| FNET5* | Khối ngoại mua ròng chia khối lượng khớp | 5 | Dòng tiền nước ngoài |
| FOWN*, FOWN_CHG20* | Tỷ lệ sở hữu nước ngoài và thay đổi | 1, 20 | Sở hữu nước ngoài |
| M_FOREIGN* | Cờ dữ liệu khối ngoại chưa chắc | 5 | Mặt nạ |
| CLOSE_VS_REF | Đóng cửa / tham chiếu − 1 | 1 | Lợi suất trong phiên |
| RANGE_VS_REF | (Cao − thấp) / tham chiếu | 1 | Biên độ |
| BODY_VS_REF | (Đóng − mở) / tham chiếu | 1 | Thân nến |
| LOG_MATCHED_VALUE | $\ln$ giá trị khớp | 1 | Thanh khoản ngày |
| FOREIGN_NET_SHARE*, FOREIGN_GROSS_SHARE* | Khối ngoại ròng, tổng, chia giá trị khớp | 1 | Tỷ trọng khối ngoại |

# Phụ lục B. Lưới mô hình chuỗi thời gian

Bảng B1 là số như đã ghi của lưới 324 lượt, biến thể sổ lệnh lùi 1 phiên, trung bình 3 seed, AUC UP/DOWN. Hai cột cuối là hai trọng số của thành phần Huber trong hàm mất mát (0,1 và 1). Mốc LightGBM cùng đầu vào đạt 0,579 / 0,523 / 0,500 (trung bình 0,534).

: Bảng B1. AUC của các kiến trúc chuỗi thời gian, 2023 / 2024 / 2025H1 (trung bình).

| Kiến trúc | Số tham số | Huber 0,1 | Huber 1 |
|:-----|:--|:-------|:-------|
| GRU 2 lớp | 288.132 | 0,558 / 0,513 / 0,539 (0,537) | 0,537 / 0,509 / 0,543 (0,530) |
| LSTM 2 lớp | 338.436 | 0,551 / 0,508 / 0,532 (0,530) | 0,562 / 0,508 / 0,539 (0,536) |
| TCN 4 mức | 336.132 | 0,527 / 0,491 / 0,512 (0,510) | 0,528 / 0,495 / 0,513 (0,512) |
| PatchTST | 486.404 | 0,545 / 0,509 / 0,544 (0,533) | 0,544 / 0,510 / 0,548 (0,534) |
| iTransformer | 410.628 | 0,537 / 0,508 / 0,520 (0,522) | 0,532 / 0,497 / 0,540 (0,523) |
| Chỉ đặc trưng nhóm | 137.220 | 0,559 / 0,508 / 0,537 (0,535) | 0,556 / 0,505 / 0,549 (0,537) |

# Tài liệu tham khảo

::: {custom-style="RefItem"}
[1] S. Gu, B. Kelly, D. Xiu, "Empirical Asset Pricing via Machine Learning," *The Review of Financial Studies*, vol. 33, no. 5, pp. 2223–2273, 2020.
:::

::: {custom-style="RefItem"}
[2] T. Fischer, C. Krauss, "Deep learning with long short-term memory networks for financial market predictions," *European Journal of Operational Research*, vol. 270, no. 2, pp. 654–669, 2018.
:::

::: {custom-style="RefItem"}
[3] Y. Xu, S. B. Cohen, "Stock Movement Prediction from Tweets and Historical Prices," in *Proc. ACL*, 2018, pp. 1970–1979.
:::

::: {custom-style="RefItem"}
[4] K. J. L. Koa, Y. Ma, R. Ng, T.-S. Chua, "Learning to Generate Explainable Stock Predictions using Self-Reflective Large Language Models," in *Proc. The Web Conference*, 2024, pp. 4304–4315.
:::

::: {custom-style="RefItem"}
[5] M. López de Prado, *Advances in Financial Machine Learning*. Wiley, 2018.
:::

::: {custom-style="RefItem"}
[6] C. R. Harvey, Y. Liu, H. Zhu, "... and the Cross-Section of Expected Returns," *The Review of Financial Studies*, vol. 29, no. 1, pp. 5–68, 2016.
:::

::: {custom-style="RefItem"}
[7] D. H. Bailey, M. López de Prado, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality," *The Journal of Portfolio Management*, vol. 40, no. 5, pp. 94–107, 2014.
:::

::: {custom-style="RefItem"}
[8] D. H. Bailey, J. Borwein, M. López de Prado, Q. J. Zhu, "The Probability of Backtest Overfitting," *Journal of Computational Finance*, vol. 20, no. 4, 2017.
:::

::: {custom-style="RefItem"}
[9] G. Ke et al., "LightGBM: A Highly Efficient Gradient Boosting Decision Tree," in *Proc. NeurIPS*, 2017, pp. 3146–3154.
:::

::: {custom-style="RefItem"}
[10] R. Caruana, "Multitask Learning," *Machine Learning*, vol. 28, no. 1, pp. 41–75, 1997.
:::

::: {custom-style="RefItem"}
[11] E. J. Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models," in *Proc. ICLR*, 2022; arXiv:2106.09685.
:::

::: {custom-style="RefItem"}
[12] A. Yang et al., "Qwen2 Technical Report," arXiv:2407.10671, 2024.
:::

::: {custom-style="RefItem"}
[13] S. Hochreiter, J. Schmidhuber, "Long Short-Term Memory," *Neural Computation*, vol. 9, no. 8, pp. 1735–1780, 1997.
:::

::: {custom-style="RefItem"}
[14] K. Cho et al., "Learning Phrase Representations using RNN Encoder-Decoder for Statistical Machine Translation," in *Proc. EMNLP*, 2014; arXiv:1406.1078.
:::

::: {custom-style="RefItem"}
[15] S. Bai, J. Z. Kolter, V. Koltun, "An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling," arXiv:1803.01271, 2018.
:::

::: {custom-style="RefItem"}
[16] Y. Nie, N. H. Nguyen, P. Sinthong, J. Kalagnanam, "A Time Series is Worth 64 Words: Long-term Forecasting with Transformers," in *Proc. ICLR*, 2023; arXiv:2211.14730.
:::

::: {custom-style="RefItem"}
[17] Y. Liu et al., "iTransformer: Inverted Transformers Are Effective for Time Series Forecasting," in *Proc. ICLR*, 2024; arXiv:2310.06625.
:::

::: {custom-style="RefItem"}
[18] C. Zhang et al., "DoubleEnsemble: A New Ensemble Method Based on Sample Reweighting and Feature Selection for Financial Data Analysis," in *Proc. IEEE ICDM*, 2020, pp. 781–790.
:::

::: {custom-style="RefItem"}
[19] H. R. Künsch, "The Jackknife and the Bootstrap for General Stationary Observations," *The Annals of Statistics*, vol. 17, no. 3, pp. 1217–1241, 1989.
:::

::: {custom-style="RefItem"}
[20] B. W. Matthews, "Comparison of the predicted and observed secondary structure of T4 phage lysozyme," *Biochimica et Biophysica Acta*, vol. 405, no. 2, pp. 442–451, 1975.
:::

::: {custom-style="RefItem"}
[21] D. Chicco, G. Jurman, "The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation," *BMC Genomics*, vol. 21, no. 1, 2020.
:::

::: {custom-style="RefItem"}
[22] G. W. Brier, "Verification of forecasts expressed in terms of probability," *Monthly Weather Review*, vol. 78, no. 1, pp. 1–3, 1950.
:::

::: {custom-style="RefItem"}
[23] C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger, "On Calibration of Modern Neural Networks," in *Proc. ICML*, 2017, pp. 1321–1330.
:::

::: {custom-style="RefItem"}
[24] Y. Geifman, R. El-Yaniv, "Selective Classification for Deep Neural Networks," in *Proc. NeurIPS*, 2017, pp. 4878–4887.
:::

::: {custom-style="RefItem"}
[25] C.-Y. Lin, "ROUGE: A Package for Automatic Evaluation of Summaries," in *Proc. ACL Workshop on Text Summarization Branches Out*, 2004, pp. 74–81.
:::

::: {custom-style="RefItem"}
[26] J. Chen et al., "M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings," arXiv:2402.03216, 2024.
:::

::: {custom-style="RefItem"}
[27] N. Y. Siegel et al., "The Probabilities Also Matter: A More Faithful Metric for Faithfulness of Free-Text Explanations in Large Language Models," in *Proc. ACL*, 2024, pp. 530–546.
:::

::: {custom-style="RefItem"}
[28] L. Parcalabescu, A. Frank, "On Measuring Faithfulness or Self-consistency of Natural Language Explanations," in *Proc. ACL*, 2024, pp. 6048–6089.
:::

::: {custom-style="RefItem"}
[29] P. Islam et al., "FinanceBench: A New Benchmark for Financial Question Answering," arXiv:2311.11944, 2023.
:::

::: {custom-style="RefItem"}
[30] Q. Xie et al., "FinBen: A Holistic Financial Benchmark for Large Language Models," arXiv:2402.12659, 2024.
:::

::: {custom-style="RefItem"}
[31] X. Yang et al., "Qlib: An AI-oriented Quantitative Investment Platform," arXiv:2009.11189, 2020.
:::

::: {custom-style="RefItem"}
[32] F. Liu et al., "Cognitive Alpha Mining via LLM-Driven Code-Based Evolution," arXiv:2511.18850, 2025.
:::

::: {custom-style="RefItem"}
[33] H. White, "A Reality Check for Data Snooping," *Econometrica*, vol. 68, no. 5, pp. 1097–1126, 2000.
:::

::: {custom-style="RefItem"}
[34] P. R. Hansen, "A Test for Superior Predictive Ability," *Journal of Business & Economic Statistics*, vol. 23, no. 4, pp. 365–380, 2005.
:::
