# -*- coding: utf-8 -*-
"""Đợt 118 — Chuyên khảo 21 (TN48–TN49):
- TN48: Giải phẫu đại số Vòng Trường Sinh 12 cung (engine/bat_tu/truong_sinh.py)
  trên 10×12 = 120 ô Thiên Can × Địa Chi và đối chiếu tương quan Pearson r / R²
  với bảng Tàng Can 30 độ (engine/bat_tu/do_vuong.py: TANG_CAN_DO), tách riêng
  nhóm Dương Can (thuận hành) và Âm Can (nghịch hành).
- TN49: Đo mức đảo pha khi đổi quy ước Thổ trường sinh từ Hỏa–Thổ đồng cung
  (Mậu→Dần, Kỷ→Dậu) sang Thủy–Thổ đồng cung (Mậu→Thân, Kỷ→Mão) trên toàn bộ
  120 ô và 60 Hoa Giáp (cùng 12/12 trụ Mậu/Kỷ tự tọa).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from engine.bat_tu.constants import (
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
    STEM_POLARITY,
)
from engine.bat_tu.do_vuong import TANG_CAN_DO
from engine.bat_tu.truong_sinh import (
    PHASE_STRENGTH,
    TRUONG_SINH_PHASES,
    _TRUONG_SINH_START,
    phase_of_branch,
)

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-21.json"


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pearson(xs: list[float], ys: list[float]) -> tuple[float, float]:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return 0.0, 0.0
    r = num / (dx * dy)
    return round(r, 4), round(r * r, 4)


def _tang_can_support_score(dm_stem: str, branch: str) -> float:
    """Điểm trợ lực từ Tàng Can 30° của `branch` đối với `dm_stem`.

    +1 cho Tỷ/Kiếp (cùng hành) và Ấn (sinh nhật chủ); −1 cho Quan/Sát (khắc), Tài (nhật chủ khắc), Thực/Thương (xì hơi).
    """
    dm_el = STEM_ELEMENT[dm_stem]
    score = 0.0
    for hidden_stem, deg in TANG_CAN_DO[branch]:
        h_el = STEM_ELEMENT[hidden_stem]
        if h_el == dm_el or ELEMENT_GENERATES[h_el] == dm_el:
            score += deg
        elif ELEMENT_CONTROLS[h_el] == dm_el or ELEMENT_CONTROLS[dm_el] == h_el or ELEMENT_GENERATES[dm_el] == h_el:
            score -= deg
    return score


def _phase_with_custom_start(stem: str, branch: str, start_branch: str) -> str:
    start_idx = EARTHLY_BRANCHES.index(start_branch)
    target_idx = EARTHLY_BRANCHES.index(branch)
    if STEM_POLARITY[stem] == "dương":
        idx = (target_idx - start_idx) % 12
    else:
        idx = (start_idx - target_idx) % 12
    return TRUONG_SINH_PHASES[idx]


def _tn48_algebra_and_correlation() -> dict[str, Any]:
    phase_vals = list(PHASE_STRENGTH.values())
    pos_phases = [p for p, v in PHASE_STRENGTH.items() if v > 0]
    zero_phases = [p for p, v in PHASE_STRENGTH.items() if v == 0]
    neg_phases = [p for p, v in PHASE_STRENGTH.items() if v < 0]

    de_vuong_by_branch: Counter[str] = Counter()
    lam_quan_by_branch: Counter[str] = Counter()
    mo_by_branch: Counter[str] = Counter()
    tuyet_by_branch: Counter[str] = Counter()

    all_ts: list[float] = []
    all_tc: list[float] = []
    yang_ts: list[float] = []
    yang_tc: list[float] = []
    yin_ts: list[float] = []
    yin_tc: list[float] = []
    per_stem_corr: dict[str, dict[str, Any]] = {}

    for stem in HEAVENLY_STEMS:
        sts: list[float] = []
        stc: list[float] = []
        for branch in EARTHLY_BRANCHES:
            ph = phase_of_branch(stem, branch)
            ps = float(PHASE_STRENGTH[ph])
            tc = _tang_can_support_score(stem, branch)
            sts.append(ps)
            stc.append(tc)
            all_ts.append(ps)
            all_tc.append(tc)
            if STEM_POLARITY[stem] == "dương":
                yang_ts.append(ps)
                yang_tc.append(tc)
            else:
                yin_ts.append(ps)
                yin_tc.append(tc)
            if ph == "Đế Vượng":
                de_vuong_by_branch[branch] += 1
            elif ph == "Lâm Quan":
                lam_quan_by_branch[branch] += 1
            elif ph == "Mộ":
                mo_by_branch[branch] += 1
            elif ph == "Tuyệt":
                tuyet_by_branch[branch] += 1
        r_s, r2_s = _pearson(sts, stc)
        per_stem_corr[stem] = {
            "polarity": STEM_POLARITY[stem],
            "element": STEM_ELEMENT[stem],
            "start_branch": _TRUONG_SINH_START[stem],
            "pearson_r": r_s,
            "r_squared": r2_s,
        }

    # Rà 60 Hoa Giáp: phân bố trạng thái của Nhật trụ (Can ngày tọa Chi ngày)
    jiazi_phases: Counter[str] = Counter()
    jiazi_scores: list[int] = []
    for i in range(60):
        s = HEAVENLY_STEMS[i % 10]
        b = EARTHLY_BRANCHES[i % 12]
        ph = phase_of_branch(s, b)
        jiazi_phases[ph] += 1
        jiazi_scores.append(PHASE_STRENGTH[ph])

    r_all, r2_all = _pearson(all_ts, all_tc)
    r_yang, r2_yang = _pearson(yang_ts, yang_tc)
    r_yin, r2_yin = _pearson(yin_ts, yin_tc)
    # Kiểm chứng 4 chi Tứ Khố (Thìn/Tuất/Sửu/Mùi) có bao giờ mang Đế Vượng không
    tu_kho = ("Thìn", "Tuất", "Sửu", "Mùi")
    tu_chinh = ("Tý", "Ngọ", "Mão", "Dậu")
    return {
        "phase_strength_sum": sum(phase_vals),
        "phase_strength_mean": round(sum(phase_vals) / len(phase_vals), 4),
        "positive_phases_count": len(pos_phases),
        "zero_phases_count": len(zero_phases),
        "negative_phases_count": len(neg_phases),
        "de_vuong_by_branch": dict(sorted(de_vuong_by_branch.items())),
        "lam_quan_by_branch": dict(sorted(lam_quan_by_branch.items())),
        "mo_by_branch": dict(sorted(mo_by_branch.items())),
        "tuyet_by_branch": dict(sorted(tuyet_by_branch.items())),
        "tu_kho_de_vuong_count": sum(de_vuong_by_branch[b] for b in tu_kho),
        "tu_chinh_de_vuong_count": sum(de_vuong_by_branch[b] for b in tu_chinh),
        "correlation_vs_tang_can_30deg": {
            "all_120_cells": {"pearson_r": r_all, "r_squared": r2_all},
            "yang_60_cells": {"pearson_r": r_yang, "r_squared": r2_yang},
            "yin_60_cells": {"pearson_r": r_yin, "r_squared": r2_yin},
            "per_stem": per_stem_corr,
        },
        "jiazi_60_self_seated": {
            "phase_counts": dict(sorted(jiazi_phases.items())),
            "mean_score": round(sum(jiazi_scores) / 60.0, 4),
            "positive_count": sum(1 for v in jiazi_scores if v > 0),
            "zero_count": sum(1 for v in jiazi_scores if v == 0),
            "negative_count": sum(1 for v in jiazi_scores if v < 0),
            "mo_or_tuyet_count": jiazi_phases["Mộ"] + jiazi_phases["Tuyệt"],
            "mo_or_tuyet_pct": _pct(jiazi_phases["Mộ"] + jiazi_phases["Tuyệt"], 60),
        },
    }


def _tn49_tho_school_conflict() -> dict[str, Any]:
    water_earth_starts = dict(_TRUONG_SINH_START)
    water_earth_starts["Mậu"] = "Thân"
    water_earth_starts["Kỷ"] = "Mão"

    changed_120 = 0
    sign_flipped_120 = 0
    max_abs_delta = 0
    earth_24_pairs = []
    for stem in HEAVENLY_STEMS:
        for branch in EARTHLY_BRANCHES:
            p_fire = phase_of_branch(stem, branch)
            p_water = _phase_with_custom_start(stem, branch, water_earth_starts[stem])
            if p_fire != p_water:
                changed_120 += 1
                s_f = PHASE_STRENGTH[p_fire]
                s_w = PHASE_STRENGTH[p_water]
                delta = s_w - s_f
                if abs(delta) > max_abs_delta:
                    max_abs_delta = abs(delta)
                if (s_f > 0 and s_w < 0) or (s_f < 0 and s_w > 0):
                    sign_flipped_120 += 1
                earth_24_pairs.append({
                    "stem": stem,
                    "branch": branch,
                    "hoa_tho_phase": p_fire,
                    "hoa_tho_score": s_f,
                    "thuy_tho_phase": p_water,
                    "thuy_tho_score": s_w,
                    "delta_score": delta,
                })

    # Kiểm trên 60 Hoa Giáp (12 trụ Mậu/Kỷ)
    earth_jiazi = []
    sign_flipped_jiazi = 0
    for i in range(60):
        s = HEAVENLY_STEMS[i % 10]
        b = EARTHLY_BRANCHES[i % 12]
        if s in ("Mậu", "Kỷ"):
            p_f = phase_of_branch(s, b)
            p_w = _phase_with_custom_start(s, b, water_earth_starts[s])
            sf, sw = PHASE_STRENGTH[p_f], PHASE_STRENGTH[p_w]
            flipped = (sf > 0 and sw < 0) or (sf < 0 and sw > 0)
            sign_flipped_jiazi += int(flipped)
            earth_jiazi.append({
                "pillar": f"{s} {b}",
                "hoa_tho": p_f,
                "hoa_tho_score": sf,
                "thuy_tho": p_w,
                "thuy_tho_score": sw,
                "sign_flipped": flipped,
            })

    return {
        "n_cells_checked": 120,
        "changed_cells_120": changed_120,
        "changed_pct_120": _pct(changed_120, 120),
        "sign_flipped_cells_of_24_earth": sign_flipped_120,
        "sign_flipped_pct_of_24_earth": _pct(sign_flipped_120, 24),
        "max_abs_score_delta": max_abs_delta,
        "phase_shift_steps_mod12": 6,
        "earth_jiazi_count": len(earth_jiazi),
        "earth_jiazi_sign_flipped_count": sign_flipped_jiazi,
        "earth_jiazi_sign_flipped_pct": _pct(sign_flipped_jiazi, len(earth_jiazi)),
        "earth_jiazi_rows": earth_jiazi,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 21,
        "scope": "Đại số Vòng Trường Sinh 12 cung, tương quan với Tàng Can 30° & đảo pha Hỏa–Thổ vs Thủy–Thổ đồng cung",
        "zero_pii": True,
        "zero_llm": True,
        "tn48_algebra_and_tang_can": _tn48_algebra_and_correlation(),
        "tn49_hoa_tho_vs_thuy_tho": _tn49_tho_school_conflict(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    t48 = res["tn48_algebra_and_tang_can"]
    t49 = res["tn49_hoa_tho_vs_thuy_tho"]
    print(json.dumps({
        "phase_sum": t48["phase_strength_sum"],
        "corr_all": t48["correlation_vs_tang_can_30deg"]["all_120_cells"],
        "corr_yang": t48["correlation_vs_tang_can_30deg"]["yang_60_cells"],
        "corr_yin": t48["correlation_vs_tang_can_30deg"]["yin_60_cells"],
        "changed_120": t49["changed_cells_120"],
        "sign_flipped_24": t49["sign_flipped_cells_of_24_earth"],
        "sign_flipped_jiazi": t49["earth_jiazi_sign_flipped_count"],
    }, ensure_ascii=False))
