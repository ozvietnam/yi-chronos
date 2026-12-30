"""Chuyên khảo 51 (Đợt 109): Kiểm định hành phụ (hanh_phu) của 3 sao song hành
(Thất Sát, Cự Môn, Tham Lang) trên 3 bảng độ sáng (kiểm tra độ nhạy hoán vị 20.000 lần)
và phân rã nhân quả độ lệch HUNG THẮNG 8,13× trong panorama_hon_nhan (17.280 lá sống).
"""

from __future__ import annotations

import json
import random
import time
from collections import Counter
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.ngu_hanh_nen import _STAR_BY_NAME, HANH_CHI, _hanh_chinh, quan_he
from engine.tu_vi.phu_the import quy_luat_phu_the
from engine.tu_vi.sao_q3 import BRANCHES, STEMS

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-109-hanh-phu-va-q27.json"
BOOKS = ("toan_thu", "trung_chau", "tan_bien")
DUAL_STARS = ("Thất Sát", "Cự Môn", "Tham Lang")
THUAN = {"dong_hanh", "b_sinh_a"}
NGHICH = {"a_sinh_b", "b_khac_a"}
N_PERM = 20_000
SEED = 20261231


def _diff_dong(pairs: list[tuple[str, str]]) -> float:
    d_s = d_tot = r_s = r_tot = 0
    for qh, grp in pairs:
        if grp not in ("sang", "toi"):
            continue
        if qh == "dong_hanh":
            d_tot += 1
            if grp == "sang":
                d_s += 1
        else:
            r_tot += 1
            if grp == "sang":
                r_s += 1
    return (d_s / d_tot - r_s / r_tot) if (d_tot and r_tot) else 0.0


def _diff_tn(pairs: list[tuple[str, str]]) -> float:
    t_s = t_tot = n_s = n_tot = 0
    for qh, grp in pairs:
        if grp not in ("sang", "toi"):
            continue
        if qh in THUAN:
            t_tot += 1
            if grp == "sang":
                t_s += 1
        elif qh in NGHICH:
            n_tot += 1
            if grp == "sang":
                n_s += 1
    return (t_s / t_tot - n_s / n_tot) if (t_tot and n_tot) else 0.0


def _dual_element_sensitivity() -> dict:
    # 1. Per-star agreement rate on 12 chi: primary vs secondary
    per_star = {}
    for star in DUAL_STARS:
        hp, hs = _hanh_chinh(_STAR_BY_NAME[star].ngu_hanh)
        assert hs is not None
        s_out = {"hanh_chinh": hp, "hanh_phu": hs, "books": {}}
        for b in BOOKS:
            p_ok = p_tot = s_ok = s_tot = 0
            for chi, hc in HANH_CHI.items():
                grp = nhom_sang(star, chi, b)
                if grp not in ("sang", "toi"):
                    continue
                qp = quan_he(hp, hc)["code"]
                qs = quan_he(hs, hc)["code"]
                if qp in THUAN or qp in NGHICH:
                    p_tot += 1
                    if (qp in THUAN and grp == "sang") or (qp in NGHICH and grp == "toi"):
                        p_ok += 1
                if qs in THUAN or qs in NGHICH:
                    s_tot += 1
                    if (qs in THUAN and grp == "sang") or (qs in NGHICH and grp == "toi"):
                        s_ok += 1
            s_out["books"][b] = {
                "chinh_match": f"{p_ok}/{p_tot}",
                "chinh_pct": round(p_ok / p_tot * 100, 2) if p_tot else 0.0,
                "phu_match": f"{s_ok}/{s_tot}",
                "phu_pct": round(s_ok / s_tot * 100, 2) if s_tot else 0.0,
            }
        per_star[star] = s_out

    # 2. 14-star within-star permutation sensitivity: swap hanh_chinh -> hanh_phu for the 3 dual stars
    rng = random.Random(SEED)
    sens = {}
    for b in BOOKS:
        star_rows_base: dict[str, list[tuple[str, str]]] = {}
        star_rows_swapped: dict[str, list[tuple[str, str]]] = {}
        for star in sorted(_STAR_BY_NAME):
            hp, hs = _hanh_chinh(_STAR_BY_NAME[star].ngu_hanh)
            star_rows_base[star] = [(quan_he(hp, HANH_CHI[c])["code"], nhom_sang(star, c, b)) for c in HANH_CHI]
            el_sw = hs if hs is not None else hp
            star_rows_swapped[star] = [(quan_he(el_sw, HANH_CHI[c])["code"], nhom_sang(star, c, b)) for c in HANH_CHI]

        b_res = {}
        for label, srows in (("hanh_chinh", star_rows_base), ("doi_3_sao_sang_hanh_phu", star_rows_swapped)):
            flat = [p for rows in srows.values() for p in rows]
            obs_tn = _diff_tn(flat)
            obs_dr = _diff_dong(flat)
            sq = {s: [q for q, _ in r] for s, r in srows.items()}
            sg = {s: [g for _, g in r] for s, r in srows.items()}
            ge_tn = ge_dr = 0
            for _ in range(N_PERM):
                p_strat: list[tuple[str, str]] = []
                for s in sq:
                    sh = sg[s][:]
                    rng.shuffle(sh)
                    p_strat.extend(zip(sq[s], sh, strict=True))
                if _diff_tn(p_strat) >= obs_tn - 1e-12:
                    ge_tn += 1
                if _diff_dong(p_strat) >= obs_dr - 1e-12:
                    ge_dr += 1
            b_res[label] = {
                "thuan_vs_nghich_pp": round(obs_tn * 100, 2),
                "thuan_vs_nghich_p_within_star": round((ge_tn + 1) / (N_PERM + 1), 6),
                "dong_hanh_pp": round(obs_dr * 100, 2),
                "dong_hanh_p_within_star": round((ge_dr + 1) / (N_PERM + 1), 6),
            }
        sens[b] = b_res

    return {"per_star_36_cells": per_star, "permutation_sensitivity_14_stars": sens}


def _overall_from_scores(sc: int, sh: int) -> str:
    net = sc - sh
    if net >= 2:
        return "CÁT THẮNG"
    if net <= -2:
        return "HUNG THẮNG"
    return "TRUNG HÒA"


def _q27_counterfactual_17280() -> dict:
    hung_src: Counter[str] = Counter()
    cat_src: Counter[str] = Counter()
    cf_dists = {
        "baseline": Counter(),
        "bo_q128_am_tinh": Counter(),
        "bo_q22_sao_doi_le": Counter(),
        "bo_ca_q22_va_q128": Counter(),
    }
    n = q22_hung = q128_hung = 0

    for m in range(1, 13):
        for h_idx in range(12):
            h = BRANCHES[h_idx]
            for hg in range(60):
                d = ((m * 7 + h_idx * 11 + hg * 13) % 30) + 1
                st = STEMS[hg % 10]
                br = BRANCHES[hg % 12]
                for g in ("nam", "nữ"):
                    ls = cast_la_so(
                        lunar_month=m, lunar_day=d, hour_branch=h, year_stem=st, year_branch=br, gender=g
                    )
                    r = quy_luat_phu_the(ls)
                    n += 1
                    p = r["panorama_hon_nhan"]
                    sc, sh = p["score_cat"], p["score_hung"]
                    v3 = r["quy_luat_v3"]
                    # Check exact Q22 & Q128 hung membership in lien_cung.py
                    is_q22_h = bool(v3["22_sao_doi_cap_3_cung"].get("detected") and not v3["22_sao_doi_cap_3_cung"].get("is_cat"))
                    is_q128_h = bool(v3["128_thien_luong_phu_mau_am_tinh"].get("detected") and not v3["128_thien_luong_phu_mau_am_tinh"].get("is_cat"))
                    if is_q22_h:
                        q22_hung += 1
                    if is_q128_h:
                        q128_hung += 1
                    cf_dists["baseline"][p["overall"]] += 1
                    cf_dists["bo_q128_am_tinh"][_overall_from_scores(sc, sh - int(is_q128_h))] += 1
                    cf_dists["bo_q22_sao_doi_le"][_overall_from_scores(sc, sh - int(is_q22_h))] += 1
                    cf_dists["bo_ca_q22_va_q128"][_overall_from_scores(sc, sh - int(is_q22_h) - int(is_q128_h))] += 1

                    # Attribute top hung/cat buckets by rule key prefix from v3 + v4 + v2
                    for k, rule in v3.items():
                        if not isinstance(rule, dict) or not rule.get("detected"):
                            continue
                        if k in ("10_van_khuc_hoa_ki_cross", "11_xuong_khuc_giap_phu_the", "13_dia_khong_cross_tam_phuc"):
                            hung_src[f"v3.{k}"] += 1
                        elif k == "12_xuong_khuc_chia_re_cat":
                            cat_src[f"v3.{k}"] += 1
                        elif rule.get("is_cat", False):
                            cat_src[f"v3.{k}"] += 1
                        else:
                            hung_src[f"v3.{k}"] += 1

    cf_summary = {}
    for name, c in cf_dists.items():
        h_c, t_c, c_c = c["HUNG THẮNG"], c["TRUNG HÒA"], c["CÁT THẮNG"]
        cf_summary[name] = {
            "HUNG_THANG": {"count": h_c, "pct": round(h_c / n * 100, 4)},
            "TRUNG_HOA": {"count": t_c, "pct": round(t_c / n * 100, 4)},
            "CAT_THANG": {"count": c_c, "pct": round(c_c / n * 100, 4)},
            "hung_to_cat_ratio": round(h_c / c_c, 2) if c_c else None,
        }

    return {
        "sample_size": n,
        "q22_sao_doi_le_hung_count": q22_hung,
        "q22_sao_doi_le_hung_pct": round(q22_hung / n * 100, 4),
        "q128_am_tinh_hung_count": q128_hung,
        "q128_am_tinh_hung_pct": round(q128_hung / n * 100, 4),
        "counterfactuals": cf_summary,
        "top_10_v3_hung": [{"rule": k, "count": v, "pct": round(v / n * 100, 2)} for k, v in hung_src.most_common(10)],
        "top_10_v3_cat": [{"rule": k, "count": v, "pct": round(v / n * 100, 2)} for k, v in cat_src.most_common(10)],
    }


def run_sweep() -> dict:
    t0 = time.perf_counter()
    dual = _dual_element_sensitivity()
    q27 = _q27_counterfactual_17280()
    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "elapsed_sec": elapsed,
        "seed": SEED,
        "n_perm": N_PERM,
        "dual_element_3_stars": dual,
        "q27_decomposition_17280": q27,
    }


def main() -> None:
    res = run_sweep()
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON} in {res['elapsed_sec']}s")
    for b in BOOKS:
        print(f"SENS {b}:", res["dual_element_3_stars"]["permutation_sensitivity_14_stars"][b])
    q27 = res["q27_decomposition_17280"]
    print(f"Q22_le={q27['q22_sao_doi_le_hung_count']} ({q27['q22_sao_doi_le_hung_pct']}%) | Q128={q27['q128_am_tinh_hung_count']} ({q27['q128_am_tinh_hung_pct']}%)")
    for k, v in q27["counterfactuals"].items():
        print(f"  CF {k}: HUNG={v['HUNG_THANG']['pct']}% CAT={v['CAT_THANG']['pct']}% ratio={v['hung_to_cat_ratio']}x")


if __name__ == "__main__":
    main()
