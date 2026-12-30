#!/usr/bin/env python3
"""Đợt 14: Kiểm định bác bỏ Popper cho tuyên bố 'tam hợp = chuỗi ngũ-hành-SINH (verify 100%)' & phân bố sắc thái 786 dòng Q4."""
from __future__ import annotations

import json
import random
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from typing import Any

SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
POS_KW = ("cát", "quý", "phú", "diệu", "vinh", "hưng", "phúc", "thọ", "lộc", "tốt")
NEG_KW = ("hung", "bần", "tiện", "yểu", "hình", "khắc", "cô", "phá", "sát", "kỵ", "hãm", "họa")


def _has_chain(elems: tuple[str, ...]) -> bool:
    k = len(elems)
    return any(all(SINH[p[i]] == p[i + 1] for i in range(k - 1)) for p in permutations(elems))


def run_tam_hop_audit(root: Path | None = None, *, n_mc: int = 50_000, seed: int = 20261230) -> dict[str, Any]:
    base = root if root is not None else Path(__file__).resolve().parents[2]
    ct = json.loads((base / "data/tu_vi/chinh_tinh.json").read_text(encoding="utf-8"))["stars"]
    els_raw = {s["ten_vi"]: s["ngu_hanh"].strip().lower() for s in ct}
    els_first = {k: v.split("/")[0].strip() for k, v in els_raw.items()}
    els_alt = {k: [x.strip() for x in v.split("/")] for k, v in els_raw.items()}

    groups = {
        "tu_vu_liem": ["Tử Vi", "Vũ Khúc", "Liêm Trinh"],
        "sat_pha_tham": ["Thất Sát", "Phá Quân", "Tham Lang"],
        "co_nguyet_dong_luong": ["Thiên Cơ", "Thái Âm", "Thiên Đồng", "Thiên Lương"],
        "phu_tuong": ["Thiên Phủ", "Thiên Tướng"],
        "cu_nhat": ["Cự Môn", "Thái Dương"],
    }
    group_results: dict[str, Any] = {}
    for gname, stars in groups.items():
        first_tuple = tuple(els_first[s] for s in stars)
        combos = list(product(*(els_alt[s] for s in stars)))
        valid_combos = [list(c) for c in combos if _has_chain(c)]
        group_results[gname] = {
            "stars": stars,
            "raw_elements": {s: els_raw[s] for s in stars},
            "first_element_is_sinh_chain": _has_chain(first_tuple),
            "total_element_combos": len(combos),
            "valid_sinh_chain_combos": len(valid_combos),
            "valid_examples": valid_combos,
        }

    # Monte Carlo kiểm H0: gán ngẫu nhiên ngũ hành cho 2 bộ 3 sao rời nhau rút từ 14 chính tinh
    rng = random.Random(seed)
    vals_first = list(els_first.values())
    star_keys = list(els_alt.keys())
    both_first = one_first = both_dual = 0
    for _ in range(n_mc):
        s6 = rng.sample(vals_first, 6)
        a = _has_chain(tuple(s6[:3]))
        b = _has_chain(tuple(s6[3:]))
        if a and b:
            both_first += 1
        if a or b:
            one_first += 1

        k6 = rng.sample(star_keys, 6)
        ad = any(_has_chain(c) for c in product(*(els_alt[k] for k in k6[:3])))
        bd = any(_has_chain(c) for c in product(*(els_alt[k] for k in k6[3:])))
        if ad and bd:
            both_dual += 1

    # Phân bố sắc thái điều kiện trên 786 dòng phú Q4 Toàn Thư
    q4 = json.loads((base / "data/tu_vi/q4_phu_thi_corpus.json").read_text(encoding="utf-8"))
    lines = q4["lines"]
    pos_n = neg_n = both_n = neutral_n = 0
    for row in lines:
        txt = (row.get("lg") or "").lower()
        p = any(w in txt for w in POS_KW)
        n = any(w in txt for w in NEG_KW)
        if p:
            pos_n += 1
        if n:
            neg_n += 1
        if p and n:
            both_n += 1
        if not p and not n:
            neutral_n += 1

    return {
        "n_main_stars": len(ct),
        "element_counts_first": dict(sorted(Counter(els_first.values()).items())),
        "dual_element_stars": {k: v for k, v in els_alt.items() if len(v) > 1},
        "groups": group_results,
        "monte_carlo": {
            "iterations": n_mc,
            "seed": seed,
            "p_both_triples_sinh_first_element": round(both_first / n_mc, 4),
            "p_at_least_one_triple_sinh_first_element": round(one_first / n_mc, 4),
            "p_both_triples_sinh_allowing_dual_elements": round(both_dual / n_mc, 4),
            "alpha": 0.05,
            "reject_h0_at_005": (both_first / n_mc) < 0.05,
        },
        "q4_phu_thi_polarity": {
            "total_lines": len(lines),
            "pos_keyword_lines": pos_n,
            "neg_keyword_lines": neg_n,
            "both_pos_and_neg_lines": both_n,
            "neutral_lines": neutral_n,
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_tam_hop_audit(), ensure_ascii=False, indent=2))
