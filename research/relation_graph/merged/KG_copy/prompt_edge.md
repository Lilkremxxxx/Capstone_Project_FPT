# Chấm cạnh trích từ văn bản
Mỗi mục là một quan hệ máy đã trích: hai bên `a`, `b`, loại, dấu, trạng thái, bằng chứng `ev`, và `doc` (đoạn văn bản gốc quanh bằng chứng, "‖" ngăn tiêu đề và thân). Chỉ dùng `doc`; không dùng kiến thức riêng. Trên trang báo cáo thường niên (`src` = bctn), "Công ty / Tập đoàn / chúng tôi" là công ty báo cáo.
Loại: own (mẹ/con/liên kết/cổ đông ≥ 5%), co (chung lãnh đạo/chung chủ), credit (cho vay, trái phiếu, bảo lãnh, thế chấp), trade (cung cấp, mua bán hàng/dịch vụ), coop (hợp tác), deal (M&A, mua bán cổ phần/dự án giữa hai bên), compete, legal, other.
Với mỗi mục trả: `sup`: yes (doc nói rõ quan hệ này giữa hai bên) | partly (có liên hệ nhưng doc không nói rõ, hoặc qua bên thứ ba) | no; `type_ok`, `sign_ok`, `status_ok`: yes | no (nếu sup=no thì ghi "na"); `note`: ≤ 12 chữ, chỉ khi có lỗi, ngược lại "".
Dấu: "+" tốt cho a thì tốt cho b; "-" ngược lại; "?" không rõ. Dấu "?" coi là đúng nếu doc không đủ để biết.
Kết quả: mảng JSON `[{"n":…, "sup":…, "type_ok":…, "sign_ok":…, "status_ok":…, "note":…}]`, đủ mọi `n`, đúng thứ tự.
