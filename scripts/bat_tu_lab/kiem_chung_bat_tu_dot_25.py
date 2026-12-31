# -*- coding: utf-8 -*-
"""Đợt 128 — Chuyên khảo 25 (TN56–TN58):
Kiểm định bác bỏ thực nghiệm trên 386 lời bình vận (219 lá) của *Trích Thiên Tủy Xiển Vi*
(`engine/bat_tu/van_trich_thien_tuy.json`) cho 3 giả thuyết mở từ Chuyên khảo 21, 23, 24:
- TN56: *Tuần Không Vong* (Ch. 23: tỷ lệ nền 42,13% toàn lá, 16,67% từng trụ) — kiểm tra
  lệch chọn mẫu trên 219 lá sách cổ và kiểm định Monte Carlo 20.000 hoán vị trên nhãn vận.
- TN57: *Lục Xung/Hợp/Hại, Tam Hợp/Hội, Tự Hình, Ngũ Hợp & Thuần Dương/Âm* (Ch. 24) —
  kiểm tra lệch chọn mẫu trên 219 lá sách cổ và kiểm định Monte Carlo 20.000 hoán vị
  (kể cả Đại Vận bổ sung đủ bộ Tam Hợp/Tam Hội hoặc Xung/Hợp bản mệnh).
- TN58: *Vòng Trường Sinh 12 cung* (Ch. 21) — đối chiếu khả năng dự báo vận trên Đại Vận
  có Địa chi giữa: (A) chuẩn cổ điển (Âm nghịch, Hỏa–Thổ), (B) đồng hành thuận cả Âm Can,
  (C) Thủy–Thổ cho Mậu/Kỷ, và (D) điểm trợ lực *Tàng Can 30°* trực tiếp.

Mọi kiểm định giả thuyết chính (m = 16) đều hiệu chỉnh Bonferroni (alpha_Bonf = 0,05 / 16).
Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import (
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
    STEM_POLARITY,
)
from engine.bat_tu.do_vuong import CAC_TRU, LUC_HOP, LUC_XUNG, TAM_HOI, TAM_HOP, TANG_CAN_DO
from engine.bat_tu.nguyen_ly_do import doc_bo_do
from engine.bat_tu.than_sat import khong_vong_cua_ngay
from engine.bat_tu.truong_sinh import PHASE_STRENGTH, TRUONG_SINH_PHASES, phase_of_branch

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-25.json"

SEED = 20261231
MC_PERMS = 20_000
M_BONF = 16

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

# Tỷ lệ nền chính xác trên 518.400 bộ hợp lệ từ Chuyên khảo 23 & 24.
_BASE_RATES_219 = {
    "kv_any_year_month_hour": 218400 / 518400,
    "kv_per_pillar": 86400 / 518400,
    "luc_xung_any": 209100 / 518400,
    "luc_hop_any": 209100 / 518400,
    "luc_hai_any": 209100 / 518400,
    "tam_hop_full3": 25200 / 518400,
    "tam_hoi_full3": 25200 / 518400,
    "tu_hinh": 76200 / 518400,
    "no_xung_and_no_hai": 184800 / 518400,
    "ngu_hop_any": 239976 / 518400,
    "thuan_cuc_combined": 64800 / 518400,
}

# Đồng hành thuận theo ngũ hành (cả Âm Can cũng đi thuận từ khởi Trường Sinh của Dương Can cùng hành).
_ALL_FWD_START = {
    "Giáp": "Hợi", "Ất": "Hợi",
    "Bính": "Dần", "Đinh": "Dần",
    "Mậu": "Dần", "Kỷ": "Dần",
    "Canh": "Tỵ", "Tân": "Tỵ",
    "Nhâm": "Thân", "Quý": "Thân",
}
_THUY_THO_START = {"Mậu": "Thân", "Kỷ": "Mão"}
_PAIRS_4 = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _extract_van_branches(moc: list[str]) -> list[str]:
    out: list[str] = []
    for tok in moc:
        for ch in tok.split():
            if ch in EARTHLY_BRANCHES:
                out.append(ch)
    return out


def _phase_custom(stem: str, branch: str, start_branch: str, *, force_forward: bool = False) -> str:
    start_idx = EARTHLY_BRANCHES.index(start_branch)
    target_idx = EARTHLY_BRANCHES.index(branch)
    if force_forward or STEM_POLARITY[stem] == "dương":
        idx = (target_idx - start_idx) % 12
    else:
        idx = (start_idx - target_idx) % 12
    return TRUONG_SINH_PHASES[idx]


def _tang_can_support_score(dm_stem: str, branch: str) -> float:
    dm_el = STEM_ELEMENT[dm_stem]
    score = 0.0
    for hidden_stem, deg in TANG_CAN_DO[branch]:
        h_el = STEM_ELEMENT[hidden_stem]
        if h_el == dm_el or ELEMENT_GENERATES[h_el] == dm_el:
            score += deg
        elif (
            ELEMENT_CONTROLS[h_el] == dm_el
            or ELEMENT_CONTROLS[dm_el] == h_el
            or ELEMENT_GENERATES[dm_el] == h_el
        ):
            score -= deg
    return score


def _binom_bias_entry(label: str, k: int, n: int, p0: float) -> dict[str, Any]:
    res = stats.binomtest(k, n, p0, alternative="two-sided")
    return {
        "feature": label,
        "count": k,
        "n": n,
        "sample_pct": _pct(k, n),
        "population_pct": round(100.0 * p0, 2),
        "diff_pp": round(100.0 * (k / n - p0), 2),
        "binom_p_two_sided": round(float(res.pvalue), 6),
    }


def _mc_binary_test(
    flag: np.ndarray,
    tot: np.ndarray,
    chart_ids: np.ndarray,
    rng: np.random.Generator,
    *,
    is_chart_level: bool,
) -> dict[str, Any]:
    """Kiểm định chênh lệch tỷ lệ vận tốt (flag=1 trừ flag=0) bằng 20.000 hoán vị 2 phía."""
    n1 = int(flag.sum())
    n0 = int(len(flag) - n1)
    k1 = int(tot[flag == 1].sum())
    k0 = int(tot[flag == 0].sum())
    obs_diff = (k1 / n1 - k0 / n0) if (n1 > 0 and n0 > 0) else 0.0
    _, fisher_p = stats.fisher_exact([[k1, n1 - k1], [k0, n0 - k0]]) if (n1 and n0) else (1.0, 1.0)

    abs_obs = abs(obs_diff)
    hits = 0
    if is_chart_level:
        n_charts = int(chart_ids.max()) + 1
        c_flag = np.zeros(n_charts, dtype=np.int32)
        c_flag[chart_ids[flag == 1]] = 1
        for _ in range(MC_PERMS):
            pf = rng.permutation(c_flag)[chart_ids]
            s1 = int(tot[pf == 1].sum())
            c1 = int(pf.sum())
            s0 = int(tot.sum()) - s1
            c0 = len(tot) - c1
            d = (s1 / c1 - s0 / c0) if (c1 and c0) else 0.0
            if abs(d) >= abs_obs - 1e-12:
                hits += 1
    else:
        tot_sum = int(tot.sum())
        n_all = len(tot)
        mask1 = flag == 1
        for _ in range(MC_PERMS):
            pt = rng.permutation(tot)
            s1 = int(pt[mask1].sum())
            s0 = tot_sum - s1
            d = (s1 / n1 - s0 / n0) if (n1 and n0) else 0.0
            if abs(d) >= abs_obs - 1e-12:
                hits += 1

    mc_p = (hits + 1) / (MC_PERMS + 1)
    return {
        "n_flag_1": n1,
        "tot_flag_1": k1,
        "pct_flag_1": _pct(k1, n1),
        "n_flag_0": n0,
        "tot_flag_0": k0,
        "pct_flag_0": _pct(k0, n0),
        "diff_pp": round(100.0 * obs_diff, 2),
        "fisher_p_two_sided": round(float(fisher_p), 6),
        "mc_p_two_sided": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * M_BONF), 6),
        "perm_mode": "chart_level" if is_chart_level else "row_level",
        "significant_bonf_005": bool(mc_p * M_BONF < 0.05),
    }


def _mc_corr_test(x: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    """Kiểm định tương quan Pearson/point-biserial bằng 20.000 hoán vị 2 phía."""
    x_c = x - x.mean()
    y_c = y - y.mean()
    denom = float(np.sqrt((x_c ** 2).sum() * (y_c ** 2).sum()))
    r_obs = float((x_c * y_c).sum() / denom) if denom > 0 else 0.0
    hits = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_c)
        r_p = float((x_c * yp).sum() / denom) if denom > 0 else 0.0
        if abs(r_p) >= abs(r_obs) - 1e-12:
            hits += 1
    mc_p = (hits + 1) / (MC_PERMS + 1)

    # Độ chính xác dấu (loại điểm == 0 vì trung tính)
    nz = x != 0
    pred_ok = int(((x[nz] > 0) == (y[nz] == 1)).sum())
    n_nz = int(nz.sum())
    return {
        "n_rows": int(len(x)),
        "pearson_r": round(r_obs, 4),
        "r_squared_pct": round(100.0 * r_obs * r_obs, 2),
        "sign_correct": pred_ok,
        "sign_n_nonzero": n_nz,
        "sign_acc_pct": _pct(pred_ok, n_nz),
        "mc_p_two_sided": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * M_BONF), 6),
        "significant_bonf_005": bool(mc_p * M_BONF < 0.05),
    }


def _mcnemar_exact(ok_a: np.ndarray, ok_b: np.ndarray) -> dict[str, Any]:
    a_only = int((ok_a & ~ok_b).sum())
    b_only = int((~ok_a & ok_b).sum())
    disc = a_only + b_only
    p = float(stats.binomtest(a_only, disc, 0.5, alternative="two-sided").pvalue) if disc > 0 else 1.0
    return {
        "a_only_correct": a_only,
        "b_only_correct": b_only,
        "discordant_n": disc,
        "mcnemar_p_two_sided": round(p, 6),
    }


def _build_records() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    raw = doc_bo_do()
    chart_cache: dict[str, dict[str, Any]] = {}
    records: list[dict[str, Any]] = []
    for tru, moc, tot, trich in raw:
        if tru not in chart_cache:
            p = _pillars_from_str(tru)
            dm_stem = p["day"]["stem"]
            dm_branch = p["day"]["branch"]
            kv = set(khong_vong_cua_ngay(dm_stem, dm_branch))
            stems = tuple(p[k]["stem"] for k in CAC_TRU)
            branches = tuple(p[k]["branch"] for k in CAC_TRU)
            bset = set(branches)
            pols = {STEM_POLARITY[s] for s in stems}
            c_br = Counter(branches)
            has_xung = any(frozenset((branches[i], branches[j])) in LUC_XUNG for i, j in _PAIRS_4)
            has_hop = any(frozenset((branches[i], branches[j])) in _LUC_HOP_SETS for i, j in _PAIRS_4)
            has_hai = any(frozenset((branches[i], branches[j])) in _LUC_HAI for i, j in _PAIRS_4)
            has_tam_hop = any(s.issubset(bset) for s in _TAM_HOP_SETS)
            has_tam_hoi = any(s.issubset(bset) for s in _TAM_HOI_SETS)
            has_tu_hinh = any(c_br[b] >= 2 for b in _TU_HINH)
            has_ngu_hop = any(frozenset((stems[i], stems[j])) in _NGU_HOP for i, j in _PAIRS_4)
            chart_cache[tru] = {
                "dm_stem": dm_stem,
                "dm_polarity": STEM_POLARITY[dm_stem],
                "kv": kv,
                "branches": branches,
                "bset": bset,
                "kv_year": p["year"]["branch"] in kv,
                "kv_month": p["month"]["branch"] in kv,
                "kv_hour": p["hour"]["branch"] in kv,
                "kv_any": any(p[k]["branch"] in kv for k in ("year", "month", "hour")),
                "kv_month_or_hour": (p["month"]["branch"] in kv) or (p["hour"]["branch"] in kv),
                "has_xung": has_xung,
                "has_hop": has_hop,
                "has_hai": has_hai,
                "clean_no_xung_hai": (not has_xung and not has_hai),
                "has_tam_hop": has_tam_hop,
                "has_tam_hoi": has_tam_hoi,
                "has_tu_hinh": has_tu_hinh,
                "has_ngu_hop": has_ngu_hop,
                "is_thuan_cuc": len(pols) == 1,
            }
        ci = chart_cache[tru]
        van_br = _extract_van_branches(moc)
        dm = ci["dm_stem"]
        bset = ci["bset"]
        van_hits_kv = any(b in ci["kv"] for b in van_br)
        van_completes_th = (not ci["has_tam_hop"]) and any(
            s.issubset(bset | {b}) for b in van_br for s in _TAM_HOP_SETS
        )
        van_completes_thoi = (not ci["has_tam_hoi"]) and any(
            s.issubset(bset | {b}) for b in van_br for s in _TAM_HOI_SETS
        )
        van_xung_natal = any(
            frozenset((vb, nb)) in LUC_XUNG for vb in van_br for nb in ci["branches"]
        )
        van_hop_natal = any(
            frozenset((vb, nb)) in _LUC_HOP_SETS for vb in van_br for nb in ci["branches"]
        )
        rec: dict[str, Any] = {
            "tru": tru,
            "tot": int(tot),
            "dm_stem": dm,
            "dm_polarity": ci["dm_polarity"],
            "n_van_branches": len(van_br),
            "van_hits_kv": van_hits_kv,
            "van_completes_tam_hop": van_completes_th,
            "van_completes_tam_hoi": van_completes_thoi,
            "van_xung_natal": van_xung_natal,
            "van_hop_natal": van_hop_natal,
            "van_hai_natal": any(
                frozenset((vb, nb)) in _LUC_HAI for vb in van_br for nb in ci["branches"]
            ),
            "van_xung_pillars": {
                k: any(frozenset((vb, ci["branches"][idx])) in LUC_XUNG for vb in van_br)
                for idx, k in enumerate(CAC_TRU)
            },
            "has_chong_char": ("冲" in trich),
            "has_death_word": any(w in trich for w in ("亡", "死", "卒", "不禄")),
        }
        if van_br:
            rec["score_canon"] = sum(PHASE_STRENGTH[phase_of_branch(dm, b)] for b in van_br) / len(van_br)
            rec["score_all_fwd"] = sum(
                PHASE_STRENGTH[_phase_custom(dm, b, _ALL_FWD_START[dm], force_forward=True)]
                for b in van_br
            ) / len(van_br)
            rec["score_thuy_tho"] = sum(
                PHASE_STRENGTH[_phase_custom(dm, b, _THUY_THO_START[dm])] if dm in _THUY_THO_START
                else PHASE_STRENGTH[phase_of_branch(dm, b)]
                for b in van_br
            ) / len(van_br)
            rec["score_tang_can"] = sum(_tang_can_support_score(dm, b) for b in van_br) / len(van_br)
        records.append(rec)
    return records, chart_cache


def _xung_sensitivity(br_recs: list[dict[str, Any]]) -> dict[str, Any]:
    """Kiểm tra biến nhiễu hậu nghiệm cho tín hiệu `van_xung_natal` (không tính vào `m = 16`)."""
    def _pair_cmp(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
        a = [r["tot"] for r in sub if r[key]]
        b = [r["tot"] for r in sub if not r[key]]
        p = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
        return {
            "n_1": len(a), "tot_1": sum(a), "pct_1": _pct(sum(a), len(a)),
            "n_0": len(b), "tot_0": sum(b), "pct_0": _pct(sum(b), len(b)),
            "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
            "fisher_p_two_sided": round(p, 6),
        }

    def _within_chart(sub: list[dict[str, Any]]) -> dict[str, Any]:
        by_c: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in sub:
            by_c[r["tru"]].append(r)
        diffs: list[float] = []
        neg = pos = tie = 0
        for rs in by_c.values():
            a = [r["tot"] for r in rs if r["van_xung_natal"]]
            b = [r["tot"] for r in rs if not r["van_xung_natal"]]
            if a and b:
                d = sum(a) / len(a) - sum(b) / len(b)
                diffs.append(d)
                if d < 0:
                    neg += 1
                elif d > 0:
                    pos += 1
                else:
                    tie += 1
        disc = neg + pos
        p = float(stats.binomtest(neg, disc, 0.5, alternative="two-sided").pvalue) if disc else 1.0
        return {
            "n_mixed_charts": len(diffs),
            "mean_diff_pp": round(100.0 * float(np.mean(diffs)), 2) if diffs else 0.0,
            "neg": neg, "pos": pos, "tie": tie,
            "sign_p_two_sided": round(p, 6),
        }

    n1 = [r for r in br_recs if r["n_van_branches"] == 1]
    n2 = [r for r in br_recs if r["n_van_branches"] == 2]
    n3 = [r for r in br_recs if r["n_van_branches"] >= 3]
    pillar_breakdown = {}
    for p_name in CAC_TRU:
        a = [r["tot"] for r in br_recs if r["van_xung_pillars"][p_name]]
        b = [r["tot"] for r in br_recs if not r["van_xung_pillars"][p_name]]
        pv = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
        pillar_breakdown[p_name] = {
            "n_1": len(a), "pct_1": _pct(sum(a), len(a)),
            "n_0": len(b), "pct_0": _pct(sum(b), len(b)),
            "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
            "fisher_p_two_sided": round(pv, 6),
        }
    return {
        "n_van_1_xung": _pair_cmp(n1, "van_xung_natal"),
        "n_van_1_hop": _pair_cmp(n1, "van_hop_natal"),
        "n_van_1_hai": _pair_cmp(n1, "van_hai_natal"),
        "n_van_2_xung": _pair_cmp(n2, "van_xung_natal"),
        "n_van_3_count": len(n3),
        "n_van_3_favorable": sum(r["tot"] for r in n3),
        "n_van_1_no_chong_char": _pair_cmp([r for r in n1 if not r["has_chong_char"]], "van_xung_natal"),
        "n_van_1_no_death_word": _pair_cmp([r for r in n1 if not r["has_death_word"]], "van_xung_natal"),
        "mentions_chong_in_xung": sum(1 for r in br_recs if r["van_xung_natal"] and r["has_chong_char"]),
        "mentions_chong_in_no_xung": sum(1 for r in br_recs if not r["van_xung_natal"] and r["has_chong_char"]),
        "within_chart_all": _within_chart(br_recs),
        "within_chart_n_van_1": _within_chart(n1),
        "pillar_breakdown_all": pillar_breakdown,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    records, chart_cache = _build_records()
    charts_sorted = sorted(chart_cache.keys())
    c_map = {t: i for i, t in enumerate(charts_sorted)}
    n_charts = len(charts_sorted)
    n_rows = len(records)
    chart_ids = np.array([c_map[r["tru"]] for r in records], dtype=np.int32)
    tot = np.array([r["tot"] for r in records], dtype=np.int32)
    rng = np.random.default_rng(SEED)

    # ── TN56: Tuần Không Vong ──
    c_list = [chart_cache[t] for t in charts_sorted]
    kv_bias = [
        _binom_bias_entry("kv_any_year_month_hour", sum(c["kv_any"] for c in c_list), n_charts, _BASE_RATES_219["kv_any_year_month_hour"]),
        _binom_bias_entry("kv_year", sum(c["kv_year"] for c in c_list), n_charts, _BASE_RATES_219["kv_per_pillar"]),
        _binom_bias_entry("kv_month", sum(c["kv_month"] for c in c_list), n_charts, _BASE_RATES_219["kv_per_pillar"]),
        _binom_bias_entry("kv_hour", sum(c["kv_hour"] for c in c_list), n_charts, _BASE_RATES_219["kv_per_pillar"]),
    ]
    kv_tests = {
        "natal_any_kv": _mc_binary_test(
            np.array([int(chart_cache[r["tru"]]["kv_any"]) for r in records]), tot, chart_ids, rng, is_chart_level=True
        ),
        "natal_month_or_hour_kv": _mc_binary_test(
            np.array([int(chart_cache[r["tru"]]["kv_month_or_hour"]) for r in records]), tot, chart_ids, rng, is_chart_level=True
        ),
        "van_hits_kv_branch_rows": _mc_binary_test(
            np.array([int(r["van_hits_kv"]) for r in records if r["n_van_branches"] > 0]),
            np.array([r["tot"] for r in records if r["n_van_branches"] > 0], dtype=np.int32),
            np.array([c_map[r["tru"]] for r in records if r["n_van_branches"] > 0], dtype=np.int32),
            rng,
            is_chart_level=False,
        ),
    }

    # ── TN57: Xung–Hợp–Hại, Tam Hợp/Hội, Tự Hình, Ngũ Hợp & Thuần Dương/Âm ──
    rel_bias = [
        _binom_bias_entry("luc_xung_any", sum(c["has_xung"] for c in c_list), n_charts, _BASE_RATES_219["luc_xung_any"]),
        _binom_bias_entry("luc_hop_any", sum(c["has_hop"] for c in c_list), n_charts, _BASE_RATES_219["luc_hop_any"]),
        _binom_bias_entry("luc_hai_any", sum(c["has_hai"] for c in c_list), n_charts, _BASE_RATES_219["luc_hai_any"]),
        _binom_bias_entry("no_xung_and_no_hai", sum(c["clean_no_xung_hai"] for c in c_list), n_charts, _BASE_RATES_219["no_xung_and_no_hai"]),
        _binom_bias_entry("tam_hop_full3", sum(c["has_tam_hop"] for c in c_list), n_charts, _BASE_RATES_219["tam_hop_full3"]),
        _binom_bias_entry("tam_hoi_full3", sum(c["has_tam_hoi"] for c in c_list), n_charts, _BASE_RATES_219["tam_hoi_full3"]),
        _binom_bias_entry("tu_hinh", sum(c["has_tu_hinh"] for c in c_list), n_charts, _BASE_RATES_219["tu_hinh"]),
        _binom_bias_entry("ngu_hop_any", sum(c["has_ngu_hop"] for c in c_list), n_charts, _BASE_RATES_219["ngu_hop_any"]),
        _binom_bias_entry("thuan_cuc_combined", sum(c["is_thuan_cuc"] for c in c_list), n_charts, _BASE_RATES_219["thuan_cuc_combined"]),
    ]
    br_recs = [r for r in records if r["n_van_branches"] > 0]
    br_tot = np.array([r["tot"] for r in br_recs], dtype=np.int32)
    br_cids = np.array([c_map[r["tru"]] for r in br_recs], dtype=np.int32)
    rel_tests = {
        "natal_tam_hop_full3": _mc_binary_test(
            np.array([int(chart_cache[r["tru"]]["has_tam_hop"]) for r in records]), tot, chart_ids, rng, is_chart_level=True
        ),
        "natal_tam_hoi_full3": _mc_binary_test(
            np.array([int(chart_cache[r["tru"]]["has_tam_hoi"]) for r in records]), tot, chart_ids, rng, is_chart_level=True
        ),
        "natal_clean_no_xung_hai": _mc_binary_test(
            np.array([int(chart_cache[r["tru"]]["clean_no_xung_hai"]) for r in records]), tot, chart_ids, rng, is_chart_level=True
        ),
        "natal_thuan_cuc": _mc_binary_test(
            np.array([int(chart_cache[r["tru"]]["is_thuan_cuc"]) for r in records]), tot, chart_ids, rng, is_chart_level=True
        ),
        "van_completes_tam_hop": _mc_binary_test(
            np.array([int(r["van_completes_tam_hop"]) for r in br_recs]), br_tot, br_cids, rng, is_chart_level=False
        ),
        "van_completes_tam_hoi": _mc_binary_test(
            np.array([int(r["van_completes_tam_hoi"]) for r in br_recs]), br_tot, br_cids, rng, is_chart_level=False
        ),
        "van_xung_natal": _mc_binary_test(
            np.array([int(r["van_xung_natal"]) for r in br_recs]), br_tot, br_cids, rng, is_chart_level=False
        ),
        "van_hop_natal": _mc_binary_test(
            np.array([int(r["van_hop_natal"]) for r in br_recs]), br_tot, br_cids, rng, is_chart_level=False
        ),
    }

    # ── TN58: Vòng Trường Sinh 12 cung (chuẩn cổ điển vs đồng hành thuận vs Thủy–Thổ vs Tàng Can 30°) ──
    s_canon = np.array([r["score_canon"] for r in br_recs], dtype=np.float64)
    s_fwd = np.array([r["score_all_fwd"] for r in br_recs], dtype=np.float64)
    s_tc = np.array([r["score_tang_can"] for r in br_recs], dtype=np.float64)
    yin_mask = np.array([r["dm_polarity"] == "âm" for r in br_recs], dtype=bool)
    yang_mask = ~yin_mask
    tho_mask = np.array([r["dm_stem"] in ("Mậu", "Kỷ") for r in br_recs], dtype=bool)
    s_tho_alt = np.array([r["score_thuy_tho"] for r in br_recs], dtype=np.float64)

    yin_canon_ok = (s_canon[yin_mask] > 0) == (br_tot[yin_mask] == 1)
    yin_fwd_ok = (s_fwd[yin_mask] > 0) == (br_tot[yin_mask] == 1)
    tho_canon_ok = (s_canon[tho_mask] > 0) == (br_tot[tho_mask] == 1)
    tho_alt_ok = (s_tho_alt[tho_mask] > 0) == (br_tot[tho_mask] == 1)
    # Chỉ so cặp khác dấu 0 cho McNemar
    yin_nz = (s_canon[yin_mask] != 0) & (s_fwd[yin_mask] != 0)
    tho_nz = (s_canon[tho_mask] != 0) & (s_tho_alt[tho_mask] != 0)

    ts_tests = {
        "all_branch_rows_canon": _mc_corr_test(s_canon, br_tot, rng),
        "all_branch_rows_all_fwd": _mc_corr_test(s_fwd, br_tot, rng),
        "all_branch_rows_tang_can": _mc_corr_test(s_tc, br_tot, rng),
        "yin_rows_canon": _mc_corr_test(s_canon[yin_mask], br_tot[yin_mask], rng),
        "yin_rows_all_fwd": _mc_corr_test(s_fwd[yin_mask], br_tot[yin_mask], rng),
        "yin_canon_vs_fwd_mcnemar_nonzero": _mcnemar_exact(yin_canon_ok[yin_nz], yin_fwd_ok[yin_nz]),
        "yang_rows_canon_desc": _mc_corr_test(s_canon[yang_mask], br_tot[yang_mask], rng),
        "tho_hoa_tho_desc": _mc_corr_test(s_canon[tho_mask], br_tot[tho_mask], rng),
        "tho_thuy_tho_desc": _mc_corr_test(s_tho_alt[tho_mask], br_tot[tho_mask], rng),
        "tho_hoa_vs_thuy_mcnemar_nonzero": _mcnemar_exact(tho_canon_ok[tho_nz], tho_alt_ok[tho_nz]),
    }

    # Kiểm đếm chính xác đúng m = 16 phép thử Bonferroni chính
    primary_keys = (
        list(kv_tests.values())
        + list(rel_tests.values())
        + [
            ts_tests["all_branch_rows_canon"],
            ts_tests["all_branch_rows_all_fwd"],
            ts_tests["all_branch_rows_tang_can"],
            ts_tests["yin_rows_canon"],
            ts_tests["yin_rows_all_fwd"],
        ]
    )
    assert len(primary_keys) == M_BONF
    n_sig_bonf = sum(int(t["significant_bonf_005"]) for t in primary_keys)
    n_sig_raw = sum(int(t["mc_p_two_sided"] < 0.05) for t in primary_keys)

    out: dict[str, Any] = {
        "dot": 25,
        "scope": "Kiểm định Monte Carlo 20.000 hoán vị + Bonferroni (m=16) trên 386 lời bình vận / 219 lá Trích Thiên Tủy Xiển Vi cho Không Vong, Xung-Hợp-Hại/Tam Hợp/Tam Hội & Vòng Trường Sinh 12 cung",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "bonferroni_m": M_BONF,
        "alpha_bonf": round(0.05 / M_BONF, 6),
        "n_charts": n_charts,
        "n_rows": n_rows,
        "n_rows_with_van_branch": len(br_recs),
        "n_rows_stem_only": n_rows - len(br_recs),
        "baseline_favorable_count": int(tot.sum()),
        "baseline_favorable_pct": _pct(int(tot.sum()), n_rows),
        "summary_significant_raw_005": n_sig_raw,
        "summary_significant_bonf_005": n_sig_bonf,
        "tn56_khong_vong": {
            "selection_bias_219_vs_518400": kv_bias,
            "predictive_tests": kv_tests,
        },
        "tn57_branch_stem_relations": {
            "selection_bias_219_vs_518400": rel_bias,
            "predictive_tests": rel_tests,
            "post_hoc_xung_sensitivity": _xung_sensitivity(br_recs),
        },
        "tn58_truong_sinh_directions": ts_tests,
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    print(
        f"OK dot 25: charts={res['n_charts']} rows={res['n_rows']} "
        f"branch_rows={res['n_rows_with_van_branch']} "
        f"sig_raw={res['summary_significant_raw_005']}/{res['bonferroni_m']} "
        f"sig_bonf={res['summary_significant_bonf_005']}/{res['bonferroni_m']}"
    )
