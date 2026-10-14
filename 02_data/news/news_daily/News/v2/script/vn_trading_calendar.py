#!/usr/bin/env python3
"""
v2/script/vn_trading_calendar.py
--------------------------------------------------------------------------------
Module Lịch Giao Dịch và Ánh Xạ Phiên Thị Trường Chứng Khoán Việt Nam (2020-2026).
Tuân thủ thông báo chính thức của Ủy Ban Chứng Khoán Nhà Nước, HOSE và HNX:
- Phiên giao dịch: Thứ Hai đến Thứ Sáu hàng tuần.
- Mốc chốt quyết định giao dịch (Decision Cutoffs):
  * Pre-Market ATO Cutoff: 08:45:00 sáng (trước phiên ATO 09:00 - 09:15)
  * Intraday ATC Cutoff:   14:15:00 chiều (trước phiên đóng cửa ATC 14:30 - 14:45)
- Tin tức xuất bản sau 14:15:00 của ngày làm việc T sẽ chuyển sang phiên mở cửa ATO của ngày làm việc tiếp theo T_next.
- Đầy đủ ngày nghỉ lễ chính thức và hoán đổi ngày làm việc (2020-2026), bao gồm:
  * 2026: Nghỉ Tết Dương Lịch 01/01 và 02/01; Nghỉ Quốc Khánh 31/08, 01/09, 02/09 (03/09 làm việc bình thường theo thông báo HNX).
--------------------------------------------------------------------------------
"""

from datetime import datetime, date, timedelta
from typing import Set, Tuple, Dict, Any, Optional
import pandas as pd
import re

# Danh sách ngày nghỉ lễ HOSE/HNX chính thức từ 2020 đến 2026 (đã đối soát thông báo HNX & UBCKNN)
VN_STOCK_HOLIDAYS_STR = {
    # 2020
    '2020-01-01', # Tết Dương lịch
    '2020-01-23', '2020-01-24', '2020-01-27', '2020-01-28', '2020-01-29', # Tết Canh Tý
    '2020-04-02', # Giỗ Tổ Hùng Vương
    '2020-04-30', '2020-05-01', # 30/4 - 1/5
    '2020-09-02', # Quốc khánh

    # 2021
    '2021-01-01', # Tết Dương lịch
    '2021-02-10', '2021-02-11', '2021-02-12', '2021-02-15', '2021-02-16', # Tết Tân Sửu
    '2021-04-21', # Giỗ Tổ Hùng Vương
    '2021-04-30', '2021-05-03', # 30/4 - 1/5 & nghỉ bù
    '2021-09-02', '2021-09-03', # Quốc khánh

    # 2022
    '2022-01-03', # Nghỉ bù Tết Dương lịch
    '2022-01-31', '2022-02-01', '2022-02-02', '2022-02-03', '2022-02-04', # Tết Nhâm Dần
    '2022-04-11', # Nghỉ bù Giỗ Tổ
    '2022-05-02', '2022-05-03', # Nghỉ bù 30/4 - 1/5
    '2022-09-01', '2022-09-02', # Quốc khánh

    # 2023
    '2023-01-02', # Nghỉ bù Tết Dương lịch
    '2023-01-20', '2023-01-23', '2023-01-24', '2023-01-25', '2023-01-26', # Tết Quý Mão
    '2023-05-01', '2023-05-02', '2023-05-03', # Giỗ Tổ + 30/4 + 1/5
    '2023-09-01', '2023-09-04', # Quốc khánh & nghỉ bù

    # 2024
    '2024-01-01', # Tết Dương lịch
    '2024-02-08', '2024-02-09', '2024-02-12', '2024-02-13', '2024-02-14', # Tết Giáp Thìn
    '2024-04-18', # Giỗ Tổ Hùng Vương
    '2024-04-29', '2024-04-30', '2024-05-01', # 30/4 - 1/5 hoán đổi ngày làm việc
    '2024-09-02', '2024-09-03', # Quốc khánh

    # 2025
    '2025-01-01', # Tết Dương lịch
    '2025-01-27', '2025-01-28', '2025-01-29', '2025-01-30', '2025-01-31', # Tết Ất Tỵ
    '2025-04-07', # Giỗ Tổ Hùng Vương
    '2025-04-30', '2025-05-01', '2025-05-02', # 30/4 - 1/5 hoán đổi
    '2025-09-01', '2025-09-02', # Quốc khánh

    # 2026 (Đã chuẩn hóa chính xác theo thông báo HNX/UBCKNN)
    '2026-01-01', '2026-01-02', # Tết Dương lịch & hoán đổi ngày 02/01
    '2026-02-16', '2026-02-17', '2026-02-18', '2026-02-19', '2026-02-20', # Tết Bính Ngọ
    '2026-04-27', # Giỗ Tổ Hùng Vương (nghỉ bù 26/04 Chủ Nhật)
    '2026-04-30', '2026-05-01', # 30/4 - 1/5
    '2026-08-31', '2026-09-01', '2026-09-02', # Quốc khánh: Nghỉ từ 31/08 đến 02/09 (03/09 làm việc bình thường)
}

VN_STOCK_HOLIDAYS: Set[date] = {datetime.strptime(d, '%Y-%m-%d').date() for d in VN_STOCK_HOLIDAYS_STR}


def is_trading_day(d: date) -> bool:
    """Kiểm tra một ngày có phải là ngày mở cửa thị trường chứng khoán không."""
    if d.weekday() >= 5: # Thứ Bảy (5) và Chủ Nhật (6)
        return False
    if d in VN_STOCK_HOLIDAYS:
        return False
    return True


def get_next_trading_day(d: date) -> date:
    """Tìm ngày giao dịch hợp lệ kế tiếp."""
    curr = d + timedelta(days=1)
    while not is_trading_day(curr):
        curr += timedelta(days=1)
    return curr


def parse_clean_datetime(time_val: Any) -> Optional[datetime]:
    """Parse linh hoạt nhiều định dạng timestamp thành datetime object."""
    if pd.isna(time_val) or time_val is None:
        return None
    s = str(time_val).strip().replace("T", " ").replace("Z", "")[:19]
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    except Exception:
        try:
            return pd.to_datetime(s).to_pydatetime()
        except Exception:
            return None


def classify_news_session_regime(time_val: Any) -> Dict[str, Any]:
    """
    Phân định chính xác cơ cấu phiên giao dịch có hiệu lực (Effective Trading Session).
    Cutoff mốc trưa/chiều là 14:15:00.
    Tin từ 14:15:01 trở đi được chuyển tiếp trọn vẹn vào phiên mở cửa next_day_ato, không để hở khoảng trống.
    """
    dt = parse_clean_datetime(time_val)
    if dt is None:
        return {
            "time_of_day_bucket": "unknown",
            "effective_trade_date": "unknown",
            "effective_session": "unknown",
            "is_trading_day_published": False,
        }

    pub_date = dt.date()
    # Tính số giây trong ngày để so sánh chính xác đến từng giây
    total_seconds = dt.hour * 3600 + dt.minute * 60 + dt.second
    is_work = is_trading_day(pub_date)

    if not is_work:
        # Xuất bản vào cuối tuần hoặc ngày nghỉ lễ thị trường đóng cửa
        next_td = get_next_trading_day(pub_date)
        return {
            "time_of_day_bucket": "weekend_or_holiday",
            "effective_trade_date": next_td.strftime("%Y-%m-%d"),
            "effective_session": "next_day_ato",
            "is_trading_day_published": False,
        }

    # Ngày làm việc (trading day)
    # Cutoff 1: 08:45:00 sáng
    cutoff_ato_sec = 8 * 3600 + 45 * 60
    # Cutoff 2: 14:15:00 chiều
    cutoff_atc_sec = 14 * 3600 + 15 * 60

    if total_seconds <= cutoff_ato_sec:
        # 00:00:00 - 08:45:00 sáng ngày giao dịch
        return {
            "time_of_day_bucket": "morning_pre_market",
            "effective_trade_date": pub_date.strftime("%Y-%m-%d"),
            "effective_session": "ato",
            "is_trading_day_published": True,
        }
    elif total_seconds <= cutoff_atc_sec:
        # 08:45:01 - 14:15:00 trong phiên giao dịch
        return {
            "time_of_day_bucket": "day_trading_hours",
            "effective_trade_date": pub_date.strftime("%Y-%m-%d"),
            "effective_session": "intraday",
            "is_trading_day_published": True,
        }
    else:
        # 14:15:01 - 23:59:59: Chuyển tiếp trọn vẹn vào phiên ATO ngày tiếp theo
        next_td = get_next_trading_day(pub_date)
        return {
            "time_of_day_bucket": "evening_after_hours",
            "effective_trade_date": next_td.strftime("%Y-%m-%d"),
            "effective_session": "next_day_ato",
            "is_trading_day_published": True,
        }
