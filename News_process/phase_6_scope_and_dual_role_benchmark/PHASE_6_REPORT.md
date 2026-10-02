# BÁO CÁO THỰC NGHIỆM PHASE 6: THU HẸP PHẠM VI (2020 – NAY) & DUAL-ROLE SOTA BENCHMARK

## 1. Đặt Vấn Đề & Hai Quyết Định Chiến Lược

### Quyết Định 1: Thu Hẹp Phạm Vi Dữ Liệu Về 2020 – Nay
* **Cơ sở thực tiễn thị trường tài chính:** Trước năm 2020, thị trường chứng khoán Việt Nam có quy mô thanh khoản rất thấp (2.000 – 4.000 tỷ VNĐ/phiên), số lượng tài khoản nhà đầu tư cá nhân ít, độ phủ của báo chí số còn mỏng. Kể từ năm 2020 (kỷ nguyên Covid-19 và sự bùng nổ tài khoản cá nhân F0), thanh khoản thị trường vọt lên 15.000 – 30.000 tỷ VNĐ/phiên. Báo chí tài chính trực tuyến phản ánh tức thời và chi phối mạnh mẽ tâm lý dòng tiền.
* **Quy mô dữ liệu sau khi tối ưu:** Giai đoạn 2020 – 2026 gồm **61.680 bài báo (chiếm 79.1% tổng kho dữ liệu)**. Việc loại bỏ 16.326 bài báo cũ trước 2020 giúp loại trừ nhiễu từ các chế độ thị trường cũ (regime shift) và tập trung tài nguyên tính toán vào giai đoạn có tính đại diện cao nhất.

### Quyết Định 2: Khung Đánh Giá Mô Hình Kép (Dual-Role Framework)
Thay vì chỉ dùng mô hình ngôn ngữ cho một mục đích đơn lẻ, chúng tôi đề xuất kiến trúc **Dual-Role**:
* **Vai Trò 1: Semantic Event Clustering (Gom Cụm Sự Kiện Ngữ Nghĩa):** Thay thế hoàn toàn thuật toán Jaccard từ vựng (thất bại ở Phase 4), gom chính xác các bài báo cùng nói về một sự kiện nhưng giật tít khác nhau.
* **Vai Trò 2: Financial Consistency Guardrail & Loss (Trọng Tài Giám Sát Nhất Quán):** Mô hình Transformer đa phương thức trong đồ án sẽ có 2 đầu ra (Head):
  * **Prediction Head:** Dự báo xu hướng giá cổ phiếu (Tăng / Giảm).
  * **Explanation Head:** Sinh ra văn bản giải trình lý do (Chain-of-Thought / Rationalization).
  * *Vấn đề rủi ro:* Hiện tượng ảo giác (Hallucination) hoặc mâu thuẫn — mô hình dự báo GIẢM nhưng phần giải trình lại toàn liệt kê tin tức cực tốt (tăng trưởng lợi nhuận 40%, chia cổ tức lớn).  
  * *Giải pháp:* Sử dụng mô hình NLI / Financial Sentiment đóng băng (**Frozen Oracle**) làm **Hàng rào bảo vệ (Guardrail)** để phạt hàm Loss:
    $$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{task}} + \lambda_{\text{consistency}} \cdot \mathcal{L}_{\text{consistency}}$$

---

## 2. Kết Quả Thực Nghiệm Đối Chuẩn (Benchmark) Trên GPU RTX 4060

Thử nghiệm được thực hiện trực tiếp trên phần cứng máy trạm **NVIDIA GeForce RTX 4060 Laptop GPU (8GB VRAM)** với **500 bài báo tóm tắt thực tế** và **các cặp sự kiện thực tế** trích xuất từ kho dữ liệu 2020–2026:

| Mô Hình | Ngôn Ngữ Input | Vai Trò Đề Xuất | Cosine (Cùng SK) | Cosine (Khác SK Cùng Ngày) | **Margin Gap** (Độ phân tách) | Throughput (RTX 4060) | Thời gian mã hóa 61.680 bài |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Lexical Jaccard 5-gram** | Tiếng Việt | Baseline cũ | **0.2865** | 0.0886 | - (Trượt ngưỡng 0.5) | - | - |
| **BKAI SBERT Bi-Encoder** | `summary_vi` | **Clustering (Tiếng Việt)** | **0.8098** | 0.3726 | **+0.4372** (Sắc nét) | **98.2 bài/s** | **~10.4 phút** |
| **PhoBERT Base v2** | `summary_vi` | Backbone Tiếng Việt | 0.9417 | 0.9251 | +0.0165 (Co cụm) | 98.0 bài/s | ~10.5 phút |
| **FinBERT Financial** | `summary_en` | **Clustering & Guardrail (Tiếng Anh)** | **0.9470** | 0.5567 | **+0.3904** (Xuất sắc) | **99.4 bài/s** | **~10.3 phút** |
| **ModernBERT Base** | `summary_en` | Long-Context Backbone | 0.9847 | 0.9577 | +0.0269 (Co cụm) | 69.1 bài/s | ~14.9 phút |
| **DeBERTa-v3 MNLI** | `summary_en` | **Guardrail Oracle (NLI)** | - | - | Entailment / Contradiction | 201 ms/sample | Giám sát suy luận |

---

## 3. Khám Phá Khoa Học Đắt Giá

1. **Hiện tượng Anisotropy (Dị Hướng Vector) của Raw BERT vs SBERT:**
   * Các mô hình Masked LM truyền thống như `PhoBERT` và `ModernBERT` chưa qua huấn luyện tương phản câu (Sentence Contrastive Learning) khiến các vector embedding bị co cụm trong một hình nón hẹp. Do đó, hai bài viết hoàn toàn khác nhau vẫn có Cosine Similarity lên tới $0.92 - 0.95$ (Margin Gap chỉ $+0.01$ đến $+0.02$), gây khó khăn khi chọn ngưỡng gom cụm.
   * Ngược lại, **`BKAI SBERT Bi-Encoder`** (được huấn luyện tương phản chuyên cho độ tương đồng ngữ nghĩa) đạt Margin Gap lên tới **+0.4372** (khi bỏ các JSON keys). Hai bài cùng sự kiện có độ tương đồng $\sim 0.81$, khác sự kiện rớt xuống $\sim 0.37$.
2. **Sức Mạnh Chuyên Biệt Của FinBERT Trong Miền Tài Chính:**
   * Được tiền huấn luyện trên khối văn bản tài chính lớn (Financial News, Reuters, Bloomberg), `FinBERT` phân biệt cực kỳ sắc bén giữa các tin tức về tài chính doanh nghiệp (Margin Gap đạt **+0.3904**).
   * Tốc độ suy luận đạt **21.8 ms/mẫu**, cực kỳ phù hợp để làm Guardrail kiểm tra tính nhất quán giữa dự báo và giải trình.
3. **Tính Khả Thi Của Việc Gom Cụm Toàn Bộ Dữ Liệu:**
   * Với tốc độ mã hóa **~100 bài/giây** trên GPU RTX 4060, việc chuyển đổi toàn bộ 61.680 bài báo giai đoạn 2020–2026 sang vector embedding chỉ mất **đúng 10.3 phút**. Không gây tắc nghẽn tài nguyên phần cứng.

---

## 4. Lộ Trình Triển Khai Kế Tiếp
1. **Hoàn tất 100% tóm tắt Format B** cho các bài báo giai đoạn 2020–2026 qua pipeline song song 23 API keys.
2. **Lọc sạch dữ liệu:** Loại bỏ 100% các bài trước 2020, đóng gói Master Dataset [`data/news_clean_2020_2026.parquet`](file:///home/zafkiel/Workspace/CapstoneProject/data/).
3. **Chạy Phân Cụm Ngữ Nghĩa Toàn Diện (Semantic Event Clustering):** Sử dụng `BKAI SBERT Bi-Encoder` (hoặc `FinBERT`) để tái cấu trúc lại các trường `cluster_id`, `cluster_size`, `log_cluster_size`.
4. **Tích hợp Guardrail Consistency Loss:** Đóng băng mô hình `FinBERT` / `DeBERTa-v3` vào vòng lặp huấn luyện của mô hình Transformer chính.

---
*Tệp tổng hợp số liệu Benchmark:* [`benchmark_summary.json`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_6_scope_and_dual_role_benchmark/benchmark_summary.json)  
*Mã nguồn Benchmark đối chuẩn:* [`benchmark_models.py`](file:///home/zafkiel/Workspace/CapstoneProject/News_process/phase_6_scope_and_dual_role_benchmark/benchmark_models.py)
