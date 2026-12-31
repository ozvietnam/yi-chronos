"""Kiểm toán 200 năm ngày sinh thật (1900–2099), số bậc thầy 11/22/33 & ma trận tương hợp 81^4 (`TS1–TS2`).

Hoàn toàn Zero-PII, 0 LLM, chỉ dùng phép rút gọn số học Pytago (Balliett PD),
ma trận tương hợp 9×9 và bảng 43 số kép Chaldean (Cheiro 1926 PD).
Chạy kiểm không ghi đĩa qua `run_all(write=False)`.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from engine.than_so import compatibility as compat
from engine.than_so.chaldean_compound import _data as ch_data
from engine.than_so.core_numbers import life_path, reduce_number

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = (
    ROOT
    / "docs"
    / "nghien-cuu-dong-y-hoang-cuc-than-so"
    / "so-lieu-than-so-200y.json"
)


def _pct(count: int, total: int) -> float:
    return round(count / total * 100.0, 2)


def _audit_life_path_range(start_year: int, end_year: int) -> dict[str, Any]:
    keep_comp: Counter[int] = Counter()
    naive_sum: Counter[int] = Counter()
    root_dist: Counter[int] = Counter()
    decade_33: Counter[str] = Counter()
    total = 0

    d = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    while d <= end:
        v_keep = life_path(d.day, d.month, d.year)["value"]
        v_naive = reduce_number(d.day + d.month + d.year, keep_master=True)
        keep_comp[v_keep] += 1
        naive_sum[v_naive] += 1
        root_dist[compat.root_digit(v_keep)] += 1
        if v_keep == 33:
            dec = f"{(d.year // 10) * 10}s"
            decade_33[dec] += 1
        total += 1
        d += timedelta(days=1)

    m_keep_total = keep_comp[11] + keep_comp[22] + keep_comp[33]
    m_naive_total = naive_sum[11] + naive_sum[22] + naive_sum[33]
    disagree_pairs: Counter[str] = Counter()
    years_with_33: set[int] = set()
    d = date(start_year, 1, 1)
    while d <= end:
        a = life_path(d.day, d.month, d.year)["value"]
        b = reduce_number(d.day + d.month + d.year, keep_master=True)
        if a != b:
            disagree_pairs[f"{a}_vs_{b}"] += 1
        if a == 33:
            years_with_33.add(d.year)
        d += timedelta(days=1)
    disagree = sum(disagree_pairs.values())

    # Kiểm phân bố cặp điểm Đường Đời thực tế (total^2 cặp)
    lp_band_counts: Counter[str] = Counter()
    real_pts_num = 0
    for a, ca in keep_comp.items():
        for b, cb in keep_comp.items():
            row = compat.lookup_pair(a, b)
            lp_band_counts[row["score"]] += ca * cb
            real_pts_num += row["points"] * ca * cb
    pair_total = total * total
    real_mean_pts = real_pts_num / pair_total

    return {
        "years": [start_year, end_year],
        "total_days": total,
        "keep_master_per_component": {
            str(k): {"count": keep_comp[k], "pct": _pct(keep_comp[k], total)}
            for k in sorted(keep_comp)
        },
        "naive_total_sum": {
            str(k): {"count": naive_sum[k], "pct": _pct(naive_sum[k], total)}
            for k in sorted(naive_sum)
        },
        "root_collapsed_1_9": {
            str(k): {"count": root_dist[k], "pct": _pct(root_dist[k], total)}
            for k in range(1, 10)
        },
        "masters_keep_total": {"count": m_keep_total, "pct": _pct(m_keep_total, total)},
        "masters_naive_total": {"count": m_naive_total, "pct": _pct(m_naive_total, total)},
        "method_disagreement_days": {"count": disagree, "pct": _pct(disagree, total)},
        "method_disagreement_pairs": {
            k: disagree_pairs[k] for k in sorted(disagree_pairs)
        },
        "years_with_lp33_count": len(years_with_33),
        "years_without_lp33_count": (end_year - start_year + 1) - len(years_with_33),
        "lp33_by_decade": {k: decade_33[k] for k in sorted(decade_33)},
        "real_lp_pair_mean_points": round(real_mean_pts, 4),
        "real_lp_pair_mean_pct": round(real_mean_pts / 3.0 * 100.0, 2),
        "real_lp_pair_bands": {
            k: round(lp_band_counts[k] / pair_total * 100.0, 2)
            for k in ("high", "medium", "low")
        },
    }


def _audit_compat_matrix() -> dict[str, Any]:
    mtx = compat._matrix()
    pairs = mtx["pairs"]
    pair_scores = Counter(v["score"] for v in pairs.values())
    ordered_scores = Counter(
        compat.lookup_pair(a, b)["score"] for a in range(1, 10) for b in range(1, 10)
    )
    unif_mean_pts = sum(
        compat.lookup_pair(a, b)["points"] for a in range(1, 10) for b in range(1, 10)
    ) / 81.0

    by_digit: dict[str, dict[str, Any]] = {}
    for a in range(1, 10):
        pts = [compat.lookup_pair(a, b)["points"] for b in range(1, 10)]
        sc = Counter(compat.lookup_pair(a, b)["score"] for b in range(1, 10))
        by_digit[str(a)] = {
            "mean_points": round(sum(pts) / 9.0, 4),
            "mean_pct": round(sum(pts) / 27.0 * 100.0, 2),
            "high": sc["high"],
            "medium": sc["medium"],
            "low": sc["low"],
        }

    br = compat._exact_base_rate_summary()
    return {
        "aspect_weights": mtx["aspect_weights"],
        "master_roots": mtx["master_roots"],
        "unique_unordered_pairs_45": dict(pair_scores),
        "ordered_pairs_81": dict(ordered_scores),
        "uniform_mean_points": round(unif_mean_pts, 4),
        "uniform_mean_pct": round(unif_mean_pts / 3.0 * 100.0, 2),
        "exact_81_pow_4": {
            "total_combinations": br["total_combinations"],
            "min_pct": br["min_pct"],
            "max_pct": br["max_pct"],
            "mean_pct": round(br["mean_pct"], 2),
            "high_pct": round(br["high_pct"], 2),
            "medium_pct": round(br["medium_pct"], 2),
            "low_pct": round(br["low_pct"], 2),
            "high_or_medium_pct": round(br["high_pct"] + br["medium_pct"], 2),
        },
        "by_root_digit": by_digit,
        "digit4_vs_peak_gap_pct": round(
            by_digit["1"]["mean_pct"] - by_digit["4"]["mean_pct"], 2
        ),
    }


def _audit_chaldean_compounds() -> dict[str, Any]:
    cd = ch_data()
    comps = cd.get("compound_numbers", {})
    singles = cd.get("single_numbers_planet", {})
    keys = sorted(int(k) for k in comps)
    root_counts = Counter(reduce_number(k, keep_master=False) for k in keys)
    empty_fields = [
        k for k in keys if not comps[str(k)].get("symbol") or not comps[str(k)].get("meaning_vi")
    ]
    return {
        "compound_count": len(keys),
        "compound_min": keys[0],
        "compound_max": keys[-1],
        "contiguous_10_to_52": keys == list(range(10, 53)),
        "single_planet_count": len(singles),
        "reduced_root_counts": {str(d): root_counts[d] for d in range(1, 10)},
        "empty_fields_count": len(empty_fields),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    lp_200y = _audit_life_path_range(1900, 2099)
    compat_audit = _audit_compat_matrix()
    chaldean_audit = _audit_chaldean_compounds()
    payload = {
        "dot": 168,
        "experiments": ["TS1", "TS2"],
        "zero_pii": True,
        "zero_llm": True,
        "ts1_life_path_200y": lp_200y,
        "ts2_compatibility_matrix": compat_audit,
        "ts2_chaldean_compounds": chaldean_audit,
    }
    if write:
        OUT_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return payload


if __name__ == "__main__":
    out = run_all(write=True)
    lp = out["ts1_life_path_200y"]
    print(
        f"200y ({lp['total_days']}d): keep masters={lp['masters_keep_total']} "
        f"naive33={lp['naive_total_sum'].get('33')} "
        f"keep33={lp['keep_master_per_component'].get('33')} "
        f"disagree={lp['method_disagreement_days']}"
    )
    cm = out["ts2_compatibility_matrix"]
    print(f"81^4: {cm['exact_81_pow_4']} gap4={cm['digit4_vs_peak_gap_pct']}pt")
