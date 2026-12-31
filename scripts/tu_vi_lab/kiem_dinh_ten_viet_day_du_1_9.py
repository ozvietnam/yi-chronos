#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm định tỷ lệ nền `inclusion_table` (bảng 1–9) trên 1.120 tổ hợp họ tên
phổ biến mô phỏng của Việt Nam — gói chuẩn bị sẵn cho mốc mở khóa 2027-01-01.

Lưu ý:
- Chỉ dùng danh mục từ vựng tên gọi truyền thống mang tính khái niệm (20 tên nam,
  20 tên nữ) ghép với 14 họ phổ biến công khai (`VN_TOP14_SURNAMES_NORTH`).
- Tuyệt đối không chứa họ tên người thật (Zero-PII), không trích dẫn văn bản
  đang khóa bản quyền trước `2027-01-01T00:00:00Z`.
- Gọi trực tiếp `engine.than_so.extended.inclusion_table()` để đo chính xác độ lệch
  của mốc trung bình đều `L/9` và tần suất nền thiếu chữ số ("Karmic Lessons").

Chạy:
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_dinh_ten_viet_day_du_1_9.py
"""
from __future__ import annotations

import json
import sys
from typing import Any

from engine.than_so.extended import inclusion_table
from scripts.tu_vi_lab.kiem_dinh_ho_viet_nam_1_9 import VN_TOP14_SURNAMES_NORTH

GIVEN_NAMES_MALE: tuple[str, ...] = (
    "An", "Bình", "Cường", "Dũng", "Đức",
    "Hải", "Hiếu", "Hoàng", "Hùng", "Huy",
    "Khải", "Khoa", "Long", "Minh", "Nam",
    "Phúc", "Quân", "Sơn", "Trung", "Tuấn",
)
GIVEN_NAMES_FEMALE: tuple[str, ...] = (
    "An", "Anh", "Chi", "Dung", "Giang",
    "Hà", "Hạnh", "Hoa", "Hương", "Lan",
    "Linh", "Mai", "Nga", "Ngọc", "Nhung",
    "Phương", "Thảo", "Trang", "Vân", "Yến",
)


def _eval_cohort(
    surnames: tuple[tuple[str, float], ...],
    middle: str,
    given_names: tuple[str, ...],
) -> dict[str, Any]:
    total_w = sum(w for _, w in surnames)
    n_given = len(given_names)
    weight_sum = 0.0
    mean_letters = 0.0
    mean_missing_count = 0.0
    miss_ge_1 = 0.0
    miss_count_dist: dict[str, float] = {}
    p_missing: dict[str, float] = {str(d): 0.0 for d in range(1, 10)}
    p_dominant: dict[str, float] = {str(d): 0.0 for d in range(1, 10)}
    p_above_avg: dict[str, float] = {str(d): 0.0 for d in range(1, 10)}
    total_combos = 0

    for ho, w_ho in surnames:
        w = (w_ho / total_w) / n_given
        for ten in given_names:
            full = f"{ho} {middle} {ten}".strip() if middle else f"{ho} {ten}"
            tbl = inclusion_table(full, system="pythagorean")
            total_combos += 1
            weight_sum += w
            mean_letters += w * tbl["letter_count"]
            m_list = tbl["missing"]
            m_cnt = len(m_list)
            mean_missing_count += w * m_cnt
            if m_cnt >= 1:
                miss_ge_1 += w
            bucket = str(m_cnt) if m_cnt < 5 else "5+"
            miss_count_dist[bucket] = miss_count_dist.get(bucket, 0.0) + w
            for d in m_list:
                p_missing[str(d)] += w
            for d in tbl["dominant"]:
                p_dominant[str(d)] += w
            for d in tbl["above_average"]:
                p_above_avg[str(d)] += w

    def _pct_map(m: dict[str, float]) -> dict[str, float]:
        return {k: round(100.0 * v / weight_sum, 2) for k, v in m.items()}

    ordered_dist = {
        k: round(100.0 * miss_count_dist.get(k, 0.0) / weight_sum, 2)
        for k in ("0", "1", "2", "3", "4", "5+")
        if k in miss_count_dist
    }
    return {
        "combos": total_combos,
        "mean_letters": round(mean_letters / weight_sum, 2),
        "uniform_avg_L_div_9": round((mean_letters / weight_sum) / 9.0, 3),
        "mean_missing_digits": round(mean_missing_count / weight_sum, 2),
        "pct_missing_ge_1": round(100.0 * miss_ge_1 / weight_sum, 2),
        "missing_count_dist_pct": ordered_dist,
        "p_missing_pct": _pct_map(p_missing),
        "p_dominant_pct": _pct_map(p_dominant),
        "p_above_avg_pct": _pct_map(p_above_avg),
    }


def build_report() -> dict[str, Any]:
    cohorts = {
        "nam_co_van": _eval_cohort(VN_TOP14_SURNAMES_NORTH, "Văn", GIVEN_NAMES_MALE),
        "nu_co_thi": _eval_cohort(VN_TOP14_SURNAMES_NORTH, "Thị", GIVEN_NAMES_FEMALE),
        "nam_khong_dem": _eval_cohort(VN_TOP14_SURNAMES_NORTH, "", GIVEN_NAMES_MALE),
        "nu_khong_dem": _eval_cohort(VN_TOP14_SURNAMES_NORTH, "", GIVEN_NAMES_FEMALE),
    }
    return {
        "schema": "vn_fullname_inclusion_baseline_v1",
        "surnames_count": len(VN_TOP14_SURNAMES_NORTH),
        "given_male_count": len(GIVEN_NAMES_MALE),
        "given_female_count": len(GIVEN_NAMES_FEMALE),
        "total_combos": sum(c["combos"] for c in cohorts.values()),
        "cohorts": cohorts,
    }


def main() -> int:
    json.dump(build_report(), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
