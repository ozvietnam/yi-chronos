#!/usr/bin/env python3
"""Đợt 14: Kiểm định bác bỏ Popper chính xác tổ hợp (C(14,3)*C(11,3) = 60.060)
cho tuyên bố 'tam hợp = chuỗi ngũ-hành-SINH (verify 100%)' & phân bố từ khóa ranh giới từ trên 786 dòng Q4."""
from __future__ import annotations

import json
import re
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
from typing import Any

SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
POS_KW = ("cát", "quý", "phú", "diệu", "vinh", "hưng", "phúc", "thọ", "lộc", "tốt")
NEG_KW = ("hung", "bần", "tiện", "yểu", "hình", "khắc", "cô", "phá", "sát", "kỵ", "hãm", "họa")
POS_RE = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w) for w in POS_KW) + r")(?!\w)")
NEG_RE = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w) for w in NEG_KW) + r")(?!\w)")


def _find_chain(elems: tuple[str, ...]) -> list[str] | None:
    """Trả về thứ tự hoán vị tạo chuỗi sinh liên tiếp độ dài k-1 (không phải chu trình kín), hoặc None."""
    k = len(elems)
    for p in permutations(elems):
        if all(SINH[p[i]] == p[i + 1] for i in range(k - 1)):
            return list(p)
    return None


def _is_fixed_chain(elems: tuple[str, ...]) -> bool:
    return all(SINH[elems[i]] == elems[i + 1] for i in range(len(elems) - 1))


def run_tam_hop_audit(root: Path | None = None) -> dict[str, Any]:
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
        valid_chains = [ch for c in combos if (ch := _find_chain(c)) is not None]
        fixed_valid = sum(1 for c in combos if _is_fixed_chain(c))
        group_results[gname] = {
            "stars": stars,
            "raw_elements": {s: els_raw[s] for s in stars},
            "first_element_is_sinh_chain_any_perm": _find_chain(first_tuple) is not None,
            "first_element_is_sinh_chain_fixed_order": _is_fixed_chain(first_tuple),
            "total_element_combos": len(combos),
            "valid_sinh_chain_combos_any_perm": len(valid_chains),
            "valid_sinh_chain_combos_fixed_order": fixed_valid,
            "valid_chain_orders": valid_chains,
        }

    # Liệt kê CHÍNH XÁC không gian tổ hợp C(14,3) * C(11,3) = 60.060 cặp bộ 3 rời nhau (0 sai số Monte Carlo!)
    idxs = list(range(len(ct)))
    vals_first = [els_first[s["ten_vi"]] for s in ct]
    vals_alt = [els_alt[s["ten_vi"]] for s in ct]

    total_pairs = 0
    both_first = one_first = both_dual = 0
    for c1 in combinations(idxs, 3):
        a_f = _find_chain(tuple(vals_first[i] for i in c1)) is not None
        a_d = any(_find_chain(c) is not None for c in product(*(vals_alt[i] for i in c1)))
        rem = [i for i in idxs if i not in c1]
        for c2 in combinations(rem, 3):
            total_pairs += 1
            b_f = _find_chain(tuple(vals_first[i] for i in c2)) is not None
            b_d = any(_find_chain(c) is not None for c in product(*(vals_alt[i] for i in c2)))
            if a_f and b_f:
                both_first += 1
            if a_f or b_f:
                one_first += 1
            if a_d and b_d:
                both_dual += 1

    # Đếm từ khóa ranh giới từ (?<!\w)...(?!\w) trên 786 dòng phú Q4 (tránh 'nhưng'/'công'/'chung'/'phát')
    q4 = json.loads((base / "data/tu_vi/q4_phu_thi_corpus.json").read_text(encoding="utf-8"))
    lines = q4["lines"]
    pos_n = neg_n = both_n = neutral_n = 0
    for row in lines:
        txt = (row.get("lg") or "").lower()
        p = bool(POS_RE.search(txt))
        n = bool(NEG_RE.search(txt))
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
        "element_counts_first": dict(sorted(Counter(vals_first).items())),
        "dual_element_stars": {k: v for k, v in els_alt.items() if len(v) > 1},
        "groups": group_results,
        "exact_combinatorics": {
            "total_ordered_disjoint_triple_pairs": total_pairs,
            "both_first_count": both_first,
            "p_both_triples_sinh_first_element": round(both_first / total_pairs, 6),
            "at_least_one_first_count": one_first,
            "p_at_least_one_triple_sinh_first_element": round(one_first / total_pairs, 6),
            "both_dual_count": both_dual,
            "p_both_triples_sinh_allowing_dual_elements": round(both_dual / total_pairs, 6),
            "alpha": 0.05,
            "reject_h0_at_005": (both_first / total_pairs) < 0.05,
        },
        "q4_phu_thi_polarity_word_boundary": {
            "total_lines": len(lines),
            "pos_keyword_lines": pos_n,
            "neg_keyword_lines": neg_n,
            "both_pos_and_neg_lines": both_n,
            "neutral_lines": neutral_n,
            "star_null_lines": sum(1 for r in lines if r.get("star") is None),
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_tam_hop_audit(), ensure_ascii=False, indent=2))
