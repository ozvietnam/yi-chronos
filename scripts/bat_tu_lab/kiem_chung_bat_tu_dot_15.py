# -*- coding: utf-8 -*-
"""Đợt 100 — Chuyên khảo 15 (TN36–TN37):
- TN36: Kiểm định 51 kỳ Lập Xuân (2000–2050) — tương quan Lập Xuân vs Mùng 1 Tết,
  tỷ lệ lật Chi giờ & lật ngày dương khi đổi sang Giờ Mặt Trời Thật tại 6 mốc kinh độ VN,
  và kiểm định ngược sai số công thức EoT hiện hành vs Spencer (1971) / NOAA
  (lưu ý: không phải Meeus Eq. 28.3; xem đính chính Meeus trong báo cáo Chuyên khảo 15).
- TN37: Đo độ dài 4 mùa thiên văn (50 chu kỳ trọn 2000–2049, 200 khoảng mùa) theo
  Định luật Kepler 2 từ core/tiet_khi.py (Lập Xuân/Hạ/Thu/Đông).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from core.lunar_calendar import lunar_to_solar
from core.tiet_khi import LAP_XUAN, tiet_khi_trong_nam
from core.true_solar_time import (
    VN_CIVIL_MERIDIAN,
    province_longitude,
    solar_offset_minutes,
)

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-15.json"
_VN_TZ = timezone(timedelta(hours=7))

_CHI_NAMES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_SITES: list[tuple[str, str, float]] = [
    ("dien_bien", "Điện Biên", float(province_longitude("Điện Biên"))),
    ("meridian_105", "105°E", VN_CIVIL_MERIDIAN),
    ("ha_noi", "Hà Nội", float(province_longitude("Hà Nội"))),
    ("tp_hcm", "TP.HCM", float(province_longitude("Hồ Chí Minh"))),
    ("da_nang", "Đà Nẵng", float(province_longitude("Đà Nẵng"))),
    ("phu_yen", "Phú Yên", float(province_longitude("Phú Yên"))),
]


def _chi_index(hour: int) -> int:
    return ((hour + 1) // 2) % 12


def _noaa_eot_minutes(dt: datetime) -> float:
    """Xấp xỉ chuỗi Fourier 5 số hạng Spencer (1971) / NOAA (không phải Meeus Eq. 28.3)."""
    if dt.tzinfo is None:
        raise ValueError("dt must be timezone-aware for UTC conversion")
    dt_utc = dt.astimezone(timezone.utc)
    days_in_year = 366.0 if (dt_utc.year % 4 == 0 and (dt_utc.year % 100 != 0 or dt_utc.year % 400 == 0)) else 365.0
    n = dt_utc.timetuple().tm_yday
    hour_frac = dt_utc.hour + (dt_utc.minute + dt_utc.second / 60.0) / 60.0
    gamma = 2.0 * math.pi / days_in_year * (n - 1 + (hour_frac - 12.0) / 24.0)
    return 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def run_tn36_lap_xuan_51y() -> dict[str, Any]:
    years = list(range(2000, 2051))
    before_tet = 0
    same_day_tet = 0
    after_tet = 0
    tet_diffs_days: list[int] = []

    site_chi_flips = {k: [] for k, _, _ in _SITES}
    site_day_flips = {k: [] for k, _, _ in _SITES}
    noaa_vs_repo_chi_flips: list[dict[str, Any]] = []
    any_site_chi_flip_years: set[int] = set()

    for yr in years:
        terms = dict(tiet_khi_trong_nam(yr))
        lx_dt = terms[LAP_XUAN].astimezone(_VN_TZ).replace(tzinfo=None)
        td, tm, ty = lunar_to_solar(1, 1, yr, False)
        tet_d = date(ty, tm, td)
        diff_d = (tet_d - lx_dt.date()).days
        tet_diffs_days.append(diff_d)
        if diff_d > 0:
            before_tet += 1
        elif diff_d == 0:
            same_day_tet += 1
        else:
            after_tet += 1

        civil_chi = _chi_index(lx_dt.hour)
        for key, label, lon in _SITES:
            off_repo = round(solar_offset_minutes(lon, lx_dt))
            off_noaa = round((lon - VN_CIVIL_MERIDIAN) * 4.0 + _noaa_eot_minutes(terms[LAP_XUAN]))
            tst_repo = lx_dt + timedelta(minutes=off_repo)
            tst_noaa = lx_dt + timedelta(minutes=off_noaa)
            chi_repo = _chi_index(tst_repo.hour)
            chi_noaa = _chi_index(tst_noaa.hour)
            if chi_repo != civil_chi:
                site_chi_flips[key].append(
                    {
                        "year": yr,
                        "civil": lx_dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "tst": tst_repo.strftime("%Y-%m-%d %H:%M:%S"),
                        "civil_chi": _CHI_NAMES[civil_chi],
                        "tst_chi": _CHI_NAMES[chi_repo],
                        "offset_min": off_repo,
                    }
                )
                any_site_chi_flip_years.add(yr)
            if tst_repo.date() != lx_dt.date():
                site_day_flips[key].append(yr)
            if chi_repo != chi_noaa:
                noaa_vs_repo_chi_flips.append(
                    {
                        "year": yr,
                        "site": label,
                        "civil": lx_dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "off_repo": off_repo,
                        "off_noaa": off_noaa,
                        "chi_repo": _CHI_NAMES[chi_repo],
                        "chi_noaa": _CHI_NAMES[chi_noaa],
                    }
                )

    site_summary: list[dict[str, Any]] = []
    for key, label, lon in _SITES:
        flips = site_chi_flips[key]
        site_summary.append(
            {
                "key": key,
                "label": label,
                "longitude_e": round(lon, 2),
                "chi_flip_count": len(flips),
                "chi_flip_pct": _pct(len(flips), len(years)),
                "chi_flip_years": [f["year"] for f in flips],
                "day_flip_count": len(site_day_flips[key]),
                "day_flip_years": site_day_flips[key],
                "examples": flips[:3],
            }
        )

    return {
        "range": "2000–2050",
        "n_years": len(years),
        "lap_xuan_before_tet_count": before_tet,
        "lap_xuan_before_tet_pct": _pct(before_tet, len(years)),
        "lap_xuan_same_day_tet_count": same_day_tet,
        "lap_xuan_after_tet_count": after_tet,
        "lap_xuan_after_tet_pct": _pct(after_tet, len(years)),
        "tet_minus_lap_xuan_days_min": min(tet_diffs_days),
        "tet_minus_lap_xuan_days_max": max(tet_diffs_days),
        "any_site_chi_flip_years_count": len(any_site_chi_flip_years),
        "any_site_chi_flip_years": sorted(any_site_chi_flip_years),
        "noaa_vs_repo_chi_flip_count": len(noaa_vs_repo_chi_flips),
        "noaa_vs_repo_chi_flips": noaa_vs_repo_chi_flips,
        "sites": site_summary,
    }


def run_tn37_four_seasons_kepler() -> dict[str, Any]:
    # Chỉ số tiết khí trong core/tiet_khi.py: kiểm tra trực tiếp bằng tháng dương lịch
    # (Lập Xuân ~02, Lập Hạ ~05, Lập Thu ~08, Lập Đông ~11)
    by_month_terms: dict[int, dict[int, datetime]] = {}
    for yr in range(2000, 2051):
        terms = tiet_khi_trong_nam(yr)
        mapped: dict[int, datetime] = {}
        for _, dt in terms:
            dt_vn = dt.astimezone(_VN_TZ).replace(tzinfo=None)
            # 4 tiết lập nằm quanh ngày 4–8 của các tháng 2, 5, 8, 11
            if dt_vn.month in (2, 5, 8, 11) and 1 <= dt_vn.day <= 10:
                mapped[dt_vn.month] = dt_vn
        if len(mapped) != 4:
            raise ValueError(f"Thiếu tiết lập ở năm {yr}: {mapped}")
        by_month_terms[yr] = mapped

    durations: dict[str, list[float]] = {"xuan": [], "ha": [], "thu": [], "dong": []}
    for yr in range(2000, 2050):
        cur = by_month_terms[yr]
        nxt = by_month_terms[yr + 1]
        durations["xuan"].append((cur[5] - cur[2]).total_seconds() / 86400.0)
        durations["ha"].append((cur[8] - cur[5]).total_seconds() / 86400.0)
        durations["thu"].append((cur[11] - cur[8]).total_seconds() / 86400.0)
        durations["dong"].append((nxt[2] - cur[11]).total_seconds() / 86400.0)

    out_seasons: dict[str, dict[str, float]] = {}
    total_year = 0.0
    for s_key in ("xuan", "ha", "thu", "dong"):
        vals = durations[s_key]
        mean_d = sum(vals) / len(vals)
        total_year += mean_d
        out_seasons[s_key] = {
            "mean_days": round(mean_d, 4),
            "min_days": round(min(vals), 4),
            "max_days": round(max(vals), 4),
        }

    ha_minus_dong = out_seasons["ha"]["mean_days"] - out_seasons["dong"]["mean_days"]
    return {
        "range": "2000–2049",
        "n_cycles": 50,
        "seasons": out_seasons,
        "mean_tropical_year_days": round(total_year, 4),
        "summer_minus_winter_days": round(ha_minus_dong, 4),
        "summer_longer_than_winter_pct": round(100.0 * ha_minus_dong / out_seasons["dong"]["mean_days"], 2),
    }


def main() -> int:
    payload = {
        "dot": 15,
        "scope": "51 kỳ Lập Xuân (2000–2050) qua 6 mốc kinh độ VN & độ dài 4 mùa Kepler (50 chu kỳ)",
        "zero_pii": True,
        "zero_llm": True,
        "tn36_lap_xuan_51y": run_tn36_lap_xuan_51y(),
        "tn37_four_seasons_kepler": run_tn37_four_seasons_kepler(),
    }
    _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    _OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK JSON: {_OUT_JSON} ({_OUT_JSON.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
