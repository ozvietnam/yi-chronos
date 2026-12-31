#!/usr/bin/env python3
"""Đợt 187 — Giải phẫu toàn phần 64 quẻ Kinh Phòng × 60 Nhật Thần (3.840 bàn) & 4.096 cặp biến quẻ.

Kiểm toán tất định trực tiếp trên `engine/luc_hao/jingfang.py` & `constants.py` (`0-LLM`, ẩn danh, `PUBLIC-DOMAIN`):
1. Độ đầy đủ Lục Thân & Phục Thần trên cả `64/64` quẻ (bao nhiêu quẻ đủ `5/5`, thiếu `1`, thiếu `2`, loại nào vắng nhiều nhất).
2. Phân bố Địa Chi (`384` hào), Lục Thân (`384` hào), Lục Thân tại Thế/Ứng (`64` quẻ) và cấu trúc `8` cung (`Bát Cung`).
3. Xác suất thực nghiệm chính xác của *Tuần Không* trên `64 × 60 = 3.840` cặp `(quẻ, Nhật Thần)`: hào Thế không, hào Ứng không, cả hai không, ít nhất 1 hào không.
4. Phân phối xác suất chính xác của cả `64 × 64 = 4.096` cặp `(quẻ chính, quẻ biến)` dưới luật 3 đồng xu `6:7:8:9 = 1:3:3:1`.
5. Xác minh khả năng phủ đủ `5/5` Lục Thân sau khi bổ sung *Phục Thần* (`hidden_lines`) cho cả `64/64` quẻ (cảnh báo nếu quẻ thuần cung cũng thiếu!).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/luc_hao_lab/kiem_chung_luc_hao_64x60.py --write
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.luc_hao.constants import void_branches_for_day_pillar
from engine.luc_hao.jingfang import ALL_LUC_THAN, build_jingfang_scaffold

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/so-lieu-luc-hao-64x60.json"


def _build_payload() -> dict[str, Any]:
    all_bins = [f"{i:06b}" for i in range(64)]
    scaffolds = [build_jingfang_scaffold(b) for b in all_bins]

    # 1. Phân bố cung, vị trí thế, Lục Thân, Địa Chi trên 64 quẻ (384 hào)
    palace_counts: Counter[str] = Counter()
    shih_pos_counts: Counter[str] = Counter()
    branch_counts_384: Counter[str] = Counter()
    luc_than_counts_384: Counter[str] = Counter()
    shih_luc_than: Counter[str] = Counter()
    ying_luc_than: Counter[str] = Counter()
    missing_count_hist: Counter[str] = Counter()
    missing_by_relation: Counter[str] = Counter()
    hidden_recovered_all_5 = 0
    still_missing_after_phuc: list[dict[str, Any]] = []
    two_missing_hexagrams: list[dict[str, Any]] = []
    pure_hexagrams_missing: list[dict[str, Any]] = []
    shih_eq_ying = 0

    for sc in scaffolds:
        palace_counts[sc.palace_trigram] += 1
        shih_pos_counts[str(sc.shih_yao_position)] += 1
        if sc.shih_yao_position == sc.ying_yao_position:
            shih_eq_ying += 1

        vis_rels = set()
        for y in sc.najia_per_yao:
            branch_counts_384[y["branch"]] += 1
            luc_than_counts_384[y["luc_than"]] += 1
            vis_rels.add(y["luc_than"])
            if y["yao_position"] == sc.shih_yao_position:
                shih_luc_than[y["luc_than"]] += 1
            if y["yao_position"] == sc.ying_yao_position:
                ying_luc_than[y["luc_than"]] += 1

        missing = [r for r in ALL_LUC_THAN if r not in vis_rels]
        missing_count_hist[str(len(missing))] += 1
        for r in missing:
            missing_by_relation[r] += 1
        if sc.palace_position == 0 and missing:
            pure_hexagrams_missing.append(
                {"binary": sc.binary, "palace": sc.palace_trigram, "missing": missing}
            )
        if len(missing) >= 2:
            two_missing_hexagrams.append(
                {
                    "binary": sc.binary,
                    "palace": sc.palace_trigram,
                    "pos_name": sc.palace_position_name,
                    "missing": missing,
                }
            )

        after = vis_rels | {h.luc_than for h in sc.hidden_lines}
        if len(after) == len(ALL_LUC_THAN):
            hidden_recovered_all_5 += 1
        else:
            still_missing_after_phuc.append(
                {
                    "binary": sc.binary,
                    "palace": sc.palace_trigram,
                    "still_missing": [r for r in ALL_LUC_THAN if r not in after],
                }
            )

    # 2. Tuần Không trên 64 quẻ × 60 Hoa Giáp = 3.840 bàn
    stems = tuple(HEAVENLY_STEMS)
    branches = tuple(EARTHLY_BRANCHES)
    days_60 = [(stems[i % 10], branches[i % 12]) for i in range(60)]
    total_charts = 64 * 60
    shih_void = 0
    ying_void = 0
    both_void = 0
    any_void = 0
    void_lines_hist: Counter[str] = Counter()

    for sc in scaffolds:
        shih_br = sc.najia_per_yao[sc.shih_yao_position - 1]["branch"]
        ying_br = sc.najia_per_yao[sc.ying_yao_position - 1]["branch"]
        line_brs = [y["branch"] for y in sc.najia_per_yao]
        for st, br in days_60:
            vset = set(void_branches_for_day_pillar(st, br))
            sv = shih_br in vset
            yv = ying_br in vset
            if sv:
                shih_void += 1
            if yv:
                ying_void += 1
            if sv and yv:
                both_void += 1
            vc = sum(1 for lb in line_brs if lb in vset)
            if vc > 0:
                any_void += 1
            void_lines_hist[str(vc)] += 1

    # 3. Xác suất giải tích chính xác của 64×64 = 4.096 cặp (quẻ chính, quẻ biến) theo 3 đồng xu (1:3:3:1)
    # Mỗi hào biến với xác suất p = 2/8 = 1/4, tĩnh với xác suất 3/4 -> phân phối Nhị thức Binomial(6, 1/4)
    prob_by_k = {
        str(k): round(math.comb(6, k) * (0.25**k) * (0.75 ** (6 - k)), 8)
        for k in range(7)
    }
    prob_mass_sum_4096 = 0.0
    for a in range(64):
        for b in range(64):
            k = (a ^ b).bit_count()
            prob_mass_sum_4096 += (0.25**k) * (0.75 ** (6 - k)) / 64.0
    expected_moving = sum(int(k) * v for k, v in prob_by_k.items())
    static_hex_prob = 0.75**6
    at_least_1_moving_prob = 1.0 - static_hex_prob
    all_6_moving_prob = 0.25**6
    # Số cặp có đúng k hào động = 64 * C(6, k)
    pairs_by_k = {str(k): 64 * math.comb(6, k) for k in range(7)}

    # Chi-bình phương độ đồng đều 12 Địa Chi trên 384 hào (kỳ vọng = 32/chi)
    exp_br = 384.0 / 12.0
    chi2_br = sum(((branch_counts_384[b] - exp_br) ** 2) / exp_br for b in branches)

    return {
        "campaign": "dot187_luc_hao_64x60",
        "license_scope": "PUBLIC-DOMAIN",
        "hexagrams_64": {
            "total_hexagrams": 64,
            "total_lines": 384,
            "palace_counts": dict(sorted(palace_counts.items())),
            "shih_position_counts": dict(sorted(shih_pos_counts.items())),
            "shih_equals_ying_count": shih_eq_ying,
            "branch_counts_384": {b: branch_counts_384[b] for b in branches},
            "branch_uniform_expected": 32,
            "branch_chi2_df11": round(chi2_br, 4),
            "luc_than_counts_384": {r: luc_than_counts_384[r] for r in ALL_LUC_THAN},
            "shih_luc_than_64": {r: shih_luc_than[r] for r in ALL_LUC_THAN},
            "ying_luc_than_64": {r: ying_luc_than[r] for r in ALL_LUC_THAN},
        },
        "phuc_than_completeness": {
            "missing_count_hist": dict(sorted(missing_count_hist.items())),
            "full_5_of_5_visible": missing_count_hist.get("0", 0),
            "full_5_of_5_visible_pct": round(100.0 * missing_count_hist.get("0", 0) / 64.0, 2),
            "missing_1_or_more": 64 - missing_count_hist.get("0", 0),
            "missing_1_or_more_pct": round(100.0 * (64 - missing_count_hist.get("0", 0)) / 64.0, 2),
            "missing_by_relation": {r: missing_by_relation[r] for r in ALL_LUC_THAN},
            "two_missing_count": len(two_missing_hexagrams),
            "two_missing_hexagrams": two_missing_hexagrams,
            "pure_hexagrams_missing_count": len(pure_hexagrams_missing),
            "pure_hexagrams_missing": pure_hexagrams_missing,
            "after_phuc_than_full_5_of_5": hidden_recovered_all_5,
            "still_missing_after_phuc_count": len(still_missing_after_phuc),
            "still_missing_after_phuc": still_missing_after_phuc,
        },
        "tuan_khong_64x60": {
            "total_charts": total_charts,
            "shih_void_count": shih_void,
            "shih_void_pct": round(100.0 * shih_void / total_charts, 2),
            "ying_void_count": ying_void,
            "ying_void_pct": round(100.0 * ying_void / total_charts, 2),
            "both_shih_ying_void_count": both_void,
            "both_shih_ying_void_pct": round(100.0 * both_void / total_charts, 2),
            "any_line_void_count": any_void,
            "any_line_void_pct": round(100.0 * any_void / total_charts, 2),
            "void_lines_per_chart_hist": dict(sorted(void_lines_hist.items())),
        },
        "transition_64x64_exact": {
            "total_pairs": 4096,
            "prob_mass_sum": round(prob_mass_sum_4096, 10),
            "expected_moving_lines": round(expected_moving, 6),
            "static_0_moving_pct": round(100.0 * static_hex_prob, 4),
            "at_least_1_moving_pct": round(100.0 * at_least_1_moving_prob, 4),
            "all_6_moving_prob": round(all_6_moving_prob, 8),
            "specific_6_moving_pair_inv": 64 * 4096,
            "prob_by_moving_count": prob_by_k,
            "pairs_by_moving_count": pairs_by_k,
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
