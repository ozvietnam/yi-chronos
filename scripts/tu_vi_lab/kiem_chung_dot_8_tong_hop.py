# -*- coding: utf-8 -*-
"""Kiểm định thực nghiệm tổng hợp Đợt 8 (`0-LLM`, `Zero-PII`, tái lập 100%):

1. Độ phân hóa `Jaccard` của `Lưu Niên 12 tháng` trên `N = 120` hồ sơ ngẫu nhiên (`Đinh Mùi 2027` & `Ất Tỵ 2025` tháng 6 nhuận).
2. Độ ổn định chu kỳ *Meton* `19` năm (`2014–2032`, đúng `7` năm nhuận âm lịch).
3. Tính đối xứng & tỷ lệ nền `Hợp Tuổi` trên đủ `3.600` cặp Hoa Giáp (`asymmetry_violations = 0`).
4. Đối soát ma trận độ sáng `TT_161` giữa `3` bảng sách đã chép (`54/161`, `61/168`, `102/161`).
"""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from engine.tu_vi.luu_nien_12_thang import measure_jaccard_diversity
from engine.tu_vi.so_sanh_6_phai_hop_tuoi import _load_brightness_agreement, quet_ty_le_nen_hop_tuoi
from scripts.tu_vi_lab.kiem_chung_dot_8_tet import scan_meton_19_years

OUT_JSON = Path("docs/nghien-cuu-tu-vi/so-lieu-dot-8.json")


def build_synthetic_profiles(n: int = 120, *, seed: int = 20270801) -> list[tuple[str, str]]:
    """Sinh `N` hồ sơ tổng hợp duy nhất (năm 1965–2008, `0` dữ liệu người thật)."""
    rng = random.Random(seed)
    seen: set[tuple[str, str]] = set()
    profiles: list[tuple[str, str]] = []
    # Sinh ngày dương lịch (1965–2008, day 1–28) rồi quy đổi âm lịch trong cast_la_so_from_birth
    while len(profiles) < n:
        yr = rng.randint(1965, 2008)
        mo = rng.randint(1, 12)
        dy = rng.randint(1, 28)
        hr = rng.randrange(0, 24, 2)
        mn = rng.choice((15, 30, 45))
        gender = "nam" if len(profiles) % 2 == 0 else "nữ"
        key = (f"{yr:04d}-{mo:02d}-{dy:02d}T{hr:02d}:{mn:02d}:00", gender)
        if key not in seen:
            seen.add(key)
            profiles.append(key)
    return profiles


def run_dot_8_audit(*, n_profiles: int = 120, seed: int = 20270801) -> dict[str, Any]:
    profiles = build_synthetic_profiles(n_profiles, seed=seed)
    jac_2027 = measure_jaccard_diversity(profiles, nam_am_lich=2027)
    jac_2025 = measure_jaccard_diversity(profiles, nam_am_lich=2025)
    meton = scan_meton_19_years(2014, 2032)
    hop_tuoi = quet_ty_le_nen_hop_tuoi()
    brightness = _load_brightness_agreement()
    return {
        "campaign": "dot-8-tong-hop-sau-tet",
        "seed": seed,
        "n_profiles": n_profiles,
        "llm_calls": 0,
        "pii_records": 0,
        "luu_nien_jaccard_2027_dinh_mui": jac_2027,
        "luu_nien_jaccard_2025_at_ty_nhuan_6": jac_2025,
        "meton_2014_2032": meton,
        "hop_tuoi_3600": hop_tuoi,
        "brightness_agreement_tt161": brightness,
    }


def main() -> None:
    res = run_dot_8_audit()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    j27 = res["luu_nien_jaccard_2027_dinh_mui"]
    j25 = res["luu_nien_jaccard_2025_at_ty_nhuan_6"]
    print(
        f"DOT8 OK | N={res['n_profiles']} | 2027 mean_j={j27['mean_jaccard']} max={j27['max_jaccard']} | "
        f"2025 mean_j={j25['mean_jaccard']} | meton_leaps={res['meton_2014_2032']['n_leap_years']} | "
        f"asym={res['hop_tuoi_3600']['asymmetry_violations']}"
    )


if __name__ == "__main__":
    main()
