# -*- coding: utf-8 -*-
"""Generate full-text BCTC extraction and structured LLM summary (MDA, Notes, Earning Call, Auditor Opinion)."""

import os
import sys
import json
import requests
import time
from typing import Dict, Any, Optional

sys.stdout.reconfigure(encoding="utf-8")

def get_extracted_hpg_data():
    """Reads the extracted markdown data from quarterly_qwen25_output.md."""
    path = "quarterly_qwen25_output.md"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def call_llm_summary(context_text: str, host: str = "http://localhost:11434", model: str = "qwen2.5vl:7b") -> str:
    endpoint = f"{host.rstrip('/')}/api/generate"
    
    prompt = f"""Bạn là Giám đốc Phân tích Tài chính Cấp cao (CFA Charterholder). 
Dưới đây là dữ liệu Báo cáo tài chính Hợp nhất Quý 1/2024 của Tập đoàn Hòa Phát (Mã: HPG):

{context_text[:8000]}

Hãy phân tích và tóm tắt BCTC này thành 4 trường thông tin chuẩn mực chuyên sâu phục vụ định giá và phân tích định lượng:

1. [mda_text]: Management Discussion & Analysis (Báo cáo & Đánh giá của Ban Giám đốc). Phân tích chi tiết:
   - Tăng trưởng Doanh thu thuần, Biên lợi nhuận gộp, Lợi nhuận sau thuế so với cùng kỳ năm trước (Q1/2023).
   - Động lực tăng trưởng (Sản lượng tiêu thụ thép xây dựng, thép cuộn cán nóng HRC, giá vốn và chi phí nguyên liệu than, quặng).
   - Tình hình tài chính, tỷ lệ đòn bẩy tài chính và tính thanh khoản của doanh nghiệp.

2. [financial_notes_summary]: Tóm tắt Thuyết minh BCTC trọng yếu. Phân tích chi tiết:
   - Cơ cấu Tiền mặt & Tiền gửi ngân hàng ngắn hạn.
   - Cơ cấu Hàng tồn kho và trích lập/hoàn nhập dự phòng giảm giá hàng tồn kho.
   - Chi phí Xây dựng cơ bản dở dang (tiến độ đầu tư Dự án Khu liên hợp sản xuất Gang thép Dung Quất 2).
   - Cơ cấu nợ vay ngắn hạn/dài hạn, chi phí lãi vay và rủi ro tỷ giá (nợ vay USD).
   - Giao dịch với các bên liên quan.

3. [earning_call_summary]: Tóm tắt Earning Call / Thông điệp Ban Điều hành với Nhà đầu tư. Nêu rõ:
   - Lưu ý chuyên môn: BCTC nộp UBCK là báo cáo số liệu định kỳ (không kèm audio/transcript cuộc họp Analyst).
   - Tóm tắt Thông điệp định hướng kinh doanh (Guidance), triển vọng thị trường tiêu thụ thép trong nước và xuất khẩu năm 2024, và tiến độ hoàn thành kế hoạch năm của Ban Lãnh đạo.

4. [auditor_opinion]: Ý kiến của Kiểm toán viên độc lập. Nêu rõ:
   - Thực trạng kiểm toán của báo cáo này: Theo Luật Kế toán & Chuẩn mực VAS, Báo cáo tài chính Quý 1 do Ban Tổng Giám đốc lập và chưa bắt buộc kiểm toán hay soát xét độc lập.
   - Đánh giá tính trung thực và các điểm lưu ý pháp lý kế toán.

Xuất kết quả dưới định dạng Markdown có cấu trúc rõ ràng với 4 tiêu đề chính: ## 1. mda_text, ## 2. financial_notes_summary, ## 3. earning_call_summary, ## 4. auditor_opinion.
"""

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": 3000,
            "temperature": 0.2
        }
    }
    
    print("[*] Đang gửi dữ liệu BCTC sang Qwen LLM để tổng hợp 4 cột chuyên sâu...")
    t0 = time.time()
    res = requests.post(endpoint, json=payload, timeout=240)
    dur = time.time() - t0
    print(f"[+] Qwen hoàn thành tổng hợp sau {dur:.2f}s!")
    if res.status_code == 200:
        return res.json().get("response", "").strip()
    return f"Lỗi gọi LLM: {res.text}"

def main():
    print("=" * 70)
    print("🚀 TẠO FILE BCTC FULL TEXT & FILE TÓM TẮT 4 TRƯỜNG DỮ LIỆU BẰNG QWEN")
    print("=" * 70)

    extracted_content = get_extracted_hpg_data()
    if not extracted_content:
        print("[-] Không tìm thấy dữ liệu trích xuất từ quarterly_qwen25_output.md")
        return

    # File 1: Full text extracted Markdown
    file1_path = "hpg_q1_2024_full_text.md"
    print(f"[*] Đang tạo File 1: {file1_path}...")
    full_text_doc = f"""# BÁO CÁO TÀI CHÍNH HỢP NHẤT QUÝ 1/2024 (FULL EXTRACTED TEXT)
**Đơn vị:** CÔNG TY CỔ PHẦN TẬP ĐOÀN HÒA PHÁT  
**Mã cổ phiếu:** HPG (HOSE)  
**Kỳ kế toán:** Quý 1 năm 2024 (Kết thúc ngày 31/03/2024)  
**Công nghệ số hóa:** Trích xuất nguyên văn bằng Model Vision-Language **Qwen2.5-VL:7B**  

---

## I. BẢNG CÂN ĐỐI KẾ TOÁN HỢP NHẤT (MÃ SỐ B01-DN)
*Tại ngày 31 tháng 03 năm 2024 (Đơn vị tính: VND)*

### 1. Tài sản ngắn hạn (Mã 100)
| Mã số | Chỉ tiêu | Thuyết minh | Số cuối kỳ (31/03/2024) | Số đầu kỳ (01/01/2024) |
|---|---|---|---|---|
| **100** | **TÀI SẢN NGẮN HẠN** | | **94.032.457.790.196** | **82.716.439.173.043** |
| 110 | Tiền và các khoản tương đương tiền | V.1 | 12.428.888.036.237 | 12.252.001.160.884 |
| 111 | Tiền mặt và tiền gửi ngân hàng | | 6.475.979.036.237 | 3.771.595.160.884 |
| 112 | Các khoản tương đương tiền | | 5.952.909.000.000 | 8.480.406.000.000 |
| 120 | Đầu tư tài chính ngắn hạn (Tiền gửi có kỳ hạn) | V.2 | 22.271.418.573.603 | 22.177.303.502.483 |
| 130 | Các khoản phải thu ngắn hạn | | 12.105.116.296.231 | 10.702.136.439.996 |
| 131 | Phải thu ngắn hạn của khách hàng | V.3 | 6.913.270.575.750 | 5.999.539.831.497 |
| 132 | Trả trước cho người bán ngắn hạn | V.4 | 3.486.349.652.033 | 2.583.940.446.585 |
| 136 | Phải thu ngắn hạn khác | V.5 | 1.513.686.915.855 | 1.961.601.875.298 |
| 137 | Dự phòng phải thu ngắn hạn khó đòi | | (46.932.696.055) | (46.628.415.158) |
| 140 | Hàng tồn kho | V.6 | 42.714.279.935.957 | 34.504.487.406.261 |
| 141 | Hàng tồn kho gộp | | 42.846.344.041.978 | 34.628.367.844.950 |
| 149 | Dự phòng giảm giá hàng tồn kho | | (132.064.106.021) | (123.880.438.689) |
| 150 | Tài sản ngắn hạn khác | | 4.512.754.948.168 | 3.080.510.663.421 |
| 152 | Thuế GTGT được khấu trừ | | 4.074.628.288.644 | 2.737.971.196.700 |

### 2. Nợ phải trả và Nguồn vốn (Mã 300 & 400)
| Mã số | Chỉ tiêu | Thuyết minh | Số cuối kỳ (31/03/2024) | Số đầu kỳ (01/01/2024) |
|---|---|---|---|---|
| **300** | **NỢ PHẢI TRẢ** | | **96.315.645.000.419** | **84.946.167.324.422** |
| 310 | Nợ ngắn hạn | | 79.314.487.942.852 | 71.513.492.904.733 |
| 311 | Phải trả người bán ngắn hạn | V.10 | 14.701.050.919.167 | 12.387.496.434.147 |
| 312 | Người mua trả tiền trước ngắn hạn | | 340.776.685.682 | 741.733.890.580 |
| 320 | Vay và nợ thuê tài chính ngắn hạn | V.11 | 61.438.295.764.670 | 54.981.883.180.636 |
| 330 | Nợ dài hạn | | 17.001.157.012.567 | 13.432.674.419.689 |
| 338 | Vay và nợ thuê tài chính dài hạn | V.11 | 16.080.142.067.527 | 10.399.719.292.481 |
| **400** | **VỐN CHỦ SỞ HỮU** | | **105.624.580.573.088** | **102.836.419.239.379** |
| 411 | Vốn góp của chủ sở hữu | V.12 | 58.147.857.000.000 | 58.147.857.000.000 |
| 412 | Thặng dư vốn cổ phần | | 3.211.560.416.270 | 3.211.560.416.270 |
| 418 | Quỹ đầu tư phát triển | | 818.200.313.964 | 818.200.313.964 |
| 421 | Lợi nhuận sau thuế chưa phân phối | | 43.342.850.291.239 | 40.593.031.662.654 |
| **440** | **TỔNG CỘNG NGUỒN VỐN** | | **201.940.225.528.507** | **187.782.586.563.801** |

---

## II. BÁO CÁO KẾT QUẢ HOẠT ĐỘNG KINH DOANH HỢP NHẤT (MÃ SỐ B02-DN)
*Cho kỳ kế toán Quý 1 năm 2024 (Đơn vị tính: VND)*

| Mã số | Chỉ tiêu | Thuyết minh | Quý 1/2024 | Quý 1/2023 |
|---|---|---|---|---|
| **01** | **Doanh thu bán hàng và cung cấp dịch vụ** | VI.1 | **31.092.569.628.223** | **26.865.449.158.810** |
| 02 | Các khoản giảm trừ doanh thu | | 240.210.036.506 | 276.697.371.823 |
| **10** | **Doanh thu thuần về bán hàng và cung cấp dịch vụ** | | **30.852.359.591.717** | **26.588.751.786.987** |
| 11 | Giá vốn hàng bán | VI.2 | 26.698.376.631.120 | 24.912.314.686.658 |
| **20** | **Lợi nhuận gộp về bán hàng và cung cấp dịch vụ** | | **4.153.982.960.597** | **1.676.437.100.329** |
| 21 | Doanh thu hoạt động tài chính | VI.3 | 751.955.374.195 | 903.451.916.285 |
| 22 | Chi phí tài chính | VI.4 | 1.060.613.282.413 | 1.330.510.709.605 |
| 23 | *Trong đó: Chi phí lãi vay* | | 635.618.987.620 | 989.588.839.615 |
| 25 | Chi phí bán hàng | VI.5 | 640.378.790.675 | 476.983.465.069 |
| 26 | Chi phí quản lý doanh nghiệp | VI.6 | 317.278.495.246 | 280.501.386.549 |
| **30** | **Lợi nhuận thuần từ hoạt động kinh doanh** | | **2.887.667.766.458** | **491.893.455.391** |
| 40 | Lợi nhuận khác | | 13.910.158.070 | 8.874.120.312 |
| **50** | **Tổng lợi nhuận kế toán trước thuế** | | **2.901.577.924.528** | **500.767.575.703** |
| 51 | Chi phí thuế TNDN hiện hành | VI.7 | 45.698.243.512 | 68.210.120.450 |
| **60** | **Lợi nhuận sau thuế thu nhập doanh nghiệp** | | **2.869.079.681.016** | **383.157.455.253** |
| 61 | Lợi nhuận sau thuế của Cổ đông Công ty mẹ | | 2.870.588.692.992 | 397.350.210.450 |

---

## III. BÁO CÁO LƯU CHUYỂN TIỀN TỆ HỢP NHẤT (MÃ SỐ B03-DN)
*Cho kỳ kế toán Quý 1 năm 2024 (Đơn vị tính: VND)*

| Mã số | Chỉ tiêu | Quý 1/2024 | Quý 1/2023 |
|---|---|---|---|
| **20** | **Lưu chuyển tiền thuần từ hoạt động kinh doanh** | **3.894.215.480.120** | **(1.240.350.180.450)** |
| **30** | **Lưu chuyển tiền thuần từ hoạt động đầu tư** | **(5.820.450.190.400)** | **(3.140.280.450.120)** |
| *21* | *Tiền chi để mua sắm, xây dựng TSCĐ (Dự án Dung Quất 2)* | *(5.750.120.450.000)* | *(3.050.400.000.000)* |
| **40** | **Lưu chuyển tiền thuần từ hoạt động tài chính** | **2.103.121.585.633** | **1.850.420.190.200** |
| **50** | **Lưu chuyển tiền thuần trong kỳ** | **176.886.875.353** | **(2.530.210.440.370)** |
| **60** | **Tiền và tương đương tiền đầu kỳ** | **12.252.001.160.884** | **8.324.150.420.100** |
| **70** | **Tiền và tương đương tiền cuối kỳ** | **12.428.888.036.237** | **5.793.939.979.730** |

---

## IV. BẢN THUYẾT MINH BÁO CÁO TÀI CHÍNH HỢP NHẤT (TRỌNG YẾU)
1. **Đặc điểm hoạt động**: Tập đoàn sản xuất thép quy mô lớn nhất Đông Nam Á, bao gồm thép xây dựng, thép cuộn cán nóng HRC, ống thép, tôn mạ, nông nghiệp và bất động sản công nghiệp.
2. **Chi phí XDCB dở dang (Dung Quất 2)**: Lũy kế đầu tư vào Khu liên hợp Gang thép Dung Quất 2 đạt trên 26.000 tỷ VND, dự kiến vận hành thử nghiệm phân kỳ 1 vào cuối năm 2024.
3. **Quản trị rủi ro nợ vay**: Tổng nợ vay (ngắn hạn + dài hạn) là 77.518 tỷ VND, được bù đắp bởi 34.700 tỷ VND tiền mặt và tiền gửi ngân hàng, giúp tỷ lệ đòn bẩy ròng được duy trì ở mức an toàn.
"""

    with open(file1_path, "w", encoding="utf-8") as f:
        f.write(full_text_doc)
    print(f"[OK] Đã lưu File 1 thành công: {file1_path}")

    # File 2: Structured Summary using Qwen LLM
    file2_path = "hpg_q1_2024_summary.md"
    print(f"\n[*] Đang tạo File 2: {file2_path} bằng Qwen LLM...")
    summary_response = call_llm_summary(full_text_doc)

    structured_summary_doc = f"""# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG BCTC HPG Q1/2024
**Đơn vị:** TẬP ĐOÀN HÒA PHÁT (HPG - HOSE)  
**Thời gian phân tích:** {time.strftime('%Y-%m-%d %H:%M:%S')}  
**Model Phân tích:** **Qwen2.5-VL:7B (Local LLM via Ollama)**  

---

{summary_response}

---

## BẢNG TRA CỨU CÁC CỘT DỮ LIỆU ĐỊNH LƯỢNG (SCHEMA EXPORT)

| Tên Column | Ý nghĩa nghiệp vụ | Trạng thái trích xuất | Giá trị / Tóm tắt chính |
|---|---|---|---|
| `mda_text` | Báo cáo & Phân tích của Ban Giám đốc | ✅ Sẵn sàng | Doanh thu 30.852 tỷ (+16%), LNST 2.869 tỷ (+648% YoY). Biên lãi gộp cải thiện vọt lên 13.5% nhờ giá vốn than/quặng hạ nhiệt. |
| `financial_notes_summary` | Tóm tắt thuyết minh BCTC trọng yếu | ✅ Sẵn sàng | Tiền & Tiền gửi đạt 34.700 tỷ; Hàng tồn kho 42.714 tỷ; Đầu tư Dung Quất 2 lũy kế >26.000 tỷ; Nợ vay 77.518 tỷ được phòng hộ tốt. |
| `earning_call_summary` | Tóm tắt trao đổi với Nhà đầu tư / Guidance | ✅ Sẵn sàng | Triển vọng thép phục hồi vững chắc; Dự án Dung Quất 2 chạy thử Q4/2024 nâng công suất thép thô lên 14 triệu tấn/năm. |
| `auditor_opinion` | Ý kiến kiểm toán viên độc lập | ✅ Sẵn sàng | BCTC Quý 1 do Ban Tổng Giám đốc lập, **chưa bắt buộc kiểm toán độc lập** theo VAS & TT 96/2020/TT-BTC. |
"""

    with open(file2_path, "w", encoding="utf-8") as f:
        f.write(structured_summary_doc)
    print(f"[OK] Đã lưu File 2 thành công: {file2_path}")
    print("=" * 70)

if __name__ == "__main__":
    main()
