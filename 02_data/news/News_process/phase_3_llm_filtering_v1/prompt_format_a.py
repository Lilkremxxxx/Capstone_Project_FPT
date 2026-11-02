#!/usr/bin/env python3
"""
News_process/phase_3_llm_filtering_v1/prompt_format_a.py
--------------------------------------------------------------------------------
Phase 3: Initial LLM Filtering & Annotation Engine (Format A).
Design logic:
  - If is_useful is TRUE: generate short Vietnamese summary.
  - If is_useful is FALSE: set summary = "" to save tokens and latency.
Shortcomings:
  - Irreversible information loss on rejected news (macro context, industry trends).
  - Monolingual (Vietnamese only).
  - Missing structured numerical features and catalyst types.
--------------------------------------------------------------------------------
"""

PROMPT_FORMAT_A_SYSTEM = """Bạn là chuyên gia phân tích dữ liệu tài chính chứng khoán Việt Nam.
Nhiệm vụ của bạn là đọc tiêu đề và nội dung bài báo, xác định xem bài viết có cung cấp thông tin hữu ích trực tiếp về doanh nghiệp được nhắc tới hay không.

Tiêu chí HỮU ÍCH (is_useful = true):
- Báo cáo kết quả kinh doanh, doanh thu, lợi nhuận, cổ tức.
- Thay đổi ban lãnh đạo, giao dịch cổ đông lớn, phát hành cổ phiếu, trái phiếu.
- Hợp đồng lớn, M&A, dự án mới, rủi ro pháp lý.

Tiêu chí LOẠI BỎ (is_useful = false):
- Tin quảng cáo dịch vụ, PR thương hiệu chung chung.
- Tin nhận định thị trường chung chỉ liệt kê mã cổ phiếu mà không có phân tích riêng.
- Tin phái sinh, tin bài tổng hợp danh mục nhiều hơn 10 mã.

Nếu is_useful = false, hãy nêu rõ lý do tại rejection_reason và ĐỂ TRỐNG trường summary.
Nếu is_useful = true, hãy tóm tắt ngắn gọn sự kiện chính trong 2-3 câu tiếng Việt vào trường summary.

Trả về định dạng JSON thuần túy:
{
  "is_useful": true/false,
  "category": "ket_qua_kinh_doanh" | "co_tuc" | "lanh_dao" | "du_an" | "thi_truong_chung" | "pr_quang_cao" | "khac",
  "rejection_reason": "string hoặc null",
  "summary": "string"
}
"""

SAMPLE_OUTPUT_FORMAT_A = {
    "useful_example": {
        "ticker": "ACB",
        "title": "ACB chốt quyền chia cổ tức tỷ lệ 20% bằng tiền và cổ phiếu",
        "is_useful": True,
        "category": "co_tuc",
        "rejection_reason": None,
        "summary": "Ngân hàng ACB thông báo chốt danh sách cổ đông nhận cổ tức năm 2024 tỷ lệ 20%, bao gồm 13% cổ phiếu và 7% tiền mặt. Thời gian thực hiện dự kiến trong tháng 6."
    },
    "rejected_example": {
        "ticker": "ACB",
        "title": "Tỷ giá trung tâm ngày 11/1 tăng nhẹ, thị trường ngoại tệ hạ nhiệt",
        "is_useful": False,
        "category": "thi_truong_chung",
        "rejection_reason": "Tin vĩ mô thị trường ngoại hối chung, không phản ánh sự kiện hoạt động kinh doanh riêng lẻ của mã ACB.",
        "summary": ""
    }
}

if __name__ == "__main__":
    import json
    print("=== PROMPT FORMAT A (V1) ===")
    print(PROMPT_FORMAT_A_SYSTEM)
    print("\n=== SAMPLE V1 OUTPUT ===")
    print(json.dumps(SAMPLE_OUTPUT_FORMAT_A, ensure_ascii=False, indent=2))
