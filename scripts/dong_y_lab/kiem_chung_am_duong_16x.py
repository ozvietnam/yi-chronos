"""Kiểm chứng đại số & tỷ lệ nền engine/dong_y/am_duong_can_bang.py (Đợt 196)."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from typing import Any

from engine.bat_tu.constants import BRANCH_ELEMENT
from engine.dong_y.am_duong_can_bang import (
    BRANCH_YIN_YANG,
    ELEMENT_NHIET_HAN,
    STEM_YIN_YANG,
    evaluate_am_duong_can_bang,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-dong-y-hoang-cuc-than-so" / "so-lieu-am-duong-16x.json"

_YANG_STEM = "Giáp"
_YIN_STEM = "Ất"
_YANG_BRANCH = "Tý"
_YIN_BRANCH = "Sửu"

# 60 Hoa Giáp luôn bảo toàn tính chẵn-lẻ giữa Thiên Can và Địa Chi (theo thứ tự chu kỳ gốc)
_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = list(BRANCH_ELEMENT.keys())


def _build_payload() -> dict[str, Any]:
    # 1. Đếm nhánh ấm/nóng vs mát/lạnh trong 12 Địa Chi
    branch_temp_class: dict[str, str] = {}
    warm_branches: list[str] = []
    cool_branches: list[str] = []
    for br in _BRANCHES:
        el = BRANCH_ELEMENT[br].lower()
        cls = ELEMENT_NHIET_HAN[el]
        branch_temp_class[br] = cls
        if cls in ("nhiệt", "ôn"):
            warm_branches.append(br)
        elif cls in ("hàn", "lương"):
            cool_branches.append(br)

    # 2. Quét toàn bộ 12^4 = 20.736 tổ hợp 4 Địa Chi
    nh_cnt: Counter[str] = Counter()
    nh_diff_cnt: Counter[int] = Counter()
    for b1, b2, b3, b4 in product(_BRANCHES, repeat=4):
        tu_tru = {
            "pillars": {
                "year": {"stem": _YANG_STEM, "branch": b1},
                "month": {"stem": _YANG_STEM, "branch": b2},
                "day": {"stem": _YANG_STEM, "branch": b3},
                "hour": {"stem": _YANG_STEM, "branch": b4},
            }
        }
        r = evaluate_am_duong_can_bang(tu_tru)
        nh_cnt[r.nhiet_han_balance] += 1
        nh_diff_cnt[r.nhiet_count - r.han_count] += 1

    # 3. Kiểm tính đồng chẵn-lẻ trên 60 Hoa Giáp + quét 2^4 = 16 mẫu cực tính 4 trụ hợp lệ
    hoa_giap_same_parity = sum(
        1
        for i in range(60)
        if STEM_YIN_YANG[_STEMS[i % 10]] == BRANCH_YIN_YANG[_BRANCHES[i % 12]]
    )
    ad_cnt: Counter[str] = Counter()
    ad_pair_cnt: Counter[str] = Counter()
    for bits in product((0, 1), repeat=4):
        pillars = {}
        for pos, bit in zip(("year", "month", "day", "hour"), bits):
            pillars[pos] = {
                "stem": _YANG_STEM if bit else _YIN_STEM,
                "branch": _YANG_BRANCH if bit else _YIN_BRANCH,
            }
        r = evaluate_am_duong_can_bang({"pillars": pillars})
        ad_cnt[r.am_duong_ratio] += 1
        ad_pair_cnt[f"{r.am_count}-{r.duong_count}"] += 1

    # 4. Kiểm chứng Thiên Can hoàn toàn bị bỏ qua khi tính nhiệt/hàn
    stem_invariance_ok = True
    sample_b = {"year": "Tý", "month": "Ngọ", "day": "Mão", "hour": "Dậu"}
    base_res = evaluate_am_duong_can_bang(
        {"pillars": {k: {"stem": "Giáp", "branch": v} for k, v in sample_b.items()}}
    )
    for st in _STEMS:
        cur = evaluate_am_duong_can_bang(
            {"pillars": {k: {"stem": st, "branch": v} for k, v in sample_b.items()}}
        )
        if (cur.nhiet_count, cur.han_count, cur.nhiet_han_balance) != (
            base_res.nhiet_count,
            base_res.han_count,
            base_res.nhiet_han_balance,
        ):
            stem_invariance_ok = False
            break

    n_branch = 12**4
    nhiet_n = nh_cnt["thiên nhiệt (nóng)"]
    han_n = nh_cnt["thiên hàn (lạnh)"]
    can_bang_n = nh_cnt["cân bằng"]
    biased_ad_n = ad_cnt["thiên âm (âm thắng)"] + ad_cnt["thiên dương (dương thắng)"]

    return {
        "schema_version": "dot196_am_duong_16x_v1",
        "branch_temperature_partition": {
            "warm_count_of_12": len(warm_branches),
            "cool_count_of_12": len(cool_branches),
            "warm_share_pct": round(100.0 * len(warm_branches) / 12, 2),
            "cool_share_pct": round(100.0 * len(cool_branches) / 12, 2),
            "warm_branches": warm_branches,
            "cool_branches": cool_branches,
            "includes_moc_in_warm": "mộc" in [BRANCH_ELEMENT[b].lower() for b in warm_branches],
        },
        "nhiet_han_20736": {
            "total_combos": n_branch,
            "counts": dict(sorted(nh_cnt.items(), key=lambda kv: (-kv[1], kv[0]))),
            "shares_pct": {
                k: round(100.0 * v / n_branch, 2)
                for k, v in sorted(nh_cnt.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "diff_distribution": {str(k): v for k, v in sorted(nh_diff_cnt.items())},
            "nhiet_over_han_ratio": round(nhiet_n / han_n, 4),
            "ignores_heavenly_stems": stem_invariance_ok,
        },
        "am_duong_60_cycle_parity": {
            "hoa_giap_same_parity_of_60": hoa_giap_same_parity,
            "valid_parity_patterns": 16,
            "am_duong_pairs": dict(sorted(ad_pair_cnt.items())),
            "counts": dict(sorted(ad_cnt.items(), key=lambda kv: (-kv[1], kv[0]))),
            "shares_pct": {
                k: round(100.0 * v / 16, 2)
                for k, v in sorted(ad_cnt.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "biased_total_of_16": biased_ad_n,
            "biased_share_pct": round(100.0 * biased_ad_n / 16, 2),
            "balanced_share_pct": round(100.0 * ad_cnt["cân bằng"] / 16, 2),
        },
        "summary_checks": {
            "nhiet_pct": round(100.0 * nhiet_n / n_branch, 2),
            "han_pct": round(100.0 * han_n / n_branch, 2),
            "can_bang_pct": round(100.0 * can_bang_n / n_branch, 2),
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    payload = _build_payload()
    if write:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_all(write=args.write), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
