# VIC nối tới những mã nào (đồ thị gộp Nam + BCTC)

Đồ thị: `KG_copy/data/frozen_merged_2026-12-02/edge_events.parquet`. Luật hiệu lực của Nam: bằng chứng mới nhất <= ngày xem,
chưa `ended`, không cũ hơn 24 tháng. Đường 2 bước A–X–B chỉ tính khi **cả hai bước** còn hiệu lực ở ngày xem.
Nguồn: `news`/`bctn` = Nam (LLM đọc tin / báo cáo thường niên); `bctc_notes`/`bctc_rpt` = tôi (code đọc bảng thuyết minh BCTC / bảng bên liên quan).
"Số bằng chứng" = số dòng bằng chứng của các loại cạnh đang hiệu lực trong 24 tháng trước ngày xem.

## Ngày xem 2026-12-02

VIC nối tới **13 mã**: BID, CTG, FPT, HDB, MBB, POW, SSI, STB, TCB, VCB, VHM, VPB, VRE.

| Mã | Cạnh trực tiếp (loại) | Số bằng chứng | Nguồn | Từ ngày | Chi tiết (bằng chứng mới nhất) | Đường 2 bước (không hub) | Qua thực thể (5 đầu) |
|---|---|---:|---|---|---|---:|---|
| VHM | coop,credit,deal,other,own | 38 | bctc_notes,bctc_rpt,bctn,news | 2020-04-29 | own: công ty con 72.07% [vic_q2_2026 p.60] / deal: VIC nhận chuyển nhượng cổ phần VinIT từ VHM [CTCP Tập đoàn Vingroup (HOSE: VIC) công ] / credit: VIC dùng tài sản bảo đảm trái phiếu VHM [Vingroup cũng vừa thông qua nghị quyết H] / coop: VIC đứng tên chủ đầu tư, VHM hưởng lợi ích [Tập đoàn Vingroup trực tiếp đứng tên chủ] / other: bên liên quan BCTC: Công ty mẹ Góp vốn cho mục đích hợp tác đầu tư và  [vhm_q2_2026 p.67] | 55 | Công ty Cổ phần Vinschool (other/own, từ 2023-08-31) ; Công ty TNHH Metropolis Hà Nội (own/own, từ 2023-10-25) ; Công ty Cổ phần Tư vấn Đầu tư và Đầu tư Việt Nam ("Công ty Đầu tư Việt Nam") (i) (own/own, từ 2023-10-25) ; Công ty Cổ phần Đô thị Du lịch Cần Giờ (own/own, từ 2023-10-25) ; Công ty TNHH  |
| VRE | deal,other,own | 15 | bctc_notes,bctc_rpt,news | 2020-04-29 | own: công ty liên kết 18.82% [vic_q2_2026 p.38] / deal: VRE nhận chuyển nhượng phần dự án Cần Giờ và cấu phần thương mại [hồi cuối tháng 6, Vincom Retail đã ký kế] / other: bên liên quan BCTC: Cổ đông có quyền ảnh hưởng đáng kể [vre_q2_2026 p.36] | 14 | Công ty CP Vinpearl (own/other, từ 2020-05-04) ; Công ty TNHH Kinh Doanh Thương Mại Và Dịch Vụ Vinfast (own/other, từ 2020-05-04) ; Công ty Cổ phần Sản Xuất và Kinh Doanh Vinfast (own/other, từ 2020-05-04) ; Công ty Cổ phần Vinschool (own/other, từ 2020-05-04) ; Công ty Cổ phần Đầu tư Xây dựng Thái  |
| TCB | coop,credit | 5 | bctn,news | 2020-12-22 | coop: hợp tác bất động sản, ô tô điện, công nghệ [Riêng với Vingroup, Techcombank đã mở rộ] / credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Kỹ Thương Việt Nam / Bên ] | 0 | – |
| CTG | credit | 3 | bctn | 2021-04-20 | credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Công thương Việt Nam / Bê] | 0 | – |
| BID | credit | 3 | bctn | 2021-04-20 | credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Đầu tư và Phát triển Việt] | 0 | – |
| VPB | credit | 3 | bctn | 2023-04-10 | credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Việt Nam Thịnh Vượng / Bê] | 0 | – |
| VCB | credit | 3 | bctn | 2021-04-20 | credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Ngoại thương Việt Nam / B] | 0 | – |
| MBB | credit | 3 | bctn | 2021-04-20 | credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Quân đội / Bên cho vay/th] | 0 | – |
| FPT | compete,coop | 2 | news | 2024-04-10 | compete: cạnh tranh thị trường giáo dục tư nhân [Thị trường giáo dục tư nhân tại Việt Nam] / coop: cùng góp vốn sáng lập quỹ đầu tư mạo hiểm [Lần đầu tiên Vingroup, Sovico, VinaCapit] | 0 | – |
| HDB | credit | 2 | bctn | 2022-04-21 | credit: vay dài hạn từ ngân hàng [Ngân hàng TMCP Phát triển thành phố Hồ C] | 0 | – |
| POW | coop | 2 | news | 2025-10-31 | coop: hợp tác phát triển hệ thống trạm sạc xe điện [vào tháng 11/2024, PV Power và Tập đoàn ] | 0 | – |
| STB | coop | 1 | news | 2026-04-28 | coop: ký thỏa thuận hợp tác chiến lược toàn diện [Ngày 24/04/2026 tại Hà Nội, Ngân hàng TM] | 0 | – |
| SSI | credit | 1 | bctn | 2024-04-19 | credit: SSI tư vấn phát hành trái phiếu dài hạn [Công ty Cổ phần Chứng khoán SSI / Đơn vị] | 0 | – |

## Ngày xem 2023-06-30

VIC nối tới **11 mã**: BID, CTG, HDB, MBB, MSN, PLX, TCB, VCB, VHM, VPB, VRE.

| Mã | Cạnh trực tiếp (loại) | Số bằng chứng | Nguồn | Từ ngày | Chi tiết (bằng chứng mới nhất) | Đường 2 bước (không hub) | Qua thực thể (5 đầu) |
|---|---|---:|---|---|---|---:|---|
| VHM | coop,deal,other,own | 36 | bctc_notes,bctc_rpt,bctn,news | 2020-04-29 | own: công ty con 69.34% [vic_q1_2023 p.57] / deal: VHM chuyển nhượng cổ phần Làng Vân cho VIC [CTCP Vinhomes (HOSE: VHM) ngày 17/02 côn] / coop: VIC chủ đầu tư, VHM quản lý dự án [Đây là dự án do Tập đoàn VinGroup (HOSE:] / other: bên liên quan BCTC: Công ty mẹ Góp vốn cho mục đích hợp tác đầu tư và  [vhm_q1_2023 p.64] | 24 | Công ty TNHH Bất động sản Tây Tăng Long ("Công ty Tây Tăng Long") (own/own, từ 2020-05-04) ; Công ty CP Đầu Tư Và Phát Triển Địa Ốc Thành Phố Hoàng Gia (own/own, từ 2020-05-04) ; Công ty TNHH Metropolis Hà Nội (own/own, từ 2020-05-04) ; Công ty TNHH Thương mại Đầu tư và Phát triển Thiên Niên Kỷ ("Cô |
| VRE | other,own | 26 | bctc_notes,bctc_rpt,bctn,news | 2020-04-29 | own: công ty con 60.33% [vic_q3_2022 p.57] / other: bên liên quan BCTC: Cổ đông có quyền ảnh hưởng đáng kể [vre_q1_2023 p.36] | 17 | Công ty CP Vinpearl (own/other, từ 2020-05-04) ; Công ty TNHH Kinh Doanh Thương Mại Và Dịch Vụ Vinfast (own/other, từ 2020-05-04) ; Công ty TNHH Phát triển Công viên Trung tâm (own/other, từ 2020-05-04) ; Công ty Cổ phần Sản Xuất và Kinh Doanh Vinfast (own/other, từ 2020-05-04) ; Công ty Cổ phần Tư  |
| MSN | co,deal | 12 | bctn,news | 2020-06-01 | deal: Masan mua mảng bán lẻ của Vingroup [Masan mua lại 2.600 siêu thị và cửa hàng] / co: SK Group cùng là cổ đông lớn [SK South East Asia Investment – công ty ] | 0 | – |
| TCB | coop,credit | 3 | bctn,news | 2020-12-22 | coop: Techcombank xây sản phẩm quanh đối tác lớn Vingroup [Techcombank xây dựng sản phẩm, chiến lượ] / credit: vay dài hạn ngân hàng của Vingroup [Ngân hàng TMCP Kỹ Thương Việt Nam / Chi ] | 0 | – |
| MBB | credit | 3 | bctn | 2021-04-20 | credit: vay ngắn hạn ngân hàng của Vingroup [Ngân hàng TMCP Quân đội / Chi tiết các k] | 0 | – |
| BID | credit | 2 | bctn | 2021-04-20 | credit: vay ngắn hạn ngân hàng của Vingroup [Ngân hàng TMCP Đầu tư và Phát 
triển Việ] | 0 | – |
| CTG | credit | 2 | bctn | 2021-04-20 | credit: vay ngắn hạn ngân hàng của Vingroup [Ngân hàng TMCP Công Thương 
Việt Nam / C] | 0 | – |
| HDB | credit | 2 | bctn | 2022-04-21 | credit: vay ngắn hạn ngân hàng của Vingroup [Ngân hàng TMCP Phát triển 
Thành phố Hồ ] | 0 | – |
| VCB | credit | 2 | bctn | 2021-04-20 | credit: vay dài hạn ngân hàng của Vingroup [Ngân hàng TMCP Ngoại thương Việt Nam / C] | 0 | – |
| VPB | credit | 2 | bctn,news | 2023-04-10 | credit: VPBank tài trợ vốn cho Vingroup [Đặc biệt, trong số trái phiếu mà VPBank ] | 0 | – |
| PLX | coop | 1 | news | 2022-06-06 | coop: Hợp tác toàn diện, trạm sạc tại cửa hàng xăng [bước đi đầu tiên trong quá trình hợp tác] | 0 | – |
