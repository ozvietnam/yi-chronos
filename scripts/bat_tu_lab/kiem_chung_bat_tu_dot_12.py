#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt 12 (Viện Bát Tự Thực Chứng) — Đối sánh 3 công thức Đường Đời & phân bố nền Thần Số 1900–2050.

TN30: Decoz Method A vs digit_string_shortcut vs unit_sum_shortcut trên toàn bộ 55.152 ngày (1900–2050)
      — chứng minh đồng dư mod 9 tuyệt đối (0% lệch số đơn) và đo chính xác tỷ lệ lệch Số Chủ / Bài học kèm.
TN31: Phân bố nền chính xác Đường Đời (1..9, 11, 22, 33), Bài học kèm (13/14/16/19),
      4 Đỉnh Cao (P1..P4) và 4 Thách Thức (C1..C4, thang 0..8) trên 55.152 ngày lịch.

Hoàn toàn tất định, 0 dữ liệu cá nhân, 0 mô hình ngôn ngữ trả phí.
Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_12.py
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from engine.than_so.core_numbers import life_path, reduce_number
from engine.than_so.cycles import pinnacles_and_challenges
from engine.than_so.method_audit import (
    life_path_shortcut_digit_string,
    life_path_shortcut_unit_sum,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-12.json"


def _pct(hits: int, n: int) -> float:
    return round(hits * 100.0 / n, 2)


def run_dot_12() -> dict:
    start = date(1900, 1, 1)
    end = date(2050, 12, 31)
    cur = start
    n = 0

    # TN30 counters
    diff_any = 0
    diff_digit_str = 0
    diff_unit_sum = 0
    diff_single_digit_mod9 = 0
    diff_master_only_digit_str = 0
    diff_master_only_unit_sum = 0
    karmic_decoz_any = 0
    karmic_diff_digit_str = 0
    karmic_diff_unit_sum = 0
    karmic_hidden_either = 0
    decoz_pairs_digit_str: Counter[str] = Counter()

    # TN31 counters
    lp_dist: Counter[int] = Counter()
    karmic_dist: Counter[int] = Counter()
    ch_dists: list[Counter[int]] = [Counter() for _ in range(4)]
    pin_dists: list[Counter[int]] = [Counter() for _ in range(4)]

    while cur <= end:
        d, m, y = cur.day, cur.month, cur.year
        n += 1

        lp = life_path(d, m, y)
        s1 = life_path_shortcut_digit_string(d, m, y)
        s2 = life_path_shortcut_unit_sum(d, m, y)

        lv, v1, v2 = lp["value"], s1["value"], s2["value"]
        slv = reduce_number(lv, keep_master=False)
        sv1 = reduce_number(v1, keep_master=False)
        sv2 = reduce_number(v2, keep_master=False)
        if slv != sv1 or slv != sv2:
            diff_single_digit_mod9 += 1

        d1 = lv != v1
        d2 = lv != v2
        if d1 or d2:
            diff_any += 1
        if d1:
            diff_digit_str += 1
            decoz_pairs_digit_str[f"{lv} vs {v1}"] += 1
            if slv == sv1:
                diff_master_only_digit_str += 1
        if d2:
            diff_unit_sum += 1
            if slv == sv2:
                diff_master_only_unit_sum += 1

        kd, k1, k2 = lp["karmic_debt"], s1["karmic_debt"], s2["karmic_debt"]
        if kd is not None:
            karmic_decoz_any += 1
            karmic_dist[kd] += 1
            if kd not in (k1, k2):
                karmic_hidden_either += 1
        if kd != k1:
            karmic_diff_digit_str += 1
        if kd != k2:
            karmic_diff_unit_sum += 1

        lp_dist[lv] += 1
        pc = pinnacles_and_challenges(d, m, y)
        for i, p_obj in enumerate(pc["pinnacles"]):
            pin_dists[i][p_obj["value"]] += 1
        for i, c_obj in enumerate(pc["challenges"]):
            ch_dists[i][c_obj["value"]] += 1

        cur += timedelta(days=1)

    lp_sorted = {str(k): {"count": lp_dist[k], "pct": _pct(lp_dist[k], n)} for k in sorted(lp_dist)}
    karmic_sorted = {str(k): {"count": karmic_dist[k], "pct": _pct(karmic_dist[k], n)} for k in sorted(karmic_dist)}
    ch_out = {
        f"C{i+1}": {str(k): {"count": ch_dists[i][k], "pct": _pct(ch_dists[i][k], n)} for k in range(9)}
        for i in range(4)
    }
    pin_out = {
        f"P{i+1}": {str(k): {"count": pin_dists[i][k], "pct": _pct(pin_dists[i][k], n)} for k in sorted(pin_dists[i])}
        for i in range(4)
    }

    return {
        "dot": 12,
        "scope": "Đối sánh 3 công thức Đường Đời & phân bố nền Thần Số Học 1900–2050 (55.152 ngày)",
        "zero_pii": True,
        "zero_llm": True,
        "range": "1900-01-01..2050-12-31",
        "n_days": n,
        "tn30_method_divergence": {
            "diff_single_digit_mod9_count": diff_single_digit_mod9,
            "diff_any_count": diff_any,
            "diff_any_pct": _pct(diff_any, n),
            "diff_digit_string_count": diff_digit_str,
            "diff_digit_string_pct": _pct(diff_digit_str, n),
            "diff_master_only_digit_string_count": diff_master_only_digit_str,
            "diff_unit_sum_count": diff_unit_sum,
            "diff_unit_sum_pct": _pct(diff_unit_sum, n),
            "diff_master_only_unit_sum_count": diff_master_only_unit_sum,
            "decoz_vs_digit_string_top_pairs": dict(decoz_pairs_digit_str.most_common(12)),
            "karmic_decoz_any_count": karmic_decoz_any,
            "karmic_decoz_any_pct": _pct(karmic_decoz_any, n),
            "karmic_diff_digit_string_count": karmic_diff_digit_str,
            "karmic_diff_digit_string_pct": _pct(karmic_diff_digit_str, n),
            "karmic_diff_unit_sum_count": karmic_diff_unit_sum,
            "karmic_diff_unit_sum_pct": _pct(karmic_diff_unit_sum, n),
            "karmic_hidden_either_count": karmic_hidden_either,
            "karmic_hidden_either_pct": _pct(karmic_hidden_either, n),
        },
        "tn31_base_rates": {
            "life_path_dist": lp_sorted,
            "master_total_count": lp_dist[11] + lp_dist[22] + lp_dist[33],
            "master_total_pct": _pct(lp_dist[11] + lp_dist[22] + lp_dist[33], n),
            "karmic_debt_dist": karmic_sorted,
            "challenges_0_to_8": ch_out,
            "pinnacles": pin_out,
        },
    }


def main() -> int:
    data = run_dot_12()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    t30 = data["tn30_method_divergence"]
    t31 = data["tn31_base_rates"]
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size} B) n_days={data['n_days']}")
    print("TN30:", json.dumps(t30, ensure_ascii=False))
    print("TN31_LP:", json.dumps(t31["life_path_dist"], ensure_ascii=False))
    print("TN31_KD:", json.dumps(t31["karmic_debt_dist"], ensure_ascii=False))
    print("TN31_C3:", json.dumps(t31["challenges_0_to_8"]["C3"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
