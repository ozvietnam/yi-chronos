# -*- coding: utf-8 -*-
"""Đợt 115 — Chuyên khảo 19 (TN44–TN45):
- TN44: Giải phẫu hình học 360° trên La bàn 24 Sơn (engine/phong_thuy/la_ban_24_son.py)
  tại 36.000 điểm rời rạc (bước 0,01°): tỷ lệ nền thật của chính hướng / kiêm hướng /
  đại không vong, phân bố Ngũ hành, Tam Nguyên Long, loại ký hiệu (Chi/Can/Quái)
  và tính đối xứng Tọa–Hướng (+180°).
- TN45: Độ nhạy nhảy Sơn (24) và nhảy Cung Quái (8) khi chịu độ lệch từ Việt Nam
  (TP.HCM −0,5° · Đà Nẵng −1,0° · Hà Nội −1,5° · biên giới Bắc −2,0°) và sai số
  đo la bàn điện thoại (mô phỏng Gauss σ = 1°, 2°, 3°, 5° với 20.000 mẫu cố định seed).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
import random
from collections import Counter
from pathlib import Path
from typing import Any

from engine.phong_thuy.la_ban_24_son import (
    KHONG_VONG_HALF_DEG,
    KIEM_HUONG_HALF_DEG,
    SON_24,
    la_ban_lookup,
    quai_from_azimuth,
)

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-19.json"


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _tn44_geometry_360() -> dict[str, Any]:
    n_pts = 36000  # bước 0,01°
    status_cnt: Counter[str] = Counter()
    sym_180_status_ok = 0
    sym_180_nl_ok = 0

    for i in range(n_pts):
        deg = i * 0.01
        r = la_ban_lookup(deg)
        status_cnt[r["boundary_status"]] += 1
        r_opp = la_ban_lookup(deg + 180.0)
        if r["boundary_status"] == r_opp["boundary_status"]:
            sym_180_status_ok += 1
        if r["tam_nguyen_long"] == r_opp["tam_nguyen_long"]:
            sym_180_nl_ok += 1

    hanh_cnt = Counter(row[3] for row in SON_24)
    nl_cnt = Counter(row[4] for row in SON_24)
    loai_cnt = Counter(row[5] for row in SON_24)
    quai_hanh_mix = {}
    for q in ("Khảm", "Cấn", "Chấn", "Tốn", "Ly", "Khôn", "Đoài", "Càn"):
        rows = [row for row in SON_24 if row[2] == q]
        quai_hanh_mix[q] = {
            "count": len(rows),
            "hanh_list": sorted(set(row[3] for row in rows)),
            "is_uniform_hanh": len(set(row[3] for row in rows)) == 1,
        }

    # Giá trị giải tích chính xác
    analytic_dai_kv_deg = 8 * (2.0 * KHONG_VONG_HALF_DEG)
    analytic_total_border_deg = 24 * (2.0 * KIEM_HUONG_HALF_DEG)
    analytic_kiem_huong_only_deg = analytic_total_border_deg - analytic_dai_kv_deg
    analytic_chinh_huong_deg = 360.0 - analytic_total_border_deg

    return {
        "n_points": n_pts,
        "step_deg": 0.01,
        "kiem_huong_half_deg": KIEM_HUONG_HALF_DEG,
        "khong_vong_half_deg": KHONG_VONG_HALF_DEG,
        "status_counts": dict(sorted(status_cnt.items())),
        "status_pcts": {k: _pct(v, n_pts) for k, v in sorted(status_cnt.items())},
        "analytic_degrees": {
            "chinh_huong_deg": analytic_chinh_huong_deg,
            "chinh_huong_pct": round(100.0 * analytic_chinh_huong_deg / 360.0, 2),
            "kiem_huong_deg": analytic_kiem_huong_only_deg,
            "kiem_huong_pct": round(100.0 * analytic_kiem_huong_only_deg / 360.0, 2),
            "dai_khong_vong_deg": analytic_dai_kv_deg,
            "dai_khong_vong_pct": round(100.0 * analytic_dai_kv_deg / 360.0, 2),
            "any_flagged_border_deg": analytic_total_border_deg,
            "any_flagged_border_pct": round(100.0 * analytic_total_border_deg / 360.0, 2),
        },
        "sym_180_status_match_pct": _pct(sym_180_status_ok, n_pts),
        "sym_180_tam_nguyen_long_match_pct": _pct(sym_180_nl_ok, n_pts),
        "son_24_hanh_counts": dict(sorted(hanh_cnt.items())),
        "son_24_tam_nguyen_long_counts": dict(sorted(nl_cnt.items())),
        "son_24_loai_counts": dict(sorted(loai_cnt.items())),
        "quai_uniform_hanh_count": sum(1 for v in quai_hanh_mix.values() if v["is_uniform_hanh"]),
        "quai_hanh_mix": quai_hanh_mix,
    }


def _tn45_declination_and_noise() -> dict[str, Any]:
    n_pts = 36000
    base_son = [la_ban_lookup(i * 0.01)["son"] for i in range(n_pts)]
    base_quai = [quai_from_azimuth(i * 0.01) for i in range(n_pts)]

    sites = (
        ("tphcm", "TP.HCM", -0.5),
        ("da_nang", "Đà Nẵng", -1.0),
        ("ha_noi", "Hà Nội", -1.5),
        ("bien_bac", "Cao Bằng / Lạng Sơn", -2.0),
        ("tham_chieu_3", "Tham chiếu lệch 3°", -3.0),
        ("tham_chieu_5", "Tham chiếu lệch 5°", -5.0),
    )
    decl_rows = []
    for key, label, decl in sites:
        flip_son = 0
        flip_quai = 0
        for i in range(n_pts):
            deg = i * 0.01
            if la_ban_lookup(deg, magnetic_declination_deg=decl)["son"] != base_son[i]:
                flip_son += 1
            if quai_from_azimuth(deg + decl) != base_quai[i]:
                flip_quai += 1
        decl_rows.append({
            "key": key,
            "label": label,
            "declination_deg": decl,
            "flip_son_count": flip_son,
            "flip_son_pct": _pct(flip_son, n_pts),
            "analytic_flip_son_pct": round(100.0 * abs(decl) / 15.0, 2),
            "flip_quai_count": flip_quai,
            "flip_quai_pct": _pct(flip_quai, n_pts),
            "analytic_flip_quai_pct": round(100.0 * abs(decl) / 45.0, 2),
        })

    # Mô phỏng nhiễu Gauss khi người dùng tự đo la bàn điện thoại (20.000 lượt, seed 42)
    rng = random.Random(42)
    n_mc = 20000
    gauss_rows = []
    for sigma in (1.0, 2.0, 3.0, 5.0):
        flip_son = 0
        flip_quai = 0
        flagged_and_flipped = 0
        flagged_total = 0
        clean_and_flipped = 0
        clean_total = 0
        for _ in range(n_mc):
            true_deg = rng.uniform(0.0, 360.0)
            meas_deg = true_deg + rng.gauss(0.0, sigma)
            r_true = la_ban_lookup(true_deg)
            r_meas = la_ban_lookup(meas_deg)
            f_son = r_meas["son"] != r_true["son"]
            f_quai = r_meas["quai"] != r_true["quai"]
            flip_son += int(f_son)
            flip_quai += int(f_quai)
            is_flagged = r_true["boundary_status"] != "chinh_huong"
            if is_flagged:
                flagged_total += 1
                flagged_and_flipped += int(f_son)
            else:
                clean_total += 1
                clean_and_flipped += int(f_son)
        # Lý thuyết chính xác: E[min(1, |X|/W)] cho |X| nhỏ = sqrt(2/pi) * sigma / W (khi đuôi rất nhỏ)
        approx_son_pct = round(100.0 * math.sqrt(2.0 / math.pi) * sigma / 15.0, 2)
        approx_quai_pct = round(100.0 * math.sqrt(2.0 / math.pi) * sigma / 45.0, 2)
        gauss_rows.append({
            "sigma_deg": sigma,
            "n_samples": n_mc,
            "flip_son_count": flip_son,
            "flip_son_pct": _pct(flip_son, n_mc),
            "approx_theory_son_pct": approx_son_pct,
            "flip_quai_count": flip_quai,
            "flip_quai_pct": _pct(flip_quai, n_mc),
            "approx_theory_quai_pct": approx_quai_pct,
            "flip_son_given_flagged_pct": _pct(flagged_and_flipped, flagged_total),
            "flip_son_given_chinh_huong_pct": _pct(clean_and_flipped, clean_total),
        })

    return {
        "n_grid_points": n_pts,
        "declination_scenarios": decl_rows,
        "gaussian_compass_noise": {
            "seed": 42,
            "n_samples_per_sigma": n_mc,
            "rows": gauss_rows,
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 19,
        "scope": "Hình học 360° La bàn 24 Sơn, phân bố Ngũ hành và xác suất nhảy sơn/quái theo độ lệch từ & nhiễu la bàn",
        "zero_pii": True,
        "zero_llm": True,
        "tn44_geometry_360": _tn44_geometry_360(),
        "tn45_declination_and_noise": _tn45_declination_and_noise(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    g = res["tn44_geometry_360"]
    print(json.dumps({
        "status_pcts": g["status_pcts"],
        "hanh_counts": g["son_24_hanh_counts"],
        "quai_uniform_hanh_count": g["quai_uniform_hanh_count"],
        "hn_flip_son_pct": next(r["flip_son_pct"] for r in res["tn45_declination_and_noise"]["declination_scenarios"] if r["key"] == "ha_noi"),
        "sigma3_flip_son_pct": next(r["flip_son_pct"] for r in res["tn45_declination_and_noise"]["gaussian_compass_noise"]["rows"] if r["sigma_deg"] == 3.0),
    }, ensure_ascii=False))
