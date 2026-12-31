"""Kiểm toán Vật Lý Kiến Trúc 5 đô thị Việt Nam, La Bàn 24 Sơn & lệch pha Bát Trạch (`PT6–PT7`).

Hoàn toàn Zero-PII, 0 LLM, chỉ tính hình học quỹ đạo Mặt Trời, gió mùa Việt Nam,
phân vùng 24 sơn và phép đối chiếu với Bát Trạch Minh Cảnh (phạm vi công cộng).
Chạy kiểm không ghi đĩa qua `run_all(write=False)`.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.phong_thuy.la_ban_24_son import (
    DIRECTION_VI_BY_QUAI,
    QUAI_ORDER_8,
    SON_24,
    la_ban_lookup,
)
from engine.phong_thuy.vat_ly_kien_truc import analyze_building_physics

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "docs" / "nghien-cuu-phong-thuy" / "so-lieu-vat-ly-kien-truc-5-do-thi.json"

CITIES: tuple[dict[str, Any], ...] = (
    {"name": "Hà Nội", "lat_deg": 21.03, "lon_deg": 105.85},
    {"name": "Huế", "lat_deg": 16.46, "lon_deg": 107.59},
    {"name": "Đà Nẵng", "lat_deg": 16.05, "lon_deg": 108.22},
    {"name": "TP.HCM", "lat_deg": 10.82, "lon_deg": 106.63},
    {"name": "Cà Mau", "lat_deg": 9.18, "lon_deg": 105.15},
)
DONG_TU = ("Khảm", "Ly", "Chấn", "Tốn")
TAY_TU = ("Càn", "Khôn", "Cấn", "Đoài")
DECLINATIONS: tuple[tuple[str, float], ...] = (
    ("TP.HCM", -0.5),
    ("Đà Nẵng", -1.0),
    ("Hà Nội", -1.5),
    ("Biên giới Bắc", -2.0),
)


def _audit_cities() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for city in CITIES:
        name = city["name"]
        lat = city["lat_deg"]
        lon = city["lon_deg"]
        sweep = [analyze_building_physics(float(d), lat_deg=lat, lon_deg=lon) for d in range(360)]
        scores = [r["metrics"]["climate_score"] for r in sweep]
        best_val = max(scores)
        worst_val = min(scores)
        best_deg = scores.index(best_val)
        worst_deg = scores.index(worst_val)
        grade_counts = Counter(r["metrics"]["climate_grade"] for r in sweep)
        west_exact = sweep[265]["metrics"]["climate_score"]

        per_quai: dict[str, float] = {}
        for quai, deg in QUAI_ORDER_8:
            per_quai[quai] = analyze_building_physics(deg, lat_deg=lat, lon_deg=lon)["metrics"]["climate_score"]
        dt_avg = sum(per_quai[q] for q in DONG_TU) / 4.0
        tt_avg = sum(per_quai[q] for q in TAY_TU) / 4.0

        sample = sweep[180]
        summer = sample["solar_cardinal_points"][1]
        winter = sample["solar_cardinal_points"][3]
        lat_cold_w = max(0.2, min(1.0, (lat - 8.0) / 14.0))

        rows.append(
            {
                "name": name,
                "lat_deg": lat,
                "lon_deg": lon,
                "lat_cold_weight": round(lat_cold_w, 4),
                "best_score": best_val,
                "best_deg": best_deg,
                "worst_score": worst_val,
                "worst_deg": worst_deg,
                "west_265_score": west_exact,
                "mean_360_score": round(sum(scores) / 360.0, 2),
                "grades_360": {
                    "thuan_khi_hau": grade_counts["Thuận khí hậu"],
                    "trung_binh": grade_counts["Trung bình — cần che chắn/thông gió chủ động"],
                    "tai_nhiet_cao": grade_counts["Chịu tải nhiệt/gió cao — bắt buộc giải pháp cách nhiệt"],
                },
                "summer_noon_altitude_deg": summer["altitude_deg"],
                "summer_noon_side": summer["sun_side"],
                "winter_noon_altitude_deg": winter["altitude_deg"],
                "winter_noon_side": winter["sun_side"],
                "ideal_summer_overhang_ratio": sample["ideal_summer_overhang_ratio"],
                "south_winter_sun_depth_per_m": sample["south_winter_sun_depth_per_m"],
                "per_quai_scores": {
                    f"{q} ({DIRECTION_VI_BY_QUAI[q]})": per_quai[q] for q, _ in QUAI_ORDER_8
                },
                "dong_tu_avg": round(dt_avg, 2),
                "tay_tu_avg": round(tt_avg, 2),
                "dong_minus_tay": round(dt_avg - tt_avg, 2),
            }
        )
    return rows


def _audit_la_ban_360() -> dict[str, Any]:
    # Lưới 36.000 điểm (bước 0,01°) để đo chính xác phân vùng ranh sơn.
    n = 36000
    status_counts: Counter[str] = Counter()
    for i in range(n):
        deg = i / 100.0
        status_counts[la_ban_lookup(deg)["boundary_status"]] += 1

    # Số cặp Tọa - Hướng bảo toàn Tam Nguyên Long trên đủ 24 sơn.
    nl_preserved = 0
    for idx in range(24):
        res = la_ban_lookup(idx * 15.0)
        if res["tam_nguyen_long"] == res["toa"]["tam_nguyen_long"]:
            nl_preserved += 1

    type_counts = Counter(row[5] for row in SON_24)
    nl_counts = Counter(row[4] for row in SON_24)

    decl_flips: list[dict[str, Any]] = []
    for label, decl in DECLINATIONS:
        son_flips = 0
        quai_flips = 0
        for i in range(n):
            deg = i / 100.0
            a = la_ban_lookup(deg, magnetic_declination_deg=0.0)
            b = la_ban_lookup(deg, magnetic_declination_deg=decl)
            if a["son"] != b["son"]:
                son_flips += 1
            if a["quai"] != b["quai"]:
                quai_flips += 1
        decl_flips.append(
            {
                "location": label,
                "declination_deg": decl,
                "son_flip_count": son_flips,
                "son_flip_pct": round(son_flips / n * 100.0, 2),
                "quai_flip_count": quai_flips,
                "quai_flip_pct": round(quai_flips / n * 100.0, 2),
            }
        )

    return {
        "grid_points": n,
        "step_deg": 0.01,
        "son_count": len(SON_24),
        "symbol_types": dict(sorted(type_counts.items())),
        "tam_nguyen_long_counts": dict(sorted(nl_counts.items())),
        "toa_huong_tam_nguyen_long_preserved": nl_preserved,
        "boundary_zones": {
            k: {
                "points": status_counts[k],
                "degrees": round(status_counts[k] / 100.0, 2),
                "pct": round(status_counts[k] / n * 100.0, 2),
            }
            for k in ("chinh_huong", "kiem_huong", "dai_khong_vong")
        },
        "declination_flips": decl_flips,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    cities = _audit_cities()
    la_ban = _audit_la_ban_360()
    payload = {
        "dot": 167,
        "monograph": 3,
        "experiments": ["PT6", "PT7"],
        "zero_pii": True,
        "zero_llm": True,
        "formula_notes": {
            "theoretical_ceiling_score": 90.0,
            "lat_cold_weight_clamp_floor": 0.2,
            "lat_cold_weight_clamp_lat_deg": 10.8,
            "tay_tu_menh_ratio": "5/9 (55,56%)",
            "dong_tu_menh_ratio": "4/9 (44,44%)",
        },
        "pt6_cities_360_sweep": cities,
        "pt7_la_ban_24_son_36000": la_ban,
    }
    if write:
        OUT_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return payload


if __name__ == "__main__":
    out = run_all(write=True)
    for c in out["pt6_cities_360_sweep"]:
        print(
            f"{c['name']}: best={c['best_score']}@{c['best_deg']}° "
            f"worst={c['worst_score']}@{c['worst_deg']}° "
            f"Đông={c['dong_tu_avg']} Tây={c['tay_tu_avg']} diff={c['dong_minus_tay']:+.2f}"
        )
    lb = out["pt7_la_ban_24_son_36000"]
    print("La bàn 360°:", lb["boundary_zones"])
    print("Decl flips:", lb["declination_flips"])
