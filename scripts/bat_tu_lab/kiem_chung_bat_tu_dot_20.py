# -*- coding: utf-8 -*-
"""Đợt 117 — Chuyên khảo 20 (TN46–TN47):
- TN46: Giải phẫu vật lý kiến trúc 360° (engine/phong_thuy/vat_ly_kien_truc.py) tại
  3 vĩ độ đặc trưng Việt Nam (Hà Nội 21,03°N · Đà Nẵng 16,05°N · TP.HCM 10,82°N),
  góc cao Mặt Trời 4 tiết cực trị, cực đại/cực tiểu điểm khí hậu và tỷ lệ nền
  3 phân hạng (Thuận khí hậu / Trung bình / Chịu tải cao).
- TN47: Đối chiếu trực diện nhóm 4 hướng Cát của Đông Tứ Mệnh vs Tây Tứ Mệnh
  (engine/phong_thuy/bat_trach.py, Z_2^3) với điểm khí hậu vật lý ở cả 3 vĩ độ,
  kèm xác nhận bất biến đối xứng 8×8 Du Niên.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.phong_thuy.bat_trach import (
    DU_NIEN_BY_XOR,
    evaluate_bat_trach,
    verify_z2_cubed_group,
)
from engine.phong_thuy.la_ban_24_son import DIRECTION_VI_BY_QUAI, QUAI_ORDER_8
from engine.phong_thuy.vat_ly_kien_truc import analyze_building_physics

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-20.json"

_SITES: tuple[tuple[str, str, float, float], ...] = (
    ("ha_noi", "Hà Nội", 21.03, 105.85),
    ("da_nang", "Đà Nẵng", 16.05, 108.22),
    ("tphcm", "TP.HCM", 10.82, 106.63),
)
_DONG_TU_QUAI = ("Khảm", "Ly", "Chấn", "Tốn")
_TAY_TU_QUAI = ("Càn", "Khôn", "Cấn", "Đoài")


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _grade_key(score: float) -> str:
    if score >= 70.0:
        return "thuan_khi_hau"
    if score >= 48.0:
        return "trung_binh"
    return "chiu_tai_cao"


def _scan_site(key: str, label: str, lat: float, lon: float) -> dict[str, Any]:
    scores: list[tuple[int, float]] = []
    grade_cnt: Counter[str] = Counter()
    for deg in range(360):
        res = analyze_building_physics(float(deg), lat_deg=lat, lon_deg=lon)
        sc = float(res["metrics"]["climate_score"])
        scores.append((deg, sc))
        grade_cnt[_grade_key(sc)] += 1

    best_deg, best_sc = max(scores, key=lambda x: x[1])
    worst_deg, worst_sc = min(scores, key=lambda x: x[1])
    ref_south = analyze_building_physics(180.0, lat_deg=lat, lon_deg=lon)

    by_quai: dict[str, dict[str, Any]] = {}
    dong_scores: list[float] = []
    tay_scores: list[float] = []
    for quai, center_deg in QUAI_ORDER_8:
        sample_scores = [
            float(analyze_building_physics((center_deg + off) % 360.0, lat_deg=lat, lon_deg=lon)["metrics"]["climate_score"])
            for off in range(-22, 23)
        ]
        res_c = analyze_building_physics(center_deg, lat_deg=lat, lon_deg=lon)
        mean_sc = sum(sample_scores) / len(sample_scores)
        by_quai[quai] = {
            "phuong_vi": DIRECTION_VI_BY_QUAI[quai],
            "center_deg": center_deg,
            "group": "dong_tu" if quai in _DONG_TU_QUAI else "tay_tu",
            "center_climate_score": float(res_c["metrics"]["climate_score"]),
            "band45_mean_climate_score": round(mean_sc, 2),
            "afternoon_heat_risk": float(res_c["metrics"]["afternoon_heat_risk"]),
            "cool_breeze_score": float(res_c["metrics"]["cool_breeze_score"]),
            "cold_wind_exposure": float(res_c["metrics"]["cold_wind_exposure"]),
            "hot_sw_exposure": float(res_c["metrics"]["hot_sw_exposure"]),
        }
        if quai in _DONG_TU_QUAI:
            dong_scores.extend(sample_scores)
        else:
            tay_scores.extend(sample_scores)

    dong_mean = sum(dong_scores) / len(dong_scores)
    tay_mean = sum(tay_scores) / len(tay_scores)
    dong_center_mean = sum(by_quai[q]["center_climate_score"] for q in _DONG_TU_QUAI) / 4.0
    tay_center_mean = sum(by_quai[q]["center_climate_score"] for q in _TAY_TU_QUAI) / 4.0
    dong_thuan_pct = _pct(sum(1 for s in dong_scores if s >= 70.0), len(dong_scores))
    tay_thuan_pct = _pct(sum(1 for s in tay_scores if s >= 70.0), len(tay_scores))

    # Đếm bao nhiêu trong 4 hướng Cát đạt "Thuận khí hậu" (>= 70) ở tâm cung
    dong_cat_thuan_centers = sum(1 for q in _DONG_TU_QUAI if by_quai[q]["center_climate_score"] >= 70.0)
    tay_cat_thuan_centers = sum(1 for q in _TAY_TU_QUAI if by_quai[q]["center_climate_score"] >= 70.0)

    return {
        "key": key,
        "label": label,
        "lat_deg": lat,
        "lon_deg": lon,
        "mean_360_score": round(sum(s for _, s in scores) / 360.0, 2),
        "best": {"deg": best_deg, "score": best_sc},
        "worst": {"deg": worst_deg, "score": worst_sc},
        "spread_best_minus_worst": round(best_sc - worst_sc, 2),
        "grade_counts_360": dict(sorted(grade_cnt.items())),
        "grade_pcts_360": {k: _pct(v, 360) for k, v in sorted(grade_cnt.items())},
        "solar_cardinal_points": ref_south["solar_cardinal_points"],
        "south_winter_sun_depth_per_m": ref_south["south_winter_sun_depth_per_m"],
        "ideal_summer_overhang_ratio": ref_south["ideal_summer_overhang_ratio"],
        "summer_solstice_sun_side": ref_south["solar_cardinal_points"][1]["sun_side"],
        "by_quai": by_quai,
        "dong_tu_vs_tay_tu": {
            "dong_tu_center_mean": round(dong_center_mean, 2),
            "tay_tu_center_mean": round(tay_center_mean, 2),
            "center_gap_dong_minus_tay": round(dong_center_mean - tay_center_mean, 2),
            "dong_tu_band_mean": round(dong_mean, 2),
            "tay_tu_band_mean": round(tay_mean, 2),
            "band_gap_dong_minus_tay": round(dong_mean - tay_mean, 2),
            "dong_tu_thuan_band_pct": dong_thuan_pct,
            "tay_tu_thuan_band_pct": tay_thuan_pct,
            "dong_tu_cat_thuan_centers_of_4": dong_cat_thuan_centers,
            "tay_tu_cat_thuan_centers_of_4": tay_cat_thuan_centers,
        },
    }


def _check_group_closure() -> dict[str, Any]:
    # Kiểm chứng 8/8 Cung Phi chia đúng 2 nhóm Cát Đông Tứ vs Tây Tứ trên evaluate_bat_trach.
    group_info = verify_z2_cubed_group()
    dong_dirs = sorted(DIRECTION_VI_BY_QUAI[q] for q in _DONG_TU_QUAI)
    tay_dirs = sorted(DIRECTION_VI_BY_QUAI[q] for q in _TAY_TU_QUAI)
    sample_years = {
        "Khảm": (1990, "nam"),
        "Ly": (1991, "nam"),
        "Cấn": (1992, "nam"),
        "Đoài": (1993, "nam"),
        "Càn": (1994, "nam"),
        "Khôn": (1995, "nam"),
        "Tốn": (1996, "nam"),
        "Chấn": (1997, "nam"),
    }
    observed_ok = 0
    for expected_q, (yr, gender) in sample_years.items():
        ev = evaluate_bat_trach(yr, gender, 180.0)
        got_q = ev["cung_phi"]["quai"]
        assert got_q == expected_q, (yr, gender, got_q, expected_q)
        target = dong_dirs if expected_q in _DONG_TU_QUAI else tay_dirs
        assert sorted(ev["cat_directions"]) == target
        observed_ok += 1

    return {
        "z2_cubed": group_info,
        "du_nien_count": len(DU_NIEN_BY_XOR),
        "all_8_cung_phi_verified": observed_ok,
        "dong_tu_cat_directions": dong_dirs,
        "tay_tu_cat_directions": tay_dirs,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 20,
        "scope": "Vật lý kiến trúc 360° tại 3 vĩ độ Việt Nam & đối chiếu trực diện Đông Tứ vs Tây Tứ Mệnh (Bát Trạch)",
        "zero_pii": True,
        "zero_llm": True,
        "tn46_sites_360": [_scan_site(*s) for s in _SITES],
        "tn47_bat_trach_group": _check_group_closure(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    summary = [
        {
            "city": s["label"],
            "best": s["best"],
            "worst": s["worst"],
            "sun_side_summer": s["summer_solstice_sun_side"],
            "dong_mean": s["dong_tu_vs_tay_tu"]["dong_tu_band_mean"],
            "tay_mean": s["dong_tu_vs_tay_tu"]["tay_tu_band_mean"],
            "gap": s["dong_tu_vs_tay_tu"]["band_gap_dong_minus_tay"],
            "dong_thuan_pct": s["dong_tu_vs_tay_tu"]["dong_tu_thuan_band_pct"],
            "tay_thuan_pct": s["dong_tu_vs_tay_tu"]["tay_tu_thuan_band_pct"],
        }
        for s in res["tn46_sites_360"]
    ]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
