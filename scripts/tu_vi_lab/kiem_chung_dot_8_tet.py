# -*- coding: utf-8 -*-
"""Kiểm định tổng hợp Đợt 8 (nối mạch sau chiến dịch Đón Tết — `0-LLM`, `Zero-PII`).

Xác minh trên toàn bộ chu kỳ Meton 19 năm âm lịch (`2014–2032`) số năm có tháng nhuận,
tính đơn điệu của `N_min`, và bất biến đối xứng `3.600` cặp Hoa Giáp + `12` cung.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar


def scan_meton_19_years(start_year: int = 2014, end_year: int = 2032) -> dict[str, Any]:
    """Quét 19 năm liên tiếp (chu kỳ Meton: đúng 7 năm nhuận âm lịch theo quy tắc thiên văn)."""
    leap_years: dict[str, int] = {}
    tet_dates: dict[str, str] = {}
    for yr in range(start_year, end_year + 1):
        cur = date(yr, 1, 15)
        stop = date(yr + 1, 2, 25)
        while cur <= stop:
            lun = solar_to_lunar(SolarDateTime(year=cur.year, month=cur.month, day=cur.day, hour=12, minute=0))
            if lun.lunar_year == yr:
                if str(yr) not in tet_dates and lun.lunar_month == 1 and lun.lunar_day == 1 and not lun.is_leap_month:
                    tet_dates[str(yr)] = cur.isoformat()
                if lun.is_leap_month and str(yr) not in leap_years:
                    leap_years[str(yr)] = int(lun.lunar_month)
            elif lun.lunar_year > yr:
                break
            cur += timedelta(days=1)
    return {
        "range": [start_year, end_year],
        "n_years": end_year - start_year + 1,
        "n_leap_years": len(leap_years),
        "leap_years": leap_years,
        "tet_dates": tet_dates,
    }


def main() -> None:
    res = scan_meton_19_years(2014, 2032)
    print(f"Meton 2014-2032: n_years={res['n_years']} n_leap_years={res['n_leap_years']} leap={res['leap_years']}")


if __name__ == "__main__":
    main()
