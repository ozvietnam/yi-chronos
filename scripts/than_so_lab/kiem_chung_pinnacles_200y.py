"""Kiểm toán Bốn Đỉnh Vận (Pinnacles) & Bốn Thử Thách (Challenges) trên 200 năm (1900–2099, `TS3–TS4`).

Hoàn toàn Zero-PII, 0 LLM, chỉ dùng công thức số học Decoz / Pytago hiện hành.
Chạy kiểm không ghi đĩa qua `run_all(write=False)`.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from engine.than_so.core_numbers import reduce_number
from engine.than_so.cycles import pinnacles_and_challenges

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = (
    ROOT
    / "docs"
    / "nghien-cuu-dong-y-hoang-cuc-than-so"
    / "so-lieu-pinnacles-200y.json"
)


def _pct(count: int, total: int) -> float:
    return round(count / total * 100.0, 2)


def _prove_p3_33_structure() -> dict[str, Any]:
    # Quét toàn bộ không gian đại số (m_red, d_red, y_red) hợp lệ của lịch dương.
    m_vals = (1, 2, 3, 4, 5, 6, 7, 8, 9, 11)
    d_vals = (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22)
    y_vals = (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33)
    p3_33_triples: list[tuple[int, int, int]] = []
    for m in m_vals:
        for d in d_vals:
            p1 = reduce_number(m + d)
            for y in y_vals:
                p2 = reduce_number(d + y)
                p3 = reduce_number(p1 + p2)
                if p3 == 33:
                    p3_33_triples.append((m, d, y))
    # Kiểm riêng dải năm 1900..2099 có năm nào rút về 33 không
    y33_1900_2099 = [y for y in range(1900, 2100) if reduce_number(y) == 33]
    y22_count = sum(1 for y in range(1900, 2100) if reduce_number(y) == 22)
    y11_count = sum(1 for y in range(1900, 2100) if reduce_number(y) == 11)
    return {
        "possible_m_values": list(m_vals),
        "possible_d_values": list(d_vals),
        "possible_y_values_general": list(y_vals),
        "p3_33_triples_with_y_up_to_33": [list(t) for t in p3_33_triples],
        "p3_33_impossible_if_y_no_33": all(t[2] == 33 for t in p3_33_triples),
        "years_1900_2099_with_y_red_33": y33_1900_2099,
        "years_1900_2099_with_y_red_22": y22_count,
        "years_1900_2099_with_y_red_11": y11_count,
    }


def _theoretical_challenge_probs() -> dict[str, Any]:
    # Phân phối chính xác của |A - B| khi A, B đều trên {1..9} (81 cặp)
    c_counts: Counter[int] = Counter()
    for a in range(1, 10):
        for b in range(1, 10):
            c_counts[abs(a - b)] += 1
    # Đối chiếu |C1 - C2| với C1=|m-d|, C2=|d-y| (729 bộ đều {1..9}^3)
    c3_counts: Counter[int] = Counter()
    for m in range(1, 10):
        for d in range(1, 10):
            c1 = abs(m - d)
            for y in range(1, 10):
                c2 = abs(d - y)
                c3_counts[abs(c1 - c2)] += 1
    return {
        "c1_uniform_81": {str(k): {"count": c_counts[k], "pct": _pct(c_counts[k], 81)} for k in range(9)},
        "c3_uniform_729": {str(k): {"count": c3_counts[k], "pct": _pct(c3_counts[k], 729)} for k in range(9)},
        "c3_ratio_1_over_8": round(c3_counts[1] / c3_counts[8], 2),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    start_year, end_year = 1900, 2099
    p_counts = [Counter() for _ in range(4)]
    c_counts = [Counter() for _ in range(4)]
    any_p_master = 0
    any_c_zero = 0
    all_four_c_zero = 0
    total = 0

    d = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    while d <= end:
        res = pinnacles_and_challenges(d.day, d.month, d.year)
        ps = res["pinnacles"]
        cs = res["challenges"]
        if any(p["value"] in (11, 22, 33) for p in ps):
            any_p_master += 1
        zero_n = sum(1 for ch in cs if ch["value"] == 0)
        if zero_n >= 1:
            any_c_zero += 1
        if zero_n == 4:
            all_four_c_zero += 1
        for i in range(4):
            p_counts[i][ps[i]["value"]] += 1
            c_counts[i][cs[i]["value"]] += 1
        total += 1
        d += timedelta(days=1)

    p_summary = {}
    c_summary = {}
    for i in range(4):
        idx = str(i + 1)
        m_cnt = sum(p_counts[i][m] for m in (11, 22, 33))
        p_summary[f"P{idx}"] = {
            "values": {str(k): {"count": p_counts[i][k], "pct": _pct(p_counts[i][k], total)} for k in sorted(p_counts[i])},
            "master_total": {"count": m_cnt, "pct": _pct(m_cnt, total)},
            "has_33": p_counts[i][33],
        }
        c_summary[f"C{idx}"] = {
            "values": {str(k): {"count": c_counts[i][k], "pct": _pct(c_counts[i][k], total)} for k in range(9)},
            "ratio_1_over_8": round(c_counts[i][1] / c_counts[i][8], 2),
        }

    payload = {
        "dot": 174,
        "experiments": ["TS3", "TS4"],
        "zero_pii": True,
        "zero_llm": True,
        "years": [start_year, end_year],
        "total_days": total,
        "ts3_summary": {
            "any_pinnacle_master": {"count": any_p_master, "pct": _pct(any_p_master, total)},
            "any_challenge_zero": {"count": any_c_zero, "pct": _pct(any_c_zero, total)},
            "all_four_challenges_zero": {"count": all_four_c_zero, "pct": _pct(all_four_c_zero, total)},
        },
        "ts3_pinnacles": p_summary,
        "ts3_p3_33_proof": _prove_p3_33_structure(),
        "ts4_challenges": c_summary,
        "ts4_theoretical_uniform": _theoretical_challenge_probs(),
    }
    if write:
        OUT_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return payload


if __name__ == "__main__":
    out = run_all(write=True)
    print("SUMMARY:", out["ts3_summary"])
    print("P3_33_PROOF:", out["ts3_p3_33_proof"])
    print("C_RATIOS:", {k: v["ratio_1_over_8"] for k, v in out["ts4_challenges"].items()})
    print("THEO_C3_1_OVER_8:", out["ts4_theoretical_uniform"]["c3_ratio_1_over_8"])
