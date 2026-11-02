# PHASE 3: TỔNG HỢP GROUND TRUTH GIẢI TRÌNH CÓ BẰNG CHỨNG (XAI EVIDENCE SYNTHESIS)

> **Mục tiêu:** Tạo ra nhãn văn bản giải trình lý giải mục tiêu ($\mathbf{T}_{\text{explanation\_gt}}$) cho từng mẫu huấn luyện để huấn luyện nhánh sinh ngôn ngữ (LM Head) của Qwen2.5-1.5B qua Supervised Fine-Tuning (SFT Loss $\mathcal{L}_{\text{LM}}$). Văn bản giải trình phải tuân thủ chuẩn mực phân tích tài chính CFA, bám sát $100\%$ các con số thực tế trong DB và có gắn thẻ nguồn gốc (`[SRC: ...]`).

---

## 1. NGUYÊN TẮC THIẾT KẾ XAI TRONG FINSTAR

1. **Chống ảo giác tuyệt đối (Zero Hallucination Tolerance):** Mọi con số (doanh thu, lợi nhuận, tỷ lệ cổ tức, giá trị giao dịch, khối lượng...) xuất hiện trong văn bản giải trình bắt buộc phải là tập con chính xác $100\%$ của Fact Sheet trích xuất từ database.
2. **Khóa thời gian giải trình:** Lời giải thích chỉ được dùng các dữ kiện xảy ra trước hoặc tại thời điểm $t$. Tuyệt đối không được giải thích xu hướng 5 ngày tới bằng cách nhắc trước sự kiện xảy ra ở $t+2$ hay $t+3$.
3. **Nhận diện cơ chế phản ứng thị trường (Counterfactual Dynamics):**
   - Không áp đặt tư duy ngây thơ: *"Tin tốt $\rightarrow$ Bắt buộc viết giải trình là giá TĂNG"*.
   - Trong tài chính thực tế, có các hiện tượng kinh điển:
     - **Sell the news:** Tin kết quả kinh doanh kỷ lục hoặc cổ tức khủng nhưng giá giảm do đã phản ánh hết vào giá trước đó (*Priced-in*) hoặc dòng tiền chốt lời.
     - **Priced-in / Bắt đáy tin xấu:** Tin xấu ra nhưng giá bật tăng vì thị trường đã chiết khấu quá đà.
   - Giải trình Ground Truth phải dung hòa được giữa **Bản chất thông tin** và **Cân bằng cung cầu kỹ thuật thực tế** tại thời điểm đó.

---

## 2. QUY TRÌNH 3 BƯỚC TẠO GROUND TRUTH GIẢI TRÌNH

### Bước 3.1: Trích xuất Ma trận Dữ kiện (Fact Sheet Extraction)
Tại mỗi quan sát $(i, t)$, trích xuất từ kết quả Phase 2 thành một cấu trúc JSON Fact Sheet:
```json
{
  "ticker": "MBB",
  "date": "2024-04-26",
  "label_direction": "DOWN",
  "excess_return_5d": -2.99,
  "technical_facts": {
    "close": 20350,
    "ma20_gap_pct": 2.18,
    "vol_ratio_20d": 1.11,
    "foreign_net_5d": -1500000
  },
  "fundamental_facts": {
    "quarter": 1, "year": 2024,
    "revenue_vnd": 12500000000000,
    "net_profit_vnd": 5780000000000,
    "yoy_profit_growth_pct": 12.5,
    "mda_quote": "Thu nhập lãi thuần tăng trưởng ổn định trong khi chi phí trích lập dự phòng giảm 15%."
  },
  "catalyst_facts": [
    {
      "article_id": 12345,
      "event": "Kế hoạch chia cổ tức 35% gồm 3% tiền mặt và 32% cổ phiếu",
      "mechanism": "Áp lực pha loãng cổ phiếu trong ngắn hạn lấn át kỳ vọng cổ tức",
      "source": "CafeF"
    }
  ],
  "esg_facts": {
    "total_score": 0.72,
    "is_big4_audited": true,
    "page": 45
  }
}
```

### Bước 3.2: Lắp khung Lập luận Chuẩn CFA (Deterministic Templating)
Lắp các dữ kiện vào Khung lý giải 4 trụ cột có neo nguồn:
- **Trụ cột 1: Động lượng Kỹ thuật & Dòng tiền** (`[SRC: OHLCV]`)
- **Trụ cột 2: Nền tảng Kinh doanh & BCTC Quý** (`[SRC: BCTC Q{q}/{y}, Tr.{p}]`)
- **Trụ cột 3: Xúc tác Sự kiện & Tin tức** (`[SRC: News ID {id}, {source}]`)
- **Trụ cột 4: Quản trị & Bền vững ESG** (`[SRC: BCTN {y}, Tr.{p}]`)
- **Kết luận:** Tổng hợp cán cân lực kéo - lực cản lý giải cho xu hướng dự báo 5 phiên tới.

### Bước 3.3: Làm mượt văn phong và Kiểm toán Kế toán Tất định (Zero-Corruption Audit)
- Cho phép dùng LLM (Gemini API hoặc Qwen2.5-14B) để diễn đạt tự nhiên hơn dựa trên template ở Bước 3.2 với System Prompt có rào chắn cứng.
- **Bộ kiểm toán tự động (Audit Function):**
  - Quét toàn bộ các chuỗi số thực trong bài văn bằng biểu thức chính quy (Regex).
  - So khớp từng số với danh sách số có trong Fact Sheet.
  - Nếu xuất hiện bất kỳ số nào sai lệch hoặc không tồn tại trong Fact Sheet $\rightarrow$ **Hủy bỏ văn bản LLM sinh, lấy nguyên bản Template tất định ở Bước 3.2**.

---

## 3. TIÊU CHÍ NGHIỆM THU PHASE 3
- [ ] Tỷ lệ bảo toàn số học: $100\%$ (Zero hallucination).
- [ ] Độ phủ trích dẫn nguồn gốc (`[SRC: ...]`): $\ge 95\%$ các câu nhận định đều có nguồn neo.
- [ ] Ngân sách token: Mỗi bài giải trình dao động từ 150 - 300 tokens, đảm bảo nằm gọn trong context window của Qwen2.5-1.5B.
- [ ] Xuất file: `BCTC_Done/finstar/03_groundtruth_explanations.parquet`.
