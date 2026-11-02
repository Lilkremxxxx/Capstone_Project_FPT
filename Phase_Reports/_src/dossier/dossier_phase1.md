# Hồ sơ dữ kiện Phase 1: lên đề tài và bản nháp data paper (FinSTAR)

_Lập 30–31/10/2026. Chỉ đọc, không sửa gì trong dự án hay minipc._

## 0. Cách đọc hồ sơ này

**Ba mức tin cậy** (ghi cạnh dữ kiện khi cần phân biệt):
- **[NGUỒN]**: chép từ tài liệu dự án. Chưa kiểm tính đúng.
- **[KIỂM]**: đã đối chiếu Crossref hoặc arXiv ngày 30/10/2026.
- **[KHÔNG THẤY]**: không tìm thấy trong phạm vi đã tìm. Câu này không có nghĩa là số đó sai.

**Năm điểm phải biết trước khi viết báo cáo:**
1. **Trích dẫn trong data paper không dùng được nguyên trạng.** Trong 20 mục, 5 mục sai số trang, 1 mục sai hẳn tên bài và nơi đăng (Karadas), 3 mục không tìm thấy (lopez2022point, acar2024financial, ding2024deep), và một số mục sai tác giả hoặc tên bài. Xem mục 3.8.
2. **Literature Review có 12/48 dòng sai thông tin thư mục** (11 dòng sai hoặc thiếu tác giả, 1 dòng sai năm và link). Riêng 6 dòng (8, 31, 40, 42, 47, 48) danh sách tác giả sai hẳn. Xem mục 2.1. Cột nội dung (vấn đề, phương pháp, kết quả) chưa đối chiếu với bài gốc.
3. **"100% cân đối kế toán" trong paper và proposal không có nghĩa là số BCTC đúng.** Phép kiểm A = L + E không bắt được lỗi đơn vị. Sau đó nhóm phát hiện 281/1.226 dòng lẫn đơn vị (`BCTC_Crawler/Lỗi dữ liệu BCTC lẫn đơn.txt`). Xem mục 3.9.
4. **`Data.md` dùng danh sách 48 mã khác `Stock_universe.json`** (lệch 9 mã mỗi chiều, có PVS sàn HNX). Danh sách đúng là JSON, và paper khớp với JSON. Xem mục 5.
5. **Nhiều con số chỉ có trong paper**, không truy được nguồn: `crawler_state.db`, proxy dân cư, 79.515 job, 82,4%, 618,4 ms, 42,1 ms, 1.840 lô/giây, 1.509 PDF. Xem mục 3.9.

**Lưu ý bảo mật:** `Data.md` mục 10.3 có một chuỗi kết nối DB kèm mật khẩu ở dạng chữ thường. Hồ sơ này không chép chuỗi đó. Nên xoá khỏi tài liệu trước khi chia sẻ. Các tài liệu cũng ghi địa chỉ IP máy chủ DB. Phần chép nguyên văn ở mục 1.7 giữ IP như trong proposal; khi viết báo cáo nên bỏ.

**Những gì chưa kiểm (đọc trước khi dựa vào hồ sơ):**
- Cột vấn đề, phương pháp, kết quả của 48 dòng Literature Review **chưa đối chiếu bài gốc**; chỉ kiểm thông tin thư mục.
- PDF trong `paper/output/` chỉ đọc số trang, dòng đầu và siêu dữ liệu, chưa đọc toàn văn. File `.tex` chưa biên dịch thử.
- **Chưa truy vấn DB `fin_cap`.** Câu "3 bảng BCTC cũ đã bị xoá" là theo ghi chú, chưa xác nhận.
- Số liệu ở paper và `Data.md` là số do tài liệu ghi, không chạy lại trên dữ liệu.
- Tài liệu tham khảo của báo cáo Mixed Frequency: chỉ [1], [3], [7] đã kiểm.
- CH1 (so 3 cách biểu diễn giá): chưa thấy thí nghiệm, cần nhóm xác nhận.
- Chữ "memory" ở mục 3.9 và 4.2 là file ghi chú `C:\Users\NhatBang\.claude\projects\D--Learning-FPT-Semester-9-AI-Capstone\memory\bctc-data-quality-and-feature-selection.md`, viết khoảng 16/10, có thể đã cũ.

**Nguồn đã đọc đủ:** `FinStar_Project_Propasal.docx` (+ `_backup`), `Literature Review 17_09_2026.xlsx` (2 sheet), `paper/FinSTAR_Springer_RIVF_Paper.md`, 4 file `.tex`, `paper/README.md`, 5 PDF trong `paper/output/` (số trang, đầu trang đầu, siêu dữ liệu), `README.md` của repo (chỉ có 1 dòng tiêu đề), `Data.md`, báo cáo Mixed Frequency, `Stock_universe.json`, 5 file trên minipc. Để so thay đổi còn đọc thêm: `Project_proposal.md`, `task_board.md`, `BAO_CAO_CHINH.md`, `New_method_training/01_THAY_DOI_DU_LIEU_V4.md`, `New_method_training/task_board.md`, `Training_model/process_phases/12_*`, `OHLCV_MACRO_Process/00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md`.

---

## 1. Project Proposal

### 1.1 Thông tin file

| Mục | Bản chính | Bản backup |
|---|---|---|
| File | `Final_Capstone/Capstone_Project_FPT/Report/FinStar_Project_Propasal.docx` (tên file viết sai chính tả sẵn) | `..._backup.docx` |
| Ngày sửa file | 12/10/2026, 623 KB | 06/10/2026, 620 KB |
| Ngôn ngữ | **Tiếng Việt**, dùng xen thuật ngữ Anh | như trên |
| Siêu dữ liệu docx | không có `docProps`, nên không biết tác giả và ngày tạo trong file | như trên |

Tiêu đề: **"FinSTAR: Transformer đa nhiệm dự báo xu hướng chứng khoán Việt Nam từ dữ liệu tài chính đa nguồn và sinh giải trình có bằng chứng"**.

Tên đầy đủ của từ viết tắt không có trong proposal. `Data.md` ghi: **FinSTAR = Financial Multimodal Small-scale Transformer with Actionable Rationales** [NGUỒN].

### 1.2 Mục lục đầy đủ

- Trang đầu: tiêu đề, hộp **Mục tiêu cốt lõi**, bảng tóm tắt (Phạm vi, Dữ liệu chính, Thời gian dữ liệu, Mô hình ứng viên, Thời lượng dự án)
- 1. Tóm tắt đề xuất
  - Đầu ra dự án
- 2. Bối cảnh dự án
  - Vấn đề cần giải quyết
  - Câu hỏi nghiên cứu (CH1, CH2, CH3)
- 3. Tầm nhìn và tiêu chí thành công
  - Tiêu chí thành công (4 trục: Dữ liệu, Dự báo, Giải trình, Hệ thống)
- 4. Rủi ro và biện pháp giảm thiểu (6 dòng)
- 5. Phương pháp triển khai
  - 5.1 Dữ liệu và căn chỉnh theo thời điểm
  - 5.2 Kiến trúc mô hình
  - 5.3 Chiến lược đánh giá
- 6. Yêu cầu nguồn lực
- 7. Kế hoạch thời gian (5 giai đoạn)

### 1.3 Đối chiếu yêu cầu với nội dung proposal

| Nội dung | Vị trí | Tóm ý |
|---|---|---|
| Bài toán | §1, §2 | Dự báo xu hướng cổ phiếu Việt Nam từ dữ liệu đa nguồn. Đầu ra: xác suất tăng giá trong 5 phiên tới và một giải trình ngắn có bằng chứng truy về nguồn |
| Động lực | §2 | Bài toán đa nguồn, đa nhịp (giá theo phiên, BCTC theo quý, BCTN theo năm, tin bất thường). Ghép sai thời điểm thì dùng nhầm thông tin tương lai; chỉ tối ưu độ chính xác thì người dùng không biết dự báo dựa vào bằng chứng nào |
| Mục tiêu | Hộp "Mục tiêu cốt lõi", §3 | Xây và kiểm chứng một Transformer nhỏ hợp nhất chuỗi thời gian, số liệu tài chính và văn bản; dự báo 5 phiên; giải trình truy nguyên được |
| Câu hỏi nghiên cứu | §2 | CH1 biểu diễn giá; CH2 giá trị tăng thêm của BCTC, BCTN, tin; CH3 đa nhiệm so với đơn nhiệm hoặc pipeline rời |
| **Đóng góp** | **Không có mục riêng** | Gần nhất là "Đầu ra dự án" (4 đầu ra: bộ dữ liệu có phiên bản, mô hình FinSTAR, đối chuẩn nghiên cứu, nguyên mẫu ứng dụng) |
| Phương pháp | §5 | Xem 1.7 |
| Kiến trúc ban đầu | §5.2 | Xem 1.4 |
| Dữ liệu dự kiến | §5.1 | 5 nguồn, xem 1.7 |
| Tiêu chí thành công | §3 | 4 trục. MCC là chỉ số dự báo chính, chỉ kết luận khi có khoảng tin cậy theo thời gian ủng hộ; mô hình chính hướng tới 8 GB VRAM; p95 nhánh dự báo < 500 ms |
| Lịch | §7 | 5 giai đoạn. Trang đầu ghi 12 tuần, nhưng bảng chạy tới tuần 13, và tuần 8 thuộc cả 2 giai đoạn (6-8, 8–10) |
| Nhóm | §6 | Chỉ ghi **Diện, Tuấn, Nam**: Diện OHLCV và vĩ mô, Tuấn BCTC/OCR, Nam tin tức; "chốt người phụ trách mô hình/tích hợp ở tuần 1". **Không có tên Nhật Bằng**, dù Bằng là tác giả liên hệ của paper và người đọc 13 bài đầu của Literature Review |
| Rủi ro | §4 | 6 dòng; 5 dòng ghi "Đã kiểm chứng (Pass 100%)", dòng giải trình ghi "Đang hoàn thiện tích hợp" |
| **Tài liệu tham khảo** | **Không có** | Không có danh mục. Chỉ có câu chú thích Hình 1 "thông số theo cấu hình công bố của Qwen" |

### 1.4 Kiến trúc đề xuất ban đầu

[NGUỒN, §5.2 và §5.3]

- **Backbone:** Qwen2.5-1.5B-Instruct, decoder-only, 28 tầng, d = 1.536, GQA 12 query heads / 2 key-value heads, causal self-attention, MLP SwiGLU. Một Transformer giải mã **dùng chung** với hai nhánh tác vụ.
- **QLoRA:** tinh chỉnh qua adapter trên backbone lượng tử hoá 4-bit.
- **5 nguồn:** OHLCV, BCTC, BCTN/ESG, tin tức, vĩ mô. Hình 2 lại ghi "ba nguồn" vì gom thành 3 luồng (chuỗi số, báo cáo doanh nghiệp, tin tức).
- **Mã hoá số:** 60 phiên chia 6 patch không chồng lấn, mỗi patch 10 phiên × 5 kênh = 50 giá trị, chiếu 50 → 1.536 thành một token số. BCTC và vĩ mô dùng vector tên chỉ tiêu + giá trị chuẩn hoá + độ tuổi + mặt nạ thiếu. BCTN và tin dùng tokenizer Qwen. Bảng kích thước còn ghi N_số gồm BCTC 8 chỉ tiêu, vĩ mô 12 biến, ESG Tier 2 25 chỉ số, tin 10 float scalars.
- **"Soft token":** **cụm từ này không có trong proposal.** Proposal gọi là "phép chiếu liên tục theo phân đoạn" và "token số". Cụm "soft token" xuất hiện ở `WORK_SPLIT_V2.md` (19/10/2026): vector của bộ mã hoá số đưa vào Qwen.
- **Thứ tự ghép:** `[patch giá | chỉ tiêu tài chính và vĩ mô | văn bản có mã nguồn | DECISION]`. Ngữ cảnh thử nghiệm 512–1.024 token. Không có khối cross-attention riêng.
- **Nhánh dự báo:** MLP đọc h_DECISION ∈ R^1536, ra một logit, sigmoid thành P(UP). Loss BCE.
- **Nhánh giải trình:** sau khi chọn UP/DOWN, thêm nhãn vào prompt phía sau DECISION, dùng LM head của Qwen sinh từng token. Loss cross-entropy.
- **Nhãn:** y(i,t) = 1 nếu lợi suất 5 phiên tiếp theo (có xử lý cổ tức và chia tách) dương, ngược lại 0. Tức là **nhị phân, theo giá tuyệt đối**.
- **Bộ kiểm chứng sau sinh:** kiểm số liệu, trích dẫn, mâu thuẫn, từ chối khi thiếu bằng chứng. Chỉ dùng để đánh giá và chặn đầu ra, không truyền gradient.
- **Mô hình đối chứng:** lớp đa số/động lượng, hồi quy Logistic, XGBoost, LSTM, PatchTST, pipeline mã hoá văn bản + XGBoost.
- **Thí nghiệm loại bỏ:** giá gốc / giá điều chỉnh / lợi suất; bỏ từng nguồn BCTC, BCTN, tin; đơn nhiệm so với đa nhiệm.
- **Chia tập:** theo thời gian, loại mẫu có nhãn vượt ranh giới; đánh giá cuốn chiếu.

### 1.5 Hình trong docx

Cả hai bản có 2 hình, giống hệt nhau (cùng md5).

| Hình | File | Chú thích | Nội dung |
|---|---|---|---|
| Hình 1 | `word/media/image1.png` (87 KB) | "Backbone Qwen2.5-1.5B-Instruct; thông số theo cấu hình công bố của Qwen." | Tokenizer [B, L] → Embedding [B, L, 1536] → 28 decoder blocks. Trong mỗi block: RMSNorm → Q [B, 12, L, 128], K,V [B, 2, L, 128] → RoPE → GQA + causal mask → residual; RMSNorm → SwiGLU 1536 → 8960 → 1536 → residual. Sau đó Final RMSNorm → LM head logits [B, L, 151936] |
| Hình 2 | `word/media/image2.png` (221 KB) | "Kiến trúc FinSTAR đề xuất; bộ kiểm chứng nằm sau mô hình sinh." | Tiêu đề hình "FinSTAR: ba nguồn dữ liệu, một backbone Qwen". Luồng 01 Chuỗi số thời gian (OHLCV, USD/VND, giá xăng...; patch → chiếu liên tục d = 1536), 02 Báo cáo doanh nghiệp (BCTC, BCTN, ESG văn bản), 03 Tin tức → chuỗi chung `[token số | token báo cáo | token tin tức | DECISION]` → Qwen decoder-only dùng chung → Nhánh dự báo (P(UP), BCE) --nhãn UP/DOWN--> Nhánh giải trình (LM head, loss next-token) → Bộ kiểm chứng độc lập (có thể từ chối) |

Hình 2 còn ghi "giá xăng", trong khi §5.1 của bản 12/10 đã loại giá xăng vì độ phủ dưới 95%.

### 1.6 So bản chính (12/10) với bản backup (06/10)

- **Giống:** toàn bộ phần lý thuyết (§1 tóm tắt, §2, §3, §5.2 lời văn, §5.3, §6) và 2 hình.
- **Trang đầu:** backup ghi chung "OHLCV, BCTC, BCTN, tin tức và biến vĩ mô", "2020-2026 cho phân tích chính". Bản chính ghi số cụ thể (80.832 phiên, 1.226 kỳ, 283 báo cáo, 28.321 bài, 12 biến) và "100% bao phủ xuyên suốt 7 năm không nhìn trước tương lai".
- **Đầu ra dự án:** bản chính thêm 5 Feature Stores và địa chỉ PostgreSQL.
- **Rủi ro:** backup 4 dòng (có dòng "Quá tải GPU / tiến độ", ưu tiên Cao/Trung bình). Bản chính 6 dòng, **bỏ dòng GPU**, thêm 3 dòng về giá và vĩ mô, tẩy xanh BCTN, tin rác; đổi mức ưu tiên thành "Đã kiểm chứng (Pass 100%)".
- **Dữ liệu §5.1:** backup chỉ BCTC có số chi tiết; OHLCV ghi "vnstock/Vietcap"; vĩ mô còn "giá xăng nội địa thử nghiệm"; tin ghi "CafeF/Vietstock, thử nghiệm Jaccard >0,70, openJev để loại tin rác". Bản chính thay bằng pipeline đã xong, đồng thời thêm 4 đoạn "Hiện thực hoá thực nghiệm" và 1 đoạn "Bảng tổng hợp".
- **Bảng kích thước §5.2:** bản chính tách "Chỉ số định lượng (Tabular Head)" và "Văn bản ngữ cảnh".
- **Lịch:** giai đoạn 2 ở backup có "Tìm dần hội nghị liên quan đến topic" và đánh giá "5-10 Hội nghị liên quan đến topic"; bản chính thay bằng khối 4 dữ liệu "ĐÃ HOÀN THÀNH 100% VƯỢT TIẾN ĐỘ".

### 1.7 Nội dung proposal, chép nguyên văn theo mục (bản 12/10)

ĐỀ XUẤT DỰ ÁN

FinSTAR

Transformer đa nhiệm dự báo xu hướng chứng khoán Việt Nam từ dữ liệu tài chính đa nguồn và sinh giải trình có bằng chứng

> Mục tiêu cốt lõi: Xây dựng và kiểm chứng một mô hình Transformer nhỏ có thể hợp nhất chuỗi thời gian, số liệu tài chính và văn bản để dự báo xu hướng 5 phiên tiếp theo, đồng thời tạo giải trình có thể truy nguyên về nguồn dữ liệu.

| Phạm vi | 48 mã cổ phiếu HOSE và HNX |
|---|---|
| Dữ liệu chính | OHLCV (80.832 phiên), BCTC (1.226 kỳ), BCTN/ESG (283 báo cáo), Tin tức (28.321 bài), Biến vĩ mô PIT (12 biến sạch đạt chuẩn) |
| Thời gian dữ liệu | 2020–2026 cho toàn bộ 48 mã cổ phiếu (HOSE & HNX); 100% bao phủ xuyên suốt 7 năm không nhìn trước tương lai |
| Mô hình ứng viên | Qwen2.5-1.5B + phép chiếu liên tục + QLoRA |
| Thời lượng dự án | 12 tuần |


#### 1. Tóm tắt đề xuất

FinSTAR là đồ án nghiên cứu xây dựng hệ thống dự báo xu hướng cổ phiếu Việt Nam từ dữ liệu tài chính đa nguồn. Mỗi quan sát dự báo kết hợp thông tin giá, bảng tài chính, báo cáo doanh nghiệp, tin tức và biến vĩ mô đã thực sự tồn tại tại thời điểm dự báo. Mục tiêu đầu ra gồm xác suất tăng giá trong 5 phiên tiếp theo và một giải trình ngắn có bằng chứng truy nguyên đến nguồn.

Giải pháp đề xuất sử dụng một Transformer giải mã một chiều dùng chung cỡ nhỏ với hai nhánh tác vụ: nhánh dự báo tạo P(UP) và nhánh giải trình tạo phần lý giải. Dữ liệu số được đưa vào bằng phép chiếu liên tục theo phân đoạn; văn bản giữ mã nguồn và thời điểm công bố. Hệ thống ưu tiên triển khai gọn, có thể đánh giá trên tài nguyên hạn chế và không đặt mục tiêu tự động giao dịch hay cam kết lợi nhuận.


##### Đầu ra dự án

| Bộ dữ liệu có phiên bản <br> Danh mục 48 mã phân tầng 10 ngành (kèm nhóm rủi ro survivorship); 5 Feature Stores Parquet chuẩn mực (OHLCV tensor [75.672, 60, 5], BCTC 1.226 kỳ cân đối 100%, BCTN 3-Tier 283 báo cáo, News 28.321 bài 78 cột phẳng, Macro 12 biến PIT); đồng bộ cơ sở dữ liệu PostgreSQL Production (100.82.138.69:5432/fin_cap). | Mô hình FinSTAR / Điểm lưu mô hình/bộ điều chỉnh, bộ tách mã, cấu hình huấn luyện và suy luận. |
|---|---|
| Đối chuẩn nghiên cứu / Mô hình đối chứng, thí nghiệm loại bỏ thành phần, hiệu chỉnh xác suất, đánh giá giải trình và chi phí hệ thống. | Nguyên mẫu ứng dụng / FastAPI + giao diện hiển thị dự báo, nguồn và trạng thái thiếu bằng chứng. |


#### 2. Bối cảnh dự án

Bài toán dự báo cổ phiếu là bài toán đa nguồn và đa nhịp thời gian: giá cập nhật theo phiên, BCTC theo quý, BCTN theo năm và tin tức xuất hiện bất thường. Nếu ghép dữ liệu không đúng thời điểm, mô hình có thể vô tình sử dụng thông tin tương lai; nếu chỉ tối ưu độ chính xác, người dùng lại khó biết dự báo dựa trên bằng chứng nào.


##### Vấn đề cần giải quyết

Hợp nhất dữ liệu chuỗi số, bảng tài chính và văn bản trong một pipeline thống nhất.

Bảo đảm mọi tài liệu đều đã sẵn có trước hoặc đúng thời điểm dự báo để hạn chế thiên lệch nhìn trước.

Đo được giá trị tăng thêm của BCTC, BCTN và tin tức so với mô hình đối chứng chỉ dùng giá.

Sinh giải trình có nguồn, đúng số và nhất quán với dự báo thay vì chỉ tạo văn bản nghe hợp lý.


##### Câu hỏi nghiên cứu

| Mã | Câu hỏi |
|---|---|
| CH1 | Giá gốc, giá điều chỉnh hay lợi suất điều chỉnh tạo biểu diễn ổn định và tổng quát hóa tốt hơn? |
| CH2 | BCTC, BCTN và tin tức có tạo giá trị dự báo tăng thêm ngoài chuỗi giá hay không? |
| CH3 | Học đa nhiệm dự báo + giải trình có cải thiện chất lượng tổng thể so với đơn nhiệm/pipeline rời hay không? |


#### 3. Tầm nhìn và tiêu chí thành công

> Tầm nhìn: Một nguyên mẫu nghiên cứu có thể tái lập, biết chính xác dữ liệu nào đã tồn tại tại thời điểm dự báo, dùng mô hình nhỏ để dự báo và sinh giải trình có bằng chứng trong bối cảnh thị trường Việt Nam.


##### Tiêu chí thành công

| Trục | Tiêu chí | Cách xác nhận |
|---|---|---|
| Dữ liệu | Mẫu đánh giá có nguồn gốc và khả năng truy nguyên dữ liệu và không vi phạm thời điểm công bố. | Kiểm tra dữ liệu + báo cáo độ phủ |
| Dự báo | So sánh MCC với mô hình đối chứng mạnh; chỉ kết luận khi chênh lệch được hỗ trợ bởi khoảng tin cậy theo thời gian. | Đánh giá cuốn chiếu + khoảng tin cậy |
| Giải trình | Tăng tỷ lệ nhận định có nguồn hỗ trợ, giảm sai số số học và mâu thuẫn; báo cáo độ phủ khi hệ thống từ chối. | Bộ kiểm chứng + người đánh giá |
| Hệ thống | Mô hình chính hướng tới vận hành trong 8 GB VRAM; độ trễ p95 của nhánh dự báo <500 ms chỉ trên cấu hình đánh giá đối chuẩn đã định. | Đánh giá đối chuẩn hệ thống |


#### 4. Rủi ro và biện pháp giảm thiểu

| Rủi ro | Giảm thiểu | Ưu tiên |
|---|---|---|
| Thiếu lịch sử / dấu thời gian | Đã giải quyết & kiểm chứng thực nghiệm: Dùng PDF chính thức bổ sung; quy tắc Point-in-Time khóa cứng mốc 14:45 avail_date cho vĩ mô, 15:00 cho tin tức; loại trừ 100% vi phạm rò rỉ nhìn trước tương lai. | Đã kiểm chứng (Pass 100%) |
| OCR sai số / tóm tắt sinh sai BCTC | Đã hoàn thành và kiểm chứng thực nghiệm: Triển khai pipeline VLM (Qwen2.5-VL:7B) kết hợp Bộ kiểm toán kế toán tất định (Deterministic Accounting Validator). Xử lý chuẩn hóa đơn vị tiền tệ riêng biệt cho Ngân hàng (TT 49/2014/TT-NHNN) và Doanh nghiệp (TT 200/2014/TT-BTC), bảo đảm 100% cân đối kế toán Assets = Equity + Liabilities, triệt tiêu hoàn toàn nợ âm và số 0 ảo. | Đã kiểm chứng (Pass 100%) |
| Dữ liệu giá sai lệch âm thầm & Vĩ mô suy hao | Đã hoàn thành và kiểm chứng thực nghiệm: Đối soát 2 nguồn độc lập (Vietcap & SSI) từng ô, khắc phục 18 nhóm lỗi gốc (khối lượng lô lẻ, trần sàn, cổ tức tham chiếu). Dựng xuôi adj_close_pit neo 1.0 ở D1. Lọc bỏ 4 biến vĩ mô phủ thấp (<95%), giữ 12 biến sạch đạt chuẩn. | Đã kiểm chứng (Pass 100%) |
| Tẩy xanh BCTN & trích xuất phi tài chính 37.765 trang | Đã hoàn thành và kiểm chứng thực nghiệm: Kiến trúc FinSTAR 3-Tier Enterprise, Vector-First kết hợp Qwen2.5-VL:7B 4-bit NF4 Dynamic Tile (giảm 93.26% tải thị giác, VRAM ~6.85 GB). Cơ chế trần chống tẩy xanh <= 0.60 khi thiếu kiểm toán độc lập. Vượt qua 152/152 bài test tự động (Tiers 1-5). | Đã kiểm chứng (Pass 100%) |
| Tin tức tài chính rác, vỡ token BPE & rò rỉ thực thể | Đã hoàn thành và kiểm chứng thực nghiệm: Pipeline 9 phases từ 78.006 bài raw -> 28.321 bài train-ready 78 cột. Khóa nhân quả ATO 15:00; bóc tách 10 float scalars chống vỡ BPE tokenizer. Hệ thống NLI đồng thuận song ngữ BKAI Bi-Encoder + DeBERTa-v3 trên 58k bài (100% True Positives). | Đã kiểm chứng (Pass 100%) |
| Giải trình hợp lý nhưng sai / Hallucination | Bộ kiểm chứng sau sinh (Post-generation Verifier), kiểm số, trích dẫn nguồn gốc (Provenance Spans), kiểm toán kế toán tất định và cơ chế từ chối có đo độ phủ. | Đang hoàn thiện tích hợp |


#### 5. Phương pháp triển khai


##### 5.1 Dữ liệu và căn chỉnh theo thời điểm

| Nguồn | Phạm vi / xử lý | Vai trò |
|---|---|---|
| OHLCV | 48 mã HOSE/HNX (2020–2026, 1.684 phiên = 80.832 dòng). Đối soát 2 nguồn Vietcap & SSI từng ô; 75.672 mẫu có nhãn; 21 đặc trưng kỹ thuật; tensor cửa sổ trượt [75.672, 60, 5]; giá điều chỉnh PIT dựng xuôi adj_close_pit neo phiên đầu. 0 sai lệch khi kiểm thử cắt cụt 200 phiên. | Chuỗi giao dịch kỹ thuật (75.672 mẫu hoàn tất) |
| BCTC | 2020–2026; 48 mã HOSE & HNX (12 Ngân hàng TT 49, 36 Doanh nghiệp TT 200); 1.226 kỳ BCTC quý (~60.000 trang PDF scan). Pipeline VLM đa phương thức (bctc_multimodal_dataset.parquet), bảng chỉ tiêu số (Assets, Equity, Revenue, NPAT, CFO, D/E, ROA, ROE) và văn bản MD&A (độ bao phủ 99.4%). Đạt 100% cân đối kế toán, 0 nợ âm, 0 số 0 ảo. Đã UPSERT toàn bộ vào PostgreSQL (financial_reports_quarterly). | Tài chính quý & Văn bản MD&A (1.226 kỳ hoàn tất) |
| BCTN & ESG | 2020–2026; 48 mã HOSE & HNX; 283 báo cáo thường niên hợp lệ (~37.765 trang PDF). Chiến lược Vector-First kết hợp Qwen2.5-VL:7B NF4 Dynamic Tile; Kiến trúc FinSTAR 3-Tier Enterprise: Tier 1 (8 cột văn bản chiến lược/MD&A), Tier 2 (25 chỉ số ESG định lượng + trần chống tẩy xanh <= 0.60), Tier 3 (1.916 fact units có số trang + 283 hồ sơ XAI). Schema V2 32 features, 152 test suites (152/152 Pass). Đã lưu data/esg_addon.parquet (283x41) và UPSERT PostgreSQL (esg_metrics_yearly 293 dòng, esg_addon 283 dòng, esg_evidence_units 1.916 dòng, esg_audit_discrepancies 1.518 dòng). | Bối cảnh dài hạn & ESG 3-Tier (283 BCTN hoàn tất) |
| Tin tức | 2020–2026; 48 mã; 78.006 bài báo thô từ 3 nguồn (Vietstock, CafeF, TinNhanhCK) qua 9 phases Data-Centric AI thành 28.321 bài train-ready siêu sạch với 78 cột phẳng (train_ready_useful_news_v2.parquet) và 61.173 bài master enriched. Tóm tắt Format B song ngữ CFA 100% (cả bài reject); NLI Bi-Encoder BKAI + DeBERTa-v3 đồng thuận 100% useful; khóa nhân quả ATO 15:00; bóc tách float scalar vào Tabular Head chống vỡ token số học BPE. | Sự kiện ngắn hạn & Tâm lý (28.321 bài hoàn tất) |
| Vĩ mô | 2020–2026; 6 nguồn (SBV, MOIT, FRED, Brent Yahoo/FRED, Vietcombank, GSO); 16 biến ứng viên, chọn lọc 12 biến sạch đạt ngưỡng phủ >= 95% (loại bỏ 4 biến phủ thấp <95% là tỷ giá trung tâm và giá xăng); khóa thời điểm nghiêm ngặt 14:45 avail_date (0 rò rỉ nhìn trước); đối chuẩn walk-forward 4 fold; phân tích phản ứng ngành 8 nhóm x 5 drivers. | Bối cảnh vĩ mô Point-in-Time (12 biến sạch đạt chuẩn) |

Mỗi mẫu được khóa theo mã cổ phiếu và thời điểm quan sát; chỉ ghép dữ liệu đã sẵn có trước hoặc đúng thời điểm dự báo. Bản sửa đổi BCTC không được thay ngược dữ liệu lịch sử, và mọi dữ kiện đều giữ mã nguồn, trang và phiên bản để truy nguyên. Nhãn y(i,t) bằng 1 nếu lợi suất 5 phiên tiếp theo, có xử lý cổ tức và chia tách, dương; ngược lại bằng 0. Giá ở t+5 chỉ dùng tạo nhãn sau khi đã xảy ra, không làm đặc trưng đầu vào. Khi so sánh giá điều chỉnh ở CH1, chỉ dùng phiên bản dữ liệu có thể biết tại t để tránh điều chỉnh hậu nghiệm.

Hiện thực hóa thực nghiệm Pipeline BCTC: Nhóm nghiên cứu đã hoàn tất 100% việc xây dựng kho dữ liệu BCTC đa phương thức giai đoạn 2020–2026 cho toàn bộ 48 mã cổ phiếu mục tiêu (1.226 kỳ BCTC quý, hơn 60.000 trang PDF scan thực tế) thông qua cụm phân tán và mô hình thị giác ngôn ngữ Qwen2.5-VL:7B kết hợp mô hình suy luận ngữ nghĩa Qwen2.5:14B. Dữ liệu được làm sạch nghiêm ngặt qua 3 Sub-Agents kiểm định, loại bỏ triệt để các rủi ro méo mó đặc trưng (Unit Scale Mismatch, Negative Liabilities, Fake Zero Hallucination), đạt tỷ lệ cân đối kế toán 100% và đã được đồng bộ chuẩn nén vào bctc_multimodal_dataset.parquet cũng như hệ quản trị cơ sở dữ liệu PostgreSQL (bảng financial_reports_quarterly), sẵn sàng tích hợp trực tiếp vào Transformer Encoder-Decoder.

Hiện thực hóa thực nghiệm Pipeline OHLCV & Vĩ mô (Macro): Nhóm nghiên cứu đã hoàn tất thu thập, hợp nhất từng ô và làm sạch toàn bộ dữ liệu giao dịch 48 cổ phiếu qua 1.684 phiên (02/01/2020 – 05/10/2026, tổng cộng 80.832 dòng) từ 2 nguồn độc lập (Vietcap và SSI). Xử lý triệt để 18 nhóm lỗi gốc đặc thù của thị trường Việt Nam (lệch khối lượng lô lẻ, sai biên độ trần/sàn ngày 12/04/2021, điều chỉnh cổ tức tiền mặt cho giá tham chiếu, cô lập phiên ngừng giao dịch ITA/NVL). Xây dựng chuỗi giá điều chỉnh adj_close_pit lũy kế xuôi dòng từ lợi suất và neo 1.0 tại phiên đầu tiên D1, bảo đảm 100% không nhìn trước tương lai. Tập dữ liệu tạo ra 75.672 mẫu có nhãn xu hướng 5 phiên, 21 đặc trưng kỹ thuật và tensor cửa sổ trượt [75.672, 60, 5]. Khối vĩ mô thu thập 6 nguồn theo mốc nghiêm ngặt 14:45 avail_date (0 rò rỉ); chọn lọc 12 đặc trưng sạch đạt ngưỡng phủ >= 95%, dũng cảm cắt bỏ 4 đặc trưng phủ thấp (tỷ giá trung tâm SBV và giá xăng) để bảo đảm tính trung thực khoa học qua 4 fold walk-forward.

Hiện thực hóa thực nghiệm Pipeline Báo cáo Thường niên (BCTN) & ESG FinSTAR 3-Tier: Nhóm nghiên cứu đã hoàn tất rà soát toàn diện 37.765 trang PDF của 283 báo cáo thường niên hợp lệ giai đoạn 2020–2026 trên 48 mã cổ phiếu. Đột phá công nghệ với chiến lược Vector-First (tận dụng 84.69% text vector PyMuPDF) kết hợp Visual Relevance Screening 72 DPI và High-Res Inspection 150 DPI trên 390 trang trọng yếu bằng Qwen2.5-VL:7B 4-bit NF4 (giảm 93.26% khối lượng tính toán thị giác, VRAM ~6.85 GB). Phát triển kiến trúc FinSTAR 3-Tier Enterprise tách biệt rõ ràng: Tier 1 (8 cột văn bản chiến lược/MD&A), Tier 2 (25 chỉ số định lượng liên tục và điểm số ESG kèm cơ chế trần chống tẩy xanh <= 0.60 khi thiếu kiểm toán độc lập), và Tier 3 (1.916 đơn vị căn cứ trích dẫn PDF nguyên văn cùng 283 hồ sơ XAI). Đạt chuẩn Schema V2 32 Primary Features, vượt qua 152/152 bài test tự động (Tiers 1-5) với 100% Pass, đối soát thu hồi 55 False Nulls và đồng bộ toàn diện vào PostgreSQL Production.

Hiện thực hóa thực nghiệm Pipeline Tin tức Tài chính Đa phương thức (News Feature Store): Trải qua 9 giai đoạn Data-Centric AI, nhóm nghiên cứu đã xử lý 78.006 bài báo thô từ 3 nguồn lớn (Vietstock, CafeF, TinNhanhCK), bóc tách văn bản qua pipeline 4 tầng đạt tỷ lệ 99.4%. Thiết lập bước ngoặt kiến trúc Format B song ngữ chuẩn CFA (tóm tắt 100% bài kể cả bài reject để tránh mất mát thông tin vĩnh viễn). Thực nghiệm đối chuẩn GPU RTX 4060 chứng minh sức mạnh phân tách của BKAI SBERT Bi-Encoder (Margin Gap +0.4372) và FinBERT (+0.3904), loại trừ hiện tượng Anisotropy của các mô hình Masked LM. Triển khai hệ thống NLI đồng thuận song ngữ (BKAI + DeBERTa-v3) trên 58k bài và Feature Verbalization 61.788 spans số liệu (100% True Positives, 0% rác lọt lưới). Tinh lọc cứng qua 2 vòng (Residual Body Guard) xuất ra tập huấn luyện train_ready_useful_news_v2.parquet với 28.321 bài siêu sạch, 78 cột phẳng, khóa nhân quả ATO 15:00 và bóc tách 10 float scalars số học kế toán đưa thẳng vào Tabular MLP Head nhằm triệt tiêu hoàn toàn hiện tượng tokenizer băm vỡ con số tài chính.

Bảng tổng hợp Hồ Dữ liệu & Feature Store hoàn tất của Đồ án FinSTAR: Toàn bộ 4 khối dữ liệu đa phương thức (OHLCV & Vĩ mô, BCTC Quý, BCTN & ESG, Tin tức tài chính) đã được đóng băng phiên bản sản xuất, kiểm định độc lập không lỗi, lưu trữ định dạng chuẩn nén Parquet và đồng bộ vào hệ thống cơ sở dữ liệu quan hệ PostgreSQL tại 100.82.138.69:5432/fin_cap, sẵn sàng 100% phục vụ trực tiếp quá trình huấn luyện và đánh giá mô hình FinSTAR Multimodal Transformer.


##### 5.2 Kiến trúc mô hình

FinSTAR dùng Qwen2.5-1.5B-Instruct làm backbone decoder-only ứng viên. Cấu hình gốc có 28 tầng, hidden size d = 1.536, GQA gồm 12 query heads và 2 key/value heads; mỗi tầng dùng causal self-attention và MLP SwiGLU. Hình 1 mô tả backbone có sẵn; QLoRA tinh chỉnh qua adapter trên backbone lượng tử hóa 4-bit, không phải một tầng mới của kiến trúc.

Mã hóa đầu vào. Mỗi mẫu tại thời điểm t chỉ dùng nguồn đã công bố trước hoặc đúng t. Với một phương án khởi tạo, 60 phiên OHLCV được chia thành 6 patch không chồng lấn, mỗi patch gồm 10 phiên × 5 kênh = 50 giá trị; phép chiếu 50 → 1.536 tạo một token số. Các chỉ tiêu BCTC và vĩ mô dùng vector tên chỉ tiêu + giá trị chuẩn hóa + độ tuổi + mặt nạ thiếu; BCTN và tin tức dùng tokenizer Qwen. Mọi token đi vào backbone đều có d = 1.536. Số patch, stride và độ dài văn bản là siêu tham số cần chốt theo dữ liệu và ngân sách ngữ cảnh.

Hợp nhất và thứ tự thông tin. Chuỗi được ghép theo thứ tự [patch giá | chỉ tiêu tài chính và vĩ mô | văn bản có mã nguồn | DECISION]. Token DECISION đứng cuối phần dữ liệu, nên hidden state tại đây có thể đọc toàn bộ prefix qua causal self-attention. Đây là cơ chế hợp nhất trong mô hình hiện tại; kiến trúc chưa thêm một khối cross-attention riêng. Giới hạn ngữ cảnh thử nghiệm 512–1.024 token đòi hỏi chọn hoặc rút trích các đoạn tài liệu liên quan trước khi ghép chuỗi.

Hai đầu ra và huấn luyện. MLP đọc h_DECISION ∈ R^1536 và xuất một logit; sigmoid biến logit thành P(UP). Ở biến thể giải trình có điều kiện, sau khi chọn UP/DOWN từ nhánh dự báo, hệ thống thêm nhãn đó vào prompt phía sau DECISION và dùng LM head sẵn có của Qwen sinh giải trình từng token. Huấn luyện cơ bản dùng BCE cho nhãn xu hướng và cross-entropy cho token giải trình; cần đánh giá riêng độ lệch giữa dùng nhãn thật trong teacher forcing và nhãn dự báo khi suy luận.

Bộ kiểm chứng sau sinh. Bộ kiểm chứng nhận dự báo, giải trình và các đoạn nguồn có dấu thời gian để kiểm tra số liệu, trích dẫn và mâu thuẫn, rồi từ chối khi bằng chứng không đủ. Trong phạm vi đề xuất hiện tại, điểm kiểm chứng được dùng để đánh giá/chặn đầu ra; không giả định gradient truyền qua các token văn bản đã sinh nếu chưa thiết kế một thuật toán huấn luyện riêng cho bước rời rạc này.

| Thành phần | Kích thước minh họa | Ý nghĩa |
|---|---|---|
| Patch OHLCV | 6 × 1.536 | 60 phiên, patch 10 phiên không chồng lấn |
| Chỉ số định lượng (Tabular Head) | N_số × 1.536 | Các biến số thực: BCTC (8 chỉ tiêu), Vĩ mô PIT (12 biến), ESG Tier 2 (25 chỉ số), News (10 float scalars) qua Tabular MLP Head chống vỡ tokenizer BPE. |
| Văn bản ngữ cảnh (Text Tokenizer) | N_text × 1.536 | Token của MD&A BCTC (độ phủ 99.4%), văn bản BCTN Tier 1 và bản tóm tắt tin tức CFA song ngữ mang thẻ nguồn gốc (Provenance Spans). |
| Chuỗi đầu vào | B × L × 1.536 | Gồm các nguồn và một token DECISION |
| Nhánh dự báo | B × 1 | Một logit, chuyển thành P(UP) bằng sigmoid |

*[Hình: image1.png]*

Hình 1. Backbone Qwen2.5-1.5B-Instruct; thông số theo cấu hình công bố của Qwen.

*[Hình: image2.png]*

Hình 2. Kiến trúc FinSTAR đề xuất; bộ kiểm chứng nằm sau mô hình sinh.


##### 5.3 Chiến lược đánh giá

Mô hình đối chứng: lớp đa số/động lượng, Hồi quy Logistic, XGBoost, LSTM, PatchTST và pipeline mã hóa văn bản + XGBoost.

Thí nghiệm loại bỏ ưu tiên: giá gốc/giá điều chỉnh/lợi suất; bỏ từng nguồn BCTC/BCTN/tin tức; đơn nhiệm so với đa nhiệm.

Chỉ số đánh giá: MCC là chỉ số dự báo chính; giải trình đo mức độ bằng chứng hỗ trợ, độ chính xác số liệu, độ chính xác trích dẫn, mâu thuẫn và độ phủ khi từ chối.

Chia tập theo thời gian, không chia tập ngẫu nhiên; loại mẫu có nhãn vượt ranh giới huấn luyện/hiệu chỉnh/kiểm thử.


#### 6. Yêu cầu nguồn lực

| Nhóm nguồn lực | Yêu cầu | Ghi chú |
|---|---|---|
| Nhân sự | Diện, Tuấn, Nam | Diện: OHLCV & vĩ mô; Tuấn: BCTC/OCR; Nam: tin tức; chốt người phụ trách mô hình/tích hợp ở tuần 1. |
| Tính toán | GPU cho QLoRA/suy luận | Mục tiêu suy luận trong 8 GB VRAM; GPU thuê cho huấn luyện khi cần. |
| Dữ liệu | API + PDF + kho tin tức | Bộ nhớ đệm, điểm lưu mô hình, quản lý phiên bản và lưu nguồn gốc dữ liệu/dấu thời gian. |
| Phần mềm | Python, PyMuPDF/OCR, Hugging Face, FastAPI, Streamlit | Khóa phiên bản môi trường để tái lập kết quả. |


#### 7. Kế hoạch thời gian

| Giai đoạn | Tuần | Mục tiêu chính | Đánh giá |
|---|---|---|---|
| 1 | 1-2 | Chốt Topic + Literature Review |  |
| 2 | 3-5 | Chốt hướng làm Data: <br> - Chốt 48 mã phân tầng 10 ngành (kèm nhóm rủi ro survivorship); hoàn thành 100% cả 4 khối dữ liệu cốt lõi vượt tiến độ: <br>   + BCTC: 1.226 kỳ quý / 48 mã sạch 100%, cân đối kế toán 100%, 0 nợ âm, MD&A phủ 99.4%. <br>   + OHLCV & Macro: 80.832 phiên, tensor [75.672, 60, 5], 21 features kỹ thuật, 12 biến vĩ mô PIT 14:45. <br>   + BCTN & ESG: 283 báo cáo (37.765 trang), FinSTAR 3-Tier, 32 features, trần chống tẩy xanh <= 0.60, 152/152 test pass. <br>   + News: 78.006 bài raw -> 28.321 bài train-ready 78 cột phẳng, NLI song ngữ BKAI + DeBERTa-v3 đồng thuận 100%, ATO 15:00. <br> - Toàn bộ 4 khối dữ liệu đã đóng gói Parquet chuẩn mực và đồng bộ vào PostgreSQL Production (100.82.138.69:5432/fin_cap). <br> - Triển khai mô hình đối chứng (Logistic, XGBoost, LSTM, PatchTST) và hoàn thiện bản thảo bài báo hội nghị liên quan. | ✅ ĐÃ HOÀN THÀNH 100% VƯỢT TIẾN ĐỘ TOÀN BỘ 4 KHỐI DỮ LIỆU CỐT LÕI: <br> - BCTC 1.226 kỳ sạch 100% <br> - OHLCV 80.832 phiên & 12 biến Macro PIT <br> - BCTN/ESG 283 báo cáo 3-Tier (37.765 trang) <br> - News 28.321 bài train-ready 78 cột <br> Đã đồng bộ PostgreSQL & Parquet sẵn sàng nạp thẳng vào PyTorch DataLoader. |
| 3 | 6-8 | Xây dựng và cải tiến mô hình; phân tích kết quả, thực hiện ablation; song song hoàn thiện bản thảo bài báo. | Model tốt nhất + Phân tích đánh giá |
| 4 | 8–10 | Viết Document chi tiết, hoàn thiện về toàn bộ đồ án để nộp | Document cuối cùng / Để nộp |
| 5 | 10-13 | Từ Feedback sửa dần Document và các nội dung trong code để hoàn thiện | Doc và Code bản cuối |


---

## 2. Literature Review

Nguồn: `Report/Literature Review 17_09_2026.xlsx`, 2 sheet.

- **`Reading Log`:** 48 bài. Cột: STT, Người đọc; **Vòng 1** (Tên bài, Tác giả & Năm, Nguồn); **Vòng 2** (Vấn đề, Phương pháp, Kết quả chính, Đóng góp mới); **Vòng 3** (Hạn chế/Khoảng trống, Ghi chú & Ứng dụng); Link.
- **`Dataset Information`:** 48 dòng, cùng thứ tự: STT, Paper, Dataset / mô tả, Link. Tên bài ở hai sheet khớp nhau 48/48.
- **Người đọc:** Nhật Bằng 1–13, Thế Diện 14–24, Minh Tuấn 25–36, Phương Nam 37–48.

Cách lập: nội dung 48 dòng sinh thẳng từ ô Excel, không gõ lại, nên giữ nguyên cả lỗi của sheet. Chỉ phần **Kiểm** do tôi thêm. Danh sách giữ đúng 48 bài của sheet, không thêm bài nào.

**Giới hạn của phép kiểm:** chỉ kiểm thông tin thư mục (tên bài, tác giả, nơi đăng, trang, DOI). Cột vấn đề, phương pháp, kết quả **chưa đối chiếu với bài gốc**. Vì có dòng sai cả tác giả, nên phải đọc lại bài gốc trước khi dựa vào một con số cụ thể ở các cột này.

**Cột ghi chú còn giữ thiết kế cũ:** nhiều dòng nói tới "Calibrated Consistency Loss", "H_0", "T_ts", patch 30 ngày, "Risk Guardrail", "Hybrid Summarizer", "OpenJev", "SLM 0.5B". Proposal 12/10 không có các ý "Calibrated Consistency Loss", "H_0", "T_ts", patch 30 ngày, và mô hình cuối cũng không dùng. Khi trích phần "Ứng dụng cho FinSTAR" phải viết lại theo mô hình cuối.

### 2.1 Kết quả kiểm từng dòng

Chú giải: **Đúng** = khớp Crossref hoặc arXiv về tên bài và tác giả. **SAI** = sai tác giả, tên bài hoặc năm. **Thiếu/sai một phần** = danh sách tác giả không đủ hoặc lệch. **Preprint** = chỉ có trên arXiv. **Chưa kiểm hết** = nơi đăng chưa xác nhận.

| STT | Tên bài (theo sheet) | Tác giả & năm (theo sheet) | Nơi đăng (theo sheet) | Trạng thái |
|---|---|---|---|---|
| 1 | Multimodal Stock Price Prediction | Furkan Karadaş, Bahaeddin Eravcı, Ahmet Murat Özbayoğlu (2025) | ICAART 2025 | Đúng |
| 2 | Cross-Modal Temporal Fusion for Financial Market Forecasting | Yunhua Pei, John Cartlidge, Anandadeep Mandal, Daniel Gold, Enrique Marcilio, Riccardo Mazzon (2025) | PAIS 2025 @ ECAI 2025 | Đúng |
| 3 | Transformer Encoder and Multi-features Time2Vec for Financial Prediction | Nguyen Kim Hai Bui, Nguyen Duy Chien, Péter Kovács, Gergő Bognár (2025) | EUSIPCO 2025 | Đúng |
| 4 | FinSight: Towards Real-World Financial Deep Research | Jiajie Jin, Yuyao Zhang, Yimeng Xu, Hongjin Qian, Yutao Zhu, Zhicheng Dou — 2026 | ACL 2026 | Đúng |
| 5 | FinCall-Surprise: A Large Scale Multi-modal Benchmark for Earning Surprise Prediction | Dong Shu, Yanguang Liu, Huopu Zhang, Mengnan Du — 2026 | ACL 2026 | Đúng |
| 6 | INVESTORBENCH: A Benchmark for Financial Decision-Making Tasks with LLM-based Agent | Haohang Li et al. — 2025 | ACL 2025 | Đúng |
| 7 | Multimodal Language Models for Financial Forecasting from Interleaved Sequences of Text and Time Series | Ross Koval, Nicholas Andrews, Xifeng Yan (2025) | IJCNLP-AACL 2025 | Đúng |
| 8 | Reasoning on Time-Series for Financial Technical Analysis | Sukru Selim Calik, Andac Akyuz, Zeynep Hilal Kilimci, Kerem Colak (2026) | ICLR 2026 | SAI |
| 9 | STRUX: An LLM for Decision-Making with Structured Explanations | Yiming Lu, Yebowen Hu, Hassan Foroosh, Wei Jin, Fei Liu — 2025 | NAACL 2025 | Đúng |
| 10 | FinDVer: Explainable Claim Verification over Long and Hybrid-content Financial Documents | Yilun Zhao et al. — 2024 | EMNLP 2024 | Đúng |
| 11 | DataTales: A Benchmark for Real-World Intelligent Data Narration | Yajing Yang, Qian Liu, Min-Yen Kan — 2024 | EMNLP 2024 | Đúng |
| 12 | Demystifying Domain-adaptive Post-training for Financial LLMs | Zixuan Ke, Yifei Ming, Xuan-Phi Nguyen, Caiming Xiong, Shafiq Joty — 2025 | EMNLP 2025 | Đúng |
| 13 | AlphaAgent: LLM-Driven Alpha Mining with Regularized Exploration to Counteract Alpha Decay | Ziyi Tang, Zechuan Chen, Jiarui Yang, Jiayao Mai, Yongsen Zheng, Keze Wang, Jinrui Chen, Liang Lin — 2025 | KDD 2025 — Research Track | Đúng |
| 14 | CryptoTrade: A Reflective LLM-based Agent to Guide Zero-shot Cryptocurrency Trading | Yuan Li, Bingqiao Luo, Qian Wang, Nuo Chen, Xu Liu, Bingsheng He — 2024 | EMNLP 2024 | Đúng |
| 15 | Financial Forecasting from Textual and Tabular Time Series | Ross Koval, Nicholas Andrews, Xifeng Yan (2024) | EMNLP 2024 | Đúng |
| 16 | Revisiting Multimodal Transformers for Tabular Data with Text Fields | Thomas Bonnier (2024) | ACL 2024 | Đúng |
| 17 | TabPFN: Accurate Predictions on Small Data with a Tabular Foundation Model | Hollmann et al. (2025) | Nature (2025) | Đúng |
| 18 | The Probabilities Also Matter: A More Faithful Metric for Faithfulness of Free-Text Explanations in Large Language Models | Siegel et al. (2024) | ACL 2024 (Short Paper) | Đúng |
| 19 | FinAnchor: Aligned Multi-Model Representations for Financial Prediction | Zirui He, Huopu Zhang, Yanguang Liu, Sirui Wu, Mengnan Du (2026) | arXiv (arXiv:2602.20859) | Preprint |
| 20 | A Time Series is Worth 64 Words: Long-term Forecasting with Transformers | Yuqi Nie et al. (2023) | ICLR 2023 | Đúng |
| 21 | TIME-LLM: Time Series Forecasting by Reprogramming Large Language Models | Ming Jin et al. (2024) | ICLR 2024 | Đúng |
| 22 | ChatTime: A Unified Multimodal Time Series Foundation Model Bridging Numerical and Textual Data | Chengsen Liao et al. (2024) | AAAI 2025 | SAI |
| 23 | UniTS: A Unified Multi-Task Time Series Model | Shanghua Gao et al. (2024) | NeurIPS 2024 | Đúng |
| 24 | PEN: Prediction-Explanation Network to Forecast Stock Price Movement with Better Explainability | Shuqi Li et al. (2023) | AAAI 2023 | Đúng |
| 25 | Learning to Generate Explainable Stock Predictions using Self-Reflective Large Language Models | Kelvin J. L. Koa et al. (2024) | The Web Conference (WWW 2024) | Đúng |
| 26 | Distilling Step-by-Step! Outperforming Larger Language Models with Less Training Data and Smaller Model Sizes | Cheng-Yu Hsieh et al. (2023) | ACL 2023 | Đúng |
| 27 | On Measuring Faithfulness or Self-consistency of Natural Language Explanations | Letitia Parcalabescu et al. (2024) | ACL 2024 | Đúng |
| 28 | PIXIU: A Comprehensive Benchmark, Instruction Dataset and Large Language Model for Finance (FinMA) | Qianqian Xie, Weiguang Han, Xiao Zhang, Yanzhao Lai, Min Peng, Alejandro Lopez-Lira, Jimin Huang (2023) | NeurIPS 2023 (Datasets and Benchmarks Track) | Đúng |
| 29 | FinGPT: Open-Source Financial Large Language Models | Hongyang Yang et al. (2023) | FinLLM Workshop @ IJCAI 2023 | Chưa kiểm hết |
| 30 | multivariateGPT: a decoder-only transformer for multivariate categorical and numeric data | Andrew J. Loza, Jun Yup Kim, Shangzheng Song, Dennis L. Shung (2025) | arXiv (arXiv:2505.21680) | Thiếu/sai một phần |
| 31 | AlphaFin: Benchmarking Financial Analysis with Large Language Models | Tong Wu, Yu-Jie Yuan, Ling-Xiao Zhang, Jie Yang, Yan-Pei Cao, Ling-Qi Yan, Lin Gao (2024) | LREC-COLING 2024 | SAI |
| 32 | Stockformer: A Price–Volume Factor Stock Selection Model Based on Wavelet Transform and Multi-Task Self-Attention | Bohan Ma, Yushan Xue, Yuan Lu, Jing Chen (2024) | Expert Systems with Applications (ESWA 2024) | SAI |
| 33 | RiskAwareTNet: A Multi-Task Deep Learning Framework for Stock Price Prediction and Risk Assessment | Afsana Alam Nova, Mir Nafiul Nagib, Rahat Pervez, Jannatul Maua, Mumtahina Ahmed, M. F. Mridha (2025) | IEEE ECCE 2025 (IEEE Xplore) | Đúng |
| 34 | NumHTML: Numeric-Oriented Hierarchical Transformer Model for Multi-task Financial Forecasting | Linyi Yang, Jiazheng Li, Ruihai Dong, Yue Zhang, Barry Smyth (2022) | AAAI 2022 | Đúng |
| 35 | FinTral: A Family of GPT-4 Level Multimodal Financial Large Language Models | Gagan Bhatia, El Moatez Billah Nagoudi, Hasan Cavusoglu, Muhammad Abdul-Mageed (2024) | ACL 2024 | Đúng |
| 36 | Stock Movement Prediction with Multimodal Stable Fusion via Gated Cross-Attention Mechanism | Chang Zong, Hang Zhou (2025) | Complex & Intelligent Systems, 2025 (Springer Nature) | Thiếu/sai một phần |
| 37 | ESGLens: An LLM-Based RAG Framework for Interactive ESG Report Analysis and Score Prediction | Tsung-Yu Yang, Meng-Chi Chen (2026) | arXiv (arXiv:2604.19779) | Preprint |
| 38 | MASTER: Market-Guided Stock Transformer for Stock Price Forecasting | Tong Li, Zhaoyang Liu, Yanyan Shen, Xue Wang, Haokun Chen, Sen Huang (2024) | AAAI 2024 | Đúng |
| 39 | Quantifying Semantic Shift in Financial NLP: Robust Metrics for Market Prediction Stability | Zhongtian Sun, Chenghao Xiao, Anoushka Harit, Jongmin Yu (2025) | ACM ICAIF 2025 | Đúng |
| 40 | AutoTimes: Autoregressive Time Series Forecasters via Large Language Models | Yong Liu, Haomin Wen, Yibo Hu, Zhangkai Wu, Hao Wang, Yuntian Chen, Kevin Zheng, Ning Liu (2024) | NeurIPS 2024 (Main Conference Track) | SAI |
| 41 | Large Language Models Are Zero-Shot Time Series Forecasters | Nate Gruver, Marc Finzi, Shikai Qiu, Andrew Gordon Wilson (2023) | NeurIPS 2023 (Main Conference Track) | Đúng |
| 42 | One Fits All: Power General Time Series Analysis by Pretrained LM | Taesung Kim, Jinhee Kim, Yunwon Tae, Cheonbok Park, Jin-Duk Park, Jaegul Choo (2023) | NeurIPS 2023 (Main Conference Track) | SAI |
| 43 | MOMENT: A Family of Open Time-series Foundation Models | Mononito Goswami, Konrad Szafer, Arjun Choudhry, Yifu Cai, Shuo Li, Artur Dubrawski (2024) | ICML 2024 (Main Conference Track) | Đúng |
| 44 | FinQA: A Dataset of Numerical Reasoning over Financial Data | Zhiyu Chen, Wenhu Chen, Charese Smiley, Sameena Shah, Iryna Gurevych, William Yang Wang (2021) | EMNLP 2021 (Main Conference Track) | Thiếu/sai một phần |
| 45 | TAT-QA: A Question Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance | Fengbin Zhu, Wenqiang Lei, Chao Wang, Jianming Zheng, Soujanya Poria, Tat-Seng Chua (2021) | ACL-IJCNLP 2021 (Long Paper, pp. 3287–3297) | Thiếu/sai một phần |
| 46 | MultiHiertt: Numerical Reasoning over Multi Hierarchical Tabular and Textual Data | Yilun Zhao, Yunxiang Li, Chenying Li, Rui Zhang (2022) | ACL 2022 (Long Paper, pp. 6588–6600) | Đúng |
| 47 | Forecasting Earnings Surprises from Conference Call Transcripts | Jesse Tetreault, Alejandro Lopez-Lira (2023) | ACL 2023 | SAI |
| 48 | Learning to Compare Financial Reports for Financial Forecasting | Jean Lee, Sungwon Han, Alice Oh (2024) | EACL 2024 | SAI |

Tổng: Đúng 33; SAI 8; Preprint 2; Chưa kiểm hết 1; Thiếu/sai một phần 4.

**Dòng thiếu thông tin thư mục:**
- Sheet **không có cột trang, tập, DOI**, nên cả 48 dòng đều thiếu trong sheet. Dòng Kiểm ở mục 2.2 bổ sung khi có.
- Ô nơi đăng không có link: 15, 16, 17, 19, 26, 29, 30, 32, 35, 36, 37, 47, 48 (mọi dòng đều có link ở cột L).
- Ghi "et al." nên chưa đủ tác giả: 6, 10, 17, 18, 20, 21, 22, 23, 24, 25, 26, 27, 29.
- Vẫn chưa có trang hoặc DOI sau khi kiểm: 19, 30, 37 (preprint); 20, 21, 29, 31, 43 (có arXiv, chưa xác nhận trang ở nơi đăng); 2 và 8 (có nơi đăng, chưa có số trang).

### 2.2 Toàn bộ 48 dòng

Thứ tự giữ theo sheet. Mỗi dòng có đủ: tác giả, năm, tên bài, nơi đăng, vấn đề, phương pháp, dữ liệu, kết quả, đóng góp, khoảng trống, ghi chú.

#### 1. Multimodal Stock Price Prediction

- **Tác giả & năm:** Furkan Karadaş, Bahaeddin Eravcı, Ahmet Murat Özbayoğlu (2025)
- **Nơi đăng:** ICAART 2025 (https://www.scitepress.org/PublishedPapers/2025/131745/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Dự đoán biến động cổ phiếu khi chỉ sử dụng dữ liệu giá truyền thống chưa đủ để phản ánh tâm lý thị trường và thông tin bên ngoài.
- **Phương pháp:** Xây dựng framework multimodal kết hợp dữ liệu tài chính truyền thống với dữ liệu text từ Twitter/news. Sử dụng ChatGPT-4o và FinBERT để trích xuất sentiment, sau đó kết hợp với LSTM dự báo giá.
- **Dữ liệu:** Custom WMT/DIS/MSFT Multimodal — Dữ liệu OHLCV kết hợp tweet/X và tin NYT cho ba cổ phiếu. (https://www.scitepress.org/PublishedPapers/2025/131745/)
- **Kết quả chính:** Việc bổ sung dữ liệu sentiment giúp cải thiện hiệu quả dự báo so với mô hình chỉ dùng dữ liệu lịch sử giá; nghiên cứu cho thấy text modality có giá trị bổ sung.
- **Đóng góp mới:** Chứng minh hiệu quả của việc kết hợp structured data và unstructured data trong forecasting tài chính.
- **Hạn chế/Khoảng trống:** Chỉ sử dụng LSTM làm backbone, chưa khai thác Transformer mạnh. Chưa có cơ chế sinh giải thích. Chưa có ESG hoặc financial reasoning.
- **Ghi chú & Ứng dụng:**
  - Định vị: Reference tham khảo về kết hợp giá và văn bản tin tức/mạng xã hội (ICAART 2025).
  - Phương pháp luận: Khẳng định dữ liệu phi cấu trúc (sentiment) có giá trị bổ trợ thực sự cho chuỗi giá số học.
  - Ứng dụng cho FinSTAR: Dùng làm baseline đối chứng dạng pipeline rời (FinBERT + LSTM), làm nổi bật ưu thế của kiến trúc Transformer hợp nhất end-to-end của nhóm.
- **Link:** https://arxiv.org/pdf/2502.05186
- **Kiểm [Đúng]:** Crossref: Proceedings of the 17th International Conference on Agents and Artificial Intelligence, 2025, tr. 687-694, DOI 10.5220/0013174500003890. Paper của nhóm lại trích bài này với tên và nơi đăng khác (mục 3.8).

#### 2. Cross-Modal Temporal Fusion for Financial Market Forecasting

- **Tác giả & năm:** Yunhua Pei, John Cartlidge, Anandadeep Mandal, Daniel Gold, Enrique Marcilio, Riccardo Mazzon (2025)
- **Nơi đăng:** PAIS 2025 @ ECAI 2025 (https://research-information.bris.ac.uk/en/publications/cross-modal-temporal-fusion-for-financial-market-forecasting/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Các mô hình tài chính thường xử lý riêng biệt dữ liệu cấu trúc (giá, chỉ số) và dữ liệu phi cấu trúc (news, report), dẫn tới mất tương tác giữa các modality.
- **Phương pháp:** Đề xuất Cross-Modal Temporal Fusion Transformer. Dùng tensor representation để chuyển đổi financial news/report thành biểu diễn số, sau đó fusion với dữ liệu thị trường bằng Transformer.
- **Dữ liệu:** CMTF FTSE100 Custom — 5 doanh nghiệp FTSE100, gồm giá, vĩ mô, tin tức và báo cáo tài chính giai đoạn 2019–2024. (https://journals.sagepub.com/doi/10.3233/FAIA251474)
- **Kết quả chính:** Cải thiện bài toán phân loại hướng giá (price direction classification) trên dữ liệu FTSE100 so với baseline truyền thống.
- **Đóng góp mới:** Đây là một trong các nghiên cứu gần nhất với ý tưởng FinSTAR: multimodal fusion giữa market data và financial text.
- **Hạn chế/Khoảng trống:** Chưa có ESG modality. Chưa có self-rationalization. Explanation chủ yếu dựa trên feature interpretation chứ chưa sinh rationale bằng ngôn ngữ.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình chính thức tại PAIS 2025 (colocated ECAI 2025) về hợp nhất đa phương thức tài chính.
  - Phương pháp luận: Sử dụng Cross-Modal Transformer để tích hợp đồng thời giá lịch sử, chỉ số kinh tế vĩ mô và tin tức.
  - Ứng dụng cho FinSTAR: Luận cứ thực nghiệm mạnh mẽ chứng minh cơ chế Cross-Modal Fusion cải thiện dự báo so với mô hình đơn phương thức; làm bàn đạp bảo vệ việc bổ sung modality thứ 3 là ESG.
- **Link:** https://journals.sagepub.com/doi/10.3233/FAIA251474
- **Kiểm [Đúng]:** Crossref: Frontiers in Artificial Intelligence and Applications, 2025, DOI 10.3233/faia251474. Crossref xếp vào Frontiers in AI and Applications, chưa có số trang.

#### 3. Transformer Encoder and Multi-features Time2Vec for Financial Prediction

- **Tác giả & năm:** Nguyen Kim Hai Bui, Nguyen Duy Chien, Péter Kovács, Gergő Bognár (2025)
- **Nơi đăng:** EUSIPCO 2025 (https://eusipco2025.org/wp-content/uploads/pdfs/0001682.pdf)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Financial time-series có tính biến động cao, cần mô hình có khả năng học dependency dài hạn và nhiều feature liên quan.
- **Phương pháp:** Kết hợp Transformer Encoder với Time2Vec để biểu diễn thời gian. Bổ sung correlation-based feature selection giữa các cổ phiếu.
- **Dữ liệu:** Yahoo Finance — Chuỗi giá hằng ngày của chỉ số/cổ phiếu được ghép cặp để dự báo. (https://finance.yahoo.com/)
- **Kết quả chính:** Transformer + Time2Vec cải thiện khả năng dự báo so với encoding truyền thống.
- **Đóng góp mới:** Khai thác temporal representation tốt hơn cho financial forecasting.
- **Hạn chế/Khoảng trống:** Chỉ tập trung vào time-series. Không có text, ESG, explanation.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu xử lý tín hiệu tại EUSIPCO 2025 chuyên sâu về biểu diễn thời gian cho chuỗi giá tài chính.
  - Phương pháp luận: Kết hợp Transformer Encoder với vector nhúng thời gian Time2Vec đa đặc trưng để nắm bắt tính chu kỳ thị trường.
  - Ứng dụng cho FinSTAR: Tham khảo thiết kế tầng Temporal Positional Embedding cho patch chuỗi thời gian OHLCV 30 ngày (T_ts), giúp mô hình ghi nhận các đặc trưng chu kỳ giao dịch.
- **Link:** https://doi.org/10.23919/EUSIPCO63237.2025.11226721
- **Kiểm [Đúng]:** Crossref: 2025 33rd European Signal Processing Conference (EUSIPCO), 2025, tr. 1682-1686, DOI 10.23919/eusipco63237.2025.11226721.

#### 4. FinSight: Towards Real-World Financial Deep Research

- **Tác giả & năm:** Jiajie Jin, Yuyao Zhang, Yimeng Xu, Hongjin Qian, Yutao Zhu, Zhicheng Dou — 2026
- **Nơi đăng:** ACL 2026 (https://aclanthology.org/2026.acl-long.265/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Các hệ thống deep-research thông thường chưa xử lý tốt financial data, reasoning chuyên sâu và tạo báo cáo tài chính có biểu đồ/visualization chuyên nghiệp.
- **Phương pháp:** Đề xuất FinSight, framework multi-agent. Thành phần chính gồm Code Agent with Variable Memory để thống nhất data–tools–agents; Two-Stage Writing Framework with Generative Retrieval; và cơ chế Iterative Vision-Enhanced để cải thiện chart.
- **Dữ liệu:** FinSight Financial Research Benchmark — Mục tiêu doanh nghiệp/ngành, báo cáo môi giới chuẩn và dữ liệu tài chính trực tuyến. (https://github.com/RUC-NLPIR/FinSight)
- **Kết quả chính:** Trên tác vụ tạo báo cáo cấp công ty và ngành, FinSight vượt các deep-research systems được so sánh về factual accuracy, analytical depth và presentation quality.
- **Đóng góp mới:** Framework end-to-end cho professional multimodal financial report generation, trong đó agent có thể thao tác dữ liệu và thực thi code thay vì chỉ reasoning bằng text.
- **Hạn chế/Khoảng trống:** Multi-agent + code execution + vision làm hệ thống nặng hơn SLM đơn; không trực tiếp train stock Up/Down; chưa hợp nhất OHLCV + ESG trong một backbone.
- **Ghi chú & Ứng dụng:** Rất sát nhánh Agent cho nghiên cứu tài chính. Có thể dùng làm đối chứng cho Explanation/Research module của đề tài.
- **Link:** https://aclanthology.org/2026.acl-long.265.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2026, tr. 5868-5894, DOI 10.18653/v1/2026.acl-long.265.

#### 5. FinCall-Surprise: A Large Scale Multi-modal Benchmark for Earning Surprise Prediction

- **Tác giả & năm:** Dong Shu, Yanguang Liu, Huopu Zhang, Mengnan Du — 2026
- **Nơi đăng:** ACL 2026 (https://aclanthology.org/2026.acl-long.610/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Earnings-surprise prediction bị hạn chế bởi dataset đắt, proprietary và chủ yếu chỉ có text, khiến khó nghiên cứu LLM/multimodal models.
- **Phương pháp:** Xây FinCall-Surprise gồm 2.688 earnings calls giai đoạn 2019–2021, đồng bộ transcript từng từ, audio đầy đủ và presentation slides; benchmark 26 unimodal và multimodal LLMs.
- **Dữ liệu:** FinCall-Surprise — 2.688 earnings calls gồm transcript, audio, slide và nhãn earnings surprise. (https://github.com/Tizzzzy/FinCall-Surprise)
- **Kết quả chính:** Paper chỉ ra accuracy cao có thể gây hiểu nhầm do class imbalance; một số financial LLM yếu ở instruction-following/generation; thêm audio và visual có cải thiện nhưng các model hiện tại vẫn chưa tận dụng tốt những modality này.
- **Đóng góp mới:** Benchmark open-source quy mô lớn kết hợp text + audio + slide cho bài toán earnings surprise prediction.
- **Hạn chế/Khoảng trống:** Thời gian dữ liệu 2019–2021; không có ESG/OHLCV như kiến trúc của đề tài; trọng tâm là benchmark hơn là kiến trúc forecasting mới.
- **Ghi chú & Ứng dụng:** Rất hữu ích cho Earnings Call Transcript và luận điểm multimodal financial forecasting. Có thể tham khảo cách chống misleading accuracy do imbalance.
- **Link:** https://aclanthology.org/2026.acl-long.610.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2026, tr. 13357-13370, DOI 10.18653/v1/2026.acl-long.610.

#### 6. INVESTORBENCH: A Benchmark for Financial Decision-Making Tasks with LLM-based Agent

- **Tác giả & năm:** Haohang Li et al. — 2025
- **Nơi đăng:** ACL 2025 (https://aclanthology.org/2025.acl-long.126/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Thiếu một framework và benchmark thống nhất để đánh giá LLM-based financial agents trên nhiều loại quyết định và tài sản khác nhau.
- **Phương pháp:** Xây InvestorBench với môi trường financial decision-making và nhiều open datasets; bao phủ stocks, cryptocurrencies và ETFs; đánh giá 13 LLM backbone trên nhiều task và market environment.
- **Dữ liệu:** InvestorBench Stock/Crypto/ETF — Dữ liệu đa phương thức gồm thị trường, tin tức và hồ sơ doanh nghiệp cho tác vụ ra quyết định của agent. (https://github.com/felis33/INVESTOR-BENCH)
- **Kết quả chính:** Cung cấp benchmark chuẩn hóa cho việc so sánh reasoning và decision-making của 13 LLM backbone trên nhiều financial scenarios, thay vì mỗi nghiên cứu sử dụng một setup riêng.
- **Đóng góp mới:** Một trong những benchmark chính thức đầu tiên tập trung trực tiếp vào LLM Agent cho financial decision-making đa tài sản.
- **Hạn chế/Khoảng trống:** Không tập trung vào BCTC dài, ESG hay generation explanation; nhiều task mang tính agent/backtesting hơn là unified multimodal representation learning.
- **Ghi chú & Ứng dụng:** Reference mạnh cho phần Agent. Có thể sử dụng framework đánh giá của InvestorBench để bổ sung evaluation cho agent/baseline nếu sau này mở rộng hệ thống.
- **Link:** https://aclanthology.org/2025.acl-long.126.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2025, tr. 2509-2525, DOI 10.18653/v1/2025.acl-long.126. Có 14 tác giả; sheet ghi "et al.".

#### 7. Multimodal Language Models for Financial Forecasting from Interleaved Sequences of Text and Time Series

- **Tác giả & năm:** Ross Koval, Nicholas Andrews, Xifeng Yan (2025)
- **Nơi đăng:** IJCNLP-AACL 2025 (https://aclanthology.org/2025.ijcnlp-long.54/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** LLM thường gặp khó khăn trong việc suy luận các mẫu chuỗi thời gian. Việc trộn lẫn văn bản (sự kiện công ty) và giá cả thường làm lu mờ các mẫu hình đặc thù riêng của từng phương thức.
- **Phương pháp:** Đề xuất kiến trúc MSE-ITT xử lý chuỗi xen kẽ (interleaved) giữa Text và Time Series. Dùng cơ chế SALMON với trọng số Salient Token Weighting để điều hướng chú ý chéo giữa 2 luồng dữ liệu.
- **Dữ liệu:** FNSPID — Giá cổ phiếu S&P 500 kết hợp kho tin tức tài chính quy mô lớn. (https://huggingface.co/datasets/Zihan1004/FNSPID)
- **Kết quả chính:** Cải thiện hiệu suất dự báo tài chính mạnh mẽ, mang lại lợi nhuận kinh tế đáng kể khi mô phỏng giao dịch thực tế.
- **Đóng góp mới:** Cung cấp framework căn chỉnh chéo (cross-modal alignment) linh hoạt, giữ được các đặc trưng cốt lõi riêng biệt trước khi dung hợp.
- **Hạn chế/Khoảng trống:** Kiến trúc chia "Experts" khá phức tạp, đẩy VRAM lên cao, khó triển khai trên phần cứng nhỏ (SLM 0.5B).
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình then chốt tại AACL 2025 Long Paper về dự báo tài chính từ chuỗi xen kẽ (interleaved sequence) Text và Time Series.
  - Phương pháp luận: Ứng dụng MoE chuyên biệt từng modality kết hợp cơ chế căn chỉnh chéo với trọng số Salient Token Weighting.
  - Ứng dụng cho FinSTAR: Là đối trọng học thuật gần nhất. Giúp định vị sắc bén novelty của nhóm: Koval et al. chỉ làm Text + Price với hệ thống MoE cồng kềnh; FinSTAR bổ sung ESG, dùng shared Decoder-Only gọn nhẹ, tích hợp Multi-task Heads và kiểm soát nhất quán qua Calibrated Consistency Loss.
- **Link:** https://aclanthology.org/2025.ijcnlp-long.54/
- **Kiểm [Đúng]:** Crossref: Proceedings of the 14th International Joint Conference on Natural Language Processing and the 4th Conference of the Asia-Pacific Chapter of the Association for Computational Linguistics, 2025, tr. 987-1001, DOI 10.18653/v1/2025.ijcnlp-long.54.

#### 8. Reasoning on Time-Series for Financial Technical Analysis

- **Tác giả & năm:** Sukru Selim Calik, Andac Akyuz, Zeynep Hilal Kilimci, Kerem Colak (2026)
- **Nơi đăng:** ICLR 2026 (https://proceedings.iclr.cc/paper_files/paper/2026/hash/68c1b9784d982fa5575bb45ace7bd64e-Abstract-Conference.html)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Khi tùy chỉnh (fine-tune) LLM để sinh ra chuỗi thời gian, việc can thiệp vào không gian nhúng (embedding space) khiến LLM bị mất đi năng lực suy luận ngôn ngữ gốc, làm giảm tính minh bạch.
- **Phương pháp:** Đề xuất khung Verbal Technical Analysis (VTA). Tách biệt "tư duy ẩn" (dự đoán số học) và "suy luận ngôn từ". Mô hình đồng thời sinh ra quỹ đạo giá và dấu vết lý luận (verbal reasoning trace).
- **Dữ liệu:** StockNet; Dow Jones; China A50; EURO STOXX 50 — Chuỗi thời gian cổ phiếu/chỉ số cho suy luận phân tích kỹ thuật. (https://github.com/chen-jan/VTA)
- **Kết quả chính:** Tạo ra các dự báo vừa có độ chính xác cao về mặt số học, vừa kèm theo lý do giải thích minh bạch, hợp logic.
- **Đóng góp mới:** Giải quyết trọn vẹn sự đánh đổi (trade-off) giữa việc dự báo chuỗi thời gian và bảo tồn khả năng ngôn ngữ tự nhiên của LLM.
- **Hạn chế/Khoảng trống:** Vẫn tách thành 2 backbone/luồng lý luận riêng biệt thay vì tích hợp gọn vào Multi-Task Heads trên cùng một mô hình.
- **Ghi chú & Ứng dụng:**
  - Định vị: Core Anchor Paper xuất bản chính thức tại ICLR 2026 về suy luận ngôn ngữ từ chuỗi thời gian tài chính.
  - Phương pháp luận: Khung Verbal Technical Analysis (VTA) phân tách dự đoán số học và dấu vết lý luận ngôn ngữ (verbal reasoning trace) trên chuỗi giá.
  - Ứng dụng cho FinSTAR: Điểm tựa lý thuyết tối quan trọng chứng minh việc chuyển dịch từ chuỗi thời gian sang văn bản giải trình là xu thế tất yếu; bảo vệ trực tiếp thiết kế 2 nhánh độc lập: Prediction Head và Explanation Head.
- **Link:** https://proceedings.iclr.cc/paper_files/paper/2026/hash/68c1b9784d982fa5575bb45ace7bd64e-Abstract-Conference.html
- **Kiểm [SAI]:** **Tác giả trong sheet sai hẳn.** Trang ICLR và arXiv 2511.08616: Kelvin J. L. Koa, Jan Chen, Yunshan Ma, Huanhuan Zheng, Tat-Seng Chua. Link dữ liệu `chen-jan/VTA` trong sheet cũng khớp với tên Jan Chen.

#### 9. STRUX: An LLM for Decision-Making with Structured Explanations

- **Tác giả & năm:** Yiming Lu, Yebowen Hu, Hassan Foroosh, Wei Jin, Fei Liu — 2025
- **Nơi đăng:** NAACL 2025 (https://aclanthology.org/2025.naacl-short.11/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** LLM có thể đưa ra quyết định nhưng người dùng khó hiểu tại sao model đưa ra quyết định đó, đặc biệt với tài liệu dài như earnings-call transcripts.
- **Phương pháp:** STRUX trước tiên cô đọng tài liệu thành bảng các key facts; dùng nhiều bước self-reflection để tìm pivotal facts; phân loại từng fact thành favorable/adverse và mức độ ảnh hưởng; sau đó fine-tune LLM để ưu tiên những facts quan trọng khi decision-making.
- **Dữ liệu:** STRUX Transcripts — 11.950 earnings calls kèm nhãn quyết định đầu tư trong 30 ngày. (https://struxdata.github.io/)
- **Kết quả chính:** Trên bài toán dự báo stock investment decisions từ earnings-call transcripts, STRUX đạt kết quả tốt hơn các strong baselines đồng thời cung cấp structured explanations về yếu tố thuận lợi/bất lợi.
- **Đóng góp mới:** Gắn trực tiếp structured explanation với financial decision thay vì sinh explanation tự do sau prediction.
- **Hạn chế/Khoảng trống:** Chủ yếu sử dụng textual earnings calls; chưa fusion trực tiếp OHLCV/ESG; explanation consistency chưa được ràng buộc bằng một loss độc lập như đề tài của bạn.
- **Ghi chú & Ứng dụng:** Một trong những paper gần nhất với Prediction + Explanation Head. Rất phù hợp để đối chiếu với Consistency Loss của đề tài.
- **Link:** https://aclanthology.org/2025.naacl-short.11.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 2025 Conference of the Nations of the Americas Chapter of the Association for Computational Linguistics: Human Language Technologies (Volume 2: Short Papers), 2025, tr. 131-141, DOI 10.18653/v1/2025.naacl-short.11.

#### 10. FinDVer: Explainable Claim Verification over Long and Hybrid-content Financial Documents

- **Tác giả & năm:** Yilun Zhao et al. — 2024
- **Nơi đăng:** EMNLP 2024 (https://aclanthology.org/2024.emnlp-main.818/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** LLM khó xác minh một claim dựa trên financial documents dài chứa cả text và structured content, đồng thời phải chỉ ra evidence và explanation.
- **Phương pháp:** Xây FinDVer với 4.000 expert-annotated examples, chia thành 4 loại tình huống tài chính; benchmark 25 LLMs trong cả long-context và RAG settings; yêu cầu entailment/verification kèm evidence và reasoning explanation.
- **Dữ liệu:** FinDVer — Dữ liệu SEC 10-Q/10-K dạng text + bảng cho xác minh phát biểu tài chính. (https://github.com/yilunzhao/FinDVer)
- **Kết quả chính:** Ngay cả system tốt nhất được đánh giá là GPT-4o vẫn kém đáng kể so với human experts, cho thấy financial document verification vẫn là bài toán chưa được giải quyết tốt.
- **Đóng góp mới:** Benchmark kết hợp đồng thời financial document understanding + evidence attribution + explainable claim verification.
- **Hạn chế/Khoảng trống:** Không dự báo stock movement; không có time series/ESG; chủ yếu evaluation benchmark chứ không phải unified forecasting architecture.
- **Ghi chú & Ứng dụng:** Cực kỳ hữu ích cho Consistency/Faithfulness. Có thể dùng để lập luận rằng generated financial explanations cần evidence verification thay vì chỉ ROUGE/BLEU.
- **Link:** https://aclanthology.org/2024.emnlp-main.818.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing, 2024, tr. 14739-14752, DOI 10.18653/v1/2024.emnlp-main.818.

#### 11. DataTales: A Benchmark for Real-World Intelligent Data Narration

- **Tác giả & năm:** Yajing Yang, Qian Liu, Min-Yen Kan — 2024
- **Nơi đăng:** EMNLP 2024 (https://aclanthology.org/2024.emnlp-main.601/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Language model còn yếu khi phải chuyển financial tabular/market data phức tạp thành narrative có độ chính xác và chiều sâu phân tích đủ cho ứng dụng thực tế.
- **Phương pháp:** Xây benchmark DataTales gồm khoảng 4.9K financial reports ghép với corresponding market data, sau đó đánh giá khả năng data narration của language models.
- **Dữ liệu:** DataTales — Khoảng 4,9 nghìn báo cáo tài chính ghép với dữ liệu thị trường/OHLCV. (https://github.com/yajingyang/DataTales)
- **Kết quả chính:** Kết quả cho thấy các language model hiện tại vẫn gặp khó khăn đáng kể về precision và analytical depth khi sinh narrative từ financial data phức tạp.
- **Đóng góp mới:** Đưa bài toán data-to-financial-text generation sang bối cảnh dữ liệu thực và kết nối trực tiếp report với market data.
- **Hạn chế/Khoảng trống:** Không có classification Up/Down; không ESG; mục tiêu chính là data narration chứ không jointly optimize forecasting + generation.
- **Ghi chú & Ứng dụng:** Rất sát Explanation Head của đề tài. Có thể dùng làm reference cho task sinh giải trình từ financial/tabular/time-series context.
- **Link:** https://aclanthology.org/2024.emnlp-main.601.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing, 2024, tr. 10764-10788, DOI 10.18653/v1/2024.emnlp-main.601.

#### 12. Demystifying Domain-adaptive Post-training for Financial LLMs

- **Tác giả & năm:** Zixuan Ke, Yifei Ming, Xuan-Phi Nguyen, Caiming Xiong, Shafiq Joty — 2025
- **Nơi đăng:** EMNLP 2025 (https://aclanthology.org/2025.emnlp-main.1579/)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Chưa rõ cách post-train/general LLM thành Financial LLM tối ưu: cần continual pretraining, instruction tuning và preference optimization ở mức nào và theo thứ tự nào.
- **Phương pháp:** Đề xuất FinDAP gồm 4 phần: FinCap định nghĩa năng lực; FinRec kết hợp continual pre-training + instruction-following + preference-data distillation dùng process signals; FinTrain là tập training data; FinEval là evaluation suite. Kết quả là Llama-Fin.
- **Dữ liệu:** FinTrain + FinEval — Tập hậu huấn luyện tài chính và bộ đánh giá năng lực LLM tài chính. (https://github.com/SalesforceAIResearch/FinDAP)
- **Kết quả chính:** Llama-Fin đạt state-of-the-art performance trên nhiều financial tasks; ablation cho thấy các giai đoạn post-training đóng góp những nhóm capability khác nhau.
- **Đóng góp mới:** Nghiên cứu có hệ thống toàn bộ pipeline domain-adaptive post-training cho Financial LLM, thay vì chỉ fine-tune trên một dataset duy nhất.
- **Hạn chế/Khoảng trống:** Tập trung general financial capabilities, không specifically joint stock forecasting + report + ESG; mô hình/compute lớn hơn target SLM 1.5B của đề tài.
- **Ghi chú & Ứng dụng:** Rất quan trọng cho cách train Qwen2.5 Financial SLM. Có thể tham khảo continual pretraining → SFT → preference/consistency optimization.
- **Link:** https://aclanthology.org/2025.emnlp-main.1579.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing, 2025, tr. 31021-31047, DOI 10.18653/v1/2025.emnlp-main.1579.

#### 13. AlphaAgent: LLM-Driven Alpha Mining with Regularized Exploration to Counteract Alpha Decay

- **Tác giả & năm:** Ziyi Tang, Zechuan Chen, Jiarui Yang, Jiayao Mai, Yongsen Zheng, Keze Wang, Jinrui Chen, Liang Lin — 2025
- **Nơi đăng:** KDD 2025 — Research Track (https://doi.org/10.1145/3711896.3736838)
- **Người đọc:** Nhật Bằng
- **Vấn đề:** Alpha factors do LLM sinh ra dễ trở nên giống nhau, overfit và mất predictive power theo thời gian (alpha decay / factor crowding).
- **Phương pháp:** Framework autonomous Agent kết hợp ba nhóm regularization: AST-based originality constraint để tránh factor trùng; hypothesis–factor semantic alignment do LLM đánh giá; AST complexity control để hạn chế overly complex factors.
- **Dữ liệu:** CSI 500 + S&P 500 — Dữ liệu OHLCV hằng ngày/Qlib phục vụ khai phá alpha và backtest. (https://github.com/RndmVariableQ/AlphaAgent)
- **Kết quả chính:** AlphaAgent vượt các traditional và LLM-based alpha mining methods trong khả năng chống alpha decay trên cả bull/bear regimes, được kiểm thử trên CSI 500 và S&P 500 trong khoảng bốn năm.
- **Đóng góp mới:** Kết hợp LLM Agent + quantitative factor discovery + structural regularization, nhắm trực tiếp vào tính bền vững của alpha thay vì chỉ tối đa backtest performance.
- **Hạn chế/Khoảng trống:** Không xử lý BCTC/annual report/ESG; kết quả dựa trên historical backtesting, không đồng nghĩa với lợi nhuận live trading.
- **Ghi chú & Ứng dụng:** Paper Agent mạnh về quantitative research. Có thể tham khảo cách Agent sinh/kiểm định features cho pipeline 20–40 financial features của đề tài.
- **Link:** https://arxiv.org/pdf/2502.16789
- **Kiểm [Đúng]:** Crossref: Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining V.2, 2025, tr. 2813-2822, DOI 10.1145/3711896.3736838.

#### 14. CryptoTrade: A Reflective LLM-based Agent to Guide Zero-shot Cryptocurrency Trading

- **Tác giả & năm:** Yuan Li, Bingqiao Luo, Qian Wang, Nuo Chen, Xu Liu, Bingsheng He — 2024
- **Nơi đăng:** EMNLP 2024 (https://aclanthology.org/2024.emnlp-main.63/)
- **Người đọc:** Thế Diện
- **Vấn đề:** Các LLM trading agents trước đây chủ yếu nghiên cứu stock market và chưa khai thác đồng thời structured market data + financial/news information trong crypto.
- **Phương pháp:** CryptoTrade tích hợp on-chain data như market/transaction data với off-chain news; gồm market analyst agent, news analyst agent và trading agent; thêm reflection mechanism học từ kết quả của các quyết định giao dịch trước đó.
- **Dữ liệu:** CryptoTrade Data — Giá, chỉ báo kỹ thuật, thống kê on-chain và tin tức off-chain. (https://github.com/Xtra-Computing/CryptoTrade)
- **Kết quả chính:** CryptoTrade cho returns tốt hơn time-series baselines, nhưng paper cũng ghi rõ không vượt traditional trading signals trên các market conditions được kiểm thử.
- **Đóng góp mới:** Financial LLM agent kết hợp structured numerical signals, news và self-reflection feedback loop trong một decision pipeline.
- **Hạn chế/Khoảng trống:** Tập trung cryptocurrency chứ không phải cổ phiếu/BCTC; không ESG; sử dụng GPT-family models nên khác mục tiêu low-cost on-premise SLM của đề tài.
- **Ghi chú & Ứng dụng:** Hữu ích cho nhánh financial news + numerical data + Agent reflection. Đồng thời là baseline tốt để lập luận ưu thế của giải pháp local/on-premise.
- **Link:** https://aclanthology.org/2024.emnlp-main.63.pdf
- **Kiểm [Đúng]:** Crossref: Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing, 2024, tr. 1094-1106, DOI 10.18653/v1/2024.emnlp-main.63.

#### 15. Financial Forecasting from Textual and Tabular Time Series

- **Tác giả & năm:** Ross Koval, Nicholas Andrews, Xifeng Yan (2024)
- **Nơi đăng:** EMNLP 2024
- **Người đọc:** Thế Diện
- **Vấn đề:** Financial prediction phải kết hợp accounting statements, macroeconomic statistics, earnings calls và financial reports; các modality có temporal patterns khác nhau.
- **Phương pháp:** Xây dựng multimodal time-series prediction task; kết hợp numerical financial results + macroeconomic states + long financial documents để dự đoán earnings quý tiếp theo.
- **Dữ liệu:** Earnings Surprise Custom Dataset — FactSet EPS/ước tính đồng thuận/earnings calls kết hợp 10-Q/10-K và biến vĩ mô FRED. (https://aclanthology.org/2024.findings-emnlp.486/)
- **Kết quả chính:** Mỗi modality mang thông tin riêng; multimodal model đạt kết quả tốt nhất khi fusion được thiết kế cẩn thận và huấn luyện nhiều giai đoạn. Có thêm probing và simulated trading evaluation.
- **Đóng góp mới:** Đặt ra một benchmark multimodal financial forecasting kết hợp text + numerical temporal data.
- **Hạn chế/Khoảng trống:** Tập trung forecasting, chưa hướng tới natural-language rationale generation hoặc joint prediction/explanation.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại EMNLP 2024 về dự báo tài chính từ chuỗi thời gian kết hợp bảng biểu và văn bản.
  - Phương pháp luận: Xử lý luồng dữ liệu song song giữa văn bản tin tức và chuỗi số bảng biểu qua cơ chế chú ý chéo.
  - Ứng dụng cho FinSTAR: Bằng chứng học thuật vững chắc bảo vệ hướng đi kết hợp dữ liệu lai (hybrid data); hỗ trợ thiết kế biểu diễn đặc trưng bảng số BCTC kết hợp văn bản MD&A.
- **Link:** https://aclanthology.org/2024.findings-emnlp.486.pdf?
- **Kiểm [Đúng]:** Crossref: Findings of the Association for Computational Linguistics: EMNLP 2024, 2024, tr. 8289-8300, DOI 10.18653/v1/2024.findings-emnlp.486. Nơi đăng đúng là **Findings of** EMNLP 2024, sheet chỉ ghi EMNLP 2024.

#### 16. Revisiting Multimodal Transformers for Tabular Data with Text Fields

- **Tác giả & năm:** Thomas Bonnier (2024)
- **Nơi đăng:** ACL 2024
- **Người đọc:** Thế Diện
- **Vấn đề:** Làm thế nào lựa chọn numerical encoding và fusion strategy khi kết hợp tabular + text?
- **Phương pháp:** Đề xuất Tabular-Text Transformer (TTT) với dual-stream Transformer; distance-to-quantile embedding cho numerical features; self-attention + cross-modal attention. Dùng Shapley approximation để giải thích uncertainty.
- **Dữ liệu:** Airbnb; Cloth; Jigsaw; Kickstarter; PetFinder; Salary; Wine10; Wine100 — Các bộ dữ liệu phân loại kết hợp bảng số và văn bản. (https://github.com/thomas-bonnier/TabularTextTransformer)
- **Kết quả chính:** So sánh với 6 baseline và đánh giá khả năng quantify/explain uncertainty trong multimodal setting.
- **Đóng góp mới:** Một trong các công trình trực tiếp nghiên cứu tabular + text Transformer và uncertainty explanation.
- **Hạn chế/Khoảng trống:** Task chính là multimodal classification và uncertainty; chưa tập trung vào decoder-only + natural-language rationale generation + prediction/explanation consistency.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu tại ACL 2024 đánh giá toàn diện các kiến trúc Transformer đa phương thức cho dữ liệu bảng kèm trường văn bản.
  - Phương pháp luận: So sánh thực nghiệm các cơ chế dung hợp (early fusion, late fusion, cross-attention) giữa đặc trưng số và embedding ngôn ngữ.
  - Ứng dụng cho FinSTAR: Giúp nhóm lựa chọn phương án Early Fusion qua chuỗi đầu vào thống nhất H_0; khẳng định novelty của đề tài nằm ở việc tích hợp thêm ESG và hàm mất mát nhất quán.
- **Link:** https://aclanthology.org/2024.findings-acl.87.pdf?
- **Kiểm [Đúng]:** Crossref: Findings of the Association for Computational Linguistics ACL 2024, 2024, tr. 1481-1500, DOI 10.18653/v1/2024.findings-acl.87. Nơi đăng đúng là **Findings of** ACL 2024, sheet chỉ ghi ACL 2024.

#### 17. TabPFN: Accurate Predictions on Small Data with a Tabular Foundation Model

- **Tác giả & năm:** Hollmann et al. (2025)
- **Nơi đăng:** Nature (2025)
- **Người đọc:** Thế Diện
- **Vấn đề:** Các mô hình tabular truyền thống cần nhiều tuning và chưa có khả năng generalization như foundation model.
- **Phương pháp:** Xây dựng Prior-data Fitted Network, một Transformer được pretrain trên hàng triệu synthetic datasets để học prior về tabular data.
- **Dữ liệu:** OpenML + Kaggle TabPFN Suites — Các benchmark bảng nhỏ công khai cho phân loại và hồi quy. (https://priorlabs.ai/tabpfn-nature/)
- **Kết quả chính:** TabPFN đạt hiệu quả rất cao trên nhiều benchmark tabular nhỏ, cạnh tranh với CatBoost và các phương pháp truyền thống.
- **Đóng góp mới:** Đưa khái niệm foundation model vào lĩnh vực tabular learning.
- **Hạn chế/Khoảng trống:** Chỉ tập trung numerical/tabular prediction, chưa xử lý text hoặc explanation.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công bố đỉnh cao trên tạp chí Nature (2025) về mô hình nền tảng xử lý dữ liệu bảng số học bằng Transformer không cần huấn luyện.
  - Phương pháp luận: Áp dụng Prior-Data Fitted Networks để xấp xỉ quá trình suy luận Bayesian trên các tập dữ liệu bảng số nhỏ trong vài giây.
  - Ứng dụng cho FinSTAR: Dùng làm baseline đối sánh cực mạnh cho phần dữ liệu bảng số (BCTC ratios / ESG scores); làm nổi bật ưu thế của FinSTAR khi xử lý đồng thời cả chuỗi giá liên tục và văn bản định tính.
- **Link:** https://www.nature.com/articles/s41586-024-08328-6?
- **Kiểm [Đúng]:** Crossref: Nature, 2025, tập 637, tr. 319-326, DOI 10.1038/s41586-024-08328-6. Tên bài trên Nature không có tiền tố "TabPFN:": *Accurate predictions on small data with a tabular foundation model*.

#### 18. The Probabilities Also Matter: A More Faithful Metric for Faithfulness of Free-Text Explanations in Large Language Models

- **Tác giả & năm:** Siegel et al. (2024)
- **Nơi đăng:** ACL 2024 (Short Paper) (https://aclanthology.org/2024.acl-short.49/)
- **Người đọc:** Thế Diện
- **Vấn đề:** Explanation do LLM sinh ra có thể nghe hợp lý nhưng không phản ánh đúng quá trình ra quyết định của model
- **Phương pháp:** Đề xuất Correlational Counterfactual Test (CCT), đánh giá explanation thông qua sự thay đổi xác suất prediction khi thay đổi input.
- **Dữ liệu:** e-SNLI; ComVE; ECQA — Bộ dữ liệu giải thích ngôn ngữ tự nhiên cho NLI, kiểm tra tri thức thường thức và QA. (https://aclanthology.org/2024.acl-short.49/)
- **Kết quả chính:** Cho thấy việc đánh giá explanation cần dựa trên sự thay đổi trong model output thay vì chỉ đánh giá độ giống với human explanation.
- **Đóng góp mới:** Đề xuất phương pháp đánh giá faithfulness cho free-text explanation.
- **Hạn chế/Khoảng trống:** Chủ yếu thử nghiệm trên NLP tasks, chưa áp dụng cho financial decision system.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu tại ACL 2024 đề xuất hệ đo lường mới cho tính trung thực (faithfulness) của văn bản giải thích tự do sinh bởi LLM.
  - Phương pháp luận: Kết hợp xác suất token của mô hình để kiểm tra xem văn bản giải thích có thực sự phản ánh cơ chế ra quyết định nội tại hay không.
  - Ứng dụng cho FinSTAR: Cung cấp phương pháp luận và metric đo lường định lượng tính trung thực cho nhánh Explanation Head; bảo vệ giải pháp Calibrated Consistency Loss kiểm soát độ tin cậy.
- **Link:** https://aclanthology.org/2024.acl-short.49/
- **Kiểm [Đúng]:** Crossref: Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers), 2024, tr. 530-546, DOI 10.18653/v1/2024.acl-short.49.

#### 19. FinAnchor: Aligned Multi-Model Representations for Financial Prediction

- **Tác giả & năm:** Zirui He, Huopu Zhang, Yanguang Liu, Sirui Wu, Mengnan Du (2026)
- **Nơi đăng:** arXiv (arXiv:2602.20859)
- **Người đọc:** Thế Diện
- **Vấn đề:** Tín hiệu từ các văn bản tài chính dài (báo cáo MD&A, 10-Q, Earnings Call) thường cực kỳ thưa thớt và ngập trong nhiễu (noise). Nếu chỉ dùng 1 LLM để xử lý văn bản, mô hình rất dễ gặp lỗi "Dương tính giả" (False Positives - dự báo Tăng nhưng thực tế Giảm), gây rủi ro lỗ vốn nặng nề.
- **Phương pháp:** Đề xuất khung căn chỉnh đa biểu diễn (FinAnchor) để dự báo biến động giá ngày hôm sau . Phương pháp này trích xuất và đối chiếu các biểu diễn (representations) từ các LLM khác nhau, học cách "sửa lỗi chéo" ở cấp độ vector trước khi đưa ra dự báo cuối cùng .
- **Dữ liệu:** Conference Call; 10-Q MD&A; FNSPID Nasdaq News; Stock Movement; FOMC — 5 tập dữ liệu dự báo tài chính từ văn bản và thị trường. (https://arxiv.org/abs/2602.20859)
- **Kết quả chính:** Thay vì chỉ tăng độ chính xác trung bình, mô hình thành công trong việc chuyển một lượng lớn dự đoán "Dương tính giả" (FP) thành "Âm tính thật" (TN) . Mang lại hành vi dự báo thiên về "kiểm soát rủi ro" (risk-control-friendly), cực kỳ thực tế trong đầu tư .
- **Đóng góp mới:** Chứng minh rằng các mô hình ngôn ngữ khác nhau có những điểm "mù" khác nhau khi đọc báo cáo tài chính . Việc căn chỉnh chéo các vector biểu diễn giúp triệt tiêu sự mâu thuẫn (anchor errors) thay vì chỉ gộp lại một cách mù quáng .
- **Hạn chế/Khoảng trống:** Mô hình chỉ thuần túy dự báo dựa trên văn bản (Text-only) , bỏ qua hoàn toàn chuỗi thời gian giá trị (OHLCV) và các chỉ số định lượng (ESG).
- **Ghi chú & Ứng dụng:**
  - Định vị: Bản preprint mới về căn chỉnh biểu diễn đa mô hình trong phân tích tài chính.
  - Phương pháp luận: Sử dụng mô-đun neo (Anchor module) để đồng bộ hóa không gian biểu diễn giữa các mô hình đọc văn bản dài và chuỗi giá.
  - Ứng dụng cho FinSTAR: Chỉ ra hiện tượng nhiễu ngữ nghĩa trong văn bản BCTC dài; củng cố giải pháp làm sạch bằng pipeline tóm tắt lai (Hybrid Summarizer) và kiểm tra nhất quán bằng OpenJev.
- **Link:** https://arxiv.org/pdf/2602.20859
- **Kiểm [Preprint]:** arXiv 2602.20859: tên và tác giả khớp. Crossref không có; chỉ là preprint.

#### 20. A Time Series is Worth 64 Words: Long-term Forecasting with Transformers

- **Tác giả & năm:** Yuqi Nie et al. (2023)
- **Nơi đăng:** ICLR 2023 (https://dblp.org/rec/conf/iclr/NieNSK23.html)
- **Người đọc:** Thế Diện
- **Vấn đề:** Transformer xử lý chuỗi thời gian dạng điểm đơn lẻ (point-wise) làm mất tính liên tục cục bộ, chi phí tính toán $O(L^2)$ và tốn VRAM.
- **Phương pháp:** Cắt chuỗi thời gian thành các phân đoạn nhỏ chồng lấn (patches); dùng phép chiếu tuyến tính ánh xạ từng patch vào không gian ẩn $d$-chiều; kết hợp Channel-Independence.
- **Dữ liệu:** ETTh1/ETTh2/ETTm1/ETTm2; Weather; Traffic; Electricity; ILI — 8 benchmark dự báo chuỗi thời gian dài hạn. (https://github.com/yuqinie98/PatchTST)
- **Kết quả chính:** Giảm MAE/MSE từ 2%–13% so với Informer, Autoformer; giảm hơn 20 lần thời gian huấn luyện và bộ nhớ GPU trên chuỗi dài.
- **Đóng góp mới:** Đặt nền móng kỹ thuật phân đoạn patch bảo toàn ngữ nghĩa cục bộ cho chuỗi số mà không cần rời rạc hóa.
- **Hạn chế/Khoảng trống:** Chỉ tập trung vào chuỗi thời gian đơn phương thức, không hỗ trợ dữ liệu bảng số học hay văn bản.
- **Ghi chú & Ứng dụng:**
  - Định vị:  Paper kinh điển tại ICLR 2023 đặt nền móng cho Transformer hiện đại trên chuỗi thời gian.
  - Phương pháp luận: Chia chuỗi thời gian thành các đoạn (patches) kết hợp cơ chế Channel-Independence để mô hình hóa phụ thuộc thời gian dài hạn.
  - Ứng dụng cho FinSTAR: Cơ sở trực tiếp cho thiết kế tầng Time Series Embedding: chia chuỗi giá 30 ngày thành các patch thời gian, chiếu qua Linear Projection thành vector T_ts nạp vào Decoder-Only backbone.
- **Link:** https://arxiv.org/abs/2211.14730?utm_source=gemini
- **Kiểm [Đúng]:** arXiv 2211.14730: Yuqi Nie, Nam H. Nguyen, Phanwadee Sinthong, Jayant Kalagnanam. Nơi đăng ICLR 2023 lấy theo sheet, chưa kiểm.

#### 21. TIME-LLM: Time Series Forecasting by Reprogramming Large Language Models

- **Tác giả & năm:** Ming Jin et al. (2024)
- **Nơi đăng:** ICLR 2024 (https://proceedings.iclr.cc/paper_files/paper/2024/hash/680b2a8135b9c71278a09cafb605869e-Abstract-Conference.html)
- **Người đọc:** Thế Diện
- **Vấn đề:** LLM pretrained mạnh về ngôn ngữ nhưng không thể trực tiếp xử lý chuỗi số liên tục nếu không đồng bộ không gian biểu diễn.
- **Phương pháp:** Tái lập trình (Reprogramming) các patch chuỗi số qua text prototypes để đưa vào backbone LLM; bổ sung Prompt-as-Prefix làm chỉ dẫn ngữ cảnh.
- **Dữ liệu:** ETT×4; Weather; Electricity; Traffic; ILI; M4; M3-Quarterly — Bộ benchmark dự báo chuỗi thời gian ngắn và dài hạn. (https://github.com/KimMeen/Time-LLM)
- **Kết quả chính:** Đạt hiệu năng SOTA zero-shot và few-shot trên nhiều benchmark lớn, giữ nguyên trọng số backbone ngôn ngữ.
- **Đóng góp mới:** Phương pháp tái lập trình thích ứng chuỗi số học vào không gian nhúng của LLM mà không phá vỡ cấu trúc tự hồi quy.
- **Hạn chế/Khoảng trống:** Chỉ tạo đầu ra dự báo số chuỗi thời gian đơn thuần, không thiết kế đa nhiệm sinh giải trình tự nhiên (Self-Rationalization).
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình nổi bật tại ICLR 2024 về tái lập trình (reprogramming) mô hình ngôn ngữ lớn để dự báo chuỗi thời gian.
  - Phương pháp luận: Dùng Textual Prototypes và tầng chuyển đổi Linear để ánh xạ patch chuỗi số vào không gian biểu diễn từ vựng của LLM đã đóng băng.
  - Ứng dụng cho FinSTAR: Minh chứng khả năng tiếp nhận chuỗi số của mô hình ngôn ngữ; là động lực để FinSTAR cải tiến thành kiến trúc end-to-end gọn nhẹ, huấn luyện qua QLoRA thay vì reprogramming phức tạp.
- **Link:** https://arxiv.org/abs/2310.01728?utm_source=gemini
- **Kiểm [Đúng]:** arXiv 2310.01728: tên ghi "Time-LLM", tác giả đầu Ming Jin. Nơi đăng ICLR 2024 lấy theo sheet, chưa kiểm.

#### 22. ChatTime: A Unified Multimodal Time Series Foundation Model Bridging Numerical and Textual Data

- **Tác giả & năm:** Chengsen Liao et al. (2024)
- **Nơi đăng:** AAAI 2025 (https://underline.io/lecture/112748-chattime-a-unified-multimodal-time-series-foundation-model-bridging-numerical-and-textual-data)
- **Người đọc:** Thế Diện
- **Vấn đề:** Thiếu mô hình nền tảng thống nhất có thể xử lý và tương tác hai chiều linh hoạt giữa chuỗi số thời gian và ngôn ngữ tự nhiên.
- **Phương pháp:** Coi chuỗi thời gian như một "ngôn ngữ ngoại quốc", mở rộng bảng từ vựng của tokenizer để hỗ trợ bimodal I/O qua kiến trúc LLM chung.
- **Dữ liệu:** ChatTime-1-Pretrain-1M; Finetune-100K; CGTSF; TSQA; zero-shot suite — Dữ liệu huấn luyện/đánh giá chuỗi thời gian đa phương thức. (https://github.com/ForestsKing/ChatTime)
- **Kết quả chính:** Đạt kết quả vượt trội ở cả 3 tác vụ: dự báo zero-shot, dự báo có ngữ cảnh văn bản hướng dẫn và hỏi đáp chuỗi thời gian (TSQA).
- **Đóng góp mới:** Khung Foundation Model đa phương thức hai chiều (bimodal input/output) chuẩn hóa cho Time-Series và Text.
- **Hạn chế/Khoảng trống:** Dùng cơ chế rời rạc hóa (binning 10K bins) làm mất độ mịn giá trị thực và kéo dài độ dài chuỗi token.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại AAAI 2025 xây dựng mô hình nền tảng chuỗi thời gian đa phương thức kết nối dữ liệu số và ngôn ngữ.
  - Phương pháp luận: Chiếu vector chuỗi số vào không gian biểu diễn chung với token văn bản, cho phép tương tác hội thoại về chuỗi thời gian.
  - Ứng dụng cho FinSTAR: Củng cố thiết kế không gian biểu diễn hợp nhất; FinSTAR vượt trội hơn ở việc giữ nguyên độ phân giải số học liên tục qua Linear Projection và bổ sung thông tin ESG.
- **Link:** https://arxiv.org/abs/2412.11376?utm_source=gemini
- **Kiểm [SAI]:** Crossref: Proceedings of the AAAI Conference on Artificial Intelligence, 2025, tập 39, tr. 12694-12702, DOI 10.1609/aaai.v39i12.33384. **Sai tác giả đầu.** Crossref và arXiv 2412.11376: Chengsen **Wang**, không phải Chengsen Liao.

#### 23. UniTS: A Unified Multi-Task Time Series Model

- **Tác giả & năm:** Shanghua Gao et al. (2024)
- **Nơi đăng:** NeurIPS 2024 (https://proceedings.neurips.cc/paper_files/paper/2024/hash/fe248e22b241ae5a9adf11493c8c12bc-Abstract-Conference.html)
- **Người đọc:** Thế Diện
- **Vấn đề:** Các mô hình chuỗi thời gian thường phân mảnh (mô hình dự báo riêng, phân loại riêng), thiếu một backbone chia sẻ tham số thống nhất.
- **Phương pháp:** Xây dựng backbone UniTS tích hợp Sequence & Variable Attention với dynamic linear operator, tối ưu thống nhất trên 38 tập dữ liệu.
- **Dữ liệu:** UniTS 38-dataset Suite — 38 bộ dữ liệu cho dự báo, phân loại UEA, khuyết dữ liệu, bất thường và zero-shot. (https://github.com/mims-harvard/UniTS)
- **Kết quả chính:** Vượt trội cả các mô hình chuyên biệt tác vụ lẫn các LLM chuyển đổi thô; đạt khả năng prompt-learning và transfer learning cao.
- **Đóng góp mới:** Kiến trúc thống nhất cho phép một mạng duy nhất thực hiện đồng thời nhiều nhiệm vụ phân tích chuỗi thời gian.
- **Hạn chế/Khoảng trống:** Chưa hỗ trợ tiếp nhận văn bản báo cáo tài chính dài hay sinh văn bản giải trình lý do bằng ngôn ngữ tự nhiên.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình xuất sắc tại NeurIPS 2024 Main Conference xây dựng mô hình Transformer chuỗi thời gian đa nhiệm thống nhất.
  - Phương pháp luận: Thiết kế một cấu trúc mạng duy nhất có khả năng chia sẻ trọng số để giải quyết đồng thời nhiều tác vụ (forecasting, classification, anomaly detection).
  - Ứng dụng cho FinSTAR: Luận cứ học thuật bảo vệ kiến trúc Shared Backbone đa nhiệm của đề tài: một mạng nơ-ron nền tảng chia sẻ hoàn toàn có thể phục vụ cả bài toán phân loại xu hướng và bài toán biểu diễn sinh văn bản.
- **Link:** https://arxiv.org/abs/2403.00131?utm_source=gemini
- **Kiểm [Đúng]:** Crossref: Advances in Neural Information Processing Systems 37, 2024, tr. 140589-140631, DOI 10.52202/079017-4463.

#### 24. PEN: Prediction-Explanation Network to Forecast Stock Price Movement with Better Explainability

- **Tác giả & năm:** Shuqi Li et al. (2023)
- **Nơi đăng:** AAAI 2023 (https://ojs.aaai.org/index.php/AAAI/article/view/25648)
- **Người đọc:** Thế Diện
- **Vấn đề:** Mô hình Deep Learning trong tài chính là "hộp đen", việc giải thích bằng heatmap attention thụ động và thiếu căn cứ thuyết phục.
- **Phương pháp:** Mô hình hóa chuỗi giá và tin tức song song; dùng một salient vector chia sẻ để căn chỉnh biểu diễn giữa dự đoán giá và trích chọn giải thích.
- **Dữ liệu:** ACL18; DJIA — Tweet/tin tức được ghép với giá cổ phiếu lịch sử. (https://github.com/Shuqi-li/PEN)
- **Kết quả chính:** Tăng độ chính xác phân loại xu hướng giá, đồng thời chọn ra các câu giải thích có tính tương quan logic cao hơn baseline.
- **Đóng góp mới:** Đưa dự đoán và giải thích vào cùng một khung tối ưu chung (Joint Alignment) thay vì xem giải thích là bước hậu kiểm.
- **Hạn chế/Khoảng trống:** Giải thích chỉ dừng ở mức trích xuất (extractive) câu có sẵn trong tin tức, chưa thể tự sinh (generative) bản giải trình tổng hợp.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tiên phong tại AAAI 2023 về mạng nơ-ron kết hợp dự báo biến động giá và giải thích lý do.
  - Phương pháp luận: Sử dụng 2 nhánh tác vụ song song, trích xuất các câu văn quan trọng trong tin tức để làm bằng chứng giải thích cho nhãn dự báo.
  - Ứng dụng cho FinSTAR: Động lực trực tiếp cho cấu trúc Multi-Task Output Heads; FinSTAR nâng cấp PEN từ việc trích xuất câu thụ động thành tự sinh bài văn giải trình hoàn chỉnh (Self-Rationalization).
- **Link:** https://ojs.aaai.org/index.php/AAAI/article/view/25648?utm_source=gemini
- **Kiểm [Đúng]:** Crossref: Proceedings of the AAAI Conference on Artificial Intelligence, 2023, tập 37, tr. 5187-5194, DOI 10.1609/aaai.v37i4.25648.

#### 25. Learning to Generate Explainable Stock Predictions using Self-Reflective Large Language Models

- **Tác giả & năm:** Kelvin J. L. Koa et al. (2024)
- **Nơi đăng:** The Web Conference (WWW 2024) (https://dblp.uni-trier.de/rec/conf/www/KoaMNC24.html)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Thiếu nhãn giải trình tài chính từ chuyên gia; LLM dễ sinh ảo giác hoặc đưa ra dự đoán thiếu căn cứ khi gặp tin tức tài chính nhiễu.
- **Phương pháp:** Khung SEP (Summarize - Explain - Predict) gồm Agent tự phản tư học từ lỗi sai quá khứ kết hợp thuật toán PPO để tối ưu lời giải thích.
- **Dữ liệu:** SEP StockNet-style 2020–2022 — Giá cổ phiếu kết hợp tweet/văn bản mạng xã hội của doanh nghiệp. (https://github.com/koa-fin/sep)
- **Kết quả chính:** Tăng đáng kể chỉ số Matthews Correlation Coefficient (MCC) và độ chính xác dự báo xu hướng so với các mô hình prompting chuẩn.
- **Đóng góp mới:** Tự động sinh dữ liệu giải thích chuẩn (self-annotation) và tối ưu hóa giải trình thông qua học tăng cường phản tư.
- **Hạn chế/Khoảng trống:** Pipeline nhiều giai đoạn cồng kềnh; dùng LLM lớn nên độ trễ cao (vài giây), chi phí lớn và không nhúng trực tiếp chuỗi số OHLCV.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình chuẩn mực tại WWW 2024 về sinh lời giải thích trong dự báo cổ phiếu bằng Self-Reflective LLM.
  - Phương pháp luận: Đề xuất framework SEP (Summarize - Explain - Predict) ép mô hình suy luận lý do trước khi ra quyết định giao dịch.
  - Ứng dụng cho FinSTAR: Reference kinh điển cho nhánh Explanation Head; chứng minh việc liên kết giải trình với dự đoán giúp tăng Sharpe Ratio; FinSTAR kế thừa tinh thần này nhưng tinh gọn trên mô hình SLM chạy on-premise.
- **Link:** https://arxiv.org/abs/2402.03659?utm_source=gemini
- **Kiểm [Đúng]:** Crossref: Proceedings of the ACM Web Conference 2024, 2024, tr. 4304-4315, DOI 10.1145/3589334.3645611.

#### 26. Distilling Step-by-Step! Outperforming Larger Language Models with Less Training Data and Smaller Model Sizes

- **Tác giả & năm:** Cheng-Yu Hsieh et al. (2023)
- **Nơi đăng:** ACL 2023
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Triển khai LLM lớn tốn kém và độ trễ cao; finetune mô hình nhỏ (SLM) chỉ với nhãn nhị phân đòi hỏi lượng dữ liệu khổng lồ nhưng độ chính xác thấp.
- **Phương pháp:** Ép mô hình nhỏ học đa nhiệm: cùng lúc tối ưu mất mát dự đoán nhãn ($\mathcal{L}_{task}$) và mất mát sinh chuỗi lý do ($\mathcal{L}_{LM}$) chưng cất từ LLM lớn.
- **Dữ liệu:** CommonsenseQA; SVAMP; e-SNLI; ANLI-R1 — Các bộ dữ liệu suy luận có rationale do LLM tạo. (https://github.com/google-research/distilling-step-by-step)
- **Kết quả chính:** Mô hình T5 770M vượt trội mô hình PaLM 540B dù chỉ dùng 80% dữ liệu, chứng minh hiệu quả vượt bậc khi học kèm lý do suy luận.
- **Đóng góp mới:** Cơ chế Multi-task Distillation kết hợp Task Loss và LM Loss giúp SLM (<1B) vượt qua các LLM khổng lồ.
- **Hạn chế/Khoảng trống:** Chỉ kiểm nghiệm trên các tác vụ NLP thuần túy, chưa mở rộng cho dữ liệu đa phương thức liên tục (chuỗi thời gian, bảng số).
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu nổi bật tại ACL 2023 về chưng cất tri thức suy luận từng bước cho mô hình ngôn ngữ nhỏ.
  - Phương pháp luận: Huấn luyện mô hình nhỏ với mục tiêu đa nhiệm: vừa dự đoán nhãn vừa sinh chuỗi lập luận (rationale), vượt trội mô hình lớn với ít dữ liệu hơn.
  - Ứng dụng cho FinSTAR: Cơ sở lý luận bảo vệ phương án sử dụng mô hình SLM 1.5B/3B với hàm mất mát đa nhiệm (Multi-task Loss), chứng minh mô hình nhỏ vẫn đạt năng lực giải trình sắc bén.
- **Link:** https://arxiv.org/abs/2305.02301?utm_source=gemini
- **Kiểm [Đúng]:** Crossref: Findings of the Association for Computational Linguistics: ACL 2023, 2023, tr. 8003-8017, DOI 10.18653/v1/2023.findings-acl.507. Nơi đăng đúng là **Findings of** ACL 2023, sheet chỉ ghi ACL 2023.

#### 27. On Measuring Faithfulness or Self-consistency of Natural Language Explanations

- **Tác giả & năm:** Letitia Parcalabescu et al. (2024)
- **Nơi đăng:** ACL 2024 (https://aclanthology.org/2024.acl-long.329/)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Mô hình ngôn ngữ thường sinh giải thích nghe thuyết phục nhưng thực chất mâu thuẫn với quyết định dự đoán nội tại (nói một đằng làm một nẻo).
- **Phương pháp:** Xây dựng khung đo lường tính tự nhất quán (Self-consistency) thông qua mô hình NLI kiểm tra quan hệ suy diễn logic (Entailment/Contradiction).
- **Dữ liệu:** e-SNLI; ComVE; BBH — Bộ dữ liệu dùng để đánh giá tính nhất quán/faithfulness của lời giải thích. (https://github.com/Heidelberg-NLP/CC-SHAP)
- **Kết quả chính:** Định lượng được mức độ mâu thuẫn logic phổ biến giữa dự đoán và giải trình trên 11 họ LLM; đề xuất tiêu chuẩn đo CC-SHAP.
- **Đóng góp mới:** Hình thức hóa tiêu chuẩn toán học và quy trình kiểm thử tự động tính nhất quán logic giữa nhãn phân loại và lời giải trình.
- **Hạn chế/Khoảng trống:** Chỉ dừng lại ở vai trò thước đo đánh giá hậu kiểm (evaluation benchmark), chưa đưa vào làm hàm phạt gradient khi huấn luyện.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại ACL 2024 phân tích bản chất và phương pháp đo lường tính trung thực và tự nhất quán của văn bản giải thích.
  - Phương pháp luận: Thiết lập các tiêu chuẩn kiểm thử NLI để đánh giá liệu lời giải thích có mâu thuẫn với nhãn dự đoán của mô hình hay không.
  - Ứng dụng cho FinSTAR: Điểm tựa toán học để xây dựng hàm mất mát Calibrated Consistency Loss: biến tiêu chuẩn kiểm định NLI thụ động thành hàm phạt gradient trực tiếp trong quá trình huấn luyện.
- **Link:** https://arxiv.org/abs/2311.07466?utm_source=gemini
- **Kiểm [Đúng]:** Crossref: Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2024, tr. 6048-6089, DOI 10.18653/v1/2024.acl-long.329. Chỉ có 2 tác giả (Parcalabescu, Frank); sheet ghi "et al.".

#### 28. PIXIU: A Comprehensive Benchmark, Instruction Dataset and Large Language Model for Finance (FinMA)

- **Tác giả & năm:** Qianqian Xie, Weiguang Han, Xiao Zhang, Yanzhao Lai, Min Peng, Alejandro Lopez-Lira, Jimin Huang (2023)
- **Nơi đăng:** NeurIPS 2023 (Datasets and Benchmarks Track) (https://proceedings.neurips.cc/paper_files/paper/2023/hash/6a386d703b50f1cf1f61ab02a15967bb-Abstract.html)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Thiếu bộ chuẩn đánh giá mở kết hợp toàn diện giữa hiểu ngôn ngữ tài chính và dự báo biến động thị trường chứng khoán.
- **Phương pháp:** Phát triển FinMA (finetuned từ LLaMA trên 136K mẫu chỉ dẫn) và bộ benchmark FinBen gồm 8 tác vụ tài chính trọng yếu.
- **Dữ liệu:** FIT/FLARE — Tập hợp FPB, FiQA-SA, Headline, NER, FinQA, ConvFinQA, BigData22, ACL18 và CIKM18. (https://github.com/The-FinAI/PIXIU)
- **Kết quả chính:** Vượt trội các mô hình tài chính đóng ở tác vụ NLP; chỉ ra LLM thuần text gặp hạn chế lớn khi dự báo số học nếu không có cấu trúc chuyên biệt.
- **Đóng góp mới:** Bộ benchmark mã nguồn mở đa nhiệm chuẩn hóa đầu tiên kết hợp cả phân tích định tính và phân loại định lượng thị trường.
- **Hạn chế/Khoảng trống:** Vẫn xử lý dữ liệu giá bằng cách biến số thành chuỗi ký tự text, làm mất tính liên tục và hình thái biến động của sóng giá.
- **Ghi chú & Ứng dụng:**
  - Định vị: Bộ benchmark toàn diện và mô hình FinMA công bố tại NeurIPS 2023 Datasets & Benchmarks Track.
  - Phương pháp luận: Giới thiệu benchmark đa tác vụ FinBen và tập dữ liệu 136K mẫu instruction tuning bao quát toàn diện thị trường tài chính.
  - Ứng dụng cho FinSTAR: Dùng làm nguồn tham khảo benchmark chuẩn mực; cung cấp bằng chứng thực nghiệm cho thấy LLM thuần text gặp hạn chế lớn khi không có biểu diễn số học chuỗi thời gian chuyên biệt.
- **Link:** https://arxiv.org/abs/2306.05443?utm_source=gemini
- **Kiểm [Đúng]:** Crossref: Advances in Neural Information Processing Systems 36, 2023, tr. 33469-33484, DOI 10.52202/075280-1454. Tên trên arXiv 2306.05443 khác tên NeurIPS: *PIXIU: A Large Language Model, Instruction Data and Evaluation Benchmark for Finance*.

#### 29. FinGPT: Open-Source Financial Large Language Models

- **Tác giả & năm:** Hongyang Yang et al. (2023)
- **Nơi đăng:** FinLLM Workshop @ IJCAI 2023
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Các mô hình độc quyền (BloombergGPT) tốn hàng triệu USD, độ trễ lớn và vi phạm quy định bảo mật dữ liệu nhạy cảm của tổ chức tài chính.
- **Phương pháp:** Xây dựng khung FinGPT mã nguồn mở 5 tầng; áp dụng kỹ thuật tinh chỉnh tham số hiệu quả QLoRA 4-bit và LoRA trên phần cứng phổ thông.
- **Dữ liệu:** FinGPT — Tập instruction tài chính gồm sentiment-train, FinRED, Headline, NER, FiQA-QA và FinEval. (https://github.com/AI4Finance-Foundation/FinGPT)
- **Kết quả chính:** Đạt hiệu năng tương đương các mô hình độc quyền với kinh phí huấn luyện dưới 300 USD, vận hành an toàn trên máy chủ nội bộ.
- **Đóng góp mới:** Quy trình finetune QLoRA gọn nhẹ mở đường cho việc ứng dụng FinLLM/SLM on-premise chi phí thấp và bảo mật cao.
- **Hạn chế/Khoảng trống:** Chủ yếu xử lý phân tích tâm lý văn bản tin tức/tweet, chưa tích hợp dữ liệu lai đa phương thức (giá OHLCV + điểm ESG).
- **Ghi chú & Ứng dụng:**
  - Định vị: Bài báo tại FinLLM Workshop thuộc IJCAI 2023 giới thiệu framework mã nguồn mở cho LLM tài chính.
  - Phương pháp luận: Tinh chỉnh mô hình ngôn ngữ bằng LoRA trên các nguồn dữ liệu tin tức và mạng xã hội tài chính mở.
  - Ứng dụng cho FinSTAR: Cung cấp giải pháp kỹ thuật cho bài toán triển khai on-premise; làm cơ sở chứng minh tính khả thi khi fine-tune Qwen2.5 qua QLoRA 4-bit trên GPU 8GB VRAM phổ thông.
- **Link:** https://arxiv.org/abs/2306.06031?utm_source=gemini
- **Kiểm [Chưa kiểm hết]:** Crossref: , 2023, DOI 10.2139/ssrn.4489826. arXiv 2306.06031: Hongyang Yang, Xiao-Yang Liu, Christina Dan Wang. Bản SSRN DOI 10.2139/ssrn.4489826. Nơi đăng FinLLM Workshop @ IJCAI 2023 chưa kiểm.

#### 30. multivariateGPT: a decoder-only transformer for multivariate categorical and numeric data

- **Tác giả & năm:** Andrew J. Loza, Jun Yup Kim, Shangzheng Song, Dennis L. Shung (2025)
- **Nơi đăng:** arXiv (arXiv:2505.21680)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Dữ liệu thực tế thường là dạng hỗn hợp phức tạp giữa biến phân loại và biến số liên tục, được ghi nhận không đồng đều theo thời gian (irregularly sampled). Các mô hình rời rạc hóa thô sơ (binning/tokenization) làm mất đi độ chính xác số học; trong khi các mô hình liên tục (như Neural ODEs) xử lý kém biến phân loại và bỏ qua thông tin quan trọng từ khoảng cách thời gian giữa các lần đo.
- **Phương pháp:** Đề xuất kiến trúc Decoder-Only Transformer thống nhất (multivariateGPT) cho dữ liệu chuỗi đa biến hỗn hợp. Sử dụng cơ chế embedding lai (rời rạc cho nhãn/token, chiếu tuyến tính liên tục cho biến số) và hàm mất mát Joint Likelihood để dự đoán đồng thời xác suất phân loại, phân phối giá trị số liên tục và khoảng thời gian chờ (inter-arrival time).
- **Dữ liệu:** Synthetic Systems; eICU-Sepsis; MIMIC-IV-ECG; PhysioNet ICU — Chuỗi đa biến hỗn hợp gồm biến số và biến phân loại. (https://arxiv.org/abs/2505.21680)
- **Kết quả chính:** Vượt trội các mô hình SOTA trên chuỗi thời gian không đều (giảm 40-60% MSE so với TFM-ODE trên eICU và MIMIC-IV); duy trì khả năng tổng quát hóa cao, không bị tích lũy sai số trôi dạt (drift) như các mô hình rời rạc hóa truyền thống, đồng thời hiệu chuẩn độ bất định (uncertainty calibration) rất chuẩn xác.
- **Đóng góp mới:** Mở rộng thành công nguyên lý next-token prediction của Transformer Decoder-Only sang bài toán ước lượng phân phối đồng thời giữa biến rời rạc và biến liên tục, loại bỏ hoàn toàn nhu cầu rời rạc hóa thủ công.
- **Hạn chế/Khoảng trống:** Giả định phân phối Gaussian chưa tối ưu cho dữ liệu phân phối đuôi dày (heavy-tailed) hoặc dạng đếm; chưa tích hợp dữ liệu văn bản phi cấu trúc dài (như MD&A) và chưa có cơ chế sinh giải trình bằng ngôn ngữ tự nhiên.
- **Ghi chú & Ứng dụng:**
  - Định vị: Bản preprint chứng minh kiến trúc Decoder-Only xử lý mượt mà dữ liệu chuỗi số đa biến hỗn hợp.
  - Phương pháp luận: Kết hợp embedding rời rạc và chiếu tuyến tính liên tục, tối ưu hàm Joint Likelihood để mô hình hóa chuỗi không đều đặn theo thời gian.
  - Ứng dụng cho FinSTAR: Bảo vệ kiến trúc Decoder-Only và chuỗi đầu vào thống nhất H_0; cung cấp giải pháp cho bài toán đa tần suất (giá hàng ngày, BCTC hàng quý, ESG hàng năm).
- **Link:** https://arxiv.org/pdf/2505.21680
- **Kiểm [Thiếu/sai một phần]:** **Thiếu tác giả, không ghi "et al.".** arXiv 2505.21680 có 7 tác giả: Andrew J. Loza, Jun Yup Kim, Shangzheng Song, Yihang Liu, Joseph J. Y. Sung, R Andrew Taylor, Dennis L. Shung. Preprint.

#### 31. AlphaFin: Benchmarking Financial Analysis with Large Language Models

- **Tác giả & năm:** Tong Wu, Yu-Jie Yuan, Ling-Xiao Zhang, Jie Yang, Yan-Pei Cao, Ling-Qi Yan, Lin Gao (2024)
- **Nơi đăng:** LREC-COLING 2024 (https://aclanthology.org/2024.lrec-main.69/)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Báo cáo tài chính và tin tức thường rất dài, chứa nhiều thuật ngữ chuyên môn. Các mô hình cũ (như FinBERT) chỉ có thể đánh giá cảm xúc (tích cực/tiêu cực) một cách nông cạn, không thể suy luận logic từ các sự kiện để đưa ra quyết định đầu tư thực tế.
- **Phương pháp:** Giới thiệu bộ dữ liệu AlphaFin kết hợp tin tức, báo cáo nghiên cứu và giá cổ phiếu. Áp dụng kỹ thuật Financial Chain-of-Thought (FinCoT) - ép mô hình ngôn ngữ đọc văn bản tài chính và suy luận từng bước một (như chuyên gia con người) trước khi đưa ra dự đoán xu hướng.
- **Dữ liệu:** AlphaFin — Research 42K, StockQA 21K, Fin.News 79K, Fin.Reports 120K và Report-CoT 200. (https://github.com/AlphaFin-proj/AlphaFin)
- **Kết quả chính:** Cải thiện rõ rệt độ chính xác khi dự báo biến động giá cổ phiếu. Các bước lập luận sinh ra (reasoning steps) có chất lượng cao, giúp chiến lược giao dịch đạt tỷ suất sinh lời vượt trội so với chỉ dùng LLM thông thường.
- **Đóng góp mới:** Tiên phong đưa phương pháp "Chuỗi suy luận tài chính" (FinCoT) vào xử lý văn bản, giúp mô hình không chỉ đoán hướng đi của giá mà còn tự động sinh ra các bài phân tích đầu tư logic từ báo cáo dài.
- **Hạn chế/Khoảng trống:** Thiếu hoàn toàn chiều dữ liệu phát triển bền vững (ESG). Đòi hỏi mô hình kích thước lớn (LLM 7B trở lên) để thực hiện suy luận FinCoT, gây khó khăn lớn về VRAM và chi phí nếu muốn chạy nội bộ (on-premise).
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại LREC-COLING 2024 xây dựng benchmark phân tích tài chính chuyên sâu với chuỗi suy luận FinCoT.
  - Phương pháp luận: Kết hợp dữ liệu nghiên cứu cổ phiếu truyền thống với chuỗi tư duy (Chain-of-Thought) để nâng cao chất lượng phân tích đầu tư.
  - Ứng dụng cho FinSTAR: Khẳng định giá trị của cơ chế giải trình: khi ép mô hình viết ra căn cứ tài chính, chất lượng dự đoán định lượng được cải thiện rõ rệt; hỗ trợ thiết kế prompt chuẩn cho Explanation Head.
- **Link:** https://arxiv.org/pdf/2403.12582
- **Kiểm [SAI]:** **Sai tên bài và tác giả.** arXiv 2403.12582: *AlphaFin: Benchmarking Financial Analysis with Retrieval-Augmented Stock-Chain Framework*; Xiang Li, Zhenyu Li, Chen Shi, Yong Xu, Qing Du, Mingkui Tan, Jun Huang, Wei Lin. Nơi đăng LREC-COLING 2024 chưa kiểm.

#### 32. Stockformer: A Price–Volume Factor Stock Selection Model Based on Wavelet Transform and Multi-Task Self-Attention

- **Tác giả & năm:** Bohan Ma, Yushan Xue, Yuan Lu, Jing Chen (2024)
- **Nơi đăng:** Expert Systems with Applications (ESWA 2024)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Dữ liệu tài chính có tỷ lệ tín hiệu trên nhiễu (SNR) cực thấp, quan hệ phi tuyến phức tạp và dễ bị nhiễu bởi các cú sốc ngắn hạn; các mô hình hiện tại thường bỏ qua việc bóc tách xu hướng dài hạn với biến động tức thời và thiếu mô hình hóa tương quan chéo giữa các cổ phiếu.
- **Phương pháp:** Sử dụng Biến đổi Wavelet rời rạc (DWT) để tách chuỗi lợi suất thành thành phần tần số thấp (xu hướng cơ bản) và tần số cao (nhiễu ngắn hạn). Kết hợp Dual-Frequency Spatiotemporal Encoder, Graph Embedding (Struc2Vec) và Multi-Task Self-Attention để dự báo đồng thời tỷ suất lợi nhuận (regression) và xu hướng tăng/giảm (classification).
- **Dữ liệu:** Stock_CN_2018-03-01_2024-03-01 — Cổ phiếu Trung Quốc với 360 yếu tố giá-khối lượng và nhãn lợi suất/xu hướng. (https://github.com/Eric991005/Multitask-Stockformer)
- **Kết quả chính:** Đạt độ chính xác dự báo chiều biến động (directional accuracy) 57.46%, vượt trội hàng loạt baseline mạnh (LightGBM, ALSTM, TCN, GAT). Backtesting chiến lược TopK-Dropout duy trì Sharpe Ratio cao và Maximum Drawdown thấp qua cả 3 chu kỳ thị trường.
- **Đóng góp mới:** Kết hợp biến đổi xử lý tín hiệu (Wavelet) với mạng Multi-Task Self-Attention và đồ thị không gian-thời gian, dùng cơ chế giám sát đa nhiệm (Multi-Supervision) trên các thành phần tần số khác nhau để học biểu diễn bền vững.
- **Hạn chế/Khoảng trống:** Phụ thuộc tham số thủ công của biến đổi Wavelet (chu kỳ, cấp độ phân tách); chỉ tập trung vào 360 chỉ số giá-khối lượng thuần túy, hoàn toàn bỏ qua dữ liệu văn bản tài chính phi cấu trúc (MD&A) và dữ liệu ESG định lượng.
- **Ghi chú & Ứng dụng:**
  - Định vị: Bài báo tạp chí SCIE Q1 (Expert Systems with Applications 2024) về chọn lọc cổ phiếu bằng học đa nhiệm.
  - Phương pháp luận: Dùng biến đổi Wavelet bóc tách xu hướng dài hạn và biến động ngắn hạn, kết hợp Multi-Task Self-Attention dự báo đồng thời lợi nhuận và xu hướng.
  - Ứng dụng cho FinSTAR: Chứng minh học đa nhiệm giúp không gian ẩn lọc nhiễu tốt hơn đơn nhiệm; cung cấp căn cứ chia kịch bản thị trường (Uptrend, Downtrend, Sideways) để backtesting đánh giá độ vững vàng.
- **Link:** https://arxiv.org/pdf/2407.03780
- **Kiểm [SAI]:** **Sai năm và link.** Crossref: Expert Systems with Applications **273**, 126803 (**2025**), DOI 10.1016/j.eswa.2025.126803; bản SSRN 2024 DOI 10.2139/ssrn.4876398. Tên đầy đủ kết thúc bằng "...Self-Attention Networks". Link arXiv 2407.03780 trong sheet là **một bài toán học không liên quan**; arXiv đúng là 2401.06139.

#### 33. RiskAwareTNet: A Multi-Task Deep Learning Framework for Stock Price Prediction and Risk Assessment

- **Tác giả & năm:** Afsana Alam Nova, Mir Nafiul Nagib, Rahat Pervez, Jannatul Maua, Mumtahina Ahmed, M. F. Mridha (2025)
- **Nơi đăng:** IEEE ECCE 2025 (IEEE Xplore) (https://www.researchgate.net/publication/392212152_RiskAwareTNet_A_Multi-Task_Deep_Learning_Framework_for_Stock_Price_Prediction_and_Risk_Assessment)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Dữ liệu tài chính biến động cao và phi tuyến tính. Phần lớn các nghiên cứu chỉ tập trung dự báo đơn lẻ biến động giá mà bỏ qua việc đồng thời ước lượng các chỉ số rủi ro danh mục (volatility, downside risk), dẫn đến rủi ro sụt giảm tài sản lớn trong thực tế.
- **Phương pháp:** Đề xuất kiến trúc học đa nhiệm kết hợp BiLSTM và Transformer Encoders (RiskAwareTNet). Thiết kế các đầu ra song song để vừa dự báo giá cổ phiếu vừa lượng hóa mức độ rủi ro thị trường từ chuỗi thời gian dài hạn (2008-2024).
- **Dữ liệu:** MA–V Historical Stock Dataset — Dữ liệu lịch sử cổ phiếu Mastercard và Visa giai đoạn 2008–2024. (https://doi.org/10.1109/ECCE64574.2025.11013888)
- **Kết quả chính:** Cải thiện 12.3% độ chính xác dự báo tổng thể so với ARIMA và XGBoost; đạt MAPE 1.95% và RMSE 4.50 trên tác vụ dự báo giá, đồng thời đạt Explained Variance Score (EVS) 0.95 trên tác vụ định lượng rủi ro.
- **Đóng góp mới:** Thiết kế luồng học song song hợp nhất BiLSTM + Transformer Encoders cho phép tương hỗ thông tin giữa bài toán dự báo chiều chuyển động và bài toán quản trị rủi ro danh mục đầu tư.
- **Hạn chế/Khoảng trống:** Kiến trúc kết hợp cồng kềnh, độ trễ suy luận còn cao; chỉ kiểm nghiệm trên chuỗi số giá của 2 cổ phiếu, chưa tích hợp ngữ nghĩa từ báo cáo tài chính hoặc các chỉ số ESG.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công bố tại IEEE ECCE 2025 về Deep Learning đa nhiệm kết hợp dự báo giá và định lượng rủi ro.
  - Phương pháp luận: Thiết kế các luồng học song song trên nền Transformer Encoders để vừa ước lượng giá vừa kiểm soát rủi ro danh mục.
  - Ứng dụng cho FinSTAR: Khẳng định giá trị của cơ chế Multi-Task trong Deep Learning tài chính; củng cố thiết kế đánh giá đa chiều cho mô hình (vừa đo Accuracy/F1, vừa đo độ tin cậy và chất lượng lý giải).
- **Link:** https://ieeexplore.ieee.org/document/10904260/
- **Kiểm [Đúng]:** Crossref: 2025 International Conference on Electrical, Computer and Communication Engineering (ECCE), 2025, tr. 1-6, DOI 10.1109/ecce64574.2025.11013888. DOI khớp với link trong sheet Dataset Information. Link cột L (ieeexplore 10904260) khác DOI này, chưa kiểm.

#### 34. NumHTML: Numeric-Oriented Hierarchical Transformer Model for Multi-task Financial Forecasting

- **Tác giả & năm:** Linyi Yang, Jiazheng Li, Ruihai Dong, Yue Zhang, Barry Smyth (2022)
- **Nơi đăng:** AAAI 2022 (https://ojs.aaai.org/index.php/AAAI/article/view/21414)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Các mô hình NLP truyền thống khi đọc văn bản tài chính thường coi các con số (doanh thu, tỷ lệ phần trăm, chỉ số nợ) như các token từ ngữ thông thường, làm mất đi hoàn toàn bản chất độ lớn toán học, thứ tự và đơn vị của số liệu.
- **Phương pháp:** Xây dựng Transformer phân cấp định hướng số học (NumHTML). Áp dụng cơ chế tiền huấn luyện thích ứng nhận biết loại số (tiền tệ, thời gian, phần trăm) và so sánh độ lớn tương đối; kết hợp tối ưu đa nhiệm Pareto Multi-Task Learning giữa dự báo lợi nhuận và biến động rủi ro.
- **Dữ liệu:** Earnings Conference Calls + Yahoo Finance — 576 earnings calls/88.829 câu được căn chỉnh với dữ liệu giá. (https://ojs.aaai.org/index.php/AAAI/article/view/21414)
- **Kết quả chính:** Vượt trội các mô hình SOTA trên dữ liệu hội nghị công bố kết quả kinh doanh (Earnings Calls), đạt MCC và F1 cao nhất; chiến lược giao dịch mô phỏng đạt tỷ suất lợi nhuận và Sharpe Ratio vượt trội so với các mô hình NLP đối chứng.
- **Đóng góp mới:** Cơ chế mã hóa số học phân cấp và pre-training nhận biết số chuyên biệt cho văn bản tài chính; ứng dụng Pareto MTL để cân bằng tối ưu giữa các hàm mất mát không đồng nhất.
- **Hạn chế/Khoảng trống:** Chưa kết hợp chuỗi thời gian giá OHLCV liên tục dài hạn (chỉ nhận text/audio hội nghị) và chưa có khả năng sinh văn bản tự giải trình lý do (Self-Rationalization).
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại AAAI 2022 giải quyết bài toán hiểu bản chất số học trong văn bản tài chính.
  - Phương pháp luận: Xây dựng Transformer phân cấp nhận biết bản chất số (tiền tệ, tỷ lệ, thứ tự) và tối ưu đa nhiệm Pareto MTL trên các báo cáo Earnings Calls.
  - Ứng dụng cho FinSTAR: Cơ sở cho việc mã hóa số liên tục (Continuous Feature Embedding) trong BCTC và ESG, khẳng định không được coi số liệu tài chính như token từ vựng thông thường.
- **Link:** https://arxiv.org/pdf/2201.01770
- **Kiểm [Đúng]:** Crossref: Proceedings of the AAAI Conference on Artificial Intelligence, 2022, tập 36, tr. 11604-11612, DOI 10.1609/aaai.v36i10.21414.

#### 35. FinTral: A Family of GPT-4 Level Multimodal Financial Large Language Models

- **Tác giả & năm:** Gagan Bhatia, El Moatez Billah Nagoudi, Hasan Cavusoglu, Muhammad Abdul-Mageed (2024)
- **Nơi đăng:** ACL 2024
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Các mô hình tài chính hiện nay phân mảnh: mô hình chỉ đọc văn bản thì mù số liệu chuỗi thời gian, mô hình chuỗi thời gian thì không hiểu tin tức vĩ mô và biểu đồ. Thiếu một mô hình đa phương thức mã nguồn mở đạt năng lực phân tích tài chính cấp độ GPT-4.
- **Phương pháp:** Xây dựng họ mô hình FinTral trên nền tảng Mistral-7B, tích hợp biểu diễn đa phương thức (văn bản, bảng biểu, chuỗi thời gian số học và biểu đồ). Sử dụng tập dữ liệu chuyên biệt FinSet, huấn luyện qua Domain-specific Pretraining, Instruction Tuning và Direct Preference Optimization (DPO).
- **Dữ liệu:** FinSet/FinTral — Hỗn hợp dữ liệu văn bản, instruction, ảnh-biểu đồ và 25 benchmark đánh giá tài chính. (https://aclanthology.org/2024.findings-acl.774/)
- **Kết quả chính:** Vượt trội GPT-3.5 trên toàn bộ 9 tác vụ tài chính chuẩn (25 tập dữ liệu) và vượt GPT-4 trên 5/9 tác vụ phân tích tài chính; giảm thiểu đáng kể hiện tượng ảo giác (hallucination) trong suy luận tài chính.
- **Đóng góp mới:** Hệ thống mô hình đa phương thức tài chính đầu tiên tích hợp sâu văn bản, bảng số liệu và biểu đồ vào không gian biểu diễn thống nhất thông qua căn chỉnh DPO/RLAIF.
- **Hạn chế/Khoảng trống:** Mô hình 7B tham số đòi hỏi tài nguyên tính toán lớn (GPU V100/A100), khó chạy suy luận thời gian thực on-premise; chưa tối ưu hàm mất mát nhất quán giữa quyết định đầu tư và câu văn sinh ra.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại ACL 2024 xây dựng họ mô hình tài chính đa phương thức cấp độ GPT-4.
  - Phương pháp luận: Tích hợp văn bản, bảng số liệu và biểu đồ vào không gian biểu diễn chung trên nền Mistral-7B, căn chỉnh qua DPO.
  - Ứng dụng cho FinSTAR: Minh chứng tính khả thi của Multimodal Financial AI; FinSTAR kế thừa tinh thần này nhưng tối ưu trên Small Language Model (Qwen2.5-1.5B/3B) để đáp ứng yêu cầu on-premise bảo mật và độ trễ thấp.
- **Link:** https://arxiv.org/pdf/2402.10986
- **Kiểm [Đúng]:** Crossref: Findings of the Association for Computational Linguistics ACL 2024, 2024, tr. 13064-13087, DOI 10.18653/v1/2024.findings-acl.774. Nơi đăng đúng là **Findings of** ACL 2024, sheet chỉ ghi ACL 2024.

#### 36. Stock Movement Prediction with Multimodal Stable Fusion via Gated Cross-Attention Mechanism

- **Tác giả & năm:** Chang Zong, Hang Zhou (2025)
- **Nơi đăng:** Complex & Intelligent Systems, 2025 (Springer Nature)
- **Người đọc:** Minh Tuấn
- **Vấn đề:** Trong dự đoán biến động cổ phiếu đa phương thức, dữ liệu văn bản và dữ liệu chuỗi giá thường có mức độ thưa thớt (sparsity) và xung đột ngữ nghĩa (semantic conflict) khác nhau, khiến quá trình hợp nhất (fusion) truyền thống dễ bị mất ổn định và khuếch đại nhiễu.
- **Phương pháp:** Đề xuất framework MSGCA (Multimodal Stable Fusion with Gated Cross-Attention). Sử dụng mô-đun mã hóa 3 phương thức (chuỗi chỉ báo kỹ thuật, tài liệu tin tức động và đồ thị quan hệ), kết hợp cơ chế chú ý chéo có cổng (Gated Cross-Attention) để các đặc trưng nhất quán dẫn dắt quá trình biểu diễn.
- **Dữ liệu:** BigData22; ACL18; CIKM18; InnoStock — Giá, tweet/tin tức và đồ thị quan hệ ngành. (https://github.com/changzong/MSGCA)
- **Kết quả chính:** Đạt độ chính xác và chỉ số Matthews Correlation Coefficient (MCC) vượt trội so với các mô hình SOTA trên nhiều tập dữ liệu tài chính benchmark; duy trì độ ổn định cao ngay cả khi dữ liệu tin tức bị thiếu hoặc nhiễu.
- **Đóng góp mới:** Thiết kế cơ chế Gated Cross-Attention nhằm cân bằng động và triệt tiêu xung đột ngữ nghĩa giữa các luồng thông tin không đồng nhất trước khi đưa vào bộ phân loại.
- **Hạn chế/Khoảng trống:** Mô hình chỉ dự báo nhãn tăng/giảm đơn thuần, hoàn toàn thiếu khả năng sinh lời giải thích (self-rationalization); chưa tích hợp dữ liệu phát triển bền vững ESG.
- **Ghi chú & Ứng dụng:**
  - Định vị: Bài báo tạp chí SCIE Q1 (Springer Nature, 2025) về hợp nhất đa phương thức bền vững cho dự báo cổ phiếu.
  - Phương pháp luận: Đề xuất framework MSGCA dùng Gated Cross-Attention để điều phối và triệt tiêu xung đột ngữ nghĩa giữa chỉ báo kỹ thuật, tin tức và đồ thị quan hệ.
  - Ứng dụng cho FinSTAR: Hỗ trợ thiết kế kiểm soát xung đột tín hiệu đa phương thức; minh chứng tính hiệu quả khi kết hợp nhiều nguồn dữ liệu không đồng nhất vào mô hình Transformer.
- **Link:** https://link.springer.com/article/10.1007/s40747-025-02023-3
- **Kiểm [Thiếu/sai một phần]:** Crossref: Complex & Intelligent Systems, 2025, tập 11, DOI 10.1007/s40747-025-02023-3. **Thiếu 2 tác giả, không ghi "et al.".** Crossref: Chang Zong, Jian Wan, Lucia Cascone, Hang Zhou.

#### 37. ESGLens: An LLM-Based RAG Framework for Interactive ESG Report Analysis and Score Prediction

- **Tác giả & năm:** Tsung-Yu Yang, Meng-Chi Chen (2026)
- **Nơi đăng:** arXiv (arXiv:2604.19779)
- **Người đọc:** Phương Nam
- **Vấn đề:** Báo cáo ESG doanh nghiệp có cấu trúc phi chuẩn hóa nghiêm trọng, kết hợp phức tạp giữa văn bản, bảng số liệu và đồ thị. Các chuyên gia gặp khó khăn trong việc trích xuất thông tin khách quan và lượng hóa chính xác điểm số ESG theo các tiêu chuẩn quốc tế (GRI/SASB).
- **Phương pháp:** Xây dựng framework ESGLens dựa trên RAG kết hợp LLM để bóc tách có cấu trúc báo cáo ESG theo chuẩn GRI. Sử dụng không gian nhúng của LLM kết hợp mô hình hồi quy (Regression) để dự đoán điểm số ESG doanh nghiệp, đối sánh trực tiếp với điểm tham chiếu từ London Stock Exchange Group (LSEG).
- **Dữ liệu:** ESGLens ESG-2022 + LSEG Scores — Khoảng 300 báo cáo bền vững của doanh nghiệp QQQ/S&P500/Russell1000 kèm điểm ESG. (https://arxiv.org/abs/2604.19779)
- **Kết quả chính:** Thử nghiệm trên hơn 300 báo cáo ESG thuộc S&P 500 và Russell 1000 cho thấy khả năng trích xuất chính xác cao, truy nguyên nguồn gốc minh bạch và dự báo điểm số ESG bám sát định giá chuẩn của LSEG.
- **Đóng góp mới:** Framework đầu tiên tích hợp RAG với chuẩn báo cáo GRI và mô hình hồi quy để chuyển hóa văn bản ESG phức tạp thành điểm số định lượng khách quan có thể diễn giải được.
- **Hạn chế/Khoảng trống:** Mới dừng lại ở việc chấm điểm và phân tích báo cáo ESG tĩnh, chưa đưa vector đặc trưng ESG này vào mô hình động dự báo giá hoặc xu hướng cổ phiếu trên thị trường.
- **Ghi chú & Ứng dụng:**
  - Định vị: Bản preprint mới ứng dụng LLM và RAG để phân tích báo cáo phát triển bền vững và dự đoán điểm ESG.
  - Phương pháp luận: Bóc tách thông tin ESG phi cấu trúc từ báo cáo thường niên và định lượng hóa thành các chỉ số theo chuẩn mực bền vững.
  - Ứng dụng cho FinSTAR: Bằng chứng cho thấy dữ liệu ESG có thể chuyển đổi thành vector đặc trưng để đưa vào Transformer; khẳng định việc tích hợp ESG giúp nắm bắt rủi ro phi tài chính dài hạn của doanh nghiệp.
- **Link:** https://arxiv.org/pdf/2604.19779
- **Kiểm [Preprint]:** arXiv 2604.19779: tên và tác giả khớp. Crossref không có; chỉ là preprint.

#### 38. MASTER: Market-Guided Stock Transformer for Stock Price Forecasting

- **Tác giả & năm:** Tong Li, Zhaoyang Liu, Yanyan Shen, Xue Wang, Haokun Chen, Sen Huang (2024)
- **Nơi đăng:** AAAI 2024 (https://ojs.aaai.org/index.php/AAAI/article/view/27767)
- **Người đọc:** Phương Nam
- **Vấn đề:** Các mô hình Transformer cho chuỗi thời gian chứng khoán thường chỉ xét tương quan nội tại trong cùng một thời điểm, bỏ qua tương quan chéo thời gian (cross-time correlation) và áp dụng các đặc trưng tĩnh mà không nhận biết sự biến thiên theo chu kỳ vĩ mô của toàn thị trường.
- **Phương pháp:** Đề xuất kiến trúc MASTER (Market-Guided Stock Transformer). Mô hình hóa đồng thời tương quan tức thời và tương quan lệch thời gian giữa các cổ phiếu; sử dụng thông tin vĩ mô thị trường để dẫn hướng việc lựa chọn đặc trưng động (Market-Guided Feature Selection); luân phiên tổng hợp thông tin nội bộ (intra-stock) và liên cổ phiếu (inter-stock).
- **Dữ liệu:** CSI300 + CSI800 — 158 yếu tố cổ phiếu, 63 đặc trưng thị trường và nhãn lợi suất từ Qlib. (https://github.com/SJTU-DMTai/MASTER)
- **Kết quả chính:** Đạt hiệu năng dự báo vượt bậc trên thị trường chứng khoán Trung Quốc và Mỹ (CSI 300, CSI 800, S&P 500) trên các chỉ số IC (Information Coefficient), Rank IC và tỷ suất lợi nhuận vượt trội sau khi trừ chi phí giao dịch.
- **Đóng góp mới:** Cơ chế chọn lọc đặc trưng có sự dẫn hướng của thị trường (Market-guided) và khả năng bắt trọn tương quan chéo thời gian mà các kiến trúc Transformer truyền thống bỏ qua.
- **Hạn chế/Khoảng trống:** Mô hình tập trung vào hàng trăm alpha factors số học, không khai thác văn bản định tính (BCTC/Tin tức) và không cung cấp giải thích bằng ngôn ngữ tự nhiên.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại AAAI 2024 về Transformer dự báo cổ phiếu có sự dẫn dắt của bối cảnh thị trường.
  - Phương pháp luận: Mô hình hóa mối tương quan động giữa cổ phiếu riêng lẻ và xu hướng toàn thị trường qua cơ chế Market-Guided Attention.
  - Ứng dụng cho FinSTAR: Tối ưu hóa việc bổ sung chỉ số thị trường (VN-Index return) vào chuỗi đặc trưng; hỗ trợ thiết kế các chế độ thị trường phục vụ backtesting sâu.
- **Link:** https://arxiv.org/pdf/2312.15235
- **Kiểm [Đúng]:** Crossref: Proceedings of the AAAI Conference on Artificial Intelligence, 2024, tập 38, tr. 162-170, DOI 10.1609/aaai.v38i1.27767.

#### 39. Quantifying Semantic Shift in Financial NLP: Robust Metrics for Market Prediction Stability

- **Tác giả & năm:** Zhongtian Sun, Chenghao Xiao, Anoushka Harit, Jongmin Yu (2025)
- **Nơi đăng:** ACM ICAIF 2025 (https://kar.kent.ac.uk/112604/)
- **Người đọc:** Phương Nam
- **Vấn đề:** Các mô hình NLP tài chính dễ bị suy giảm nghiêm trọng độ chính xác khi thị trường chuyển pha (semantic shift và causal drift) qua các chu kỳ kinh tế; nguy hiểm hơn, các mô hình sinh văn bản thường thiếu tính nhất quán logic giữa lập luận sinh ra và quyết định dự báo thực tế.
- **Phương pháp:** Đề xuất bộ khung đánh giá độ bền vững mô hình gồm 4 chỉ số, trong đó trọng tâm là NLICS (NLI-based Logical Consistency Score): sử dụng mô hình Suy luận Ngôn ngữ Tự nhiên (Natural Language Inference) để đo lường mức độ tương thích logic (entailment) giữa nội dung văn bản và nhãn quyết định thị trường.
- **Dữ liệu:** FNSPID + Yahoo Finance — Tin tức tài chính và giá/lợi suất hằng ngày của 110 doanh nghiệp S&P500 giai đoạn 2018–2023. (https://kar.kent.ac.uk/112604/)
- **Kết quả chính:** Thực nghiệm chứng minh rằng các mô hình có cơ chế căn chỉnh suy luận (alignment-aware) duy trì tính nhất quán logic cao hơn hẳn và chống chịu tốt hơn trước sự suy thoái hiệu năng trong các giai đoạn khủng hoảng kinh tế.
- **Đóng góp mới:** Tiên phong chuẩn hóa thước đo định lượng tính nhất quán logic (NLI entailment) giữa dự đoán tài chính và lập luận văn bản, giải quyết bài toán chống ảo giác trong AI tài chính.
- **Hạn chế/Khoảng trống:** Đề tài chỉ xây dựng bộ chỉ số đánh giá hậu nghiệm (evaluation metrics), chưa đưa trực tiếp hàm mục tiêu NLI vào quá trình huấn luyện end-to-end của mô hình dự báo.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu tại ACM ICAIF 2025 về đo lường độ trôi dạt ngữ nghĩa (semantic shift) và tính ổn định trong dự báo tài chính.
  - Phương pháp luận: Phát triển hệ thống metric kiểm định độ bền vững của mô hình NLP khi ngôn ngữ và điều kiện thị trường thay đổi theo thời gian.
  - Ứng dụng cho FinSTAR: Điểm tựa học thuật cho cơ chế kiểm tra nhất quán và Risk Guardrail; cung cấp phương pháp luận đánh giá độ trung thực của bài văn giải trình theo thời gian thực.
- **Link:** https://arxiv.org/pdf/2510.00205
- **Kiểm [Đúng]:** Crossref: Proceedings of the 6th ACM International Conference on AI in Finance, 2025, tr. 177-184, DOI 10.1145/3768292.3770403.

#### 40. AutoTimes: Autoregressive Time Series Forecasters via Large Language Models

- **Tác giả & năm:** Yong Liu, Haomin Wen, Yibo Hu, Zhangkai Wu, Hao Wang, Yuntian Chen, Kevin Zheng, Ning Liu (2024)
- **Nơi đăng:** NeurIPS 2024 (Main Conference Track) (https://proceedings.neurips.cc/paper_files/paper/2024/file/dcf88cbc8d01ce7309b83d0ebaeb9d29-Paper-Conference.pdf)
- **Người đọc:** Phương Nam
- **Vấn đề:** Các mô hình ngôn ngữ lớn (LLMs) có năng lực suy luận tự hồi quy và biểu diễn ngữ cảnh mạnh mẽ, nhưng việc ứng dụng trực tiếp LLM vào dự báo chuỗi thời gian gặp rào cản lớn do sự sai biệt giữa không gian token ngôn ngữ rời rạc và chuỗi số liên tục.
- **Phương pháp:** Đề xuất framework AutoTimes biến LLM Decoder-Only (như LLaMA, GPT) thành mô hình dự báo chuỗi thời gian tự hồi quy thực thụ. Áp dụng Linear Tokenizer ánh xạ patch chuỗi thời gian liên tục vào embedding space của LLM, tận dụng trọn vẹn Causal Masking và Next-token Prediction sẵn có mà không đổi cấu trúc Transformer.
- **Dữ liệu:** ETTh1; Weather; Electricity; Traffic; Solar-Energy; M4; M3 — Benchmark dự báo, zero-shot và in-context cho chuỗi thời gian. (https://github.com/thuml/AutoTimes)
- **Kết quả chính:** Đạt SOTA trên hàng loạt benchmark chuỗi thời gian lớn (vượt PatchTST, DLinear, TimesNet); tốc độ suy luận nhanh gấp nhiều lần các phương pháp LLM reprogramming; chứng minh khả năng zero-shot và in-context forecasting ấn tượng.
- **Đóng góp mới:** Cung cấp cơ sở lý thuyết và thực nghiệm vững chắc chứng minh kiến trúc Decoder-Only Transformer hoàn toàn tự nhiên và tối ưu cho bài toán chuỗi thời gian liên tục thông qua cơ chế autoregressive next-patch prediction.
- **Hạn chế/Khoảng trống:** Chủ yếu thực nghiệm trên chuỗi thời gian số học đơn phương thức; chưa tích hợp dữ liệu văn bản tài chính chuyên sâu (MD&A) và các chỉ số phi tài chính định lượng như ESG.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình xuất sắc tại NeurIPS 2024 Main Conference bảo vệ toàn diện việc dùng Decoder-Only cho chuỗi thời gian.
  - Phương pháp luận: Áp dụng Linear Tokenizer ánh xạ patch chuỗi số liên tục vào embedding space của LLM, tận dụng trọn vẹn Causal Masking và Next-token Prediction sẵn có.
  - Ứng dụng cho FinSTAR: Luận cứ học thuật tối cao để trả lời câu hỏi: 'Tại sao đề tài chọn Decoder-Only thay vì Encoder-Only?'; khẳng định tính tương thích hoàn hảo giữa autoregression và dự báo xu hướng chuỗi thời gian.
- **Link:** https://proceedings.neurips.cc/paper_files/paper/2024/hash/dcf88cbc8d01ce7309b83d0ebaeb9d29-Abstract-Conference.html
- **Kiểm [SAI]:** Crossref: Advances in Neural Information Processing Systems 37, 2024, tr. 122154-122184, DOI 10.52202/079017-3882. **Tác giả trong sheet sai hẳn.** Crossref: Yong Liu, Guo Qin, Xiangdong Huang, Jianmin Wang, Mingsheng Long.

#### 41. Large Language Models Are Zero-Shot Time Series Forecasters

- **Tác giả & năm:** Nate Gruver, Marc Finzi, Shikai Qiu, Andrew Gordon Wilson (2023)
- **Nơi đăng:** NeurIPS 2023 (Main Conference Track) (https://proceedings.neurips.cc/paper_files/paper/2023/hash/3eb7ca52e8207697361b2c0fb3926511-Abstract-Conference.html)
- **Người đọc:** Phương Nam
- **Vấn đề:** Các mô hình chuỗi thời gian truyền thống đòi hỏi tái huấn luyện tốn kém trên từng tập dữ liệu cụ thể và không thể tiếp nhận thông tin văn bản phụ trợ đi kèm để hỗ trợ suy luận.
- **Phương pháp:** Biến chuỗi thời gian liên tục thành các chuỗi số thập phân được tokenize như ngôn ngữ tự nhiên, đưa trực tiếp vào LLM (LLaMA-2, GPT-3/4) để dự báo dưới dạng Next-Token Prediction không cần fine-tuning (Zero-Shot). Đồng thời cho phép mô hình tiếp nhận văn bản ngữ cảnh phụ trợ (textual side information) và trả lời câu hỏi giải thích dự báo.
- **Dữ liệu:** Darts (8); Monash (30); Synthetic; Missing-Value; Memorization — Các tập thử nghiệm zero-shot cho chuỗi thời gian. (https://github.com/ngruver/llmtime)
- **Kết quả chính:** Hiệu năng zero-shot cạnh tranh hoặc vượt trội các mô hình chuyên biệt được huấn luyện có giám sát (DeepAR, ARIMA, DLinear); minh chứng khả năng kết hợp mượt mà giữa chuỗi số và câu hỏi/ngữ cảnh giải thích văn bản.
- **Đóng góp mới:** Tiên phong chứng minh LLM tổng quát có sẵn inductive bias mạnh mẽ cho các quy luật số học tuần tự, mở đường cho việc kết hợp chuỗi số và văn bản giải trình trong cùng một không gian token.
- **Hạn chế/Khoảng trống:** Tokenize số thành ký tự chữ số làm tăng đột biến độ dài chuỗi (sequence length); chi phí tính toán cao so với patch projection.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu đột phá tại NeurIPS 2023 Main Conference chứng minh năng lực dự báo chuỗi thời gian zero-shot của LLM.
  - Phương pháp luận: Biến chuỗi thời gian thành dãy số đưa vào LLM dưới dạng Next-Token Prediction; hỗ trợ tiếp nhận văn bản ngữ cảnh phụ trợ để trả lời câu hỏi giải thích.
  - Ứng dụng cho FinSTAR: Hỗ trợ 2 ý tưởng cốt lõi: biểu diễn chuỗi số vào không gian LLM và khai thác thông tin văn bản phụ trợ để sinh lời giải thích có căn cứ.
- **Link:** https://papers.neurips.cc/paper_files/paper/2023/hash/3eb7ca52e8207697361b2c0fb3926511-Abstract-Conference.html
- **Kiểm [Đúng]:** Crossref: Advances in Neural Information Processing Systems 36, 2023, tr. 19622-19635, DOI 10.52202/075280-0861.

#### 42. One Fits All: Power General Time Series Analysis by Pretrained LM

- **Tác giả & năm:** Taesung Kim, Jinhee Kim, Yunwon Tae, Cheonbok Park, Jin-Duk Park, Jaegul Choo (2023)
- **Nơi đăng:** NeurIPS 2023 (Main Conference Track) (https://proceedings.neurips.cc/paper_files/paper/2023/hash/86c17de05579cde52025f9984e6e2ebb-Abstract-Conference.html)
- **Người đọc:** Phương Nam
- **Vấn đề:** Huấn luyện mô hình chuỗi thời gian từ đầu thường bị giới hạn bởi tập dữ liệu nhỏ hẹp, trong khi các Pretrained Language Models (PLMs) tích lũy tri thức tuần tự và năng lực biểu diễn phong phú từ khối dữ liệu văn bản khổng lồ.
- **Phương pháp:** Đề xuất framework OFA (Frozen Pretrained Transformer): Giữ đóng băng (freeze) các tầng self-attention và feed-forward cốt lõi của PLM (GPT-2), chỉ tinh chỉnh (fine-tune) tầng linear patch embedding ở đầu vào và output projection head ở đầu ra để xử lý chuỗi thời gian đa nhiệm.
- **Dữ liệu:** ETT×4; Weather; ECL; Traffic; ILI; M3/M4; UEA; SMD/MSL/SMAP/SWaT/PSM — Bộ benchmark tổng hợp cho nhiều tác vụ chuỗi thời gian. (https://github.com/DAMO-DI-ML/One_Fits_All)
- **Kết quả chính:** Đạt kết quả vượt trội hoặc tương đương các mô hình SOTA trên 7 tác vụ chuỗi thời gian khác nhau (forecasting, classification, anomaly detection, few-shot/zero-shot learning).
- **Đóng góp mới:** Chứng minh thực nghiệm rằng năng lực mô hình hóa chuỗi (sequence modeling) của Transformer tiền huấn luyện trên ngôn ngữ có thể chuyển giao (transfer) hiệu quả sang miền số liệu chuỗi thời gian mà không cần phá vỡ cấu trúc mô hình.
- **Hạn chế/Khoảng trống:** Đóng băng hoàn toàn backbone làm giảm khả năng học sâu các đặc trưng tương tác phi tuyến tính cao trong thị trường tài chính; chưa tích hợp đa phương thức với văn bản.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại NeurIPS 2023 Main Conference mở đường cho việc chuyển giao tri thức từ mô hình ngôn ngữ sang chuỗi thời gian.
  - Phương pháp luận: Đóng băng các tầng self-attention của pretrained Transformer, chỉ tinh chỉnh linear patch embedding và output head để xử lý chuỗi thời gian đa nhiệm.
  - Ứng dụng cho FinSTAR: Cơ sở lý thuyết vững chắc chứng minh năng lực mô hình hóa tuần tự của Qwen2.5 hoàn toàn có thể tái sử dụng để học chuỗi giá OHLCV qua cơ chế QLoRA adapter.
- **Link:** https://papers.neurips.cc/paper_files/paper/2023/hash/86c17de05579cde52025f9984e6e2ebb-Abstract-Conference.html
- **Kiểm [SAI]:** Crossref: Advances in Neural Information Processing Systems 36, 2023, tr. 43322-43355, DOI 10.52202/075280-1877. **Tác giả trong sheet sai hẳn.** Crossref: Tian Zhou, Peisong Niu, Xue Wang, Liang Sun, Rong Jin. Link dữ liệu `DAMO-DI-ML/One_Fits_All` khớp với nhóm tác giả này.

#### 43. MOMENT: A Family of Open Time-series Foundation Models

- **Tác giả & năm:** Mononito Goswami, Konrad Szafer, Arjun Choudhry, Yifu Cai, Shuo Li, Artur Dubrawski (2024)
- **Nơi đăng:** ICML 2024 (Main Conference Track) (https://proceedings.mlr.press/v235/goswami24a.html)
- **Người đọc:** Phương Nam
- **Vấn đề:** Thiếu các mô hình nền tảng (Foundation Models) mã nguồn mở, đa nhiệm và quy mô lớn cho chuỗi thời gian tương tự như các foundation models trong thị giác (Vision) và ngôn ngữ (NLP).
- **Phương pháp:** Xây dựng họ mô hình MOMENT trên Time-series Pile (bộ dữ liệu chuỗi thời gian đa dạng gồm hàng tỷ điểm dữ liệu). Dùng kiến trúc Patch-based Transformer với cơ chế Masked Autoencoder Pre-training để hỗ trợ đồng thời nhiều tác vụ: forecasting, anomaly detection, classification và imputation.
- **Dữ liệu:** Time Series Pile — Tập hợp Informer-9, Monash-58, UCR/UEA-159 và TSB-UAD cho pretraining chuỗi thời gian. (https://huggingface.co/datasets/AutonLab/Timeseries-PILE)
- **Kết quả chính:** Thiết lập chuẩn mực baseline vượt trội trên hàng loạt benchmark chuỗi thời gian công khai; chứng minh năng lực zero-shot, few-shot và fine-tuning mạnh mẽ trên dữ liệu chưa từng thấy.
- **Đóng góp mới:** Họ mô hình nền tảng mã nguồn mở đầu tiên hỗ trợ đầy đủ các tác vụ chuỗi thời gian đa dạng với quy mô dữ liệu tiền huấn luyện công khai lớn nhất.
- **Hạn chế/Khoảng trống:** Mô hình thuần số học đơn phương thức (uni-modal numerical); hoàn toàn không tiếp nhận văn bản doanh nghiệp, báo cáo tài chính hay các tiêu chuẩn đánh giá phát triển bền vững ESG.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại ICML 2024 xây dựng họ mô hình nền tảng chuỗi thời gian mã nguồn mở đa nhiệm quy mô lớn.
  - Phương pháp luận: Huấn luyện Patch-based Transformer trên Time-series Pile bằng Masked Autoencoder Pre-training để hỗ trợ đồng thời nhiều tác vụ chuỗi thời gian.
  - Ứng dụng cho FinSTAR: Đóng vai trò làm benchmark reference chuẩn mực về chuỗi thời gian; làm nổi bật ưu thế vượt trội khi FinSTAR bổ sung thêm văn bản tài chính và dữ liệu ESG.
- **Link:** https://proceedings.mlr.press/v235/goswami24a.html
- **Kiểm [Đúng]:** arXiv 2402.03885: tên và tác giả khớp. Nơi đăng ICML 2024 lấy theo sheet, chưa kiểm.

#### 44. FinQA: A Dataset of Numerical Reasoning over Financial Data

- **Tác giả & năm:** Zhiyu Chen, Wenhu Chen, Charese Smiley, Sameena Shah, Iryna Gurevych, William Yang Wang (2021)
- **Nơi đăng:** EMNLP 2021 (Main Conference Track) (https://aclanthology.org/2021.emnlp-main.300/)
- **Người đọc:** Phương Nam
- **Vấn đề:** Phân tích tài chính thực tế đòi hỏi suy luận số học đa bước kết hợp giữa số liệu bảng biểu và lời văn giải thích. Các mô hình NLP truyền thống chỉ trích xuất từ vựng đơn thuần và dễ tạo ra ảo giác (hallucination) khi xử lý số học.
- **Phương pháp:** Xây dựng tập dữ liệu FinQA gồm 8.281 bài toán hỏi-đáp suy luận tài chính dựa trên báo cáo tài chính thường niên (10-K). Đề xuất framework tạo sinh chương trình suy luận tường minh (DSL Reasoning Programs: cộng, trừ, nhân, chia, biên lợi nhuận...) để quá trình lập luận hoàn toàn có thể kiểm toán được.
- **Dữ liệu:** FinQA — Khoảng 2,7 nghìn báo cáo tài chính với 8.281 câu hỏi và chương trình suy luận số học. (https://github.com/czyssrs/FinQA)
- **Kết quả chính:** Các mô hình mạnh nhất (Retriever-Generator với RoBERTa) chỉ đạt độ chính xác thực thi 61.24% (so với con người 91.16%), cho thấy khoảng trống rất lớn trong khả năng suy luận số học tài chính của AI.
- **Đóng góp mới:** Tiên phong bài toán suy luận số học có căn cứ kiểm chứng (grounded numerical reasoning) trên báo cáo tài chính, buộc mô hình phải trích xuất đúng số liệu và sinh chuỗi lập luận logic thay vì tạo văn bản tự do.
- **Hạn chế/Khoảng trống:** Tác vụ dừng ở hỏi-đáp trên báo cáo tĩnh (QA); chưa liên kết với biến động giá thị trường thực tế (OHLCV) và chưa đưa ra khuyến nghị đầu tư theo thời gian thực.
- **Ghi chú & Ứng dụng:**
  - Định vị:  Benchmark kinh điển tại EMNLP 2021 về suy luận số học có căn cứ kiểm chứng trên báo cáo tài chính thường niên.
  - Phương pháp luận: Xây dựng tập dữ liệu hỏi-đáp yêu cầu sinh chương trình suy luận tường minh (DSL programs) kết hợp giữa bảng biểu và văn bản.
  - Ứng dụng cho FinSTAR: Điểm tựa bảo vệ thiết kế Explanation Head: văn bản giải trình phải được neo (grounded) vào số liệu kế toán thực tế (doanh thu, biên lãi, nợ vay) thay vì sinh văn bản sáo rỗng hoặc ảo giác.
- **Link:** https://aclanthology.org/2021.emnlp-main.300/
- **Kiểm [Thiếu/sai một phần]:** Crossref: Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing, 2021, tr. 3697-3711, DOI 10.18653/v1/2021.emnlp-main.300. **Sai một tác giả, thiếu 5 tác giả.** Crossref có 11 tác giả: Zhiyu Chen, Wenhu Chen, Charese Smiley, Sameena Shah, Iana Borova, Dylan Langdon, Reema Moussa, Matt Beane, Ting-Hao Huang, Bryan Routledge, William Yang Wang. "Iryna Gurevych" trong sheet không có trong danh sách.

#### 45. TAT-QA: A Question Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance

- **Tác giả & năm:** Fengbin Zhu, Wenqiang Lei, Chao Wang, Jianming Zheng, Soujanya Poria, Tat-Seng Chua (2021)
- **Nơi đăng:** ACL-IJCNLP 2021 (Long Paper, pp. 3287–3297) (https://aclanthology.org/2021.acl-long.254/)
- **Người đọc:** Phương Nam
- **Vấn đề:** Báo cáo tài chính có cấu trúc lai phức tạp (hybrid), số liệu quan trọng nằm đan xen giữa bảng biểu số liệu (tables) và văn bản tường trình định tính (texts). Các mô hình hiện có hoặc chỉ đọc văn bản hoặc chỉ đọc bảng biểu, không thể phối hợp suy luận chéo.
- **Phương pháp:** Xây dựng benchmark TAT-QA gồm 16.552 câu hỏi trên 2.757 tài liệu tài chính lai từ báo cáo 10-K. Đề xuất kiến trúc TagOp kết hợp bộ phân loại Sequence Tagging để xác định toán hạng từ cả bảng và văn bản, cùng các khối toán tử số học để giải bài toán tính toán đa bước.
- **Dữ liệu:** TAT-QA — 16.552 câu hỏi trên 2.757 ngữ cảnh tài chính kết hợp bảng và văn bản. (https://nextplusplus.github.io/TAT-QA/)
- **Kết quả chính:** TagOp đạt F1 58.0% trên dữ liệu lai, vượt trội các baseline chuyên biệt cho văn bản (RoBERTa) hoặc chuyên biệt cho bảng (TaPas), khẳng định sự cần thiết của cơ chế trích xuất liên kết giữa văn bản và bảng số liệu.
- **Đóng góp mới:** Benchmark quy mô lớn đầu tiên chuyên biệt cho việc hợp nhất và suy luận đồng thời trên cả dữ liệu bảng số tài chính và văn bản thuyết minh định tính.
- **Hạn chế/Khoảng trống:** Chủ yếu thiết kế cho bài toán trả lời câu hỏi truy vấn số liệu (extractive/arithmetic QA); chưa tích hợp chuỗi thời gian giá thị trường để đưa ra dự báo xu hướng tương lai.
- **Ghi chú & Ứng dụng:**
  - Định vị: Benchmark quy mô lớn đầu tiên tại ACL 2021 chuyên biệt cho suy luận phối hợp giữa bảng số liệu và văn bản định tính.
  - Phương pháp luận: Đề xuất kiến trúc TagOp kết hợp Sequence Tagging trích xuất toán hạng từ cả bảng và văn bản cùng các khối toán tử số học đa bước.
  - Ứng dụng cho FinSTAR: Khẳng định tính đúng đắn khi thiết kế chuỗi đầu vào thống nhất H_0 tiếp nhận đồng thời cả văn bản thuyết minh (MD&A) và bảng chỉ số định lượng (BCTC ratios & điểm ESG).
- **Link:** https://aclanthology.org/2021.acl-long.254/
- **Kiểm [Thiếu/sai một phần]:** Crossref: Proceedings of the 59th Annual Meeting of the Association for Computational Linguistics and the 11th International Joint Conference on Natural Language Processing (Volume 1: Long Papers), 2021, tr. 3277-3287, DOI 10.18653/v1/2021.acl-long.254. **Sai tác giả và số trang.** Crossref: Fengbin Zhu, Wenqiang Lei, Youcheng Huang, Chao Wang, Shuo Zhang, Jiancheng Lv, Fuli Feng, Tat-Seng Chua. "Jianming Zheng, Soujanya Poria" trong sheet không có trong danh sách. Trang đúng 3277–3287, sheet ghi 3287–3297.

#### 46. MultiHiertt: Numerical Reasoning over Multi Hierarchical Tabular and Textual Data

- **Tác giả & năm:** Yilun Zhao, Yunxiang Li, Chenying Li, Rui Zhang (2022)
- **Nơi đăng:** ACL 2022 (Long Paper, pp. 6588–6600) (https://aclanthology.org/2022.acl-long.454/)
- **Người đọc:** Phương Nam
- **Vấn đề:** Trong thực tế phân tích đầu tư, chuyên viên tài chính phải đối chiếu thông tin qua nhiều trang báo cáo, gồm nhiều bảng số liệu phân cấp phức tạp (hierarchical tables) kết hợp các đoạn văn bản giải trình rải rác.
- **Phương pháp:** Đề xuất bài toán MultiHiertt gồm 10.440 câu hỏi yêu cầu thu thập bằng chứng từ nhiều bảng phân cấp và văn bản tài chính. Xây dựng mô hình MT2Net với cơ chế Cross-Hierarchical Attention để mô hình hóa cấu trúc giữa hàng, cột, bảng phân cấp và đoạn văn thuyết minh kèm theo.
- **Dữ liệu:** MultiHiertt — Câu hỏi suy luận số học trên bảng phân cấp nhiều tầng và văn bản từ báo cáo thường niên. (https://github.com/psunlpgroup/MultiHiertt)
- **Kết quả chính:** Thử nghiệm cho thấy ngay cả các mô hình mạnh nhất cũng gặp khó khăn lớn (F1 dưới 40%), chứng minh tính phức tạp tột cùng khi suy luận tài chính trên nhiều nguồn dữ liệu đa tầng bậc.
- **Đóng góp mới:** Mở rộng bài toán suy luận số học tài chính từ một bảng đơn lẻ lên nhiều bảng phân cấp phức tạp đan xen văn bản thuyết minh dài hạn.
- **Hạn chế/Khoảng trống:** Độ phức tạp tính toán rất lớn; tập trung vào trích xuất và tính toán số học tĩnh, chưa giải quyết bài toán dự báo chuỗi thời gian động.
- **Ghi chú & Ứng dụng:**
  - Định vị: Công trình tại ACL 2022 giải quyết bài toán suy luận phức tạp trên nhiều bảng phân cấp đan xen văn bản dài.
  - Phương pháp luận: Xây dựng mạng MT2Net với cơ chế Cross-Hierarchical Attention để mô hình hóa cấu trúc đa tầng bậc giữa bảng số và đoạn văn giải trình.
  - Ứng dụng cho FinSTAR: Minh chứng thực tế rằng phân tích đầu tư đòi hỏi tổng hợp đa nguồn: kết hợp cả biến động giá, bảng tài chính phân cấp và định hướng bền vững ESG để tạo nên lời giải thích toàn diện.
- **Link:** https://aclanthology.org/2022.acl-long.454/
- **Kiểm [Đúng]:** Crossref: Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2022, tr. 6588-6600, DOI 10.18653/v1/2022.acl-long.454.

#### 47. Forecasting Earnings Surprises from Conference Call Transcripts

- **Tác giả & năm:** Jesse Tetreault, Alejandro Lopez-Lira (2023)
- **Nơi đăng:** ACL 2023
- **Người đọc:** Phương Nam
- **Vấn đề:** Dự báo bất ngờ trong kết quả kinh doanh (Earnings Surprise: SUE) là bài toán trọng yếu quyết định cú sốc giá cổ phiếu. Các mô hình định lượng truyền thống chỉ dựa vào dự báo của giới phân tích và số liệu kế toán lịch sử, bỏ sót các tín hiệu sắc thái ngôn ngữ tinh tế của ban giám đốc trong các buổi Earnings Calls.
- **Phương pháp:** Sử dụng mô hình Transformer phân tích toàn văn biên bản hội nghị công bố kết quả kinh doanh (trên 5.000 từ). Phân tách phần thuyết trình chính thức của ban lãnh đạo và phần hỏi-đáp chất vấn (Q&A) với các nhà phân tích; trích xuất tín hiệu ngữ nghĩa để dự báo trực tiếp chiều hướng earnings surprise.
- **Dữ liệu:** Earnings Call Surprise Dataset — Transcript earnings call của doanh nghiệp Mỹ kèm EPS thực tế và EPS đồng thuận từ FactSet. (https://aclanthology.org/2023.findings-acl.520/)
- **Kết quả chính:** Tín hiệu văn bản từ hội nghị nâng cao đáng kể độ chính xác dự báo earnings surprise so với chỉ dùng số liệu kế toán; chiến lược giao dịch dựa trên tín hiệu này tạo ra lợi nhuận vượt trội (alpha) sau chi phí; cung cấp các bằng chứng diễn giải ngữ nghĩa có giá trị.
- **Đóng góp mới:** Chứng minh thực nghiệm ở quy mô lớn rằng văn bản thảo luận trực tiếp của ban điều hành chứa đựng tín hiệu dự báo tài chính mạnh mẽ không bị phản ánh hết vào giá quá khứ.
- **Hạn chế/Khoảng trống:** Chỉ sử dụng văn bản hội nghị đơn lẻ, chưa kết hợp chuỗi thời gian giá OHLCV độ phân giải cao và các chỉ số ESG; mô hình phân loại đơn nhiệm không tự sinh văn bản giải trình.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu tại ACL 2023 dự báo bất ngờ lợi nhuận (SUE) từ toàn văn biên bản hội nghị công bố kết quả kinh doanh.
  - Phương pháp luận: Phân tách phần trình bày của ban giám đốc và phần hỏi-đáp chất vấn với chuyên gia, trích xuất tín hiệu ngữ nghĩa để dự báo cú sốc giá.
  - Ứng dụng cho FinSTAR: Minh chứng học thuật uy tín rằng dữ liệu văn bản từ ban điều hành (MD&A/Calls) mang giá trị dự báo vượt trội và có tính diễn giải cao, bảo vệ nguồn dữ liệu Text của đề tài.
- **Link:** https://aclanthology.org/2023.findings-acl.520/
- **Kiểm [SAI]:** Crossref: Findings of the Association for Computational Linguistics: ACL 2023, 2023, tr. 8197-8209, DOI 10.18653/v1/2023.findings-acl.520. **Tác giả trong sheet sai hẳn.** Crossref: Ross Koval, Nicholas Andrews, Xifeng Yan. Nơi đăng là **Findings of** ACL 2023.

#### 48. Learning to Compare Financial Reports for Financial Forecasting

- **Tác giả & năm:** Jean Lee, Sungwon Han, Alice Oh (2024)
- **Nơi đăng:** EACL 2024
- **Người đọc:** Phương Nam
- **Vấn đề:** Các báo cáo tài chính hàng năm (Annual Reports / 10-K) có độ dài cực lớn (trên 25.000 từ) và nội dung thường lặp lại qua các năm. Việc đưa toàn bộ văn bản vào mô hình ngôn ngữ vừa gây quá tải context length vừa bị loãng các tín hiệu thay đổi chiến lược cốt lõi.
- **Phương pháp:** Đề xuất phương pháp học so sánh (Comparative Learning) giữa báo cáo năm hiện tại và năm trước. Mô hình tập trung trích xuất và mã hóa phần chênh lệch thay đổi ngữ nghĩa (semantic differences) trong các mục trọng yếu (MD&A, Risk Factors), từ đó dự báo rủi ro biến động giá và tương quan tài chính.
- **Dữ liệu:** Paired MD&A Annual Reports + FactSet Prices — Cặp MD&A theo năm và giá FactSet cho dự báo rủi ro/tương quan dài hạn. (https://aclanthology.org/2024.findings-eacl.34/)
- **Kết quả chính:** Vượt trội các mô hình đọc văn bản độc lập truyền thống trên các tác vụ dự báo rủi ro tài chính (Volatility Prediction); các tín hiệu chênh lệch trích xuất được có tính diễn giải cao, giúp nhận diện ngay các thay đổi trọng yếu trong ban quản trị và chiến lược kinh doanh.
- **Đóng góp mới:** Cơ chế học so sánh ngữ nghĩa đa niên biểu (cross-year comparative framework) cho văn bản tài chính siêu dài, giải quyết triệt để vấn đề nghẽn context length và lọc nhiễu thông tin lặp lại.
- **Hạn chế/Khoảng trống:** Chỉ tập trung vào văn bản hàng năm, chưa tích hợp chuỗi thời gian giá hàng ngày tần suất cao; mô hình không tự sinh bài văn giải trình đầu tư hoàn chỉnh.
- **Ghi chú & Ứng dụng:**
  - Định vị: Nghiên cứu tại EACL 2024 về phương pháp học so sánh đa niên biểu cho báo cáo tài chính thường niên siêu dài.
  - Phương pháp luận: Tập trung trích xuất và mã hóa các thay đổi ngữ nghĩa chênh lệch giữa các năm trong MD&A để dự báo biến động rủi ro và lọc nhiễu lặp lại.
  - Ứng dụng cho FinSTAR: Cơ sở lý luận sắc bén cho pipeline tóm tắt BCTN: tập trung bóc tách các thay đổi trọng yếu thay vì nạp toàn bộ PDF thô, giúp tiết kiệm context window và tăng tính diễn giải.
- **Link:** https://aclanthology.org/2024.findings-eacl.34/
- **Kiểm [SAI]:** Crossref: Findings of the Association for Computational Linguistics: EACL 2024, 2024, tr. 500-512, DOI 10.18653/v1/2024.findings-eacl.34. **Tác giả trong sheet sai hẳn.** Crossref: Ross Koval, Nicholas Andrews, Xifeng Yan. Nơi đăng là **Findings of** EACL 2024. Báo cáo Mixed Frequency ghi đúng Koval et al.


---

## 3. Bản nháp data paper (FinSTAR-Data)

Thư mục: `Final_Capstone/Capstone_Project_FPT/paper/`. Paper chỉ nói về **đường ống dữ liệu**, không có mô hình dự báo. Bản nháp viết ngày 13/10/2026, tức là trước khi có nhãn v4, tách head và mô hình cuối.

### 3.1 Các phiên bản

| Bản | File | Hội nghị đích | Tên bài | Thứ tự tác giả | Số TLTK | PDF trong `output/` |
|---|---|---|---|---|---|---|
| Markdown | `FinSTAR_Springer_RIVF_Paper.md` | RIVF 2026 (Springer CCIS / LNCS) | ...Leakage-**Free**... | Bằng, Nam, Tuấn, Diện | 10 | không có |
| Springer | `paper_springer_lncs.tex` | RIVF 2026 | ...Leakage-**Free**... | Bằng, Tuấn, Diện, Nam | 10 | `FinSTAR_Data_Paper_Springer_6pages.pdf`, 6 trang |
| IEEE BigComp | `paper_ieee_bigcomp.tex` | 14th IEEE BigComp 2027 | ...Leakage-**Free**... | Bằng, Tuấn, Diện, Nam | 20 | `FinSTAR_Data_Paper_IEEE_BigComp_8pages.pdf`, **7 trang** dù tên file ghi 8 |
| SCITEPRESS | `paper_icaess_scitepress.tex` | 8th ICAESS 2026 | ...Leakage-**Free**... | Bằng, Tuấn, Diện, Nam | 20 | `FinSTAR_Data_Paper_ICAESS_SCITEPRESS.pdf`, 7 trang |
| IEEE ComNetSat | `paper_comnetsat_ieee.tex` | IEEE COMNETSAT 2026, nhánh DSAI | ...Leakage-**Resistant**... | Bằng, Nam, Tuấn, "Dien Vu" | 20 | `FinSTAR_Data_Paper_IEEE_ComNetSat_2026.pdf`, 5 trang |

Tên đầy đủ: *FinSTAR-Data: An Auditable, Leakage-Free Multimodal Data Engineering Pipeline for Quantitative Finance in Emerging Markets*.

Tác giả và email [NGUỒN, bản Markdown]: Nguyễn Nhật Bằng (tác giả liên hệ, bangnnse161421@fpt.edu.vn), Đặng Phương Nam (namdpse161394@fpt.edu.vn), Đoàn Minh Tuấn (tuandmse161405@fpt.edu.vn), Vũ Thế Diện (dientv@fpt.edu.vn). Tất cả ghi: Department of Artificial Intelligence, FPT University.

Ghi chú:
- **Tình trạng nộp:** [KHÔNG THẤY] tài liệu nào xác nhận đã nộp hoặc được nhận. Ngoài thư mục `paper/`, không file `.md` hay `.txt` nào trên PC1 và minipc nhắc tới 4 hội nghị này. README có câu "exactly aligned with EDAS registered author order" cho bản ComNetSat, nên có thể bài đã được đăng ký trên EDAS. Cần nhóm xác nhận.
- **PDF:** cả 5 file do ReportLab dựng ngày 13/10/2026 (`generate_pdf_*.py`), không phải biên dịch từ LaTeX, dù `Project_proposal.md` ghi "LaTeX cho paper". File thứ 5 `FinSTAR_Data_Paper.pdf` có 6 trang, cùng dung lượng với bản Springer.
- **File `.tex` có thể không biên dịch được:** có dấu `_` chưa escape (ví dụ `paper_springer_lncs.tex` dòng 105, 111; `paper_ieee_bigcomp.tex` dòng 222, 230; `paper_icaess_scitepress.tex` dòng 217, 225). Chưa chạy thử.
- `paper_springer_lncs.tex` khai báo `[runningheads]`, trong khi README ghi không có running header.
- Bản ComNetSat là bản đầy đủ nhất: có thêm giới hạn về ATO/ATC, số đo truy vấn và số đo DataLoader. Bản ICAESS có tóm tắt ngắn hơn và không có các số đo đó.

### 3.2 Tóm tắt

**Bản Markdown / RIVF, nguyên văn:**

> Quantitative machine learning in financial markets frequently suffers from fatal data engineering flaws that inflate backtest metrics while causing catastrophic live-trading failures. These flaws include lookahead bias via backward-adjusted prices, survivorship bias from filtering only active large-cap equities, tokenizer fragmentation of large numerical financial values in Byte-Pair Encoding (BPE), unverified optical character recognition (OCR) hallucinations on scanned financial statements, and corporate greenwashing in ESG disclosures. These problems are substantially exacerbated in emerging markets such as Vietnam, where financial disclosures are largely distributed as non-searchable scanned PDFs, market microstructure rules shift abruptly, and free data providers exhibit silent divergence.
>
> In this paper, we present **FinSTAR-Data**, the first comprehensive, forensic, and auditable multimodal data engineering pipeline tailored for quantitative finance in emerging markets. Spanning **48 equities across 10 major economic sectors over 7 continuous years (2020–2026)**, FinSTAR-Data systematically integrates and hardens five distinct data modalities:
> 1. **OHLCV Market Data:** Cell-by-cell reconciliation across 80,832 rows from two independent providers (Vietcap and SSI), forward-compounded Point-in-Time adjusted closing prices ($\text{adj\_close\_pit}$) anchored at $t_1$, and 21 technical indicators structured into a $[75,672, 60, 5]$ sliding window tensor.
> 2. **Point-in-Time Macroeconomic Indicators:** A strict 14:45 market close cutoff policy across 6 national and international sources (SBV, MOIT, FRED, Brent, VCB, GSO), filtering 12 high-coverage features ($\ge 95\%$) and demonstrating via 4-fold walk-forward validation that macro indicators do not provide spurious short-term alpha.
> 3. **Quarterly Financial Statements (BCTC):** A distributed 3-node Vision-Language Model (VLM) cluster utilizing quantized Qwen2.5-VL-7B (NF4) to process 1,226 filings (~60,000 scanned PDF pages) across Circular 200 (manufacturing/corporates) and Circular 49 (commercial banks), enforcing a 5-checkpoint deterministic accounting equality ($\text{Assets} = \text{Liabilities} + \text{Equity}$) with 100.0% precision (0 error).
> 4. **Annual Reports & ESG Disclosures:** A Vector-First and Hierarchical Visual Screening framework reviewing 37,765 PDF pages across 283 annual reports, reducing GPU visual computing overhead by 93.26%, coupled with an enterprise 3-tier architecture, an automated 152-test suite passing at 100%, and an algorithmic Anti-Greenwashing Ceiling ($\le 0.60$) for disclosures lacking third-party assurance.
> 5. **Financial News Feature Store:** A 9-phase data-centric pipeline transforming 78,006 raw articles into 28,321 train-ready samples across 78 flat features, incorporating bilingual CFA-standard summaries, dual-model NLI validation (BKAI SBERT and DeBERTa-v3), a microstructural 15:00 ATO market lock, and float scalar extraction bypassing BPE tokenization fragmentation.
>
> We release the complete dataset schemas, open-source verification harnesses, and PostgreSQL production DDL, establishing an auditable benchmark for data-centric AI in computational finance.

**Từ khoá:** Financial Data Engineering, Multimodal AI, Point-in-Time Data, Vision-Language Models, Forensic Auditing, Emerging Markets, Anti-Greenwashing.

**Bản ComNetSat, nguyên văn:**

> Quantitative artificial intelligence in emerging equity markets is chronically impaired by upstream data engineering failures rather than neural architectural deficits. In frontier environments such as Vietnam, historical time-series data from commercial aggregators suffer from lookahead contamination via backward-adjusted corporate actions, silent inter-vendor trade volume divergence, and severe subword Byte-Pair Encoding (BPE) fragmentation of multi-digit monetary values. Furthermore, over 90\% of corporate financial disclosures are disseminated as low-resolution, stamped scanned PDFs, while ESG disclosures are rife with unverified qualitative greenwashing. In this work, we present \textbf{FinSTAR-Data}, an auditable, leakage-resistant multimodal data engineering pipeline covering 48 representative equities across 10 economic sectors over a 7-year horizon (2020--2026). FinSTAR-Data introduces five synchronized engineering pillars: (1) dual-source cell-level reconciliation of 80,832 OHLCV rows coupled with forward Point-in-Time adjusted prices ($\text{adj\_close\_pit}$); (2) a strict 14:45 market-close cutoff Point-in-Time macroeconomic stream filtering 12 clean features and empirically demonstrating the absence of spurious alpha via 4-fold walk-forward validation; (3) a distributed 3-node Vision-Language Model (VLM) cluster extracting 1,226 quarterly filings (~60,000 scanned pages) with 100.0\% balance-sheet parity; (4) a Vector-First visual screening engine reducing annual report visual processing by 93.26\% on 37,765 pages with an algorithmic Anti-Greenwashing Ceiling ($\le 0.60$); and (5) a 9-phase news feature store transforming 78,006 raw articles into 28,321 train-ready samples serializing 10 float scalars to bypass tokenizer fragmentation. FinSTAR-Data establishes a reproducible, production-grade foundation for multimodal quantitative intelligence in emerging financial markets.

**Từ khoá ComNetSat:** Financial Data Engineering, Multimodal Big Data, Point-in-Time Architecture, Vision-Language Models, Forensic Auditing, Emerging Markets, Data Science, Artificial Intelligence.

### 3.3 Cấu trúc

**Bản Markdown và Springer (6 trang):**
1. Introduction: 5 kiểu lỗi (lookahead bias, survivorship bias, tokenizer băm số, khoảng trống đọc tài liệu scan, tẩy xanh ESG)
2. Target Universe and Core Tenets: 2.1 danh mục 48 mã; 2.2 năm nguyên tắc bất biến
3. Multimodal Data Engineering Pipelines: 3.1 OHLCV; 3.2 vĩ mô PIT; 3.3 BCTC qua VLM phân tán; 3.4 BCTN và ESG 3 tầng; 3.5 tin tức 9 giai đoạn
4. Empirical Evaluation and Forensic Findings: 4.1 kiểm vĩ mô walk-forward; 4.2 bảng phân loại lỗi
5. Artifact Availability and Open Science
6. Conclusion
- References

**Bản IEEE BigComp, ComNetSat, ICAESS (thêm nhiều mục):**
1. Introduction
2. Related Work and Emerging Market Benchmarks: 3 hạn chế của các bộ chuẩn cũ (chỉ thị trường Anh-Mỹ; dùng giá điều chỉnh lùi của nhà cung cấp; thiếu kiểm kế toán tất định)
3. Target Universe and Architectural Tenets
4. Distributed Data Crawling: OHLCV scrapers; macro harvesters; document harvesters; news crawlers; stateful engine
5. Multimodal Preprocessing and Forensic Auditing: 5 trụ + Deterministic Accounting Conservation and Provenance (4 phép bảo toàn: bảng cân đối, kết quả kinh doanh, lưu chuyển tiền, lợi nhuận giữ lại)
6. Multimodal Sequence Alignment and DataLoader: bộ X = [OHLCV 60×5, Macro 60×12, News K×768, BCTC D_fund, ESG D_esg]
7. Empirical Evaluation: bảng so sạch dữ liệu; kiểm vĩ mô; bảng phân loại lỗi
8. Database and Lakehouse Storage: 3 tầng PostgreSQL, SQLite, Parquet + NumPy
9. Reproducibility
10. Limitations and Ethics
11. Conclusion and Future Directions
- Acknowledgment (ComNetSat, ICAESS), References

**Năm nguyên tắc bất biến [NGUỒN]:** Point-in-Time Causal Lock (T_avail); không điền giả phiên ngừng giao dịch; tách số thực khỏi tokenizer (Decoupled Float Scalars); kiểm kế toán tất định (|Assets − (Liabilities + Equity)| ≤ 1,0 VND); trần chống tẩy xanh (điểm ESG tổng ≤ 0,60 khi thiếu kiểm toán độc lập).

**Công thức giá điều chỉnh:** adj_close_pit_t = ∏(τ=1..t) (1 + R_τ), với R_τ = (Close_τ − Ref_τ) / Ref_τ, neo adj_close_pit_1 = 1,0.

**Công thức chờ của crawler (bản IEEE, ICAESS):** T_wait = α · 2^attempt + U(0, β), α = 2,0 s, β = 3,0 s.

### 3.4 Số liệu theo 5 trụ

Mọi số ở bảng này là [NGUỒN]: chép từ paper, chưa kiểm lại trên dữ liệu.

| Trụ | Số liệu |
|---|---|
| **1. OHLCV** | 1.684 phiên (02/01/2020 – 05/10/2026); 80.832 dòng (48 × 1.684); 80.211 cặp bản ghi chung giữa Vietcap và SSI; khối lượng khớp 38,61% (trung vị chênh 2.525 cp, 98,9% không chia hết cho 100; Vietcap tính lô lẻ từ 2023); giữ Vietcap trừ khi SSI lớn hơn ≥ 5%; 1.122 ô giá mở cửa lệch (ATO 2020–2021); lỗi trần sàn 12/04/2021 (tính lại theo HOSE ±7%, HNX ±10%); 540 phiên ngừng giao dịch (ITA 503 phiên) giữ NaN; 200 lần cắt cụt, 0 sai lệch; nhìn lại 60 phiên, kỳ hạn 5 phiên, đệm 5 phiên; 75.672 mẫu; tensor [75.672, 60, 5]; 21 đặc trưng kỹ thuật chuẩn hoá Z-score |
| **2. Vĩ mô PIT** | 6 nguồn (SBV, MOIT, FRED, Yahoo Finance Brent, Vietcombank, GSO); mốc 14:45 (công bố từ 14:45 ngày D thì avail_date = D + 1); 12 biến đạt độ phủ ≥ 95%; loại tỷ giá trung tâm SBV (75,65%) và giá xăng lẻ (80,76%) |
| **3. BCTC** | 1.226 kỳ quý, khoảng 60.000 trang scan, 2020–2026; cụm 3 máy (`PC_Bang` RTX 5060 Ti 16 GB, `Lap_Nam`, `PC_Tuan`); Qwen2.5-VL:7B NF4 qua Ollama (`OLLAMA_NUM_PARALLEL=2`, Flash Attention); 14,2 giây/trang bảng phức tạp, so với Gemma-3-Vision 22,8 giây/trang và mất 14% dấu ngoặc; TT 200/2014/TT-BTC cho 36 doanh nghiệp, TT 49/2014/TT-NHNN cho 12 ngân hàng; kiểm 5 mốc; 1.226/1.226 kỳ cân đối; HPG Q4/2024 trang 3 lệch 49,95 tỷ đồng do lỗi in, gắn cờ `SOURCE_DOCUMENT_INCONSISTENCY`; MD&A phủ 99,4% (1.214 kỳ) |
| **4. BCTN và ESG** | 283 báo cáo, 37.765 trang; PyMuPDF đọc thẳng 84,69% (31.982 trang); 5.783 trang còn lại lọc ở 72 DPI, loại 5.393 trang (93,26%); kiểm 150 DPI ở 390 trang; OCR toàn bộ cần hơn 210 giờ GPU; Tier 1: 8 cột chữ; Tier 2: 25 chỉ số chuẩn hoá [0, 1], trần ≤ 0,60; Tier 3: 1.916 đoạn trích gắn số trang; 152 test đạt 100% trong 4,38 giây; thu hồi 55 false null; ghi 1.518 phát hiện đối soát |
| **5. Tin tức** | 78.006 bài thô (Vietstock, CafeF, Tinnhanhchungkhoan) → 61.680 bài trong 2020–2026 → 28.321 bài train-ready × 78 cột; bộ tách HTML 4 tầng đạt 99,4%; tóm tắt song ngữ Format B; NLI đồng thuận 2 model trên 58.128 bài (100% True Positive ở tập hữu ích, 97,56% True Negative); tin sau 15:00 dời sang T+1; 10 biến số thực + 10 mặt nạ; loại 6.281 bài rỗng |

### 3.5 Các bảng số

**Bảng 1. Kiểm giá trị vĩ mô bằng HistGradientBoosting, 4 fold walk-forward**

Cột "Phân vị placebo" paper không in, lấy từ `OHLCV_MACRO_Process/00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md` §7. Các cột còn lại khớp giữa paper và file đó.

| Fold | AUC OHLCV (b) | AUC vĩ mô sạch (c0) | ΔAUC c0 | KTC 95% của Δc0 | Phân vị placebo | AUC vĩ mô đủ (c1) | ΔAUC c1 |
|---|---|---|---|---|---|---|---|
| 2023 | 0,4934 | 0,4986 | +0,0052 | [−0,0366; +0,0372] | 44 | 0,5685 | +0,0751 |
| 2024 | 0,4989 | 0,5539 | +0,0550 | [−0,0072; +0,1106] | 100 | 0,4964 | −0,0025 |
| 2025 | 0,5215 | 0,5267 | +0,0053 | [−0,0725; +0,0991] | 78 | 0,5101 | −0,0114 |
| 2026 | 0,5405 | 0,5861 | +0,0456 | [−0,0430; +0,1050] | 100 | 0,5810 | +0,0405 |

(b) = 21 đặc trưng OHLCV; (c0) = (b) + 12 biến vĩ mô sạch; (c1) = (b) + 16 biến gồm tỷ giá và xăng. Placebo: hoán vị ngày vĩ mô 50 lần mỗi fold.

**Bảng 2. So sạch dữ liệu: nguồn thô và FinSTAR-Data** (bản IEEE, ICAESS, ComNetSat)

| Chỉ số | Nguồn thô | FinSTAR-Data |
|---|---|---|
| OHLCV Volume Match | 38,61% | 100,0% Reconciled |
| Price Adjustment | Backward Leaked | Forward adj_close_pit |
| Trading Halts | Synthetic Fill | 540 True NaNs |
| BCTC Balance Parity | 82,4% OCR | 100,0% (1.226 filings) |
| BCTN Compute | 210 GPU Hours | 14,1 GPU Hours (−93,3%) |
| News Numeric Precision | BPE Fragmented | 10 Float Scalars |
| Spurious Macro Alpha | +0,0751 (Leaked) | +0,0052 (Strict PIT) |

**Bảng 3. Phân loại lỗi và cách xử lý**

| Miền | Lỗi quan sát | Cách xử lý |
|---|---|---|
| OHLCV | Khối lượng khớp 38,61% giữa Vietcap và SSI | Giữ Vietcap có lô lẻ; dùng SSI nếu lệch ≥ 5% |
| OHLCV | Lỗi biên độ giá ngày 12/04/2021 | Tính lại trần sàn từ giá tham chiếu theo ±7% (HOSE), ±10% (HNX) |
| OHLCV | Giá điều chỉnh lùi làm rò rỉ sự kiện | adj_close_pit tính xuôi, neo t_1 = 1,0 |
| BCTC | Lệch thang đơn vị ngân hàng (10^6) | Bộ kiểm độ lớn động, giữ quy mô hàng trăm nghìn tỷ đồng |
| BCTC | Lỗi in tài liệu HPG Q4/2024 (49,95 tỷ đồng) | Gắn cờ `SOURCE_DOCUMENT_INCONSISTENCY`, không điền giả |
| BCTN | "The 2 Fallacy" trong phát thải Scope 1 | Bộ đọc ngữ cảnh AST, phân biệt chỉ số dưới của CO₂ với số nhân 2 |
| BCTN | Tẩy xanh trong lời văn | Trần điểm ESG ≤ 0,60 khi không có kiểm toán |
| News | Tokenizer băm số | Tách 10 số thực + mặt nạ nhị phân vào Tabular MLP |
| News | Bài PDF rỗng, tin quảng cáo | Residual Body Guard loại 6.281 bài |

**Bảng 4. Danh mục lưu trữ** (bản BigComp, ICAESS)

| Tầng | Thực thể | Quy mô | Định dạng |
|---|---|---|---|
| PostgreSQL | `fin_reports_quarterly` | 1.226 dòng × 18 cột | Quan hệ |
| PostgreSQL | `esg_metrics_yearly` | 293 dòng × 32 cột | Quan hệ |
| PostgreSQL | `esg_addon` | 283 dòng × 41 cột | Quan hệ |
| PostgreSQL | `esg_evidence_units` | 1.916 dòng × 8 cột | Quan hệ |
| SQLite | `crawler_state.db` | 79.515 job đã ghi | Nhúng |
| Parquet | `macro_pit.parquet` | 1.684 dòng × 14 cột | Cột |
| Parquet | `train_news_v2.parquet` | 28.321 dòng × 78 cột | Cột |
| NumPy | `windows.npy` | [75.672, 60, 5] | Nhị phân |

**Số đo chỉ có ở bản ComNetSat:** quét cửa sổ 60 ngày trên 48 mã: Parquet 42,1 ms, PostgreSQL có chỉ mục 618,4 ms, nhanh gấp 14,7 lần; nén snappy từ 1,2 GB còn 286 MB; DataLoader 1.840 lô/giây (lô 64, 4 worker, PyTorch 2.4). Các số này không truy được nguồn, xem 3.9.

### 3.6 Kết quả chính

**Những gì paper nêu:**
- HistGradientBoosting qua 4 fold: AUC chỉ OHLCV **0,4934–0,5405**; thêm vĩ mô sạch **0,4986–0,5861**, tức khoảng 0,49–0,59.
- Năm 2023, thêm đủ 16 biến làm AUC tăng +0,0751, gần như toàn bộ do tỷ giá SBV và giá xăng. Bỏ hai nhóm này, mức tăng còn +0,0052 (phân vị 44 của placebo).
- Khoảng tin cậy 95% của Δc0 chứa 0 ở cả 4 fold.
- Bảng phản ứng ngành (8 nhóm × 5 yếu tố): 89/1.888 ô có p < 0,05 (4,7%), so với placebo 4,6%, không tách khỏi nhiễu.
- **Kết luận âm tính của paper:** vĩ mô đơn lẻ không tạo tín hiệu ngắn hạn có ý nghĩa thống kê ở thị trường này.

**Những gì báo cáo nguồn có mà paper không nêu** (`00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md` §7):
- Năm **2024 và 2026**, vĩ mô sạch **vượt** p95 của placebo (phân vị 100). Paper chỉ nêu phân vị 44 của 2023. Kết luận trong nguồn vẫn là chưa chứng minh được, và AUC 2026 trên 0,58 "đã được điều tra: không rò rỉ nhưng không bền".
- Baseline OHLCV walk-forward trong nguồn ghi AUC **0,5070 / 0,5175 / 0,5115 / 0,5275** (trung bình 0,5159), khác cột (b) của Bảng 1. MCC lớn nhất +0,0405, không đạt kỳ vọng dưới 0,03. Nguồn không giải thích vì sao có hai bộ số; cần nhóm xác nhận trước khi dùng.
- Rank IC: `obi5` +0,0552 (t 5,55), `szr5` +0,0543 (t 5,19), `dist_lo252` +0,0365, `hit_up5` +0,0302.
- 51 thẻ phản ứng ngành xuất ra, 0 thẻ mạnh.

**Lưu ý khi dùng:** các AUC này đo trên nhãn và tập dữ liệu thời điểm đó, nên không so thẳng với AUC 0,520 của head 1.

### 3.7 Mẫu form từng hội nghị

Nguồn: `paper/README.md` và phần đầu các file `.tex`.

| | Springer LNCS (RIVF 2026) | IEEE BigComp 2027 | SCITEPRESS (ICAESS 2026) | IEEE ComNetSat 2026 |
|---|---|---|---|---|
| Lớp tài liệu | `\documentclass[runningheads]{llncs}` | `\documentclass[conference]{IEEEtran}` + `\IEEEoverridecommandlockouts` | `\documentclass[a4paper,twoside]{article}` + `\usepackage{SCITEPRESS}` | `\documentclass[conference,a4paper]{IEEEtran}` + `\IEEEoverridecommandlockouts` |
| Bố cục | 1 cột | 2 cột, cột 3,5 in (248 pt), khe 0,25 in (26 pt) | A4, 2 cột, cột 75 mm, khe 8 mm, lề trên 3,3 cm, lề dưới 4,2 cm, Times Roman | A4, 2 cột, lề trái phải 1,57 cm, trên 1,9 cm, dưới 2,5 cm, khe 18,27 pt, cột 244 pt |
| Độ dài | đúng 6 trang, trang 6 có TLTK | tới 8 trang | tới 20 trang (bản dựng 7 trang) | 4–7 trang (bản dựng 5 trang đầy) |
| Tiêu đề / chân trang | không có theo yêu cầu tác giả | không có | không có; nhà xuất bản tự thêm | không có, không số trang |
| Khối tác giả | `\author{...\inst{1}}`, `\institute{}`, `\titlerunning`, `\authorrunning` | `\IEEEauthorblockN`, `\IEEEauthorblockA` | `\authorname{}`, `\affiliation{}`, `\sup{1}` | như BigComp, không ghi email |
| Tóm tắt, từ khoá | `abstract` + `\keywords{... \and ...}` | `abstract` + `IEEEkeywords` | `\abstract{}`, `\keywords{}` đặt trước `\onecolumn \maketitle`; tóm tắt 70–200 từ | như BigComp |
| TLTK | `thebibliography{10}`, kiểu Springer | `IEEEtran`, kiểu số | `apalike`, kiểu tác giả-năm | `IEEEtran`, kiểu số, tên tạp chí viết tắt |
| Thông tin khác | Springer CCIS / LNCS | Regular paper | Politeknik Negeri Batam, Indonesia; nộp qua EDAS; SCITEPRESS | nhánh DSAI; IEEE Xplore, ISBN 979-8-3195-4153-6, ISSN 2689-8004; nộp qua EDAS; FAQ 109 (nhúng font), FAQ 1092 (mỗi trang phải đầy) |

Tóm tắt bản ICAESS hiện có 214 từ; README ghi giới hạn 70–200 từ. **Vượt giới hạn, cần rút gọn trước khi nộp.**

### 3.8 Tài liệu tham khảo

**Không có file `.bib`** trong repo. Danh mục nằm trực tiếp trong khối `thebibliography` của từng file `.tex`, nên "BibTeX gốc" chính là các khối `\bibitem` ở 3.8.2.

- 10 mục ở bản Springer và Markdown; cả 10 đều được trích trong thân bài.
- 20 mục ở bản BigComp, ComNetSat, ICAESS; chỉ **13 mục được trích trong thân bài**. Bảy mục không được trích: `devlin2019bert`, `acar2024financial`, `wu2023bloomberg`, `chen2021finqa`, `zhu2021tat` (bản BigComp, ICAESS đặt key `zhu2021tatqa`), `ding2024deep`, `alberg2018improving`.
- Key khác nhau giữa các bản: `bai2024qwen2` và `bai2024qwen2vl`.
- **Trích sai đối tượng:** bản IEEE và ICAESS viết `FNSPID~\cite{koval2025multimodal}`, trong khi Koval et al. chỉ *dùng* bộ FNSPID (theo Literature Review dòng 7). Bài gốc của FNSPID không có trong danh mục.

#### 3.8.1 Kết quả kiểm 20 mục

Kiểm ngày 30/10/2026 bằng Crossref và arXiv. DBLP bị giới hạn lượt gọi nên không dùng được. "Không tìm thấy" nghĩa là tìm theo tên trên Crossref không ra bài trùng tên; chưa chứng minh bài đó không tồn tại.

| # | Key | Paper in | Kết quả kiểm | Trạng thái |
|---|---|---|---|---|
| 1 | karadas2025multimodal | "Multimodal stock price prediction using price-series and textual market sentiment", Expert Systems with Applications 265, 125910 (2025) | Bài thật của 3 tác giả này: *Multimodal Stock Price Prediction*, ICAART 2025, tr. 687–694, DOI 10.5220/0013174500003890. Không tìm thấy bài theo tên trong paper. Tra DOI dạng 10.1016/j.eswa.2024.125910 ra một bài khác về mạng cấp nước | **Không khớp** |
| 2 | pei2025cross | Proc. PAIS @ ECAI 2025, tr. 112–126 | Tên, tác giả khớp. Crossref: Frontiers in AI and Applications, DOI 10.3233/faia251474, chưa có trang | Trang chưa xác nhận |
| 3 | koval2025multimodal | IJCNLP-AACL 2025, tr. 345–359 | tr. **987–1001**, DOI 10.18653/v1/2025.ijcnlp-long.54 | **Sai trang** |
| 4 | bui2025transformer | EUSIPCO 2025, tr. 801–805 | tr. **1682–1686**, DOI 10.23919/eusipco63237.2025.11226721 | **Sai trang** |
| 5 | jin2026finsight | ACL 2026, tr. 1205–1220 | tr. **5868–5894**, DOI 10.18653/v1/2026.acl-long.265 | **Sai trang** |
| 6 | shu2026fincall | ACL 2026, tr. 889–903 | tr. **13357–13370**, DOI 10.18653/v1/2026.acl-long.610 | **Sai trang** |
| 7 | li2025investorbench | ACL 2025, tr. 1560–1578 | tr. **2509–2525**, DOI 10.18653/v1/2025.acl-long.126 | **Sai trang** |
| 8 | araci2019finbert | arXiv:1908.10063 | Khớp (Dogu Araci) | Đúng |
| 9 | bai2024qwen2 | Bai et al., "Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks", arXiv:2409.12191 | arXiv cùng số: *Qwen2-VL: Enhancing Vision-Language Model's Perception of the World at Any Resolution*; tác giả đầu **Peng Wang**, Shuai Bai đứng thứ hai | **Sai tên, sai tác giả đầu** |
| 10 | vaswani2017attention | NeurIPS 2017, tập 30, tr. 5998–6008 | arXiv 1706.03762 khớp tên, tác giả. Trang chưa kiểm | Trang chưa xác nhận |
| 11 | devlin2019bert | NAACL-HLT 2019, tr. 4171–4186 | Khớp, DOI 10.18653/v1/n19-1423 | Đúng |
| 12 | he2021deberta | ICLR 2021 | arXiv 2006.03654 khớp tên, tác giả. Nơi đăng chưa kiểm | Đúng về bài |
| 13 | barbaresi2021trafilatura | ACL 2021 System Demonstrations, tr. 122–131 | Khớp, DOI 10.18653/v1/2021.acl-demo.15 | Đúng |
| 14 | lopez2022point | M. Lopez et al., J. Financ. Data Sci. 4(2), 45–62 (2022) | Không tìm thấy. **Được trích trong thân bài** bản IEEE, ICAESS | **Không tìm thấy** |
| 15 | acar2024financial | E. Acar et al., ACM Comput. Surv. 56(8), 1–38 (2024) | Không tìm thấy | **Không tìm thấy** |
| 16 | wu2023bloomberg | arXiv:2303.17564 | Khớp (Shijie Wu đứng đầu) | Đúng |
| 17 | chen2021finqa | Chen, Chen, Smiley, Shah, **Boroushaki, Tiwari**, Wang; EMNLP 2021, tr. 3697–3711 | Trang đúng. Danh sách 11 tác giả không có Boroushaki, Tiwari (xem mục 2.2 dòng 44) | **Sai tác giả** |
| 18 | zhu2021tat / zhu2021tatqa | "...in **financial reports**", ACL-IJCNLP 2021, tr. 3277–3287 | Trang đúng. Tên đúng kết thúc bằng "**in Finance**". Danh sách tác giả ở bản BigComp khớp Crossref | **Sai tên** |
| 19 | ding2024deep | K. Ding et al., IEEE Trans. Knowl. Data Eng., 2024 (thiếu tập, trang) | Không tìm thấy | **Không tìm thấy** |
| 20 | alberg2018improving | NeurIPS Workshop, 2018 | arXiv 1711.04837 khớp tên, tác giả; bản arXiv năm 2017. Thông tin workshop chưa kiểm | Năm chưa xác nhận |

Trong 13 mục được trích, 8 mục có lỗi cần sửa: karadas, koval, bui, jin, shu, li, bai, và lopez (không tìm thấy). Nếu báo cáo dùng lại các mục này thì lấy thông tin ở cột "Kết quả kiểm".

`paper/README.md` ghi "20 verified IEEE citations". Kết quả trên cho thấy chữ "verified" này không có căn cứ.

#### 3.8.2 Nguyên văn các khối `\bibitem`

**Springer LNCS, 10 mục** (`paper_springer_lncs.tex`)

```latex
\begin{thebibliography}{10}

\bibitem{karadas2025multimodal}
Karadas, F., Eravci, B., Ozbayoglu, A.M.: Multimodal stock price prediction using price-series and textual market sentiment. In: Expert Systems with Applications, vol. 265, p. 125910 (2025)

\bibitem{pei2025cross}
Pei, Y., Cartlidge, J., Mandal, A., Gold, D., Marcilio, E., Mazzon, R.: Cross-modal temporal fusion for financial market forecasting. In: Proceedings of PAIS 2025 @ ECAI 2025, pp. 112--126 (2025)

\bibitem{koval2025multimodal}
Koval, R., Andrews, N., Yan, X.: Multimodal language models for financial forecasting from interleaved sequences of text and time series. In: Proceedings of IJCNLP-AACL 2025, pp. 345--359 (2025)

\bibitem{bui2025transformer}
Bui, N.K.H., Chien, N.D., Kovacs, P., Bognar, G.: Transformer encoder and multi-features Time2Vec for financial prediction. In: Proceedings of EUSIPCO 2025, pp. 801--805 (2025)

\bibitem{jin2026finsight}
Jin, J., Zhang, Y., Xu, Y., Qian, H., Zhu, Y., Dou, Z.: FinSight: Towards real-world financial deep research. In: Proceedings of ACL 2026, pp. 1205--1220 (2026)

\bibitem{shu2026fincall}
Shu, D., Liu, Y., Zhang, H., Du, M.: FinCall-Surprise: A large scale multi-modal benchmark for earning surprise prediction. In: Proceedings of ACL 2026, pp. 889--903 (2026)

\bibitem{li2025investorbench}
Li, H., et al.: INVESTORBENCH: A benchmark for financial decision-making tasks with LLM-based agent. In: Proceedings of ACL 2025, pp. 1560--1578 (2025)

\bibitem{araci2019finbert}
Araci, D.: FinBERT: Financial sentiment analysis with pre-trained language models. arXiv preprint arXiv:1908.10063 (2019)

\bibitem{bai2024qwen2vl}
Bai, S., et al.: Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks. arXiv preprint arXiv:2409.12191 (2024)

\bibitem{vaswani2017attention}
Vaswani, A., et al.: Attention is all you need. In: Advances in Neural Information Processing Systems (NeurIPS 2017), vol. 30, pp. 5998--6008 (2017)

\end{thebibliography}
```

**IEEE BigComp, 20 mục** (`paper_ieee_bigcomp.tex`)

```latex
\begin{thebibliography}{00}

\bibitem{karadas2025multimodal}
F.~Karadas, B.~Eravci, and A.~M. Ozbayoglu, ``Multimodal stock price prediction using price-series and textual market sentiment,'' \emph{Expert Systems with Applications}, vol. 265, p. 125910, 2025.

\bibitem{pei2025cross}
Y.~Pei, J.~Cartlidge, A.~Mandal, D.~Gold, E.~Marcilio, and R.~Mazzon, ``Cross-modal temporal fusion for financial market forecasting,'' in \emph{Proc. PAIS 2025 @ ECAI 2025}, pp. 112--126, 2025.

\bibitem{koval2025multimodal}
R.~Koval, N.~Andrews, and X.~Yan, ``Multimodal language models for financial forecasting from interleaved sequences of text and time series,'' in \emph{Proc. IJCNLP-AACL 2025}, pp. 345--359, 2025.

\bibitem{bui2025transformer}
N.~K.~H. Bui, N.~D. Chien, P.~Kovacs, and G.~Bognar, ``Transformer encoder and multi-features Time2Vec for financial prediction,'' in \emph{Proc. EUSIPCO 2025}, pp. 801--805, 2025.

\bibitem{jin2026finsight}
J.~Jin, Y.~Zhang, Y.~Xu, H.~Qian, Y.~Zhu, and Z.~Dou, ``FinSight: Towards real-world financial deep research,'' in \emph{Proc. ACL 2026}, pp. 1205--1220, 2026.

\bibitem{shu2026fincall}
D.~Shu, Y.~Liu, H.~Zhang, and M.~Du, ``FinCall-Surprise: A large scale multi-modal benchmark for earning surprise prediction,'' in \emph{Proc. ACL 2026}, pp. 889--903, 2026.

\bibitem{li2025investorbench}
H.~Li \emph{et al.}, ``INVESTORBENCH: A benchmark for financial decision-making tasks with LLM-based agent,'' in \emph{Proc. ACL 2025}, pp. 1560--1578, 2025.

\bibitem{araci2019finbert}
D.~Araci, ``FinBERT: Financial sentiment analysis with pre-trained language models,'' \emph{arXiv preprint arXiv:1908.10063}, 2019.

\bibitem{bai2024qwen2}
S.~Bai \emph{et al.}, ``Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks,'' \emph{arXiv preprint arXiv:2409.12191}, 2024.

\bibitem{vaswani2017attention}
A.~Vaswani \emph{et al.}, ``Attention is all you need,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS 2017)}, vol.~30, pp. 5998--6008, 2017.

\bibitem{devlin2019bert}
J.~Devlin, M.-W. Chang, K.~Lee, and K.~Toutanova, ``BERT: Pre-training of deep bidirectional transformers for language understanding,'' in \emph{Proc. NAACL-HLT 2019}, pp. 4171--4186, 2019.

\bibitem{he2021deberta}
P.~He, X.~Liu, J.~Gao, and W.~Chen, ``DeBERTa: Decoding-enhanced BERT with disentangled attention,'' in \emph{Proc. ICLR 2021}, 2021.

\bibitem{barbaresi2021trafilatura}
A.~Barbaresi, ``Trafilatura: A web scraping library and command-line tool for text discovery and extraction,'' in \emph{Proc. ACL 2021 System Demonstrations}, pp. 122--131, 2021.

\bibitem{lopez2022point}
M.~Lopez \emph{et al.}, ``Point-in-time financial database architectures for backtest overfitting prevention,'' \emph{Journal of Financial Data Science}, vol.~4, no.~2, pp. 45--62, 2022.

\bibitem{acar2024financial}
E.~Acar \emph{et al.}, ``Financial time-series forecasting with deep multimodal models: A comprehensive survey,'' \emph{ACM Computing Surveys}, vol.~56, no.~8, pp. 1--38, 2024.

\bibitem{wu2023bloomberg}
S.~Wu \emph{et al.}, ``BloombergGPT: A large language model for finance,'' \emph{arXiv preprint arXiv:2303.17564}, 2023.

\bibitem{chen2021finqa}
Z.~Chen, W.~Chen, C.~Smiley, S.~Shah, I.~Boroushaki, A.~Tiwari, and W.~Y. Wang, ``FinQA: A dataset of numerical reasoning over financial data,'' in \emph{Proc. EMNLP 2021}, pp. 3697--3711, 2021.

\bibitem{zhu2021tatqa}
F.~Zhu, W.~Lei, Y.~Huang, C.~Wang, S.~Zhang, J.~Lv, F.~Feng, and T.-S. Chua, ``TAT-QA: A question answering benchmark on a hybrid of tabular and textual content in financial reports,'' in \emph{Proc. ACL-IJCNLP 2021}, pp. 3277--3287, 2021.

\bibitem{ding2024deep}
K.~Ding \emph{et al.}, ``Deep learning for financial market prediction: A survey of methods and applications,'' \emph{IEEE Trans. Knowl. Data Eng.}, 2024.

\bibitem{alberg2018improving}
J.~Alberg and Z.~C. Lipton, ``Improving factor-based quantitative investing by forecasting company fundamentals,'' in \emph{Proc. NeurIPS 2018 Workshop on Challenges and Opportunities for AI in Financial Services}, 2018.

\end{thebibliography}
```

**IEEE ComNetSat, 20 mục** (`paper_comnetsat_ieee.tex`)

```latex
\begin{thebibliography}{00}
\bibitem{karadas2025multimodal} F. Karadas, B. Eravci, and A. M. Ozbayoglu, ``Multimodal stock price prediction using price-series and textual market sentiment,'' \emph{Expert Systems with Applications}, vol. 265, p. 125910, 2025.
\bibitem{pei2025cross} Y. Pei, J. Cartlidge, A. Mandal, D. Gold, E. Marcilio, and R. Mazzon, ``Cross-modal temporal fusion for financial market forecasting,'' in \emph{Proc. PAIS 2025 @ ECAI 2025}, pp. 112--126, 2025.
\bibitem{koval2025multimodal} R. Koval, N. Andrews, and X. Yan, ``Multimodal language models for financial forecasting from interleaved sequences of text and time series,'' in \emph{Proc. IJCNLP-AACL 2025}, pp. 345--359, 2025.
\bibitem{bui2025transformer} N. K. H. Bui, N. D. Chien, P. Kovacs, and G. Bognar, ``Transformer encoder and multi-features Time2Vec for financial prediction,'' in \emph{Proc. EUSIPCO 2025}, pp. 801--805, 2025.
\bibitem{jin2026finsight} J. Jin, Y. Zhang, Y. Xu, H. Qian, Y. Zhu, and Z. Dou, ``FinSight: Towards real-world financial deep research,'' in \emph{Proc. ACL 2026}, pp. 1205--1220, 2026.
\bibitem{shu2026fincall} D. Shu, Y. Liu, H. Zhang, and M. Du, ``FinCall-Surprise: A large scale multi-modal benchmark for earning surprise prediction,'' in \emph{Proc. ACL 2026}, pp. 889--903, 2026.
\bibitem{li2025investorbench} H. Li \emph{et al.}, ``INVESTORBENCH: A benchmark for financial decision-making tasks with LLM-based agent,'' in \emph{Proc. ACL 2025}, pp. 1560--1578, 2025.
\bibitem{araci2019finbert} D. Araci, ``FinBERT: Financial sentiment analysis with pre-trained language models,'' \emph{arXiv preprint arXiv:1908.10063}, 2019.
\bibitem{bai2024qwen2} S. Bai \emph{et al.}, ``Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks,'' \emph{arXiv preprint arXiv:2409.12191}, 2024.
\bibitem{vaswani2017attention} A. Vaswani \emph{et al.}, ``Attention is all you need,'' in \emph{Adv. Neural Inf. Process. Syst. (NeurIPS 2017)}, vol. 30, pp. 5998--6008, 2017.
\bibitem{devlin2019bert} J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, ``BERT: Pre-training of deep bidirectional transformers for language understanding,'' in \emph{Proc. NAACL-HLT 2019}, pp. 4171--4186, 2019.
\bibitem{he2021deberta} P. He, X. Liu, J. Gao, and W. Chen, ``DeBERTa: Decoding-enhanced BERT with disentangled attention,'' in \emph{Proc. ICLR 2021}, 2021.
\bibitem{barbaresi2021trafilatura} A. Barbaresi, ``Trafilatura: A web scraping library and command-line tool for text discovery and extraction,'' in \emph{Proc. ACL 2021 System Demonstrations}, pp. 122--131, 2021.
\bibitem{lopez2022point} M. Lopez \emph{et al.}, ``Point-in-time financial database architectures for backtest overfitting prevention,'' \emph{J. Financ. Data Sci.}, vol. 4, no. 2, pp. 45--62, 2022.
\bibitem{acar2024financial} E. Acar \emph{et al.}, ``Financial time-series forecasting with deep multimodal models: A comprehensive survey,'' \emph{ACM Comput. Surv.}, vol. 56, no. 8, pp. 1--38, 2024.
\bibitem{wu2023bloomberg} S. Wu \emph{et al.}, ``BloombergGPT: A large language model for finance,'' \emph{arXiv preprint arXiv:2303.17564}, 2023.
\bibitem{chen2021finqa} Z. Chen, W. Chen, C. Smiley, S. Shah, I. Boroushaki, A. Tiwari, and W. Y. Wang, ``FinQA: A dataset of numerical reasoning over financial data,'' in \emph{Proc. EMNLP 2021}, pp. 3697--3711, 2021.
\bibitem{zhu2021tat} F. Zhu \emph{et al.}, ``TAT-QA: A question answering benchmark on a hybrid of tabular and textual content in financial reports,'' in \emph{Proc. ACL-IJCNLP 2021}, pp. 3277--3287, 2021.
\bibitem{ding2024deep} K. Ding \emph{et al.}, ``Deep learning for financial market prediction: A survey of methods and applications,'' \emph{IEEE Trans. Knowl. Data Eng.}, 2024.
\bibitem{alberg2018improving} J. Alberg and Z. C. Lipton, ``Improving factor-based quantitative investing by forecasting company fundamentals,'' in \emph{Proc. NeurIPS Workshop AI in Financial Services}, 2018.
\end{thebibliography}
```

**SCITEPRESS ICAESS, 20 mục, kiểu apalike** (`paper_icaess_scitepress.tex`)

```latex
\begin{thebibliography}{}

\bibitem[Acar et~al., 2024]{acar2024financial}
Acar, E. et~al. (2024).
\newblock Financial time-series forecasting with deep multimodal models: A comprehensive survey.
\newblock {\em ACM Computing Surveys}, 56(8):1--38.

\bibitem[Alberg and Lipton, 2018]{alberg2018improving}
Alberg, J. and Lipton, Z.~C. (2018).
\newblock Improving factor-based quantitative investing by forecasting company fundamentals.
\newblock In {\em Proc. NeurIPS Workshop AI in Financial Services}.

\bibitem[Araci, 2019]{araci2019finbert}
Araci, D. (2019).
\newblock FinBERT: Financial sentiment analysis with pre-trained language models.
\newblock {\em arXiv preprint arXiv:1908.10063}.

\bibitem[Bai et~al., 2024]{bai2024qwen2}
Bai, S. et~al. (2024).
\newblock Qwen2-VL: Enhancing vision-language model capabilities on diverse visual tasks.
\newblock {\em arXiv preprint arXiv:2409.12191}.

\bibitem[Barbaresi, 2021]{barbaresi2021trafilatura}
Barbaresi, A. (2021).
\newblock Trafilatura: A web scraping library and command-line tool for text discovery and extraction.
\newblock In {\em Proc. ACL 2021 System Demonstrations}, pages 122--131.

\bibitem[Bui et~al., 2025]{bui2025transformer}
Bui, N. K.~H., Chien, N.~D., Kovacs, P., and Bognar, G. (2025).
\newblock Transformer encoder and multi-features Time2Vec for financial prediction.
\newblock In {\em Proc. EUSIPCO 2025}, pages 801--805.

\bibitem[Chen et~al., 2021]{chen2021finqa}
Chen, Z., Chen, W., Smiley, C., Shah, S., Boroushaki, I., Tiwari, A., and Wang, W.~Y. (2021).
\newblock FinQA: A dataset of numerical reasoning over financial data.
\newblock In {\em Proc. EMNLP 2021}, pages 3697--3711.

\bibitem[Devlin et~al., 2019]{devlin2019bert}
Devlin, J., Chang, M.-W., Lee, K., and Toutanova, K. (2019).
\newblock BERT: Pre-training of deep bidirectional transformers for language understanding.
\newblock In {\em Proc. NAACL-HLT 2019}, pages 4171--4186.

\bibitem[Ding et~al., 2024]{ding2024deep}
Ding, K. et~al. (2024).
\newblock Deep learning for financial market prediction: A survey of methods and applications.
\newblock {\em IEEE Trans. Knowl. Data Eng.}

\bibitem[He et~al., 2021]{he2021deberta}
He, P., Liu, X., Gao, J., and Chen, W. (2021).
\newblock DeBERTa: Decoding-enhanced BERT with disentangled attention.
\newblock In {\em Proc. ICLR 2021}.

\bibitem[Jin et~al., 2026]{jin2026finsight}
Jin, J., Zhang, Y., Xu, Y., Qian, H., Zhu, Y., and Dou, Z. (2026).
\newblock FinSight: Towards real-world financial deep research.
\newblock In {\em Proc. ACL 2026}, pages 1205--1220.

\bibitem[Karadas et~al., 2025]{karadas2025multimodal}
Karadas, F., Eravci, B., and Ozbayoglu, A.~M. (2025).
\newblock Multimodal stock price prediction using price-series and textual market sentiment.
\newblock {\em Expert Systems with Applications}, 265:125910.

\bibitem[Koval et~al., 2025]{koval2025multimodal}
Koval, R., Andrews, N., and Yan, X. (2025).
\newblock Multimodal language models for financial forecasting from interleaved sequences of text and time series.
\newblock In {\em Proc. IJCNLP-AACL 2025}, pages 345--359.

\bibitem[Li et~al., 2025]{li2025investorbench}
Li, H. et~al. (2025).
\newblock INVESTORBENCH: A benchmark for financial decision-making tasks with LLM-based agent.
\newblock In {\em Proc. ACL 2025}, pages 1560--1578.

\bibitem[Lopez et~al., 2022]{lopez2022point}
Lopez, M. et~al. (2022).
\newblock Point-in-time financial database architectures for backtest overfitting prevention.
\newblock {\em Journal of Financial Data Science}, 4(2):45--62.

\bibitem[Pei et~al., 2025]{pei2025cross}
Pei, Y., Cartlidge, J., Mandal, A., Gold, D., Marcilio, E., and Mazzon, R. (2025).
\newblock Cross-modal temporal fusion for financial market forecasting.
\newblock In {\em Proc. PAIS 2025 @ ECAI 2025}, pages 112--126.

\bibitem[Shu et~al., 2026]{shu2026fincall}
Shu, D., Liu, Y., Zhang, H., and Du, M. (2026).
\newblock FinCall-Surprise: A large scale multi-modal benchmark for earning surprise prediction.
\newblock In {\em Proc. ACL 2026}, pages 889--903.

\bibitem[Vaswani et~al., 2017]{vaswani2017attention}
Vaswani, A. et~al. (2017).
\newblock Attention is all you need.
\newblock In {\em Advances in Neural Information Processing Systems (NeurIPS 2017)}, volume~30, pages 5998--6008.

\bibitem[Wu et~al., 2023]{wu2023bloomberg}
Wu, S. et~al. (2023).
\newblock BloombergGPT: A large language model for finance.
\newblock {\em arXiv preprint arXiv:2303.17564}.

\bibitem[Zhu et~al., 2021]{zhu2021tatqa}
Zhu, F. et~al. (2021).
\newblock TAT-QA: A question answering benchmark on a hybrid of tabular and textual content in financial reports.
\newblock In {\em Proc. ACL-IJCNLP 2021}, pages 3277--3287.

\end{thebibliography}
```


### 3.9 Chỗ mâu thuẫn và số không truy được nguồn

**a) Paper và proposal so với những gì phát hiện sau đó**

| Paper / proposal nói | Sau đó | Nguồn |
|---|---|---|
| 1.226/1.226 kỳ BCTC cân đối 100%, "sạch 100%" | 281/1.226 dòng (23%), 31/48 mã lẫn đơn vị ở các cột `*_ty_vnd`. Ghi chú 16/10 nói phép kiểm A = L + E không thấy được lỗi này. Ghi chú đó đếm theo cách khác ra 173/1.226 kỳ, 25 mã, và nói ngân hàng không bị; file `.txt` lại ghi 196 dòng lỗi là của ngân hàng. **Hai cách đếm chưa thống nhất**, nên báo cáo cần ghi rõ dùng số nào (`Project_proposal.md` dùng 281). Số OCR khớp Vietcap API chỉ 40–90% tuỳ trường | `BCTC_Crawler/Lỗi dữ liệu BCTC lẫn đơn.txt`; memory `bctc-data-quality-and-feature-selection.md` |
| Số BCTC dùng được làm đầu vào | 0/22 đặc trưng số qua cổng FDR; head 1 không dùng BCTC số. Fact sheet head 2 dùng số Vietcap API, khớp 98–100% (T-013) | memory trên; `Project_proposal.md`; `task_board.md` |
| PostgreSQL `financial_reports_quarterly` 1.226 dòng là kho chính | Ghi chú 16/10 nói 3 bảng BCTC cũ đã bị xoá theo yêu cầu người dùng. Chưa truy vấn DB để xác nhận | memory trên |
| ESG 1.916 đoạn trích, kiểm 152/152 | Lấy mẫu 20 dòng: 25/66 ý sai (38%), chủ yếu số HĐQT; trích dẫn nguyên văn đúng trang 5/5 | `task_board.md` T-009 |
| 28.321 bài tin train-ready | Yêu cầu nạp DB 14/10 đã dùng bản V2.1: 18.485 bài train-ready, 39.397 bài canonical | minipc `ORIGINAL_REQUEST.md` |
| 75.672 mẫu | Bảng train cuối 79.676 dòng | `BAO_CAO_CHINH.md` |
| "We release... open-source" | [KHÔNG THẤY] bản phát hành công khai. Chưa kiểm repo GitHub có công khai không | |

**b) Mâu thuẫn ngay trong tài liệu**

- 14:45 được gọi là "market close" ở phần vĩ mô, còn 15:00 được gọi là "market close" ở phần tin tức.
- "Leakage-Free" ở 4 bản, "Leakage-Resistant" ở bản ComNetSat. README ghi việc đổi tên là chủ ý.
- "14 Point-in-Time macroeconomic series" (bản IEEE) so với 12 biến. `Data.md` ghi file có 14 cột; chưa rõ 2 cột còn lại là gì.
- Bản IEEE dùng tên file `macro_pit.parquet`, `bctc_multimodal.parquet`, `train_news_v2.parquet`; `Data.md` và bản Markdown dùng `macro_features_pit.parquet`, `bctc_multimodal_dataset.parquet`, `train_ready_useful_news_v2.parquet`.
- "Four degraded series" nhưng chỉ nêu 2 nhóm (tỷ giá SBV, giá xăng). Khớp với 16 → 12 biến nếu mỗi nhóm có nhiều cột.
- +0,0751 ở Bảng 2 ghi là "Leaked / Lookahead", nhưng lời văn nói do chuỗi dữ liệu hỏng.
- 93,26% là tỷ lệ trên 5.783 trang không có lớp chữ, không phải trên 37.765 trang. 14,1 giờ GPU trùng với phép tính 210 × (1 − 0,9326) ≈ 14,15, nên có thể là số tính ra chứ không phải số đo (suy luận của tôi).
- MD&A "99,4% (1.214 filings)": 1.214/1.226 = 99,0%. `Data.md` ghi 1.214/1.215 = 99,9%.
- `Data.md` §5.1 ghi "48 mã × 24 quý = 1.226": phép nhân ra 1.152.
- "8 nhóm × 5 yếu tố" là 40 ô, nhưng báo 1.888 ô. Nguồn cũng ghi vậy, chưa rõ chiều còn lại.
- `Data.md` §3.3 đề "Bảng 18 Cải Tiến" nhưng chỉ có 10 dòng; bản đủ 18 điểm ở `OHLCV_MACRO_Process/00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md` §8.
- `Data.md` §7.4 ghi file train-ready "55 cột", trong khi nơi khác ghi 78 cột; 55 cột là của `enriched_news_v2.parquet`.
- `Data.md` ghi `sp500_ret1d_overnight` "chỉ dùng báo cáo đối chuẩn, cấm rò rỉ vào suy luận", nhưng biến này vẫn tính trong 12 biến sạch.
- Paper tự nhận "the first" nhưng không có đối chiếu nào chứng minh.

**c) Số và chi tiết không truy được nguồn** [KHÔNG THẤY]

Đã tìm trong mã và tài liệu quy trình (không tìm trong file dữ liệu): PC1 `Final_Capstone/Capstone_Project_FPT/` trừ `paper/`, và `BCTC_Crawler/` (`financial_pipeline`, `BCTC_Process`, `scripts`); minipc `Script_auto_crawl/`, `finstar/` cho hai mục đầu.

| Chi tiết trong paper | Kết quả tìm |
|---|---|
| `crawler_state.db` (SQLite theo dõi crawler) | 0 file, cả PC1 và minipc |
| "rotating residential proxy pools" | 0 file, cả PC1 và minipc |
| "bounding-box quadrant" của evidence unit | 0 file. DDL trong `Data.md` chỉ có `pdf_page_index` |
| 79.515 job đã ghi | 0 kết quả khớp |
| "82,4% OCR" (cân đối thô) | 0 kết quả khớp |
| 618,4 ms, 42,1 ms | 0 kết quả khớp |
| 1.840 lô/giây | 0 kết quả khớp |
| 1.509 PDF filings | 0 kết quả khớp theo nghĩa số file (có số 1.509 nhưng là "1.509 từ", không liên quan) |

**Truy được nguồn:** Bảng 1 và 89/1.888 ô (`00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md`); so sánh với Gemma-3-Vision (`BCTC_Process`); `OLLAMA_NUM_PARALLEL` (có trong code và tài liệu BCTC).

Đề xuất: không đưa các số ở bảng c vào báo cáo cho tới khi nhóm chỉ ra nguồn.

### 3.10 `Data.md`: nội dung chính

`README.md` của repo chỉ có một dòng tiêu đề. `Data.md` (46 KB, tiếng Việt) là tài liệu mô tả dữ liệu đầy đủ nhất. Tiêu đề: "FinSTAR: Hệ Thống Hồ Dữ Liệu Đa Phương Thức & Kiến Trúc Tri Thức Định Lượng (Knowledge OS Data Master)". Trạng thái tự ghi: "PRODUCTION READY & HARDENED".

**Mục lục:** 1 Tổng quan kiến trúc và 5 nguyên tắc; 2 Danh mục 48 doanh nghiệp (**danh sách lệch JSON**, xem mục 5); 3 OHLCV; 4 Vĩ mô; 5 BCTC; 6 BCTN và ESG; 7 Tin tức; 8 Hợp nhất đa phương thức; 9 Danh mục file và DDL PostgreSQL; 10 Hướng dẫn kiểm định (mục 10.3 có chuỗi kết nối chứa mật khẩu, không chép).

**21 đặc trưng kỹ thuật (`features_z.npy`):** `ret_1d`, `ret_5d`, `ret_20d`, `volatility_20d`, `volume_ratio_20d`, `high_low_spread`, `close_to_high`, `close_to_low`, `hit_up5`, `hit_down5`, `obi5`, `szr5`, `dist_hi252`, `dist_lo252`, `rsi_14`, `beta_60d`, `skew_20d`, `kurt_20d`, `turnover_rate_20d`, `price_band_pos`, `is_distressed_ticker`.

**12 biến vĩ mô:** `brent_usd`, `brent_ret5`, `brent_ret20`, `dxy_index`, `dxy_ret5`, `us10y_yield`, `us10y_diff5`, `vcb_usd_vnd`, `vcb_ret5`, `sp500_ret1d_overnight`, `interbank_rate_proxy`, `macro_stress_index`.

**9 giai đoạn xử lý tin:**
1. Thu 78.006 URL, chuẩn hoá URL, jitter 0,5–1,2 giây.
2. Bộ tách HTML 4 tầng, đạt 99,4%.
3. Lọc LLM bản 1 (Format A): phát hiện lỗi từ chối nhầm làm mất thông tin.
4. Gom cụm Jaccard 5-gram thất bại (2 bài cùng sự kiện chỉ giống 0,2865).
5. Format B: tóm tắt 100% bài kể cả bài bị từ chối, song ngữ.
6. Thu phạm vi về 2020–nay; benchmark trên RTX 4060: BKAI SBERT margin gap +0,4372, FinBERT +0,3904, PhoBERT và ModernBERT chỉ +0,01.
7. Làm giàu offline: dọn 666 nghìn ký tự sidebar, sửa 1.504 ca nhầm EBT và EAT, gắn 46 nghìn số liệu với câu nguồn.
8. NLI 2 model trên 58 nghìn bài; 61.788 đoạn số liệu.
9. Lọc 2 vòng từ 36.048 còn 28.321 bài, trung bình 3.350 ký tự.

**Tần suất và điểm khoá thời gian [NGUỒN]:**

| Trục | Tần suất | Khoá | Thời điểm dùng được | Đầu ra cho model |
|---|---|---|---|---|
| OHLCV | Ngày | (ticker, date) | Sau 15:00 ngày T | Patch 60 phiên [6, 10, 5] → [6, 1536] |
| Vĩ mô | Ngày / kỳ | date | Sau 14:45 ngày T | 12 số Z-score → [1, 1536] |
| BCTC | Quý | (ticker, quarter) | Ngày nộp, sau quý 30–45 ngày | Bảng số + MD&A → [N_bctc, 1536] |
| BCTN và ESG | Năm | (ticker, year) | Ngày công bố (tháng 3–4) | Tier 1 + Tier 2 → [N_esg, 1536] |
| Tin tức | Sự kiện | (ticker, date) | Tin sau 15:00 dời sang ATO T+1 | Token tóm tắt + 10 số |

**Danh mục file chính:**

| Phân hệ | File | Quy mô |
|---|---|---|
| OHLCV | `ohlcv/out/ohlcv_clean.csv` | 80.832 dòng × 35 cột |
| OHLCV | `ohlcv/out/windows.npy`, `features_z.npy`, `labels.npy` | 75.672 × 60 × 5; 75.672 × 21; 75.672 × 1 |
| Vĩ mô | `macro/out_macro/macro_features_pit.parquet` | 1.684 dòng × 14 cột |
| BCTC | `BCTC_Done/bctc_multimodal_dataset.parquet` | 1,38 MB, 1.226 dòng |
| BCTN/ESG | `data/esg_addon.parquet` | 1,69 MB, 283 dòng × 41 cột |
| BCTN/ESG | `data/annual_report_evidence_features.parquet` | 1,56 MB, 283 dòng × 12 cột |
| BCTN/ESG | `data/evidence_units.jsonl` | 3,45 MB, 1.916 dòng |
| Tin | `data/train_ready_useful_news_v2.parquet` | 28.321 dòng × 78 cột |
| Tin | `data/enriched_news_v2.parquet` | 61.173 dòng × 55 cột |

**Bảng PostgreSQL trong DDL:** `financial_reports_quarterly`, `esg_metrics_yearly`, `esg_addon` (+ view `finstar.esg_addon`), `esg_evidence_units`, `esg_audit_discrepancies`.

**Phân công BCTC [NGUỒN]:** `PC_Bang` 22 mã, `Lap_Nam` 26 mã, `PC_Tuan` crawler và kiểm dữ liệu.

---

## 4. Thay đổi đề tài so với ban đầu

So `FinStar_Project_Propasal.docx` (12/10/2026) với `Project_proposal.md` và `BAO_CAO_CHINH.md` (cập nhật 30/10/2026). Dòng đầu `Project_proposal.md` còn ghi "Last updated 2026-10-21" nhưng Changelog đã chạy tới 30/10.

### 4.1 Bảng so sánh

| Khía cạnh | Proposal 12/10 | Giữa chừng | Hiện tại |
|---|---|---|---|
| **Đề tài** | Transformer đa nhiệm dự báo xu hướng, sinh giải trình có bằng chứng | README minipc (cũ nhất): "Multi-Task Decoder-Only Transformer for Hybrid Data (Time-Series, Financial-Text, ESG)" | Dự báo mã so với thị trường + lời giải thích tiếng Việt có kiểm chứng, **hai head tách rời** |
| **Câu hỏi dự báo** | Giá có tăng trong 5 phiên không | Up/Down/Flat so với thị trường | Mã **mạnh hơn hay yếu hơn thị trường**. 28/10 chốt: không dự đoán thị trường chung |
| **Phạm vi mã** | 48 mã HOSE và HNX | | 48 mã HOSE. `Stock_universe.json` không có trường sàn. Một số mã từng chuyển sàn trong giai đoạn dữ liệu (VND, ACB, DGC, LPB, SHB, VIB, theo `01_THAY_DOI_DU_LIEU_V4.md`) |
| **Kỳ hạn** | 5 phiên | | **Vẫn 5 phiên.** 21/10 có cân nhắc 1 ngày nhưng giữ 5. MHQc học 5 kỳ hạn (1–5 phiên) nhưng chấm ở 5 phiên |
| **Nhãn** | Nhị phân: y = 1 nếu lợi suất 5 phiên dương. Theo giá tuyệt đối | Bản v2, v3: 3 lớp theo lợi suất vượt, ngưỡng cố định ±1 điểm %, giá vnstock | Bản v4: lợi suất vượt = lợi suất 5 phiên của mã − **trung vị 48 mã cùng ngày**. ĐI NGANG nếu \|excess\| < 0,270749 × σ × √5, σ là độ lệch chuẩn 60 phiên của phần lợi suất riêng. Giá `adj_close_pit`. Tỷ lệ TĂNG 37%, GIẢM 36%, ĐI NGANG 27%. **Không còn ngưỡng ±1%** |
| **Đầu ra head 1** | Một xác suất P(UP) | 3 xác suất | Điểm xếp hạng trong ngày (trung bình 5 kỳ hạn, 5 seed), hiệu chỉnh logistic 3 lớp, nhãn = lớp xác suất cao nhất. Thực tế chỉ ra UP và DOWN |
| **Kiến trúc** | **Một** Qwen decoder-only dùng chung, hai nhánh, token DECISION | T1: Qwen đọc số qua soft token và đọc fact sheet, vừa dự báo vừa giải thích. Có thêm T0, T3a, T3b, T4 | **Hai head tách rời**, chỉ nối qua file dự đoán |
| **Model head 1** | Qwen2.5-1.5B + MLP | 19/10: thi tuyển LSTM, GRU, TCN, PatchTST, iTransformer, mô hình nền tảng | **MHQc:** LightGBM 5 kỳ hạn × 5 seed, 79 cột. Bản live `MHQc_live` 65 cột. Không dùng LLM |
| **Model head 2** | Qwen2.5-1.5B-Instruct, QLoRA 4-bit | Thang 0,5B → 1,5B → 3B → 7B | Qwen2.5-1.5B, bf16, LoRA r 16, alpha 32, Unsloth. `q15b_ck1872` chạy live; `ck800` là bản đã test |
| **Huấn luyện** | Chung: BCE + cross-entropy | T1 chung | Riêng từng head |
| **Đầu vào head 1** | Giá + BCTC + vĩ mô + ESG + tin | 7 nhóm token: tech, trade, esg, media, bctc, macro, cal | Kỹ thuật 22, giao dịch 6, tin 18, vĩ mô 15, lịch 3, ngành 1 (bản live). **Bỏ ESG và BCTC số.** Sổ lệnh và khối ngoại chỉ dùng `no_ob` hoặc `ob_lag1` vì chưa công bố lúc 14:45 |
| **Đầu vào head 2** | Prefix số + văn bản + nhãn dự đoán | | **Chỉ chữ:** fact sheet + câu kịch bản theo nhãn head 1 |
| **Chỉ số chính** | MCC; bằng chứng hỗ trợ, độ đúng số, trích dẫn, mâu thuẫn | MCC, macro-F1, IC | Head 1: **AUC UP/DOWN** + IC. Head 2: **C1–C7**, ROUGE-L, bge-m3 |
| **Đối chứng** | Lớp đa số, động lượng, Logistic, XGBoost, LSTM, PatchTST, text + XGBoost | Baseline LightGBM, logistic | LightGBM. Lưới 324 run chuỗi thời gian hoà LightGBM |
| **Chia tập** | Theo thời gian, cuốn chiếu | train / val / test | train 02/01/2020–31/12/2024 (59.889), val 09/01–30/06/2025 (5.358), test 08/07/2025–16/09/2026 (13.959), embargo 470 dòng. 3 fold dev (F2023, F2024, Fval). Khoảng tin cậy bootstrap khối 5 phiên |
| **Mốc thời gian** | Vĩ mô 14:45, tin 15:00 | | Mọi dữ liệu phải có trước 14:45 |
| **Kiểm chứng giải trình** | Bộ kiểm chứng sau sinh, có từ chối | C1–C7 | Bộ E3: trượt C2, C3 hoặc C4 thì thay bằng câu từ chối |
| **Dữ liệu train** | 75.672 mẫu, 5 kho đặc trưng | `finstar_train_ready` v1–v5, gói nhóm v2, v3 | `ready_to_train_v4_4`, 79.676 dòng, GT v12 |
| **Đánh giá cuối** | Đánh giá cuốn chiếu | | Đóng băng rồi test **một lần**: head 1 AUC 0,520 [0,497; 0,544]; head 2 ck800 C1–C7 97,4%. ck1872 không có số test |
| **Sản phẩm** | FastAPI + Streamlit; 8 GB VRAM; p95 < 500 ms | | Web FinSTAR Console trên minipc; live benchmark từ 22/10 với 4 hệ so. [KHÔNG THẤY] số đo p95 trong tài liệu đã đọc |

Mã hoá nhãn hiện tại: `label_direction` −1 FLAT / 0 DOWN / 1 UP.

### 4.2 Các mốc đổi hướng

| Ngày | Việc | Nguồn |
|---|---|---|
| 17/09/2026 | Literature Review (theo tên file) | tên file |
| 06/10, 12/10 | Proposal bản backup, bản chính | ngày file |
| 13/10 | Bản nháp data paper | ngày PDF |
| 14–16/10 | Chọn đặc trưng BCTC: 0/22 qua cổng. Số BCTC chuyển sang Vietcap API | memory BCTC |
| 19/10 | `WORK_SPLIT_V2.md`: bỏ LLM lớn, LLM tối đa 3B, thi tuyển bộ mã hoá số | minipc |
| 21/10 | Báo cáo Mixed Frequency; nhãn v4; tách head, chia train 4 máy; T1 `v4_run1` là lần T1 chung cuối (MCC inner 0,0235) | `task_board.md` T-016, T-021 |
| 22/10 | Live benchmark bắt đầu | `BAO_CAO_CHINH.md` |
| 25/10 | Head 1 MHQc chấm test một lần | `BAO_CAO_CHINH.md` |
| 27/10 | Head 2 test một lần; phát hiện lỗi tên lớp T-032 | `task_board.md` |
| 28/10 | Chỉ giữ "mã so với thị trường"; đổi LoRA live sang ck1872 | `BAO_CAO_CHINH.md` |

### 4.3 Vì sao đổi

1. **Mô hình chung thua LightGBM.** Trên data v2, MCC val: T1 0,059, LightGBM 0,107, chênh −0,048 [−0,079; −0,019]. Khả năng phân biệt tăng/giảm của T1 trên val là 0,477, không hơn đoán bừa (`process_phases/12`).
2. **Nhãn cũ đo sai.** FLAT ±1% gần như chỉ đo mã ít dao động (35,6 → 17,9% theo vol20); đếm 5 dòng thay vì 5 phiên (35 mẫu); giá vnstock lệch `adj_close_pit` trung vị 0,71 điểm % ở ngày cuối test; hằng số co giãn tính cả trên test (`01_THAY_DOI_DU_LIEU_V4.md`).
3. **BCTC số không có tín hiệu.** Hai lần chọn đặc trưng, dù đổi nguồn và kỳ hạn, đều 0 đặc trưng qua cổng (memory BCTC).
4. **Tin không thêm tín hiệu chiều 5 phiên.** Ablation: tin khoảng −0,001; dòng tiền khối ngoại và sổ lệnh −0,012; vĩ mô −0,005 (`Seperate_task/ablation/RESULTS.md`).
5. **Tín hiệu vốn yếu.** Đổi model không tăng metric; `Project_proposal.md` ghi "Hoà thì ghi đúng là hoà".

### 4.4 Câu hỏi nghiên cứu ban đầu giờ ra sao

| CH | Câu hỏi | Trạng thái |
|---|---|---|
| CH1 | Giá gốc, giá điều chỉnh hay lợi suất điều chỉnh tốt hơn | [KHÔNG THẤY] thí nghiệm so 3 biểu diễn trong tài liệu đã đọc. Nhãn v4 dùng `adj_close_pit` vì đo đúng thời điểm, không phải vì kết quả so. Cần nhóm xác nhận |
| CH2 | BCTC, BCTN, tin có thêm giá trị dự báo không | Gần như không: BCTC số 0/22; chữ fact sheet không thêm khả năng dự báo chiều (`process_phases/13`); tin khoảng −0,001; ESG số không dùng. Các nguồn này vẫn có ích cho **giải thích** ở head 2 |
| CH3 | Đa nhiệm có tốt hơn đơn nhiệm không | Bản đa nhiệm đã thử (T1) thua LightGBM ở dự báo, nên nhóm chuyển sang tách head. **Không có phép so đầy đủ:** chấm head 2 của T1 `v4_run1` đã huỷ (T-007) |

---

## 5. Danh sách 48 mã theo 10 nhóm

Nguồn chuẩn: `Stock_universe.json`. Tổng 48 mã, không trùng; danh sách phẳng khớp tổng các nhóm. Tên tiếng Anh lấy từ paper.

| # | Nhóm (JSON) | Tên tiếng Anh (paper) | Số mã | Mã |
|---|---|---|---|---|
| 1 | Ngân hàng | Banking | 12 | VCB, BID, CTG, TCB, MBB, ACB, VPB, HDB, STB, VIB, SHB, LPB |
| 2 | Bất động sản & Xây dựng | Real Estate & Infrastructure | 7 | VHM, VIC, VRE, KDH, PDR, DXG, KBC |
| 3 | Thép & Vật liệu cơ bản | Steel & Materials | 3 | HPG, HSG, NKG |
| 4 | Công nghệ & Bán lẻ | Technology & Retail | 4 | FPT, MWG, FRT, PNJ |
| 5 | Hàng tiêu dùng & Thực phẩm | Consumer Goods & Agriculture | 3 | VNM, MSN, SAB |
| 6 | Năng lượng & Dầu khí | Energy & Utilities | 4 | GAS, PLX, POW, PVD |
| 7 | Hóa chất & Phân bón | Chemicals & Fertilizers | 3 | DGC, DCM, DPM |
| 8 | Vận tải biển & Hàng không | Logistics & Aviation | 3 | GMD, HAH, VJC |
| 9 | Chứng khoán | Securities | 3 | SSI, VND, VCI |
| 10 | Nhóm xử lý Survivorship Bias (Từng thuộc top vốn hóa/VN30, từng khủng hoảng/sa sút/bị loại) | Restructuring & Distressed Cases | 6 | NVL, HAG, BVH, SBT, CII, ITA |

Đối chiếu tự động: danh sách mã ở mục 2.1 của paper **khớp** JSON 48/48.

**Danh sách trong `Data.md` §2 khác JSON, không dùng:**
- Có trong `Data.md`, không có trong JSON: BCM, GVR, HCM, HDC, KDC, NLG, PVS, REE, TPB.
- Có trong JSON, không có trong `Data.md`: FRT, GMD, HAH, NKG, SAB, VCI, VJC, VND, VRE.
- `Data.md` ghi 47 mã HOSE, 1 mã HNX (PVS).

Nhóm thứ 10 (6 mã) không phải một ngành. Đây là nhóm giữ lại có chủ ý để chống thiên kiến sống sót, gồm các mã từng thuộc nhóm vốn hoá lớn hoặc VN30 rồi khủng hoảng, sa sút hoặc bị loại.

---

## 6. Báo cáo Mixed Frequency Multimodal Transformer

### 6.1 Thông tin

- **File:** `New_method_training/FinSTAR_Mixed_Frequency_Multimodal_Transformer_Report.docx`.
- **Tiêu đề:** "Dữ liệu đa tần suất & Transformer hai Head: Phân tích FinSTAR V2, đối chiếu nghiên cứu và đề xuất thiết kế mô hình dự đoán - giải thích". Báo cáo kỹ thuật, 21/10/2026, dữ liệu `finstar_train_table_v2.parquet`.
- **Nguồn gốc:** siêu dữ liệu ghi "generated by python-docx", chân trang "FINSTAR / TECHNICAL RESEARCH NOTE". `New_method_training/task_board.md` mục A2 gọi đây là **"góp ý của ChatGPT"**. Vì vậy khi viết báo cáo nên coi đây là góp ý bên ngoài, không phải kết quả của nhóm, và kiểm lại trích dẫn trước khi dùng.
- **Một hình:** `word/media/image1.png` (116 KB), Hình 2 trong báo cáo: 5 đầu vào (OHLCV 60 phiên, BCTC số theo quý, News theo timestamp, ESG/BCTN theo năm, Macro PIT) → 5 encoder → Age-aware Gated Fusion / Cross-Attention → Head 1 (Up/Down/Flat + xác suất) và Evidence Selection → Head 2 (giải thích có bằng chứng).

### 6.2 Ý nào được dùng, ý nào bỏ

Phần "Quyết định của nhóm" lấy từ `New_method_training/task_board.md` A2. Phần "Không thấy dấu vết" do tôi tìm: tài liệu `.md` trong `Training_model/process_phases`, `Process_phases`, `New_method_training`; code `.py` trong `Training_model/` (`head1`, `t1`, `finstar_train`, `data_v4`, `FinSTAR_data_v4/encoders`) và `New_method_training/Seperate_task/` (`laptop_head1`, `laptop_head1_xs`, `b2`). Không tìm ở các thư mục khác.

**Nhóm quyết định lấy:**

| Ý | Kết quả | Bằng chứng |
|---|---|---|
| Lưu `label_abs_5d` làm cột phụ | Có cột, **chỉ lưu, không train** | `01_THAY_DOI_DU_LIEU_V4.md` §3 |
| Không đưa lời giải thích vào head 1 | Thành luật cấm: `explanation_vi`, `kich_ban`, `gt_*` không được làm đầu vào | `CLAUDE.md` |
| Thử BCTC dạng "vừa công bố" | Ghi là lấy, nhưng [KHÔNG THẤY] kết quả thử. Head 1 cuối không có BCTC | tìm "vừa công bố": 0 kết quả |

**Nhóm quyết định bỏ:**

| Ý | Lý do |
|---|---|
| "So với VN-Index" | Sai: mốc là trung vị 48 mã |
| Nhãn giá tuyệt đối làm nhãn chính | 62% mẫu cùng chiều với số đông mã cùng ngày, và val chỉ có 114 ngày |
| Làm tin trước (E4: embedding tin + gated fusion) | Không làm |
| Thử lại ESG/BCTC số (E1, E2) | BCTC đã trượt cổng; nhóm `esg`, `bctc` sau đó bị cấm ở head 1 |

**Thực tế có làm, khớp với báo cáo:**

| Ý | Thực tế |
|---|---|
| Train head 1 trước, head 2 theo dự đoán head 1, không dùng nhãn tương lai khi suy luận | Đúng hướng này: 2 head tách, head 2 nhận kịch bản theo nhãn dự đoán + fact sheet. Lý do chính còn đến từ việc T1 thua LightGBM |
| Bài toán 3 lớp, phải so với lớp đa số, không nhìn accuracy đơn lẻ | Có, nhưng thước đo chính cuối cùng là AUC UP/DOWN |
| Mốc chia tập và embargo 5 phiên | Giữ nguyên, ngày trùng với `BAO_CAO_CHINH.md` |
| Phân vai PC train, mini PC giữ DB và lịch chạy | Khớp thực tế |
| Tính phí khi đánh giá tín hiệu giao dịch | Chênh nhóm cao − thấp +0,17 điểm % / 5 phiên, nhỏ hơn phí khoảng 0,4% |

**Không thấy dấu vết, coi như không dùng:**

| Ý | Kết quả tìm |
|---|---|
| Age-aware gated fusion, cross-attention (E6) | 0 file tài liệu, 0 file code của dự án. Chữ `gated` chỉ có trong `b2/unsloth_compiled_cache`, là mã do thư viện Unsloth sinh ra |
| Đặc trưng delta, event, age cho BCTC và ESG | Không có trong code head; `event_mask`, `age_days` 0 file. Chỗ gần nhất: `laptop_head1_xs/run_patterns.py` có 2 pattern E8, E9 dùng loại tin `earnings_release` (tốt, xấu). Đây là loại tin, không phải đặc trưng BCTC. Phép thử pattern **không đạt** (1/3 fold), `NHAT_KY_LAPTOP.md` §26b |
| `multilingual-e5-base`, `Qwen3-Embedding-0.6B` | 0 file |
| CatBoost (E0) | 0 file; dùng LightGBM |
| TimeXer, Temporal Fusion Transformer làm kiến trúc | 0 file |
| Ma trận thí nghiệm E0–E6 | Thay bằng ablation 6 nhóm cột (T-029) |

**Dùng theo cách khác:**
- **bge-m3:** báo cáo đề xuất làm phương án 2 cho ESG/BCTN dài. Thực tế dùng để gom cụm tin (v3), thử chữ trong LightGBM (`process_phases/13`, không tăng có ý nghĩa) và chấm head 2.
- **Chọn bằng chứng:** báo cáo đề xuất truy xuất evidence theo từng dự đoán. Thực tế head 2 dùng fact sheet dựng sẵn. Phương án A (cho head 2 nhận thêm xác suất MHQc và ý kiến theo nguồn) không đạt: C1–C7 98,0% → 89,0% (T-030).

**Số liệu của báo cáo đã lỗi thời hoặc lệch:** báo cáo mô tả V2 có 267 báo cáo ESG riêng biệt, trong khi proposal ghi 283; bảng nhãn ±1% không còn áp dụng từ v4.

### 6.3 Tài liệu tham khảo của báo cáo

Lấy từ bảng mục 10 và danh sách liên kết trong file docx. Đối chiếu số thứ tự theo tên bài. Chỉ [1], [3], [7] đã kiểm Crossref (khớp Koval et al.); các mục khác chưa kiểm.

| # | Theo báo cáo | Link |
|---|---|---|
| 1 | Koval et al. (2024), Textual & Tabular Forecasting | https://aclanthology.org/2024.findings-emnlp.486/ |
| 2 | Pei et al. (2025), Cross-Modal Temporal Fusion | https://arxiv.org/html/2504.13522 |
| 3 | Koval et al. (2025), Multimodal Language Models | https://aclanthology.org/2025.ijcnlp-long.54/ |
| 4 | Wang et al. (2024), TimeXer | https://proceedings.neurips.cc/paper_files/paper/2024/hash/0113ef4642264adc2e6924a3cbbdf532-Abstract-Conference.html |
| 5 | Lim et al. (2021), Temporal Fusion Transformers | https://www.sciencedirect.com/science/article/pii/S0169207021000637 |
| 6 | Che et al. (2018), GRU-D Missing Values | https://www.nature.com/articles/s41598-018-24271-9 |
| 7 | Koval et al. (2024), Comparing Financial Reports | https://aclanthology.org/2024.findings-eacl.34/ |
| 8 | FinMultiTime (2025), Four-modal financial dataset | https://arxiv.org/html/2506.05019 |
| 9 | ESG ratings disclosures (2024), Market reactions | https://www.sciencedirect.com/science/article/pii/S221463502400090X |
| 10 | Jain & Wallace (2019), Attention is not Explanation | https://aclanthology.org/N19-1357/ |
| 11 | Deep Learning on Mixed Frequency Data (2023) | https://doi.org/10.1002/for.3003 |
| 12 | multilingual-e5-base, model card | https://huggingface.co/intfloat/multilingual-e5-base |
| 13 | BGE-M3, model card | https://huggingface.co/BAAI/bge-m3 |
| 14 | Qwen3-Embedding-0.6B, model card | https://huggingface.co/Qwen/Qwen3-Embedding-0.6B |

### 6.4 Nội dung báo cáo, chép nguyên văn

**FINSTAR  •  MULTIMODAL AI  •  VIETNAM EQUITY**

**Dữ liệu đa tần suất &**

Transformer hai Head

Phân tích FinSTAR V2, đối chiếu nghiên cứu và đề xuất thiết kế mô hình dự đoán - giải thích

BÁO CÁO KỸ THUẬT  |  21/10/2026  |  Nguồn dữ liệu: finstar_train_table_v2.parquet

> KẾT LUẬN ĐIỀU HÀNH: Không cần tái tạo toàn bộ dữ liệu. Ưu tiên kiểm tra lại định nghĩa nhãn, giữ kỷ luật Point-in-Time, thêm biến thay đổi/sự kiện/độ tuổi cho BCTC và ESG, sau đó thử frozen text embedding + gated fusion cho News. Chỉ nâng cấp cross-attention khi ablation chứng minh có lợi.


#### Tóm tắt các phát hiện chính

- Tần suất khác nhau (OHLCV ngày, BCTC quý, ESG/BCTN năm) không phải lỗi dữ liệu. Vấn đề là sự sẵn có theo thời điểm công bố, mức thay đổi và cơ chế để mô hình hiểu thông tin cũ/mới.
- Nhãn label_direction trong V2 dựa trên excess_return_5d (so với VN-Index), không đồng nghĩa Up/Down/Flat của giá tuyệt đối. Khoảng 36,4% mẫu sẽ khác nhãn nếu định nghĩa lại theo lợi suất giá tuyệt đối với cùng ngưỡng ±1%.
- Văn bản explanation_vi chứa nhãn gần như ở mọi mẫu. Nếu đưa embedding của chính phần giải thích mục tiêu vào Head 1 sẽ tạo label leakage; phải tách input evidence khỏi output explanation.
- Thiết kế khuyến nghị: OHLCV làm nhánh chính; BCTC, ESG, news, macro có encoder riêng; fusion theo độ mới và tính sẵn có; Head 1 dự đoán, Head 2 sinh giải thích dựa trên bằng chứng.

#### 1. Bài toán FinSTAR và nguyên tắc thiết kế

FinSTAR dự đoán xu hướng 5 phiên giao dịch (Up / Down / Flat) của từng mã cổ phiếu Việt Nam, đồng thời sinh văn bản giải thích dự đoán. Các nguồn dữ liệu khác tần suất: OHLCV theo phiên, BCTC theo quý, tin tức theo thời điểm đăng và thông tin ESG/BCTN theo năm.

Sai lầm cần tránh: đồng nhất một giá trị BCTC/ESG đã forward-fill qua nhiều phiên với nhiều quan sát độc lập. Giá trị được phép lặp để cung cấp trạng thái thông tin hiện có, nhưng cần kèm age, mask, event và đặc trưng biến động.

Về đánh giá: đây là bài toán 3 lớp; accuracy 50% không tự động bằng đoán ngẫu nhiên. Cần so sánh với majority baseline và Macro-F1/Balanced Accuracy theo phân phối nhãn thực tế.


#### 2. Thực trạng dữ liệu FinSTAR V2

| Thành phần | Thống kê / tổ chức hiện có | Ý nghĩa đối với modeling |
|---|---|---|
| Quy mô | 79.676 mẫu; 48 mã; 02/01/2020 - 16/09/2026 | Đủ cho các baseline chuỗi thời gian; cần split nghiêm ngặt. |
| OHLCV | Cửa sổ 60 phiên × 5 giá trị | Nguồn tín hiệu động ngắn hạn, làm nhánh chính. |
| BCTC | 94,7% mẫu có dữ liệu; tuổi thông tin trung vị 51 ngày | Cần value + delta + event_mask + age_days. |
| ESG/BCTN | 78,7% mẫu có báo cáo; tuổi thông tin trung vị 174 ngày | Bối cảnh dài hạn; tránh coi lặp nhiều phiên là quan sát độc lập. |
| News | 50,8% mẫu có tin trong 5 phiên; 16,8% có tin doanh nghiệp hữu ích ở phiên hiện tại | Cần đánh dấu không có tin, thời gian xuất hiện, mức độ liên quan. |
| Head 2 | Gần như mọi mẫu có explanation_vi | Phải ngăn rò rỉ target text vào dự đoán. |


*Thống kê tổng hợp của bộ Parquet V2 được sử dụng trong phiên phân tích.*

Các cột bctc_available_at, bctc_age_days, esg_effective_session và esg_report_age_days là nền tảng phù hợp cho thiết kế Point-in-Time (PIT). Trong kiểm tra nội bộ trước đó chưa ghi nhận trường hợp ngày BCTC được phép sử dụng hoặc ngày hiệu lực ESG nằm sau prediction_at; tuy nhiên vẫn phải đối chiếu ngày công bố thực tế bên ngoài để xác thực.


#### 3. Chốt định nghĩa nhãn trước khi thêm embedding

Bộ V2 hiện dùng label_direction từ excess_return_5d, tức lợi suất cổ phiếu trừ lợi suất thị trường trong 5 phiên. Quy tắc hiện tại là: 1 nếu excess return ≥ +1%; 0 nếu ≤ -1%; -1 nếu nằm giữa. Đây là dự đoán khả năng vượt/kém thị trường, không phải xu hướng tăng/giảm tuyệt đối của cổ phiếu.

| Nhãn | Điều kiện hiện tại | Diễn giải chính xác |
|---|---|---|
| 1 | Excess return ≥ +1% | Vượt thị trường |
| -1 | -1% < excess return < +1% | Xấp xỉ thị trường |
| 0 | Excess return ≤ -1% | Kém thị trường |

Ví dụ: một mã tăng 2% còn VN-Index tăng 5%, excess return bằng -3 điểm %. Bộ hiện tại coi đó là lớp “kém thị trường”, dù giá cổ phiếu đã tăng.

| Nhãn excess return | Giá giảm | Giá đi ngang | Giá tăng |
|---|---|---|---|
| Kém thị trường | 20.115 | 5.750 | 2.734 |
| Ngang thị trường | 6.479 | 7.324 | 7.749 |
| Vượt thị trường | 2.711 | 3.575 | 23.239 |


*Bảng 3. Đối chiếu nhãn excess return với xu hướng giá tuyệt đối cùng ngưỡng ±1%. Trùng nhãn: 50.678/79.676 (63,6%); khác nhãn: 36,4%.*

> QUYẾT ĐỊNH VỀ MỤC TIÊU: Nên lưu cả label_abs_5d (Up/Down/Flat của giá) và label_excess_5d (vượt/kém thị trường). Chọn nhãn chính theo yêu cầu sản phẩm; nhãn còn lại có thể làm auxiliary task. Cần map mã nhãn về 0/1/2 trước khi dùng CrossEntropyLoss.


##### 3.1. Nguy cơ label leakage từ Head 2

Nhiều mẫu explanation_vi bắt đầu bằng nhãn dự báo 5 phiên như “[DỰ BÁO 5 PHIÊN: GIẢM GIÁ]”; tiêu đề khớp ground truth ở 79.673/79.676 mẫu trong thống kê đã tổng hợp. Dùng chính văn bản giải thích này để tạo embedding cho Head 1 sẽ khiến mô hình đọc được đáp án mục tiêu.

- Input cho Head 1: chỉ sử dụng OHLCV, BCTC, news, ESG/BCTN và metadata đã sẵn có trước prediction_at.
- Target cho Head 2: explanation_vi được sử dụng như văn bản đầu ra có điều kiện, không được quay ngược vào Head 1.
- Khi tạo explanation ở inference, Head 2 cần dự đoán Head 1 + chứng cứ được truy xuất tại đúng thời điểm dự đoán.

#### 4. Các paper liên quan trực tiếp

Dưới đây là những hướng nghiên cứu sát nhất với bài toán: dữ liệu nhiều tần suất, kết hợp chuỗi số và văn bản, mô hình hóa độ mới thông tin và giải thích có bằng chứng.


##### 4.1. Financial Forecasting from Textual and Tabular Time Series

Findings of EMNLP 2024 · Koval et al.  |  Mở paper ↗

Kết hợp báo cáo tài chính dạng bảng, các chỉ báo định lượng và tài liệu tài chính dài; dùng biểu diễn đa modality và huấn luyện theo giai đoạn để dự đoán earnings surprise theo quý.

Áp dụng & giới hạn: Ứng dụng: tách Financial Numeric Encoder và Financial Text Encoder; fusion với OHLCV. Lưu ý: nhãn gốc theo quý, không phải giá 5 phiên.


##### 4.2. Cross-Modal Temporal Fusion for Financial Market Forecasting

arXiv preprint 2025 · Pei et al.  |  Mở paper ↗

Kết hợp OHLCV ngày, tin tức, dữ liệu vĩ mô và BCTC quý; biểu diễn tác động sự kiện kéo dài theo thời gian và chọn lọc đặc trưng trước khi dự báo.

Áp dụng & giới hạn: Ứng dụng: event-decay cho news/BCTC và feature selection; không làm mượt BCTC một cách máy móc.


##### 4.3. Multimodal Language Models for Financial Forecasting from Interleaved Sequences of Text and Time Series

IJCNLP-AACL 2025 · Koval et al.  |  Mở paper ↗

Học chuỗi văn bản và lợi suất đan xen theo thời gian bằng modality-specific experts/cross-modal alignment.

Áp dụng & giới hạn: Ứng dụng: hiểu tác động của news trong bối cảnh giá trước đó; chỉ lấy ý tưởng fusion, tránh sao chép mô hình quá nặng.


##### 4.4. TimeXer: Empowering Transformers for Time Series Forecasting with Exogenous Variables

NeurIPS 2024 · Wang et al.  |  Mở paper ↗

Xem chuỗi chính là endogenous và kết hợp biến ngoại sinh qua cross-attention.

Áp dụng & giới hạn: Ứng dụng: price encoder làm trục chính; text/BCTC/ESG/macro làm nhánh exogenous, với kiểm soát PIT từ bên ngoài.


##### 4.5. Temporal Fusion Transformers for Interpretable Multi-horizon Time Series Forecasting

International Journal of Forecasting 2021 · Lim et al.  |  Mở paper ↗

Phân loại biến tĩnh, biến lịch sử, biến biết trước; sử dụng variable selection và gating để lọc tín hiệu.

Áp dụng & giới hạn: Ứng dụng: sector là static context; OHLCV là observed time series; BCTC và ESG là observed context thay đổi chậm.


##### 4.6. Recurrent Neural Networks for Multivariate Time Series with Missing Values (GRU-D)

Scientific Reports 2018 · Che et al.  |  Mở paper ↗

Mô hình hóa missing mask và thời gian từ quan sát gần nhất, không coi việc điền thiếu là đủ.

Áp dụng & giới hạn: Ứng dụng: feature available_mask, event_mask và age_days cho BCTC/ESG/news.


##### 4.7. Learning to Compare Financial Reports for Financial Forecasting

Findings of EACL 2024 · Koval et al.  |  Mở paper ↗

So sánh sự khác biệt có ý nghĩa giữa những báo cáo dài thay vì tóm tắt từng tài liệu riêng lẻ.

Áp dụng & giới hạn: Ứng dụng: ESG/BCTN year-over-year delta về phát thải, quản trị, rủi ro và chiến lược.


##### 4.8. FinMultiTime: dữ liệu nhiều tần suất và cảnh báo PIT

FinMultiTime (2025) kết hợp giá, biểu đồ, news và BCTC. Cần thận trọng với việc forward-fill từ kỳ tài chính: nếu chưa có ngày công bố thực tế, cách này có nguy cơ tạo look-ahead bias trong dự báo Point-in-Time. [Đọc FinMultiTime]

> QUY TẮC POINT-IN-TIME: Forward-fill BCTC/ESG bắt đầu từ available_at hoặc effective_session phù hợp với thời điểm giao dịch; không forward-fill đơn giản từ fiscal_period_end.


#### 5. Kiến trúc đề xuất: Event-Aware Multi-Resolution Fusion

Đề xuất giữ các encoder riêng cho từng loại dữ liệu và kết hợp thông tin đã có hiệu lực qua age-aware gated fusion. OHLCV chịu trách nhiệm mô hình hóa động lực giá ngắn hạn; BCTC/ESG là ngữ cảnh cấu trúc và nguồn sự kiện; news cung cấp tín hiệu sự kiện theo thời điểm; macro/sector bổ sung điều kiện thị trường và doanh nghiệp.

*[Hình: image1.png]*


*Hình 2. Sơ đồ kiến trúc đề xuất. Head 1 dự đoán xu hướng; Head 2 nhận dự đoán và evidence được chọn từ nguồn PIT để sinh giải thích.*


##### 5.1. BCTC: thay “giá trị lặp” bằng trạng thái + thay đổi + sự kiện

Không chỉ đưa total_assets hoặc lợi nhuận vào mỗi phiên. Cần bổ sung tốc độ thay đổi, các tỷ lệ cơ bản, cờ lần đầu công bố và độ tuổi thông tin. Đối với lợi nhuận, chỉ tính “surprise” khi có nguồn kỳ vọng đáng tin cậy được biết tại thời điểm dự đoán.

| Nhóm feature | Ví dụ | Mục đích |
|---|---|---|
| Giá trị | total_assets, npat, liabilities | Trạng thái tài chính |
| Biến động | assets_growth_qoq, npat_growth_yoy | Tín hiệu thay đổi giữa các kỳ |
| Tỷ lệ | debt_to_assets, ROE, operating_margin | So sánh được giữa doanh nghiệp |
| Thông tin mới | earnings_release_event | Đánh dấu sự kiện vừa công bố |
| Độ tuổi | days_since_earnings_release | Phân biệt thông tin mới / cũ |


*Ví dụ: tài sản tăng từ 50.000 lên 54.000 tỷ đồng là +8% QoQ; tín hiệu thay đổi có thể khác giá trị tuyệt đối 54.000 tỷ.*


##### 5.2. ESG/BCTN: bối cảnh dài hạn và thay đổi giữa các năm

ESG nên được biểu diễn bằng ESG state (trạng thái mới nhất), ESG delta (chênh lệch năm trước) và ESG event/age (mốc công bố, số ngày đã qua). Những đoạn văn bản nên ưu tiên: chiến lược 3–5 năm, rủi ro, biến đổi về quản trị, phát thải, sử dụng năng lượng và cam kết có thể kiểm chứng.

Số báo cáo ESG độc lập trong thống kê V2 tương đối nhỏ (267 báo cáo riêng biệt). Forward-fill sang hàng chục nghìn phiên không tăng số quan sát ESG độc lập. Vì vậy nên đóng băng text encoder và chỉ train projection nhỏ thay vì fine-tune một model lớn từ đầu. Với horizon 5 phiên, phải dùng ablation để xem ESG giúp dự báo hay chủ yếu giúp giải thích.


##### 5.3. News: ứng viên ưu tiên cho text embedding

Với mỗi tin, lưu embedding, timestamp/available_at, ticker_relevance, event_type, sentiment, age_hours và source_id. News encoder có thể dùng pooling có trọng số thời gian hoặc attention có điều kiện bởi biểu diễn giá. Không có tin phải được biểu diễn bằng news_mask=0, không phải tạo “tin trung tính” giả.

News tương tác với bối cảnh giá: cùng một sự kiện lợi nhuận tăng có thể được thị trường phản ứng khác nhau sau một nhịp tăng mạnh hoặc sau giai đoạn tích lũy. Vì vậy embedding nên có khả năng tương tác với price encoder, thay vì chỉ append một sentiment score vào vector cuối.


##### 5.4. Gated fusion trước, cross-attention sau

h_fusion = h_price + Σₘ gₘ · hₘ

Các hₘ được projection về cùng không gian; gₘ là trọng số học được từ bối cảnh giá, available_mask, event_mask và age_days. Mô hình có thể hạ trọng số nguồn cũ hoặc thiếu dữ liệu. Cross-attention chỉ nên thử nếu ablation chứng minh cần tương tác biểu diễn phức tạp hơn.


#### 6. Quy trình huấn luyện hai Head

1. Train Head 1 trước với toàn bộ tensor input PIT hợp lệ; dự đoán xác suất ba lớp kèm confidence/calibration.
1. Đánh giá đóng góp modality bằng cách che hoặc loại từng nhóm feature và theo dõi biến động dự đoán. Đây là đánh giá độ phụ thuộc mô hình, không đủ chứng minh quan hệ nhân quả kinh tế.
1. Truy xuất evidence với source_id, timestamp, đoạn trích và những con số được đối chiếu từ BCTC, ESG, news hoặc chỉ báo giá.
1. Train Head 2 có điều kiện trên dự đoán Head 1 + evidence; chỉ dùng explanation_vi làm target. Đánh giá cả tính phù hợp dự đoán và độ trung thực với nguồn.
1. Ở inference: Head 1 dự đoán → evidence selection → Head 2 giải thích; không dùng nhãn ground truth tương lai để tạo câu trả lời.
Cần tránh khẳng định “Attention = lời giải thích”. Attention weights có thể giúp kiểm tra mô hình nhưng không thay thế thử nghiệm loại feature, perturbation và đối chiếu dữ kiện nguồn (xem Jain & Wallace, NAACL 2019).


#### 7. Ma trận thí nghiệm ablation

| ID | Input / model | Câu hỏi nghiên cứu |
|---|---|---|
| E0 | Majority class; CatBoost OHLCV | Baseline tối thiểu và khả năng khai thác dữ liệu giá. |
| E1 | OHLCV + BCTC PIT + delta/age | BCTC số có bổ sung tín hiệu không? |
| E2 | E1 + ESG số + delta/age | ESG state và thay đổi có hữu ích không? |
| E3 | E1 + News event/sentiment | Thông tin thời điểm có giúp dự báo không? |
| E4 | E3 + frozen news embedding + gated fusion | Text embedding có cải thiện Head 1 không? |
| E5 | E4 + ESG/BCTN text embedding | Văn bản dài hạn thêm giá trị nào? |
| E6 | E5 + cross-attention | Kiến trúc phức tạp có đáng chi phí? |


*Các thí nghiệm dùng cùng nhãn, cùng cách chia train/validation/test, cùng pipeline tiền xử lý và metric để so sánh công bằng.*

V2 có mốc split thời gian: train đến 31/12/2024; validation 09/01/2025–30/06/2025; test 08/07/2025–16/09/2026; giữa các giai đoạn có embargo 5 phiên. Cần đảm bảo scaler, feature selection, tuning, pretraining có nhãn và cả việc lựa chọn checkpoint không được nhìn trước test.

Bộ metric khuyến nghị: Macro-F1, Balanced Accuracy, MCC, confusion matrix, calibration; báo cáo thêm theo mã/ngành/giai đoạn thị trường. Nếu mục tiêu là tín hiệu giao dịch, backtest phải tính phí, slippage và so sánh với benchmark.


#### 8. Embedding models và hạ tầng thực thi

| Model | Đặc điểm | Vai trò ưu tiên |
|---|---|---|
| multilingual-e5-base | ~0,3B; ngữ cảnh 512 token | Baseline nhanh cho news/đoạn ngắn. |
| BGE-M3 | 1024 chiều; tối đa 8.192 token | Phương án 2 cho ESG/BCTN dài. |
| Qwen3-Embedding-0.6B | ~0,6B; biểu diễn đa ngôn ngữ | Đối chứng chất lượng embedding. |

Khuyến nghị chạy multilingual-e5-base trước. Tính embedding một lần theo document_id + chunk_id + encoder_version, lưu cache để tái sử dụng; không encode lại cùng báo cáo tại mỗi phiên giao dịch. Đánh giá embedding bằng tác động lên Macro-F1/backtest thay vì chỉ dựa vào benchmark retrieval.


##### 8.1. Phân chia công việc theo phần cứng

| Máy | Tác vụ phù hợp |
|---|---|
| PC chính · i7-12700KF, RTX 5060 Ti 16 GB | Tiền tính text embedding, huấn luyện OHLCV/Financial/News encoders, gated fusion; QLoRA nhẹ cho Head 2 nếu thật sự cần. |
| Mini PC · i3-7100T, RAM 12 GB, Ubuntu 24/7 | Database, storage metadata PIT, cache embedding, backend/API, cron/scheduler, phục vụ các dự đoán đã lưu. |

Chưa nên chạy đồng thời một LLM lớn, text encoder lớn và Transformer end-to-end trên 16 GB VRAM. Đóng băng text encoder và huấn luyện projection/fusion nhẹ giúp phù hợp ngân sách phần cứng, rút ngắn thời gian thử nghiệm và dễ làm ablation.


#### 9. Quyết định khuyến nghị và thứ tự thực hiện

> HƯỚNG TRIỂN KHAI ĐƯỢC ĐỀ XUẤT: Chọn hướng lai: (1) giữ bảng dữ liệu, chuẩn hóa nhãn và nâng cấp đặc trưng PIT/event/age; (2) bổ sung text embedding trước cho News, sau đó mới thử ESG/BCTN; (3) xây Head 2 điều kiện trên dự đoán có evidence. Không thay toàn bộ pipeline chỉ vì BCTC/ESG không xuất hiện hằng ngày.

1.  Ưu tiên 1 — Chốt product target: Up/Down/Flat giá tuyệt đối hay vượt/kém VN-Index; lưu hai nhãn nếu muốn đa nhiệm.

2.  Ưu tiên 2 — Kiểm tra DataLoader/tensor để xác nhận BCTC, ESG, news đang vào Head 1 như thế nào; kiểm toán tất cả nguồn theo prediction_at.

3.  Ưu tiên 3 — Thử E0→E3 và so sánh Macro-F1/Balanced Accuracy, kiểm tra nhóm mã/ngành và sự ổn định theo thời gian.

4.  Ưu tiên 4 — Tiền tính news embedding, thực hiện E4; chỉ thêm ESG text và cross-attention nếu E4 thực sự cho lợi ích.

5.  Ưu tiên 5 — Huấn luyện/evaluate Head 2 trên evidence có dẫn nguồn, kiểm tra việc trích đúng số liệu và tránh khẳng định nhân quả vô căn cứ.


#### 10. Nguồn tham khảo và model cards

| [1] Koval et al. (2024) · Textual & Tabular Forecasting | [8] FinMultiTime (2025) · Four-modal financial dataset |
|---|---|
| [2] Pei et al. (2025) · Cross-Modal Temporal Fusion | [9] ESG ratings disclosures (2024) · Market reactions |
| [3] Koval et al. (2025) · Multimodal Language Models | [10] Jain & Wallace (2019) · Attention is not Explanation |
| [4] Wang et al. (2024) · TimeXer | [11] Deep Learning on Mixed Frequency Data (2023) |
| [5] Lim et al. (2021) · Temporal Fusion Transformers | [12] multilingual-e5-base · model card |
| [6] Che et al. (2018) · GRU-D Missing Values | [13] BGE-M3 · model card |
| [7] Koval et al. (2024) · Comparing Financial Reports | [14] Qwen3-Embedding-0.6B · model card |

---

## 7. Tài liệu trên minipc (`/home/nhatbang/FPT_Capstone/`)

| File | Thực chất là gì | Dùng cho báo cáo |
|---|---|---|
| `ORIGINAL_REQUEST.md` | **Không phải yêu cầu gốc của đề tài.** Đây là yêu cầu ngày 14/10/2026 nạp dữ liệu tin V2.1 vào PostgreSQL, không đụng bảng V1. 3 file: `full_canonical_news_v2_1.parquet` 39.397 dòng × 93 cột; `train_ready_multimodal_news_v2_1.parquet` 18.485 dòng × 93 cột; `media_attention_by_session_v2_1.parquet` 32.444 dòng × 21 cột. Tạo bảng `news_v2`, `news_v2_train`, `media_attention_v2` | Mốc dữ liệu tin sau paper |
| `README.md` | "Capstone Project FPT - Vietnam Equities Data Crawler", ghi đề tài cũ "Multi-Task Decoder-Only Transformer for Hybrid Data (Time-Series, Financial-Text, ESG)". Mô tả 3 phương thức: chuỗi giá (rổ VN30 và VNINDEX), BCTC và MD&A, ESG. Nhắc `CAPSTONE_MASTER_STUDY_GUIDE.md` | Dấu vết đề tài sớm nhất: khi đó có 3 phương thức, chưa có tin tức và vĩ mô như 2 nguồn riêng |
| `AGENTS.md` | Hướng dẫn tự sinh để cài vnstock. **Không liên quan đề tài** | Không dùng |
| `WORK_SPLIT_V2.md` | Đề xuất chia việc 19/10/2026. Hướng thử: Baseline (T0), Mô hình chính (T1), Mô hình chuỗi số (T3a), Model viết giải thích (T3b), Mô hình hai nhánh (T4); bỏ LLM lớn Qwen 9B (T2). Thi tuyển bộ mã hoá số 2 vòng. Phân máy: laptop 4060, laptop 3050, PC1, PC2. Lịch 3 tuần, 3 điểm chờ nhau. Định nghĩa "soft token" | Cầu nối giữa proposal và tách head |
| `Process_phases/README.md` | Phase 01 "Tách head, chia train 4 máy (data v4_1)" xong 21–28/10; Phase 02 "Test một lần, live benchmark và viết báo cáo" đang làm từ 28/10. Trỏ tới `Training_model/process_phases/` (01–14), `BCTC_Crawler/BCTC_Process/` (01–11), và các thư mục quy trình tin, BCTN/ESG, OHLCV và vĩ mô | Bản đồ tài liệu theo giai đoạn |

**Điều kiện dự án ở `WORK_SPLIT_V2.md` §5 đáng ghi vào báo cáo:** chỉ train trên `split == 'train'`, chọn cấu hình trên `val`, test chạy một lần ở cuối. Về sau luật này chặt hơn: chọn epoch, ngưỡng, checkpoint trên **inner**, val chỉ để chấm (`CLAUDE.md`).
