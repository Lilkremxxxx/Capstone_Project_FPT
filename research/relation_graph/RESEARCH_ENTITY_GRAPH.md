# Đồ thị thực thể cho tin tức FinSTAR: nghiên cứu và đề xuất

Ngày viết: 01/12/2026. Người viết: agent nghiên cứu (Claude), theo yêu cầu sau buổi bảo vệ.
Phạm vi: chỉ nghiên cứu và đề xuất. Chưa sửa code, chưa crawl thêm, chưa ghi gì lên minipc.

Một vài từ dùng nhiều lần:
- **Thực thể**: một "vật" có tên, ví dụ công ty, dự án, người, ngành, hàng hóa (thép, dầu).
- **Cạnh / quan hệ**: một đường nối giữa hai thực thể, ví dụ "Vingroup **sở hữu** Vinhomes".
- **Đồ thị**: tập các thực thể và cạnh. "Đồ thị tri thức" (knowledge graph, KG) là đồ thị có tên loại cho từng cạnh.
- **Đúng thời điểm** (point-in-time): ngày T chỉ được dùng thông tin đã công bố trước 14:45 ngày T (tin trước 14:15).
- **Mã-phiên**: một cặp (mã cổ phiếu, ngày giao dịch).

---

## 0. Tóm tắt và đề xuất

1. **Góp ý của thầy là đúng và có số liệu ủng hộ.** Hiện mỗi bài báo chỉ gắn với **một** mã. Trong 40.624 bài v2.4, có 12.270 bài (30%) nhắc tới ít nhất một mã khác trong 48 mã, nhưng thông tin đó chưa được dùng. Ví dụ: 215 bài có cụm "đường sắt tốc độ cao". 113 bài đang gắn cho VIC, 52 bài cho HPG. Hai mã này thực chất chung một chủ đề.
2. **Graphify không phải công cụ để xây đồ thị tin tức.** Nó là một skill cho trợ lý lập trình, biến code và tài liệu thành đồ thị (NetworkX + Leiden + tree-sitter + Claude + vis.js; giấy phép Apache-2.0/MIT). Cạnh không có ngày tháng, nên không giữ được quy tắc đúng thời điểm. **Chỉ nên lấy nó làm mẫu giao diện.**
3. **Cách làm đề xuất, nhỏ nhất có thể:** một **bảng cạnh** trong PostgreSQL sẵn có trên minipc (không cần extension). Mỗi cạnh có `valid_from`, `valid_to` và bài báo làm bằng chứng. Dùng NetworkX để tính, pyvis (cùng thư viện vis-network như Graphify) để vẽ đồ thị tương tác. Không cần Neo4j, GraphRAG hay GNN.
4. **Nguồn quan hệ an toàn về thời gian:** báo cáo thường niên (có ngày công bố, có danh sách công ty con và tỷ lệ sở hữu) và chính các bài báo đã có (ngày đăng = ngày cạnh được biết). **Không an toàn:** API cổ đông / công ty con của vnstock (chỉ trả về ảnh chụp hiện tại) và Wikidata (Vingroup có 5 công ty con, không cái nào có ngày bắt đầu).
5. **Việc nên đo trước tiên là độ phủ, không phải AUC.** Nếu chỉ gắn lại bài cũ cho nhiều mã, độ phủ mã-phiên tăng thêm khoảng **+1,8 điểm %** (bộ lọc chặt) đến **+14,7 điểm %** (lấy mọi lần nhắc tên, nhưng phần lớn là bài tổng hợp thị trường, nhiễu). Phần lớn giá trị nằm ở **tin chưa được crawl**: tin về VinSpeed hay đường sắt không nhắc mã VIC. Vì vậy cần một **pilot crawl** khoảng 10 từ khóa liên quan.
6. **Kỳ vọng thật về AUC: gần 0.** Nhóm tin tức hiện thêm khoảng 0 AUC cho LightGBM. Đặc trưng "tin của công ty liên quan" (theo Cohen & Frazzini 2008) nên được đăng ký trước và chấm bằng luật giữ của dự án (+0,005 AUC trung bình 3 fold, dương ở ít nhất 2/3 fold). Nhiều khả năng không qua luật. **Giá trị chính là cho bộ dữ liệu:** thêm quan hệ có ngày tháng và bằng chứng, giúp lời giải thích và trang web có ngữ cảnh. Đây đúng là điều thầy coi là đóng góp chính.
7. **Thời gian:** MVP (bản nhỏ nhất chạy được) cho nhóm Vingroup, gồm bảng cạnh, hình ego-graph và pilot crawl, mất khoảng **3–4 ngày** cho 1 người dùng Claude Code. Bản đủ cho 48 mã, có đặc trưng và kiểm định, mất khoảng **2–3 tuần**.

---

## 1. Vấn đề hiện tại (đo trên dữ liệu thật)

Thầy nói (ý chính): *"Tìm tin chỉ theo mã là chưa đủ. Phải tìm cả Vingroup và các thực thể liên quan như xe điện, đường sắt. Tin phê duyệt đường sắt có thể không nhắc mã nhưng giá đã tăng. Từ một mã, sinh ra các thực thể liên quan rồi tìm tin cho chúng. Cần biểu diễn quan hệ giữa các mã (đồ thị), dòng tiền, vàng, dầu, thị trường Mỹ. Hiện các mã đang được xem là độc lập."*

Đo nhanh trên `full_canonical_news_v2_4.parquet` (40.624 bài, 2020-01-01 → 2026-10-21):

| Đo lường | Kết quả | Ý nghĩa |
|---|---|---|
| Bài nhắc ≥1 mã khác (trong 48 mã), theo `mentioned_tickers` do Gemini trích | 12.270 / 40.624 (30%) | Thông tin quan hệ đã có sẵn nhưng chưa dùng |
| Trung bình số mã được nhắc trong một bài | 5,35 | Nhiều bài là tin tổng hợp thị trường |
| Cặp HPG–VIC: số bài nhắc cả hai | 463 (thô) → **28** (sau bộ lọc) | Đồ thị thô rất dày, **bộ lọc là bắt buộc** |
| Cặp VHM–VIC | 619 → 280 | Quan hệ mẹ–con thật, vẫn mạnh sau bộ lọc |
| Bài có "VinFast" | 626 (VIC 332, VHM 61, HPG 27, FPT 20) | Tin VinFast nằm rải rác ở nhiều mã |
| Bài có "VinSpeed" | 140 (VIC 109, VHM 22, HPG 3) | |
| Bài có "đường sắt tốc độ cao" | 215 (VIC 113, **HPG 52**, VHM 37) | Chủ đề chung VIC–HPG (thép ray) |
| Bài có "thép ray" | 66 (HPG 51, VIC 13) | |
| Bài có "VinCommerce" | 136 (**MSN 111**) | Quan hệ Vingroup–Masan (thương vụ 12/2019) |
| `mentioned_tickers` có xuất hiện nguyên văn (mã) trong tiêu đề/nội dung | 86,0% | 14% còn lại có thể do bài nhắc tên công ty thay vì mã, hoặc LLM "tự biết" (xem rủi ro rò rỉ, mục 7) |

*Bộ lọc* = bài nhắc ≤3 mã **và** `relevance_scope` thuộc company_specific / multi_company / sector. Nó bỏ được phần lớn bài tổng hợp phiên (loại bài nhắc HPG, SSI, FPT, VCB cùng lúc).

**Độ phủ:** con số 16,5% của dự án được tính trên 20.904 bài dùng được, có cắt 14:15. Phép đo nhanh ở đây dùng định nghĩa khác (bài `is_useful`, ngày theo `effective_trade_date`), nên **chỉ so sánh mức tăng trên cùng một nền**: gắn thêm theo bộ lọc chặt được **+1,8 điểm %**, gắn theo mọi lần nhắc được **+14,7 điểm %**.

**Điểm quan trọng nhất:** kho tin hiện tại **đã bị lệch do cách thu thập**. Mọi bài đều được crawl bằng cách tìm theo mã hoặc bí danh thương hiệu (`BRAND_ALIASES`). Gắn lại bài cũ chỉ cho ra **mức sàn**. Trường hợp thầy nêu (tin phê duyệt đường sắt, không nhắc VIC) phần lớn **không có trong kho**. Muốn đo đúng thì phải crawl thêm theo thực thể liên quan (mục 5d).

---

## 2. Graphify là gì, và các công cụ thay thế

**Graphify** ([github.com/Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify)), theo README:
- Là skill `/graphify` cho các trợ lý lập trình (Claude Code, Cursor, Codex, Gemini CLI).
- Đầu vào chính là code (~40 ngôn ngữ, đọc bằng tree-sitter, không dùng LLM). Ngoài ra nhận `.md/.txt/.pdf`, ảnh và video; phần này dùng Claude để rút khái niệm.
- Đầu ra: `graph.html` (đồ thị tương tác, bấm, lọc, tìm), `graph.json`, `GRAPH_REPORT.md`.
- Công nghệ (README ghi rõ): "NetworkX + Leiden (graspologic) + tree-sitter + Claude + vis.js. No Neo4j required, no server, runs entirely locally."
- Giấy phép: Apache-2.0 và MIT.
- Cạnh chỉ có nhãn EXTRACTED / INFERRED, **không có ngày hiệu lực**.

**Kết luận:** Graphify là công cụ đồ thị tri thức **cho code**, không phải cho tin tài chính. Đưa 40.000 bài tiếng Việt vào thì tốn token Claude, và không kiểm soát được loại thực thể, loại quan hệ hay ngày tháng. Nên mượn **giao diện** của nó (vis.js, tô màu theo cụm, bấm vào nút để xem chi tiết). pyvis tạo đúng kiểu giao diện đó từ NetworkX.

| Công cụ | Làm gì | Công sức | Chi phí | Hợp tiếng Việt? | Chạy local? | Ghi chú cho FinSTAR |
|---|---|---|---|---|---|---|
| **Graphify** | Code/tài liệu → đồ thị + HTML | Thấp | Token Claude | Phần rút khái niệm dựa vào Claude | Có | Không có thời gian; chỉ mượn giao diện |
| **Microsoft GraphRAG** ([Edge et al. 2024](https://arxiv.org/abs/2404.16130)) | LLM rút thực thể/quan hệ, gom cộng đồng, tóm tắt để hỏi đáp | Trung bình | **Cao**: phần lớn chi phí là các lần gọi LLM khi dựng đồ thị ([Microsoft](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/graphrag-costs-explained-what-you-need-to-know/4207978)) | Có (theo LLM) | Có (với LLM local) | Thiết kế cho hỏi đáp, không cho đặc trưng theo ngày |
| **LightRAG** ([Guo et al. 2024](https://arxiv.org/abs/2410.05779)) | Giống GraphRAG, nhẹ hơn | Trung bình | Trung bình | Có | Có | Giấy phép chưa kiểm tra trực tiếp |
| **Neo4j + LLM Graph Builder** ([neo4j-labs](https://github.com/neo4j-labs/llm-graph-builder)) | Tải PDF/văn bản → Neo4j, có chat GraphRAG | Trung bình | Miễn phí bản cộng đồng | Có | Có | Thêm một cơ sở dữ liệu nữa ngoài PostgreSQL |
| **Apache AGE** (PostgreSQL) | Truy vấn Cypher ngay trong PostgreSQL | Trung bình | Miễn phí | — | Có | Bản PG15 chính thức cuối cùng là v1.5.0; v1.8.0 cho PG15 mới là bản thử ([release notes](https://age.apache.org/release-notes)). Không cần cho đồ thị cỡ vài nghìn cạnh |
| **Bảng cạnh PostgreSQL + NetworkX + pyvis** | Tự lưu cạnh, tự tính, xuất HTML | **Thấp** | Miễn phí | Không phụ thuộc | Có | **Đề xuất**: đủ cho ~500–5.000 cạnh, kiểm soát được ngày |

LlamaIndex PropertyGraphIndex cũng làm việc tương tự GraphRAG, nhưng phải thêm một framework mới nên không cần. Cytoscape.js và sigma.js chỉ là thư viện vẽ thay cho vis-network, chỉ dùng nếu trang web cần tùy biến nhiều hơn pyvis.

---

## 3. Tài liệu liên quan

Mỗi trích dẫn dưới đây đã được tra lại nguồn (arXiv / ACL / trang tạp chí). Phần "kết quả" ghi đúng những gì tác giả công bố mà đã kiểm được. Chỗ nào chưa kiểm được thì có ghi rõ.

### 3.1 Bằng chứng tài chính: tin của công ty liên quan dự báo được giá

| Tài liệu | Đóng góp | Kết quả đo được |
|---|---|---|
| Cohen & Frazzini (2008), *Economic Links and Predictable Returns*, **Journal of Finance** 63(4):1977–2011, [doi:10.1111/j.1540-6261.2008.01379.x](https://doi.org/10.1111/j.1540-6261.2008.01379.x) | Dùng quan hệ nhà cung cấp–khách hàng chính. Nhà đầu tư chú ý có hạn nên phản ứng chậm với tin của công ty liên quan. | Chiến lược mua–bán theo lợi suất của khách hàng: **alpha >150 điểm cơ bản/tháng**. Đây là bằng chứng gốc cho ý tưởng của thầy. |
| Menzly & Ozbas (2010), *Market Segmentation and Cross-predictability of Returns*, **J. Finance** 65(4):1555–1580, [doi:10.1111/j.1540-6261.2010.01578.x](https://doi.org/10.1111/j.1540-6261.2010.01578.x) | Ngành cung cấp và ngành khách hàng dự báo lợi suất của nhau. | Hiệu ứng yếu dần khi hai ngành cách xa nhau trong chuỗi cung ứng. |
| Scherbina & Schlusche, *Economic Linkages Inferred from News Stories and the Predictability of Stock Returns*, AEI Economics Working Paper (2016; các nguồn ghi năm khác nhau), [ideas.repec.org](https://ideas.repec.org/p/aei/rpaper/873600.html) | Xác định "công ty liên quan" bằng **việc cùng được nhắc trong tin**, đúng như `mentioned_tickers`. | Các mã liên kết dự báo chéo lợi suất của nhau. Thông tin có thể đi từ công ty nhỏ sang công ty lớn. Một nghiên cứu sau ghi rằng ở Mỹ chiến lược này không còn lời sau phí giao dịch. |
| Schwenkler & Zheng, *The Network of Firms Implied by the News*, ESRB Working Paper No. 108, [ideas.repec.org](https://ideas.repec.org/p/srk/srkwps/2020108.html) | Dùng máy học đọc tin để suy ra mạng lưới công ty. | Kênh lây lan khó khăn giữa các công ty trong mạng dự báo được lợi suất và việc bị hạ hạng tín nhiệm. |

### 3.2 Đồ thị / đồ thị tri thức cho dự báo cổ phiếu (máy học)

| Tài liệu | Đóng góp | Kết quả / ghi chú |
|---|---|---|
| Deng et al. (2019), *Knowledge-Driven Stock Trend Prediction and Explanation via Temporal Convolutional Network*, **WWW '19 Companion**, pp. 678–685, [doi:10.1145/3308560.3317701](https://doi.org/10.1145/3308560.3317701) | Rút sự kiện từ tin, ghép với tri thức từ đồ thị tri thức để dự báo **và giải thích**. Rất gần FinSTAR (cũng có đầu giải thích). | Tốt hơn các mô hình nền trong bài. Điểm chính là có giải thích. |
| Feng et al. (2019), *Temporal Relational Ranking for Stock Prediction*, **ACM TOIS** 37(2), Art. 27, [arXiv:1809.09441](https://arxiv.org/abs/1809.09441) | Dùng quan hệ ngành và quan hệ lấy từ **Wikidata** (nhà cung cấp–khách hàng, công ty mẹ–con…) giữa các mã NASDAQ/NYSE. | Lợi suất tích lũy (backtest) 98% (NYSE) và 71% (NASDAQ). Cách mã hóa quan hệ thành vector đa nhãn có thể học theo. |
| Kim et al. (2019), *HATS: A Hierarchical Graph Attention Network for Stock Movement Prediction*, preprint [arXiv:1908.07999](https://arxiv.org/abs/1908.07999) | Gộp nhiều loại quan hệ công ty bằng attention. | **Chỉ quan hệ liên quan mới có ích; quan hệ không liên quan làm kết quả xấu đi.** Đây là lý do phải lọc cạnh. |
| Xiang et al. (2022), *Temporal and Heterogeneous Graph Neural Network for Financial Time Series Prediction* (THGNN), **CIKM '22**, [arXiv:2305.08740](https://arxiv.org/abs/2305.08740) | Dựng đồ thị mỗi ngày từ giá lịch sử, vì đồ thị làm tay hoặc bằng NLP thì tốn công và kém chính xác. | Thử trên S&P 500 và CSI 300. |
| Xu et al. (2021), *HIST: A Graph-based Framework for Stock Trend Forecasting via Mining Concept-Oriented Shared Information*, [arXiv:2110.13716](https://arxiv.org/abs/2110.13716) | Dùng "khái niệm" (chủ đề) có sẵn và khái niệm ẩn để chia sẻ thông tin giữa các mã. | Dữ liệu CSI 100/300 qua Qlib. "Khái niệm" của HIST giống nút **Chủ đề** (xe điện, hạ tầng) trong đề xuất này. |
| Chen et al. (2023), *ChatGPT Informed Graph Neural Network for Stock Movement Prediction*, KDD 2023 Workshop, [arXiv:2306.03763](https://arxiv.org/abs/2306.03763) | Dùng **LLM đọc tin** để suy ra quan hệ giữa các mã mỗi ngày, rồi đưa qua GNN + LSTM. | Gần nhất với ý "LLM sinh thực thể liên quan". |
| Li & Sanna Passino (2024), *FinDKG: Dynamic Knowledge Graphs with LLMs for Detecting Global Trends in Financial Markets*, **ICAIF '24**, [arXiv:2407.10909](https://arxiv.org/abs/2407.10909) | LLM (ICKG) biến tin tài chính thành **đồ thị tri thức có thời gian**; mô hình KGTransformer. | Theo một nghiên cứu sau: khoảng 13.645 thực thể, 15 loại quan hệ. Đây là mẫu tốt nhất cho **schema có thời gian**. |
| Phan, Phan, Nguyen & Tran (2026), *A Dynamic Dual-Graph GCN-GRU Framework for Stock Movement Prediction*, **IJITCS** 18(5):190–216, [mecs-press.org](https://www.mecs-press.org/ijitcs/ijitcs-v18-n5/v18n5-12.html) | Bài Việt Nam (Học viện Tài chính): đồ thị ngành tĩnh và đồ thị tương quan động (chỉ dùng dữ liệu quá khứ), trên **VN30** và S&P 500. | Trang tóm tắt không ghi số. Con số IC 0,031 chỉ có trong ghi chú dự án, **chưa kiểm được**. |

Lý do đã bỏ GNN trước đây vẫn đúng: THGNN, HIST và các mô hình tương tự cần vài trăm đến vài nghìn mã, còn FinSTAR có 48 mã. **Đề xuất này không làm GNN.** Đồ thị chỉ dùng để (a) tìm và gắn thêm tin, (b) tạo vài đặc trưng tổng hợp đơn giản kiểu Cohen–Frazzini.

### 3.3 Xử lý tiếng Việt (nhận diện thực thể, trích quan hệ)

| Tài liệu | Ghi chú |
|---|---|
| Mai, Le, Can et al. (2020), *Overview of VLSP RelEx shared task: Semantic Relation Extraction from Vietnamese News*, VLSP 2020, pp. 92–98, [aclanthology.org/2020.vlsp-1.17](https://aclanthology.org/2020.vlsp-1.17) | 1.056 văn bản tin tức, 5.900 quan hệ, 4 loại (vị trí, bộ phận–toàn thể, quan hệ cá nhân, thuộc tổ chức). Là bộ dữ liệu trích quan hệ tiếng Việt duy nhất đã kiểm được, nhưng **không riêng cho tài chính**. |
| PhoBERT ([arXiv:2003.00744](https://arxiv.org/abs/2003.00744)), PhoNLP ([arXiv:2101.01476](https://arxiv.org/abs/2101.01476)), ViT5 ([arXiv:2205.06457](https://arxiv.org/abs/2205.06457)), PhoNER_COVID19 ([arXiv:2104.03879](https://arxiv.org/abs/2104.03879)) | Mô hình và bộ dữ liệu NER tiếng Việt chung. |
| Tìm kiếm "đồ thị tri thức + cổ phiếu Việt Nam" | **Không tìm thấy** bộ dữ liệu NER/trích quan hệ cho tin tài chính tiếng Việt gắn với mã cổ phiếu. Đây là một khoảng trống, và bộ dữ liệu FinSTAR có thể lấp một phần. |

---

## 4. Nguồn dữ liệu quan hệ cho mã Việt Nam

| Nguồn | Cho quan hệ gì | Miễn phí? | An toàn về thời gian? | Kết luận |
|---|---|---|---|---|
| **Báo cáo thường niên** (283 PDF đã thu) và BCTC hợp nhất (thuyết minh "công ty con, công ty liên kết") | công ty mẹ–con, tỷ lệ sở hữu, liên kết | Có | **Có**: dùng ngày công bố làm `valid_from` | **Nguồn chính cho quan hệ sở hữu** |
| **Kho tin 40k bài** (Gemini đã trích `mentioned_tickers`, `primary_subject_entity`, tóm tắt) | cùng được nhắc, đối tác, dự án, chủ đề | Có (đã trả phí trích xong) | **Có**: `valid_from` = ngày đăng bài sớm nhất làm bằng chứng | **Nguồn chính cho quan hệ kinh doanh / chủ đề** |
| vnstock `Company.shareholders()`, `.subsidiaries()`, `.officers()` ([tài liệu](https://vnstocks.com/docs/vnstock/thong-tin-cong-ty)) | cổ đông lớn, công ty con, ban lãnh đạo | Có | **Không**: chỉ trả về ảnh chụp hiện tại. Dùng cho quá khứ sẽ rò rỉ (ví dụ VRE, mục 6) | Chỉ dùng để **gợi ý** thực thể; cạnh phải có bằng chứng có ngày |
| Công bố thông tin trên HOSE / web IR công ty (giao dịch cổ đông lớn) | thay đổi sở hữu | Có | Có (có ngày công bố) | Tốt nhưng crawl tốn công; tin trên CafeF thường đã đưa lại |
| **Wikidata** | công ty con (P355), sàn niêm yết (P414) | Có | **Không**: kiểm tra ngày 01/12/2026, Vingroup có 5 cạnh công ty con (Vinpearl, Vinmec, VinFast, Vinhomes…), **0 cạnh có ngày bắt đầu**. Truy vấn theo sàn HOSE không ra mã nào. | Không dùng được cho VN |
| Phân ngành ICB / nhóm ngành trong `Stock_universe.json` | cùng ngành | Có | Gần như tĩnh | Đã có; dùng làm cạnh `same_sector` |
| Chuỗi cung ứng (nhà cung cấp–khách hàng) | supplies | Không có nguồn miễn phí có cấu trúc ở VN | — | Chỉ lấy được từ tin (LLM) và có thể từ thuyết minh BCTC "bên liên quan" |
| Vàng, dầu, thị trường Mỹ, dòng tiền khối ngoại | `affected_by` hàng hóa / thị trường | Đã có trong nhóm vĩ mô | Có | Nút **Hàng hóa/Thị trường**; cạnh từ ngành (dầu → GAS, PLX, PVD) |

---

## 5. Thiết kế nhỏ nhất cho FinSTAR

### 5a. Schema (loại thực thể và loại quan hệ)

**Loại thực thể (7 loại, không hơn):**

| Loại | Ví dụ |
|---|---|
| `Company` (gồm cả mã niêm yết, thuộc tính `ticker` nếu có) | Vingroup (VIC), Vinhomes (VHM), VinFast (VFS – Nasdaq), VinSpeed (chưa niêm yết) |
| `Project` | Đường sắt tốc độ cao Bắc–Nam; Đường sắt Hà Nội–Hạ Long (Quảng Ninh); Metro Bến Thành–Cần Giờ |
| `Theme` | xe điện, hạ tầng giao thông, bất động sản khu đô thị |
| `Sector` | ngân hàng, thép, dầu khí (10 nhóm trong `Stock_universe.json`) |
| `Commodity/Market` | thép, dầu Brent, vàng, S&P 500, khối ngoại |
| `Policy/Event` | Nghị quyết về đường sắt tốc độ cao; thương vụ Vingroup–Masan |
| `Person` | **Bỏ ở MVP** (dễ sai tên, ít lợi ích) |

**Loại quan hệ (mỗi cạnh có `valid_from`, `valid_to`, `evidence`):**

| Quan hệ | Hướng | Nguồn chính | Trọng số gợi ý |
|---|---|---|---|
| `owns` / `subsidiary_of` (kèm `pct`) | mẹ → con | Báo cáo thường niên, tin | pct/100 |
| `invests_in` / `developer_of` | công ty → dự án | Tin | 0,8 |
| `supplies` (kể cả "chào hàng", ghi `status=proposed`) | bán → mua | Tin | 0,5 nếu đã ký, 0,2 nếu mới đề xuất |
| `partner_of` / `counterparty` | hai chiều | Tin (`target_entity_role=counterparty`) | 0,5 |
| `related_to_theme` | công ty/dự án → chủ đề | Tin | 0,5 |
| `same_sector` | hai chiều | `Stock_universe.json` | 0,3 |
| `affected_by` | công ty/ngành → hàng hóa/chính sách | Ngành + tin | 0,3 |
| `co_mentioned_with` | hai chiều | `mentioned_tickers` **sau bộ lọc** | log(1 + số bài trong 90 ngày) |

Lưu trữ: chỉ 2 bảng trong DB `fin_cap` (PostgreSQL 15 sẵn có), không cần extension:

```sql
CREATE TABLE kg_entity (entity_id text PRIMARY KEY, type text, name_vi text,
                        aliases text[], ticker text);
CREATE TABLE kg_edge (src text, rel text, dst text, weight real,
                      valid_from date, valid_to date,         -- NULL = vẫn còn hiệu lực
                      status text,                             -- verified / proposed / hypothesis
                      evidence_article_ids bigint[], evidence_doc text);
```

### 5b. Cách dựng (theo từng bước)

1. **Hạt giống:** 48 mã → 48 nút `Company`, cùng 10 nút `Sector`.
2. **Mở rộng 1 bước, phần sở hữu:** đọc thuyết minh "công ty con" trong báo cáo thường niên của các mã có tập đoàn (VIC, MSN, HPG, FPT, GAS, PLX, VNM…). Cạnh `owns` có `valid_from` = ngày công bố báo cáo. Có thể dùng vnstock `subsidiaries()` để có **danh sách gợi ý** cần tìm, nhưng không lấy ngày từ đó.
3. **Mở rộng 1–2 bước, phần tin tức:** chạy lại LLM (Gemini, như pipeline hiện tại) chỉ trên các bài có `relevance_scope` ∈ {company_specific, multi_company, sector}. Hỏi thêm một trường JSON nhỏ: `relations: [{src, rel, dst, quote}]`. Bắt buộc có `quote` là câu nguyên văn trong bài. Tóm tắt `sum_event_vi` đã có thể giúp giảm số token.
4. **Gộp tên (entity resolution):** một bảng bí danh viết tay cho khoảng 50–100 thực thể quan trọng, ví dụ "Vinhomes" = "CTCP Vinhomes" = "VHM". Tên mơ hồ như "Vin", "Hòa Phát" (có nhiều công ty con cùng tiền tố) thì chỉ khớp khi có ngữ cảnh. Không cần mô hình NER riêng.
5. **Từ khóa mở rộng cho crawl:** với mỗi mã, lấy các nút cách 1 bước có trọng số cao. Ví dụ VIC: VinFast, Vinpearl, Vinhomes, VinSpeed, "đường sắt tốc độ cao", "xe điện", "Hà Nội – Hạ Long". Đưa danh sách này vào `BRAND_ALIASES` của `crawl_news_links.py` (ở bước làm thật, không làm trong báo cáo này).
6. **Gắn một bài cho nhiều mã:** thêm bảng `article_ticker_link(article_id, ticker, path, weight, hop)`, ví dụ `path = "VinFast –subsidiary_of→ VIC"`, `hop = 1`. Bài gốc giữ nguyên; FinSTAR hiện tại vẫn chạy như cũ.

### 5c. An toàn về thời gian

- **`valid_from` của cạnh** = ngày sớm nhất có bằng chứng: ngày đăng bài sớm nhất, hoặc ngày công bố báo cáo thường niên. **Không** dùng ngày thành lập công ty.
- **`valid_to`** = ngày có bằng chứng cạnh hết hiệu lực (thoái vốn, rút hồ sơ). Ví dụ có thật: VRE không còn là công ty con sau khi Vingroup bán SDI (3–9/2024). Hồ sơ đường sắt Bắc–Nam của VinSpeed bị rút ngày 25/12/2025.
- **Ảnh chụp đồ thị theo ngày:** đặc trưng ngày T chỉ dùng cạnh có `valid_from < T` (ngày trước, hoặc trước 14:15 nếu cùng ngày) và (`valid_to` IS NULL hoặc `valid_to ≥ T`).
- **Chặn rò rỉ từ LLM:** Gemini đọc bài năm 2021 nhưng "biết" thế giới tới 2025, nên có thể tự thêm mã chưa tồn tại lúc đó (ví dụ gắn VPL trước 13/05/2025). Luật: **một cạnh chỉ được tạo nếu tên/mã/bí danh xuất hiện nguyên văn trong tiêu đề hoặc nội dung bài**. Hiện 86% `mentioned_tickers` (mã khác) có mã xuất hiện nguyên văn. Phần còn lại cần kiểm theo bí danh.
- **Trọng số `co_mentioned_with`** chỉ đếm bài trong cửa sổ quá khứ (ví dụ 90 ngày trước T), không đếm bài tương lai.
- Kiểm tra bằng skill `finstar-leakage-guard` trước khi đưa bất kỳ cột nào vào mô hình.

### 5d. Cách đánh giá (đăng ký trước, làm theo thứ tự)

| # | Câu hỏi | Cách đo | Ngưỡng "có ích" (đặt trước) |
|---|---|---|---|
| E1 | Crawl theo thực thể có tìm thêm được tin **mới** không? | **Pilot:** tìm trên CafeF ~10 từ khóa (VinSpeed, VinFast, Vinpearl, đường sắt tốc độ cao, thép ray, xe điện, metro Cần Giờ, VinCommerce…), đếm URL **chưa có trong kho** và đếm mã-phiên mới có tin | ≥ +20% số bài cho nhóm Vingroup |
| E2 | Độ phủ mã-phiên tăng bao nhiêu? | Cùng định nghĩa với con số 16,5% (20.904 bài, cắt 14:15) | Báo cáo mức tăng; mức sàn khi chỉ gắn lại bài cũ là +1,8 điểm % |
| E3 | Cạnh có đúng không? | Kiểm tay 100 cạnh và 100 liên kết bài–mã, chọn ngẫu nhiên, ghi đúng/sai | Độ chính xác ≥ 85% cạnh; ≥ 80% liên kết |
| E4 | Có giúp dự báo không? | Đặc trưng kiểu Cohen–Frazzini: `linked_news_signal(i,T) = Σ_j w_ij · (số tin tích cực – tiêu cực của j trong 5 phiên trước T)`, và `linked_ret_5d(i,T) = Σ_j w_ij · r_j(T−5..T−1)` (chỉ cần giá). Chọn tham số trên **inner**, chấm trên val, LightGBM, 3 fold | **Luật giữ của dự án:** AUC tăng ≥ +0,005 trung bình 3 fold **và** dương ở ≥2/3 fold. Không dùng tập test (đã niêm phong). |
| E5 | Lời giải thích có tốt hơn không? | Thêm một dòng "tin liên quan: …" vào fact sheet; chấm C1–C7 trên 50 mẫu | Không giảm điểm grounding |

**Nói thẳng:** nhóm tin tức hiện thêm khoảng 0 AUC, và vĩ mô thêm rất ít. Với 48 mã và quan hệ thưa, E4 **nhiều khả năng không qua** luật giữ. Kết quả âm vẫn phải báo cáo (theo luật của dự án). Giá trị chắc chắn nằm ở E1–E3: **bộ dữ liệu có quan hệ, có ngày, có bằng chứng**. Đây đúng là phần thầy muốn trình bày chặt chẽ.

### 5e. Cách trình bày

- **Luận văn (chương dữ liệu):** thêm mục "Mở rộng thực thể và đồ thị quan hệ". Gồm hình quy trình (hạt giống → mở rộng → gộp tên → kiểm thời gian → gắn bài), bảng schema, bảng E1–E3, và trích dẫn Cohen & Frazzini 2008, Feng 2019, FinDKG 2024.
- **Hình và slide:** ego-graph Vingroup, bán kính 2 bước. Nét liền = đã xác minh, nét đứt = giả thuyết, nhãn cạnh ghi ngày. Slide "trước/sau": bài VinSpeed trước chỉ gắn VIC, sau gắn thêm HPG qua chủ đề thép ray.
- **Web (nếu còn thời gian):** `vin_graph.html` xuất bằng pyvis (cùng giao diện vis-network như Graphify).

---

## 6. Ví dụ: nhóm Vingroup (VIC, VHM, VRE)

Nguồn kiểm chứng ghi ở cột cuối. "Giả thuyết" = hợp lý nhưng **chưa có bằng chứng** quan hệ trực tiếp.

| Cạnh | `valid_from` → `valid_to` | Trạng thái | Nguồn |
|---|---|---|---|
| VIC –owns→ VHM (Vinhomes) | (theo BCTN) → nay; ~71,70% (6/2026) | Xác minh | [thitruongtaichinhtiente.vn](https://thitruongtaichinhtiente.vn/print/84366.html) ghi 71,70%; [nhadautu.vn](https://nhadautu.vn/vingroup-hoan-tat-chuyen-quyen-so-huu-hon-152-trieu-co-phieu-vhm-d105928.html) / The Investor ghi 71,07%. Tính lại: 2,945 tỷ / ~4,107 tỷ cp ≈ 71,7%, nên 71,07% có lẽ là gõ nhầm. |
| VIC –owns(control)→ VRE | → **3–9/2024** | Xác minh | Vingroup bán 100% SDI (SDI nắm 99% Sado, Sado nắm 41,5% VRE) ([The Investor, 01/04/2025](https://theinvestor.vn/vingroup-gains-834-mln-after-divesting-from-mall-operator-vincom-retail-d15096.html)) |
| VIC –owns(18,82%)→ VRE | 2024 → nay | Xác minh | cùng nguồn. **Ví dụ điển hình vì sao không dùng ảnh chụp vnstock hiện tại cho quá khứ.** |
| VIC –owns(85,5%)→ Vinpearl (VPL) | VPL niêm yết **13/05/2025** | Xác minh | [Vietcap](https://www.vietcap.com.vn/en/research-center/vpl-vinpearl-to-start-trading-on-hose-on-may-13-listing-note), [Báo Đấu tư](https://baodautu.vn/vinpearl-tro-lai-san-hose-vao-135-dinh-gia-gan-5-ty-usd-d279174.html). VPL không nằm trong 48 mã, nên là nút `Company` ngoài danh mục. |
| VIC –owns→ VinFast (VFS, Nasdaq) | VFS giao dịch **15/08/2023** | Xác minh | [Vingroup](https://www.vingroup.net/en/news/detail/2866/vinfast-chinh-thuc-niem-yet-tren-nasdaq-globalmarket-gia-tri-von-hoa-hon-23-ty-usd) |
| VinFast –related_to_theme→ xe điện | 2017/2018 → nay | Xác minh (tự thân) | 626 bài trong kho nhắc VinFast |
| VIC –owns(10%)→ VinSpeed; VinSpeed –affiliated_with→ VIC (cùng người sáng lập) | 5/2025 → nay | Xác minh. **VinSpeed không phải công ty con của Vingroup:** lúc lập (vốn 6.000 tỷ), ông Phạm Nhật Vượng góp 51%, VIG 35%, Vingroup 10% | [Stockbiz](https://stockbiz.vn/tin-tuc/ngoai-ty-phu-pham-nhat-vuong-con-nhung-ai-gop-von-vao-vinspeed-vua-dang-ky-lam-du-an-duong-sat-cao-toc-61-ty-usd/32407516), [Viettimes](https://viettimes.vn/he-lo-ty-le-so-huu-cua-gia-dinh-ong-pham-nhat-vuong-tai-vinspeed-post197959.html). Nhiều báo (kể cả VnExpress) gọi là "thuộc Vingroup", và **LLM rất dễ trích sai thành `subsidiary_of`**. |
| VinSpeed –owns(~9,8–11,7%)→ VIC (sở hữu chéo) | 2025 (ngày chính xác: chưa kiểm) | Xác minh (số liệu các nguồn chưa khớp) | [Báo Pháp luật](https://doanhnhan.baophapluat.vn/tap-doan-dau-tu-viet-nam-vig-dang-ky-bo-sung-mang-kinh-doanh-o-to-vinspeed-vuon-len-thanh-co-dong-lon-thu-hai-tai-vingroup-vic.html) |
| VinSpeed đăng ký đầu tư ĐSTĐC Bắc–Nam | **14/05/2025** | Xác minh | [VnExpress](https://e.vnexpress.net/news/business/companies/vinspeed-founded-by-vietnam-s-richest-man-pham-nhat-vuong-proposes-61b-high-speed-rail-project-4886244.html), [Tuổi Trẻ](https://tuoitre.vn/nld/vinspeed-proposes-6135-billion-investment-in-north-south-high-speed-railway-project-196250514150044996.htm) |
| VinSpeed –invests_in(proposed)→ ĐSTĐC Bắc–Nam (~61,35 tỷ USD) | 14/05/2025 → **25/12/2025** (rút hồ sơ) | Xác minh | [VnExpress 25/12/2025](https://e.vnexpress.net/news/business/companies/vingroup-pulls-out-of-race-to-build-north-south-high-speed-railway-4998260.html) |
| VinSpeed –developer_of→ Đường sắt Hà Nội–Hạ Long (Quảng Ninh, ~120 km) | 2025 → nay | Xác minh | cùng nguồn 25/12/2025 (Vingroup giữ dự án này) |
| VIC –developer_of→ Metro Bến Thành–Cần Giờ | 2025 → nay | Xác minh | cùng nguồn |
| VinSpeed –partner_of→ Siemens Mobility | 17/12/2025 | Xác minh (theo bài báo) | [lsvn.vn](https://lsvn.vn/vinspeed-va-siemens-mobility-ky-thoa-thuan-chien-luoc-toan-dien-ve-duong-sat-toc-do-cao-a167483.html) |
| HPG –related_to_theme→ thép ray tốc độ cao | ký với SMS group 29/05/2025; khởi công Dung Quất 19/08/2025; ray đầu tiên dự kiến 2027 | Xác minh | [The Leader 29/05/2025](https://theleader.vn/chu-tich-hoa-phat-du-an-duong-sat-cao-toc-bac--nam-la-co-hoi-nghin-nam-co-mot-d40409.html), [Nhân Dân](https://nhandan.vn/san-pham-ray-cao-toc-dau-tien-cua-hoa-phat-ra-doi-vao-quy-i2027-post883394.html) |
| HPG –supplies(proposed)→ Dự án ĐS Hà Nội–Quảng Ninh (chủ đầu tư phía Vingroup) | **21/04/2026** (ĐHCĐ Hòa Phát) | **Giả thuyết / mới chào hàng**, chưa có hợp đồng; hồ sơ dự án chưa nêu nhà cung cấp | [Người Quan Sát 21/04/2026](https://nguoiquansat.vn/chua-ra-lo-lo-thep-ray-cao-toc-dau-tien-hoa-phat-da-chao-hang-cho-du-an-5-6-ty-usd-cua-ong-pham-nhat-vuong-287385.html) |
| VIC –partner_of→ MSN (hoán đổi VinCommerce/VinEco sang Masan) | **03/12/2019** | Xác minh | [VnExpress](https://e.vnexpress.net/news/business/companies/vingroup-masan-strike-merger-deal-on-vietnam-s-largest-retail-chains-4021522.html). Trong kho có 111 bài MSN nhắc VinCommerce. **Cạnh nối hai mã trong danh mục, có ngày rõ.** |
| Ngân hàng (BID, CTG, VCB, TCB…) –lends_to→ Vingroup | — | **Giả thuyết** | Có nhiều bài cùng nhắc (BID–VHM 162, CTG–VHM 175), nhưng phần lớn là bài tổng hợp. Cần bằng chứng hợp đồng tín dụng cụ thể. |
| VHM –same_sector→ KDH, DXG, PDR, KBC, NVL | tĩnh | Xác minh (ngành) | `Stock_universe.json` |
| GAS / PLX –related_to_theme→ xe điện (rủi ro thay thế xăng dầu) | — | **Giả thuyết** | 25 bài PLX nhắc "xe điện"; cần đọc tay |

Ego-graph (tóm tắt, nét `-.->` = giả thuyết):

```mermaid
graph LR
  VIC((VIC Vingroup)) -->|owns ~71.7%| VHM((VHM))
  VIC -->|owns 18.82% từ 2024<br/>kiểm soát tới 3-9/2024| VRE((VRE))
  VIC -->|owns 85.5%| VPL[Vinpearl VPL 13/05/2025]
  VIC -->|owns| VFS[VinFast VFS 15/08/2023]
  VIC -->|owns 10%, 5/2025| VSP[VinSpeed]
  VSP -->|owns ~10-12% chéo| VIC
  VSP -->|đề xuất 14/05–25/12/2025| NS[ĐS tốc độ cao Bắc–Nam]
  VSP -->|chủ đầu tư| HL[ĐS Hà Nội–Hạ Long]
  VFS --> EV{{Chủ đề: xe điện}}
  NS --> RAIL{{Chủ đề: hạ tầng đường sắt}}
  HL --> RAIL
  HPG((HPG Hòa Phát)) -->|thép ray, nhà máy 19/08/2025| RAIL
  HPG -.->|chào hàng 21/04/2026, chưa ký| HL
  VIC -->|VinCommerce 03/12/2019| MSN((MSN))
  BANKS((Ngân hàng)) -.->|cho vay?| VIC
  PLX((PLX/GAS)) -.->|rủi ro thay thế| EV
```

Đường đi của tin mẫu: bài *"VinSpeed đề xuất đường sắt Bắc–Nam"* (14/05/2025) được gắn cho
(a) VIC qua `VIC –owns(10%)→ VinSpeed` và quan hệ cùng người sáng lập, hop 1. Trọng số **vừa**, không phải mức "công ty con";
(b) HPG qua `NS → chủ đề đường sắt ← HPG`, hop 2, trọng số thấp;
(c) VHM qua quan hệ chị em trong tập đoàn (VinSpeed hợp tác với Vinhomes làm khu đô thị TOD quanh ga, theo [VnExpress](https://e.vnexpress.net/news/economy/what-does-vinspeed-founded-bby-vietnam-propose-prospose-61b-high-project-4887416.html)), hop 2.

---

## 7. Công sức, kế hoạch và rủi ro

### Kế hoạch theo giai đoạn (1 người + Claude Code, dùng hạ tầng sẵn có)

| Giai đoạn | Việc | Thời gian | Đầu ra |
|---|---|---|---|
| **P0 – MVP Vingroup** | Bảng bí danh ~30 thực thể nhóm Vin; tạo cạnh từ `mentioned_tickers` + bộ lọc + luật xuất hiện nguyên văn; nhập tay ~15 cạnh đã xác minh (bảng mục 6) | 1 ngày | `kg_entity`, `kg_edge` (CSV hoặc PostgreSQL) |
| **P0b – Pilot crawl (E1)** | Chạy crawler CafeF chỉ để đọc link cho ~10 từ khóa; đếm URL mới | 0,5–1 ngày | Số bài mới, độ phủ mới cho VIC/VHM/HPG |
| **P0c – Hình** | pyvis HTML + ảnh PNG ego-graph cho luận văn/slide | 0,5 ngày | `vin_graph.html`, hình |
| **P1 – Toàn bộ 48 mã** | Đọc công ty con từ báo cáo thường niên (LLM + kiểm tay); trích `relations` bằng Gemini trên ~12k bài lọc; gộp tên; kiểm tay E3 | 5–8 ngày | Đồ thị có ngày cho 48 mã; báo cáo độ chính xác |
| **P2 – Đặc trưng và kiểm định (E4, E5)** | `linked_news_signal`, `linked_ret_5d` theo ảnh chụp ngày; chạy `gate_v4.py` 3 fold; thêm dòng vào fact sheet | 3–5 ngày | Bảng AUC (kể cả nếu âm), ghi vào task board |
| **Tổng** | | **MVP 3–4 ngày; đầy đủ 2–3 tuần** | |

Chi phí LLM ở P1: khoảng 12k bài × ~1,5k token. Rẻ hơn lần trích 28 trường trước đó, vì chỉ hỏi một trường và có thể đưa tóm tắt thay cho toàn văn.

### Rủi ro

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| LLM trích sai (dự án đã đo: ~15% lỗi số, ~5% lỗi thực thể). Ví dụ thật: báo viết VinSpeed "thuộc Vingroup", nhưng Vingroup chỉ góp 10% | Trung bình | Bắt buộc `quote` nguyên văn; quan hệ sở hữu chỉ lấy từ BCTN / công bố có tỷ lệ %; kiểm tay 100 cạnh (E3); cạnh từ 1 bài duy nhất để `status=hypothesis` |
| **Tên mơ hồ** | Cao | Đã thấy trong kho: chuỗi "vincom" khớp cả "VinCommerce" (136 bài, phần lớn của MSN) chứ không chỉ Vincom Retail (VRE). "Vin" là tiền tố của hàng chục công ty. "Hòa Phát" có nhiều công ty con. → Khớp theo bí danh đầy đủ, có ranh giới từ, có danh sách loại trừ |
| **Rò rỉ tương lai qua quan hệ** | Cao | `valid_from` từ bằng chứng có ngày; không dùng ảnh chụp vnstock/Wikidata; luật xuất hiện nguyên văn; `valid_to` cho thoái vốn/rút hồ sơ |
| Đồ thị quá dày (HPG–VIC 463 bài cùng nhắc) | Cao | Bộ lọc ≤3 mã + phạm vi; chỉ giữ top-k cạnh mỗi nút; HATS cho thấy cạnh không liên quan làm mô hình kém đi |
| Không tăng AUC | Cao (dự kiến) | Đăng ký trước; báo cáo kết quả âm; trình bày giá trị là đóng góp bộ dữ liệu |
| Crawl thêm làm thay đổi bộ dữ liệu đã niêm phong | Trung bình | Lưu thành **phiên bản dữ liệu mới** (v2.5 / addendum), không ghi đè v2.4; test vẫn niêm phong |
| Trang web bị phình | Thấp | Chỉ thêm 1 trang HTML tĩnh |

---

## 8. Tài liệu tham khảo

**Tài chính**
1. Cohen, L., & Frazzini, A. (2008). Economic Links and Predictable Returns. *Journal of Finance*, 63(4), 1977–2011. https://doi.org/10.1111/j.1540-6261.2008.01379.x
2. Menzly, L., & Ozbas, O. (2010). Market Segmentation and Cross-predictability of Returns. *Journal of Finance*, 65(4), 1555–1580. https://doi.org/10.1111/j.1540-6261.2010.01578.x
3. Scherbina, A., & Schlusche, B. Economic Linkages Inferred from News Stories and the Predictability of Stock Returns. AEI Economics Working Paper (2016). https://ideas.repec.org/p/aei/rpaper/873600.html
4. Schwenkler, G., & Zheng, H. The Network of Firms Implied by the News. ESRB Working Paper No. 108. https://ideas.repec.org/p/srk/srkwps/2020108.html

**Đồ thị / KG cho dự báo**

5. Deng, S., Zhang, N., Zhang, W., Chen, J., Pan, J. Z., & Chen, H. (2019). Knowledge-Driven Stock Trend Prediction and Explanation via Temporal Convolutional Network. *WWW '19 Companion*, 678–685. https://doi.org/10.1145/3308560.3317701
6. Feng, F., He, X., Wang, X., Luo, C., Liu, Y., & Chua, T.-S. (2019). Temporal Relational Ranking for Stock Prediction. *ACM TOIS*, 37(2), Art. 27. https://arxiv.org/abs/1809.09441
7. Kim, R., So, C. H., Jeong, M., Lee, S., Kim, J., & Kang, J. (2019). HATS: A Hierarchical Graph Attention Network for Stock Movement Prediction. arXiv:1908.07999. https://arxiv.org/abs/1908.07999
8. Xiang, S., Cheng, D., Shang, C., Zhang, Y., & Liang, Y. (2022). Temporal and Heterogeneous Graph Neural Network for Financial Time Series Prediction. *CIKM '22*, 3584–3593. https://arxiv.org/abs/2305.08740
9. Xu, W., Liu, W., Wang, L., Xia, Y., Bian, J., Yin, J., & Liu, T.-Y. (2021). HIST: A Graph-based Framework for Stock Trend Forecasting via Mining Concept-Oriented Shared Information. arXiv:2110.13716. https://arxiv.org/abs/2110.13716
10. Chen, Z., Zheng, L. N., Lu, C., Yuan, J., & Zhu, D. (2023). ChatGPT Informed Graph Neural Network for Stock Movement Prediction. KDD 2023 Workshop on Robust NLP for Finance. https://arxiv.org/abs/2306.03763
11. Li, X. V., & Sanna Passino, F. (2024). FinDKG: Dynamic Knowledge Graphs with Large Language Models for Detecting Global Trends in Financial Markets. *ICAIF '24*. https://arxiv.org/abs/2407.10909
12. Phan, P. L., Phan, T. K., Nguyen, V. T., & Tran, T. H. (2026). A Dynamic Dual-Graph GCN-GRU Framework for Stock Movement Prediction. *IJITCS*, 18(5), 190–216. https://www.mecs-press.org/ijitcs/ijitcs-v18-n5/v18n5-12.html

**Công cụ đồ thị**

13. Edge, D., et al. (2024). From Local to Global: A Graph RAG Approach to Query-Focused Summarization. arXiv:2404.16130. https://arxiv.org/abs/2404.16130
14. Guo, Z., Xia, L., Yu, Y., Ao, T., & Huang, C. (2024). LightRAG: Simple and Fast Retrieval-Augmented Generation. arXiv:2410.05779. https://github.com/HKUDS/LightRAG
15. Graphify-Labs. graphify (README). https://github.com/Graphify-Labs/graphify
16. Neo4j Labs. LLM Knowledge Graph Builder. https://github.com/neo4j-labs/llm-graph-builder
17. Apache AGE release notes. https://age.apache.org/release-notes
18. vnstock – Thông tin công ty. https://vnstocks.com/docs/vnstock/thong-tin-cong-ty

**Tiếng Việt**

19. Mai, V. T., Le, H.-Q., Can, D.-C., Nguyen, T. M. H., Nguyen, T. N. L., & Doan, T. T. (2020). Overview of VLSP RelEx Shared Task: A Data Challenge for Semantic Relation Extraction from Vietnamese News. *VLSP 2020*, 92–98. https://aclanthology.org/2020.vlsp-1.17
20. Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained Language Models for Vietnamese. arXiv:2003.00744.
21. Nguyen, L. T., & Nguyen, D. Q. (2021). PhoNLP. arXiv:2101.01476.
22. Phan, L., et al. (2022). ViT5. arXiv:2205.06457.
23. Truong, T. H., et al. (2021). COVID-19 Named Entity Recognition for Vietnamese (PhoNER_COVID19). arXiv:2104.03879.

**Nguồn sự kiện Vingroup** (đã dẫn trong mục 6): VnExpress (14/05/2025, 25/12/2025, 03/12/2019); Tuổi Trẻ (14/05/2025); The Investor (01/04/2025); Vietcap và Báo Đầu tư (VPL 13/05/2025); Vingroup.net (VFS 15/08/2023); The Leader (29/05/2025); Nhân Dân; Người Quan Sát; nhadautu.vn; lsvn.vn.

---

*Số liệu ở mục 1 do agent tính trực tiếp từ `news_daily_pc1/News/v2/data_v2_4/full_canonical_news_v2_4.parquet` ngày 01/12/2026 (chỉ đọc). Kiểm tra Wikidata bằng SPARQL cùng ngày.*
