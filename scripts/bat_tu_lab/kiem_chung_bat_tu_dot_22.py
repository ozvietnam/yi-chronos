# -*- coding: utf-8 -*-
"""Đợt 121 — Chuyên khảo 22 (TN50–TN51):
- TN50: Phân bố chính xác Thập Thần trên toàn bộ không gian 518.400 lá Bát Tự hợp lệ
  (60 trụ năm × 12 tháng Ngũ Hổ Độn × 60 trụ ngày × 12 giờ Ngũ Thử Độn): tách riêng
  Niên can, Nguyệt can, Thời can và ma trận 10×12 Nhật can × Thời chi (engine/bat_tu/thap_than.py).
- TN51: Bất đối xứng Ngũ Hành cấu trúc trong 8 chữ (4 Can + 4 Chi gốc) và xác suất
  "Khuyết ngũ hành" (0 chữ của một hành trong 8 chữ) tính chính xác tuyệt đối bằng
  đếm tổ hợp trên toàn không gian 518.400 bộ.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    EARTHLY_BRANCHES,
    FIVE_ELEMENTS,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.thap_than import thap_than_of

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-22.json"

_TEN_GODS = (
    "Tỷ Kiên", "Kiếp Tài", "Thực Thần", "Thương Quan",
    "Thiên Tài", "Chính Tài", "Thất Sát", "Chính Quan",
    "Thiên Ấn", "Chính Ấn",
)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _month_stem_idx(year_stem_idx: int, month_pos_from_dan: int) -> int:
    # Ngũ Hổ Độn: Giáp/Kỷ → Bính(2) Dần; Ất/Canh → Mậu(4); Bính/Tân → Canh(6); Đinh/Nhâm → Nhâm(8); Mậu/Quý → Giáp(0)
    return ((year_stem_idx % 5) * 2 + 2 + month_pos_from_dan) % 10


def _hour_stem_idx(day_stem_idx: int, hour_branch_idx: int) -> int:
    # Ngũ Thử Độn: Giáp/Kỷ → Giáp(0) Tý; Ất/Canh → Bính(2); Bính/Tân → Mậu(4); Đinh/Nhâm → Canh(6); Mậu/Quý → Nhâm(8)
    return ((day_stem_idx % 5) * 2 + hour_branch_idx) % 10


def _tn50_thap_than_518400() -> dict[str, Any]:
    # Đếm chính xác theo nhân tích các trục độc lập:
    #   Niên trụ: 60 (mỗi Niên can xuất hiện đúng 6 lần)
    #   Nguyệt chi: 12 (0..11 kể từ Dần; Nguyệt can khóa bởi Ngũ Hổ Độn)
    #   Nhật trụ: 60 (mỗi Nhật can xuất hiện đúng 6 lần)
    #   Thời chi: 12 (0..11 kể từ Tý; Thời can khóa bởi Ngũ Thử Độn)
    # Tổng = 60 × 12 × 60 × 12 = 518.400 bộ hợp lệ.
    total = 60 * 12 * 60 * 12

    year_gods: Counter[str] = Counter()
    month_gods: Counter[str] = Counter()
    hour_gods: Counter[str] = Counter()
    hour_by_dm: dict[str, dict[str, int]] = {}
    hour_max_min_ratio_per_dm = []

    for dm_idx, dm_stem in enumerate(HEAVENLY_STEMS):
        # Niên can: 6 lần/can × 12 tháng × 6 Nhật trụ cùng can × 12 giờ = 5.184 / can
        for y_idx, y_stem in enumerate(HEAVENLY_STEMS):
            year_gods[thap_than_of(dm_stem, y_stem)] += 6 * 12 * 6 * 12
            # Nguyệt can: 6 Niên trụ cùng can × 6 Nhật trụ cùng can × 12 giờ = 432 / (y_can, m_pos)
            for m_pos in range(12):
                m_stem = HEAVENLY_STEMS[_month_stem_idx(y_idx, m_pos)]
                month_gods[thap_than_of(dm_stem, m_stem)] += 6 * 6 * 12

        # Thời can: 60 Niên trụ × 12 tháng × 6 Nhật trụ cùng can = 4.320 / (dm, h_chi)
        dm_hour_cnt: Counter[str] = Counter()
        for h_idx in range(12):
            h_stem = HEAVENLY_STEMS[_hour_stem_idx(dm_idx, h_idx)]
            g = thap_than_of(dm_stem, h_stem)
            dm_hour_cnt[g] += 1
            hour_gods[g] += 60 * 12 * 6
        hour_by_dm[dm_stem] = {g: dm_hour_cnt[g] for g in _TEN_GODS}
        vals = list(dm_hour_cnt.values())
        hour_max_min_ratio_per_dm.append(max(vals) / min(vals))

    # Gộp cả 3 thiên can còn lại (Niên + Nguyệt + Thời): tổng 3 × 518.400 = 1.555.200 lượt
    all3_gods: Counter[str] = year_gods + month_gods + hour_gods
    h_vals = [hour_gods[g] for g in _TEN_GODS]
    h_min = min(h_vals)
    h_max = max(h_vals)

    # Kiểm định Chi-bình-phương trên Thời can (kỳ vọng đều 51.840 / thần)
    exp_h = total / 10.0
    chi2_hour = sum((hour_gods[g] - exp_h) ** 2 / exp_h for g in _TEN_GODS)

    return {
        "total_charts": total,
        "year_stem_counts": {g: year_gods[g] for g in _TEN_GODS},
        "year_stem_pcts": {g: _pct(year_gods[g], total) for g in _TEN_GODS},
        "month_stem_counts": {g: month_gods[g] for g in _TEN_GODS},
        "month_stem_pcts": {g: _pct(month_gods[g], total) for g in _TEN_GODS},
        "hour_stem_counts": {g: hour_gods[g] for g in _TEN_GODS},
        "hour_stem_pcts": {g: _pct(hour_gods[g], total) for g in _TEN_GODS},
        "hour_stem_max_over_min": round(h_max / h_min, 4),
        "hour_stem_chi2_vs_uniform_df9": round(chi2_hour, 2),
        "hour_per_dm_counts_of_12": hour_by_dm,
        "hour_per_dm_max_min_ratio": min(hour_max_min_ratio_per_dm),
        "all_3_visible_stems_pcts": {g: _pct(all3_gods[g], 3 * total) for g in _TEN_GODS},
    }


def _tn51_element_missing_518400() -> dict[str, Any]:
    # Đếm CHÍNH XÁC phân bố số lượng mỗi hành (0..8) trên toàn không gian 518.400 lá:
    #   Cặp (Năm, Tháng): 60 × 12 = 720 cặp (chứa 2 Can + 2 Chi)
    #   Cặp (Ngày, Giờ): 60 × 12 = 720 cặp (chứa 2 Can + 2 Chi)
    #   Nhân tích 2 cặp độc lập = 720 × 720 = 518.400 bộ hợp lệ!
    total = 720 * 720
    ym_vectors: list[tuple[int, int, int, int, int]] = []
    dh_vectors: list[tuple[int, int, int, int, int]] = []
    el_idx = {el: i for i, el in enumerate(FIVE_ELEMENTS)}

    for y in range(60):
        ys = HEAVENLY_STEMS[y % 10]
        yb = EARTHLY_BRANCHES[y % 12]
        for m_pos in range(12):
            ms = HEAVENLY_STEMS[_month_stem_idx(y % 10, m_pos)]
            mb = EARTHLY_BRANCHES[(2 + m_pos) % 12]
            vec = [0, 0, 0, 0, 0]
            for el in (STEM_ELEMENT[ys], BRANCH_ELEMENT[yb], STEM_ELEMENT[ms], BRANCH_ELEMENT[mb]):
                vec[el_idx[el]] += 1
            ym_vectors.append(tuple(vec))

    for d in range(60):
        ds = HEAVENLY_STEMS[d % 10]
        db = EARTHLY_BRANCHES[d % 12]
        for h_idx in range(12):
            hs = HEAVENLY_STEMS[_hour_stem_idx(d % 10, h_idx)]
            hb = EARTHLY_BRANCHES[h_idx]
            vec = [0, 0, 0, 0, 0]
            for el in (STEM_ELEMENT[ds], BRANCH_ELEMENT[db], STEM_ELEMENT[hs], BRANCH_ELEMENT[hb]):
                vec[el_idx[el]] += 1
            dh_vectors.append(tuple(vec))

    # Gộp bằng histogram 4-trụ (rất nhanh: số vector duy nhất mỗi phía rất nhỏ)
    ym_hist = Counter(ym_vectors)
    dh_hist = Counter(dh_vectors)

    missing_by_el: Counter[str] = Counter()
    ge4_by_el: Counter[str] = Counter()
    total_chars_by_el: Counter[str] = Counter()
    n_missing_distinct: Counter[int] = Counter()
    has_all_5 = 0
    count_hist_by_el: dict[str, Counter[int]] = {el: Counter() for el in FIVE_ELEMENTS}

    for v1, c1 in ym_hist.items():
        for v2, c2 in dh_hist.items():
            w = c1 * c2
            tot_v = (v1[0] + v2[0], v1[1] + v2[1], v1[2] + v2[2], v1[3] + v2[3], v1[4] + v2[4])
            n_zero = 0
            for i, el in enumerate(FIVE_ELEMENTS):
                cnt = tot_v[i]
                total_chars_by_el[el] += w * cnt
                count_hist_by_el[el][cnt] += w
                if cnt == 0:
                    missing_by_el[el] += w
                    n_zero += 1
                if cnt >= 4:
                    ge4_by_el[el] += w
            n_missing_distinct[n_zero] += w
            if n_zero == 0:
                has_all_5 += w

    # So sánh kỳ vọng ngây thơ (nếu 8 chữ đều 20% độc lập: P(cnt=0) = 0,8^8 = 16,78%)
    naive_missing_pct = round(100.0 * (0.8 ** 8), 2)
    other_missing = [missing_by_el[el] for el in FIVE_ELEMENTS if el != "thổ"]
    avg_other_missing = sum(other_missing) / 4.0

    # Phân bố 4 Thiên Can & 4 Địa Chi gốc
    branch_el_pct = {el: _pct(sum(1 for b in EARTHLY_BRANCHES if BRANCH_ELEMENT[b] == el), 12) for el in FIVE_ELEMENTS}

    return {
        "total_charts": total,
        "total_chars": 8 * total,
        "naive_uniform_missing_pct": naive_missing_pct,
        "branch_element_pct": branch_el_pct,
        "element_share_in_8_chars_pct": {el: _pct(total_chars_by_el[el], 8 * total) for el in FIVE_ELEMENTS},
        "missing_element_counts": {el: missing_by_el[el] for el in FIVE_ELEMENTS},
        "missing_element_pcts": {el: _pct(missing_by_el[el], total) for el in FIVE_ELEMENTS},
        "other_4_vs_tho_missing_ratio": round(avg_other_missing / missing_by_el["thổ"], 4),
        "dominant_ge4_counts": {el: ge4_by_el[el] for el in FIVE_ELEMENTS},
        "dominant_ge4_pcts": {el: _pct(ge4_by_el[el], total) for el in FIVE_ELEMENTS},
        "n_missing_elements_distribution": {str(k): v for k, v in sorted(n_missing_distinct.items())},
        "n_missing_elements_pcts": {str(k): _pct(v, total) for k, v in sorted(n_missing_distinct.items())},
        "has_all_5_elements_count": has_all_5,
        "has_all_5_elements_pct": _pct(has_all_5, total),
        "missing_at_least_1_count": total - has_all_5,
        "missing_at_least_1_pct": _pct(total - has_all_5, total),
        "count_distribution_by_element": {
            el: {str(k): v for k, v in sorted(count_hist_by_el[el].items())}
            for el in FIVE_ELEMENTS
        },
        "max_possible_tho_vs_other": {
            "tho_max": max(count_hist_by_el["thổ"]),
            "kim_max": max(count_hist_by_el["kim"]),
        },
        "chi2_check_tho_share": round(
            math.fsum(
                ((total_chars_by_el[el] - 8 * total * 0.2) ** 2) / (8 * total * 0.2)
                for el in FIVE_ELEMENTS
            ),
            2,
        ),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 22,
        "scope": "Phân bố chính xác Thập Thần & Khuyết Ngũ Hành trên toàn không gian 518.400 lá Bát Tự hợp lệ",
        "zero_pii": True,
        "zero_llm": True,
        "tn50_thap_than_518400": _tn50_thap_than_518400(),
        "tn51_element_missing_518400": _tn51_element_missing_518400(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    t50 = res["tn50_thap_than_518400"]
    t51 = res["tn51_element_missing_518400"]
    print(json.dumps({
        "hour_stem_pcts": t50["hour_stem_pcts"],
        "hour_max_over_min": t50["hour_stem_max_over_min"],
        "hour_chi2": t50["hour_stem_chi2_vs_uniform_df9"],
        "missing_pcts": t51["missing_element_pcts"],
        "other_vs_tho_ratio": t51["other_4_vs_tho_missing_ratio"],
        "missing_at_least_1_pct": t51["missing_at_least_1_pct"],
        "has_all_5_pct": t51["has_all_5_elements_pct"],
    }, ensure_ascii=False, indent=2))
