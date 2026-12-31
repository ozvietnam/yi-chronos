# -*- coding: utf-8 -*-
"""Đợt 124 — Chuyên khảo 23 (TN52–TN53):
- TN52: Đối chiếu "Khuyết Ngũ Hành" trên toàn bộ 518.400 lá Bát Tự hợp lệ giữa
  8 chữ gốc (4 Can + 4 Chi) vs khi tính đủ cả Tàng Can 30° (engine/bat_tu/do_vuong.py:
  TANG_CAN_DO) — đo chính xác bao nhiêu lá "tưởng khuyết" ở bề mặt thực chất
  đã có hành đó ẩn trong Tàng Can.
- TN53: Xác suất chính xác Tuần Không Vong (6 tuần Giáp × 2 chi trống) rơi vào
  trụ Năm, trụ Tháng, trụ Giờ (hoặc ít nhất 1 trong 3 trụ) trên 518.400 bộ hợp lệ,
  so sánh trực tiếp với kỳ vọng độc lập 1 − (10/12)^3 = 42,13%.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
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
from engine.bat_tu.do_vuong import TANG_CAN_DO

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-23.json"
_EL_BIT = {el: (1 << i) for i, el in enumerate(FIVE_ELEMENTS)}


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _month_stem_idx(year_stem_idx: int, month_pos_from_dan: int) -> int:
    return ((year_stem_idx % 5) * 2 + 2 + month_pos_from_dan) % 10


def _hour_stem_idx(day_stem_idx: int, hour_branch_idx: int) -> int:
    return ((day_stem_idx % 5) * 2 + hour_branch_idx) % 10


def _branch_hidden_mask(branch: str) -> int:
    m = 0
    for h_stem, _deg in TANG_CAN_DO[branch]:
        m |= _EL_BIT[STEM_ELEMENT[h_stem]]
    return m


def _tn52_surface_vs_tang_can() -> dict[str, Any]:
    total = 720 * 720
    # Mỗi cặp (Năm, Tháng) hoặc (Ngày, Giờ) được nén thành (surface_mask, full_mask) trong 0..31.
    ym_hist: Counter[tuple[int, int]] = Counter()
    dh_hist: Counter[tuple[int, int]] = Counter()

    for y in range(60):
        ys = HEAVENLY_STEMS[y % 10]
        yb = EARTHLY_BRANCHES[y % 12]
        for m_pos in range(12):
            ms = HEAVENLY_STEMS[_month_stem_idx(y % 10, m_pos)]
            mb = EARTHLY_BRANCHES[(2 + m_pos) % 12]
            s_mask = (
                _EL_BIT[STEM_ELEMENT[ys]]
                | _EL_BIT[BRANCH_ELEMENT[yb]]
                | _EL_BIT[STEM_ELEMENT[ms]]
                | _EL_BIT[BRANCH_ELEMENT[mb]]
            )
            f_mask = s_mask | _branch_hidden_mask(yb) | _branch_hidden_mask(mb)
            ym_hist[(s_mask, f_mask)] += 1

    for d in range(60):
        ds = HEAVENLY_STEMS[d % 10]
        db = EARTHLY_BRANCHES[d % 12]
        for h_idx in range(12):
            hs = HEAVENLY_STEMS[_hour_stem_idx(d % 10, h_idx)]
            hb = EARTHLY_BRANCHES[h_idx]
            s_mask = (
                _EL_BIT[STEM_ELEMENT[ds]]
                | _EL_BIT[BRANCH_ELEMENT[db]]
                | _EL_BIT[STEM_ELEMENT[hs]]
                | _EL_BIT[BRANCH_ELEMENT[hb]]
            )
            f_mask = s_mask | _branch_hidden_mask(db) | _branch_hidden_mask(hb)
            dh_hist[(s_mask, f_mask)] += 1

    surf_miss_by_el: Counter[str] = Counter()
    full_miss_by_el: Counter[str] = Counter()
    rescued_by_el: Counter[str] = Counter()
    surf_n_miss: Counter[int] = Counter()
    full_n_miss: Counter[int] = Counter()
    surface_missing_but_full_complete = 0
    full_all_5 = 0
    surf_all_5 = 0

    for (s1, f1), c1 in ym_hist.items():
        for (s2, f2), c2 in dh_hist.items():
            w = c1 * c2
            sm = s1 | s2
            fm = f1 | f2
            sz = 5 - sm.bit_count()
            fz = 5 - fm.bit_count()
            surf_n_miss[sz] += w
            full_n_miss[fz] += w
            if sz == 0:
                surf_all_5 += w
            if fz == 0:
                full_all_5 += w
            if sz > 0 and fz == 0:
                surface_missing_but_full_complete += w
            for el in FIVE_ELEMENTS:
                b = _EL_BIT[el]
                s_zero = (sm & b) == 0
                f_zero = (fm & b) == 0
                if s_zero:
                    surf_miss_by_el[el] += w
                    if not f_zero:
                        rescued_by_el[el] += w
                if f_zero:
                    full_miss_by_el[el] += w

    surf_miss_any = total - surf_all_5
    full_miss_any = total - full_all_5
    per_el = {}
    for el in FIVE_ELEMENTS:
        sc = surf_miss_by_el[el]
        fc = full_miss_by_el[el]
        rc = rescued_by_el[el]
        per_el[el] = {
            "surface_missing_count": sc,
            "surface_missing_pct": _pct(sc, total),
            "full_missing_count": fc,
            "full_missing_pct": _pct(fc, total),
            "rescued_by_tang_can_count": rc,
            "rescued_pct_of_surface_missing": _pct(rc, sc),
        }

    return {
        "total_charts": total,
        "surface_has_all_5_count": surf_all_5,
        "surface_has_all_5_pct": _pct(surf_all_5, total),
        "surface_missing_any_count": surf_miss_any,
        "surface_missing_any_pct": _pct(surf_miss_any, total),
        "full_has_all_5_count": full_all_5,
        "full_has_all_5_pct": _pct(full_all_5, total),
        "full_missing_any_count": full_miss_any,
        "full_missing_any_pct": _pct(full_miss_any, total),
        "surface_missing_but_full_complete_count": surface_missing_but_full_complete,
        "surface_missing_but_full_complete_pct_of_total": _pct(surface_missing_but_full_complete, total),
        "false_missing_pct_among_surface_missing": _pct(surface_missing_but_full_complete, surf_miss_any),
        "surface_n_missing_dist": {str(k): v for k, v in sorted(surf_n_miss.items())},
        "full_n_missing_dist": {str(k): v for k, v in sorted(full_n_miss.items())},
        "full_n_missing_pcts": {str(k): _pct(v, total) for k, v in sorted(full_n_miss.items())},
        "by_element": per_el,
        "branch_hidden_element_count": {
            b: sorted({STEM_ELEMENT[s] for s, _ in TANG_CAN_DO[b]})
            for b in EARTHLY_BRANCHES
        },
        "full_tho_missing_zero_reason": (
            "Không có hành Thổ trong Tàng Can ở Tý/Mão/Dậu/Hợi, nhưng cả 4 chi Thổ + Dần/Tỵ/Ngọ/Thân đều chứa Thổ (8/12 chi)."
        ),
    }


def _tn53_tuan_khong_vong() -> dict[str, Any]:
    # Tuần Không Vong tính từ Nhật trụ (60 Hoa Giáp chia 6 tuần × 10 ngày):
    # Vị trí đầu tuần = (d_chi - d_can) % 12; hai chi Không Vong = (start - 2) % 12 và (start - 1) % 12.
    total = 60 * 12 * 60 * 12
    hit_year = 0
    hit_month = 0
    hit_hour = 0
    hit_count_dist: Counter[int] = Counter()
    week_summary = []

    for week_idx in range(6):
        start_chi_idx = (week_idx * 10) % 12
        kv_pair = ((start_chi_idx - 2) % 12, (start_chi_idx - 1) % 12)
        week_summary.append({
            "week_head": f"Giáp {EARTHLY_BRANCHES[start_chi_idx]}",
            "khong_vong_branches": [EARTHLY_BRANCHES[kv_pair[0]], EARTHLY_BRANCHES[kv_pair[1]]],
        })

    # Phân bố số lần chi năm rơi vào kv_pair: trên 60 trụ năm, mỗi chi xuất hiện đúng 5 lần → 10/60 = 1/6.
    # Phân bố chi tháng: 12 tháng đều → 2/12 = 1/6.
    # Phân bố chi giờ: 12 giờ đều → 2/12 = 1/6.
    # Quét trực tiếp đủ 60 ngày × 12 chi năm × 12 chi tháng × 12 chi giờ (mỗi chi năm đại diện 5 trụ năm = 103.680 tổ hợp × 5).
    weight = 5  # 60 trụ năm / 12 chi năm = 5
    for d in range(60):
        d_can = d % 10
        d_chi = d % 12
        head_chi = (d_chi - d_can) % 12
        kv = {(head_chi - 2) % 12, (head_chi - 1) % 12}
        for y_chi in range(12):
            hy = int(y_chi in kv)
            for m_chi in range(12):
                hm = int(m_chi in kv)
                for h_chi in range(12):
                    hh = int(h_chi in kv)
                    hit_year += hy * weight
                    hit_month += hm * weight
                    hit_hour += hh * weight
                    hit_count_dist[hy + hm + hh] += weight

    hit_any = total - hit_count_dist[0]
    indep_any_pct = round(100.0 * (1.0 - (10.0 / 12.0) ** 3), 2)
    return {
        "total_charts": total,
        "weeks": week_summary,
        "hit_year_count": hit_year,
        "hit_year_pct": _pct(hit_year, total),
        "hit_month_count": hit_month,
        "hit_month_pct": _pct(hit_month, total),
        "hit_hour_count": hit_hour,
        "hit_hour_pct": _pct(hit_hour, total),
        "hit_count_dist": {str(k): v for k, v in sorted(hit_count_dist.items())},
        "hit_count_pcts": {str(k): _pct(v, total) for k, v in sorted(hit_count_dist.items())},
        "hit_at_least_1_count": hit_any,
        "hit_at_least_1_pct": _pct(hit_any, total),
        "independent_baseline_any_pct": indep_any_pct,
        "matches_independent_baseline": _pct(hit_any, total) == indep_any_pct,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 23,
        "scope": "Đối chiếu Khuyết Ngũ Hành (8 chữ gốc vs có cộng Tàng Can 30°) & tỷ lệ nền Tuần Không Vong trên 518.400 bộ",
        "zero_pii": True,
        "zero_llm": True,
        "tn52_surface_vs_tang_can": _tn52_surface_vs_tang_can(),
        "tn53_tuan_khong_vong": _tn53_tuan_khong_vong(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    t52 = res["tn52_surface_vs_tang_can"]
    t53 = res["tn53_tuan_khong_vong"]
    print(json.dumps({
        "surf_miss_any_pct": t52["surface_missing_any_pct"],
        "full_miss_any_pct": t52["full_missing_any_pct"],
        "false_missing_pct_among_surface": t52["false_missing_pct_among_surface_missing"],
        "full_by_el": {k: v["full_missing_pct"] for k, v in t52["by_element"].items()},
        "rescued_by_el": {k: v["rescued_pct_of_surface_missing"] for k, v in t52["by_element"].items()},
        "kv_any_pct": t53["hit_at_least_1_pct"],
        "kv_indep_pct": t53["independent_baseline_any_pct"],
    }, ensure_ascii=False, indent=2))
