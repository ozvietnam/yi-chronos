"""Chuyên khảo 50 (Đợt 106): Kiểm định Ngũ Hành sao_tai_cung() × 3 bảng độ sáng (168 ô)
bằng hoán vị Monte Carlo (toàn cục & phân tầng theo từng sao, Bonferroni 6 phép kiểm),
kèm phân bố 60 Hoa Giáp của engine/tu_vi/paradigm (bậc tuổi, tam hợp Lộc Tồn, nhàn cung).
"""

from __future__ import annotations

import json
import random
import time
from collections import Counter
from pathlib import Path

from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.ngu_hanh_nen import _STAR_BY_NAME, HANH_CHI, sao_tai_cung
from engine.tu_vi.paradigm.bac_tuoi import bac_tuoi
from engine.tu_vi.paradigm.nhan_cung import is_nhan_cung
from engine.tu_vi.paradigm.tam_hop_loc import tam_hop_loc_ton

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-106-ngu-hanh-168-va-paradigm.json"
BOOKS = ("toan_thu", "tan_bien", "trung_chau")
THUAN = {"dong_hanh", "b_sinh_a"}
NGHICH = {"a_sinh_b", "b_khac_a"}
N_PERM = 20_000
SEED = 20261231
ALPHA_BONF = round(0.05 / (len(BOOKS) * 2), 6)

CAN_ASCII = ["giap", "at", "binh", "dinh", "mau", "ky", "canh", "tan", "nham", "quy"]
CHI_ASCII = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]


def _diff_thuan_vs_nghich(pairs: list[tuple[str, str]]) -> float:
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
    if t_tot == 0 or n_tot == 0:
        return 0.0
    return (t_s / t_tot) - (n_s / n_tot)


def _diff_dong_vs_rest(pairs: list[tuple[str, str]]) -> float:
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
    if d_tot == 0 or r_tot == 0:
        return 0.0
    return (d_s / d_tot) - (r_s / r_tot)


def _perm_test_book(star_rows: dict[str, list[tuple[str, str]]], rng: random.Random) -> dict:
    flat_pairs = [p for rows in star_rows.values() for p in rows]
    qhs = [q for q, _ in flat_pairs]
    grps = [g for _, g in flat_pairs]

    # Pre-split per star for stratified permutation (fixes star marginal brightness!)
    star_qhs = {s: [q for q, _ in rows] for s, rows in star_rows.items()}
    star_grps = {s: [g for _, g in rows] for s, rows in star_rows.items()}

    obs_tn = _diff_thuan_vs_nghich(flat_pairs)
    obs_dr = _diff_dong_vs_rest(flat_pairs)

    ge_tn_glob = ge_dr_glob = 0
    ge_tn_strat = ge_dr_strat = 0

    for _ in range(N_PERM):
        g_shuf = grps[:]
        rng.shuffle(g_shuf)
        p_glob = list(zip(qhs, g_shuf, strict=True))
        if _diff_thuan_vs_nghich(p_glob) >= obs_tn - 1e-12:
            ge_tn_glob += 1
        if _diff_dong_vs_rest(p_glob) >= obs_dr - 1e-12:
            ge_dr_glob += 1

        p_strat: list[tuple[str, str]] = []
        for s in star_qhs:
            sg = star_grps[s][:]
            rng.shuffle(sg)
            p_strat.extend(zip(star_qhs[s], sg, strict=True))
        if _diff_thuan_vs_nghich(p_strat) >= obs_tn - 1e-12:
            ge_tn_strat += 1
        if _diff_dong_vs_rest(p_strat) >= obs_dr - 1e-12:
            ge_dr_strat += 1

    # Raw rates by quan_he
    by_qh: dict[str, dict[str, int]] = {}
    for qh, grp in flat_pairs:
        d = by_qh.setdefault(qh, {"sang": 0, "toi": 0, "trung": 0})
        if grp == "sang":
            d["sang"] += 1
        elif grp == "toi":
            d["toi"] += 1
        else:
            d["trung"] += 1

    return {
        "by_quan_he": by_qh,
        "thuan_vs_nghich": {
            "obs_diff_pp": round(obs_tn * 100, 2),
            "p_global_one_sided": round((ge_tn_glob + 1) / (N_PERM + 1), 6),
            "p_within_star_one_sided": round((ge_tn_strat + 1) / (N_PERM + 1), 6),
            "survives_bonf_within_star": ((ge_tn_strat + 1) / (N_PERM + 1)) < ALPHA_BONF,
        },
        "dong_hanh_vs_rest": {
            "obs_diff_pp": round(obs_dr * 100, 2),
            "p_global_one_sided": round((ge_dr_glob + 1) / (N_PERM + 1), 6),
            "p_within_star_one_sided": round((ge_dr_strat + 1) / (N_PERM + 1), 6),
            "survives_bonf_within_star": ((ge_dr_strat + 1) / (N_PERM + 1)) < ALPHA_BONF,
        },
    }


def _check_paradigm_60() -> dict:
    bac_dist: Counter[int] = Counter()
    th_dist: Counter[bool] = Counter()
    for hg in range(60):
        can = CAN_ASCII[hg % 10]
        chi = CHI_ASCII[hg % 12]
        bac, _, _ = bac_tuoi(can, chi)
        bac_dist[bac] += 1
        huong, _, _ = tam_hop_loc_ton(can, chi)
        th_dist[bool(huong)] += 1

    # Count nhan_cung cells in 14 chinh tinh × 12 chi
    star_ascii = [
        "tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh",
        "thien_phu", "thai_am", "tham_lang", "cu_mon", "thien_tuong", "thien_luong",
        "that_sat", "pha_quan",
    ]
    nhan_hits = 0
    for st in star_ascii:
        for ch in CHI_ASCII:
            hit, _ = is_nhan_cung(st, ch)
            if hit:
                nhan_hits += 1
    return {
        "hoa_giap_count": 60,
        "bac_tuoi_dist": {str(k): bac_dist[k] for k in sorted(bac_dist)},
        "tam_hop_loc_ton_true": th_dist[True],
        "tam_hop_loc_ton_false": th_dist[False],
        "nhan_cung_hits_out_of_168": nhan_hits,
    }


def run_sweep() -> dict:
    t0 = time.perf_counter()
    rng = random.Random(SEED)

    lech_total = 0
    lech_by_type: Counter[str] = Counter()
    lech_by_star: Counter[str] = Counter()
    book_rows: dict[str, dict[str, list[tuple[str, str]]]] = {b: {} for b in BOOKS}

    for star in sorted(_STAR_BY_NAME):
        for b in BOOKS:
            book_rows[b][star] = []
        for chi in HANH_CHI:
            r = sao_tai_cung(star, chi)
            assert r is not None
            qh = r["quan_he"]["code"]
            if r["ghi_chu_lech"]:
                lech_total += 1
                lech_by_star[star] += 1
                if r["mieu_ham"] in ("miếu", "vượng"):
                    lech_by_type["mieu_vuong_nhung_hanh_nghich"] += 1
                else:
                    lech_by_type["ham_lac_nhung_hanh_thuan"] += 1
            for b in BOOKS:
                book_rows[b][star].append((qh, nhom_sang(star, chi, b)))

    perm_results = {b: _perm_test_book(book_rows[b], rng) for b in BOOKS}
    paradigm_60 = _check_paradigm_60()
    elapsed = round(time.perf_counter() - t0, 2)

    return {
        "elapsed_sec": elapsed,
        "seed": SEED,
        "n_perm": N_PERM,
        "alpha_bonferroni_6_tests": ALPHA_BONF,
        "sao_tai_cung_168": {
            "total_cells": 168,
            "ghi_chu_lech_count": lech_total,
            "ghi_chu_lech_pct": round(lech_total / 168 * 100, 2),
            "by_type": dict(lech_by_type),
            "top_stars_lech": dict(lech_by_star.most_common(5)),
        },
        "permutation_by_book": perm_results,
        "paradigm_60_hoa_giap": paradigm_60,
    }


def main() -> None:
    res = run_sweep()
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON} in {res['elapsed_sec']}s")
    print("ghi_chu_lech:", res["sao_tai_cung_168"])
    for b in BOOKS:
        pr = res["permutation_by_book"][b]
        print(f"=== {b} ===")
        print("  thuan_vs_nghich:", pr["thuan_vs_nghich"])
        print("  dong_hanh_vs_rest:", pr["dong_hanh_vs_rest"])
    print("paradigm_60:", res["paradigm_60_hoa_giap"])


if __name__ == "__main__":
    main()
