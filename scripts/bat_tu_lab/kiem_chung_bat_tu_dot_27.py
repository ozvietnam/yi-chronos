# -*- coding: utf-8 -*-
"""Đợt 131 — Chuyên khảo 27 (TN61–TN62):
- TN61: Kiểm định bác bỏ (Monte Carlo 20.000 hoán vị, Bonferroni m = 5) trên 353 dòng
  (283 dòng đơn chi) *Trích Thiên Tủy Xiển Vi* cho các tín hiệu "nặng ký" truyền miệng:
  (1) Thiên Khắc Địa Xung (cùng cực — Thất Sát/Thiên Tài khắc + Lục Xung) và đối chiếu trực tiếp
      với Lục Xung thuần (chỉ xung chi, không khắc can).
  (2) Phục Ngâm (trụ Đại Vận trùng hệt 1 trụ bản mệnh).
  (3) Tự Hình (Thìn/Ngọ/Dậu/Hợi lặp >= 2 giữa Đại Vận và bản mệnh).
  (4) Tương Hình / Tam Hình (Dần–Tỵ–Thân, Sửu–Tuất–Mùi, Tý–Mão).
  (5) Lục Hại (6 cặp hại nhau).
- TN62: Tỷ lệ nền chính xác trên TOÀN BỘ 518.400 bộ hợp lệ cho nhãn "phạm Thái Tuế /
  Xung / Hại / Hình / Phục Ngâm / Thiên Khắc Địa Xung" trong năm **Đinh Mùi 2027**
  (và kiểm chứng tính bất biến trên cả 60 Hoa Giáp).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import (
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
    STEM_POLARITY,
)
from engine.bat_tu.luu_nien import LUC_HAI, LUC_XUNG, TAM_HINH_GROUPS, TU_HINH, TUONG_HINH
from engine.bat_tu.nguyen_ly_do import doc_bo_do

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-27.json"

SEED = 20261231
MC_PERMS = 20_000
M_BONF = 5
_DINH_MUI = ("Đinh", "Mùi")


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _month_stem_idx(year_stem_idx: int, month_pos_from_dan: int) -> int:
    return ((year_stem_idx % 5) * 2 + 2 + month_pos_from_dan) % 10


def _hour_stem_idx(day_stem_idx: int, hour_branch_idx: int) -> int:
    return ((day_stem_idx % 5) * 2 + hour_branch_idx) % 10


def _is_stem_khac(s1: str, s2: str, *, same_polarity_only: bool) -> bool:
    e1, e2 = STEM_ELEMENT[s1], STEM_ELEMENT[s2]
    controls = (ELEMENT_CONTROLS[e1] == e2) or (ELEMENT_CONTROLS[e2] == e1)
    if not controls:
        return False
    return (STEM_POLARITY[s1] == STEM_POLARITY[s2]) if same_polarity_only else True


def _is_tkdx(p1: tuple[str, str], p2: tuple[str, str], *, same_polarity_only: bool = True) -> bool:
    return (frozenset((p1[1], p2[1])) in LUC_XUNG) and _is_stem_khac(p1[0], p2[0], same_polarity_only=same_polarity_only)


def _is_hinh_pair(v_br: str, n_br: str) -> bool:
    pair = frozenset((v_br, n_br))
    if pair in TUONG_HINH:
        return True
    return v_br != n_br and any(pair <= g for g in TAM_HINH_GROUPS)


def _mc_binary(flag: np.ndarray, tot: np.ndarray, rng: np.random.Generator, *, bonf_m: int = M_BONF) -> dict[str, Any]:
    n1 = int(flag.sum())
    n0 = int(len(flag) - n1)
    k1 = int(tot[flag == 1].sum())
    k0 = int(tot[flag == 0].sum())
    diff = (k1 / n1 - k0 / n0) if (n1 and n0) else 0.0
    _, fp = stats.fisher_exact([[k1, n1 - k1], [k0, n0 - k0]]) if (n1 and n0) else (1.0, 1.0)
    abs_d = abs(diff)
    mask1 = flag == 1
    tot_sum = int(tot.sum())
    hits = 0
    for _ in range(MC_PERMS):
        pt = rng.permutation(tot)
        s1 = int(pt[mask1].sum())
        d = (s1 / n1 - (tot_sum - s1) / n0) if (n1 and n0) else 0.0
        if abs(d) >= abs_d - 1e-12:
            hits += 1
    mc_p = (hits + 1) / (MC_PERMS + 1)
    return {
        "fav_1": k1, "n_1": n1, "pct_1": _pct(k1, n1),
        "fav_0": k0, "n_0": n0, "pct_0": _pct(k0, n0),
        "diff_pp": round(100.0 * diff, 2),
        "fisher_p_two_sided": round(float(fp), 6),
        "mc_p_two_sided": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * bonf_m), 6),
        "significant_bonf_005": bool(mc_p * bonf_m < 0.05),
    }


def _tn61_ttt_pillar_interactions() -> dict[str, Any]:
    recs: list[dict[str, Any]] = []
    for tru, moc, tot, _trich in doc_bo_do():
        parts = [p.strip().split() for p in tru.split("|")]
        natal_pillars = [(s, b) for s, b in parts]
        natal_br = [b for _, b in natal_pillars]
        van_full: list[tuple[str, str]] = []
        van_br: list[str] = []
        for tok in moc:
            toks = tok.split()
            if len(toks) == 2 and toks[0] in HEAVENLY_STEMS and toks[1] in EARTHLY_BRANCHES:
                van_full.append((toks[0], toks[1]))
                van_br.append(toks[1])
            elif len(toks) == 1 and toks[0] in EARTHLY_BRANCHES:
                van_br.append(toks[0])
        if not van_br:
            continue
        has_xung = any(frozenset((vb, nb)) in LUC_XUNG for vb in van_br for nb in natal_br)
        has_tkdx_strict = any(_is_tkdx(vp, np_p, same_polarity_only=True) for vp in van_full for np_p in natal_pillars)
        has_tkdx_broad = any(_is_tkdx(vp, np_p, same_polarity_only=False) for vp in van_full for np_p in natal_pillars)
        has_phuc_ngam = any(vp in natal_pillars for vp in van_full)
        has_tu_hinh = any((vb in TU_HINH and vb in natal_br) for vb in van_br)
        has_tuong_hinh = any(_is_hinh_pair(vb, nb) for vb in van_br for nb in natal_br)
        has_hai = any(frozenset((vb, nb)) in LUC_HAI for vb in van_br for nb in natal_br)
        recs.append({
            "nv": len(van_br),
            "n_full": len(van_full),
            "tot": int(tot),
            "xung": has_xung,
            "tkdx_strict": has_tkdx_strict,
            "tkdx_broad": has_tkdx_broad,
            "phuc_ngam": has_phuc_ngam,
            "tu_hinh": has_tu_hinh,
            "tuong_hinh": has_tuong_hinh,
            "hai": has_hai,
        })

    def _run_scope(sub: list[dict[str, Any]], label: str) -> dict[str, Any]:
        rng = np.random.default_rng(SEED)
        tot = np.array([r["tot"] for r in sub], dtype=np.int32)
        sub_full = [r for r in sub if r["n_full"] > 0]
        tot_full = np.array([r["tot"] for r in sub_full], dtype=np.int32)

        tests = {
            "tkdx_strict_full_pillars": _mc_binary(np.array([int(r["tkdx_strict"]) for r in sub_full]), tot_full, rng),
            "phuc_ngam_full_pillars": _mc_binary(np.array([int(r["phuc_ngam"]) for r in sub_full]), tot_full, rng),
            "tu_hinh_branch_rows": _mc_binary(np.array([int(r["tu_hinh"]) for r in sub]), tot, rng),
            "tuong_tam_hinh_branch_rows": _mc_binary(np.array([int(r["tuong_hinh"]) for r in sub]), tot, rng),
            "luc_hai_branch_rows": _mc_binary(np.array([int(r["hai"]) for r in sub]), tot, rng),
        }

        # Đối chiếu trực tiếp trong nhóm có Địa chi xung (TKĐX có tệ hơn xung chi thuần không?)
        x_full = [r for r in sub_full if r["xung"]]
        a_tk = [r["tot"] for r in x_full if r["tkdx_strict"]]
        b_bo = [r["tot"] for r in x_full if not r["tkdx_strict"]]
        fp_s = float(stats.fisher_exact([[sum(a_tk), len(a_tk) - sum(a_tk)], [sum(b_bo), len(b_bo) - sum(b_bo)]])[1]) if (a_tk and b_bo) else 1.0
        a_tb = [r["tot"] for r in x_full if r["tkdx_broad"]]
        b_bb = [r["tot"] for r in x_full if not r["tkdx_broad"]]
        fp_b = float(stats.fisher_exact([[sum(a_tb), len(a_tb) - sum(a_tb)], [sum(b_bb), len(b_bb) - sum(b_bb)]])[1]) if (a_tb and b_bb) else 1.0

        return {
            "scope": label,
            "n_branch_rows": len(sub),
            "n_full_pillar_rows": len(sub_full),
            "primary_tests_bonf_m5": tests,
            "tkdx_vs_branch_only_clash_strict": {
                "tkdx_fav": sum(a_tk), "tkdx_n": len(a_tk), "tkdx_pct": _pct(sum(a_tk), len(a_tk)),
                "branch_only_fav": sum(b_bo), "branch_only_n": len(b_bo), "branch_only_pct": _pct(sum(b_bo), len(b_bo)),
                "diff_pp": round(100.0 * (sum(a_tk) / len(a_tk) - sum(b_bo) / len(b_bo)), 2) if (a_tk and b_bo) else 0.0,
                "fisher_p_two_sided": round(fp_s, 6),
            },
            "tkdx_vs_branch_only_clash_broad": {
                "tkdx_fav": sum(a_tb), "tkdx_n": len(a_tb), "tkdx_pct": _pct(sum(a_tb), len(a_tb)),
                "branch_only_fav": sum(b_bb), "branch_only_n": len(b_bb), "branch_only_pct": _pct(sum(b_bb), len(b_bb)),
                "diff_pp": round(100.0 * (sum(a_tb) / len(a_tb) - sum(b_bb) / len(b_bb)), 2) if (a_tb and b_bb) else 0.0,
                "fisher_p_two_sided": round(fp_b, 6),
            },
        }

    single = [r for r in recs if r["nv"] == 1]
    return {
        "all_branch_rows": _run_scope(recs, "all_353_branch_rows"),
        "single_decade_rows": _run_scope(single, "single_decade_283_rows"),
    }


def _dinh_mui_metrics_for_year_pillar(target: tuple[str, str], ym_pairs: Counter, dh_pairs: Counter) -> dict[str, Any]:
    ts, tb = target
    total = 518400
    xung_br = next(iter(next(p - {tb} for p in LUC_XUNG if tb in p)))
    hai_br = next(iter(next(p - {tb} for p in LUC_HAI if tb in p)))
    hinh_brs = set()
    for grp in TAM_HINH_GROUPS:
        if tb in grp:
            hinh_brs |= (grp - {tb})
    for pr in TUONG_HINH:
        if tb in pr:
            hinh_brs |= (pr - {tb})
    thai_tue_4 = {tb, xung_br, hai_br} | hinh_brs

    # Tiền mã hóa từng cặp (2 trụ) thành bitmask sự kiện
    def _pair_mask(p1: tuple[str, str], p2: tuple[str, str]) -> int:
        m = 0
        for pp in (p1, p2):
            if pp == target:
                m |= 1  # phục ngâm
            if pp[1] == tb:
                m |= 2  # trực
            if pp[1] == xung_br:
                m |= 4  # xung
            if pp[1] == hai_br:
                m |= 8  # hại
            if pp[1] in hinh_brs:
                m |= 16  # hình
            if pp[1] in thai_tue_4:
                m |= 32  # phạm bất kỳ (trực/xung/hại/hình)
            if _is_tkdx(pp, target, same_polarity_only=True):
                m |= 64  # TKĐX cùng cực
            if _is_tkdx(pp, target, same_polarity_only=False):
                m |= 128  # TKĐX rộng
        return m

    ym_m: Counter[int] = Counter()
    dh_m: Counter[int] = Counter()
    for (p0, p1), c in ym_pairs.items():
        ym_m[_pair_mask(p0, p1)] += c
    for (p2, p3), c in dh_pairs.items():
        dh_m[_pair_mask(p2, p3)] += c

    counts = Counter()
    for m1, c1 in ym_m.items():
        for m2, c2 in dh_m.items():
            mm = m1 | m2
            w = c1 * c2
            for bit, key in (
                (1, "phuc_ngam"), (2, "truc"), (4, "xung"), (8, "hai"),
                (16, "hinh"), (32, "thai_tue_any4"), (64, "tkdx_strict"), (128, "tkdx_broad"),
            ):
                if mm & bit:
                    counts[key] += w
            if mm & (4 | 8):
                counts["xung_or_hai"] += w

    return {
        "target": f"{ts} {tb}",
        "xung_branch": xung_br,
        "hai_branch": hai_br,
        "hinh_branches": sorted(hinh_brs),
        "union_branches": sorted(thai_tue_4),
        "year_pillar_only_pct": {
            "truc_only": round(100.0 / 12, 2),
            "xung_only": round(100.0 / 12, 2),
            "hai_only": round(100.0 / 12, 2),
            "thai_tue_union": round(100.0 * len(thai_tue_4) / 12, 2),
        },
        "any_of_4_pillars_518400": {
            k: {"charts": counts[k], "pct": _pct(counts[k], total)}
            for k in (
                "phuc_ngam", "truc", "xung", "hai", "hinh",
                "xung_or_hai", "thai_tue_any4", "tkdx_strict", "tkdx_broad",
            )
        },
    }


def _tn62_dinh_mui_2027_and_60_invariance() -> dict[str, Any]:
    ym_pairs: Counter[tuple[tuple[str, str], tuple[str, str]]] = Counter()
    dh_pairs: Counter[tuple[tuple[str, str], tuple[str, str]]] = Counter()
    for y in range(60):
        yp = (HEAVENLY_STEMS[y % 10], EARTHLY_BRANCHES[y % 12])
        for m_pos in range(12):
            mp = (HEAVENLY_STEMS[_month_stem_idx(y % 10, m_pos)], EARTHLY_BRANCHES[(2 + m_pos) % 12])
            ym_pairs[(yp, mp)] += 1
    for d in range(60):
        dp = (HEAVENLY_STEMS[d % 10], EARTHLY_BRANCHES[d % 12])
        for h_idx in range(12):
            hp = (HEAVENLY_STEMS[_hour_stem_idx(d % 10, h_idx)], EARTHLY_BRANCHES[h_idx])
            dh_pairs[(dp, hp)] += 1

    dm_2027 = _dinh_mui_metrics_for_year_pillar(_DINH_MUI, ym_pairs, dh_pairs)

    # Đối chiếu 60 Hoa Giáp để kiểm tính bất biến của Phục Ngâm / TKĐX / Phạm Thái Tuế
    pn_vals = []
    tk_strict_vals = []
    tk_broad_vals = []
    tt_vals = []
    for i in range(60):
        res = _dinh_mui_metrics_for_year_pillar((HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]), ym_pairs, dh_pairs)
        a = res["any_of_4_pillars_518400"]
        pn_vals.append(a["phuc_ngam"]["pct"])
        tk_strict_vals.append(a["tkdx_strict"]["pct"])
        tk_broad_vals.append(a["tkdx_broad"]["pct"])
        tt_vals.append(a["thai_tue_any4"]["pct"])

    return {
        "dinh_mui_2027": dm_2027,
        "invariance_60_hoa_giap": {
            "phuc_ngam_pct_min_max": [min(pn_vals), max(pn_vals)],
            "tkdx_strict_pct_min_max": [min(tk_strict_vals), max(tk_strict_vals)],
            "tkdx_broad_pct_min_max": [min(tk_broad_vals), max(tk_broad_vals)],
            "thai_tue_any4_pct_unique": sorted(set(tt_vals)),
        },
        "expected_closed_form": {
            "one_branch_any4_pct": round(100.0 * (1.0 - (11.0 / 12.0) ** 4), 2),
            "two_branches_any4_pct": round(100.0 * (1.0 - (10.0 / 12.0) ** 4), 2),
            "four_branches_any4_pct": round(100.0 * (1.0 - (8.0 / 12.0) ** 4), 2),
            "three_branches_any4_pct": round(100.0 * (1.0 - (9.0 / 12.0) ** 4), 2),
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    out: dict[str, Any] = {
        "dot": 27,
        "scope": "Kiểm định Thiên Khắc Địa Xung / Phục Ngâm / Tam Hình / Tự Hình / Lục Hại trên 353 dòng (283 đơn chi) Trích Thiên Tủy & tỷ lệ nền chính xác năm Đinh Mùi 2027 trên 518.400 bộ",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "bonferroni_m": M_BONF,
        "alpha_bonf": round(0.05 / M_BONF, 4),
        "tn61_ttt_pillar_interactions": _tn61_ttt_pillar_interactions(),
        "tn62_dinh_mui_2027_base_rates": _tn62_dinh_mui_2027_and_60_invariance(),
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    dm = r["tn62_dinh_mui_2027_base_rates"]["dinh_mui_2027"]["any_of_4_pillars_518400"]
    print(
        f"OK dot 27: DM2027 xung={dm['xung']['pct']}% xung_or_hai={dm['xung_or_hai']['pct']}% "
        f"thai_tue_any4={dm['thai_tue_any4']['pct']}% phuc_ngam={dm['phuc_ngam']['pct']}% "
        f"tkdx_strict={dm['tkdx_strict']['pct']}%"
    )
