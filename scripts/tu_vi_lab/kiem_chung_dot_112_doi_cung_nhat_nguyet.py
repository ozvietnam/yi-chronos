"""Chuyên khảo 53 (Đợt 112): Định lý tách đôi Nhật–Nguyệt & 12 chính tinh trong 3 bảng độ sáng (168 ô):
- 12 sao phi Nhật–Nguyệt: đối xứng CHẴN qua trục đối cung (bi == bi+6 cùng cực sáng/tối).
- 2 sao Nhật–Nguyệt (Thái Dương, Thái Âm): phản đối xứng (bi != bi+6) & đảo cực lẫn nhau (Dương(i) != Âm(i)).
Kiểm định hoán vị Monte Carlo 20.000 lần phân tầng theo từng sao (Bonferroni 6 phép: α = 0,008333).
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.ngu_hanh_nen import _STAR_BY_NAME
from engine.tu_vi.sao_q3 import BRANCHES

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-112-doi-cung-nhat-nguyet.json"
BOOKS = ("toan_thu", "trung_chau", "tan_bien")
LUMINARIES = ("Thái Dương", "Thái Âm")
N_PERM = 20_000
SEED = 20261231
ALPHA_BONF = round(0.05 / (len(BOOKS) * 2), 6)


def _pair_same_rate(grps_map: dict[str, list[str]]) -> tuple[int, int]:
    same = tot = 0
    for grps in grps_map.values():
        for i in range(6):
            a, b = grps[i], grps[i + 6]
            if a in ("sang", "toi") and b in ("sang", "toi"):
                tot += 1
                if a == b:
                    same += 1
    return same, tot


def _pair_opp_rate(grps_map: dict[str, list[str]]) -> tuple[int, int]:
    opp = tot = 0
    for grps in grps_map.values():
        for i in range(6):
            a, b = grps[i], grps[i + 6]
            if a in ("sang", "toi") and b in ("sang", "toi"):
                tot += 1
                if a != b:
                    opp += 1
    return opp, tot


def _analyze_book(book: str, non_lum: list[str], rng: random.Random) -> dict:
    g_non = {s: [nhom_sang(s, c, book) for c in BRANCHES] for s in non_lum}
    g_lum = {s: [nhom_sang(s, c, book) for c in BRANCHES] for s in LUMINARIES}

    # Detailed asymmetric pairs per star
    asym_non = {}
    for s in non_lum:
        pairs = []
        for i in range(6):
            a, b = g_non[s][i], g_non[s][i + 6]
            if a in ("sang", "toi") and b in ("sang", "toi") and a != b:
                pairs.append(f"{BRANCHES[i]}({a})-{BRANCHES[i + 6]}({b})")
        if pairs:
            asym_non[s] = pairs

    non_same, non_tot = _pair_same_rate(g_non)
    lum_opp, lum_tot = _pair_opp_rate(g_lum)
    all_same = non_same + (lum_tot - lum_opp)
    all_tot = non_tot + lum_tot
    all_diff = all_tot - all_same

    # Direct Sun vs Moon mirror check at same branch index (0..11)
    sun_g, moon_g = g_lum["Thái Dương"], g_lum["Thái Âm"]
    sm_opp = sm_tot = 0
    for i in range(12):
        if sun_g[i] in ("sang", "toi") and moon_g[i] in ("sang", "toi"):
            sm_tot += 1
            if sun_g[i] != moon_g[i]:
                sm_opp += 1

    # Permutation tests (within-star, 20.000 iterations)
    obs_non = non_same / non_tot if non_tot else 0.0
    obs_lum = lum_opp / lum_tot if lum_tot else 0.0
    ge_non = ge_lum = 0
    for _ in range(N_PERM):
        sh_non = {}
        for s in non_lum:
            arr = g_non[s][:]
            rng.shuffle(arr)
            sh_non[s] = arr
        ns, nt = _pair_same_rate(sh_non)
        if nt and (ns / nt) >= obs_non - 1e-12:
            ge_non += 1

        sh_lum = {}
        for s in LUMINARIES:
            arr = g_lum[s][:]
            rng.shuffle(arr)
            sh_lum[s] = arr
        lo, lt = _pair_opp_rate(sh_lum)
        if lt and (lo / lt) >= obs_lum - 1e-12:
            ge_lum += 1

    return {
        "all_14_stars": {
            "same_pairs": all_same,
            "polarized_pairs": all_tot,
            "asymmetric_pairs": all_diff,
            "luminaries_share_of_asym_pct": round(lum_opp / all_diff * 100, 2) if all_diff else 0.0,
        },
        "non_luminaries_12_even_symmetry": {
            "same_pairs": non_same,
            "polarized_pairs": non_tot,
            "same_pct": round(obs_non * 100, 2),
            "perfect_stars_out_of_12": 12 - len(asym_non),
            "asymmetric_by_star": asym_non,
            "p_within_star_one_sided": round((ge_non + 1) / (N_PERM + 1), 6),
            "survives_bonf": ((ge_non + 1) / (N_PERM + 1)) < ALPHA_BONF,
        },
        "luminaries_2_odd_antisymmetry": {
            "opposite_polarity_pairs": lum_opp,
            "polarized_pairs": lum_tot,
            "antisym_pct": round(obs_lum * 100, 2),
            "p_within_star_one_sided": round((ge_lum + 1) / (N_PERM + 1), 6),
            "survives_bonf": ((ge_lum + 1) / (N_PERM + 1)) < ALPHA_BONF,
            "sun_vs_moon_same_branch_opposite": f"{sm_opp}/{sm_tot}",
            "sun_vs_moon_opposite_pct": round(sm_opp / sm_tot * 100, 2) if sm_tot else 0.0,
        },
    }


def run_sweep() -> dict:
    t0 = time.perf_counter()
    non_lum = sorted(s for s in _STAR_BY_NAME if s not in LUMINARIES)
    assert len(non_lum) == 12
    rng = random.Random(SEED)
    by_book = {b: _analyze_book(b, non_lum, rng) for b in BOOKS}
    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "elapsed_sec": elapsed,
        "seed": SEED,
        "n_perm": N_PERM,
        "alpha_bonferroni_6_tests": ALPHA_BONF,
        "by_book": by_book,
    }


def main() -> None:
    res = run_sweep()
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON} in {res['elapsed_sec']}s | alpha_bonf={res['alpha_bonferroni_6_tests']}")
    for b in BOOKS:
        d = res["by_book"][b]
        print(f"=== {b} ===")
        print("  14:", d["all_14_stars"])
        print("  12 even:", {k: v for k, v in d["non_luminaries_12_even_symmetry"].items() if k != "asymmetric_by_star"})
        print("   2 odd :", d["luminaries_2_odd_antisymmetry"])


if __name__ == "__main__":
    main()
