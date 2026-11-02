# Tiến độ làm báo cáo (giữ khi ngữ cảnh bị nén)

SP = C:\Users\NhatBang\AppData\Local\Temp\claude\D--Learning-FPT-Semester-9-AI-Capstone\2d401a61-8766-425d-8283-924e16570d5f\scratchpad
Hồ sơ: SP\dossier_{head1,head2,gt,ohlcv_macro,bctc,news,esg,db,live,phase1}.md. Benchmark: SP\bench\bench_{dev,mean,paired,selective}.csv.
Nguồn báo cáo: SP\report\ (phaseN.md, figs.py, build.py). Đầu ra: Final_Capstone/Capstone_Project_FPT/Report/Phase_Reports/ (.docx + .pdf). Không commit.

## Luật đã chốt với advisor
- KHÔNG tính số mới trên test. Bảng test chỉ gồm số đã ghi. Ô thiếu ghi "không chấm lại".
- Hai bảng tách bạch: sổ thí nghiệm (số như đã ghi) và benchmark hài hoà dev (hạng trong ngày).
- Không chạy SPA/Reality Check; đếm số phép thử + nhận xét theo Harvey–Liu–Zhu.
- Không path, không tên file/script/biến môi trường; tên model định nghĩa 1 lần trong bảng ký hiệu; sha chỉ ở phụ lục nếu cần.
- C1–C7 (val/test/live) khác C1–C10 (GT v10–v12 và bảng so laptop). Ghi rõ.
- Chọn số: ưu tiên đã kiểm lại; rồi tài liệu chốt muộn nhất (FROZEN, report_test, BAO_CAO_CHINH).
- Ngôn ngữ: tiếng Việt xen thuật ngữ Anh (như proposal). Định dạng: docx + pdf, bố cục journal một cột.
- Skill ecc:benchmark đo web/API/build, không áp được: nói thẳng khi giao.
- Hỏi người dùng khi giao: vị trí slide Phase 2; quyết định khối ngoại phiên t trong fact sheet; mt_* nhìn trước phiên Mỹ.
- Theo bang-skill: cuối cùng thêm Work log vào Process_phases/02_test_mot_lan_va_viet.md, cập nhật T-043 + task_board, Project_proposal Open questions.

## Phát hiện mới cần vào phần hạn chế
1. 6/8 cột macro mt_* lấy giá Mỹ cùng ngày d (đóng cửa Mỹ có sau 14:45 ngày d). MHQc 79 cột (chấm test) có; MHQc_live thì không. dxy khớp Yahoo cùng ngày 99,95% (lệch 1 ngày 4,44%); brent 100%/2,32%. Hiệu ứng riêng chưa đo; gián tiếp MHQc_live − MHQc dev −0,0019 [−0,0059; +0,0025].
2. Fact sheet head 2: khối ngoại cộng dồn 5/20 phiên gồm cả phiên t (code rolling không shift); 8,49% fact sheet train+val (head2_mask, n 64.826) có dữ kiện này; room ngoại phiên t 11,01%. Head 1 không dùng.
3. 47 mã từ val trở đi (ITA ngừng từ 26/09/2024). "48 mã HOSE": ITA hiện UPCoM.
4. Phần lớn "100% cân đối" BCTC: liabilities = tài sản − vốn chủ nên luôn đúng. Lỗi đơn vị 173 kỳ đã kiểm; 281 chưa tái lập.
5. 420 PDF 2016–2026 nhiều khả năng là BCTC, không phải BCTN. BCTN thật 283.
6. Data paper: 8/13 trích dẫn có lỗi. Literature Review: 12/48 dòng sai thư mục.

## Tiến độ
- [x] Phase 3 bản 1 đã xuất vào Report/Phase_Reports (20 trang). Tiếp: Phase 2, Phase 1 (giao agent viết nháp theo phase3.md và build.py), rồi Work log + task_board.
