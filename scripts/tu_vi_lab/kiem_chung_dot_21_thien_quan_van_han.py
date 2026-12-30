#!/usr/bin/env python3
"""Đợt 21 — Kiểm định thực chứng `thien_quan_36_archetypes.json` (36 khuôn 12 giờ × 3 khắc)
và kiểm toán khả năng kích hoạt của `54` luật `data/tu_vi/luat_van_han.json` (ADR-0046)
bằng đúng đường sản xuất `dai_van_block` / `luu_nien_block` + `luat_van.cho_khoi`.

Không dùng AI, không dữ liệu cá nhân, tái lập 100% từ mã nguồn và bảng JSON công khai.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.luat_van import _bang, cho_khoi
from engine.tu_vi.van_han import dai_van_block, luu_nien_block

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-21-thien-quan-van-han.json"

STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
KHACS = ("thượng", "trung", "hạ")

# Mẫu chứng (witness) hợp lệ 100% qua `dai_van_block` / `luu_nien_block` + `cho_khoi`:
# (ys, yb, month, day, hour, gender, tang, target_dv_chi_or_ln_year)
# `tang == "dai_van"`: chọn đúng `cycle_index` có `branch_index == BRANCHES.index(val)` (can lấy từ Ngũ Hổ Độn cung đó).
# `tang == "luu_nien"`: gọi `luu_nien_block(ls, int(val))` (năm Dương lịch thật).
RARE_WITNESSES: dict[int, tuple[str, str, int, int, str, str, str, str | int]] = {
    50002: ("Nhâm", "Tý", 10, 15, "Mão", "nam", "luu_nien", 1988),
    50005: ("Bính", "Dần", 1, 1, "Thân", "nam", "dai_van", "Thân"),      # DV3: Bính Thân (Ngũ Hổ Độn)
    50006: ("Bính", "Dần", 1, 1, "Thân", "nam", "dai_van", "Thân"),      # DV3: Bính Thân
    50013: ("Canh", "Ngọ", 11, 2, "Tỵ", "nam", "luu_nien", 1985),
    50014: ("Kỷ", "Tỵ", 9, 12, "Mão", "nữ", "luu_nien", 1985),
    50015: ("Mậu", "Dần", 9, 15, "Mão", "nam", "luu_nien", 1997),        # 1997 Đinh Sửu
    50018: ("Mậu", "Thân", 6, 24, "Tuất", "nam", "luu_nien", 1990),
    50019: ("Đinh", "Mão", 3, 15, "Mão", "nam", "dai_van", "Mão"),       # Quý Mão
    50020: ("Nhâm", "Thìn", 3, 14, "Hợi", "nữ", "dai_van", "Thân"),
    50022: ("Bính", "Dần", 1, 6, "Tuất", "nam", "luu_nien", 1987),       # 1987 Đinh Mão
    50023: ("Bính", "Dần", 2, 10, "Ngọ", "nam", "luu_nien", 1986),       # 1986 Bính Dần
    50024: ("Nhâm", "Thân", 3, 1, "Sửu", "nam", "luu_nien", 1992),       # 1992 Nhâm Thân
    50026: ("Tân", "Mùi", 2, 5, "Tý", "nữ", "luu_nien", 1985),           # 1985 Ất Sửu
    50027: ("Canh", "Thìn", 5, 15, "Dậu", "nam", "luu_nien", 1984),      # 1984 Giáp Tý
    50028: ("Canh", "Thân", 2, 15, "Mùi", "nam", "luu_nien", 1984),
    50029: ("Giáp", "Tý", 1, 14, "Dậu", "nam", "dai_van", "Thân"),       # DV4: Nhâm Thân
    50030: ("Ất", "Sửu", 9, 16, "Tỵ", "nữ", "dai_van", "Thân"),
    50032: ("Giáp", "Tý", 1, 10, "Dậu", "nam", "dai_van", "Mùi"),        # DV3: Tân Mùi
    50033: ("Giáp", "Tý", 1, 25, "Mão", "nam", "dai_van", "Sửu"),
    50034: ("Bính", "Dần", 1, 26, "Tý", "nam", "luu_nien", 1984),        # 1984 Giáp Tý
    50037: ("Giáp", "Tý", 3, 11, "Dậu", "nữ", "dai_van", "Hợi"),         # DV9: Ất Hợi
    50038: ("Canh", "Ngọ", 4, 24, "Ngọ", "nam", "dai_van", "Tý"),
    50039: ("Kỷ", "Tỵ", 11, 5, "Mão", "nam", "dai_van", "Tỵ"),           # DV5: Kỷ Tỵ
    50042: ("Kỷ", "Sửu", 2, 6, "Thân", "nữ", "dai_van", "Dậu"),
    50043: ("Kỷ", "Mùi", 2, 14, "Tuất", "nữ", "luu_nien", 1984),
    50050: ("Giáp", "Tý", 1, 15, "Mão", "nam", "luu_nien", 2010),        # 2010 Canh Dần (Tham Lang hãm ở Tỵ)
    50055: ("Canh", "Thân", 4, 29, "Dậu", "nữ", "luu_nien", 1988),
}


def _chi2_df4_p(chi2: float) -> float:
    """Trị p chính xác của phân phối chi-bình phương df=4: P(X >= x) = (1 + x/2) * exp(-x/2)."""
    half = chi2 / 2.0
    return (1.0 + half) * math.exp(-half)


def _norm_khac_pm(val: str | None, *, include_ambiguous_mother: bool) -> str:
    s = str(val or "").strip().lower()
    if "vô_khắc_phá" in s:
        return "vo_khac"
    if "tiên_khắc_phụ" in s:
        return "khac_phu"
    if "tiên_khắc_mẫu" in s:
        return "khac_mau"
    if include_ambiguous_mother and "mẹ?" in s:
        return "khac_mau"
    return "khuyet_mo_ho"


def _compute_3class_stats(archs: list[dict[str, Any]], *, include_ambiguous_mother: bool) -> dict[str, Any]:
    grid: dict[str, dict[str, str]] = {h: {} for h in BRANCHES}
    norm_dist: Counter[str] = Counter()
    by_khac: dict[str, Counter[str]] = {k: Counter() for k in KHACS}
    for a in archs:
        h, k = a["hour"], a["khac"]
        cat = _norm_khac_pm(a.get("khac_phu_mau"), include_ambiguous_mother=include_ambiguous_mother)
        grid[h][k] = cat
        norm_dist[cat] += 1
        by_khac[k][cat] += 1

    clean_total = norm_dist["vo_khac"] + norm_dist["khac_phu"] + norm_dist["khac_mau"]
    probs = [norm_dist[c] / clean_total for c in ("vo_khac", "khac_phu", "khac_mau")]
    entropy_bits = -sum(p * math.log2(p) for p in probs if p > 0)
    max_entropy_bits = math.log2(3.0)

    obs = [[by_khac[k][c] for c in ("vo_khac", "khac_phu", "khac_mau")] for k in KHACS]
    row_sums = [sum(r) for r in obs]
    col_sums = [sum(obs[i][j] for i in range(3)) for j in range(3)]
    chi2 = 0.0
    for i in range(3):
        for j in range(3):
            exp = row_sums[i] * col_sums[j] / clean_total
            if exp > 0:
                chi2 += (obs[i][j] - exp) ** 2 / exp

    return {
        "clean_cells": clean_total,
        "dist": dict(norm_dist),
        "entropy_bits": round(entropy_bits, 5),
        "max_entropy_bits": round(max_entropy_bits, 5),
        "entropy_ratio_to_uniform": round(entropy_bits / max_entropy_bits, 5),
        "khac_by_outcome_matrix": {k: dict(by_khac[k]) for k in KHACS},
        "chi2_df4": round(chi2, 4),
        "chi2_p_value_if_iid": round(_chi2_df4_p(chi2), 5),
    }


def audit_thien_quan_36() -> dict[str, Any]:
    raw = json.loads((ROOT / "data/tu_vi/thien_quan_36_archetypes.json").read_text(encoding="utf-8"))
    archs = raw["archetypes"]
    raw_dist: Counter[str] = Counter()
    unnamed_count = 0
    for a in archs:
        raw_dist[str(a.get("khac_phu_mau"))] += 1
        cname = str(a.get("cung_name") or "").lower()
        if not cname or "unnamed" in cname or "chưa định danh" in cname:
            unnamed_count += 1

    # Kiểm tra độ nhạy: có và không gộp nhãn nghi vấn "tiên_khắc_vô (= mẹ?)" tại Tỵ trung
    s34 = _compute_3class_stats(archs, include_ambiguous_mother=True)
    s33 = _compute_3class_stats(archs, include_ambiguous_mother=False)

    grid33: dict[str, dict[str, str]] = {h: {} for h in BRANCHES}
    for a in archs:
        grid33[a["hour"]][a["khac"]] = _norm_khac_pm(a.get("khac_phu_mau"), include_ambiguous_mother=False)

    full_perm_hours = [
        h for h in BRANCHES
        if {grid33[h].get(k) for k in KHACS} == {"vo_khac", "khac_phu", "khac_mau"}
    ]
    non_missing_hours = [
        h for h in BRANCHES
        if "khuyet_mo_ho" not in {grid33[h].get(k) for k in KHACS}
    ]
    p_single_hour_perm = 6.0 / 27.0
    p_all_perm = p_single_hour_perm ** len(non_missing_hours)

    return {
        "n_archetypes": len(archs),
        "unnamed_cung_count": unnamed_count,
        "raw_khac_phu_mau_dist": dict(raw_dist.most_common()),
        "full_3_outcome_permutation_hours": len(full_perm_hours),
        "full_3_outcome_permutation_hour_list": full_perm_hours,
        "total_non_missing_hours": len(non_missing_hours),
        "p_all_non_missing_hours_are_full_perm_under_iid_uniform": p_all_perm,
        "sensitivity_34_cells_incl_mother_q": s34,
        "sensitivity_33_cells_strict_excl_mother_q": s33,
    }


def _fired_ids_from_cho_khoi(ls: dict[str, Any], blk: dict[str, Any]) -> list[int]:
    out = cho_khoi(ls, blk)
    return [r["ma"] for r in (*out["cung_van_rules"], *out["cung_van_nang"])]


def audit_luat_van_han() -> dict[str, Any]:
    rules = _bang()
    all_ids = {d["ma"] for d in rules}
    hits: Counter[int] = Counter()

    # Vòng 1: đủ cả 60 Hoa Giáp (10 can × 12 chi, đủ cả Dương lẫn Âm!), luân phiên 12 tháng, 12 giờ, 2 giới
    # Mỗi lá đi qua ĐÚNG `dai_van_block` (12 đại vận thật) và `luu_nien_block` (10 năm 1984–1993) qua `cho_khoi`.
    evals = 0
    for i in range(60):
        ys, yb = STEMS[i % 10], BRANCHES[i % 12]
        gender = "nam" if i % 2 == 0 else "nữ"
        month = (i % 12) + 1
        day = 1 + ((i * 7) % 28)
        hour = BRANCHES[(i * 5) % 12]
        ls = cast_la_so(lunar_month=month, lunar_day=day, hour_branch=hour, year_stem=ys, year_branch=yb, gender=gender)
        for ci in range(1, 13):
            blk = dai_van_block(ls, ci)
            if blk.get("available"):
                evals += 1
                for ma in _fired_ids_from_cho_khoi(ls, blk):
                    hits[ma] += 1
        for yr in range(1984, 1994):
            blk = luu_nien_block(ls, yr)
            evals += 1
            for ma in _fired_ids_from_cho_khoi(ls, blk):
                hits[ma] += 1

    zero_stage1 = sorted(all_ids - set(hits.keys()))

    # Vòng 2: kiểm chứng trực tiếp 27 mẫu chứng hợp lệ 100% qua `dai_van_block` / `luu_nien_block` + `cho_khoi`
    verified_witnesses: dict[str, dict[str, Any]] = {}
    for ma, spec in sorted(RARE_WITNESSES.items()):
        ys, yb, m, d, h, g, tang, target = spec
        ls = cast_la_so(lunar_month=m, lunar_day=d, hour_branch=h, year_stem=ys, year_branch=yb, gender=g)
        if tang == "dai_van":
            bi = BRANCHES.index(str(target))
            dv = next(x for x in ls["dai_van"] if x["branch_index"] == bi)
            blk = dai_van_block(ls, dv["cycle_index"])
            van_label = f"DV{dv['cycle_index']} {blk['tu_hoa_can']} {target}" if "tu_hoa_can" in blk else f"DV{dv['cycle_index']} ({target})"
        else:
            blk = luu_nien_block(ls, int(target))
            van_label = f"{target} {blk['year_can_chi']}"
        evals += 1
        fired = _fired_ids_from_cho_khoi(ls, blk)
        if ma in fired:
            hits[ma] += 1
            verified_witnesses[str(ma)] = {
                "birth": f"{ys} {yb}, m={m}, d={d}, h={h}, {g}",
                "tang": tang,
                "van": van_label,
            }

    still_zero = sorted(all_ids - set(hits.keys()))
    nang_dist = Counter(d.get("nang", "") for d in rules)
    tru_count = sum(bool(d.get("tru")) for d in rules)

    return {
        "total_rules": len(rules),
        "charts_stage1": 60,
        "van_evaluations_total": evals,
        "rules_fired_stage1": len(all_ids) - len(zero_stage1),
        "rules_zero_stage1": zero_stage1,
        "rules_fired_final": len(hits),
        "rules_zero_final": still_zero,
        "verified_via_real_cho_khoi": True,
        "rare_witnesses_verified": verified_witnesses,
        "nang_dist": dict(nang_dist),
        "rules_with_tru_suppression": tru_count,
        "top_10_most_frequent": [{"ma": ma, "hits": c} for ma, c in hits.most_common(10)],
        "bottom_10_rarest_fired": [{"ma": ma, "hits": c} for ma, c in hits.most_common()[-10:]],
    }


def main() -> None:
    res = {
        "thien_quan_36": audit_thien_quan_36(),
        "luat_van_han_54": audit_luat_van_han(),
    }
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tq = res["thien_quan_36"]
    lv = res["luat_van_han_54"]
    s34 = tq["sensitivity_34_cells_incl_mother_q"]
    s33 = tq["sensitivity_33_cells_strict_excl_mother_q"]
    print(f"THIEN_QUAN_36: n={tq['n_archetypes']} unnamed={tq['unnamed_cung_count']} full_perm={tq['full_3_outcome_permutation_hours']}/{tq['total_non_missing_hours']} p_iid={tq['p_all_non_missing_hours_are_full_perm_under_iid_uniform']:.3e}")
    print(f"  34-cell (incl 'mẹ?'): dist={s34['dist']} H={s34['entropy_bits']}/{s34['max_entropy_bits']} ({100*s34['entropy_ratio_to_uniform']:.3f}%) chi2={s34['chi2_df4']} p={s34['chi2_p_value_if_iid']}")
    print(f"  33-cell (strict)    : dist={s33['dist']} H={s33['entropy_bits']}/{s33['max_entropy_bits']} ({100*s33['entropy_ratio_to_uniform']:.3f}%) chi2={s33['chi2_df4']} p={s33['chi2_p_value_if_iid']}")
    print(f"LUAT_VAN_HAN : total={lv['total_rules']} s1={lv['rules_fired_stage1']}/54 final={lv['rules_fired_final']}/54 evals={lv['van_evaluations_total']} zero_final={lv['rules_zero_final']} verified_rare={len(lv['rare_witnesses_verified'])}")


if __name__ == "__main__":
    main()
