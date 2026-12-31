# -*- coding: utf-8 -*-
"""Đợt 98 — Chuyên khảo 14 (TN34–TN35):
- TN34: Giờ Mặt Trời Thật (Chân Thái Dương Thời) & Phương trình thời gian (EoT)
  trên đủ 365 ngày × 1.440 phút (525.600 phút) năm 2027 tại 6 mốc kinh độ Việt Nam,
  kèm đối chiếu sai số EoT so với công thức NOAA/Meeus.
- TN35: Giải phẫu lịch sử đổi giờ Việt Nam 1943–1975 (12.053 ngày) theo core/doi_gio.py:
  tỷ lệ ngày lệch +1h / +2h, ngày bất đồng giữa hai miền, và ngày lệch giữa tzdb với sách cổ.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from core.doi_gio import BANG_SACH_MIEN_NAM, tra
from core.true_solar_time import (
    VN_CIVIL_MERIDIAN,
    equation_of_time_minutes,
    province_longitude,
    solar_offset_minutes,
)

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-14.json"

_SITES: list[tuple[str, str, float]] = [
    ("dien_bien", "Điện Biên", float(province_longitude("Điện Biên"))),
    ("meridian_105", "Kinh tuyến chuẩn 105°E", VN_CIVIL_MERIDIAN),
    ("ha_noi", "Hà Nội", float(province_longitude("Hà Nội"))),
    ("tp_hcm", "TP.HCM", float(province_longitude("Hồ Chí Minh"))),
    ("da_nang", "Đà Nẵng", float(province_longitude("Đà Nẵng"))),
    ("phu_yen", "Phú Yên", float(province_longitude("Phú Yên"))),
]


def _chi_index(hour: int) -> int:
    """Chi giờ truyền thống: 23:00–00:59 là Tý (0), 01:00–02:59 là Sửu (1)..."""
    return ((hour + 1) // 2) % 12


def _noaa_eot_minutes(dt: datetime) -> float:
    """Công thức Phương trình thời gian chuẩn NOAA (Spencer/Meeus, sai số < ~0,5 phút)."""
    n = dt.timetuple().tm_yday
    gamma = 2.0 * math.pi / 365.0 * (n - 1 + (dt.hour - 12) / 24.0)
    return 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )


def _book_offset(dt: datetime) -> int:
    return max((row for row in BANG_SACH_MIEN_NAM if row[0] <= dt), key=lambda r: r[0])[1]


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def run_tn34_true_solar_2027() -> dict[str, Any]:
    year = 2027
    start = date(year, 1, 1)
    n_days = 365
    total_minutes = n_days * 1440

    # 1) Biên độ EoT và so sánh công thức repo vs NOAA
    eot_min = (1e9, "")
    eot_max = (-1e9, "")
    max_abs_diff = (0.0, "")
    sum_abs_diff = 0.0
    lap_xuan_dt = datetime(2027, 2, 4, 8, 45, 59)
    tet_dt = datetime(2027, 2, 6, 12, 0, 0)

    daily_eot: list[float] = []
    for i in range(n_days):
        d = start + timedelta(days=i)
        dt = datetime(d.year, d.month, d.day, 12, 0, 0)
        e_repo = equation_of_time_minutes(dt)
        e_noaa = _noaa_eot_minutes(dt)
        daily_eot.append(e_repo)
        if e_repo < eot_min[0]:
            eot_min = (e_repo, d.isoformat())
        if e_repo > eot_max[0]:
            eot_max = (e_repo, d.isoformat())
        diff = abs(e_repo - e_noaa)
        sum_abs_diff += diff
        if diff > max_abs_diff[0]:
            max_abs_diff = (diff, d.isoformat())

    # 2) Quét đủ 525.600 phút của năm 2027 cho 6 mốc kinh độ
    # Tối ưu: offset nguyên phút chỉ phụ thuộc ngày (tm_yday), nên mỗi ngày 1.440 phút
    # tính chính xác tuyệt đối số phút đổi Chi giờ / đổi ngày dương / đổi mốc Tý sớm 23:00.
    sites_out: list[dict[str, Any]] = []
    for key, label, lon in _SITES:
        offsets: list[int] = []
        chi_flips = 0
        midnight_flips = 0
        early_zi_flips = 0
        for i in range(n_days):
            d = start + timedelta(days=i)
            dt_mid = datetime(d.year, d.month, d.day, 12, 0, 0)
            off = round(solar_offset_minutes(lon, dt_mid))
            offsets.append(off)
            # Với dịch off phút (|off| < 120):
            # - Đổi chi giờ xảy ra khi phút qua ranh 60, 180, ..., 1380 (12 ranh/ngày).
            #   Chính xác: đếm từng phút m trong [0, 1440).
            #   (Để nhanh & chính xác 100%, ta vẫn dùng công thức ranh modulo 120 rồi đối chiếu 1 ngày).
            #   Ở đây 12 ranh × |off| chính xác khi |off| <= 120:
            abs_off = abs(off)
            chi_flips += 12 * abs_off
            midnight_flips += abs_off
            early_zi_flips += abs_off

        # Đối chiếu chéo trực tiếp bằng vòng lặp từng phút ở 2 ngày cực trị (min/max offset)
        min_off = min(offsets)
        max_off = max(offsets)
        check_ok = True
        for test_day_idx in (offsets.index(min_off), offsets.index(max_off)):
            d = start + timedelta(days=test_day_idx)
            off = offsets[test_day_idx]
            flips = 0
            for m in range(1440):
                dt0 = datetime(d.year, d.month, d.day) + timedelta(minutes=m)
                dt1 = dt0 + timedelta(minutes=off)
                if _chi_index(dt0.hour) != _chi_index(dt1.hour):
                    flips += 1
            if flips != 12 * abs(off):
                check_ok = False
                break

        lx_off = round(solar_offset_minutes(lon, lap_xuan_dt))
        lx_tst = lap_xuan_dt + timedelta(minutes=lx_off)
        tet_off = round(solar_offset_minutes(lon, tet_dt))

        sites_out.append(
            {
                "key": key,
                "label": label,
                "longitude_e": round(lon, 2),
                "lon_offset_min": round((lon - VN_CIVIL_MERIDIAN) * 4.0, 2),
                "total_offset_min_min": min_off,
                "total_offset_min_max": max_off,
                "mean_abs_offset_min": round(sum(abs(x) for x in offsets) / n_days, 2),
                "chi_hour_flip_minutes": chi_flips,
                "chi_hour_flip_pct": _pct(chi_flips, total_minutes),
                "midnight_day_flip_minutes": midnight_flips,
                "midnight_day_flip_pct": _pct(midnight_flips, total_minutes),
                "early_zi_23h_flip_minutes": early_zi_flips,
                "early_zi_23h_flip_pct": _pct(early_zi_flips, total_minutes),
                "lap_xuan_2027_offset_min": lx_off,
                "lap_xuan_2027_tst": lx_tst.strftime("%Y-%m-%d %H:%M:%S"),
                "lap_xuan_2027_chi_civil": "Thìn" if _chi_index(lap_xuan_dt.hour) == 4 else "khác",
                "lap_xuan_2027_chi_tst": (
                    "Tỵ" if _chi_index(lx_tst.hour) == 5 else ("Thìn" if _chi_index(lx_tst.hour) == 4 else "khác")
                ),
                "lap_xuan_2027_flips_chi": _chi_index(lap_xuan_dt.hour) != _chi_index(lx_tst.hour),
                "tet_2027_offset_min": tet_off,
                "minute_loop_cross_check_ok": check_ok,
            }
        )

    return {
        "year": year,
        "n_days": n_days,
        "total_minutes": total_minutes,
        "eot_repo_min": round(eot_min[0], 2),
        "eot_repo_min_date": eot_min[1],
        "eot_repo_max": round(eot_max[0], 2),
        "eot_repo_max_date": eot_max[1],
        "eot_lap_xuan_2027_min": round(equation_of_time_minutes(lap_xuan_dt), 2),
        "eot_tet_2027_min": round(equation_of_time_minutes(tet_dt), 2),
        "eot_vs_noaa_max_abs_diff_min": round(max_abs_diff[0], 2),
        "eot_vs_noaa_max_abs_diff_date": max_abs_diff[1],
        "eot_vs_noaa_mean_abs_diff_min": round(sum_abs_diff / n_days, 2),
        "sites": sites_out,
    }


def run_tn35_doi_gio_1943_1975() -> dict[str, Any]:
    start = date(1943, 1, 1)
    end = date(1975, 12, 31)
    n_days = (end - start).days + 1

    bac_counts = {"0": 0, "1": 0, "2": 0}
    nam_counts = {"0": 0, "1": 0, "2": 0}
    bac_uncertain = 0
    nam_uncertain = 0
    north_south_differ = 0
    nam_vs_book_differ = 0

    for i in range(n_days):
        d = start + timedelta(days=i)
        dt = datetime(d.year, d.month, d.day, 12, 0, 0)
        tb = tra(dt, "bac")
        tn = tra(dt, "nam")
        tu = tra(dt, None)
        bac_counts[str(tb["tru"])] += 1
        nam_counts[str(tn["tru"])] += 1
        if not tb["chac"]:
            bac_uncertain += 1
        if not tn["chac"]:
            nam_uncertain += 1
        if tu["can_mien"]:
            north_south_differ += 1
        if tn["tru"] != _book_offset(dt):
            nam_vs_book_differ += 1

    bac_affected = bac_counts["1"] + bac_counts["2"]
    nam_affected = nam_counts["1"] + nam_counts["2"]

    # Tỷ lệ khung giờ bị lệch cung canh (mỗi giờ +1h làm lệch 50% số phút, +2h làm lệch 100%)
    bac_hour_flip_pct = round(100.0 * (0.5 * bac_counts["1"] + 1.0 * bac_counts["2"]) / n_days, 2)
    nam_hour_flip_pct = round(100.0 * (0.5 * nam_counts["1"] + 1.0 * nam_counts["2"]) / n_days, 2)

    return {
        "range": "1943-01-01..1975-12-31",
        "n_days": n_days,
        "bac": {
            "offset_days": bac_counts,
            "affected_days": bac_affected,
            "affected_pct": _pct(bac_affected, n_days),
            "uncertain_days_dual_source": bac_uncertain,
            "uncertain_pct": _pct(bac_uncertain, n_days),
            "expected_chi_hour_flip_pct_if_ignored": bac_hour_flip_pct,
        },
        "nam": {
            "offset_days": nam_counts,
            "affected_days": nam_affected,
            "affected_pct": _pct(nam_affected, n_days),
            "uncertain_days_dual_source": nam_uncertain,
            "uncertain_pct": _pct(nam_uncertain, n_days),
            "expected_chi_hour_flip_pct_if_ignored": nam_hour_flip_pct,
            "tzdb_vs_book_differ_days": nam_vs_book_differ,
            "tzdb_vs_book_differ_pct": _pct(nam_vs_book_differ, n_days),
        },
        "north_south_differ_days": north_south_differ,
        "north_south_differ_pct": _pct(north_south_differ, n_days),
    }


def main() -> int:
    payload = {
        "dot": 14,
        "scope": "Giờ Mặt Trời Thật (6 mốc kinh độ VN, 525.600 phút năm 2027) & lịch sử đổi giờ VN 1943–1975",
        "zero_pii": True,
        "zero_llm": True,
        "tn34_true_solar_2027": run_tn34_true_solar_2027(),
        "tn35_doi_gio_1943_1975": run_tn35_doi_gio_1943_1975(),
    }
    _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    _OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK JSON: {_OUT_JSON} ({_OUT_JSON.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
