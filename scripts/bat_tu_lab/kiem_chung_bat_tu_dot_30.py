# -*- coding: utf-8 -*-
"""Đợt 137 — Chuyên khảo 30 (TN67–TN68):
Hoàn tất kiểm định toàn diện hệ thống Thần Sát (36/36 sao phi giới tính) và Nạp Âm:
- TN67: Kiểm định Monte Carlo 20.000 hoán vị CẤP LÁ (Bonferroni m = 36, α = 0,001389)
  cho TOÀN BỘ 36 sao *Thần Sát* phi giới tính (`SO_LUAT` trừ 3 sao cần giới tính:
  `cau`, `giao`, `nguyen_than`) trên 219 lá / 386 lời bình *Trích Thiên Tủy Xiển Vi* —
  khép kín câu hỏi về *Kiếp Sát* từ Chuyên khảo 28 (`m = 8` → `m = 36`).
- TN68: Tỷ lệ nền chính xác *Nạp Âm* trên 518.400 bộ hợp lệ (`Năm vs Ngày`: tỷ hòa,
  tương sinh, tương khắc) và kiểm định Monte Carlo 20.000 hoán vị xem quan hệ *Nạp Âm*
  `Năm–Ngày`, `Năm–Đại Vận` và `Ngày–Đại Vận` có dự báo vận tốt/xấu trên 386 lời bình
  (269 dòng đủ trụ, 199 dòng đơn chi đủ trụ) hay không.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import EARTHLY_BRANCHES, ELEMENT_CONTROLS, ELEMENT_GENERATES, HEAVENLY_STEMS, STEM_ELEMENT
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG
from engine.bat_tu.lay_cung import nap_am
from engine.bat_tu.nguyen_ly_do import doc_bo_do
from engine.bat_tu.than_sat import SO_LUAT, detect_than_sat

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-30.json"

SEED = 20261231
MC_PERMS = 20_000
_GENDER_ONLY = frozenset({"cau", "giao", "nguyen_than"})
_STARS_36 = tuple(ma for ma in SO_LUAT if ma not in _GENDER_ONLY)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _nap_am_rel(h1: str, h2: str) -> str:
    if h1 == h2:
        return "ty_hoa"
    if ELEMENT_GENERATES[h1] == h2 or ELEMENT_GENERATES[h2] == h1:
        return "tuong_sinh"
    if ELEMENT_CONTROLS[h1] == h2 or ELEMENT_CONTROLS[h2] == h1:
        return "tuong_khac"
    raise ValueError(f"Unknown element pair: {h1}, {h2}")


def _mc_chart_binary(
    chart_flags: np.ndarray,
    chart_ids: np.ndarray,
    tot: np.ndarray,
    rng: np.random.Generator,
    bonf_m: int,
) -> dict[str, Any]:
    row_f = chart_flags[chart_ids]
    n1 = int(row_f.sum())
    n0 = int(len(tot) - n1)
    k1 = int(tot[row_f == 1].sum())
    k0 = int(tot[row_f == 0].sum())
    if n1 == 0 or n0 == 0:
        return {
            "n_charts_with": int(chart_flags.sum()), "pct_charts_with": _pct(int(chart_flags.sum()), len(chart_flags)),
            "fav_1": k1, "n_1": n1, "pct_1": _pct(k1, n1),
            "fav_0": k0, "n_0": n0, "pct_0": _pct(k0, n0),
            "diff_pp": 0.0, "mc_p_two_sided": 1.0, "bonf_p": 1.0, "significant_bonf_005": False,
        }
    obs_diff = k1 / n1 - k0 / n0
    abs_d = abs(obs_diff)
    tot_sum = int(tot.sum())
    n_all = len(tot)
    hits = 0
    for _ in range(MC_PERMS):
        pf = rng.permutation(chart_flags)[chart_ids]
        c1 = int(pf.sum())
        c0 = n_all - c1
        s1 = int(tot[pf == 1].sum())
        d = (s1 / c1 - (tot_sum - s1) / c0) if (c1 and c0) else 0.0
        if abs(d) >= abs_d - 1e-12:
            hits += 1
    mc_p = (hits + 1) / (MC_PERMS + 1)
    return {
        "n_charts_with": int(chart_flags.sum()),
        "pct_charts_with": _pct(int(chart_flags.sum()), len(chart_flags)),
        "fav_1": k1, "n_1": n1, "pct_1": _pct(k1, n1),
        "fav_0": k0, "n_0": n0, "pct_0": _pct(k0, n0),
        "diff_pp": round(100.0 * obs_diff, 2),
        "mc_p_two_sided": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * bonf_m), 6),
        "significant_bonf_005": bool(mc_p * bonf_m < 0.05),
    }


def _mc_row_binary(flag: np.ndarray, tot: np.ndarray, rng: np.random.Generator, bonf_m: int) -> dict[str, Any]:
    n1 = int(flag.sum())
    n0 = int(len(tot) - n1)
    k1 = int(tot[flag == 1].sum())
    k0 = int(tot[flag == 0].sum())
    obs_diff = (k1 / n1 - k0 / n0) if (n1 and n0) else 0.0
    _, fp = stats.fisher_exact([[k1, n1 - k1], [k0, n0 - k0]]) if (n1 and n0) else (1.0, 1.0)
    abs_d = abs(obs_diff)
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
        "diff_pp": round(100.0 * obs_diff, 2),
        "fisher_p_two_sided": round(float(fp), 6),
        "mc_p_two_sided": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * bonf_m), 6),
        "significant_bonf_005": bool(mc_p * bonf_m < 0.05),
    }


def _tn68_nap_am_exact_518400() -> dict[str, Any]:
    # Mỗi trụ Năm × trụ Ngày quét đều trên 60 × 60 (mỗi cặp tương ứng đúng 12 × 12 = 144 lá)
    c_rel: Counter[str] = Counter()
    c_el: Counter[str] = Counter()
    for y in range(60):
        yh = nap_am(HEAVENLY_STEMS[y % 10], EARTHLY_BRANCHES[y % 12])["hanh"]
        c_el[yh] += 1
        for d in range(60):
            dh = nap_am(HEAVENLY_STEMS[d % 10], EARTHLY_BRANCHES[d % 12])["hanh"]
            c_rel[_nap_am_rel(yh, dh)] += 144
    total = 518400
    assert sum(c_rel.values()) == total
    return {
        "total_charts": total,
        "year_element_counts_in_60": dict(sorted(c_el.items())),
        "year_vs_day_relation": {k: {"charts": c_rel[k], "pct": _pct(c_rel[k], total)} for k in ("ty_hoa", "tuong_sinh", "tuong_khac")},
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    assert len(_STARS_36) == 36
    raw = doc_bo_do()
    chart_cache: dict[str, dict[str, Any]] = {}
    records: list[dict[str, Any]] = []
    for tru, moc, tot, _trich in raw:
        if tru not in chart_cache:
            p = _pillars_from_str(tru)
            ts = detect_than_sat(p)
            y_na = nap_am(p["year"]["stem"], p["year"]["branch"])["hanh"]
            d_na = nap_am(p["day"]["stem"], p["day"]["branch"])["hanh"]
            chart_cache[tru] = {
                "ma_set": {it["ma"] for it in ts},
                "y_na": y_na,
                "d_na": d_na,
                "yd_rel": _nap_am_rel(y_na, d_na),
            }
        van_full = []
        for tok in moc:
            parts = tok.split()
            if len(parts) == 2 and parts[0] in HEAVENLY_STEMS and parts[1] in EARTHLY_BRANCHES:
                van_full.append((parts[0], parts[1]))
        ci = chart_cache[tru]
        van_na = [nap_am(s, b)["hanh"] for s, b in van_full]
        records.append({
            "tru": tru,
            "tot": int(tot),
            "n_full": len(van_full),
            "y_van_khac": any(_nap_am_rel(ci["y_na"], h) == "tuong_khac" for h in van_na),
            "d_van_khac": any(_nap_am_rel(ci["d_na"], h) == "tuong_khac" for h in van_na),
        })

    charts = sorted(chart_cache.keys())
    c_map = {t: i for i, t in enumerate(charts)}
    c_ids = np.array([c_map[r["tru"]] for r in records], dtype=np.int32)
    tot = np.array([r["tot"] for r in records], dtype=np.int32)
    rng = np.random.default_rng(SEED)

    stars_out: dict[str, Any] = {}
    for ma in _STARS_36:
        cf = np.array([int(ma in chart_cache[t]["ma_set"]) for t in charts], dtype=np.int32)
        res = _mc_chart_binary(cf, c_ids, tot, rng, bonf_m=36)
        res["ten"] = SO_LUAT[ma].ten
        res["polarity"] = SO_LUAT[ma].the
        stars_out[ma] = res

    sorted_stars = sorted(stars_out.items(), key=lambda kv: kv[1]["mc_p_two_sided"])
    n_zero_charts = sum(1 for v in stars_out.values() if v["n_charts_with"] == 0)
    n_sig_raw = sum(1 for v in stars_out.values() if v["n_1"] > 0 and v["n_0"] > 0 and v["mc_p_two_sided"] < 0.05)
    n_sig_bonf = sum(1 for v in stars_out.values() if v["significant_bonf_005"])

    # TN68: Nạp Âm (Năm–Ngày, Năm–Đại Vận, Ngày–Đại Vận; m = 3 cho mỗi phạm vi)
    rng_na = np.random.default_rng(SEED + 2)
    yd_khac_cf = np.array([int(chart_cache[t]["yd_rel"] == "tuong_khac") for t in charts], dtype=np.int32)
    full_all = [r for r in records if r["n_full"] > 0]
    full_one = [r for r in records if r["n_full"] == 1]

    tn68_ttt = {
        "natal_year_vs_day_khac": _mc_chart_binary(yd_khac_cf, c_ids, tot, rng_na, bonf_m=3),
        "all_full_269_year_vs_van_khac": _mc_row_binary(
            np.array([int(r["y_van_khac"]) for r in full_all]),
            np.array([r["tot"] for r in full_all], dtype=np.int32),
            rng_na, bonf_m=3,
        ),
        "all_full_269_day_vs_van_khac": _mc_row_binary(
            np.array([int(r["d_van_khac"]) for r in full_all]),
            np.array([r["tot"] for r in full_all], dtype=np.int32),
            rng_na, bonf_m=3,
        ),
        "single_full_199_year_vs_van_khac": _mc_row_binary(
            np.array([int(r["y_van_khac"]) for r in full_one]),
            np.array([r["tot"] for r in full_one], dtype=np.int32),
            rng_na, bonf_m=2,
        ),
        "single_full_199_day_vs_van_khac": _mc_row_binary(
            np.array([int(r["d_van_khac"]) for r in full_one]),
            np.array([r["tot"] for r in full_one], dtype=np.int32),
            rng_na, bonf_m=2,
        ),
    }

    # Kiểm tra độ nhạy hậu nghiệm (không tính vào bonf_m): tính trực giao 60×60 với Lục Xung & đối chứng trụ khác
    x_k = x_n = nx_k = nx_n = 0
    for i in range(60):
        p1 = (HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12])
        h1 = nap_am(*p1)["hanh"]
        for j in range(60):
            p2 = (HEAVENLY_STEMS[j % 10], EARTHLY_BRANCHES[j % 12])
            h2 = nap_am(*p2)["hanh"]
            is_k = int(_nap_am_rel(h1, h2) == "tuong_khac")
            if frozenset((p1[1], p2[1])) in LUC_XUNG:
                x_n += 1
                x_k += is_k
            else:
                nx_n += 1
                nx_k += is_k

    sens_rows = []
    for tru, moc, tot_v, _trich in raw:
        vf = [
            t.split() for t in moc
            if len(t.split()) == 2 and t.split()[0] in HEAVENLY_STEMS and t.split()[1] in EARTHLY_BRANCHES
        ]
        if len(vf) != 1:
            continue
        parts = [pt.strip().split() for pt in tru.split("|")]
        vh = nap_am(*vf[0])["hanh"]
        vs = STEM_ELEMENT[vf[0][0]]
        xung_any = any(frozenset((vf[0][1], b)) in LUC_XUNG for _, b in parts)
        sens_rows.append({
            "tot": int(tot_v),
            "xung_any": xung_any,
            "na_year": _nap_am_rel(nap_am(*parts[0])["hanh"], vh) == "tuong_khac",
            "na_month": _nap_am_rel(nap_am(*parts[1])["hanh"], vh) == "tuong_khac",
            "na_hour": _nap_am_rel(nap_am(*parts[3])["hanh"], vh) == "tuong_khac",
            "stem_year": _nap_am_rel(STEM_ELEMENT[parts[0][0]], vs) == "tuong_khac",
        })

    def _pf_pair(sub_list: list[dict[str, Any]], key: str) -> dict[str, Any]:
        a = [r["tot"] for r in sub_list if r[key]]
        b = [r["tot"] for r in sub_list if not r[key]]
        fp = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
        return {
            "fav_1": sum(a), "n_1": len(a), "pct_1": _pct(sum(a), len(a)),
            "fav_0": sum(b), "n_0": len(b), "pct_0": _pct(sum(b), len(b)),
            "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
            "fisher_p_two_sided": round(fp, 6),
        }

    no_xung_144 = [r for r in sens_rows if not r["xung_any"]]
    with_xung_55 = [r for r in sens_rows if r["xung_any"]]
    post_hoc_na = {
        "orthogonality_60x60_given_xung": {"khac": x_k, "total": x_n, "pct": _pct(x_k, x_n)},
        "orthogonality_60x60_non_xung": {"khac": nx_k, "total": nx_n, "pct": _pct(nx_k, nx_n)},
        "n_single_no_xung": len(no_xung_144),
        "n_single_with_xung": len(with_xung_55),
        "no_xung_na_year": _pf_pair(no_xung_144, "na_year"),
        "with_xung_na_year": _pf_pair(with_xung_55, "na_year"),
        "all_199_na_month": _pf_pair(sens_rows, "na_month"),
        "no_xung_na_month": _pf_pair(no_xung_144, "na_month"),
        "all_199_na_hour": _pf_pair(sens_rows, "na_hour"),
        "no_xung_stem_year": _pf_pair(no_xung_144, "stem_year"),
    }

    out = {
        "dot": 30,
        "scope": "Kiểm định trọn bộ 36/36 sao Thần Sát phi giới tính (MC 20.000, Bonferroni m=36) & quan hệ Nạp Âm (Năm–Ngày, Năm–Đại Vận, Ngày–Đại Vận) trên 518.400 bộ và 386 lời bình Trích Thiên Tủy",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "tn67_all_36_than_sat": {
            "n_charts": len(charts),
            "n_rows": len(records),
            "bonferroni_m": 36,
            "alpha_bonf": round(0.05 / 36, 6),
            "n_zero_chart_stars": n_zero_charts,
            "n_sig_raw_005": n_sig_raw,
            "expected_false_positives_at_005": round(0.05 * (36 - n_zero_charts), 2),
            "n_sig_bonf_005": n_sig_bonf,
            "kiep_sat_at_m36": stars_out["kiep_sat"],
            "top_10_smallest_p": [{"ma": ma, **v} for ma, v in sorted_stars[:10]],
            "all_36_stars": stars_out,
        },
        "tn68_nap_am": {
            "exact_518400_base_rate": _tn68_nap_am_exact_518400(),
            "ttt_empirical_tests": tn68_ttt,
            "post_hoc_xung_orthogonality": post_hoc_na,
        },
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    t67 = r["tn67_all_36_than_sat"]
    print(
        f"OK dot 30: stars_36 raw={t67['n_sig_raw_005']}/36 bonf={t67['n_sig_bonf_005']}/36 "
        f"kiep_sat_bonf36={t67['kiep_sat_at_m36']['bonf_p']}"
    )
