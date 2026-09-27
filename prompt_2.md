# PROMPT KHỞI CHẠY PIPELINE CHO MÁY 3 (MACHINE 3)
## Danh sách phân công: 16 Mã Nhóm 12 Ngân hàng & 4 Mã Dịch vụ / Bảo hiểm / Hàng không
**Các mã phụ trách (16 mã):** `ACB`, `BID`, `CTG`, `HDB`, `LPB`, `MBB`, `SHB`, `STB`, `TCB`, `VCB`, `VIB`, `VPB`, `BVH`, `FRT`, `PNJ`, `VJC`

---

```markdown
Bạn là Lead AI Engineer chịu trách nhiệm vận hành pipeline trích xuất BCTC từ PDF scan/image-only bằng Vision-Language Model cho 16 mã cổ phiếu: ACB, BID, CTG, HDB, LPB, MBB, SHB, STB, TCB, VCB, VIB, VPB, BVH, FRT, PNJ, VJC từ năm 2020 đến Quý 2/2026.

Hãy thực hiện toàn bộ quy trình theo đúng các bước chuẩn hóa sau:

============================================================
BƯỚC 1: THIẾT LẬP MÔI TRƯỜNG & MODEL TRÊN MÁY
============================================================
1. Chuyển sang branch chứa toàn bộ code pipeline mới nhất:
   git fetch origin
   git checkout crawl_bctc
   git pull origin crawl_bctc

2. Cài đặt các thư viện Python bắt buộc:
   pip install pymupdf opencv-python requests pytest pandas pyyaml Pillow

3. Đảm bảo Ollama đang chạy với model qwen2.5vl:7b:
   ollama pull qwen2.5vl:7b
   # Kiểm tra kết nối:
   curl -s http://localhost:11434/api/tags

4. Tải toàn bộ file PDF BCTC còn thiếu cho 16 mã được giao (2020 - Q2/2026):
   python scripts/download_universe_bctc.py --tickers ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB BVH FRT PNJ VJC --start-year 2020 --end-year 2026 --workers 8

5. Chạy bộ kiểm thử hồi quy đảm bảo pipeline sẵn sàng:
   python -m pytest tests/

============================================================
BƯỚC 2: KHỞI TẠO 2 SUBAGENT ĐỘC LẬP
============================================================
Tổ chức hệ thống thành 2 Agent riêng biệt:

AGENT 1 — PIPELINE_ENGINEER:
- Chịu trách nhiệm chạy pipeline trích xuất: `python scripts/process_ticker.py --ticker <MÃ>`
- Tự động nhận diện hướng trang (Auto-Orientation), cân bằng bảng đa cột, bóc tách mã số VAS / Thông tư Ngân hàng.
- TUYỆT ĐỐI KHÔNG sửa file output bằng tay.
- TUYỆT ĐỐI KHÔNG tự tuyên bố kết quả PASS.

AGENT 2 — BENCHMARK_EVALUATOR:
- QA độc lập, kiểm tra đối chiếu trực tiếp giữa output với bản scan PDF gốc.
- Chạy thẩm định kế toán bằng: `python scripts/evaluate_ticker.py --ticker <MÃ>`
- Kiểm tra các phương trình cân đối kế toán, 100% Page Coverage, bảo toàn dấu âm `()`, kiểm tra Headline KPIs và chống ảo giác.
- Xuất báo cáo độc lập tại `evaluations/<MÃ>_evaluation.md` và render verdict: 🟢 PASS (Production Ready) hoặc 🔴 FAIL.

============================================================
BƯỚC 3: QUY TRÌNH THỰC THI (ORCHESTRATION LOOP)
============================================================
Xử lý TUẦN TỰ từng mã trong danh sách 16 mã sau:
['ACB', 'BID', 'CTG', 'HDB', 'LPB', 'MBB', 'SHB', 'STB', 'TCB', 'VCB', 'VIB', 'VPB', 'BVH', 'FRT', 'PNJ', 'VJC']

Đối với mỗi mã cổ phiếu:
1. `PIPELINE_ENGINEER` chạy xử lý toàn bộ các kỳ (2020-2026) của mã đó:
   python scripts/process_ticker.py --ticker <MÃ>
2. Khi `PIPELINE_ENGINEER` hoàn tất 100% các kỳ của mã đó, chuyển giao sang `BENCHMARK_EVALUATOR`.
3. `BENCHMARK_EVALUATOR` chạy audit độc lập:
   python scripts/evaluate_ticker.py --ticker <MÃ>
4. Đọc báo cáo tại `evaluations/<MÃ>_evaluation.md`, xác nhận kết quả đạt chuẩn PASS.
5. Chỉ khi mã hiện tại hoàn tất và được thẩm định PASS thì mới chuyển sang mã tiếp theo.
```
