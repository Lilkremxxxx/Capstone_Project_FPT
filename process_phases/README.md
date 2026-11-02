# Process Phases

One file per major phase. The coding agent decides phase boundaries: a phase closes when its exit criteria are met, then the next `NN_<phase>.md` is opened.

Các giai đoạn **trước** khi dùng bang-skill (21/10/2026) đã ghi chi tiết ở chỗ khác. Thư mục này bắt đầu từ giai đoạn đang làm.
- Train FinSTAR 18–21/10: `Training_model/process_phases/` (01–14).
- Xử lý BCTC: `BCTC_Crawler/BCTC_Process/` (01–11).
- Tin tức, BCTN/ESG, OHLCV và vĩ mô: `Final_Capstone/Capstone_Project_FPT/` (`News_Process`, `BCTN_ESG_Process`, `OHLCV_MACRO_Process`).

| # | Phase | Status | Start | End | File |
|---|-------|--------|-------|-----|------|
| 01 | Tách head, chia train 4 máy (data v4_1) | done | 2026-10-21 | 2026-10-28 | [01_tach_head_4_may.md](01_tach_head_4_may.md) |
| 02 | Test một lần, live benchmark và viết báo cáo | in-progress | 2026-10-28 | - | [02_test_mot_lan_va_viet.md](02_test_mot_lan_va_viet.md) |

Báo cáo chính (model cuối head 1 + head 2): [`../BAO_CAO_CHINH.md`](../BAO_CAO_CHINH.md).

Thư mục, hướng thử đã dọn và đóng góp của chúng: [thu_muc_da_don.md](thu_muc_da_don.md).
