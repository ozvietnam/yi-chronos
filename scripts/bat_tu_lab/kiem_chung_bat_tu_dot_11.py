#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt 11 (Viện Bát Tự Thực Chứng) — Giải phẫu Bát Trạch × Phi Tinh 2027 × Tỷ lệ nền cảnh báo 8 hướng.

TN27: Đối xứng nhóm Z2^3 (64 cặp Du Niên) & bất đối xứng Tây/Đông Tứ Mệnh (1900–2050, nam/nữ).
TN28: Giao thoa Cửu Cung Phi Tinh Đinh Mùi 2027 (Cửu Tử nhập Trung Cung) × 8 Cung Phi × 12 tháng tiết khí.
TN29: Tỷ lệ nền cảnh báo 8 hướng (Thái Tuế, Tuế Phá, Tam Sát, Ngũ Hoàng, Nhị Hắc) trên chu kỳ đủ 36 năm = lcm(9, 12).

Hoàn toàn tất định, 0 dữ liệu cá nhân, 0 mô hình ngôn ngữ trả phí.
Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_11.py
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from engine.bat_tu.gieo_duyen import cung_phi
from engine.phong_thuy.bat_trach import DU_NIEN_BY_XOR, QUAI_BITS, du_nien_star, verify_z2_cubed_group
from engine.phong_thuy.la_ban_24_son import DIRECTION_VI_BY_QUAI
from engine.phong_thuy.lac_thu_phi_tinh import (
    PALACE_META,
    count_all_3x3_magic_squares,
    phi_tinh_chart,
    verify_lo_shu_properties,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-11.json"

WARN_FLAGS: frozenset[str] = frozenset({
    "Thái Tuế",
    "Tuế Phá",
    "Tam Sát",
    "Ngũ Hoàng năm",
    "Nhị Hắc năm",
})
QUAI_ORDER: tuple[str, ...] = ("Khảm", "Cấn", "Chấn", "Tốn", "Ly", "Khôn", "Đoài", "Càn")
DONG_TU: frozenset[str] = frozenset({"Khảm", "Ly", "Chấn", "Tốn"})
TAY_TU: frozenset[str] = frozenset({"Càn", "Khôn", "Cấn", "Đoài"})


def _chi2_2cat_p(obs_a: int, obs_b: int) -> tuple[float, float]:
    """Kiểm định chi-bình phương 1 bậc tự do so với kỳ vọng 50/50 (p chính xác = erfc(sqrt(chi2/2)))."""
    n = obs_a + obs_b
    exp = n / 2.0
    chi2 = ((obs_a - exp) ** 2 + (obs_b - exp) ** 2) / exp
    p = math.erfc(math.sqrt(chi2 / 2.0))
    return round(chi2, 4), round(p, 6)


def _measure_tn27_bat_trach_symmetry() -> dict:
    """TN27: Kiểm chứng nhóm Z2^3 (64 cặp) & phân bố Tây/Đông Tứ Mệnh trên 1900–2050 (nam & nữ)."""
    z2 = verify_z2_cubed_group()
    loshu = verify_lo_shu_properties()
    total_3x3_magic = count_all_3x3_magic_squares()

    by_gender: dict[str, dict] = {}
    for g in ("nam", "nữ"):
        quai_counts: Counter[str] = Counter()
        group_counts: Counter[str] = Counter()
        trung_cung_years = 0
        for yr in range(1900, 2051):
            res = cung_phi(yr, g, trung_cung_mode="classical")
            quai_counts[res["quai"]] += 1
            group_counts[res["menh_group"]] += 1
            if res["is_trung_cung"]:
                trung_cung_years += 1
        chi2, p_val = _chi2_2cat_p(group_counts["tay"], group_counts["dong"])
        total = group_counts["tay"] + group_counts["dong"]
        by_gender[g] = {
            "n_years": total,
            "trung_cung_years": trung_cung_years,
            "tay_tu_count": group_counts["tay"],
            "dong_tu_count": group_counts["dong"],
            "tay_tu_pct": round(group_counts["tay"] * 100.0 / total, 2),
            "dong_tu_pct": round(group_counts["dong"] * 100.0 / total, 2),
            "chi2_vs_50_50": chi2,
            "p_value_vs_50_50": p_val,
            "quai_counts": {q: quai_counts[q] for q in QUAI_ORDER},
        }

    # Chu kỳ toán học đúng 9 năm liên tiếp (2020..2028) chứng minh 5/9 vs 4/9 bất biến
    cycle9: dict[str, dict] = {}
    for g in ("nam", "nữ"):
        grp = Counter(cung_phi(yr, g, trung_cung_mode="classical")["menh_group"] for yr in range(2020, 2029))
        cycle9[g] = {"tay": grp["tay"], "dong": grp["dong"], "tay_pct": round(grp["tay"] * 100.0 / 9.0, 2)}

    return {
        "z2_cubed_group": z2,
        "lo_shu_properties": loshu,
        "total_3x3_magic_squares_in_9_factorial": total_3x3_magic,
        "range": "1900-2050",
        "by_gender": by_gender,
        "exact_9_year_cycle_2020_2028": cycle9,
        "n_xor_stars": len(DU_NIEN_BY_XOR),
        "n_quai": len(QUAI_BITS),
    }


def _measure_tn28_phi_tinh_2027_overlap() -> dict:
    """TN28: Ma trận 8 Cung Phi × 8 hướng giao thoa Phi Tinh Đinh Mùi 2027 + kiểm 12 tháng Nhị-Ngũ giao gia."""
    chart_m1 = phi_tinh_chart(2027, 1)
    dir_warn: dict[str, list[str]] = {}
    dir_year_star: dict[str, int] = {}
    for cell in chart_m1["cells"]:
        if cell["palace"] == 5:
            continue
        pv = cell["phuong_vi"]
        dir_warn[pv] = [f for f in cell["flags"] if f in WARN_FLAGS]
        dir_year_star[pv] = cell["year_star"]

    flagged_dirs = sorted(pv for pv, fl in dir_warn.items() if fl)
    clean_dirs = sorted(pv for pv, fl in dir_warn.items() if not fl)

    # Đối chiếu từng quái (8 Cung Phi) × 8 hướng (64 cặp)
    cat_pairs = 0
    cat_flagged = 0
    sinh_khi_flagged = 0
    dong_clean_cat = 0
    tay_clean_cat = 0
    by_quai: dict[str, dict] = {}
    for q in QUAI_ORDER:
        stars = [du_nien_star(q, dq) for dq in QUAI_ORDER]
        cats = [s for s in stars if s["nhom"] == "cat"]
        cat_clean = [s["phuong_vi"] for s in cats if not dir_warn[s["phuong_vi"]]]
        cat_warn = [
            {"phuong_vi": s["phuong_vi"], "du_nien": s["ten"], "flags": dir_warn[s["phuong_vi"]]}
            for s in cats
            if dir_warn[s["phuong_vi"]]
        ]
        sinh_khi = next(s for s in stars if s["ten"] == "Sinh Khí")
        sk_flags = dir_warn[sinh_khi["phuong_vi"]]
        cat_pairs += len(cats)
        cat_flagged += len(cat_warn)
        if sk_flags:
            sinh_khi_flagged += 1
        if q in DONG_TU:
            dong_clean_cat += len(cat_clean)
        else:
            tay_clean_cat += len(cat_clean)
        by_quai[q] = {
            "group": "dong" if q in DONG_TU else "tay",
            "sinh_khi_dir": sinh_khi["phuong_vi"],
            "sinh_khi_year_star": dir_year_star[sinh_khi["phuong_vi"]],
            "sinh_khi_flags_2027": sk_flags,
            "clean_cat_count_of_4": len(cat_clean),
            "clean_cat_dirs": cat_clean,
            "flagged_cat_count_of_4": len(cat_warn),
            "flagged_cat_details": cat_warn,
        }

    # Quét đủ 12 tháng tiết khí 2027 xem có Nhị Ngũ giao gia ở cung nào không
    nhi_ngu_hits: list[dict] = []
    for m in range(1, 13):
        cm = phi_tinh_chart(2027, m)
        for cell in cm["cells"]:
            if "Nhị Ngũ giao gia" in cell["flags"]:
                nhi_ngu_hits.append({
                    "solar_month_index": m,
                    "palace": cell["palace"],
                    "phuong_vi": cell["phuong_vi"],
                    "year_star": cell["year_star"],
                    "month_star": cell["month_star"],
                })

    # Số phương hướng sạch của Đông Tứ (Khảm, Ly, Chấn, Tốn) vs Tây Tứ (Càn, Khôn, Cấn, Đoài)
    dong_dirs = [DIRECTION_VI_BY_QUAI[q] for q in QUAI_ORDER if q in DONG_TU]
    tay_dirs = [DIRECTION_VI_BY_QUAI[q] for q in QUAI_ORDER if q in TAY_TU]
    dong_flagged_dirs = [d for d in dong_dirs if dir_warn[d]]
    tay_flagged_dirs = [d for d in tay_dirs if dir_warn[d]]

    return {
        "year": 2027,
        "year_branch": chart_m1["year_branch"],
        "van": chart_m1["van"],
        "year_center_star": chart_m1["year_center_star"],
        "direction_warnings": dir_warn,
        "direction_year_stars": dir_year_star,
        "flagged_dirs_count_of_8": len(flagged_dirs),
        "clean_dirs_count_of_8": len(clean_dirs),
        "flagged_dirs": flagged_dirs,
        "clean_dirs": clean_dirs,
        "dong_tu_flagged_dirs_of_4": len(dong_flagged_dirs),
        "dong_tu_flagged_dirs": dong_flagged_dirs,
        "tay_tu_flagged_dirs_of_4": len(tay_flagged_dirs),
        "tay_tu_flagged_dirs": tay_flagged_dirs,
        "cat_pairs_total": cat_pairs,
        "cat_pairs_flagged": cat_flagged,
        "cat_pairs_flagged_pct": round(cat_flagged * 100.0 / cat_pairs, 2),
        "dong_tu_clean_cat_of_16": dong_clean_cat,
        "tay_tu_clean_cat_of_16": tay_clean_cat,
        "sinh_khi_flagged_count_of_8": sinh_khi_flagged,
        "sinh_khi_flagged_pct": round(sinh_khi_flagged * 100.0 / 8.0, 2),
        "nhi_ngu_giao_gia_2027_count": len(nhi_ngu_hits),
        "nhi_ngu_giao_gia_2027_hits": nhi_ngu_hits,
        "by_quai": by_quai,
    }


def _measure_tn29_36_year_warning_base_rate() -> dict:
    """TN29: Tỷ lệ nền cảnh báo 8 hướng qua trọn chu kỳ lcm(9, 12) = 36 năm (2020–2055)."""
    rows: list[dict] = []
    flagged_counts: list[int] = []
    dist: Counter[int] = Counter()
    for yr in range(2020, 2056):
        ch = phi_tinh_chart(yr, 1)
        flagged = []
        for cell in ch["cells"]:
            if cell["palace"] == 5:
                continue
            wf = [f for f in cell["flags"] if f in WARN_FLAGS]
            if wf:
                flagged.append(cell["phuong_vi"])
        n_fl = len(flagged)
        flagged_counts.append(n_fl)
        dist[n_fl] += 1
        rows.append({
            "year": yr,
            "branch": ch["year_branch"],
            "center_star": ch["year_center_star"],
            "flagged_count_of_8": n_fl,
            "clean_count_of_8": 8 - n_fl,
            "flagged_dirs": sorted(flagged),
        })

    n_yrs = len(rows)
    mean_fl = sum(flagged_counts) / n_yrs
    mean_clean = 8.0 - mean_fl
    return {
        "years": "2020-2055",
        "cycle_len_lcm_9_12": n_yrs,
        "min_flagged_of_8": min(flagged_counts),
        "max_flagged_of_8": max(flagged_counts),
        "mean_flagged_of_8": round(mean_fl, 4),
        "mean_flagged_pct": round(mean_fl * 100.0 / 8.0, 2),
        "mean_clean_of_8": round(mean_clean, 4),
        "mean_clean_pct": round(mean_clean * 100.0 / 8.0, 2),
        "flagged_count_histogram": {str(k): dist[k] for k in sorted(dist)},
        "years_2020_2031": [r for r in rows if 2020 <= r["year"] <= 2031],
        "rows_36": rows,
    }


def run_dot_11() -> dict:
    return {
        "dot": 11,
        "scope": "Bát Trạch Cung Phi 1900–2050, Phi Tinh Đinh Mùi 2027 (Cửu Tử nhập Trung Cung) & tỷ lệ nền 8 hướng chu kỳ 36 năm",
        "zero_pii": True,
        "zero_llm": True,
        "tn27_bat_trach_symmetry": _measure_tn27_bat_trach_symmetry(),
        "tn28_phi_tinh_2027_overlap": _measure_tn28_phi_tinh_2027_overlap(),
        "tn29_36_year_warning_base_rate": _measure_tn29_36_year_warning_base_rate(),
    }


def main() -> int:
    data = run_dot_11()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    t27 = data["tn27_bat_trach_symmetry"]
    t28 = data["tn28_phi_tinh_2027_overlap"]
    t29 = data["tn29_36_year_warning_base_rate"]
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size} B)")
    print("TN27_MAGIC:", t27["total_3x3_magic_squares_in_9_factorial"], "Z2_OK:", t27["z2_cubed_group"]["all_quai_have_4_cat_4_hung"])
    print("TN27_NAM:", json.dumps(t27["by_gender"]["nam"], ensure_ascii=False))
    print("TN27_NU:", json.dumps(t27["by_gender"]["nữ"], ensure_ascii=False))
    print("TN28_2027:", "center=", t28["year_center_star"], "flagged=", t28["flagged_dirs_count_of_8"], t28["flagged_dirs"], "dong_flag=", t28["dong_tu_flagged_dirs_of_4"], "tay_flag=", t28["tay_tu_flagged_dirs_of_4"], "sk_flag=", t28["sinh_khi_flagged_count_of_8"], "nhi_ngu=", t28["nhi_ngu_giao_gia_2027_count"])
    print("TN29_36YR:", "min=", t29["min_flagged_of_8"], "max=", t29["max_flagged_of_8"], "mean_flagged=", t29["mean_flagged_of_8"], "hist=", t29["flagged_count_histogram"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
