# ruff: noqa: E501  (long Vietnamese prose)
"""Public legal documents (Vietnamese). Plain data so the API, the SPA and the Google consent screen share one source."""

from __future__ import annotations

UPDATED = "2026-10-20"
CONTACT = "linkgamebb@gmail.com"
APP = "FinSTAR Console"

DOCS: dict[str, dict] = {
    "privacy": {
        "title": "Chính sách quyền riêng tư",
        "updated": UPDATED,
        "sections": [
            {
                "heading": "1. Giới thiệu",
                "body": [
                    f"{APP} là website quản lý đồ án FinSTAR (dự báo xu hướng 5 phiên cho 48 cổ phiếu HOSE), vận hành cho nhóm đồ án tốt nghiệp. "
                    "Chính sách này giải thích chúng tôi thu thập, sử dụng và bảo vệ thông tin của bạn như thế nào khi bạn đăng ký hoặc đăng nhập."
                ],
            },
            {
                "heading": "2. Thông tin chúng tôi thu thập",
                "body": [
                    "Thông tin tài khoản: họ tên, địa chỉ email, và mật khẩu (chỉ lưu dạng băm, không lưu mật khẩu gốc).",
                    "Đăng nhập bằng Google: chúng tôi chỉ nhận email, họ tên và trạng thái xác minh email từ Google (phạm vi openid, email, profile). Chúng tôi không truy cập Gmail, Drive, danh bạ hay dữ liệu Google khác.",
                    "Dữ liệu vận hành: phiên đăng nhập, nhật ký kiểm toán (hành động quản trị, đăng nhập thất bại), tùy chọn giao diện và danh sách mã theo dõi.",
                    "Dữ liệu kỹ thuật tối thiểu: địa chỉ IP và thông tin trình duyệt trong nhật ký máy chủ và do Cloudflare xử lý khi truy cập qua internet.",
                ],
            },
            {
                "heading": "3. Mục đích sử dụng",
                "body": [
                    "Xác thực bạn, phân quyền (thành viên nhóm, quản trị viên), phê duyệt tài khoản mới, bảo mật hệ thống và ghi nhận các thao tác quan trọng.",
                    "Chúng tôi không bán, cho thuê hay chia sẻ thông tin cá nhân của bạn cho bên thứ ba vì mục đích quảng cáo hay thương mại.",
                ],
            },
            {
                "heading": "4. Cookie và lưu trữ cục bộ",
                "body": [
                    "Một cookie phiên (refresh token) kiểu HttpOnly, Secure để giữ bạn đăng nhập. Trình duyệt lưu cục bộ tùy chọn giao diện (độ trong suốt, chủ đề, mã theo dõi). Chúng tôi không dùng cookie quảng cáo hay theo dõi."
                ],
            },
            {
                "heading": "5. Nơi lưu trữ và bên xử lý",
                "body": [
                    "Dữ liệu được lưu trong cơ sở dữ liệu PostgreSQL đặt trên máy chủ riêng của nhóm. Truy cập từ internet đi qua Cloudflare (proxy và tunnel). Đăng nhập Google do Google LLC xử lý theo chính sách riêng của Google."
                ],
            },
            {
                "heading": "6. Thời gian lưu giữ",
                "body": [
                    "Thông tin tài khoản được giữ cho đến khi bạn yêu cầu xóa. Phiên đăng nhập hết hạn tự động sau 30 ngày không dùng. Bản sao lưu cơ sở dữ liệu được giữ tối đa 14 ngày."
                ],
            },
            {
                "heading": "7. Quyền của bạn",
                "body": [
                    f"Bạn có thể yêu cầu xem, sửa hoặc xóa tài khoản và dữ liệu liên quan bằng cách gửi email tới {CONTACT}. Bạn có thể đổi mật khẩu và bật xác thực hai lớp ngay trong mục Bảo mật."
                ],
            },
            {
                "heading": "8. Bảo mật",
                "body": [
                    "Mật khẩu băm bằng Argon2, kết nối mã hóa HTTPS, hỗ trợ passkey và xác thực hai lớp, giới hạn tần suất đăng nhập. Không có hệ thống nào an toàn tuyệt đối; nếu phát hiện sự cố ảnh hưởng đến bạn, chúng tôi sẽ thông báo."
                ],
            },
            {
                "heading": "9. Thay đổi chính sách và liên hệ",
                "body": [
                    f"Chúng tôi có thể cập nhật chính sách này; ngày cập nhật mới nhất nằm ở đầu trang. Mọi câu hỏi xin gửi tới {CONTACT}."
                ],
            },
        ],
    },
    "terms": {
        "title": "Điều khoản sử dụng",
        "updated": UPDATED,
        "sections": [
            {
                "heading": "1. Chấp nhận điều khoản",
                "body": [
                    f"Khi đăng ký hoặc sử dụng {APP}, bạn đồng ý với các điều khoản này. Nếu không đồng ý, vui lòng không sử dụng dịch vụ."
                ],
            },
            {
                "heading": "2. Mục đích và đối tượng",
                "body": [
                    "Dịch vụ phục vụ học tập và nghiên cứu trong khuôn khổ đồ án tốt nghiệp FinSTAR. Tài khoản mới cần được quản trị viên phê duyệt trước khi sử dụng."
                ],
            },
            {
                "heading": "3. Không phải tư vấn đầu tư",
                "body": [
                    "Mọi biểu đồ, số liệu, dự báo của mô hình và lời giải thích hiển thị trên website chỉ mang tính tham khảo và nghiên cứu, không phải lời khuyên đầu tư, khuyến nghị mua bán chứng khoán hay cam kết lợi nhuận. Đầu tư có rủi ro; bạn tự chịu trách nhiệm với quyết định của mình."
                ],
            },
            {
                "heading": "4. Nguồn dữ liệu",
                "body": [
                    "Dữ liệu thị trường lấy từ các nguồn công khai và thư viện vnstock (giấy phép Cộng đồng, dùng cho học tập và nghiên cứu), có thể chậm, thiếu hoặc sai. Chúng tôi không đảm bảo tính chính xác, đầy đủ hay kịp thời."
                ],
            },
            {
                "heading": "5. Tài khoản và bảo mật",
                "body": [
                    "Bạn chịu trách nhiệm giữ bí mật thông tin đăng nhập và mọi hoạt động dưới tài khoản của mình. Không chia sẻ tài khoản; báo ngay cho quản trị viên nếu nghi ngờ bị xâm nhập."
                ],
            },
            {
                "heading": "6. Hành vi bị cấm",
                "body": [
                    "Không tấn công, dò quét lỗ hổng, gây quá tải hệ thống, truy cập trái phép dữ liệu hay tài khoản của người khác, thu thập dữ liệu hàng loạt, hoặc dùng dịch vụ vào mục đích vi phạm pháp luật. Chúng tôi có thể khóa tài khoản vi phạm mà không cần báo trước."
                ],
            },
            {
                "heading": "7. Sở hữu trí tuệ",
                "body": [
                    "Mã nguồn, giao diện và tài liệu của dự án thuộc nhóm đồ án. Dữ liệu và tin tức của bên thứ ba thuộc về chủ sở hữu tương ứng."
                ],
            },
            {
                "heading": "8. Miễn trừ và giới hạn trách nhiệm",
                "body": [
                    'Dịch vụ được cung cấp "nguyên trạng", không có bảo hành. Trong phạm vi pháp luật cho phép, nhóm đồ án không chịu trách nhiệm cho thiệt hại phát sinh từ việc sử dụng hoặc không thể sử dụng dịch vụ, bao gồm thiệt hại tài chính.'
                ],
            },
            {
                "heading": "9. Thay đổi, chấm dứt và liên hệ",
                "body": [
                    f"Chúng tôi có thể sửa đổi điều khoản hoặc ngừng dịch vụ bất cứ lúc nào. Việc tiếp tục sử dụng sau khi thay đổi nghĩa là bạn chấp nhận bản mới. Liên hệ: {CONTACT}. Xem thêm Chính sách quyền riêng tư tại /privacy."
                ],
            },
        ],
    },
}
