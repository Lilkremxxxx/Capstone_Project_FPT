# AUDIT: Danh sách quý BCTC còn thiếu sau khi crawl đầy đủ

**Ngày kiểm tra:** 2026-09-28 12:57:21

**Kết quả:** 48 mã cổ phiếu, 1215 PDF có, **33 quý không tìm thấy** trên 15 mã

---

## 1. Tổng kết quá trình crawl

| Giai đoạn | Kết quả |
|:---|:---:|
| Crawl ban đầu (download_universe_bctc.py) | 1.142 PDF |
| Audit phát hiện thiếu | 106 quý trên 36 mã |
| Pass 1 (fill_missing_bctc.py - Vietstock API) | +66 PDF |
| Pass 2 (fill_missing_pass2.py - URL brute-force) | +7 PDF |
| **Tổng hiện tại** | **1215 PDF / 1.248 kỳ** |

---

## 2. Danh sách quý không tìm thấy sau 2 lần crawl

- **ACB Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **BID Q4/2023** — ❓ Không tìm thấy trên Vietstock/CafeF
- **BID Q3/2024** — ❓ Không tìm thấy trên Vietstock/CafeF
- **CTG Q3/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **DGC Q1/2020** — 🔴 Có thể chưa niêm yết hoặc không có BCTC hợp nhất
- **FRT Q1/2021** — ❓ Không tìm thấy trên Vietstock/CafeF
- **HDB Q3/2024** — ❓ Không tìm thấy trên Vietstock/CafeF
- **LPB Q1/2020** — 🔴 Chưa niêm yết tại thời điểm này
- **LPB Q2/2020** — 🔴 Chưa niêm yết tại thời điểm này
- **LPB Q3/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **LPB Q4/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **LPB Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **SBT Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **SBT Q2/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **SHB Q3/2020** — 🔴 Chưa niêm yết tại thời điểm này
- **SHB Q4/2020** — 🔴 Chưa niêm yết tại thời điểm này
- **SHB Q1/2021** — 🔴 Chưa niêm yết tại thời điểm này
- **SSI Q4/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **SSI Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **SSI Q2/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **VCI Q4/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **VCI Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **VIB Q1/2020** — 🔴 Chưa niêm yết tại thời điểm này
- **VIB Q2/2020** — 🔴 Chưa niêm yết tại thời điểm này
- **VIB Q3/2024** — ❓ Không tìm thấy trên Vietstock/CafeF
- **VJC Q1/2025** — ❓ Không tìm thấy trên Vietstock/CafeF
- **VND Q3/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **VND Q4/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **VND Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **VND Q2/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)
- **VPB Q3/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **VPB Q4/2025** — 🟡 Có thể chưa công bố hoặc file nằm trong kho khác
- **VPB Q1/2026** — 🟡 Có thể chưa công bố (2026 Q1-Q2 một số mã trễ)

---

## 3. Phân loại lý do không tìm thấy

| Lý do | Mã/Kỳ |
|:---|:---|
| 🔴 Chưa niêm yết tại thời điểm | LPB Q1-Q2/2020, SHB Q3-Q4/2020 + Q1/2021, VIB Q1-Q2/2020 |
| 🟡 Báo cáo chưa công bố (2025-2026) | SSI, VND, VPB, VCI, LPB, SBT (các quý cuối 2025 & 2026) |
| ❓ File không tìm thấy trên Vietstock/CafeF | ACB Q1/2026 (ZIP), BID Q4/2023 & Q3/2024, CTG Q3/2025, DGC Q1/2020, FRT Q1/2021, HDB Q3/2024, VIB Q3/2024, VJC Q1/2025 |

---

## 4. Tổng coverage theo mã

| Mã | PDF Có | Coverage | Quý Thiếu |
|:---:|:---:|:---:|:---|
| ACB | 25/26 | 96% | Q1/2026 |
| BID | 24/26 | 92% | Q4/2023, Q3/2024 |
| BVH | 26/26 | 100% | ✅ Đủ |
| CII | 26/26 | 100% | ✅ Đủ |
| CTG | 25/26 | 96% | Q3/2025 |
| DCM | 26/26 | 100% | ✅ Đủ |
| DGC | 25/26 | 96% | Q1/2020 |
| DPM | 26/26 | 100% | ✅ Đủ |
| DXG | 26/26 | 100% | ✅ Đủ |
| FPT | 26/26 | 100% | ✅ Đủ |
| FRT | 25/26 | 96% | Q1/2021 |
| GAS | 26/26 | 100% | ✅ Đủ |
| GMD | 26/26 | 100% | ✅ Đủ |
| HAG | 26/26 | 100% | ✅ Đủ |
| HAH | 26/26 | 100% | ✅ Đủ |
| HDB | 25/26 | 96% | Q3/2024 |
| HPG | 26/26 | 100% | ✅ Đủ |
| HSG | 26/26 | 100% | ✅ Đủ |
| ITA | 26/26 | 100% | ✅ Đủ |
| KBC | 26/26 | 100% | ✅ Đủ |
| KDH | 26/26 | 100% | ✅ Đủ |
| LPB | 21/26 | 81% | Q1/2020, Q2/2020, Q3/2025, Q4/2025, Q1/2026 |
| MBB | 26/26 | 100% | ✅ Đủ |
| MSN | 26/26 | 100% | ✅ Đủ |
| MWG | 26/26 | 100% | ✅ Đủ |
| NKG | 26/26 | 100% | ✅ Đủ |
| NVL | 26/26 | 100% | ✅ Đủ |
| PDR | 26/26 | 100% | ✅ Đủ |
| PLX | 26/26 | 100% | ✅ Đủ |
| PNJ | 26/26 | 100% | ✅ Đủ |
| POW | 26/26 | 100% | ✅ Đủ |
| PVD | 26/26 | 100% | ✅ Đủ |
| SAB | 26/26 | 100% | ✅ Đủ |
| SBT | 24/26 | 92% | Q1/2026, Q2/2026 |
| SHB | 23/26 | 88% | Q3/2020, Q4/2020, Q1/2021 |
| SSI | 23/26 | 88% | Q4/2025, Q1/2026, Q2/2026 |
| STB | 26/26 | 100% | ✅ Đủ |
| TCB | 26/26 | 100% | ✅ Đủ |
| VCB | 26/26 | 100% | ✅ Đủ |
| VCI | 24/26 | 92% | Q4/2025, Q1/2026 |
| VHM | 26/26 | 100% | ✅ Đủ |
| VIB | 23/26 | 88% | Q1/2020, Q2/2020, Q3/2024 |
| VIC | 26/26 | 100% | ✅ Đủ |
| VJC | 25/26 | 96% | Q1/2025 |
| VND | 22/26 | 85% | Q3/2025, Q4/2025, Q1/2026, Q2/2026 |
| VNM | 26/26 | 100% | ✅ Đủ |
| VPB | 23/26 | 88% | Q3/2025, Q4/2025, Q1/2026 |
| VRE | 26/26 | 100% | ✅ Đủ |
