# -*- coding: utf-8 -*-
"""Đợt 125 — Chuyên khảo 24 (TN54–TN55):
- TN54: Tỷ lệ nền chính xác của các quan hệ Địa Chi (Lục Xung, Lục Hợp, Tam Hợp
  đủ 3, Tam Hội đủ 3, Tự Hình, và đồng thời có cả Xung lẫn Hợp) trên toàn bộ
  12^4 = 20.736 tổ hợp 4 chi (đại diện chính xác 518.400 bộ hợp lệ, ×25/tổ hợp).
- TN55: Xác suất chính xác Ngũ Hợp Thiên Can (trên 6 cặp giữa 4 Thiên Can) và
  tỷ lệ Thuần Dương / Thuần Âm (4 trụ cùng cực) trên toàn bộ 518.400 bộ hợp lệ.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
from collections import Counter
from itertools import product
from pathlib import Path
from typing import Any

from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS, STEM_POLARITY
from engine.bat_tu.do_vuong import LUC_HOP, LUC_XUNG, TAM_HOI, TAM_HOP

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-24.json"

_TU_HINH = frozenset({"Thìn", "Ngọ", "Dậu", "Hợi"})
_TAM_HOP_SETS = tuple(frozenset(grp) for grp, _el in TAM_HOP)
_TAM_HOI_SETS = tuple(frozenset(grp) for grp, _el in TAM_HOI)
_LUC_HOP_SETS = frozenset(LUC_HOP.keys())
_LUC_HAI = frozenset({
    frozenset({"Tý", "Mùi"}), frozenset({"Sửu", "Ngọ"}), frozenset({"Dần", "Tỵ"}),
    frozenset({"Mão", "Thìn"}), frozenset({"Thân", "Hợi"}), frozenset({"Dậu", "Tuất"}),
})
_NGU_HOP = frozenset({
    frozenset({"Giáp", "Kỷ"}), frozenset({"Ất", "Canh"}),
    frozenset({"Bính", "Tân"}), frozenset({"Đinh", "Nhâm"}),
    frozenset({"Mậu", "Quý"}),
})
_PAIRS_4 = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
_ADJ_PAIRS = ((0, 1), (1, 2), (2, 3))


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _month_stem_idx(year_stem_idx: int, month_pos_from_dan: int) -> int:
    return ((year_stem_idx % 5) * 2 + 2 + month_pos_from_dan) % 10


def _hour_stem_idx(day_stem_idx: int, hour_branch_idx: int) -> int:
    return ((day_stem_idx % 5) * 2 + hour_branch_idx) % 10


def _tn54_branch_relations() -> dict[str, Any]:
    n = 12 ** 4
    cnt_xung = 0
    cnt_xung_adj = 0
    cnt_hop = 0
    cnt_hop_adj = 0
    cnt_both_xung_hop = 0
    cnt_hai = 0
    cnt_tam_hop = 0
    cnt_tam_hoi = 0
    cnt_tu_hinh = 0
    cnt_all_distinct = 0
    cnt_clean_no_xung_hai = 0
    distinct_hist: Counter[int] = Counter()

    for tup in product(EARTHLY_BRANCHES, repeat=4):
        bset = set(tup)
        distinct_hist[len(bset)] += 1
        if len(bset) == 4:
            cnt_all_distinct += 1

        has_xung = any(frozenset((tup[i], tup[j])) in LUC_XUNG for i, j in _PAIRS_4)
        has_xung_adj = any(frozenset((tup[i], tup[j])) in LUC_XUNG for i, j in _ADJ_PAIRS)
        has_hop = any(frozenset((tup[i], tup[j])) in _LUC_HOP_SETS for i, j in _PAIRS_4)
        has_hop_adj = any(frozenset((tup[i], tup[j])) in _LUC_HOP_SETS for i, j in _ADJ_PAIRS)
        has_hai = any(frozenset((tup[i], tup[j])) in _LUC_HAI for i, j in _PAIRS_4)
        has_tam_hop = any(s.issubset(bset) for s in _TAM_HOP_SETS)
        has_tam_hoi = any(s.issubset(bset) for s in _TAM_HOI_SETS)

        c = Counter(tup)
        has_tu_hinh = any(c[b] >= 2 for b in _TU_HINH)

        cnt_xung += int(has_xung)
        cnt_xung_adj += int(has_xung_adj)
        cnt_hop += int(has_hop)
        cnt_hop_adj += int(has_hop_adj)
        cnt_both_xung_hop += int(has_xung and has_hop)
        cnt_hai += int(has_hai)
        cnt_tam_hop += int(has_tam_hop)
        cnt_tam_hoi += int(has_tam_hoi)
        cnt_tu_hinh += int(has_tu_hinh)
        if not has_xung and not has_hai:
            cnt_clean_no_xung_hai += 1

    # Quy chiếu sang 518.400 (mỗi tổ hợp 4 chi tương ứng đúng 25 lá Bát Tự: 5 Niên can × 5 Nhật can)
    mult = 25
    assert n * mult == 518400
    return {
        "n_tuples": n,
        "charts_per_tuple": mult,
        "total_charts": 518400,
        "luc_xung_any": {"tuples": cnt_xung, "charts": cnt_xung * mult, "pct": _pct(cnt_xung, n)},
        "luc_xung_adjacent": {"tuples": cnt_xung_adj, "charts": cnt_xung_adj * mult, "pct": _pct(cnt_xung_adj, n)},
        "luc_hop_any": {"tuples": cnt_hop, "charts": cnt_hop * mult, "pct": _pct(cnt_hop, n)},
        "luc_hop_adjacent": {"tuples": cnt_hop_adj, "charts": cnt_hop_adj * mult, "pct": _pct(cnt_hop_adj, n)},
        "both_xung_and_hop": {"tuples": cnt_both_xung_hop, "charts": cnt_both_xung_hop * mult, "pct": _pct(cnt_both_xung_hop, n)},
        "luc_hai_any": {"tuples": cnt_hai, "charts": cnt_hai * mult, "pct": _pct(cnt_hai, n)},
        "tam_hop_full3": {"tuples": cnt_tam_hop, "charts": cnt_tam_hop * mult, "pct": _pct(cnt_tam_hop, n)},
        "tam_hoi_full3": {"tuples": cnt_tam_hoi, "charts": cnt_tam_hoi * mult, "pct": _pct(cnt_tam_hoi, n)},
        "tu_hinh": {"tuples": cnt_tu_hinh, "charts": cnt_tu_hinh * mult, "pct": _pct(cnt_tu_hinh, n)},
        "no_xung_and_no_hai": {"tuples": cnt_clean_no_xung_hai, "charts": cnt_clean_no_xung_hai * mult, "pct": _pct(cnt_clean_no_xung_hai, n)},
        "all_4_distinct": {"tuples": cnt_all_distinct, "charts": cnt_all_distinct * mult, "pct": _pct(cnt_all_distinct, n)},
        "distinct_branch_counts": {str(k): v for k, v in sorted(distinct_hist.items())},
        "distinct_branch_pcts": {str(k): _pct(v, n) for k, v in sorted(distinct_hist.items())},
    }


def _tn55_stem_hop_and_polarity() -> dict[str, Any]:
    # Gộp histogram cặp 2 Thiên Can (Năm, Tháng) × (Ngày, Giờ):
    #   (Năm, Tháng): 60 × 12 = 720 -> gom thành 100 cặp (y_can, m_can)
    #   (Ngày, Giờ):  60 × 12 = 720 -> gom thành 100 cặp (d_can, h_can)
    ym_s: Counter[tuple[str, str]] = Counter()
    dh_s: Counter[tuple[str, str]] = Counter()
    for y in range(60):
        ys = HEAVENLY_STEMS[y % 10]
        for m_pos in range(12):
            ms = HEAVENLY_STEMS[_month_stem_idx(y % 10, m_pos)]
            ym_s[(ys, ms)] += 1
    for d in range(60):
        ds = HEAVENLY_STEMS[d % 10]
        for h_idx in range(12):
            hs = HEAVENLY_STEMS[_hour_stem_idx(d % 10, h_idx)]
            dh_s[(ds, hs)] += 1

    total = 518400
    cnt_ngu_hop = 0
    cnt_ngu_hop_adj = 0
    cnt_thuan_duong = 0
    cnt_thuan_am = 0
    for (s0, s1), c1 in ym_s.items():
        p0 = STEM_POLARITY[s0] == "dương"
        p1 = STEM_POLARITY[s1] == "dương"
        hop_01 = frozenset((s0, s1)) in _NGU_HOP
        for (s2, s3), c2 in dh_s.items():
            w = c1 * c2
            p2 = STEM_POLARITY[s2] == "dương"
            p3 = STEM_POLARITY[s3] == "dương"
            stems = (s0, s1, s2, s3)
            if p0 and p1 and p2 and p3:
                cnt_thuan_duong += w
            elif (not p0) and (not p1) and (not p2) and (not p3):
                cnt_thuan_am += w
            hop_23 = frozenset((s2, s3)) in _NGU_HOP
            hop_12 = frozenset((s1, s2)) in _NGU_HOP
            if hop_01 or hop_12 or hop_23:
                cnt_ngu_hop_adj += w
            if any(frozenset((stems[i], stems[j])) in _NGU_HOP for i, j in _PAIRS_4):
                cnt_ngu_hop += w

    iid_ngu_hop = sum(
        1
        for s0 in range(10)
        for s1 in range(10)
        for s2 in range(10)
        for s3 in range(10)
        if any(frozenset((stems_tuple[i], stems_tuple[j])) in _NGU_HOP for stems_tuple in ((HEAVENLY_STEMS[s0], HEAVENLY_STEMS[s1], HEAVENLY_STEMS[s2], HEAVENLY_STEMS[s3]),) for i, j in _PAIRS_4)
    )
    return {
        "total_charts": total,
        "ngu_hop_any": {"charts": cnt_ngu_hop, "pct": _pct(cnt_ngu_hop, total)},
        "ngu_hop_adjacent": {"charts": cnt_ngu_hop_adj, "pct": _pct(cnt_ngu_hop_adj, total)},
        "iid_uniform_4_stems_count": iid_ngu_hop,
        "iid_uniform_4_stems_pct": _pct(iid_ngu_hop, 10000),
        "pair_independence_approx_pct": round(100.0 * (1.0 - (0.9 ** 6)), 2),
        "shift_vs_iid_pp": round(_pct(cnt_ngu_hop, total) - _pct(iid_ngu_hop, 10000), 2),
        "thuan_duong_4_stems": {"charts": cnt_thuan_duong, "pct": _pct(cnt_thuan_duong, total)},
        "thuan_am_4_stems": {"charts": cnt_thuan_am, "pct": _pct(cnt_thuan_am, total)},
        "thuan_cuc_combined": {
            "charts": cnt_thuan_duong + cnt_thuan_am,
            "pct": _pct(cnt_thuan_duong + cnt_thuan_am, total),
        },
        "expected_uniform_thuan_cuc_pct": 12.5,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 24,
        "scope": "Tỷ lệ nền chính xác Lục Xung/Hợp/Hại/Tam Hợp/Tam Hội/Tự Hình, Ngũ Hợp Thiên Can & Thuần Dương/Âm trên 518.400 bộ",
        "zero_pii": True,
        "zero_llm": True,
        "tn54_branch_relations": _tn54_branch_relations(),
        "tn55_stem_hop_and_polarity": _tn55_stem_hop_and_polarity(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    t54 = res["tn54_branch_relations"]
    t55 = res["tn55_stem_hop_and_polarity"]
    print(json.dumps({
        "luc_xung_pct": t54["luc_xung_any"]["pct"],
        "luc_hop_pct": t54["luc_hop_any"]["pct"],
        "both_xung_hop_pct": t54["both_xung_and_hop"]["pct"],
        "luc_hai_pct": t54["luc_hai_any"]["pct"],
        "tam_hop_pct": t54["tam_hop_full3"]["pct"],
        "tam_hoi_pct": t54["tam_hoi_full3"]["pct"],
        "tu_hinh_pct": t54["tu_hinh"]["pct"],
        "clean_no_xung_hai_pct": t54["no_xung_and_no_hai"]["pct"],
        "ngu_hop_pct": t55["ngu_hop_any"]["pct"],
        "thuan_cuc_pct": t55["thuan_cuc_combined"]["pct"],
    }, ensure_ascii=False, indent=2))
