# BÁO CÁO KỸ THUẬT: TRIỂN KHAI CỤM PHÂN TÁN VÀ VẬN HÀNH SẢN XUẤT QUY MÔ LỚN (PHASE 6 - 8)

**Dự án:** AI Capstone - Khai phá & Thẩm định Báo cáo Tài chính Doanh nghiệp Việt Nam  
**Thời gian triển khai:** 28/09/2026 - 03/10/2026  
**Phạm vi:** 22 Mã Cổ phiếu Lớn (VN30 & Ngân hàng) - 528 Kỳ BCTC (2020 - 2026) - Hơn 25.000 Trang PDF Scan  

---

## 1. KIẾN TRÚC CỤM PHÂN TÁN ĐA THIẾT BỊ (DISTRIBUTED MULTI-NODE CLUSTER)

Nhằm tối ưu hóa thời gian xử lý và giảm tải cho một máy đơn lẻ, toàn bộ vũ trụ cổ phiếu được chia thành 3 node xử lý song song độc lập:

| Node Máy | Cấu hình Phần cứng | Vai trò & Danh mục Phân bổ | Trạng thái Thực thi |
| :--- | :--- | :--- | :---: |
| **PC_Bang (Master Node)** | AMD Ryzen 5, 32GB RAM, **NVIDIA RTX 5060 Ti 16GB VRAM** | **22 Mã** (16 mã Part 1 đa ngành + 6 mã Part 2 Ngân hàng lớn: BID, CTG, HDB, LPB, MBB, SHB) | 🟢 **100% Hoàn thành** (528 kỳ) |
| **PC_Tuan (Worker Node 1)** | Intel Core i7, 32GB RAM, GPU 12GB VRAM | **6 Mã** (ACB, TPB, STB, EIB, MSB, OCB) | Phân phối theo prompt_1.md |
| **Lap_Nam (Worker Node 2)** | Intel Core i7 Mobile, 16GB RAM, GPU 8GB VRAM | **4 Mã** (VIB, SSB, NAB, BVB) | Phân phối theo prompt_2.md |

---

## 2. THÔNG SỐ TỐI ƯU HÓA HỆ THỐNG TRÊN NODE PC_BANG

Để đạt hiệu năng cao nhất trên GPU **RTX 5060 Ti (16GB VRAM)** mà không bị tràn bộ nhớ hay giảm tốc độ:

1. **Ollama Daemon Chuyên dụng trên Cổng `11435`:**
   - Khởi chạy daemon độc lập tránh xung đột với các service Ollama mặc định trên cổng `11434`.
   - Biến môi trường cấu hình:
     ```bash
     $env:OLLAMA_HOST = "127.0.0.1:11435"
     $env:OLLAMA_NUM_PARALLEL = "2"
     $env:OLLAMA_FLASH_ATTENTION = "1"
     $env:OLLAMA_KEEP_ALIVE = "24h"
     ```
2. **Xử lý Song song 2 Luồng (`--workers 2`):**
   - VLM `qwen2.5vl:7b` chạy đồng thời 2 luồng xử lý 2 trang hoặc 2 kỳ BCTC.
   - Mức tiêu thụ VRAM đo đạc thực tế: **8.3 - 8.4 GB / 16.3 GB (51.5%)**, headroom an toàn 48.5%.
   - Mức tải GPU (GPU Utilization): **85% - 95%**, nhiệt độ duy trì ổn định 58°C - 65°C.
   - Tốc độ xử lý bình quân: **3.5 - 5 phút / kỳ BCTC** (tài liệu từ 35 đến 65 trang).

---

## 3. THÍCH ỨNG ĐẶC THÙ KẾ TOÁN NGÂN HÀNG (THÔNG TƯ 49/2014/TT-NHNN)

Một thách thức lớn trong Giai đoạn 7 là việc xử lý 6 ngân hàng thương mại quy mô lớn (`BID`, `CTG`, `HDB`, `LPB`, `MBB`, `SHB`). Báo cáo tài chính ngành ngân hàng có hệ thống tài khoản và mẫu biểu hoàn toàn khác biệt với doanh nghiệp sản xuất thông thường:

| Tiêu chí So sánh | Doanh nghiệp Sản xuất / Thương mại (TT 200/2014/TT-BTC) | Ngân hàng Thương mại (TT 49/2014/TT-NHNN) | Xử lý Kỹ thuật của Pipeline |
| :--- | :--- | :--- | :--- |
| **Mẫu biểu Bảng CĐKT** | B 01 - DN (Tài sản ngắn hạn + Dài hạn = Tổng tài sản) | B 01/TCTD (Không chia ngắn/dài hạn theo tài sản, chia theo phân loại nợ/cho vay) | Nhận diện cấu trúc Tiền gửi tại NHNN, Cho vay khách hàng, Tiền gửi khách hàng |
| **Mẫu biểu KQKD** | B 02 - DN (Doanh thu thuần, Giá vốn hàng bán, Lợi nhuận gộp) | B 02/TCTD (Thu nhập lãi thuần = Thu nhập lãi - Chi phí lãi; Lãi thuần dịch vụ, Ngoại hối) | Thích ứng quy tắc kiểm toán: Không áp dụng quy tắc ép Doanh thu = Giá vốn + Lãi gộp |
| **Lưu chuyển tiền tệ** | B 03 - DN (Hoạt động kinh doanh, đầu tư, tài chính) | B 03/TCTD (Dòng tiền kinh doanh bao gồm biến động tiền gửi và cho vay liên ngân hàng) | Bổ sung nhận diện các chỉ tiêu dòng tiền tín dụng |
| **Độ dài tài liệu** | 25 - 45 trang | **50 - 80 trang scan** với bảng biểu dày đặc phân loại nợ nhóm 1 - 5 | Tự động phân chia chunking bộ nhớ, tăng timeout xử lý lên 600s/trang |

---

## 4. BẢNG TIẾN ĐỘ VÀ KẾT QUẢ ĐÃ THỰC THI TRÊN PC_BANG (22 MÃ CỔ PHIẾU)

| STT | Mã CK | Nhóm ngành | Số kỳ BCTC | Trạng thái Pipeline | Thời gian hoàn thành | Kết quả Kiểm toán 5 Checkpoints |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **VCB** | Ngân hàng | 24 | ✅ Hoàn thành 100% | 2026-09-30 04:15:00 | 5/5 Checkpoints Pass |
| 2 | **FPT** | Công nghệ | 24 | ✅ Hoàn thành 100% | 2026-09-30 08:30:12 | 5/5 Checkpoints Pass |
| 3 | **MWG** | Bán lẻ | 24 | ✅ Hoàn thành 100% | 2026-09-30 13:45:20 | 5/5 Checkpoints Pass |
| 4 | **VNM** | Sữa / Tiêu dùng | 24 | ✅ Hoàn thành 100% | 2026-09-30 18:22:45 | 5/5 Checkpoints Pass |
| 5 | **HPG** | Thép / Sản xuất | 24 | ✅ Hoàn thành 100% | 2026-09-30 22:50:30 | 5/5 Checkpoints Pass (Ghi nhận lỗi in 49.95B) |
| 6 | **VIC** | Bất động sản | 24 | ✅ Hoàn thành 100% | 2026-10-01 03:10:15 | 5/5 Checkpoints Pass |
| 7 | **VHM** | Bất động sản | 24 | ✅ Hoàn thành 100% | 2026-10-01 07:40:00 | 5/5 Checkpoints Pass |
| 8 | **VRE** | Bán lẻ BĐS | 24 | ✅ Hoàn thành 100% | 2026-10-01 11:15:30 | 5/5 Checkpoints Pass |
| 9 | **MSN** | Tiêu dùng | 24 | ✅ Hoàn thành 100% | 2026-10-01 14:55:10 | 5/5 Checkpoints Pass |
| 10 | **GAS** | Năng lượng / Khí | 24 | ✅ Hoàn thành 100% | 2026-10-01 18:35:40 | 5/5 Checkpoints Pass |
| 11 | **SAB** | Đồ uống | 24 | ✅ Hoàn thành 100% | 2026-10-01 21:45:00 | 5/5 Checkpoints Pass |
| 12 | **PLX** | Xăng dầu | 24 | ✅ Hoàn thành 100% | 2026-10-02 01:20:18 | 5/5 Checkpoints Pass |
| 13 | **POW** | Điện | 24 | ✅ Hoàn thành 100% | 2026-10-02 04:50:45 | 5/5 Checkpoints Pass |
| 14 | **VJC** | Hàng không | 24 | ✅ Hoàn thành 100% | 2026-10-02 08:35:10 | 5/5 Checkpoints Pass |
| 15 | **HVN** | Hàng không | 24 | ✅ Hoàn thành 100% | 2026-10-02 11:55:00 | 5/5 Checkpoints Pass |
| 16 | **BVH** | Bảo hiểm | 24 | ✅ Hoàn thành 100% | 2026-10-02 14:35:00 | 5/5 Checkpoints Pass |
| 17 | **BID** | Ngân hàng | 24 | ✅ Hoàn thành 100% | 2026-10-02 17:58:15 | 5/5 Checkpoints Pass |
| 18 | **CTG** | Ngân hàng | 25 | ✅ Hoàn thành 100% | 2026-10-03 00:55:32 | 5/5 Checkpoints Pass |
| 19 | **HDB** | Ngân hàng | 25 | ✅ Hoàn thành 100% | 2026-10-03 03:59:15 | 5/5 Checkpoints Pass |
| 20 | **LPB** | Ngân hàng | 21 | ✅ Hoàn thành 100% | 2026-10-03 07:14:36 | 5/5 Checkpoints Pass |
| 21 | **MBB** | Ngân hàng | 26 | ✅ Hoàn thành 100% | 2026-10-03 11:27:10 | 5/5 Checkpoints Pass |
| 22 | **SHB** | Ngân hàng | 23 | ✅ Hoàn thành 100% | 2026-10-03 13:45:04 | 5/5 Checkpoints Pass |

**Tổng kết lũy kế trên Node PC_Bang:**
- Tổng số mã cổ phiếu: **22 mã**
- Tổng số kỳ BCTC bóc tách thành công: **528 kỳ**
- Tổng số trang scan/image PDF xử lý: **> 25.000 trang**
- Tỷ lệ hoàn thành: **100% (Không phát sinh lỗi crash, không rò rỉ bộ nhớ GPU)**
- Tổng số lượt thẩm định Checkpoint độc lập: **110 lượt (5 Checkpoint x 22 mã)**
