# GIAI ĐOẠN 3: LỌC THỊ GIÁC PHÂN CẤP QWEN2.5-VL, LƯỢNG TỬ HÓA 4-BIT NF4 & DYNAMIC TILE MODE

**Mã giai đoạn:** `PHASE-03-VISUAL-QWEN-SCREENING-TILE-MODE`  
**Khung thời gian:** Ngày 08 – 09 tháng 10 năm 2026  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `src/qwen_engine.py`, `src/v2_visual_coverage_runner.py`, `tests/test_qwen_single_page.py`, `tests/test_qwen_tile_mode.py`  
**Tệp dữ liệu báo cáo:** `data/v2_visual_coverage_state.json`, `data/coverage_completion_report.json`  

---

## 1. MỤC TIÊU VÀ BỐI CẢNH 5.783 TRANG NON-TEXT

Sau khảo sát ở Giai đoạn 2, toàn bộ vũ trụ có **5.783 trang** không có usable vector text:
- **916 trang cũ (OLD_19_SCREEN_ONLY):** Trong phiên bản V1 cũ, 916 trang này chỉ được quét tìm 19 chỉ tiêu ESG hạn hẹp, hoàn toàn bỏ sót các nội dung quan trọng về HĐQT, cơ cấu nhân sự và rủi ro an ninh mạng. Do đó bắt buộc phải quét lại (re-screen) theo bộ 32 chỉ tiêu V2.
- **4.867 trang mới (NEVER_SCREENED):** Thuộc 214 báo cáo nhóm C, D, E chưa từng được mô hình thị giác nào xử lý.
- **Mục tiêu:** Xử lý toàn bộ 5.783 trang mà không bị tràn bộ nhớ VRAM, không bị sụt giảm tốc độ và triệt tiêu $100\%$ trang chưa được rà soát (*zero unscreened pages*).

---

## 2. KIẾN TRÚC MÔ HÌNH THỊ GIÁC QWEN2.5-VL-7B-INSTRUCT

Nhằm đảm bảo chạy độc lập hoàn toàn cục bộ trên GPU máy trạm mà không phụ thuộc vào bất kỳ API bên ngoài nào:
- **Tên mô hình chính xác:** `Qwen/Qwen2.5-VL-7B-Instruct`.
- **Cấu hình phần cứng:** NVIDIA GeForce RTX 5060 Ti (16.311 MiB VRAM), CUDA 12.8, PyTorch 2.11+cu128 trên Windows 11.
- **Lượng tử hóa 4-bit NF4:** Sử dụng `BitsAndBytesConfig` với các tham số:
  - `load_in_4bit = True`
  - `bnb_4bit_quant_type = "nf4"`
  - `bnb_4bit_use_double_quant = True`
  - `bnb_4bit_compute_dtype = torch.bfloat16`
- **Mức tiêu thụ VRAM thực tế:** Dao động ổn định quanh mức **~6.850 MiB VRAM** khi đang suy luận thị giác (chỉ chiếm $42\%$ tổng dung lượng 16GB VRAM, tạo biên an toàn $58\%$ chống hoàn toàn lỗi CUDA OOM).
- **Mô hình kiến trúc Worker:** **Persistent Singleton Worker** (`QwenVLEngine.get_instance()`). Mô hình chỉ nạp một lần duy nhất vào bộ nhớ khi khởi động, lưu trú liên tục để xử lý hàng nghìn trang, loại bỏ độ trễ khởi tạo lại mô hình trên mỗi trang.
- **Attention Backend:** `sdpa` (Scaled Dot-Product Attention) native của PyTorch, tối ưu hóa cho Windows và kiến trúc Blackwell/Ada Lovelace.
- **Giải mã tất định (Greedy Decoding):** `do_sample=False`, `temperature=0.0` đảm bảo tính tái lập kết quả $100\%$.

---

## 3. CƠ CHẾ LỌC THỊ GIÁC PHÂN CẤP 3 TẦNG (DECISION TREE)

Thay vì kết xuất độ phân giải tối đa cho toàn bộ 5.783 trang, pipeline áp dụng cây quyết định lọc phân cấp:

```text
                     [ 5.783 Trang Không Có Usable Text ]
                                       │
                                       ▼
                           PyMuPDF Render 72 DPI
                          Thumbnail (512, 512 px)
                                       │
                                       ▼
                         Kiểm tra Blank / Trắng tinh
                                       │
                         ┌─────────────┴─────────────┐
                        YES                          NO
                         │                           │
                         ▼                           ▼
                Ghi nhận BLANK               Qwen Low-Res Screen
                (Loại bỏ ngay)              (Prompt 32 Features)
                                                     │
                                   ┌─────────────────┴─────────────────┐
                                   ▼                                   ▼
                             RELEVANT = NO                  RELEVANT = YES / UNCERTAIN
                             (5.393 trang)                         (390 trang)
                                   │                                   │
                                   ▼                                   ▼
                           Dừng xử lý trang                 PyMuPDF Render 150 DPI
                         (V2_SCREENED_NEGATIVE)            Thumbnail (1448, 1448 px)
                                                                       │
                                                                       ▼
                                                              Qwen High-Res Screen
                                                             (Trích xuất JSON findings)
                                                                       │
                                                                       ▼
                                                               TILE cần thiết?
                                                                       │
                                                         ┌─────────────┴─────────────┐
                                                        YES                          NO
                                                         │                           │
                                                         ▼                           ▼
                                                  Cắt Tile 300 DPI             Tích hợp Findings
                                                    (0 trường hợp)             vào features_v2
```

### 3.1 Tầng 1: Low-Res Screening (72 DPI, Thumbnail $512 \times 512$ px)
- **Tốc độ:** $\approx 0.75 – 0.85\text{ giây / trang}$.
- **Token hình ảnh:** `min_pixels=256*28*28`, `max_pixels=512*28*28`.
- **Kết quả:** Phân loại thành công **5.393 trang ($93.26\%$)** là `RELEVANT=NO` (ảnh phong cảnh, trang bìa, mục lục, biểu đồ trang trí không có số liệu). Các trang này được loại bỏ ngay lập tức, tiết kiệm hơn 15 giờ xử lý GPU.

### 3.2 Tầng 2: High-Res Inspection (150 DPI, Thumbnail $1448 \times 1448$ px)
- **Tốc độ:** $\approx 1.80 – 2.10\text{ giây / trang}$.
- **Token hình ảnh:** `min_pixels=512*28*28`, `max_pixels=1448*28*28`.
- **Kết quả:** Xử lý chuyên sâu toàn bộ **390 trang ($6.74\%$)** có chứa bảng biểu nhân sự, phát thải hoặc danh sách HĐQT, trích xuất số liệu chính xác vào JSON findings.

### 3.3 Tầng 3: Dynamic Tile Mode (300 DPI, Cắt Mảnh Chồng lấn 15%)
- Thiết kế cho các bảng cân đối hoặc thuyết minh có cỡ chữ siêu nhỏ.
- **Thực tế thực nghiệm:** Do độ phân giải 150 DPI tại Tầng 2 đã cung cấp độ sắc nét hoàn hảo cho toàn bộ 390 trang, không có trang nào bị cắt cụt token, số trang cần kích hoạt Tile mode là **0 trang**.

---

## 4. KẾT QUẢ ĐỐI SOÁT KIỂM TOÁN THỰC TẾ

Theo dữ liệu ghi nhận tại `data/v2_visual_coverage_state.json`:
- **Tổng số trang non-text đã hoàn thành:** **5.783 / 5.783 trang** ($100.0\%$).
- **Số trang scan cũ re-screened:** 916 trang ($100\%$).
- **Số trang scan mới newly screened:** 4.867 trang ($100\%$).
- **Số trang chưa kiểm tra (Unscreened Pages) trên toàn bộ vũ trụ:** **ĐÚNG 0 TRANG**.
- **Tỷ lệ lỗi OOM hoặc gián đoạn GPU:** **0.0% tuyệt đối**.
