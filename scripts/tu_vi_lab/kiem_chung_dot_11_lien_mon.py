# -*- coding: utf-8 -*-
"""Thí nghiệm Đợt 11 (`0-LLM`, `Zero-PII`): đo thông tin tương hỗ (Mutual Information) liên môn.

Chứng minh bằng số thực nghiệm trên `N = 1.200` lá số tổng hợp: những biến nào giữa *Tử Vi*,
*Năm Âm / Can–Chi* và *Hợp Tuổi* thật sự **phụ thuộc đại số (dư thừa — không phải 2 phiếu độc lập)**
so với những cặp biến độc lập.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from typing import Any

from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI, cast_la_so
from engine.tu_vi.so_sanh_6_phai_hop_tuoi import hop_tuoi_dau_nam


def mutual_information_bits(xs: list[Any], ys: list[Any]) -> float:
    """Tính thông tin tương hỗ `I(X; Y)` theo đơn vị bit (`log2`)."""
    assert len(xs) == len(ys) and len(xs) > 0
    n = len(xs)
    cx = Counter(xs)
    cy = Counter(ys)
    cxy = Counter(zip(xs, ys))
    mi = 0.0
    for (x, y), cnt in cxy.items():
        pxy = cnt / n
        mi += pxy * math.log2(pxy / ((cx[x] / n) * (cy[y] / n)))
    return round(max(0.0, mi), 6)


def entropy_bits(xs: list[Any]) -> float:
    n = len(xs)
    c = Counter(xs)
    return round(-sum((v / n) * math.log2(v / n) for v in c.values()), 6)


def run_cross_paradigm_mi(*, n: int = 1200, seed: int = 20271101) -> dict[str, Any]:
    rng = random.Random(seed)
    year_stems: list[str] = []
    year_branches: list[str] = []
    tu_hoa_loc_stars: list[str] = []
    cucs: list[int] = []
    menh_branches: list[str] = []
    tu_vi_branches: list[str] = []
    hop_tuoi_vs_2027: list[str] = []

    for _ in range(n):
        yr = rng.randint(1964, 2023)
        ys = STEMS_TVI[(yr - 1984) % 10]
        yb = BRANCHES_TVI[(yr - 1984) % 12]
        m = rng.randint(1, 12)
        d = rng.randint(1, 28)
        hb = rng.choice(BRANCHES_TVI)
        la = cast_la_so(
            lunar_month=m,
            lunar_day=d,
            hour_branch=hb,
            year_stem=ys,
            year_branch=yb,
            gender=rng.choice(("nam", "nữ")),
        )
        year_stems.append(ys)
        year_branches.append(yb)
        tu_hoa_loc_stars.append(str(la["tu_hoa"]["Lộc"]))
        cucs.append(int(la["cuc"]))
        menh_branches.append(BRANCHES_TVI[int(la["menh_index"])])
        tu_vi_branches.append(BRANCHES_TVI[int(la["chinh_tinh"]["Tử Vi"])])
        hop_tuoi_vs_2027.append(hop_tuoi_dau_nam(yr, 2027, nam_tet=2027)["chi_rel"])

    pairs = {
        "year_stem_vs_hoa_loc": {
            "h_x": entropy_bits(year_stems),
            "mi_bits": mutual_information_bits(year_stems, tu_hoa_loc_stars),
            "interpretation": "Phụ thuộc tất định 100% (Tứ Hóa là hàm đơn trị của Can năm, KHÔNG phải 2 bằng chứng độc lập).",
        },
        "year_branch_vs_hop_tuoi_2027": {
            "h_x": entropy_bits(year_branches),
            "mi_bits": mutual_information_bits(year_branches, hop_tuoi_vs_2027),
            "interpretation": "Phụ thuộc cấu trúc cao (quan hệ Địa Chi 2027 suy trực tiếp từ Chi năm sinh).",
        },
        "year_stem_vs_cuc": {
            "h_x": entropy_bits(year_stems),
            "mi_bits": mutual_information_bits(year_stems, cucs),
            "interpretation": "Tương quan rất yếu (~0,07 bit lý thuyết quần thể) vì Cục còn trộn vị trí cung Mệnh từ tháng–giờ.",
        },
        "year_branch_vs_menh_branch": {
            "h_x": entropy_bits(year_branches),
            "mi_bits": mutual_information_bits(year_branches, menh_branches),
            "interpretation": "Gần độc lập (Mệnh chỉ phụ thuộc tháng âm và giờ sinh, không phụ thuộc năm sinh).",
        },
        "year_stem_vs_tu_vi_branch": {
            "h_x": entropy_bits(year_stems),
            "mi_bits": mutual_information_bits(year_stems, tu_vi_branches),
            "interpretation": "Tương quan yếu vì vị trí Tử Vi còn trộn ngày âm và Cục.",
        },
    }
    return {"n": n, "seed": seed, "llm_calls": 0, "pii_records": 0, "pairs": pairs}


def main() -> None:
    res = run_cross_paradigm_mi()
    for k, v in res["pairs"].items():
        print(f"{k}: H={v['h_x']} MI={v['mi_bits']} bits")


if __name__ == "__main__":
    main()
