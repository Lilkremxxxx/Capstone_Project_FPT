# Báo cáo update đồ án: FinSTAR-KG

Cập nhật lần cuối: **02/12/2026, sau khi đọc B4, MHL và event study**. Hạn: **15/12/2026**. Tác giả số liệu: agent chạy tự động, chưa có người soát.

## 0. Tóm tắt một trang
1. **Dữ liệu tin có lỗi gắn mã**, và đã sửa: recall liên kết bài–mã từ **0,588 lên 0,993** (LLM chấm, khung 26.732 bài useful); precision giảm từ 0,987 còn 0,939.
2. **Có đồ thị quan hệ 202 cặp mã**, mỗi cạnh có câu bằng chứng nguyên văn và ngày hiệu lực; 90,3% của 155 cạnh được cả hai người chấm cho là đúng.
3. **Thử nghiệm dự báo, luật ghi trước khi mở kết quả: KHÔNG ĐẠT.** Thêm đặc trưng từ đồ thị: AUC TB 0,5578 so với 0,5602 của bản nền (−0,0023). Thêm đặc trưng theo liên kết mới: 0,5588 (−0,0014).
4. **Event study: không kết luận được có lan truyền** tin xấu qua cạnh.
5. **Ý cho bảo vệ:** đóng góp là dữ liệu đã đo và đồ thị có bằng chứng, không phải AUC. Kết quả âm được báo nguyên, không chọn lại biến thể.
Bản này tự đứng một mình (hình nằm ở `KG/figs/` trên laptop, không gửi kèm). File này để đọc nhanh toàn cảnh. Nguồn gốc: quyết định ở `FinSTAR_LastDance/GOAL.md`, luật thí nghiệm và kết quả ở `NHAT_KY_LAPTOP.md` §47–§48e, trạng thái từng phiên ở `FinSTAR_LastDance/HANDOFF.md`. Nếu lệch nhau thì các file đó đúng.

## 1. Vì sao làm
Hội đồng cấp khoa (bảo vệ lần 1, 30/11/2026) góp ý: đóng góp chính là **dữ liệu** nên phải nói rõ và sâu; tin cào theo từ khoá có thể bỏ sót thực thể liên quan; nên thử khai thác quan hệ dạng **đồ thị tri thức** cho tin và mọi đặc trưng khác, rồi xem train có khá hơn không.

## 2. Trạng thái

| Bước | Việc | Trạng thái |
|---|---|---|
| B0 | Gắn lại tin–mã nhiều–nhiều | xong |
| B1 | Đo chất lượng liên kết | xong (LLM chấm, không có người) |
| B2 | Quan hệ từ báo cáo thường niên (BCTN) | xong |
| B3 | Quan hệ từ tin | xong |
| | Dựng đồ thị, kiểm PIT, **đóng băng** | xong 02/12 |
| B4 | So model có đồ thị với các đối chứng | **xong, KHÔNG ĐẠT** (mục 6) |
| | Bảng liên kết mới làm đặc trưng (MHL, §48) | **xong, KHÔNG ĐẠT** (mục 6) |
| | Event study | xong, mô tả (mục 6) |
| | Dữ kiện quan hệ cho phần giải thích | xong (51% dòng có dữ kiện), chưa người soát |
| B5 | Chương dữ liệu nháp, hình, dàn ý slide | nháp xong; chưa sửa luận văn |

## 3. Phát hiện gốc: lỗi gắn tin
- Crawler duyệt mã theo bảng chữ cái rồi bỏ trùng **chỉ theo URL** (`crawl_news_links.py:256`, `merge_news_sources.py:62`, `crawl_tnck_news.py:137`), nên mỗi bài chỉ còn một mã.
- Tin trước 24/09/2026: **0 / 39.370** URL có từ hai mã. Tin hằng ngày (khoá `url, ticker`): **130 / 905 (14,4%)**. Hai luồng cào khác nhau ở cả những điểm khác, nên 14,4% không phải ước lượng thuần của lỗi.
- Hệ quả: train và live lệch nhau về cấu trúc tin. Ảnh hưởng lên model: thử bằng 7 cột tin theo liên kết mới (MHL, mục 6), AUC không tăng.
- LLM Phase 2 đã trích `mentioned_tickers` cho 39.397 bài, nhưng không bước nào sau đó dùng.

## 4. Kết quả đã có

### 4.1. Liên kết bài–mã (120 bài, hai Sonnet chấm mù)
"Dễ": P tính với *ít nhất một* người chấm, R trên liên kết *cả hai* cùng ghi. "Chặt": P với *cả hai*, R trên *hợp* của hai người. Trọng số = 1 / xác suất được rút.

| Cách gắn | P dễ | R dễ | P chặt | R chặt |
|---|---|---|---|---|
| Cũ: một mã mỗi bài | 0,987 | **0,588** [0,474; 0,708] | 0,987 | 0,580 |
| LLM có sẵn | 0,974 | 0,831 | 0,974 | 0,818 |
| **Mới: LLM hoặc tên trong bài** | 0,939 | **0,993** [0,982; 1,000] | 0,932 | 0,986 |

*Sửa số (02/12, §47j):* bản trước ghi 0,515 / 0,773 / 0,990; trọng số cũ bỏ qua việc mẫu rút dày bài "chỉ khớp tên". Số đúng ở bảng trên (`link_quality.py`, KTC bootstrap theo bài).
Khung đo chỉ gồm bài useful (27.667), trong đó 935 bài ≥ 7 mã có xác suất rút 0, nên khung thật là 26.732 bài; bài không useful chưa đo.

- Mã **chính hoặc bị ảnh hưởng** (cả hai người đồng ý): cũ 98/141, mới 141/141.
- Cái giá: trong 283 liên kết mới của mẫu có 66 là nhắc thoáng (cũ: 4/120).
- Hai người chấm: liên kết F1 0,985, vai trò κ 0,800. Quan hệ chỉ có 8 cái chung, **không đủ để báo κ**.

### 4.2. Đồ thị (đã đóng băng)
- 1.279 quan hệ thô → **1.228 bằng chứng** (tin 635, BCTN 593) → **202 cặp mã–mã**: 99 chỉ từ tin, 58 chỉ từ BCTN, 45 từ cả hai.
- Bằng chứng mã–mã theo loại: tín dụng 452, sở hữu 115, hợp tác 98, chung chủ 74, mua bán 63, giao dịch 40, cạnh tranh 31, khác 17, pháp lý 2.
- Cặp có cạnh hiệu lực ngày 30/06: 43 (2021), 88, 101, 94, 106 (2025).
- Dầu có dấu: GAS +, PVD +, PLX +; DCM −, DPM −, VJC −.
- Ví dụ khác ngành: BID–HAG (tín dụng), MSN–TCB (sở hữu), GAS–DPM (bán khí), VJC–HDB (BCTN thấy, tin gần như không).

### 4.3. Chất lượng cạnh
- 155 cạnh, hai Sonnet chấm mù: **cả hai nói đúng 0,903**; κ 0,673; BCTN 0,89, tin 0,91; tín dụng 0,85.
- Độ nhạy: 40 cạnh giả trộn 40 cạnh thật, người chấm thứ ba bắt **37/40**, loại nhầm 3/40 cạnh thật. Phép này đo E3, không đo trực tiếp E1 và E2 (cùng model, cùng prompt).
- Che tên rồi trích lại 60 bài: cặp trùng F1 **0,907**, 33/34 cùng loại. Dấu trùng 19/34, mọi chỗ lệch là `credit` và `trade`: dấu ở đó là quy ước.
- Sonnet so với Fable trên cùng 60 bài: 37 so với 66 quan hệ; mọi quan hệ của Sonnet đều có trong Fable; Sonnet bỏ nhiều cạnh hàng hoá.

### 4.4. Tài liệu
- **VCKG** (GitHub, đồ án nhóm khác, 11/2026) đã dựng đồ thị doanh nghiệp từ CafeF và Vietstock, có câu bằng chứng; không có bài toán dự báo. **Không được viết "đầu tiên ở Việt Nam".**
- Ge, Li, Zheng (2024): liên kết rút ngẫu nhiên từ đồng nhắc vẫn lời 3,94%/tháng (bản đầy đủ 5,11%) → cần đối chứng đồng nhắc (C4).
- Lopez-Lira, Tang, Zhu (2025): LLM nhớ dữ liệu quá khứ, che tên không chặn hết.
- Phần lớn bài khác mới đọc tóm tắt: **chưa được trích dẫn khi chưa đọc.**

## 5. Quyết định

### 5.1. Của Nam
| Ngày | Quyết định |
|---|---|
| 01/12 | Hạn hai tuần, làm đủ các phần phức tạp |
| 01/12 | Đồ thị không chỉ tin tức: quan hệ giữa các mã là "thông tin ngầm" cho mọi đặc trưng |
| 01/12 | Làm từ news trước; không dùng người chấm |
| 01/12 | 60 bài chỉnh prompt, phần còn lại chỉ để báo số |
| 02/12 | Tiết kiệm token: Sonnet 5.5, không dùng worker agy, tối đa 4 agent, dừng khi phiên chạm 80% |
| 02/12 | Có file tổng hợp riêng này, cập nhật dần |

### 5.2. Kỹ thuật (agent chọn, ghi trước khi nhìn giá)
| Mục | Quyết định | Lý do |
|---|---|---|
| §47 | Một biến thể chính MHK; không GNN trừ khi đạt; không đọc test | 48 mã dễ overfit; test đã dùng 25/10 |
| §47 | Cấm bậc nút, độ trung tâm, mã hàng xóm | Dễ thành "tên mã" trá hình |
| §47b | Trích mở rồi mới chốt 10 loại cạnh | Không biết trước quan hệ ngầm có dạng gì |
| §47c | Thêm đối chứng đồng nhắc, trích lại với tên che (chỉ mô tả) | Từ tài liệu |
| §47d | Bỏ cụm hợp vốn; `ended` chỉ đóng đến khi có bài mới hơn | Đọc đợt 1 thấy cạnh giả và nợ trả một phần |
| §47e | Cắt 413 → 221 bài, 512 → 248 trang; trọng số cạnh có/không | Tiết kiệm token |
| §47f | Mọi cạnh hết hạn sau 24 tháng | Đọc một trang/cặp/năm nên vắng mặt không phải bằng chứng |
| §47h | Dấu theo loại bằng code; chỉ hàng hoá dùng dấu từ chữ | Kết quả che tên |

## 6. Kết quả dự báo (mở một lần lúc 03:18 ngày 02/12, sau khi đủ 27 + 3 + 6 lượt, không lỗi)
**Kiểm nền:** `none` (không thêm cột) tái lập MHc đúng từng fold, nên so thẳng với MHc. Chạy CPU vì nền MHc train trên CPU; GPU cho số lệch.
**Luật (khoá trước):** AUC TB 3 fold hơn MHc ≥ 0,005, ≥ 2/3 fold dương, và với MHK phải hơn C1 (TB 5 seed), C2, C3; với MHL_new phải hơn MHL_old.

| Biến thể | F2023 | F2024 | Fval | TB | Chênh với MHc | Fold dương |
|---|---|---|---|---|---|---|
| MHc (nền) | 0,5713 | 0,5320 | 0,5772 | 0,5602 | 0 | – |
| **MHK, đồ thị thật** | 0,5715 | 0,5264 | 0,5755 | **0,5578** | **−0,0023** | 1/3 |
| C1 xáo cạnh, TB 5 seed (0,5560–0,5597) | 0,5688 | 0,5285 | 0,5756 | 0,5576 | −0,0026 | – |
| C2 cùng ngành | 0,5744 | 0,5376 | 0,5735 | 0,5618 | +0,0016 | 2/3 |
| C3 tương quan 60 phiên | 0,5698 | 0,5287 | 0,5764 | 0,5583 | −0,0019 | 0/3 |
| C4 đồng nhắc (chỉ mô tả) | 0,5730 | 0,5317 | 0,5830 | 0,5626 | +0,0024 | 2/3 |
| **MHL_new** (liên kết mới) | 0,5691 | 0,5320 | 0,5752 | **0,5588** | **−0,0014** | 0/3 |
| MHL_old (liên kết cũ) | 0,5701 | 0,5320 | 0,5727 | 0,5583 | −0,0019 | 0/3 |

- **MHK không đạt**: chênh âm, 1/3 fold dương, thấp hơn C2 và C3, chỉ hơn C1 TB 0,0002. KTC ghép cặp từng fold đều chứa 0. Không làm GNN.
- **MHL không đạt**: L_new hơn L_old 0,0005 (chỉ dương ở Fval), không thay đổi kết luận.
- **C2 và C4 cao hơn nền nhưng không được chọn làm biến thể mới** (không qua ngưỡng; C4 là mô tả). Đây là số đọc sau, chọn nó là tự chọn theo kết quả.
- Dòng không có tin riêng 5 phiên (39/35/31%): MHK − MHc = −0,0015 / −0,0064 / −0,0024; không cải thiện ở nhóm cần đồ thị nhất.

**Event study (mô tả; trước 08/09/2022; 307 biến cố tone −2; excess 5 phiên, điểm %, KTC theo ngày):**

| Nhóm | Số dòng | Excess TB |
|---|---|---|
| B nối với A (đồ thị thật) | 217 | 0,02 [−0,69; 0,76] |
| – sở hữu, chung chủ | 38 | 0,53 [−1,48; 2,69] |
| – tín dụng và khác | 184 | −0,07 [−0,83; 0,78] |
| C1 gộp 5 seed | 1.169 | 0,86 [0,53; 1,19] |
| C2 cùng ngành | 1.149 | 0,35 [−0,01; 0,74] |
| C3 tương quan | 154 | 0,09 [−1,27; 1,49] |
| C4 đồng nhắc | 187 | 0,59 [−0,33; 1,48] |
| B không nối, cùng ngày | 7.155 | 0,67 [0,55; 0,80] |
| Chính A | 299 | −0,05 [−0,73; 0,59] |

B nối thấp hơn B không nối, nhưng C3 cũng thấp như vậy và KTC rộng: **không tách được quan hệ có kiểu khỏi cùng đi với nhau**; thành phần mã giữa các nhóm khác nhau. Không kết luận lan truyền.

## 7. Hạn chế và chỗ chưa ổn
1. B4 kiểm *đồ thị* (đặc trưng tin hàng xóm dùng gán mã cũ); bảng liên kết mới kiểm riêng ở MHL. Tone vẫn chấm cho mã được gán, không có tone riêng cho mã nhắc kèm.
2. Không có người chấm. Máy trích và người chấm đều là Claude: số đo là độ nhất quán và độ nhạy, chưa phải độ đúng.
3. Nhóm bài nhắc từ 7 mã chỉ có 4 bài trong mẫu; trong 1.602 bài useful loại này, 935 bài không thể được rút nên nằm ngoài khung đo.
4. Hai model trích (Fable 35 lô tin, Sonnet phần còn lại); mức cắt không đều giữa các mã. Cạnh hàng hoá thiếu ở nr_000–002.
5. BCTN chỉ đọc trang có nhắc mã khác, bỏ công ty con không niêm yết → cầu nối thêm 0–2 cặp.
6. BCTN có thể nhắc lại quan hệ cũ (ví dụ trái phiếu phát hành nhiều năm trước) như "existing" → cạnh cũ có thể được ghi ngày mới.
7. Không có giá thép, phân bón, khí; hàng hoá chỉ dùng được dầu.
8. Kiểm PIT mới thử 3 phiên, và chỉ chặn dữ liệu tương lai khi dựng đặc trưng; không chặn được LLM nhớ tương lai.
9. 9 mã (ACB, DGC, HAH, ITA, LPB, MWG, NKG, VIB, VND) không có trang BCTN nào nhắc mã khác (đo ở bản lọc đầu tiên).
10. **Nhiều phép so trên cùng dữ liệu dev (Fval đã mòn):** 12 lượt biến thể (B4: 9, none, MHL: 2), KTC ghép cặp chưa hiệu chỉnh nhiều phép so; event study có 307 biến cố, nhóm sở hữu chỉ 38 dòng.
11. Các phiên live chỉ dùng làm kiểm ngoài mẫu **sau** 02/12/2026.
12. 18 lô tin của đợt 2 (308 quan hệ) do các agent bị ngắt vì hết hạn mức ghi lại; đều qua bộ kiểm nhưng chỉ xem mẫu 25 quan hệ (2 sai loại). 14 lô chưa kịp đọc đã được cắt còn 221 bài và đọc bằng Sonnet.

## 8. Hướng đi tiếp theo
**Đã làm trong đêm (không cần Nam duyệt thêm):** đọc B4, MHL và event study theo luật; dữ kiện quan hệ; hình; nháp chương dữ liệu `KG/chuong_du_lieu_nhap.tex` (tiếng Anh, **chưa** đưa vào luận văn).
**Cần Nam:**
1. Soát tay khoảng 30 cạnh và 10 dữ kiện trong `KG/data/relation_facts_vidu.md` (chưa có người nào đọc). Đây là chỗ yếu nhất của phần dữ liệu.
2. Quyết đưa phần nào của chương nháp vào luận văn và ai sửa. Agent không sửa luận văn.
3. Báo Bằng về lỗi khử trùng URL (nháp tin nhắn nằm trong HANDOFF trên máy, chưa gửi).
4. Trong hai tuần còn lại **không nên tiếp tục tìm biến thể có AUC cao hơn**; nếu có người hỏi, số phép so đã thử ghi ở mục 6.
5. Trước khi nộp: đọc lại nguyên văn các bài ở mục 4.4 trước khi trích dẫn.

| Ngày | Việc |
|---|---|
| 02/12 (xong) | B4, MHL, event study, báo cáo |
| 03–05/12 | Nam soát cạnh và dữ kiện; chốt phần vào luận văn |
| 04–08/12 | Chương dữ liệu, hình, slide |
| 09–15/12 | Sửa theo góp ý nhóm, dự phòng |

### 8.1. Dàn ý slide (phần dữ liệu, 6 slide; chưa dựng file)
1. **Dữ liệu bị gắn sai thế nào:** crawler bỏ trùng theo URL → một mã mỗi bài; 0/39.370 so với 130/905.
2. **Sửa và đo:** hình `lien_ket_bai_ma.png`; R 0,588 → 0,993, P 0,987 → 0,939; nói rõ "LLM chấm, không có người".
3. **Đồ thị có bằng chứng:** 202 cặp, 1.228 bằng chứng, hình theo thời gian và đồ thị 30/06/2025; ví dụ BID–HAG, MSN–TCB, GAS–DPM.
4. **Có đúng không:** 155 cạnh, 90,3% cả hai đồng ý, 37/40 cạnh giả bị bắt, che tên F1 0,907.
5. **Có giúp dự báo không:** bảng mục 6, nói thẳng không đạt; vì sao không chọn C2/C4.
6. **Hạn chế và bài học:** mục 7; kết quả âm vẫn là đóng góp vì luật ghi trước.
Câu dễ bị hỏi: "đồ thị không cải thiện thì làm để làm gì?" Đáp: góp ý hội đồng là dữ liệu cần sâu; quan hệ có bằng chứng đã có; phần dự báo không đạt, với 48 mã và 2020–21 thưa cạnh thì khó thấy hiệu ứng nhỏ, và chưa có bằng chứng gì hơn thế.

## 9. Bản đồ file (`KG/`)
| File | Việc |
|---|---|
| `build_article_entity.py` | Bảng liên kết bài–mã |
| `bctn_candidates.py`, `make_requests.py`, `reduce.py` | Chọn trang, cắt lô |
| `prompt_v2.md`, `prompt_gold.md`, `prompt_edge.md` | Prompt trích và chấm |
| `validate_v2.py`, `agree.py`, `edge_report.py`, `decoy.py`, `mask.py` | Kiểm chất lượng |
| `build_graph.py` | Dựng đồ thị theo ngày |
| `kg_features.py`, `run_kg.py` | Đặc trưng và B4 |
| `data/frozen_2026-12-02/` | Đồ thị đóng băng + mã băm (không vào git) |

## 10. Nhật ký cập nhật
- **02/12 sáng:** tạo file. Đồ thị đóng băng, B4 đang chạy.
- **02/12 đêm:** sửa số P/R liên kết (§47j); mở B4, MHL, event study: không đạt; thêm mục 0, 6, 8.1.
